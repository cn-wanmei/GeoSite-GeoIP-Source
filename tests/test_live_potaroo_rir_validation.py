from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from tools.validate_potaroo_rir_live import aggregate_join, build_interval_index, fetch_source_with_fallback


def dataset(registry: str, allocations: list[dict]) -> dict:
    return {
        "registry": registry,
        "allocation_record_count": len(allocations),
        "ignored_non_asn_record_count": 0,
        "allocations": allocations,
    }


def row(registry: str, country: str, start: int, end: int, status: str = "allocated") -> dict:
    return {
        "registry": registry,
        "country_code": country,
        "asn_start": start,
        "asn_end": end,
        "asn_count": end - start + 1,
        "date": "20261231",
        "status": status,
    }


class LiveAggregateJoinTests(unittest.TestCase):
    def test_aggregates_matched_conflict_and_not_found_without_emitting_rows(self) -> None:
        potaroo = {
            "asn_records": [
                {"asn": 100, "asn_text": "AS100", "description": "Example A"},
                {"asn": 200, "asn_text": "AS200", "description": "Example B"},
                {"asn": 300, "asn_text": "AS300", "description": "Example C"},
            ]
        }
        datasets = [
            dataset("afrinic", [row("afrinic", "ZA", 100, 100)]),
            dataset("apnic", [row("apnic", "CN", 200, 200)]),
            dataset("arin", [row("arin", "US", 200, 200)]),
            dataset("lacnic", []),
            dataset("ripencc", [row("ripencc", "NL", 400, 400)]),
        ]
        result = aggregate_join(potaroo, datasets)
        self.assertEqual(result["join_status_counts"], {
            "matched": 1, "conflict": 1, "not-found": 1
        })
        self.assertEqual(result["multi_registry_match_count"], 1)
        self.assertEqual(result["country_conflict_count"], 1)
        self.assertNotIn("matches", result)
        self.assertNotIn("asn_records", result)

    def test_non_attributing_status_is_not_a_country_match(self) -> None:
        potaroo = {"asn_records": [{"asn": 100}]}
        datasets = [
            dataset("afrinic", [row("afrinic", "ZA", 100, 100, "reserved")]),
        ]
        result = aggregate_join(potaroo, datasets)
        self.assertEqual(result["join_status_counts"]["not-found"], 1)
        self.assertEqual(result["status_excluded_match_count"], 1)


    def test_assigned_anycast_status_is_an_attributing_assignment(self) -> None:
        potaroo = {"asn_records": [{"asn": 100}]}
        datasets = [
            dataset("afrinic", [row("afrinic", "ZA", 100, 100, "ASSIGNED-ANYCAST")]),
        ]
        result = aggregate_join(potaroo, datasets)
        self.assertEqual(result["join_status_counts"]["matched"], 1)


    def test_uses_and_records_mirror_after_primary_endpoint_failure(self) -> None:
        primary = "https://primary.example/delegated-latest"
        mirror = "https://mirror.example/delegated-latest"
        with patch(
            "tools.validate_potaroo_rir_live.fetch_to_path",
            side_effect=[
                RuntimeError("primary TLS failure"),
                {"url": mirror, "sha256": "a" * 64, "content_length": 123},
            ],
        ) as fetch:
            evidence = fetch_source_with_fallback((primary, mirror), Path("/tmp/unused"))
        self.assertEqual(evidence["canonical_url"], primary)
        self.assertEqual(evidence["url"], mirror)
        self.assertTrue(evidence["fallback_used"])
        self.assertEqual(evidence["attempted_urls"], [primary, mirror])
        self.assertEqual(len(evidence["fallback_failures"]), 1)
        self.assertEqual(fetch.call_count, 2)


    def test_unknown_country_does_not_create_false_conflict(self) -> None:
        potaroo = {"asn_records": [{"asn": 100}]}
        datasets = [
            dataset("apnic", [row("apnic", None, 100, 100)]),
            dataset("arin", [row("arin", "US", 100, 100)]),
        ]
        result = aggregate_join(potaroo, datasets)
        self.assertEqual(result["join_status_counts"]["matched"], 1)
        self.assertEqual(result["join_status_counts"]["conflict"], 0)


    def test_counts_matches_without_any_country_attribution(self) -> None:
        potaroo = {"asn_records": [{"asn": 100}]}
        datasets = [
            dataset("apnic", [row("apnic", None, 100, 100)]),
        ]
        result = aggregate_join(potaroo, datasets)
        self.assertEqual(result["join_status_counts"]["matched"], 1)
        self.assertEqual(result["country_attribution_unavailable_match_count"], 1)
        self.assertEqual(result["rir_attributing_records_without_country_count"], 1)

    def test_overlapping_ranges_in_one_registry_are_rejected(self) -> None:
        data = dataset("apnic", [
            row("apnic", "CN", 100, 200),
            row("apnic", "CN", 200, 300),
        ])
        with self.assertRaisesRegex(ValueError, "overlapping ASN allocation intervals"):
            build_interval_index(data)


if __name__ == "__main__":
    unittest.main()
