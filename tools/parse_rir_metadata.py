#!/usr/bin/env python3
"""Read only the version/header line of a local RIR delegated statistics file."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterable


REGISTRIES = {"afrinic", "apnic", "arin", "lacnic", "ripencc"}
SUPPORTED_FORMAT_VERSIONS = {"2", "2.3"}
UTC_OFFSET = re.compile(r"^(?:|0|00000|[+-][0-9]{4})$")


def parse_date(value: str, field: str) -> str | None:
    if value == "":
        return None
    if value == "00000000":
        return value
    if not re.fullmatch(r"[0-9]{8}", value):
        raise ValueError(f"{field} must use YYYYMMDD format")
    try:
        datetime.strptime(value, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"{field} is not a valid calendar date: {value}") from exc
    return value


def parse_rir_header(lines: Iterable[str], expected_registry: str) -> dict[str, object]:
    """Parse the first non-comment, non-empty version line and stop reading."""
    if expected_registry not in REGISTRIES:
        raise ValueError(f"unsupported expected registry: {expected_registry}")

    for raw_line in lines:
        line = raw_line.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue

        fields = [field.strip() for field in line.split("|")]
        if len(fields) != 7:
            raise ValueError("RIR version line must contain exactly 7 pipe-delimited fields")

        version, registry, serial, records_text, startdate, enddate, utc_offset = fields
        if version not in SUPPORTED_FORMAT_VERSIONS:
            raise ValueError(f"unsupported RIR statistics format version: {version}")
        if registry not in REGISTRIES:
            raise ValueError(f"unsupported registry in header: {registry}")
        if registry != expected_registry:
            raise ValueError(
                f"registry mismatch: expected {expected_registry}, found {registry}"
            )
        if not serial.isdigit():
            raise ValueError("serial must be a non-negative integer string")
        try:
            records = int(records_text)
        except ValueError as exc:
            raise ValueError("records must be a non-negative integer") from exc
        if records < 0:
            raise ValueError("records must be a non-negative integer")
        startdate = parse_date(startdate, "startdate")
        enddate = parse_date(enddate, "enddate")
        if startdate not in {None, "00000000"} and enddate not in {None, "00000000"} and startdate > enddate:
            raise ValueError("startdate must not be later than enddate")
        utc_offset_raw = utc_offset
        if not UTC_OFFSET.fullmatch(utc_offset):
            raise ValueError(f"UTCoffset must be blank, 0, 00000, or a signed HHMM offset; found {utc_offset!r}")
        if utc_offset == "00000":
            utc_offset = "0"
        if utc_offset not in {"", "0"}:
            hours = int(utc_offset[1:3])
            minutes = int(utc_offset[3:5])
            max_hours = 12 if utc_offset[0] == "-" else 14
            if (
                minutes > 59
                or hours > max_hours
                or (hours == 14 and minutes != 0)
            ):
                raise ValueError("UTCoffset is outside the valid timezone range")

        return {
            "format_version": version,
            "registry": registry,
            "serial": serial,
            "records": records,
            "startdate": startdate,
            "enddate": enddate,
            "utc_offset": utc_offset,
            "utc_offset_raw": utc_offset_raw,
        }

    raise ValueError("no RIR version line found")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, choices=sorted(REGISTRIES))
    parser.add_argument("path", type=Path, help="local file; only the header line is read")
    args = parser.parse_args()

    try:
        with args.path.open("r", encoding="utf-8-sig", errors="strict") as stream:
            metadata = parse_rir_header(stream, args.registry)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(metadata, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
