from __future__ import annotations

import unittest

from tools.validate_potaroo_rir_live import aggregate_join, build_interval_index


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

    def test_overlapping_ranges_in_one_registry_are_rejected(self) -> None:
        data = dataset("apnic", [
            row("apnic", "CN", 100, 200),
            row("apnic", "CN", 200, 300),
        ])
        with self.assertRaisesRegex(ValueError, "overlapping ASN allocation intervals"):
            build_interval_index(data)


if __name__ == "__main__":
    unittest.main()
