import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from validate_external_geosite_snapshots import (  # noqa: E402
    SOURCE_LAYOUTS,
    git_blob_sha,
    sha256,
    validate_source_snapshot,
)


class ExternalGeositeSnapshotTests(unittest.TestCase):
    def test_approved_source_layouts_are_explicit_and_unique(self):
        self.assertEqual(len(SOURCE_LAYOUTS), 4)
        self.assertEqual(len(set(SOURCE_LAYOUTS)), 4)
        self.assertEqual(
            SOURCE_LAYOUTS["geosite.gfwlist.gfwlist"]["license_file"],
            "COPYING.txt",
        )

    def test_git_blob_sha_uses_nul_delimited_git_object_header(self):
        payload = b"hello\n"
        expected = subprocess.check_output(
            ["git", "hash-object", "--stdin"],
            input=payload,
        ).decode().strip()
        self.assertEqual(git_blob_sha(payload), expected)

    def test_validates_pinned_snapshot_and_rejects_changed_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            upstream = root / "upstream"
            target = root / "target"
            manifests = root / "file-manifests"
            upstream.mkdir()
            target.mkdir()
            manifests.mkdir()

            subprocess.run(["git", "init", str(upstream)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(upstream), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(upstream), "config", "user.email", "test@example.invalid"], check=True)

            payload = b"||example.com\n"
            license_data = b"GNU LESSER GENERAL PUBLIC LICENSE\n"
            (upstream / "gfwlist.txt").write_bytes(payload)
            (upstream / "COPYING.txt").write_bytes(license_data)
            subprocess.run(["git", "-C", str(upstream), "add", "."], check=True)
            subprocess.run(["git", "-C", str(upstream), "commit", "-m", "fixture"], check=True, capture_output=True)
            commit = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"]).decode().strip()
            blob = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", f"{commit}:gfwlist.txt"]).decode().strip()
            license_blob = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", f"{commit}:COPYING.txt"]).decode().strip()

            (target / "gfwlist.txt").write_bytes(payload)
            (target / "COPYING.txt").write_bytes(license_data)
            (target / "UPSTREAM_NOTICE.md").write_text(
                "GFWList https://github.com/gfwlist/gfwlist LGPL-2.1",
                encoding="utf-8",
            )
            (target / "UPSTREAM_MANIFEST.json").write_text(
                json.dumps({
                    "source_id": "geosite.gfwlist.gfwlist",
                    "upstream_repository": "gfwlist/gfwlist",
                    "commit_sha": commit,
                    "license": "LGPL-2.1",
                    "license_scope": "repository",
                    "license_file": "COPYING.txt",
                    "source_paths": ["gfwlist.txt"],
                    "file_count": 1,
                    "total_bytes": len(payload),
                    "license_blob_sha": license_blob,
                    "license_sha256": sha256(license_data),
                    "license_size_bytes": len(license_data),
                    "files": [{
                        "path": "gfwlist.txt",
                        "git_blob_sha": blob,
                        "sha256": sha256(payload),
                        "size_bytes": len(payload),
                    }],
                }),
                encoding="utf-8",
            )
            (manifests / "gfwlist.json").write_text(
                json.dumps({
                    "source_id": "geosite.gfwlist.gfwlist",
                    "upstream": {"source_path": "gfwlist.txt", "commit_sha": commit},
                    "snapshot": {"tree_or_blob_sha": blob},
                    "artifact": {"sha256": sha256(payload), "size_bytes": len(payload)},
                    "license_review": {"status": "approved"},
                }),
                encoding="utf-8",
            )
            catalog = {"sources": [{
                "source_id": "geosite.gfwlist.gfwlist",
                "repository": "gfwlist/gfwlist",
                "commit_sha": commit,
                "path": "gfwlist.txt",
                "license": "LGPL-2.1",
                "license_status": "approved",
                "license_scope": "repository",
                "license_file": "COPYING.txt",
                "collection_mode": "immutable-git-snapshot",
            }]}

            result = validate_source_snapshot(
                "geosite.gfwlist.gfwlist",
                upstream,
                target,
                catalog,
                manifests,
            )
            self.assertEqual(result["file_count"], 1)
            self.assertEqual(result["total_bytes"], len(payload))

            (target / "gfwlist.txt").write_bytes(b"tampered\n")
            with self.assertRaisesRegex(ValueError, "archived bytes differ"):
                validate_source_snapshot(
                    "geosite.gfwlist.gfwlist",
                    upstream,
                    target,
                    catalog,
                    manifests,
                )


if __name__ == "__main__":
    unittest.main()
