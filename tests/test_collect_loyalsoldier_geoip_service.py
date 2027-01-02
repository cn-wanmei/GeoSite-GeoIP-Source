"""GEOIP service sets (Loyalsoldier/geoip) collection guards.

Pin: release 202612310016, google 6,733 / netflix 122 / telegram 12
/ twitter 20 = 6,887 CIDRs. CC-BY-SA-4.0 + GPL-3.0 dual license
with MaxMind GeoLite2 attribution; latest-version-only retention
(superseded versions destroyed within 30 days).
"""
import hashlib
import ipaddress
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "sources/geoip/loyalsoldier/service/202612310016"
EXPECTED = {
    "google": (6733, 3036, 3697),
    "netflix": (122, 36, 86),
    "telegram": (12, 8, 4),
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
        self.assertEqual(manifest["total_records"], 6887)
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


if __name__ == "__main__":
    unittest.main()
