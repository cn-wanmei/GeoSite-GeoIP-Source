import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_ipverse_prefixes import (  # noqa: E402
    validate_asn_dataset,
    validate_country_dataset,
    validate_registration_country_dataset,
)


class IpversePrefixDatasetTests(unittest.TestCase):
    def test_pinned_country_sample_is_valid(self):
        path = ROOT / "sources/geoip/ipverse/country-ip-blocks/country/ad/aggregated.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(validate_country_dataset(data), [])

    def test_pinned_geo_ip_blocks_sample_is_valid(self):
        path = ROOT / "sources/geoip/ipverse/geo-ip-blocks/country/ad/ad.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(validate_registration_country_dataset(data), [])

    def test_geo_ip_blocks_does_not_require_delegation_status(self):
        data = {
            "country": "Andorra",
            "countryCode": "AD",
            "exportMode": "aggregated",
            "prefixes": {"ipv4": [], "ipv6": []},
        }
        self.assertEqual(validate_registration_country_dataset(data), [])
        self.assertTrue(any("delegationStatus" in item for item in validate_country_dataset(data)))

    def test_country_rejects_wrong_family_prefix(self):
        data = {
            "country": "Andorra",
            "countryCode": "AD",
            "delegationStatus": ["allocated"],
            "exportMode": "aggregated",
            "prefixes": {"ipv4": ["2001:db8::/32"], "ipv6": []},
        }
        self.assertTrue(any("wrong address family" in item for item in validate_country_dataset(data)))

    def test_asn_rejects_duplicate_prefix(self):
        data = {
            "asn": 64500,
            "metadata": {"handle": "TEST-AS", "description": "Test"},
            "prefixes": {"ipv4": ["192.0.2.0/24", "192.0.2.0/24"], "ipv6": []},
        }
        self.assertTrue(any("duplicate CIDR" in item for item in validate_asn_dataset(data)))

    def test_asn_rejects_noncanonical_network(self):
        data = {
            "asn": 64500,
            "metadata": {"handle": "TEST-AS", "description": "Test"},
            "prefixes": {"ipv4": ["192.0.2.1/24"], "ipv6": []},
        }
        self.assertTrue(any("canonical CIDR" in item for item in validate_asn_dataset(data)))


class IpverseManifestIntegrityTests(unittest.TestCase):
    def test_country_sample_sha256_and_size_match_file_manifest(self):
        import hashlib

        data_path = ROOT / "sources/geoip/ipverse/country-ip-blocks/country/ad/aggregated.json"
        manifest_path = ROOT / "manifests/file-level/geoip.ipverse.country-ip-blocks.ad-sample.json"
        data = data_path.read_bytes()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256(data).hexdigest(), manifest["artifact"]["sha256"])
        self.assertEqual(len(data), manifest["artifact"]["size_bytes"])
        self.assertEqual(manifest["snapshot"]["tree_or_blob_sha"], "ba8396311b91d61ccad14f54fa2e7006f62038b8")

    def test_geo_ip_blocks_sample_sha256_and_size_match_file_manifest(self):
        import hashlib

        data_path = ROOT / "sources/geoip/ipverse/geo-ip-blocks/country/ad/ad.json"
        manifest_path = ROOT / "manifests/file-level/geoip.ipverse.geo-ip-blocks.ad-sample.json"
        data = data_path.read_bytes()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256(data).hexdigest(), manifest["artifact"]["sha256"])
        self.assertEqual(len(data), manifest["artifact"]["size_bytes"])
        self.assertEqual(manifest["snapshot"]["tree_or_blob_sha"], "dfa1c9e790964701a445405c3a1c8c726a5b9b37")

    def test_as_metadata_full_csv_remains_metadata_only(self):
        manifest_path = ROOT / "manifests/file-level/geoip.ipverse.as-metadata.csv-source.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["artifact"]["artifact_type"], "source-metadata-only")
        self.assertEqual(manifest["artifact"]["sha256_status"], "verified")
        self.assertEqual(manifest["artifact"]["sha256"], "76f3e3e551d6c13ac1589a760ad5ef3f9dfc7aa6e0f37bbcbf644f40be2e9b46")
        self.assertEqual(manifest["artifact"]["content_retention"], "metadata-only")


if __name__ == "__main__":
    unittest.main()
