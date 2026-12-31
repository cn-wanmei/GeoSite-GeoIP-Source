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
