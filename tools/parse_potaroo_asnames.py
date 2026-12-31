#!/usr/bin/env python3
"""Parse Potaroo CIDR Report autnums.html into deterministic ASN name metadata.

This tool only parses a locally saved HTML response. It never performs network I/O.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

PARSER_VERSION = "1.2.0"
SOURCE_ID = "geoip.china-operator-ip.asn.potaroo"
SOURCE_URL = "https://bgp.potaroo.net/cidr/autnums.html"
ASN_PATTERN = re.compile(r"(?<![A-Za-z0-9-])AS([0-9]{1,10})(?=\s|$)", re.IGNORECASE)
MAX_ASN = 4_294_967_295


class VisibleTextParser(HTMLParser):
    """Extract visible text while preserving HTML row boundaries."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        elif tag in {"br", "p", "div", "tr", "li"}:
            self.parts.append("\n")
        elif tag in {"td", "th"}:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag in {"br", "p", "div", "tr", "li"}:
            self.parts.append("\n")
        elif tag in {"td", "th"}:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)

    def visible_text(self) -> str:
        lines: list[str] = []
        for raw_line in "".join(self.parts).splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()
            if line:
                lines.append(line)
        return "\n".join(lines)


def parse_potaroo_asnames(raw: bytes) -> dict[str, Any]:
    try:
        html = raw.decode("utf-8-sig", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"input is not valid UTF-8 HTML: {exc}") from exc

    document = VisibleTextParser()
    try:
        document.feed(html)
        document.close()
    except Exception as exc:
        raise ValueError(f"cannot parse HTML document: {exc}") from exc

    text = document.visible_text()
    if not text:
        raise ValueError("no ASN records found in Potaroo HTML")

    records: list[dict[str, Any]] = []
    seen: dict[int, str] = {}
    for line_number, row_text in enumerate(text.splitlines(), start=1):
        matches = list(ASN_PATTERN.finditer(row_text))
        if not matches:
            continue

        # The first ASN token in each HTML row is the record key. Some rows
        # repeat it immediately after the anchor; skip that duplicate label.
        match = matches[0]
        if len(matches) > 1 and int(matches[1].group(1)) == int(match.group(1)):
            between = row_text[match.end():matches[1].start()]
            if not between.strip(" \t\r\n-–—:"):
                match = matches[1]

        asn = int(match.group(1))
        if asn < 1 or asn > MAX_ASN:
            raise ValueError(
                f"line {line_number}: ASN is outside the valid 32-bit public range: AS{asn}"
            )
        description = re.sub(r"\s+", " ", row_text[match.end():]).strip(" \t\r\n-–—:")
        if not description:
            raise ValueError(f"line {line_number}: AS{asn} has an empty description")

        previous = seen.get(asn)
        if previous is not None:
            if previous != description:
                raise ValueError(f"conflicting duplicate ASN record: AS{asn}")
            continue
        seen[asn] = description
        records.append({
            "asn": asn,
            "asn_text": f"AS{asn}",
            "description": description,
        })

    if not records:
        raise ValueError("no ASN records found in Potaroo HTML")

    records.sort(key=lambda item: item["asn"])
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "source_id": SOURCE_ID,
        "source_url": SOURCE_URL,
        "parser_version": PARSER_VERSION,
        "input_sha256": digest,
        "parsed_record_count": len(records),
        "country_code_source": "not-provided-as-a-separate-field-by-this-parser",
        "asn_records": records,
    }


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("html_file", type=Path, help="locally saved autnums.html")
    cli.add_argument("--output", type=Path, help="optional JSON output path")
    args = cli.parse_args()
    try:
        result = parse_potaroo_asnames(args.html_file.read_bytes())
        encoded = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        if args.output:
            args.output.write_text(encoded, encoding="utf-8")
        else:
            print(encoded, end="")
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
