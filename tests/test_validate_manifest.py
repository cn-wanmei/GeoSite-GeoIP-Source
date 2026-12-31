import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_manifest import validate_catalog, validate_manifest_entry  # noqa: E402


SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": [
        "schema_version", "source_id", "dataset_kind", "upstream",
        "snapshot", "artifact", "license_review", "collection_policy"
    ],
    "properties": {
        "schema_version": {"const": "1.0.0"},
        "source_id": {"type": "string"},
        "dataset_kind": {"enum": ["geosite", "geoip", "asn", "ip-prefix", "metadata", "generator-config", "generated-artifact", "implementation-reference"]},
        "upstream": {"type": "object"},
        "snapshot": {"type": "object"},
        "artifact": {"type": "object"},
        "license_review": {"type": "object"},
        "collection_policy": {"type": "object"}
    }
}


def manifest(status="approved", public=False, obligations=None):
    return {
        "schema_version": "1.0.0",
        "source_id": "test.dbip.lite",
        "dataset_kind": "geoip",
        "upstream": {},
        "snapshot": {},
        "artifact": {},
        "license_review": {
            "status": status,
            "obligations": obligations or [],
        },
        "collection_policy": {
            "public_distribution_allowed": public,
        },
    }


class ManifestValidationTests(unittest.TestCase):
    def test_review_cannot_be_public(self):
        errors = validate_manifest_entry(manifest("review", True), SCHEMA)
        self.assertTrue(any("cannot allow public distribution" in item for item in errors))

    def test_restricted_cannot_be_public(self):
        errors = validate_manifest_entry(manifest("restricted", True), SCHEMA)
        self.assertTrue(any("restricted sources" in item for item in errors))

    def test_approved_with_obligations_requires_obligations(self):
        errors = validate_manifest_entry(manifest("approved-with-obligations", False), SCHEMA)
        self.assertTrue(any("requires at least one" in item for item in errors))

    def test_approved_with_obligations_accepts_recorded_obligation(self):
        errors = validate_manifest_entry(
            manifest("approved-with-obligations", False, ["Provide DB-IP attribution"]),
            SCHEMA,
        )
        self.assertEqual(errors, [])

    def test_catalog_rejects_duplicate_source_ids(self):
        catalog = {
            "sources": [
                {"source_id": "same", "license_status": "review", "collection_mode": "metadata-only"},
                {"source_id": "same", "license_status": "review", "collection_mode": "metadata-only"},
            ]
        }
        errors = validate_catalog(catalog)
        self.assertTrue(any("duplicate source_id" in item for item in errors))

    def test_catalog_restricted_requires_metadata_only(self):
        catalog = {
            "sources": [
                {"source_id": "restricted.source", "license_status": "restricted", "collection_mode": "download"}
            ]
        }
        errors = validate_catalog(catalog)
        self.assertTrue(any("metadata-only" in item for item in errors))


    def test_catalog_accepts_resolved_dependency_source_ids(self):
        catalog = {
            "sources": [
                {"source_id": "parent", "license_status": "review", "collection_mode": "metadata-only", "dependency_source_ids": ["input"]},
                {"source_id": "input", "license_status": "review", "collection_mode": "metadata-only"},
            ]
        }
        self.assertEqual(validate_catalog(catalog), [])

    def test_catalog_rejects_unknown_dependency_source_id(self):
        catalog = {
            "sources": [
                {"source_id": "parent", "license_status": "review", "collection_mode": "metadata-only", "dependency_source_ids": ["missing"]}
            ]
        }
        errors = validate_catalog(catalog)
        self.assertTrue(any("unknown dependency_source_id" in item for item in errors))

    def test_catalog_rejects_dependency_cycles(self):
        catalog = {
            "sources": [
                {"source_id": "a", "license_status": "review", "collection_mode": "metadata-only", "dependency_source_ids": ["b"]},
                {"source_id": "b", "license_status": "review", "collection_mode": "metadata-only", "dependency_source_ids": ["a"]},
            ]
        }
        errors = validate_catalog(catalog)
        self.assertTrue(any("dependency cycle" in item for item in errors))

    def test_catalog_rejects_less_restrictive_parent_than_dependency(self):
        catalog = {
            "sources": [
                {"source_id": "parent", "license_status": "approved", "collection_mode": "public", "dependency_source_ids": ["input"]},
                {"source_id": "input", "license_status": "review", "collection_mode": "metadata-only"},
            ]
        }
        errors = validate_catalog(catalog)
        self.assertTrue(any("less restrictive than dependency" in item for item in errors))

