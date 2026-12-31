#!/usr/bin/env python3
"""Parse ASN allocation ranges from a local RIR delegated-extended file.

No network requests are made. ASN country attribution is derived only from
explicit RIR delegated records, never from Potaroo organization-name suffixes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

try:
    from .parse_rir_metadata import parse_rir_header, parse_date
except ImportError:  # pragma: no cover - direct script execution
    from parse_rir_metadata import parse_rir_header, parse_date

MAX_ASN = 4_294_967_295
ATTRIBUTING_STATUSES = {"allocated", "assigned", "assigned-anycast"}


def parse_rir_asn_allocations(lines: Iterable[str], expected_registry: str) -> dict[str, Any]:
    iterator = iter(lines)
    header = parse_rir_header(iterator, expected_registry)
    allocations: list[dict[str, Any]] = []
    ignored_non_asn = 0
    data_record_count = 0
    summary_counts: dict[str, int] = {}

    for line_number, raw in enumerate(iterator, start=2):
        line = raw.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue
        fields = [part.strip() for part in line.split("|")]
        if (
            len(fields) == 6
            and fields[0] == expected_registry
            and fields[1] == "*"
            and fields[3] == "*"
            and fields[5] == "summary"
        ):
            resource_type = fields[2]
            if resource_type in summary_counts:
                raise ValueError(f"line {line_number}: duplicate {resource_type} summary line")
            if not fields[4].isdigit():
                raise ValueError(f"line {line_number}: summary count must be a non-negative integer")
            summary_counts[resource_type] = int(fields[4])
            continue
        if len(fields) < 7:
            raise ValueError(f"line {line_number}: delegated record must contain at least 7 fields")
        registry, country, resource_type, start_text, count_text, date, status = fields[:7]
        if registry != expected_registry:
            raise ValueError(
                f"line {line_number}: registry mismatch: expected {expected_registry}, found {registry}"
            )
        data_record_count += 1
        if resource_type != "asn":
            ignored_non_asn += 1
            continue
        if country and not re.fullmatch(r"[A-Z]{2}", country):
            raise ValueError(f"line {line_number}: invalid country code {country!r}")
        if status.lower() in ATTRIBUTING_STATUSES and not country:
            raise ValueError(f"line {line_number}: allocated/assigned ASN record requires a country code")
        if not start_text.isdigit() or not count_text.isdigit():
            raise ValueError(f"line {line_number}: ASN range start/count must be non-negative integers")
        start, count = int(start_text), int(count_text)
        if start < 0 or count < 1 or start > MAX_ASN or start + count - 1 > MAX_ASN:
            raise ValueError(f"line {line_number}: ASN range is outside the valid 32-bit public range")
        if date not in {"", "00000000"}:
            parse_date(date, f"line {line_number} date")
        if not status:
            raise ValueError(f"line {line_number}: status must be non-empty")
        allocations.append({
            "registry": registry,
            "country_code": country or None,
            "asn_start": start,
            "asn_end": start + count - 1,
            "asn_count": count,
            "date": date or None,
            "status": status,
        })

    allocations.sort(key=lambda item: (item["asn_start"], item["asn_end"], item["country_code"]))
    if "asn" in summary_counts and summary_counts["asn"] != len(allocations):
        raise ValueError(
            f"ASN summary count mismatch: header says {summary_counts['asn']}, parsed {len(allocations)}"
        )
    if data_record_count != header["records"]:
        raise ValueError(
            f"record count mismatch: header says {header['records']}, parsed {data_record_count}"
        )
    return {
        "registry": expected_registry,
        "header": header,
        "summary_counts": summary_counts,
        "data_record_count": data_record_count,
        "allocation_record_count": len(allocations),
        "ignored_non_asn_record_count": ignored_non_asn,
        "allocations": allocations,
    }


def match_asn_to_rir_allocations(asn: int, allocation_sets: list[dict[str, Any]]) -> dict[str, Any]:
    if isinstance(asn, bool) or not isinstance(asn, int) or not 1 <= asn <= MAX_ASN:
        raise ValueError("asn must be an integer in the range 1..4294967295")
    matches: list[dict[str, Any]] = []
    for dataset in allocation_sets:
        for row in dataset.get("allocations", []):
            if row["asn_start"] <= asn <= row["asn_end"] and row["status"].lower() in ATTRIBUTING_STATUSES:
                matches.append({
                    "registry": row["registry"],
                    "country_code": row["country_code"],
                    "status": row["status"],
                    "allocation_start": row["asn_start"],
                    "allocation_end": row["asn_end"],
                    "date": row["date"],
                })
    matches.sort(key=lambda row: (row["registry"], row["country_code"], row["allocation_start"]))
    countries = sorted({row["country_code"] for row in matches})
    if not matches:
        result_status = "not-found"
    elif len(countries) == 1:
        result_status = "matched"
    else:
        result_status = "conflict"
    return {
        "asn": asn,
        "match_status": result_status,
        "country_codes": countries,
        "matches": matches,
        "country_code_source": "RIR delegated-extended ASN allocation records",
    }


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--registry", required=True, choices=["afrinic", "apnic", "arin", "lacnic", "ripencc"])
    cli.add_argument("delegated_file", type=Path)
    args = cli.parse_args()
    try:
        with args.delegated_file.open("r", encoding="utf-8-sig", errors="strict") as stream:
            result = parse_rir_asn_allocations(stream, args.registry)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
