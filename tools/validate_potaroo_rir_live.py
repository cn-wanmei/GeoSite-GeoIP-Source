#!/usr/bin/env python3
"""Fetch live Potaroo/RIR inputs temporarily and emit aggregate-only validation evidence.\n\nThe workflow also reruns whenever a parser contract or parser regression test changes.

Raw inputs and per-ASN join details are never written to the repository or artifacts.
All downloaded bytes live inside a TemporaryDirectory and are deleted on exit.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from bisect import bisect_right
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

try:  # Support both direct script execution and unittest package imports.
    from .parse_potaroo_asnames import parse_potaroo_asnames
    from .parse_rir_asn_allocations import parse_rir_asn_allocations
except ImportError:  # pragma: no cover - exercised by the CLI workflow
    from parse_potaroo_asnames import parse_potaroo_asnames
    from parse_rir_asn_allocations import parse_rir_asn_allocations

USER_AGENT = "cn-wanmei-GeoSite-GeoIP-Source/1.0 (authorized provenance validation)"
MAX_DOWNLOAD_BYTES = 256 * 1024 * 1024
POTAROO_URL = "https://bgp.potaroo.net/cidr/autnums.html"
RIR_URLS = {
    "afrinic": (
        "https://ftp.afrinic.net/stats/afrinic/delegated-afrinic-extended-latest",
        "https://ftp.apnic.net/stats/afrinic/delegated-afrinic-extended-latest",
    ),
    "apnic": ("https://ftp.apnic.net/stats/apnic/delegated-apnic-extended-latest",),
    "arin": (
        "https://ftp.arin.net/pub/stats/arin/delegated-arin-extended-latest",
        "https://ftp.apnic.net/stats/arin/delegated-arin-extended-latest",
    ),
    "lacnic": (
        "https://ftp.lacnic.net/pub/stats/lacnic/delegated-lacnic-extended-latest",
        "https://ftp.apnic.net/stats/lacnic/delegated-lacnic-extended-latest",
    ),
    "ripencc": ("https://ftp.ripe.net/pub/stats/ripencc/delegated-ripencc-extended-latest",),
}
ATTRIBUTING_STATUSES = {"allocated", "assigned", "assigned-anycast"}


def fetch_to_path(url: str, path: Path, retries: int = 1) -> dict[str, Any]:
    """Download one source with bounded size, retry, and streaming SHA-256."""
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        print(f"[live-validation] fetching {url} (attempt {attempt}/{retries})", file=sys.stderr, flush=True)
        digest = hashlib.sha256()
        size = 0
        headers: dict[str, str] = {}
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=25) as response, path.open("wb") as output:
                headers = {
                    "etag": response.headers.get("ETag", ""),
                    "last_modified": response.headers.get("Last-Modified", ""),
                    "content_type": response.headers.get("Content-Type", ""),
                }
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_DOWNLOAD_BYTES:
                        raise ValueError(f"download exceeds {MAX_DOWNLOAD_BYTES} byte safety limit: {url}")
                    digest.update(chunk)
                    output.write(chunk)
            if size == 0:
                raise ValueError(f"empty response from {url}")
            print(f"[live-validation] fetched {url}: {size} bytes", file=sys.stderr, flush=True)
            return {
                "url": url,
                "sha256": digest.hexdigest(),
                "content_length": size,
                "etag": headers["etag"] or None,
                "last_modified": headers["last_modified"] or None,
                "content_type": headers["content_type"] or None,
                "attempt": attempt,
            }
        except (OSError, urllib.error.URLError, TimeoutError, ValueError) as exc:
            last_error = exc
            path.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(attempt * 2)
    raise RuntimeError(f"failed to fetch {url} after {retries} attempts: {last_error}") from last_error


def fetch_source_with_fallback(urls: tuple[str, ...], path: Path) -> dict[str, Any]:
    """Try the official RIR endpoint first, then an explicitly recorded mirror."""
    attempted_urls: list[str] = []
    failures: list[str] = []
    for url in urls:
        attempted_urls.append(url)
        try:
            evidence = fetch_to_path(url, path, retries=1)
            evidence["canonical_url"] = urls[0]
            evidence["fallback_used"] = url != urls[0]
            evidence["attempted_urls"] = attempted_urls
            evidence["fallback_failures"] = failures
            return evidence
        except RuntimeError as exc:
            failures.append(f"{url}: {exc}")
    raise RuntimeError("all source endpoints failed: " + " ; ".join(failures))


def build_interval_index(dataset: dict[str, Any]) -> tuple[list[int], list[dict[str, Any]]]:
    rows = dataset["allocations"]
    previous_end = -1
    for row in rows:
        if row["asn_start"] <= previous_end:
            raise ValueError(
                f"{dataset['registry']}: overlapping ASN allocation intervals "
                f"near {row['asn_start']}..{row['asn_end']}"
            )
        previous_end = row["asn_end"]
    return [row["asn_start"] for row in rows], rows


def lookup_allocation(asn: int, index: tuple[list[int], list[dict[str, Any]]]) -> dict[str, Any] | None:
    starts, rows = index
    position = bisect_right(starts, asn) - 1
    if position < 0:
        return None
    row = rows[position]
    if row["asn_start"] <= asn <= row["asn_end"] and row["status"].lower() in ATTRIBUTING_STATUSES:
        return row
    return None


def aggregate_join(potaroo: dict[str, Any], rir_datasets: list[dict[str, Any]]) -> dict[str, Any]:
    indexes = [build_interval_index(dataset) for dataset in rir_datasets]
    status_counts = {"matched": 0, "conflict": 0, "not-found": 0}
    multi_registry_match_count = 0
    country_conflict_count = 0
    country_attribution_unavailable_match_count = 0
    status_excluded_match_count = 0
    for record in potaroo["asn_records"]:
        hits: list[dict[str, Any]] = []
        for dataset, index in zip(rir_datasets, indexes):
            starts, rows = index
            position = bisect_right(starts, record["asn"]) - 1
            if position < 0:
                continue
            row = rows[position]
            if row["asn_start"] <= record["asn"] <= row["asn_end"]:
                if row["status"].lower() in ATTRIBUTING_STATUSES:
                    hits.append(row)
                else:
                    status_excluded_match_count += 1
        if not hits:
            status_counts["not-found"] += 1
            continue
        if len({row["registry"] for row in hits}) > 1:
            multi_registry_match_count += 1
        if not any(row["country_code"] is not None for row in hits):
            country_attribution_unavailable_match_count += 1
        if len({row["country_code"] for row in hits if row["country_code"] is not None}) > 1:
            status_counts["conflict"] += 1
            country_conflict_count += 1
        else:
            status_counts["matched"] += 1
    return {
        "potaroo_unique_asn_count": len(potaroo["asn_records"]),
        "rir_asn_allocation_record_count": sum(d["allocation_record_count"] for d in rir_datasets),
        "rir_ignored_non_asn_record_count": sum(d["ignored_non_asn_record_count"] for d in rir_datasets),
        "join_status_counts": status_counts,
        "multi_registry_match_count": multi_registry_match_count,
        "country_conflict_count": country_conflict_count,
        "country_attribution_unavailable_match_count": country_attribution_unavailable_match_count,
        "rir_attributing_records_without_country_count": sum(
            1 for dataset in rir_datasets
            for row in dataset["allocations"]
            if row["status"].lower() in ATTRIBUTING_STATUSES and row["country_code"] is None
        ),
        "status_excluded_match_count": status_excluded_match_count,
    }


def run_live_validation() -> dict[str, Any]:
    with TemporaryDirectory(prefix="potaroo-rir-asn-") as temp_dir:
        work = Path(temp_dir)
        potaroo_path = work / "autnums.html"
        potaroo_evidence = fetch_to_path(POTAROO_URL, potaroo_path)
        print("[live-validation] parsing Potaroo ASN names", file=sys.stderr, flush=True)
        potaroo = parse_potaroo_asnames(potaroo_path.read_bytes())
        print(f"[live-validation] parsed {potaroo['parsed_record_count']} unique Potaroo ASNs", file=sys.stderr, flush=True)

        rir_datasets: list[dict[str, Any]] = []
        rir_evidence: dict[str, Any] = {}
        for registry, urls in RIR_URLS.items():
            path = work / f"delegated-{registry}-extended-latest"
            evidence = fetch_source_with_fallback(urls, path)
            print(f"[live-validation] parsing {registry} ASN allocation records", file=sys.stderr, flush=True)
            with path.open("r", encoding="utf-8-sig", errors="strict") as stream:
                dataset = parse_rir_asn_allocations(stream, registry)
            print(f"[live-validation] parsed {registry}: {dataset['allocation_record_count']} ASN allocation records", file=sys.stderr, flush=True)
            rir_evidence[registry] = {
                **evidence,
                "header": dataset["header"],
                "asn_allocation_record_count": dataset["allocation_record_count"],
                "ignored_non_asn_record_count": dataset["ignored_non_asn_record_count"],
            }
            rir_datasets.append(dataset)

        report = {
            "report_schema_version": "1.0.0",
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "execution_mode": "authorized-temporary-fetch-no-retention",
            "raw_inputs_retained": False,
            "per_asn_join_details_emitted": False,
            "potaroo": {
                **potaroo_evidence,
                "parser_version": potaroo["parser_version"],
                "parsed_unique_asn_count": potaroo["parsed_record_count"],
            },
            "rir_sources": rir_evidence,
            "aggregate_join": aggregate_join(potaroo, rir_datasets),
            "limitations": [
                "Potaroo country suffixes are not used as country attribution.",
                "RIR country_code is registry allocation metadata, not proof of current routing location.",
                "This report is aggregate-only; no ASN/name/join rows are emitted.",
                "Source redistribution licenses remain under review; this run does not approve publication.",
            ],
        }
        return report


def main() -> int:
    try:
        report = run_live_validation()
    except Exception as exc:
        print(f"LIVE_VALIDATION_FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
