import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from parse_potaroo_asnames import parse_potaroo_asnames

FIXTURE = ROOT / "tests" / "fixtures" / "potaroo_autnums_sample.html"
RAW = FIXTURE.read_bytes()


class PotarooASNParserTests(unittest.TestCase):
    def test_parses_anchor_and_plain_text_records(self):
        result = parse_potaroo_asnames(RAW)
        self.assertEqual(result["source_id"], "geoip.china-operator-ip.asn.potaroo")
        self.assertEqual(result["parsed_record_count"], 4)
        self.assertEqual(
            [item["asn"] for item in result["asn_records"]],
            [1, 2, 7, 258],
        )
        self.assertEqual(
            result["asn_records"][0]["description"],
            "LVLT-1 - Level 3 Parent, LLC, US",
        )
        self.assertEqual(
            result["asn_records"][-1]["description"],
            "BRAGGSRI-EGP-AS - Headquarters, USAISC, US",
        )

    def test_records_are_sorted_and_input_hash_is_exact(self):
        result = parse_potaroo_asnames(RAW)
        self.assertEqual(result["asn_records"], sorted(result["asn_records"], key=lambda x: x["asn"]))
        self.assertEqual(result["input_sha256"], hashlib.sha256(RAW).hexdigest())

    def test_ignores_script_payload(self):
        result = parse_potaroo_asnames(RAW)
        self.assertNotIn(999, [item["asn"] for item in result["asn_records"]])

    def test_supports_plain_text_lines(self):
        html = b"<html><body>AS64500 Example Network, ZZ<br>AS64501 Another Network, US</body></html>"
        result = parse_potaroo_asnames(html)
        self.assertEqual([item["asn"] for item in result["asn_records"]], [64500, 64501])


    def test_handles_asn_repeated_as_anchor_and_description_prefix(self):
        html = (
            b"<body><a>AS23</a> AS23 - National Aeronautics and Space Administration, US"
            b"<br><a>AS24</a> AS24 - National Aeronautics and Space Administration, US</body>"
        )
        result = parse_potaroo_asnames(html)
        self.assertEqual([item["asn"] for item in result["asn_records"]], [23, 24])
        self.assertEqual(
            result["asn_records"][0]["description"],
            "National Aeronautics and Space Administration, US",
        )


    def test_does_not_treat_asn_suffix_inside_handle_as_a_second_record(self):
        html = b"<body><a>AS60</a> AINET-AS60 - American Information Network, US</body>"
        result = parse_potaroo_asnames(html)
        self.assertEqual(result["parsed_record_count"], 1)
        self.assertEqual(result["asn_records"][0]["description"], "AINET-AS60 - American Information Network, US")


    def test_keeps_asn_tokens_inside_description_as_plain_text(self):
        html = b"<body><tr><td>AS6981</td><td>AS11456 - Windstream Communications LLC, US</td></tr></body>"
        result = parse_potaroo_asnames(html)
        self.assertEqual(result["parsed_record_count"], 1)
        self.assertEqual(result["asn_records"][0]["asn"], 6981)
        self.assertEqual(result["asn_records"][0]["description"], "AS11456 - Windstream Communications LLC, US")

    def test_rejects_empty_document(self):
        with self.assertRaisesRegex(ValueError, "no ASN records found"):
            parse_potaroo_asnames(b"<html><body>No records</body></html>")

    def test_rejects_invalid_utf8(self):
        with self.assertRaisesRegex(ValueError, "not valid UTF-8"):
            parse_potaroo_asnames(b"\xff\xfe\xfa")

    def test_rejects_asn_zero(self):
        with self.assertRaisesRegex(ValueError, "outside the valid 32-bit"):
            parse_potaroo_asnames(b"<body>AS0 Reserved ASN, ZZ</body>")

    def test_rejects_asn_above_32_bit_range(self):
        with self.assertRaisesRegex(ValueError, "outside the valid 32-bit"):
            parse_potaroo_asnames(b"<body>AS4294967296 Invalid ASN, ZZ</body>")

    def test_rejects_empty_description(self):
        with self.assertRaisesRegex(ValueError, "empty description"):
            parse_potaroo_asnames(b"<body>AS64500</body>")

    def test_rejects_conflicting_duplicate(self):
        html = b"<body>AS64500 First Network, US<br>AS64500 Different Network, GB</body>"
        with self.assertRaisesRegex(ValueError, "conflicting duplicate"):
            parse_potaroo_asnames(html)

    def test_deduplicates_identical_duplicate(self):
        html = b"<body>AS64500 Same Network, US<br>AS64500 Same Network, US</body>"
        result = parse_potaroo_asnames(html)
        self.assertEqual(result["parsed_record_count"], 1)


if __name__ == "__main__":
    unittest.main()
