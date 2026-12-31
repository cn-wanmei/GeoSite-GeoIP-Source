#!/usr/bin/env python3
"""Validate dynamic-input snapshot manifests against schema and source policy."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def calculate_snapshot_id(snapshot: dict[str, Any]) -> str:
    """Hash only stable input identity, excluding volatile presentation fields."""
    identity = {
        "generator_commit": snapshot["generator"]["commit_sha"],
        "config_sha256": snapshot["generator"]["config_sha256"],
        "inputs": sorted(
            [
                {
                    "source_id": item["source_id"],
                    "resolved_url": item["resolved_url"],
                    "upstream_snapshot_at": item["upstream_snapshot_at"],
                    "sha256": item["sha256"],
                }
                for item in snapshot["inputs"]
            ],
            key=lambda item: item["source_id"],
        ),
    }
    canonical = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def validate_snapshot(snapshot: dict[str, Any], schema: dict[str, Any], catalog: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors.extend(f"schema: {error.message}" for error in validator.iter_errors(snapshot))

    sources = {
        item.get("source_id"): item
        for item in catalog.get("sources", [])
        if isinstance(item, dict) and isinstance(item.get("source_id"), str)
    }
    seen: set[str] = set()
    for index, item in enumerate(snapshot.get("inputs", [])):
        if not isinstance(item, dict):
            continue
        source_id = item.get("source_id")
        prefix = f"inputs[{index}]"
        if not isinstance(source_id, str):
            continue
        if source_id in seen:
            errors.append(f"{prefix}: duplicate source_id {source_id!r}")
        seen.add(source_id)

        source = sources.get(source_id)
        if source is None:
            errors.append(f"{prefix}: source_id {source_id!r} is absent from source catalog")
            continue

        catalog_state = source.get("license_status")
        if catalog_state in {"review", "restricted", "blocked"} and item.get("collection_mode") != "metadata-only":
            errors.append(
                f"{prefix}: source license status {catalog_state!r} requires metadata-only collection"
            )
        if source.get("collection_mode") == "metadata-only" and item.get("collection_mode") != "metadata-only":
            errors.append(f"{prefix}: source catalog only permits metadata-only collection")

        declared_dependencies = source.get("dependency_source_ids", [])
        for dependency in item.get("dependency_source_ids", []):
            if dependency not in sources:
                errors.append(f"{prefix}: unknown dependency source_id {dependency!r}")
        if declared_dependencies and sorted(item.get("dependency_source_ids", [])) != sorted(declared_dependencies):
            errors.append(
                f"{prefix}: dependency_source_ids do not match the source catalog declaration"
            )

    if not errors:
        expected_id = calculate_snapshot_id(snapshot)
        if snapshot.get("snapshot_id") != expected_id:
            errors.append(
                f"snapshot_id mismatch: expected {expected_id}, got {snapshot.get('snapshot_id')}"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("snapshots", nargs="*", type=Path)
    args = parser.parse_args()

    try:
        schema = load_json(args.schema)
        Draft202012Validator.check_schema(schema)
        catalog = load_json(args.catalog)
    except Exception as exc:
        print(f"ERROR: cannot load schema/catalog: {exc}", file=sys.stderr)
        return 2

    if not args.snapshots:
        print("OK: dynamic snapshot schema and source catalog loaded")
        return 0

    failed = False
    for path in args.snapshots:
        try:
            snapshot = load_json(path)
            errors = validate_snapshot(snapshot, schema, catalog)
            if errors:
                failed = True
                for error in errors:
                    print(f"ERROR: {path}: {error}")
            else:
                print(f"OK: dynamic snapshot {path} ({len(snapshot['inputs'])} inputs)")
        except Exception as exc:
            failed = True
            print(f"ERROR: cannot validate {path}: {exc}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
