#!/usr/bin/env python3
"""Validate pinned ipverse country-registration and per-ASN JSON datasets."""

from __future__ import annotations

import argparse
import ipaddress
import json
import sys
from pathlib import Path
from typing import Any


def validate_prefix_arrays(prefixes: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(prefixes, dict):
        return ["prefixes must be an object"]
    for family, version in (("ipv4", 4), ("ipv6", 6)):
        values = prefixes.get(family)
        if not isinstance(values, list):
            errors.append(f"prefixes.{family} must be an array")
            continue
        seen: set[str] = set()
        for index, value in enumerate(values):
            try:
                network = ipaddress.ip_network(value, strict=True)
            except (TypeError, ValueError):
                errors.append(f"prefixes.{family}[{index}] is not a canonical CIDR: {value!r}")
                continue
            if network.version != version:
                errors.append(f"prefixes.{family}[{index}] has wrong address family: {value!r}")
            if value in seen:
                errors.append(f"prefixes.{family} contains duplicate CIDR: {value}")
            seen.add(value)
    return errors


def _validate_country_common(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["country dataset must be a JSON object"]
    errors: list[str] = []
    country_code = data.get("countryCode")
    if not isinstance(country_code, str) or len(country_code) != 2 or not country_code.isupper() or not country_code.isalpha():
        errors.append("countryCode must be a two-letter uppercase alphabetic code")
    if not isinstance(data.get("country"), str) or not data["country"].strip():
        errors.append("country must be a non-empty string")
    if data.get("exportMode") != "aggregated":
        errors.append("exportMode must be aggregated")
    errors.extend(validate_prefix_arrays(data.get("prefixes")))
    return errors


def validate_country_dataset(data: Any) -> list[str]:
    errors = _validate_country_common(data)
    if isinstance(data, dict):
        statuses = data.get("delegationStatus")
        if not isinstance(statuses, list) or not statuses or any(item not in {"allocated", "assigned"} for item in statuses):
            errors.append("delegationStatus must contain allocated and/or assigned")
    return errors


def validate_registration_country_dataset(data: Any) -> list[str]:
    """geo-ip-blocks schema: country registration records, without delegationStatus."""
    return _validate_country_common(data)


def validate_asn_dataset(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["ASN dataset must be a JSON object"]
    errors: list[str] = []
    asn = data.get("asn")
    if not isinstance(asn, int) or isinstance(asn, bool) or not 1 <= asn <= 4294967295:
        errors.append("asn must be an integer in the range 1..4294967295")
    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        errors.append("metadata must be an object")
    else:
        if not isinstance(metadata.get("handle"), str) or not metadata["handle"].strip():
            errors.append("metadata.handle must be a non-empty string")
        if not isinstance(metadata.get("description"), str) or not metadata["description"].strip():
            errors.append("metadata.description must be a non-empty string")
    errors.extend(validate_prefix_arrays(data.get("prefixes")))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("country", "registration-country", "asn"), required=True)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read JSON input: {exc}", file=sys.stderr)
        return 2
    if args.kind == "country":
        errors = validate_country_dataset(data)
    elif args.kind == "registration-country":
        errors = validate_registration_country_dataset(data)
    else:
        errors = validate_asn_dataset(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: ipverse {args.kind} dataset ({args.input})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
