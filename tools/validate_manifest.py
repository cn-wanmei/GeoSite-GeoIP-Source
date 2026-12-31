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
