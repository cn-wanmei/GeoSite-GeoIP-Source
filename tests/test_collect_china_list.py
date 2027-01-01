import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from collect_china_list import SOURCE_ID, collect, count_entries  # noqa: E402

OLD_PIN = "c" * 40
LICENSE_TEXT = (
    "Copyright © 2013 Felix Yan <felixonmars@archlinux.org>\n"
    "terms of the Do What The Fuck You Want To Public License, Version 2,\n\n"
    "            DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE\n"
    "                    Version 2, December 2004\n\n"
    " 0. You just DO WHAT THE FUCK YOU WANT TO.\n"
)
README_TEXT = (
    "dnsmasq-china-list\n==================\n\nLicense\n=======\n\n"
    "Copyright © 2015 Felix Yan\n"
    "terms of the Do What The Fuck You Want To Public License, Version 2,\n"
    "as published by Sam Hocevar. See the LICENSE file for more details.\n"
)
CONF = {
    "accelerated-domains.china.conf": (
        "# comment\n"
        "server=/example.com/114.114.114.114\n"
        "server=/example.cn/114.114.114.114\n"
        "server=/example.com/114.114.114.114\n"
    ),
    "google.china.conf": "server=/google.com/114.114.114.114\n",
    "apple.china.conf": "server=/apple.com/114.114.114.114\n",
}


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True
    ).strip()


class CountEntriesTests(unittest.TestCase):
    def test_counts_entries_unique_and_duplicates(self):
        counts = count_entries(CONF["accelerated-domains.china.conf"].encode())
        self.assertEqual(counts["entry_count"], 3)
        self.assertEqual(counts["unique_domain_count"], 2)
        self.assertEqual(counts["duplicate_domain_entries"], 1)
        self.assertEqual(counts["other_entry_lines"], 0)


class CollectChinaListTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.upstream = base / "upstream"
        self.root = base / "repo"
        self.upstream.mkdir()
        (self.upstream / "LICENSE").write_text(LICENSE_TEXT, encoding="utf-8")
        (self.upstream / "README.md").write_text(README_TEXT, encoding="utf-8")
        for name, text in CONF.items():
            (self.upstream / name).write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.upstream)], check=True)
        git(self.upstream, "config", "user.name", "Test")
        git(self.upstream, "config", "user.email", "test@example.invalid")
        git(self.upstream, "add", ".")
        git(self.upstream, "commit", "-qm", "fixture")
        self.pin = git(self.upstream, "rev-parse", "HEAD")

        target = self.root / "sources/geosite/felixonmars/dnsmasq-china-list"
        target.mkdir(parents=True)
        (self.root / "manifests/file-level").mkdir(parents=True)
        (self.root / "tests").mkdir()
        catalog = {
            "catalog_version": "1.1.0",
            "generated_at": "2026-12-31T00:00:00Z",
            "sources": [{
                "source_id": SOURCE_ID,
                "dataset_kind": "geosite",
                "repository": "felixonmars/dnsmasq-china-list",
                "ref": "master",
                "commit_sha": OLD_PIN,
                "path": ";".join(CONF),
                "license": "WTFPL",
                "license_status": "approved",
                "license_scope": "repository",
                "collection_mode": "immutable-git-snapshot",
                "license_file": "LICENSE",
                "storage": {
                    "kind": "git",
                    "locator": "sources/geosite/felixonmars/dnsmasq-china-list",
                    "visibility": "public",
                    "retention": "retain-immutable",
                    "legacy": True,
                },
            }],
        }
        (self.root / "manifests/upstream-sources.json").write_text(
            json.dumps(catalog, indent=2) + "\n\n", encoding="utf-8"
        )
        for name in CONF:
            detail = {
                "source_id": SOURCE_ID,
                "upstream": {
                    "web_file_url": "old", "ref_name": OLD_PIN,
                    "commit_sha": OLD_PIN, "source_path": name,
                },
                "snapshot": {"captured_at": "old", "tree_or_blob_sha": "0" * 40},
                "artifact": {"sha256": "0" * 64, "size_bytes": 0},
                "license_review": {
                    "status": "approved", "evidence_urls": [],
                    "review_notes": "old", "reviewed_at": "2026-12-31",
                },
            }
            (self.root / "manifests/file-level" / f"{SOURCE_ID}.{name}.json"
             ).write_text(json.dumps(detail, indent=2) + "\n", encoding="utf-8")
        (self.root / "tests/test_validate_manifest.py").write_text(
            f'PIN = "{OLD_PIN}"\n', encoding="utf-8"
        )
        (self.root / "DEVELOPMENT_LOG.md").write_text("# log\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_collect_updates_pin_manifests_and_log(self):
        result = collect(
            self.upstream, self.root, self.pin, "2027-01-02T00:00:00Z"
        )
        self.assertFalse(result["already_collected"])
        target = self.root / "sources/geosite/felixonmars/dnsmasq-china-list"
        for name, text in CONF.items():
            self.assertEqual((target / name).read_text(encoding="utf-8"), text)
        self.assertEqual(
            (target / "LICENSE").read_text(encoding="utf-8"), LICENSE_TEXT
        )
        manifest = json.loads(
            (target / "UPSTREAM_MANIFEST.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["commit_sha"], self.pin)
        self.assertEqual(manifest["license"], "WTFPL")
        self.assertEqual(manifest["total_entry_count"], 5)
        self.assertEqual(manifest["total_unique_domain_count"], 4)
        self.assertIn(self.pin, (target / "UPSTREAM_NOTICE.md").read_text(
            encoding="utf-8"))
        catalog = json.loads(
            (self.root / "manifests/upstream-sources.json").read_text(
                encoding="utf-8")
        )
        entry = catalog["sources"][0]
        self.assertEqual(entry["commit_sha"], self.pin)
        self.assertTrue(all(self.pin in url for url in entry["evidence_urls"]))
        self.assertEqual(entry["storage"]["kind"], "git")
        for name in CONF:
            detail = json.loads(
                (self.root / "manifests/file-level"
                 / f"{SOURCE_ID}.{name}.json").read_text(encoding="utf-8")
            )
            self.assertEqual(detail["upstream"]["commit_sha"], self.pin)
            self.assertEqual(detail["license_review"]["reviewed_at"], "2027-01-02")
        self.assertIn(
            self.pin,
            (self.root / "tests/test_validate_manifest.py").read_text(
                encoding="utf-8"),
        )
        self.assertIn(
            "dnsmasq-china-list 采集",
            (self.root / "DEVELOPMENT_LOG.md").read_text(encoding="utf-8"),
        )

    def test_collect_is_idempotent_at_same_pin(self):
        collect(self.upstream, self.root, self.pin, "2027-01-02T00:00:00Z")
        again = collect(
            self.upstream, self.root, self.pin, "2027-01-03T00:00:00Z"
        )
        self.assertTrue(again["already_collected"])

    def test_collect_rejects_wrong_pin(self):
        with self.assertRaises(SystemExit):
            collect(self.upstream, self.root, "d" * 40, "2027-01-02T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
