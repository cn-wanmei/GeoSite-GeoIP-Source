#!/usr/bin/env python3
"""Validate Source file-level manifests and the upstream source registry."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


ALLOWED_LICENSE_STATES = {
    "approved",
    "approved-with-obligations",
    "restricted",
    "review",
    "blocked",
}
PUBLIC_BLOCKING_STATES = {"restricted", "review", "blocked"}
LICENSE_SEVERITY = {"approved": 0, "approved-with-obligations": 1, "review": 2, "restricted": 3, "blocked": 4}
SHA40 = re.compile(r"^[0-9a-f]{40}$")

# --- Storage policy (docs/STORAGE_POLICY.md, adopted 2027-01-02) ---
STORAGE_KINDS = {"git", "github-release", "actions-artifact", "object-storage", "metadata-only"}
STORAGE_VISIBILITIES = {"public", "private"}
STORAGE_RETENTIONS = {
    "retain-immutable",
    "metadata-only",
    "temporary-processing-only",
    "reference-only",
    "delete-per-obligations",
    "artifact-expiring",
}
# New single files at or above this size must not enter the Git tree;
# large approved archives belong in GitHub Releases (approved only).
GIT_NEW_FILE_MAX_BYTES = 10 * 1024 * 1024
LOCATOR_SECRET_MARKERS = (
    "token", "signature", "x-amz", "password", "secret",
    "credential", "api_key", "access_key", "signed=",
)
RELEASE_LOCATOR = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*#[A-Za-z0-9][A-Za-z0-9._-]*$")


def validate_storage(
    storage: Any,
    license_status: Any,
    *,
    size_bytes: Any = None,
) -> list[str]:
    """Validate one storage registration against the adopted policy.

    Rules (docs/STORAGE_POLICY.md): public Release/artifact storage is
    limited to license_status == "approved"; review/restricted/blocked
    content must be private or metadata-only, with the single truthful
    exception of pre-policy stock already in the public Git tree
    (kind=git + legacy=true, review only); object storage is private
    only while private-storage selection is deferred; locators never
    carry secrets, signed parameters, URLs, or absolute paths.
    """
    errors: list[str] = []
    if not isinstance(storage, dict):
        return ["storage must be an object"]
    kind = storage.get("kind")
    locator = storage.get("locator")
    visibility = storage.get("visibility")
    retention = storage.get("retention")
    legacy = storage.get("legacy", False)
    if kind not in STORAGE_KINDS:
        errors.append(f"storage.kind is invalid: {kind!r}")
    if visibility not in STORAGE_VISIBILITIES:
        errors.append(f"storage.visibility is invalid: {visibility!r}")
    if retention not in STORAGE_RETENTIONS:
        errors.append(f"storage.retention is invalid: {retention!r}")
    if not isinstance(legacy, bool):
        errors.append("storage.legacy must be a boolean")
        legacy = False
    if legacy and kind != "git":
        errors.append("storage.legacy is only for pre-policy stock in the Git tree (kind=git)")

    # Locator hygiene: no secrets, signed URLs, URLs, or absolute paths.
    if kind == "metadata-only":
        if locator is not None:
            errors.append("storage.locator must be null for kind=metadata-only")
        if visibility != "private":
            errors.append("metadata-only storage must have visibility=private")
        if retention not in {"metadata-only", "temporary-processing-only", "reference-only", "delete-per-obligations"}:
            errors.append(f"metadata-only storage cannot use retention={retention!r}")
    elif kind in STORAGE_KINDS:
        if not isinstance(locator, str) or not locator:
            errors.append(f"storage.locator must be a non-empty string for kind={kind}")
        else:
            lowered = locator.lower()
            if any(marker in lowered for marker in LOCATOR_SECRET_MARKERS):
                errors.append("storage.locator must not contain secrets or signed parameters")
            if "://" in locator or locator.startswith("/") or "\\" in locator or any(ch.isspace() for ch in locator):
                errors.append("storage.locator must be a relative locator, not a URL or absolute path")
            if "?" in locator:
                errors.append("storage.locator must not contain a query string")
            if kind == "github-release":
                if not RELEASE_LOCATOR.fullmatch(locator):
                    errors.append("github-release storage.locator must be '<tag>#<asset-name>'")
            elif "#" in locator:
                errors.append("storage.locator must not contain '#' except for github-release")
            if kind in {"git", "object-storage"} and ".." in locator.split("/"):
                errors.append("storage.locator must not contain '..' path segments")

    # Visibility / license gates.
    if kind == "github-release":
        if license_status != "approved":
            errors.append(
                "public GitHub Release storage is limited to license_status=approved "
                f"(got {license_status!r}); review/restricted/blocked and "
                "approved-with-obligations content must never use a public Release"
            )
        if visibility != "public":
            errors.append("github-release storage in this public repository must declare visibility=public")
        if retention not in {"retain-immutable", "delete-per-obligations"}:
            errors.append(f"github-release storage cannot use retention={retention!r}")
    if kind == "actions-artifact":
        # Artifacts of a public repository are publicly downloadable.
        if license_status != "approved":
            errors.append("actions-artifact storage is limited to license_status=approved")
        if visibility != "public":
            errors.append("actions-artifact storage must declare visibility=public (public repository)")
        if retention != "artifact-expiring":
            errors.append("actions-artifact storage must use retention=artifact-expiring")
    if kind == "object-storage":
        if visibility != "private":
            errors.append("object-storage must be visibility=private (public object storage is not adopted)")
        if retention not in {"retain-immutable", "delete-per-obligations"}:
            errors.append(f"object-storage cannot use retention={retention!r}")
    if kind == "git":
        if visibility != "public":
            errors.append("git storage in this public repository must declare visibility=public")
        if retention not in {"retain-immutable", "delete-per-obligations"}:
            errors.append(f"git storage cannot use retention={retention!r}")
        if isinstance(size_bytes, int) and size_bytes > GIT_NEW_FILE_MAX_BYTES and not legacy:
            errors.append(
                f"new Git file of {size_bytes} bytes exceeds the "
                f"{GIT_NEW_FILE_MAX_BYTES}-byte stop-new-large-files gate; "
                "use approved-only Release storage or obtain a policy exception"
            )
    if license_status in PUBLIC_BLOCKING_STATES and visibility == "public":
        # Sole exception: truthful registration of pre-policy review stock
        # already in the public Git tree. This never authorizes new public
        # storage, distribution, or public export.
        if not (license_status == "review" and kind == "git" and legacy):
            errors.append(
                f"license status {license_status!r} requires private or metadata-only storage; "
                "public storage is forbidden (only pre-policy review stock in Git may be "
                "registered with kind=git and legacy=true)"
            )
    if license_status == "blocked" and kind != "metadata-only":
        errors.append("blocked sources must use metadata-only storage (no retained content)")
    if license_status == "restricted" and kind == "object-storage" and retention != "delete-per-obligations":
        errors.append("restricted object-storage must use retention=delete-per-obligations")
    return errors


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def validate_manifest_entry(entry: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors.extend(error.message for error in validator.iter_errors(entry))

    license_review = entry.get("license_review", {})
    policy = entry.get("collection_policy", {})
    status = license_review.get("status")

    if status in PUBLIC_BLOCKING_STATES and policy.get("public_distribution_allowed") is True:
        errors.append(f"license status {status!r} cannot allow public distribution")

    if status == "approved-with-obligations":
        obligations = license_review.get("obligations", [])
        if not obligations:
            errors.append("approved-with-obligations requires at least one recorded obligation")

    if status == "restricted" and policy.get("public_distribution_allowed") is True:
        errors.append("restricted sources must be excluded from public distribution")

    if "storage" in entry:
        artifact = entry.get("artifact", {})
        size = artifact.get("size_bytes") if isinstance(artifact, dict) else None
        errors.extend(validate_storage(entry.get("storage"), status, size_bytes=size))
    elif entry.get("schema_version") == "1.1.0":
        errors.append("schema_version 1.1.0 requires a storage registration")

    provenance = entry.get("provenance", [])
    seen: set[tuple[str, str, str]] = set()
    for item in provenance:
        key = (
            item.get("source_id", ""),
            item.get("relationship", ""),
            item.get("source_path") or "",
        )
        if key in seen:
            errors.append(f"duplicate provenance relationship: {key!r}")
        seen.add(key)

    return errors


def validate_catalog(catalog: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sources = catalog.get("sources")
    if not isinstance(sources, list):
        return ["catalog.sources must be an array"]

    seen: set[str] = set()
    source_by_id: dict[str, dict[str, Any]] = {}
    for index, source in enumerate(sources):
        prefix = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix} must be an object")
            continue

        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not source_id:
            errors.append(f"{prefix}.source_id must be a non-empty string")
        elif source_id in seen:
            errors.append(f"duplicate source_id: {source_id}")
        else:
            seen.add(source_id)

        state = source.get("license_status")
        if state not in ALLOWED_LICENSE_STATES:
            errors.append(f"{prefix}.license_status is invalid: {state!r}")

        commit = source.get("commit_sha")
        if commit is not None and (not isinstance(commit, str) or not SHA40.fullmatch(commit)):
            errors.append(f"{prefix}.commit_sha must be null or a 40-character lowercase SHA")

        if state in PUBLIC_BLOCKING_STATES and source.get("collection_mode") in {
            "public",
            "public-distribution",
            "automatic-publication",
        }:
            errors.append(f"{prefix} uses a public collection mode while license status is {state}")

        if state == "restricted" and source.get("collection_mode") != "metadata-only":
            errors.append(f"{prefix} restricted source must use metadata-only collection mode")

        if state == "approved-with-obligations" and not source.get("reason"):
            errors.append(f"{prefix} must document obligations/conditions in reason")

        if "storage" in source:
            errors.extend(
                f"{prefix}.{error}"
                for error in validate_storage(source.get("storage"), state)
            )
        elif catalog.get("catalog_version") == "1.1.0":
            errors.append(f"{prefix}.storage is required from catalog_version 1.1.0")

        if isinstance(source_id, str) and source_id:
            source_by_id[source_id] = source

        dependencies = source.get("dependency_source_ids", [])
        if not isinstance(dependencies, list):
            errors.append(f"{prefix}.dependency_source_ids must be an array")
        else:
            dependency_seen: set[str] = set()
            for dependency in dependencies:
                if not isinstance(dependency, str) or not dependency:
                    errors.append(f"{prefix}.dependency_source_ids entries must be non-empty strings")
                    continue
                if dependency in dependency_seen:
                    errors.append(f"{prefix} has duplicate dependency_source_id: {dependency}")
                dependency_seen.add(dependency)
                if dependency == source_id:
                    errors.append(f"{prefix} cannot depend on itself")
                if dependency not in {item.get("source_id") for item in sources if isinstance(item, dict)}:
                    errors.append(f"{prefix} has unknown dependency_source_id: {dependency}")

    graph = {
        source_id: source.get("dependency_source_ids", [])
        for source_id, source in source_by_id.items()
        if isinstance(source.get("dependency_source_ids", []), list)
    }
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(source_id: str) -> None:
        if source_id in visited:
            return
        if source_id in visiting:
            errors.append(f"dependency cycle detected at source_id: {source_id}")
            return
        visiting.add(source_id)
        for dependency in graph.get(source_id, []):
            if isinstance(dependency, str) and dependency in graph:
                visit(dependency)
        visiting.remove(source_id)
        visited.add(source_id)

    for source_id in graph:
        visit(source_id)

    # A derived source cannot claim a more permissive license state than any
    # input in its declared dependency closure.
    for source_id, dependencies in graph.items():
        parent = source_by_id.get(source_id, {})
        parent_state = parent.get("license_status")
        if parent_state not in LICENSE_SEVERITY:
            continue
        for dependency in dependencies:
            child = source_by_id.get(dependency, {})
            child_state = child.get("license_status")
            if child_state in LICENSE_SEVERITY and LICENSE_SEVERITY[parent_state] < LICENSE_SEVERITY[child_state]:
                errors.append(
                    f"source {source_id!r} is less restrictive than dependency "
                    f"{dependency!r} ({parent_state} < {child_state})"
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", required=True, type=Path, help="JSON Schema for one file-level manifest")
    parser.add_argument("--catalog", type=Path, help="Source-level upstream registry JSON")
    parser.add_argument("manifests", nargs="*", type=Path, help="One or more file-level manifest JSON files")
    args = parser.parse_args()

    try:
        schema = load_json(args.schema)
        Draft202012Validator.check_schema(schema)
    except Exception as exc:  # schema loading and validation errors should be actionable
        print(f"ERROR: invalid schema: {exc}", file=sys.stderr)
        return 2

    failed = False

    if args.catalog:
        try:
            catalog = load_json(args.catalog)
            errors = validate_catalog(catalog)
            if errors:
                failed = True
                for error in errors:
                    print(f"ERROR: {args.catalog}: {error}")
            else:
                print(f"OK: source catalog ({len(catalog['sources'])} entries)")
        except Exception as exc:
            failed = True
            print(f"ERROR: cannot validate catalog {args.catalog}: {exc}")

    for manifest_path in args.manifests:
        try:
            entry = load_json(manifest_path)
            errors = validate_manifest_entry(entry, schema)
            if errors:
                failed = True
                for error in errors:
                    print(f"ERROR: {manifest_path}: {error}")
            else:
                print(f"OK: manifest {manifest_path}")
        except Exception as exc:
            failed = True
            print(f"ERROR: cannot validate manifest {manifest_path}: {exc}")

    if not args.catalog and not args.manifests:
        print("ERROR: provide --catalog and/or at least one file-level manifest", file=sys.stderr)
        return 2

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
