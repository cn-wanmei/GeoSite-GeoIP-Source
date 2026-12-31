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

    def test_rejects_timezone_hour_out_of_range(self):
        with self.assertRaisesRegex(ValueError, "outside the valid timezone range"):
            parse_rir_header(["2|apnic|1|2|19830101|20261231|+1500"], "apnic")

    def test_rejects_timezone_minute_out_of_range(self):
        with self.assertRaisesRegex(ValueError, "outside the valid timezone range"):
            parse_rir_header(["2|apnic|1|2|19830101|20261231|+1060"], "apnic")

    def test_rejects_negative_timezone_beyond_utc_minus_12(self):
        with self.assertRaisesRegex(ValueError, "outside the valid timezone range"):
            parse_rir_header(["2|apnic|1|2|19830101|20261231|-1300"], "apnic")

    def test_rejects_nonzero_minutes_at_14_hour_boundary(self):
        with self.assertRaisesRegex(ValueError, "outside the valid timezone range"):
            parse_rir_header(["2|apnic|1|2|19830101|20261231|+1401"], "apnic")


    def test_accepts_unknown_startdate_sentinel(self):
        result = parse_rir_header(
            ["2|afrinic|1|2|00000000|20261231|0"],
            "afrinic",
        )
        self.assertEqual(result["startdate"], "00000000")

    def test_rejects_startdate_after_enddate(self):
        with self.assertRaisesRegex(ValueError, "startdate must not be later"):
            parse_rir_header(["2|apnic|1|2|20270101|20261231|0"], "apnic")

    def test_stops_reading_after_version_line(self):
        def source_lines():
            yield "2|apnic|1|2|19830101|20261231|0"
            raise AssertionError("parser read beyond the version line")
        result = parse_rir_header(source_lines(), "apnic")
        self.assertEqual(result["records"], 2)


    def test_accepts_blank_utc_offset_as_unspecified(self):
        result = parse_rir_header(
            ["2|afrinic|1|2|00000000|20261231|"],
            "afrinic",
        )
        self.assertEqual(result["utc_offset"], "")


    def test_normalizes_five_zero_utc_offset_and_preserves_raw_value(self):
        result = parse_rir_header(
            ["2|afrinic|1|2|00000000|20261231|00000"],
            "afrinic",
        )
        self.assertEqual(result["utc_offset"], "0")
        self.assertEqual(result["utc_offset_raw"], "00000")


    def test_accepts_rir_format_version_2_3(self):
        result = parse_rir_header(
            ["2.3|apnic|1|2|00000000|20261231|+0000"],
            "apnic",
        )
        self.assertEqual(result["format_version"], "2.3")


    def test_accepts_blank_header_dates_as_unknown(self):
        result = parse_rir_header(
            ["2.3|apnic|1|2|||+1000"],
            "apnic",
        )
        self.assertIsNone(result["startdate"])
        self.assertIsNone(result["enddate"])

    def test_rejects_missing_version_line(self):
        with self.assertRaisesRegex(ValueError, "no RIR version line found"):
            parse_rir_header(["# comment", "", "# another comment"], "apnic")


if __name__ == "__main__":
    unittest.main()
