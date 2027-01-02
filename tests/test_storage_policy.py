"""Storage policy guards (adopted 2027-01-02, docs/STORAGE_POLICY.md).

Covers manifest schema 1.1.0 storage field (kind/locator/visibility/
retention), backward compatibility with 1.0.0 entries, the
review/restricted/blocked -> private/metadata-only gate, the
approved-only public Release rule, truthful legacy registration of
stock Git data, and the stop-new-large-Git-additions gate.
Public summary only: counts and policy outcomes, no internal detail.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_git_large_additions import (  # noqa: E402
    GIT_NEW_FILE_MAX_BYTES,
    MAX_ADDED_SOURCE_FILES,
    evaluate_additions,
)
from validate_manifest import validate_catalog, validate_manifest_entry, validate_storage  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas" / "source-manifest.schema.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "manifests" / "upstream-sources.json").read_text(encoding="utf-8"))


def entry(status="approved", storage=None, version="1.1.0", size=None):
    item = {
        "schema_version": version,
        "source_id": "test.example.source",
        "dataset_kind": "geosite",
        "upstream": {
            "repository": "example/repo",
            "web_url": "https://example.invalid/repo",
            "ref_type": "commit",
            "ref_name": "main",
            "commit_sha": "0" * 40,
            "source_path": "data/example",
        },
        "snapshot": {
            "immutable": True,
            "captured_at": "2027-01-02T00:00:00Z",
            "tree_or_blob_sha": "1" * 40,
        },
        "artifact": {"artifact_type": "raw-source-file", "sha256_status": "verified"},
        "license_review": {
            "status": status,
            "declared_license": "MIT",
            "evidence_urls": [],
            "obligations": ["attribution"] if status == "approved-with-obligations" else [],
            "review_notes": "test",
        },
        "collection_policy": {
            "fetch_allowed": True,
            "retain_allowed": True,
            "public_distribution_allowed": False,
            "policy_notes": "test; public export closed",
        },
    }
    if size is not None:
        item["artifact"]["size_bytes"] = size
    if storage is not None:
        item["storage"] = storage
    return item


GIT = {"kind": "git", "locator": "sources/geosite/example", "visibility": "public",
       "retention": "retain-immutable"}
RELEASE = {"kind": "github-release", "locator": "data-example-20270102#example.tar.zst",
           "visibility": "public", "retention": "retain-immutable"}
PRIVATE_OBJECT = {"kind": "object-storage", "locator": "review/example/20270102.tar.zst",
                  "visibility": "private", "retention": "retain-immutable"}
METADATA_ONLY = {"kind": "metadata-only", "locator": None, "visibility": "private",
                 "retention": "metadata-only"}


class SchemaStorageTests(unittest.TestCase):
    def test_legacy_1_0_0_without_storage_still_valid(self):
        self.assertEqual(validate_manifest_entry(entry(version="1.0.0"), SCHEMA), [])

    def test_1_1_0_requires_storage(self):
        errors = validate_manifest_entry(entry(version="1.1.0"), SCHEMA)
        self.assertTrue(any("storage" in e for e in errors))

    def test_storage_requires_1_1_0(self):
        errors = validate_manifest_entry(entry(version="1.0.0", storage=dict(GIT)), SCHEMA)
        self.assertTrue(errors)

    def test_approved_git_and_release_valid(self):
        self.assertEqual(validate_manifest_entry(entry(storage=dict(GIT)), SCHEMA), [])
        self.assertEqual(validate_manifest_entry(entry(storage=dict(RELEASE)), SCHEMA), [])


class StorageGateTests(unittest.TestCase):
    def test_review_must_be_private_or_metadata_only(self):
        for storage in (RELEASE, GIT, {**PRIVATE_OBJECT, "visibility": "public"}):
            errors = validate_storage(storage, "review")
            self.assertTrue(errors, storage)
        self.assertEqual(validate_storage(dict(PRIVATE_OBJECT), "review"), [])
        self.assertEqual(validate_storage(dict(METADATA_ONLY), "review"), [])

    def test_review_legacy_git_stock_exception_only(self):
        legacy = {**GIT, "legacy": True}
        self.assertEqual(validate_storage(legacy, "review"), [])
        # The exception never extends to Release/object/artifact storage.
        self.assertTrue(validate_storage({**RELEASE, "legacy": True}, "review"))
        self.assertTrue(validate_storage({**PRIVATE_OBJECT, "legacy": True}, "review"))

    def test_restricted_and_blocked_have_no_public_exception(self):
        legacy = {**GIT, "legacy": True}
        self.assertTrue(validate_storage(legacy, "restricted"))
        self.assertTrue(validate_storage(legacy, "blocked"))
        self.assertTrue(validate_storage(dict(PRIVATE_OBJECT), "blocked"))
        self.assertEqual(validate_storage(dict(METADATA_ONLY), "blocked"), [])
        restricted = {**PRIVATE_OBJECT, "retention": "delete-per-obligations"}
        self.assertEqual(validate_storage(restricted, "restricted"), [])

    def test_release_limited_to_approved(self):
        for status in ("approved-with-obligations", "review", "restricted", "blocked"):
            errors = validate_storage(dict(RELEASE), status)
            self.assertTrue(any("approved" in e for e in errors), status)
        self.assertEqual(validate_storage(dict(RELEASE), "approved"), [])

    def test_locator_hygiene(self):
        for locator in (
            "https://example.invalid/file?token=abc",
            "/absolute/path",
            "../escape",
            "sources/example?signature=abc",
        ):
            errors = validate_storage({**GIT, "locator": locator}, "approved")
            self.assertTrue(errors, locator)
        self.assertTrue(validate_storage({**RELEASE, "locator": "no-asset-separator"}, "approved"))
        self.assertTrue(validate_storage({**METADATA_ONLY, "locator": "somewhere"}, "review"))

    def test_new_large_git_file_rejected_legacy_allowed(self):
        big = GIT_NEW_FILE_MAX_BYTES + 1
        errors = validate_manifest_entry(entry(storage=dict(GIT), size=big), SCHEMA)
        self.assertTrue(any("stop-new-large-files" in e for e in errors))
        legacy = {**GIT, "legacy": True}
        self.assertEqual(
            validate_manifest_entry(entry(storage=legacy, size=big), SCHEMA), [])


class CatalogRegistrationTests(unittest.TestCase):
    def test_catalog_1_1_0_all_sources_registered(self):
        self.assertEqual(CATALOG["catalog_version"], "1.1.0")
        self.assertEqual(validate_catalog(CATALOG), [])
        for source in CATALOG["sources"]:
            self.assertIn("storage", source, source["source_id"])

    def test_stock_git_registered_truthfully(self):
        git_sources = [s for s in CATALOG["sources"] if s["storage"]["kind"] == "git"]
        # 2027-01-02 pin upgrade: sing (review) re-registered metadata-only
        # and ipverse (large approved) re-registered github-release; the
        # remaining Git registrations are the 5 small approved geosite
        # snapshots plus DB-IP Country Lite 2027-01 (CC BY 4.0, 4.2 MiB
        # csv.gz, below the 10 MiB new-file gate, non-legacy) plus
        # Loyalsoldier GEOIP service sets (ten categories:
        # cloudflare/cloudfront/facebook/fastly/google/netflix/
        # private/telegram/tor/twitter, CC-BY-SA-4.0/GPL-3.0 + MaxMind attribution,
        # latest version only, below the gate, non-legacy).
        # Legacy Git bytes of sing old pins are retained untouched;
        # ipverse legacy-pin tree copies were removed from the current
        # tree 2027-01-02 (user-approved slimming, history kept).
        self.assertEqual(len(git_sources), 7)
        for source in git_sources:
            if source["source_id"] in ("geoip.dbip.lite",
                                       "geoip.loyalsoldier.geoip"):
                self.assertFalse(source["storage"].get("legacy", False))
                self.assertEqual(source["license_status"],
                                 "approved-with-obligations")
            else:
                self.assertTrue(source["storage"]["legacy"], source["source_id"])
            self.assertEqual(source["storage"]["visibility"], "public")
            self.assertTrue(source["storage"]["locator"].startswith("sources/"))
        review_git = {s["source_id"] for s in git_sources
                      if s["license_status"] == "review"}
        self.assertEqual(review_git, set())
        sing = [s for s in CATALOG["sources"]
                if s["source_id"].startswith("geosite.sagernet.")]
        self.assertEqual(len(sing), 2)
        for source in sing:
            self.assertEqual(source["storage"]["kind"], "metadata-only")
            self.assertEqual(source["storage"]["visibility"], "private")
            self.assertIsNone(source["storage"]["locator"])
        ipverse = [s for s in CATALOG["sources"]
                   if s["source_id"].startswith("geoip.ipverse.")]
        self.assertEqual(len(ipverse), 4)
        for source in ipverse:
            self.assertEqual(source["license_status"], "approved")
            self.assertEqual(source["storage"]["kind"], "github-release")
            self.assertEqual(source["storage"]["visibility"], "public")
            self.assertIn(source["commit_sha"], source["storage"]["locator"])

    def test_non_stock_sources_are_metadata_only_private(self):
        for source in CATALOG["sources"]:
            if source["storage"]["kind"] == "github-release":
                # Large approved archives only (ipverse CC0 pin upgrade).
                self.assertEqual(source["license_status"], "approved")
                self.assertEqual(source["storage"]["visibility"], "public")
            elif source["storage"]["kind"] != "git":
                self.assertEqual(source["storage"]["kind"], "metadata-only")
                self.assertEqual(source["storage"]["visibility"], "private")
                self.assertIsNone(source["storage"]["locator"])

    def test_catalog_without_storage_rejected_at_1_1_0(self):
        catalog = copy.deepcopy(CATALOG)
        del catalog["sources"][0]["storage"]
        errors = validate_catalog(catalog)
        self.assertTrue(any("storage is required" in e for e in errors))


class GitLargeAdditionsGateTests(unittest.TestCase):
    def test_small_additions_pass(self):
        self.assertEqual(evaluate_additions([("docs/X.md", 100),
                                             ("sources/geosite/a.txt", 100)]), [])

    def test_single_large_file_rejected(self):
        errors = evaluate_additions([("sources/geoip/big.json", GIT_NEW_FILE_MAX_BYTES + 1)])
        self.assertTrue(errors)

    def test_mass_source_additions_rejected(self):
        added = [(f"sources/geoip/f{i}.json", 10)
                 for i in range(MAX_ADDED_SOURCE_FILES + 1)]
        self.assertTrue(evaluate_additions(added))


if __name__ == "__main__":
    unittest.main()
