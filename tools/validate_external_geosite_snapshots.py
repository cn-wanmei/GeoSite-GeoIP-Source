#!/usr/bin/env python3
"""Verify approved, pinned third-party GeoSite snapshots without mutating archives."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

SOURCE_LAYOUTS = {
    "geosite.felixonmars.dnsmasq-china-list": {
        "target": "sources/geosite/felixonmars/dnsmasq-china-list",
        "license_file": "LICENSE",
    },
    "geosite.gfwlist.gfwlist": {
        "target": "sources/geosite/gfwlist/gfwlist",
        "license_file": "COPYING.txt",
    },
    "geosite.crazy-max.windows-spy-blocker": {
        "target": "sources/geosite/crazy-max/WindowsSpyBlocker",
        "license_file": "LICENSE",
    },
    "geosite.metacubex.meta-rules-dat-config-files": {
        "target": "sources/geosite/metacubex/meta-rules-dat",
        "license_file": "LICENSE",
    },
}


def git(root, *args, binary=False):
    result = subprocess.check_output(["git", "-C", str(root), *args])
    return result if binary else result.decode("utf-8").strip()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data):
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_source_snapshot(source_id, upstream_dir, target_dir, catalog, file_manifest_dir):
    entries = [item for item in catalog.get("sources", []) if item.get("source_id") == source_id]
    require(len(entries) == 1, f"{source_id}: expected exactly one catalog entry")
    source = entries[0]
    layout = SOURCE_LAYOUTS[source_id]
    target = Path(target_dir)
    upstream = Path(upstream_dir)

    require(source.get("license_status") == "approved", f"{source_id}: source is not approved")
    require(source.get("license_scope") == "repository", f"{source_id}: unsupported license scope")
    require(source.get("collection_mode") == "immutable-git-snapshot", f"{source_id}: unsupported collection mode")
    require(source.get("license_file") == layout["license_file"], f"{source_id}: catalog license file mismatch")

    commit = source.get("commit_sha")
    require(isinstance(commit, str) and len(commit) == 40, f"{source_id}: invalid pinned commit")
    actual_head = git(upstream, "rev-parse", "HEAD")
    require(actual_head == commit, f"{source_id}: upstream checkout {actual_head} != pinned {commit}")

    manifest = read_json(target / "UPSTREAM_MANIFEST.json")
    require(manifest.get("source_id") == source_id, f"{source_id}: UPSTREAM_MANIFEST source_id mismatch")
    require(manifest.get("upstream_repository") == source.get("repository"), f"{source_id}: repository mismatch")
    require(manifest.get("commit_sha") == commit, f"{source_id}: manifest commit mismatch")
    require(manifest.get("license") == source.get("license"), f"{source_id}: license mismatch")
    require(manifest.get("license_scope") == "repository", f"{source_id}: manifest license scope mismatch")
    require(manifest.get("license_file") == layout["license_file"], f"{source_id}: manifest license file mismatch")

    catalog_paths = [item for item in source.get("path", "").split(";") if item]
    manifest_paths = manifest.get("source_paths", [])
    require(sorted(catalog_paths) == sorted(manifest_paths), f"{source_id}: catalog/manifest path set mismatch")
    rows = manifest.get("files", [])
    require(len(rows) == len(catalog_paths), f"{source_id}: file_count mismatch")
    by_path = {row.get("path"): row for row in rows}
    require(len(by_path) == len(rows), f"{source_id}: duplicate file path in UPSTREAM_MANIFEST")

    total_bytes = 0
    for rel in catalog_paths:
        require(rel in by_path, f"{source_id}: missing file manifest row for {rel}")
        local_path = target / rel
        require(local_path.is_file(), f"{source_id}: missing archived file {rel}")
        local_data = local_path.read_bytes()
        upstream_data = git(upstream, "show", f"{commit}:{rel}", binary=True)
        require(local_data == upstream_data, f"{source_id}: archived bytes differ from upstream {rel}")

        expected_blob = git(upstream, "rev-parse", f"{commit}:{rel}")
        row = by_path[rel]
        require(row.get("git_blob_sha") == expected_blob, f"{source_id}: Git blob SHA mismatch for {rel}")
        require(row.get("git_blob_sha") == git_blob_sha(local_data), f"{source_id}: recomputed Git blob SHA mismatch for {rel}")
        require(row.get("sha256") == sha256(local_data), f"{source_id}: SHA256 mismatch for {rel}")
        require(row.get("size_bytes") == len(local_data), f"{source_id}: size mismatch for {rel}")
        total_bytes += len(local_data)

    require(manifest.get("file_count") == len(catalog_paths), f"{source_id}: declared file_count mismatch")
    require(manifest.get("total_bytes") == total_bytes, f"{source_id}: declared total_bytes mismatch")

    license_file = layout["license_file"]
    local_license = target / license_file
    require(local_license.is_file(), f"{source_id}: missing archived license {license_file}")
    license_data = local_license.read_bytes()
    upstream_license = git(upstream, "show", f"{commit}:{license_file}", binary=True)
    require(license_data == upstream_license, f"{source_id}: archived license differs from pinned upstream")
    require(manifest.get("license_blob_sha") == git(upstream, "rev-parse", f"{commit}:{license_file}"), f"{source_id}: license Git blob SHA mismatch")
    require(manifest.get("license_blob_sha") == git_blob_sha(license_data), f"{source_id}: recomputed license Git blob SHA mismatch")
    require(manifest.get("license_sha256") == sha256(license_data), f"{source_id}: license SHA256 mismatch")
    require(manifest.get("license_size_bytes") == len(license_data), f"{source_id}: license size mismatch")

    notice = (target / "UPSTREAM_NOTICE.md").read_text(encoding="utf-8")
    require(source.get("repository") in notice, f"{source_id}: upstream notice omits repository URL")
    require(source.get("license") in notice, f"{source_id}: upstream notice omits license")

    file_rows = {}
    for path in Path(file_manifest_dir).glob("*.json"):
        item = read_json(path)
        if item.get("source_id") == source_id:
            rel = item.get("upstream", {}).get("source_path")
            require(rel not in file_rows, f"{source_id}: duplicate file-level manifest for {rel}")
            file_rows[rel] = item
    require(set(file_rows) == set(catalog_paths), f"{source_id}: file-level manifest set mismatch")

    for rel in catalog_paths:
        item = file_rows[rel]
        require(item.get("upstream", {}).get("commit_sha") == commit, f"{source_id}: file-level commit mismatch for {rel}")
        require(item.get("snapshot", {}).get("tree_or_blob_sha") == by_path[rel]["git_blob_sha"], f"{source_id}: file-level blob mismatch for {rel}")
        require(item.get("artifact", {}).get("sha256") == by_path[rel]["sha256"], f"{source_id}: file-level SHA256 mismatch for {rel}")
        require(item.get("artifact", {}).get("size_bytes") == by_path[rel]["size_bytes"], f"{source_id}: file-level size mismatch for {rel}")
        require(item.get("license_review", {}).get("status") == "approved", f"{source_id}: file-level license status is not approved")

    return {
        "source_id": source_id,
        "commit_sha": commit,
        "file_count": len(catalog_paths),
        "total_bytes": total_bytes,
        "license": source["license"],
    }


def prepare_upstream(repository, commit, root):
    destination = Path(root) / repository.replace("/", "__")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not (destination / ".git").is_dir():
        subprocess.run(
            ["git", "clone", "--filter=blob:none", "--no-checkout", f"https://github.com/{repository}.git", str(destination)],
            check=True,
        )
    subprocess.run(["git", "-C", str(destination), "fetch", "--depth=1", "origin", commit], check=True)
    subprocess.run(["git", "-C", str(destination), "checkout", "--detach", commit], check=True)
    return destination


def check_branch_head(repository, branch, pinned_commit):
    result = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{repository}.git", f"refs/heads/{branch}"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"UPDATE CHECK WARNING: {repository}/{branch}: unable to query branch head")
        return
    latest = result.stdout.split()[0] if result.stdout.split() else None
    if latest and latest != pinned_commit:
        print(f"UPDATE REVIEW REQUIRED: {repository} {branch} head={latest}; pinned={pinned_commit}. No automatic promotion performed.")
    elif latest:
        print(f"UPSTREAM CURRENT: {repository} {branch} remains at pinned commit {pinned_commit}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("manifests/upstream-sources.json"))
    parser.add_argument("--file-manifest-dir", type=Path, default=Path("manifests/file-level"))
    parser.add_argument("--check-updates", action="store_true")
    args = parser.parse_args()

    catalog = read_json(args.catalog)
    results = []
    for source_id, layout in SOURCE_LAYOUTS.items():
        source = next((x for x in catalog.get("sources", []) if x.get("source_id") == source_id), None)
        require(source is not None, f"catalog missing {source_id}")
        upstream = prepare_upstream(source["repository"], source["commit_sha"], args.upstream_root)
        result = validate_source_snapshot(
            source_id,
            upstream,
            layout["target"],
            catalog,
            args.file_manifest_dir,
        )
        results.append(result)
        print(
            f"VALIDATED {source_id}: {result['file_count']} files, "
            f"{result['total_bytes']} bytes, {result['license']}, commit={result['commit_sha']}"
        )
        if args.check_updates:
            check_branch_head(source["repository"], source.get("ref", "master"), source["commit_sha"])

    print(f"EXTERNAL GEOSITE SNAPSHOTS OK: {len(results)} sources, {sum(x['file_count'] for x in results)} files")


if __name__ == "__main__":
    main()
