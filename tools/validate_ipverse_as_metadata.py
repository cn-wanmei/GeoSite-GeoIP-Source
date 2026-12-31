#!/usr/bin/env python3
"""Validate the ipverse as-metadata CSV export."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

EXPECTED_FIELDS = ["asn", "handle", "description", "country-code"]
COUNTRY_CODE = re.compile(r"^(?:[A-Z]{2}|XX)$")


def validate_as_metadata_csv(path: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    count = 0
    seen_asns: set[int] = set()
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != EXPECTED_FIELDS:
                return [f"CSV header must be exactly {EXPECTED_FIELDS!r}"], 0
            for line_number, row in enumerate(reader, start=2):
                count += 1
                raw_asn = row.get("asn", "")
                try:
                    asn = int(raw_asn)
                    if not 0 <= asn <= 4294967295:
                        raise ValueError
                except (TypeError, ValueError):
                    errors.append(f"line {line_number}: asn must be an integer in 0..4294967295")
                    continue
                if asn in seen_asns:
                    errors.append(f"line {line_number}: duplicate ASN {asn}")
                seen_asns.add(asn)
                if not (row.get("handle") or "").strip():
                    errors.append(f"line {line_number}: handle must not be empty")
                if not (row.get("description") or "").strip():
                    errors.append(f"line {line_number}: description must not be empty")
                country_code = row.get("country-code") or ""
                if not COUNTRY_CODE.fullmatch(country_code):
                    errors.append(f"line {line_number}: invalid country-code {country_code!r}")
    except (OSError, UnicodeError, csv.Error) as exc:
        return [f"cannot read CSV: {exc}"], count
    if count == 0:
        errors.append("CSV must contain at least one data row")
    return errors, count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    errors, count = validate_as_metadata_csv(args.input)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: ipverse as-metadata CSV ({count} records, {args.input})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
