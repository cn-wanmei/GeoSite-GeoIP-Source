import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from parse_rir_asn_allocations import parse_rir_asn_allocations, match_asn_to_rir_allocations

FIXTURE = ROOT / "tests" / "fixtures" / "rir_asn_allocations_sample.txt"


class RIRASNAllocationTests(unittest.TestCase):
    def setUp(self):
        self.dataset = parse_rir_asn_allocations(FIXTURE.read_text(encoding="utf-8").splitlines(), "apnic")

    def test_parses_asn_ranges_and_ignores_non_asn_resources(self):
        self.assertEqual(self.dataset["allocation_record_count"], 5)
        self.assertEqual(self.dataset["ignored_non_asn_record_count"], 1)
        self.assertEqual(self.dataset["allocations"][1]["asn_start"], 9800)
        self.assertEqual(self.dataset["allocations"][1]["asn_end"], 9803)

    def test_matches_asn_to_explicit_rir_country(self):
        result = match_asn_to_rir_allocations(9802, [self.dataset])
        self.assertEqual(result["match_status"], "matched")
        self.assertEqual(result["country_codes"], ["CN"])
        self.assertEqual(result["country_code_source"], "RIR delegated-extended ASN allocation records")

    def test_does_not_attribute_reserved_ranges(self):
        result = match_asn_to_rir_allocations(4294967295, [self.dataset])
        self.assertEqual(result["match_status"], "not-found")

    def test_reports_conflicting_registry_country_records(self):
        other = {
            "allocations": [{
                "registry": "arin", "country_code": "US", "asn_start": 9802,
                "asn_end": 9802, "status": "allocated", "date": "20200101"
            }]
        }
        result = match_asn_to_rir_allocations(9802, [self.dataset, other])
        self.assertEqual(result["match_status"], "conflict")
        self.assertEqual(result["country_codes"], ["CN", "US"])


    def test_skips_and_validates_rir_summary_lines(self):
        lines = [
            "2|apnic|1|1|19830101|20261231|0",
            "apnic|*|asn|*|1|summary",
            "apnic|CN|asn|64500|1|20200101|allocated",
        ]
        parsed = parse_rir_asn_allocations(lines, "apnic")
        self.assertEqual(parsed["summary_counts"], {"asn": 1})
        self.assertEqual(parsed["data_record_count"], 1)

    def test_accepts_asn_zero_reserved_range_from_rir(self):
        lines = [
            "2|apnic|1|1|19830101|20261231|0",
            "apnic|US|asn|0|1|00000000|reserved",
        ]
        parsed = parse_rir_asn_allocations(lines, "apnic")
        self.assertEqual(parsed["allocations"][0]["asn_start"], 0)
        self.assertEqual(parsed["allocations"][0]["asn_end"], 0)


    def test_assigned_anycast_status_can_match_asn(self):
        dataset = {
            "registry": "afrinic",
            "allocations": [{
                "registry": "afrinic",
                "country_code": "ZA",
                "asn_start": 64500,
                "asn_end": 64500,
                "asn_count": 1,
                "date": "20261231",
                "status": "ASSIGNED-ANYCAST",
            }],
        }
        result = match_asn_to_rir_allocations(64500, [dataset])
        self.assertEqual(result["match_status"], "matched")
        self.assertEqual(result["matches"][0]["status"], "ASSIGNED-ANYCAST")


    def test_allows_blank_country_code_for_available_asn_record(self):
        lines = [
            "2|afrinic|1|1|00000000|20261231|00000",
            "afrinic||asn|64500|1|00000000|available",
        ]
        parsed = parse_rir_asn_allocations(lines, "afrinic")
        self.assertIsNone(parsed["allocations"][0]["country_code"])

    def test_requires_country_code_for_assigned_asn_record(self):
        lines = [
            "2|afrinic|1|1|00000000|20261231|00000",
            "afrinic||asn|64500|1|20200101|assigned",
        ]
        with self.assertRaisesRegex(ValueError, "requires a country code"):
            parse_rir_asn_allocations(lines, "afrinic")


    def test_allows_blank_date_for_available_asn_record(self):
        lines = [
            "2|afrinic|1|1|00000000|20261231|00000",
            "afrinic||asn|64500|1||available",
        ]
        parsed = parse_rir_asn_allocations(lines, "afrinic")
        self.assertIsNone(parsed["allocations"][0]["date"])

    def test_rejects_invalid_asn_query(self):
        with self.assertRaisesRegex(ValueError, "asn must be an integer"):
            match_asn_to_rir_allocations(0, [self.dataset])

    def test_rejects_registry_mismatch(self):
        lines = ["2|arin|1|1|19830101|20261231|0", "arin|US|asn|64500|1|20200101|allocated"]
        with self.assertRaisesRegex(ValueError, "registry mismatch"):
            parse_rir_asn_allocations(lines, "apnic")

    def test_rejects_invalid_asn_range(self):
        lines = ["2|apnic|1|1|19830101|20261231|0", "apnic|CN|asn|4294967295|2|20200101|allocated"]
        with self.assertRaisesRegex(ValueError, "outside the valid 32-bit"):
            parse_rir_asn_allocations(lines, "apnic")

    def test_rejects_invalid_date(self):
        lines = ["2|apnic|1|1|19830101|20261231|0", "apnic|CN|asn|64500|1|20260230|allocated"]
        with self.assertRaisesRegex(ValueError, "not a valid calendar date"):
            parse_rir_asn_allocations(lines, "apnic")

    def test_rejects_invalid_country_code(self):
        lines = ["2|apnic|1|1|19830101|20261231|0", "apnic|CHN|asn|64500|1|20200101|allocated"]
        with self.assertRaisesRegex(ValueError, "invalid country code"):
            parse_rir_asn_allocations(lines, "apnic")


if __name__ == "__main__":
    unittest.main()