if __name__ == "__main__":
    unittest.main()


class LivePrefixFeedCatalogRegressionTests(unittest.TestCase):
    def test_google_and_fastly_feeds_are_separate_and_review_only(self):
        import json

        catalog = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))
        sources = {item["source_id"]: item for item in catalog["sources"]}

        self.assertEqual(
            set(sources["geoip.google-prefixes"]["dependency_source_ids"]),
            {"geoip.google-prefixes.goog", "geoip.google-prefixes.cloud"},
        )
        self.assertEqual(sources["geoip.google-prefixes.goog"]["path"], "https://www.gstatic.com/ipranges/goog.json")
        self.assertEqual(sources["geoip.google-prefixes.cloud"]["path"], "https://www.gstatic.com/ipranges/cloud.json")
        self.assertEqual(sources["geoip.fastly-prefixes"]["path"], "https://api.fastly.com/public-ip-list")
        self.assertEqual(sources["geoip.fastly-agent-relay-prefixes"]["path"], "https://ip-geolocation.fastly.com/agent-relay")

        protected_ids = {
            "geoip.google-prefixes",
            "geoip.google-prefixes.goog",
            "geoip.google-prefixes.cloud",
            "geoip.fastly-prefixes",
            "geoip.fastly-agent-relay-prefixes",
            "geoip.cloudflare-prefixes",
            "geoip.telegram-prefixes",
            "geoip.tor-exit-list",
        }
        for source_id in protected_ids:
            with self.subTest(source_id=source_id):
                self.assertEqual(sources[source_id]["license_status"], "review")
                self.assertEqual(sources[source_id]["collection_mode"], "metadata-only")

        self.assertEqual(sources["geoip.cloudflare-prefixes"]["path"], "https://www.cloudflare.com/ips-v4 and https://www.cloudflare.com/ips-v6")
        self.assertEqual(sources["geoip.telegram-prefixes"]["path"], "https://core.telegram.org/resources/cidr.txt")
        self.assertEqual(sources["geoip.tor-exit-list"]["path"], "https://check.torproject.org/torbulkexitlist")



class IpverseCc0DatasetRegressionTests(unittest.TestCase):
    def test_ipverse_cc0_datasets_are_pinned_and_scope_limited(self):
        import json

        catalog = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))
        sources = {item["source_id"]: item for item in catalog["sources"]}
        expected = {
            "geoip.ipverse.country-ip-blocks": "69be18f77c1e71c7875682ed4cd3702bb324109a",
            "geoip.ipverse.geo-ip-blocks": "3111af18fd633592809f0610378d726c6c9f7bc1",
            "geoip.ipverse.as-ip-blocks": "5e04faf85910a460da324ac2fae514f890fc7d22",
            "geoip.ipverse.as-metadata": "88e788704a02e73521e64e092fc576ba3fd24787",
        }
        for source_id, commit_sha in expected.items():
            with self.subTest(source_id=source_id):
                source = sources[source_id]
                self.assertEqual(source["commit_sha"], commit_sha)
                self.assertEqual(source["license_status"], "approved")
                self.assertIn("CC0-1.0", source["license"])
                expected_scope = "repository" if source_id == "geoip.ipverse.geo-ip-blocks" else "dataset"
                self.assertEqual(source["license_scope"], expected_scope)
                self.assertEqual(source["collection_mode"], "cc0-dataset-snapshot")
                self.assertEqual(len(source["evidence_urls"]), 2)
                self.assertTrue(all(commit_sha in url for url in source["evidence_urls"]))

        bot = sources.get("geoip.ipverse.bot-ip-blocks")
        if bot is not None:
            self.assertEqual(bot["license_status"], "review")
            self.assertEqual(bot["collection_mode"], "metadata-only")


