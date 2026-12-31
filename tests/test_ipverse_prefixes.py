import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_ipverse_prefixes import (  # noqa: E402
    validate_asn_dataset,
    validate_country_dataset,
)


class IpversePrefixDatasetTests(unittest.TestCase):
    def test_pinned_country_sample_is_valid(self):
        path = ROOT / "sources/geoip/ipverse/country-ip-blocks/country/ad/aggregated.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(validate_country_dataset(data), [])

    def test_pinned_asn_sample_is_valid(self):
        path = ROOT / "sources/geoip/ipverse/as-ip-blocks/as/1234/aggregated.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(validate_asn_dataset(data), [])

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

    def test_asn_sample_sha256_and_size_match_file_manifest(self):
        import hashlib

        data_path = ROOT / "sources/geoip/ipverse/as-ip-blocks/as/1234/aggregated.json"
        manifest_path = ROOT / "manifests/file-level/geoip.ipverse.as-ip-blocks.as1234-sample.json"
        data = data_path.read_bytes()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256(data).hexdigest(), manifest["artifact"]["sha256"])
        self.assertEqual(len(data), manifest["artifact"]["size_bytes"])
        self.assertEqual(manifest["snapshot"]["tree_or_blob_sha"], "1d6816b716270b9e179e29dd3c976bdcf02a5a54")
