"""GEOIP service sets (Loyalsoldier/geoip) collection guards.

Pin: release 202612310016, ten categories (cloudflare 917 /
cloudfront 249 / facebook 124 / fastly 95 / google 6,733 /
netflix 122 / private 28 / telegram 12 / tor 739 / twitter 20)
= 9,039 CIDRs. CC-BY-SA-4.0 + GPL-3.0 dual license
with MaxMind GeoLite2 attribution; latest-version-only retention
(superseded versions destroyed within 30 days).
"""
import hashlib
import importlib.util
import ipaddress
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "sources/geoip/loyalsoldier/service/202612310016"
EXPECTED = {
    "cloudflare": (917, 837, 80),
    "cloudfront": (249, 184, 65),
    "facebook": (124, 80, 44),
    "fastly": (95, 57, 38),
    "google": (6733, 3036, 3697),
    "netflix": (122, 36, 86),
    "private": (28, 16, 12),
    "telegram": (12, 8, 4),
    "tor": (739, 739, 0),
    "twitter": (20, 17, 3),
}


class LoyalsoldierGeoipServiceTests(unittest.TestCase):
    def test_archive_counts_and_canonical_cidrs(self):
        manifest = json.loads(
            (ARCHIVE / "UPSTREAM_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["release"], "202612310016")
        self.assertEqual(manifest["license"],
                         "CC-BY-SA-4.0 AND GPL-3.0-only")
        self.assertEqual(manifest["license_status"],
                         "approved-with-obligations")
        self.assertIn("MaxMind", manifest["attribution"])
        self.assertIn("30", manifest["retention"])
        self.assertEqual(manifest["total_records"], 9039)
        self.assertEqual(manifest["categories"], sorted(EXPECTED))
        self.assertEqual(manifest["file_count"], 10)
        by_category = {f["category"]: f for f in manifest["files"]}
        self.assertEqual(set(by_category), set(EXPECTED))
        for category, (records, v4, v6) in EXPECTED.items():
            data = (ARCHIVE / "text" / f"{category}.txt").read_bytes()
            info = by_category[category]
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             info["sha256"], category)
            lines = [line.strip() for line in
                     data.decode("utf-8").splitlines() if line.strip()]
            self.assertEqual(len(lines), records, category)
            self.assertEqual(len(set(lines)), records, category)
            families = {4: 0, 6: 0}
            for line in lines:
                network = ipaddress.ip_network(line, strict=True)
                self.assertEqual(str(network), line, category)
                families[network.version] += 1
            self.assertEqual((families[4], families[6]), (v4, v6),
                             category)

    def test_both_license_texts_ship(self):
        cc = (ARCHIVE / "LICENSE-CC-BY-SA-4.0.txt").read_text(
            encoding="utf-8")
        gpl = (ARCHIVE / "LICENSE-GPL-3.0.txt").read_text(
            encoding="utf-8")
        self.assertIn("Attribution-ShareAlike 4.0 International", cc)
        self.assertIn("GNU GENERAL PUBLIC LICENSE", gpl)
        notice = (ARCHIVE / "UPSTREAM_NOTICE.md").read_text(
            encoding="utf-8")
        for token in ("CC-BY-SA-4.0", "GPL-3.0", "MaxMind", "30 天",
                      "geoip-service", "geoip-country", "rir-country"):
            self.assertIn(token, notice)

    def test_catalog_decision_and_retention(self):
        catalog = json.loads(
            (ROOT / "manifests/upstream-sources.json").read_text(
                encoding="utf-8"))
        entry = next(s for s in catalog["sources"]
                     if s["source_id"] == "geoip.loyalsoldier.geoip")
        self.assertEqual(entry["license_status"],
                         "approved-with-obligations")
        self.assertEqual(entry["license"],
                         "CC-BY-SA-4.0 AND GPL-3.0-only")
        self.assertEqual(entry["ref"], "202612310016")
        self.assertEqual(entry["storage"]["retention"],
                         "delete-per-obligations")
        self.assertIn("MaxMind", entry["required_attribution"])
        # MaxMind mirror source itself stays restricted.
        maxmind = next(s for s in catalog["sources"]
                       if s["source_id"] == "geoip.maxmind.geolite2")
        self.assertEqual(maxmind["license_status"], "restricted")

    def test_latest_only_archive(self):
        service_root = ARCHIVE.parent
        versions = sorted(p.name for p in service_root.iterdir()
                          if p.is_dir())
        self.assertEqual(versions, ["202612310016"])


    def test_old_four_category_archive_is_topped_up_then_idempotent(self):
        # An archive collected under the original four categories at
        # the same release must be topped up to ten on rerun (not
        # short-circuited), and a further rerun is idempotent.
        spec = importlib.util.spec_from_file_location(
            "collect_loyalsoldier_geoip_service",
            ROOT / "tools/collect_loyalsoldier_geoip_service.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "manifests").mkdir(parents=True)
            catalog = {"sources": [{
                "source_id": tool.SOURCE_ID,
                "license": tool.LICENSE,
                "license_status": "approved-with-obligations",
                "ref": tool.RELEASE}]}
            (root / "manifests/upstream-sources.json").write_text(
                json.dumps(catalog), encoding="utf-8")
            target = root / tool.TARGET_REL
            (target / "text").mkdir(parents=True)
            for category in ("google", "netflix", "telegram",
                             "twitter"):
                shutil.copy(ARCHIVE / "text" / f"{category}.txt",
                            target / "text" / f"{category}.txt")
            (target / "UPSTREAM_MANIFEST.json").write_text(
                "{}", encoding="utf-8")
            input_dir = Path(tmp) / "input"
            input_dir.mkdir()
            for category in EXPECTED:
                shutil.copy(ARCHIVE / "text" / f"{category}.txt",
                            input_dir / f"{category}.txt")
            for name in tool.LICENSE_FILES:
                shutil.copy(ARCHIVE / name, input_dir / name)
            result = tool.collect(input_dir, root,
                                  "2027-01-02T00:00:00Z")
            self.assertFalse(result["already_collected"])
            manifest = json.loads(
                (target / "UPSTREAM_MANIFEST.json").read_text(
                    encoding="utf-8"))
            self.assertEqual(manifest["total_records"], 9039)
            self.assertEqual(manifest["categories"],
                             sorted(EXPECTED))
            for category in EXPECTED:
                self.assertTrue(
                    (target / "text" / f"{category}.txt").is_file(),
                    category)
            log_after_topup = (root / "DEVELOPMENT_LOG.md").read_text(
                encoding="utf-8")
            self.assertIn("扩至十类别", log_after_topup)
            rerun = tool.collect(input_dir, root,
                                 "2027-01-02T00:00:00Z")
            self.assertTrue(rerun["already_collected"])
            self.assertEqual(
                (root / "DEVELOPMENT_LOG.md").read_text(
                    encoding="utf-8"), log_after_topup)


if __name__ == "__main__":
    unittest.main()
