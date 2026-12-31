import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from parse_rir_metadata import parse_rir_header


class RIRMetadataParserTests(unittest.TestCase):
    def test_parses_version_line_after_comments_and_blank_lines(self):
        lines = [
            "# APNIC delegated extended statistics",
            "",
            "2|apnic|1767139200|45837|19830101|20261231|+1000",
            "apnic|*|ipv4|*|12345|summary",
        ]
        result = parse_rir_header(lines, "apnic")
        self.assertEqual(result["registry"], "apnic")
        self.assertEqual(result["serial"], "1767139200")
        self.assertEqual(result["records"], 45837)
        self.assertEqual(result["startdate"], "19830101")
        self.assertEqual(result["enddate"], "20261231")
        self.assertEqual(result["utc_offset"], "+1000")

    def test_rejects_registry_mismatch(self):
        with self.assertRaisesRegex(ValueError, "registry mismatch"):
            parse_rir_header(["2|arin|1|2|19830101|20261231|0"], "apnic")

    def test_rejects_unsupported_format_version(self):
        with self.assertRaisesRegex(ValueError, "unsupported RIR statistics format version"):
            parse_rir_header(["3|apnic|1|2|19830101|20261231|0"], "apnic")

    def test_rejects_invalid_record_count(self):
        with self.assertRaisesRegex(ValueError, "records must be a non-negative integer"):
            parse_rir_header(["2|apnic|1|many|19830101|20261231|0"], "apnic")

    def test_rejects_invalid_calendar_date(self):
        with self.assertRaisesRegex(ValueError, "not a valid calendar date"):
            parse_rir_header(["2|apnic|1|2|20260230|20261231|0"], "apnic")

    def test_stops_reading_after_version_line(self):
        def source_lines():
            yield "2|apnic|1|2|19830101|20261231|0"
            raise AssertionError("parser read beyond the version line")
        result = parse_rir_header(source_lines(), "apnic")
        self.assertEqual(result["records"], 2)

    def test_rejects_missing_version_line(self):
        with self.assertRaisesRegex(ValueError, "no RIR version line found"):
            parse_rir_header(["# comment", "", "# another comment"], "apnic")


if __name__ == "__main__":
    unittest.main()
