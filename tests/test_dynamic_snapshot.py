import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_dynamic_snapshot import calculate_snapshot_id, validate_snapshot


SCHEMA = json.loads((ROOT / "schemas" / "dynamic-input-snapshot.schema.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))


def make_snapshot():
    snapshot = {
        "schema_version": "1.0.0",
        "snapshot_id": "0" * 64,
        "build_id": "metadata-only-test-build",
        "captured_at": "2026-12-31T10:00:00Z",
        "generator": {
            "repository": "cn-wanmei/GeoSite-GeoIP-Source",
            "commit_sha": "a" * 40,
            "config_sha256": "b" * 64,
            "toolchain": {"python": "3.12"}
        },
        "inputs": [
            {
                "source_id": "geoip.china-operator-ip.rir.apnic",
                "source_kind": "rir-delegated",
                "discovery_url": "https://ftp.apnic.net/stats/apnic/delegated-apnic-extended-latest",
                "resolved_url": None,
                "upstream_snapshot_at": None,
                "etag": None,
                "last_modified": None,
                "content_length": None,
                "sha256": None,
                "sha256_status": "not-yet-collected",
                "license_status_at_capture": "review",
                "collection_mode": "metadata-only",
                "dependency_source_ids": [],
                "metadata": {
                    "registry": "apnic",
                    "serial": 20261231,
                    "records": 123456,
                    "startdate": "19830101",
                    "enddate": "20261231",
                    "utc_offset": "+0000",
                    "status_counts": {"allocated": 100, "assigned": 20}
                }
            }
        ]
    }
    snapshot["snapshot_id"] = calculate_snapshot_id(snapshot)
    return snapshot


class DynamicSnapshotTests(unittest.TestCase):
    def test_valid_rir_metadata_only_snapshot(self):
        snapshot = make_snapshot()
        self.assertEqual(validate_snapshot(snapshot, SCHEMA, CATALOG), [])

    def test_unknown_source_id_is_rejected(self):
        snapshot = make_snapshot()
        snapshot["inputs"][0]["source_id"] = "geoip.unknown.registry"
        snapshot["snapshot_id"] = calculate_snapshot_id(snapshot)
        errors = validate_snapshot(snapshot, SCHEMA, CATALOG)
        self.assertTrue(any("absent from source catalog" in error for error in errors))

    def test_review_source_cannot_use_controlled_fetch(self):
        snapshot = make_snapshot()
        item = snapshot["inputs"][0]
        item["collection_mode"] = "controlled-fetch"
        item["content_length"] = 10
        item["sha256"] = "c" * 64
        item["sha256_status"] = "verified"
        snapshot["snapshot_id"] = calculate_snapshot_id(snapshot)
        errors = validate_snapshot(snapshot, SCHEMA, CATALOG)
        self.assertTrue(any("requires metadata-only" in error for error in errors))

    def test_metadata_only_cannot_claim_content_hash(self):
        snapshot = make_snapshot()
        item = snapshot["inputs"][0]
        item["sha256"] = "c" * 64
        snapshot["snapshot_id"] = calculate_snapshot_id(snapshot)
        errors = validate_snapshot(snapshot, SCHEMA, CATALOG)
        self.assertTrue(any("not of type" in error and "null" in error for error in errors), errors)

    def test_snapshot_id_is_recomputed(self):
        snapshot = make_snapshot()
        snapshot["snapshot_id"] = "f" * 64
        errors = validate_snapshot(snapshot, SCHEMA, CATALOG)
        self.assertTrue(any("snapshot_id mismatch" in error for error in errors))

    def test_duplicate_source_id_is_rejected(self):
        snapshot = make_snapshot()
        snapshot["inputs"].append(copy.deepcopy(snapshot["inputs"][0]))
        snapshot["snapshot_id"] = calculate_snapshot_id(snapshot)
        errors = validate_snapshot(snapshot, SCHEMA, CATALOG)
        self.assertTrue(any("duplicate source_id" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
