#!/usr/bin/env python3
"""Normalize a saved BGPKIT Broker JSON response without making network requests."""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

def parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty RFC3339 timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} is not a valid ISO-8601 timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)

def validate_http_url(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty URL")
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError(f"{field} must be an absolute HTTP(S) URL without credentials")
    return value

def parse_broker_response(raw: bytes, collector_ids: list[str], collector_operator: str,
                          broker_query_at: str, broker_version: str | None = None,
                          broker_name: str = "BGPKIT Broker", source_id: str | None = None) -> dict[str, Any]:
    if not collector_ids or any(not item.strip() for item in collector_ids):
        raise ValueError("at least one non-empty collector_id is required")
    if len(set(collector_ids)) != len(collector_ids):
        raise ValueError("collector_ids must be unique")
    if not collector_operator.strip() or not broker_name.strip():
        raise ValueError("collector_operator and broker_name must be non-empty")
    query_time = parse_timestamp(broker_query_at, "broker_query_at")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"broker response is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("broker response root must be a JSON object")
    error = payload.get("error")
    if error not in (None, ""):
        raise ValueError(f"broker API returned an error: {error}")
    data = payload.get("data")
    if not isinstance(data, list):
        raise ValueError("broker response data must be an array")
    count = payload.get("count")
    if count is not None and (not isinstance(count, int) or isinstance(count, bool) or count != len(data)):
        raise ValueError("broker response count does not match data array length")
    expected = set(collector_ids)
    selected: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"data[{index}] must be an object")
        collector, data_type = item.get("collector_id"), item.get("data_type")
        if not isinstance(collector, str) or not collector:
            raise ValueError(f"data[{index}].collector_id must be a non-empty string")
        if data_type not in {"rib", "updates"}:
            raise ValueError(f"data[{index}].data_type must be 'rib' or 'updates'")
        if collector not in expected or data_type != "rib":
            continue
        start = parse_timestamp(item.get("ts_start"), f"data[{index}].ts_start")
        end = parse_timestamp(item.get("ts_end"), f"data[{index}].ts_end")
        if end < start:
            raise ValueError(f"data[{index}].ts_end is earlier than ts_start")
        url = validate_http_url(item.get("url"), f"data[{index}].url")
        sizes = {}
        for field in ("rough_size", "exact_size"):
            value = item.get(field)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(f"data[{index}].{field} must be a non-negative integer")
            sizes[field] = value
        candidate = {"collector_id": collector, "rib_timestamp": start.isoformat().replace("+00:00", "Z"),
                     "rib_end_timestamp": end.isoformat().replace("+00:00", "Z"), "url": url, **sizes}
        previous = selected.get(collector)
        if previous is None or candidate["rib_timestamp"] > previous["rib_timestamp"]:
            selected[collector] = candidate
    missing = sorted(expected - set(selected))
    if missing:
        raise ValueError(f"no RIB item found for requested collector(s): {', '.join(missing)}")
    items = [selected[key] for key in sorted(selected)]
    digest = hashlib.sha256(raw).hexdigest()
    metadata = {"collector_ids": sorted(selected), "collector_operator": collector_operator,
                "broker_name": broker_name, "broker_version": broker_version,
                "broker_query_at": query_time.isoformat().replace("+00:00", "Z"),
                "rib_type": "RIB", "rib_timestamp": max(x["rib_timestamp"] for x in items),
                "rib_items": items, "broker_response_sha256": digest}
    result = {"metadata": metadata, "broker_response_sha256": digest}
    if source_id:
        result["source_id"] = source_id
    return result

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path)
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--collector-ids", required=True)
    parser.add_argument("--collector-operator", required=True)
    parser.add_argument("--broker-query-at", required=True)
    parser.add_argument("--broker-version")
    parser.add_argument("--broker-name", default="BGPKIT Broker")
    args = parser.parse_args()
    try:
        raw = args.response.read_bytes()
        result = parse_broker_response(raw, [x.strip() for x in args.collector_ids.split(",")],
            args.collector_operator, args.broker_query_at, args.broker_version, args.broker_name, args.source_id)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
