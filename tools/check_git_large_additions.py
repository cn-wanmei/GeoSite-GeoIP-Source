#!/usr/bin/env python3
"""Gate: stop new large additions to the Git tree (docs/STORAGE_POLICY.md).

Adopted 2027-01-02 (storage decision B5): new large content must not
enter Git. Slimming update 2027-01-02 (user-approved): the superseded
ipverse legacy-pin Git-tree copies were removed from the current tree
(history not rewritten); re-adding an ipverse snapshot directory or
ipverse manifest JSONL is rejected outright by this gate.
Large approved archives belong in GitHub Releases (approved only);
review/restricted content belongs in private storage or metadata-only
registration. This check inspects files *added* relative to a base
commit and fails closed when a pull request would add:

- any single file larger than GIT_NEW_FILE_MAX_BYTES (10 MiB), or
- more than MAX_ADDED_SOURCE_FILES files under sources/, or
- more than MAX_ADDED_SOURCE_BYTES total added bytes under sources/.

An exception requires explicit user approval and a same-PR amendment
of ALLOWLISTED_PATHS together with the storage registration change.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

GIT_NEW_FILE_MAX_BYTES = 10 * 1024 * 1024
MAX_ADDED_SOURCE_FILES = 1000
MAX_ADDED_SOURCE_BYTES = 50 * 1024 * 1024
ALLOWLISTED_PATHS: frozenset[str] = frozenset()
# ipverse current pins live in Release assets only; snapshot dirs and
# per-file manifest JSONL must never re-enter the Git tree.
IPVERSE_SNAPSHOT_RE = re.compile(r"^sources/geoip/ipverse/[^/]+/[0-9a-f]{40}/")
IPVERSE_JSONL_RE = re.compile(r"^manifests/generated/geoip/ipverse/.*\.jsonl$")


def evaluate_additions(added: list[tuple[str, int]]) -> list[str]:
    """Return policy violations for (path, size_bytes) added files."""
    errors: list[str] = []
    source_files = 0
    source_bytes = 0
    for path, size in added:
        if path in ALLOWLISTED_PATHS:
            continue
        if IPVERSE_SNAPSHOT_RE.match(path) or IPVERSE_JSONL_RE.match(path):
            errors.append(
                f"added file {path} re-enters ipverse snapshot/manifest "
                "content into the Git tree; ipverse data belongs in "
                "immutable Release assets (see "
                "manifests/ipverse-recovery-manifest.json)"
            )
        if size > GIT_NEW_FILE_MAX_BYTES:
            errors.append(
                f"added file {path} is {size} bytes, exceeding the "
                f"{GIT_NEW_FILE_MAX_BYTES}-byte stop-new-large-files gate"
            )
        if path.startswith("sources/"):
            source_files += 1
            source_bytes += size
    if source_files > MAX_ADDED_SOURCE_FILES:
        errors.append(
            f"pull request adds {source_files} files under sources/, exceeding "
            f"the {MAX_ADDED_SOURCE_FILES}-file gate; large approved archives "
            "belong in GitHub Releases, not the Git tree"
        )
    if source_bytes > MAX_ADDED_SOURCE_BYTES:
        errors.append(
            f"pull request adds {source_bytes} bytes under sources/, exceeding "
            f"the {MAX_ADDED_SOURCE_BYTES}-byte gate"
        )
    return errors


def added_files(base: str, head: str = "HEAD") -> list[tuple[str, int]]:
    out = subprocess.check_output(
        ["git", "diff", "--name-status", "--diff-filter=A", "-z", base, head],
        text=True,
    )
    entries = [item for item in out.split("\0") if item]
    added: list[tuple[str, int]] = []
    index = 0
    while index < len(entries):
        status = entries[index]
        if status.startswith("A") and index + 1 < len(entries):
            path = entries[index + 1]
            size = int(
                subprocess.check_output(
                    ["git", "cat-file", "-s", f"{head}:{path}"], text=True
                ).strip()
            )
            added.append((path, size))
            index += 2
        else:  # pragma: no cover - diff-filter=A should prevent this
            index += 1
    return added


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Base commit SHA to diff against")
    parser.add_argument("--head", default="HEAD", help="Head commit (default HEAD)")
    args = parser.parse_args()
    try:
        added = added_files(args.base, args.head)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: cannot diff against base {args.base}: {exc}", file=sys.stderr)
        return 2
    errors = evaluate_additions(added)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(
            "See docs/STORAGE_POLICY.md. Exceptions require explicit user "
            "approval and a same-PR ALLOWLISTED_PATHS amendment."
        )
        return 1
    print(f"OK: storage gate ({len(added)} added files, no new large Git additions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
