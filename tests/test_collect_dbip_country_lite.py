import gzip
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from collect_dbip_country_lite import ATTRIBUTION, analyze_csv, collect  # noqa: E402

CSV = (b"1.0.0.0,1.0.0.255,AU\n1.0.1.0,1.0.3.255,CN\n"
       b"2001:db8::,2001:db8::ffff,ZZ\n")
LICENSE = b"Attribution 4.0 International\nCreative Commons fixture\n"


def fixture_root(base: Path) -> Path:
    root = base / "repo"
    (root / "manifests").mkdir(parents=True)
    (root / "manifests" / "upstream-sources.json").write_text(json.dumps({
        "catalog_version": "1.1.0", "generated_at": "2027-01-01T00:00:00Z",
        "sources": [{
            "source_id": "geoip.dbip.lite", "dataset_kind": "geoip",
            "repository": "DB-IP official download portal", "ref": "2026-12",
            "commit_sha": None, "path": "old", "license": "CC-BY-4.0",
            "license_status": "approved-with-obligations",
            "reason": "fixture", "collection_mode": "controlled-fetch-with-attribution",
            "storage": {"kind": "metadata-only", "locator": None,
                        "visibility": "private",
                        "retention": "temporary-processing-only"},
        }],
    }) + "\n\n", encoding="utf-8")
    (root / "DEVELOPMENT_LOG.md").write_text("# log\n", encoding="utf-8")
    return root


class CollectDbipTests(unittest.TestCase):
    def run_collect(self, base: Path, csv_data: bytes = CSV, **overrides):
        root = fixture_root(base)
        gz = base / "dbip.csv.gz"
        gz.write_bytes(gzip.compress(csv_data, mtime=0))
        lic = base / "LICENSE.txt"
        lic.write_bytes(LICENSE)
        kwargs = {
            "expected_records": 3,
            "expected_md5": hashlib.md5(csv_data).hexdigest(),
            "expected_sha1": hashlib.sha1(csv_data).hexdigest(),
        }
        kwargs.update(overrides)
        result = collect(gz, lic, root, "2027-01-02T00:00:00Z", **kwargs)
        return root, gz, lic, result

    def test_collect_archives_and_registers_attribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, gz, lic, result = self.run_collect(Path(tmp))
            self.assertFalse(result["already_collected"])
            self.assertEqual(result["counts"]["record_count"], 3)
            self.assertEqual(result["counts"]["cidr_count"], 1 + 2 + 1)
            target = root / "sources/geoip/dbip/country-lite/2027-01"
            self.assertTrue((target / "dbip-country-lite-2027-01.csv.gz").is_file())
            manifest = json.loads(
                (target / "UPSTREAM_MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["license"], "CC-BY-4.0")
            self.assertEqual(manifest["attribution"], ATTRIBUTION)
            self.assertIn("DB-IP", (target / "UPSTREAM_NOTICE.md")
                          .read_text(encoding="utf-8"))
            catalog = json.loads((root / "manifests/upstream-sources.json")
                                 .read_text(encoding="utf-8"))
            entry = catalog["sources"][0]
            self.assertEqual(entry["ref"], "2027-01")
            self.assertEqual(entry["required_attribution"], ATTRIBUTION)
            self.assertEqual(entry["storage"]["kind"], "git")
            detail = json.loads((root / "manifests/file-level"
                                 / "geoip.dbip-country-lite.2027-01.json")
                                .read_text(encoding="utf-8"))
            self.assertTrue(
                detail["collection_policy"]["public_distribution_allowed"])
            self.assertEqual(
                detail["collection_policy"]["required_attribution"],
                ATTRIBUTION)
            # Idempotent rerun.
            again = collect(gz, lic, root, "2027-01-02T01:00:00Z",
                            expected_records=3,
                            expected_md5=hashlib.md5(CSV).hexdigest(),
                            expected_sha1=hashlib.sha1(CSV).hexdigest())
            self.assertTrue(again["already_collected"])

    def test_official_checksum_mismatch_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(SystemExit, "official MD5 mismatch"):
                self.run_collect(Path(tmp), expected_md5="0" * 32)

    def test_overlap_and_bad_country_refused(self):
        with self.assertRaisesRegex(SystemExit, "overlaps"):
            analyze_csv(b"1.0.0.0,1.0.0.255,AU\n1.0.0.128,1.0.1.255,CN\n")
        with self.assertRaisesRegex(SystemExit, "invalid country_code"):
            analyze_csv(b"1.0.0.0,1.0.0.255,AUS\n")


if __name__ == "__main__":
    unittest.main()
