"""Guard: ipverse Git-tree slimming (2027-01-02, user-approved).

Current ipverse pins live only in immutable Release r2 assets; the
superseded legacy-pin Git-tree copies and legacy manifest JSONL were
removed from the current tree (history not rewritten, Releases kept).
This guard asserts the recovery manifest stays consistent with the
catalog and the summary JSON kept in Git, that no ipverse snapshot
directory or manifest JSONL re-enters the tree, and that the pilot
samples validate-manifest CI depends on are still present.
"""
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_git_large_additions import evaluate_additions  # noqa: E402

RECOVERY = json.loads(
    (ROOT / "manifests/ipverse-recovery-manifest.json").read_text(encoding="utf-8"))
CATALOG = json.loads(
    (ROOT / "manifests/upstream-sources.json").read_text(encoding="utf-8"))
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SAMPLES = {
    "sources/geoip/ipverse/as-ip-blocks/as/1234/aggregated.json",
    "sources/geoip/ipverse/country-ip-blocks/country/ad/aggregated.json",
    "sources/geoip/ipverse/geo-ip-blocks/country/ad/ad.json",
}


class IpverseSlimGuardTests(unittest.TestCase):
    def test_recovery_manifest_matches_catalog_and_summaries(self):
        self.assertEqual(RECOVERY["schema"], "ipverse-recovery-manifest/1")
        self.assertTrue(HEX40.match(RECOVERY["pre_removal_commit"]))
        self.assertTrue(RECOVERY["recovery_current_pin"])
        self.assertTrue(RECOVERY["recovery_legacy_pin"])
        catalog = {s["source_id"]: s for s in CATALOG["sources"]}
        self.assertEqual(len(RECOVERY["products"]), 4)
        for prod in RECOVERY["products"]:
            entry = catalog[prod["source_id"]]
            self.assertEqual(entry["commit_sha"], prod["pin"])
            self.assertEqual(entry["tree_sha"], prod["tree_sha"])
            self.assertEqual(entry["license_status"], "approved")
            self.assertEqual(entry["storage"]["kind"], "github-release")
            self.assertEqual(
                entry["storage"]["locator"],
                f"{prod['release_tag']}#{prod['asset_name']}")
            self.assertTrue(HEX64.match(prod["asset_sha256"]))
            self.assertTrue(HEX64.match(prod["manifest_jsonl_sha256"]))
            summary_path = ROOT / prod["summary_in_git"]
            summary_bytes = summary_path.read_bytes()
            self.assertEqual(
                hashlib.sha256(summary_bytes).hexdigest(),
                prod["summary_sha256"], prod["product"])
            summary = json.loads(summary_bytes)
            self.assertEqual(summary["commit_sha"], prod["pin"])
            self.assertEqual(summary["tree_sha"], prod["tree_sha"])
            self.assertEqual(summary["data_file_count"], prod["data_file_count"])
            self.assertEqual(summary["data_total_bytes"], prod["data_total_bytes"])
            self.assertEqual(summary["manifest_bytes"], prod["manifest_bytes"])
            # Legacy summary stays (historical record + archived
            # recovery workflow skip marker); legacy data is gone.
            self.assertTrue((ROOT / prod["legacy"]["summary_kept_in_git"]).is_file())
            self.assertFalse((ROOT / prod["legacy"]["removed_path"]).exists())
            self.assertFalse(
                (ROOT / prod["legacy"]["manifest_jsonl_removed_path"]).exists())

    def test_no_ipverse_snapshot_or_jsonl_in_tree(self):
        base = ROOT / "sources/geoip/ipverse"
        remaining = {
            str(p.relative_to(ROOT)) for p in base.rglob("*") if p.is_file()}
        self.assertEqual(remaining, SAMPLES)
        for product_dir in base.iterdir():
            for child in product_dir.iterdir():
                self.assertIsNone(
                    HEX40.match(child.name),
                    f"ipverse snapshot dir re-entered Git tree: {child}")
        jsonl = list((ROOT / "manifests/generated/geoip/ipverse").rglob("*.jsonl"))
        self.assertEqual(jsonl, [])

    def test_large_additions_gate_rejects_ipverse_reentry(self):
        pin = "0" * 40
        for path in (
            f"sources/geoip/ipverse/country-ip-blocks/{pin}/country/ad/ad.json",
            f"manifests/generated/geoip/ipverse/as-ip-blocks/{pin}.jsonl",
        ):
            self.assertTrue(evaluate_additions([(path, 100)]), path)
        # Pilot samples and summary JSON remain allowed.
        self.assertEqual(evaluate_additions(
            [("sources/geoip/ipverse/country-ip-blocks/country/ad/aggregated.json", 732)]), [])


if __name__ == "__main__":
    unittest.main()
