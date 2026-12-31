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

PARSER_VERSION = "1.1.0"
SOURCE_ID = "geoip.china-operator-ip.asn.potaroo"
SOURCE_URL = "https://bgp.potaroo.net/cidr/autnums.html"
ASN_PATTERN = re.compile(r"(?<![A-Za-z0-9-])AS([0-9]{1,10})(?=\s|$)", re.IGNORECASE)
MAX_ASN = 4_294_967_295


class VisibleTextParser(HTMLParser):
    """Extract visible text while ignoring script/style payloads."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        elif tag.lower() in {"br", "p", "div", "tr", "td", "th", "li"}:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag.lower() in {"br", "p", "div", "tr", "td", "th", "li"}:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)

    def visible_text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()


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
    matches = list(ASN_PATTERN.finditer(text))
    if not matches:
        raise ValueError("no ASN records found in Potaroo HTML")

    records: list[dict[str, Any]] = []
    seen: dict[int, str] = {}
    for index, match in enumerate(matches):
        asn = int(match.group(1))
        if asn < 1 or asn > MAX_ASN:
            raise ValueError(f"ASN is outside the valid 32-bit public range: AS{asn}")
        if index + 1 < len(matches) and int(matches[index + 1].group(1)) == asn:
            between = text[match.end():matches[index + 1].start()]
            if not between.strip(" \t\r\n-–—:"):
                # Potaroo can repeat an ASN as a link label and as the first
                # visible token of its own description; use the latter token.
                continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        description = re.sub(r"\s+", " ", text[match.end():end]).strip(" \t\r\n-–—:")
        if not description:
            raise ValueError(f"AS{asn} has an empty description")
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
