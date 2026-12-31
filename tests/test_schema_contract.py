import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas" / "source-manifest.schema.json").read_text(encoding="utf-8"))


class SourceManifestSchemaTests(unittest.TestCase):
    def test_non_git_live_feed_can_be_recorded_without_fake_commit_sha(self):
        entry = {
            "schema_version": "1.0.0",
            "source_id": "geoip.cloudflare-prefixes",
            "dataset_kind": "ip-prefix",
            "upstream": {
                "repository": "Cloudflare official IP ranges",
                "web_url": "https://www.cloudflare.com/ips/",
                "web_file_url": "https://www.cloudflare.com/ips-v4",
                "ref_type": "live-feed",
                "ref_name": "live-feed",
                "commit_sha": None,
                "source_path": "https://www.cloudflare.com/ips-v4",
                "upstream_default_branch": None,
                "content_format": "text/cidr",
                "upstream_license_file": None
            },
            "snapshot": {
                "immutable": False,
                "captured_at": "2026-12-31T08:00:00Z",
                "tree_or_blob_sha": None,
                "etag": None,
                "last_modified": None
            },
            "artifact": {
                "artifact_type": "reference-only",
                "file_name": None,
                "sha256": None,
                "sha256_status": "not-yet-collected",
                "size_bytes": None,
                "content_retention": "reference-only"
            },
            "provenance": [],
            "license_review": {
                "status": "review",
                "declared_license": None,
                "license_scope": "unknown",
                "evidence_urls": ["https://www.cloudflare.com/ips/"],
                "obligations": [],
                "review_notes": "Official feed identified; redistribution terms still under review.",
                "reviewed_at": "2026-12-31"
            },
            "collection_policy": {
                "fetch_allowed": False,
                "retain_allowed": False,
                "public_distribution_allowed": False,
                "retention_days": None,
                "required_attribution": None,
                "policy_notes": "Metadata-only until redistribution terms are confirmed."
            },
            "tags": ["cloudflare", "official-feed"]
        }
        validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
        errors = list(validator.iter_errors(entry))
        self.assertEqual(errors, [], [error.message for error in errors])


    def test_dbip_official_checksums_scope_is_decompressed_payload(self):
        manifest = json.loads(
            (ROOT / "manifests" / "file-level" / "geoip.dbip-country-lite.2026-12.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["artifact"]["checksums_scope"], "decompressed-payload")
        self.assertEqual(manifest["artifact"]["decompressed_payload"]["sha256"], "83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d")
        self.assertEqual(manifest["artifact"]["decompressed_payload"]["size_bytes"], 8412283)
        validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
        errors = list(validator.iter_errors(manifest))
        self.assertEqual(errors, [], [error.message for error in errors])

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(SCHEMA)


if __name__ == "__main__":
    unittest.main()