class GeositeUpstreamLicenseRegressionTests(unittest.TestCase):
    def test_v2fly_pinned_repository_license_is_approved_with_attribution(self):
        import json
        catalog = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))
        source = next(x for x in catalog["sources"] if x["source_id"] == "geosite.v2fly.domain-list-community")
        self.assertEqual(source["commit_sha"], "a54b319844636541ebe75d7b0d35cf390cd631a6")
        self.assertEqual(source["license"], "MIT")
        self.assertEqual(source["license_status"], "approved")
        self.assertEqual(source["license_scope"], "repository")
        self.assertEqual(source["collection_mode"], "immutable-git-snapshot")
        self.assertTrue(any(url.endswith("/LICENSE") for url in source["evidence_urls"]))
        self.assertIn("v2fly/domain-list-community", source["required_attribution"])


class MetaCubeXExternalGeositeSourceTests(unittest.TestCase):
    def test_approved_meta_geosite_external_inputs_are_archived_unchanged(self):
        import hashlib
        import json

        catalog = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))
        sources = {item["source_id"]: item for item in catalog["sources"]}
        expected = {
            "geosite.felixonmars.dnsmasq-china-list": {
                "commit": "cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f",
                "license": "WTFPL",
                "files": [
                    "accelerated-domains.china.conf",
                    "google.china.conf",
                    "apple.china.conf",
                ],
                "root": "sources/geosite/felixonmars/dnsmasq-china-list",
            },
            "geosite.gfwlist.gfwlist": {
                "commit": "5655e711d6ee48678d03e12865d22b0d8c908e2f",
                "license": "LGPL-2.1",
                "files": ["gfwlist.txt"],
                "root": "sources/geosite/gfwlist/gfwlist",
            },
            "geosite.crazy-max.windows-spy-blocker": {
                "commit": "87266541e57a5f4332d8fd939f2a03675566e17c",
                "license": "MIT",
                "files": [
                    "data/hosts/spy.txt",
                    "data/hosts/update.txt",
                    "data/hosts/extra.txt",
                ],
                "root": "sources/geosite/crazy-max/WindowsSpyBlocker",
            },
        }
        for source_id, spec in expected.items():
            with self.subTest(source_id=source_id):
                source = sources[source_id]
                self.assertEqual(source["commit_sha"], spec["commit"])
                self.assertEqual(source["license"], spec["license"])
                self.assertEqual(source["license_status"], "approved")
                self.assertEqual(source["license_scope"], "repository")
                manifest_path = ROOT / spec["root"] / "UPSTREAM_MANIFEST.json"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                self.assertEqual(manifest["commit_sha"], spec["commit"])
                self.assertEqual(manifest["license"], spec["license"])
                self.assertEqual(manifest["file_count"], len(spec["files"]))
                self.assertTrue((ROOT / spec["root"] / manifest["license_file"]).is_file())
                for rel in spec["files"]:
                    path = ROOT / spec["root"] / rel
                    payload = path.read_bytes()
                    git_blob = hashlib.sha1(
                        b"blob " + str(len(payload)).encode("ascii") + b"\\0" + payload
                    ).hexdigest()
                    row = next(item for item in manifest["files"] if item["path"] == rel)
                    self.assertEqual(row["git_blob_sha"], git_blob)
                    self.assertEqual(row["sha256"], hashlib.sha256(payload).hexdigest())
                    self.assertEqual(row["size_bytes"], len(payload))
                    file_manifest = ROOT / "manifests" / "file-level" / (
                        source_id + "." + rel.replace("/", "_") + ".json"
                    )
                    detail = json.loads(file_manifest.read_text(encoding="utf-8"))
                    self.assertEqual(detail["dataset_kind"], "geosite")
                    self.assertEqual(detail["license_review"]["status"], "approved")
                    self.assertTrue(detail["collection_policy"]["public_distribution_allowed"])
                    self.assertIn(source_id.split(".", 1)[1].split(".", 1)[0], detail["collection_policy"]["required_attribution"])

    def test_unlicensed_and_aggregated_external_inputs_remain_review(self):
        import json
        catalog = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))
        sources = {item["source_id"]: item for item in catalog["sources"]}
        self.assertEqual(sources["geosite.xishang0128.rules"]["license_status"], "review")
        self.assertEqual(sources["geosite.xiu2.trackers-list-collection"]["license_status"], "review")
        self.assertIn("geosite.xishang0128.rules", sources["geosite.metacubex.meta-rules-dat-config"]["dependency_source_ids"])
        self.assertIn("geosite.xiu2.trackers-list-collection", sources["geosite.metacubex.meta-rules-dat-config"]["dependency_source_ids"])
