import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_ipverse_as_metadata import validate_as_metadata_csv  # noqa: E402


class IpverseAsMetadataCsvTests(unittest.TestCase):
    def test_pinned_sample_fixture_is_valid(self):
        path = ROOT / "tests/fixtures/ipverse-as-metadata-sample.csv"
        errors, count = validate_as_metadata_csv(path)
        self.assertEqual(errors, [])
        self.assertEqual(count, 30)

    def test_rejects_duplicate_asn(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.csv"
            path.write_text(
                "asn,handle,description,country-code\n"
                "64500,TEST,Test Network,US\n"
                "64500,TEST2,Another Network,GB\n",
                encoding="utf-8",
            )
            errors, _ = validate_as_metadata_csv(path)
        self.assertTrue(any("duplicate ASN" in item for item in errors))

    def test_rejects_invalid_country_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid-country.csv"
            path.write_text(
                "asn,handle,description,country-code\n"
                "64500,TEST,Test Network,USA\n",
                encoding="utf-8",
            )
            errors, _ = validate_as_metadata_csv(path)
        self.assertTrue(any("invalid country-code" in item for item in errors))

    def test_rejects_invalid_asn(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid-asn.csv"
            path.write_text(
                "asn,handle,description,country-code\n"
                "4294967296,TEST,Test Network,US\n",
                encoding="utf-8",
            )
            errors, _ = validate_as_metadata_csv(path)
        self.assertTrue(any("asn must be an integer" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
