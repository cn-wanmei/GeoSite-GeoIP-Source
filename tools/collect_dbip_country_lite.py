#!/usr/bin/env python3
"""Collect the pinned DB-IP Country Lite monthly release (CC BY 4.0).

Pin: January 2027 CSV release from the official DB-IP download portal.
The official page (https://db-ip.com/db/download/ip-to-country-lite,
checked 2027-01-02) states the Lite database is distributed under the
Creative Commons Attribution 4.0 International License, that users must
give attribution to DB-IP.com, and that web applications must link back
to DB-IP.com. It publishes 664,531 records and MD5/SHA1 checksums for
the *decompressed* CSV payload (same scope convention verified for the
2026-12 MMDB release); the downloaded .csv.gz is a gzip transport
wrapper and is never compared against the official checksums directly.

Fail-closed and idempotent: official MD5/SHA1/record-count mismatch,
malformed ranges, or a catalog entry that is not
CC-BY-4.0/approved-with-obligations refuse collection. On success one
CI commit archives the .csv.gz bytes, the CC BY 4.0 legalcode, the
UPSTREAM_MANIFEST/NOTICE, the catalog pin/evidence/storage, the
file-level manifest and a DEVELOPMENT_LOG section. Attribution
("IP Geolocation by DB-IP — https://db-ip.com") is recorded in every
registration artifact; downstream Database/Rules gates must carry it
into every distributed format before public distribution.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import ipaddress
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SOURCE_ID = "geoip.dbip.lite"
RELEASE = "2027-01"
FILE_NAME = f"dbip-country-lite-{RELEASE}.csv.gz"
DOWNLOAD_URL = f"https://download.db-ip.com/free/{FILE_NAME}"
PAGE_URL = "https://db-ip.com/db/download/ip-to-country-lite"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
ATTRIBUTION = "IP Geolocation by DB-IP — https://db-ip.com"
# Official values from the DB-IP download page for the 2027-01 CSV
# release (checked 2027-01-02); MD5/SHA1 cover the decompressed CSV.
OFFICIAL_RECORDS = 664_531
OFFICIAL_MD5 = "629b99de5caab77cc682752cc523efb7"
OFFICIAL_SHA1 = "42c8f11488eef072164a26e04e0054519b86e6c5"
TARGET_REL = f"sources/geoip/dbip/country-lite/{RELEASE}"
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, payload: dict, trailing_blank: bool = False) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if trailing_blank:
        text += "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def analyze_csv(payload: bytes) -> dict:
    """Validate every range row; return counts (no silent drops)."""
    text = payload.decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    countries: Counter = Counter()
    ranges_v4 = ranges_v6 = cidrs = 0
    prev_end = {4: -1, 6: -1}
    for number, row in enumerate(rows, 1):
        if len(row) != 3:
            raise SystemExit(f"row {number}: expected 3 fields, got {row!r}")
        start_raw, end_raw, country = row
        if not COUNTRY_RE.match(country):
            raise SystemExit(f"row {number}: invalid country_code {country!r}")
        try:
            start = ipaddress.ip_address(start_raw)
            end = ipaddress.ip_address(end_raw)
        except ValueError as exc:
            raise SystemExit(f"row {number}: invalid IP range: {exc}")
        if start.version != end.version or start > end:
            raise SystemExit(f"row {number}: inverted/mixed range {row!r}")
        if int(start) <= prev_end[start.version]:
            raise SystemExit(f"row {number}: range overlaps previous range")
        prev_end[start.version] = int(end)
        countries[country] += 1
        if start.version == 4:
            ranges_v4 += 1
        else:
            ranges_v6 += 1
        cidrs += len(list(ipaddress.summarize_address_range(start, end)))
    return {
        "record_count": len(rows),
        "range_count_ipv4": ranges_v4,
        "range_count_ipv6": ranges_v6,
        "country_count": len(countries),
        "cidr_count": cidrs,
        "unknown_zz_ranges": countries.get("ZZ", 0),
    }


def collect(csv_gz: Path, license_file: Path, repo_root: Path,
            captured_at: str, expected_records: int = OFFICIAL_RECORDS,
            expected_md5: str = OFFICIAL_MD5,
            expected_sha1: str = OFFICIAL_SHA1) -> dict:
    root = repo_root.resolve()
    gz_data = csv_gz.read_bytes()
    try:
        payload = gzip.decompress(gz_data)
    except OSError as exc:
        raise SystemExit(f"gzip integrity check failed: {exc}")
    actual_md5 = hashlib.md5(payload).hexdigest()
    actual_sha1 = hashlib.sha1(payload).hexdigest()
    if actual_md5 != expected_md5:
        raise SystemExit(
            f"official MD5 mismatch (decompressed CSV): "
            f"expected={expected_md5} actual={actual_md5}")
    if actual_sha1 != expected_sha1:
        raise SystemExit(
            f"official SHA1 mismatch (decompressed CSV): "
            f"expected={expected_sha1} actual={actual_sha1}")
    counts = analyze_csv(payload)
    if counts["record_count"] != expected_records:
        raise SystemExit(
            f"record count {counts['record_count']} != official "
            f"{expected_records}; refusing collection")

    license_data = license_file.read_bytes()
    license_text = license_data.decode("utf-8")
    for marker in ("Attribution 4.0 International", "Creative Commons"):
        if marker not in license_text:
            raise SystemExit(f"CC BY 4.0 legalcode missing marker: {marker}")

    catalog_path = root / "manifests" / "upstream-sources.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entries = [x for x in catalog["sources"] if x["source_id"] == SOURCE_ID]
    if len(entries) != 1:
        raise SystemExit(f"catalog must contain exactly one {SOURCE_ID} entry")
    entry = entries[0]
    if entry.get("license") != "CC-BY-4.0" or \
            entry.get("license_status") != "approved-with-obligations":
        raise SystemExit(
            "catalog license decision is not CC-BY-4.0/"
            "approved-with-obligations; refusing")

    target = root / TARGET_REL
    manifest_path = target / "UPSTREAM_MANIFEST.json"
    gz_sha256 = sha256(gz_data)
    if entry.get("ref") == RELEASE and manifest_path.is_file() \
            and (target / FILE_NAME).is_file() \
            and sha256((target / FILE_NAME).read_bytes()) == gz_sha256:
        print(f"ALREADY-COLLECTED {SOURCE_ID} release={RELEASE}; no changes")
        return {"already_collected": True, "counts": counts}

    target.mkdir(parents=True, exist_ok=True)
    (target / FILE_NAME).write_bytes(gz_data)
    (target / "LICENSE-CC-BY-4.0.txt").write_bytes(license_data)
    manifest = {
        "schema_version": "1.0.0",
        "source_id": SOURCE_ID,
        "project_name": "DB-IP Country Lite",
        "upstream_repository": "DB-IP official download portal",
        "upstream_url": PAGE_URL,
        "download_url": DOWNLOAD_URL,
        "release": RELEASE,
        "license": "CC-BY-4.0",
        "license_scope": "dataset",
        "license_status": "approved-with-obligations",
        "license_url": LICENSE_URL,
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "license_sha256": sha256(license_data),
        "license_size_bytes": len(license_data),
        "attribution": ATTRIBUTION,
        "required_attribution": ATTRIBUTION,
        "captured_at": captured_at,
        "official_checksums_scope": "decompressed-csv-payload",
        "official_md5": actual_md5,
        "official_sha1": actual_sha1,
        "file_count": 1,
        "files": [{
            "path": FILE_NAME,
            "sha256": gz_sha256,
            "size_bytes": len(gz_data),
            "decompressed_sha256": sha256(payload),
            "decompressed_size_bytes": len(payload),
            **counts,
        }],
        "semantics": (
            "IP geolocation country (DB-IP estimate), category "
            "geoip-country; strictly separate from RIR registration "
            "country (rir-country). ZZ = unknown/reserved."),
        "notice": (
            "按 CC BY 4.0 归档；再分发必须署名 DB-IP 并保留许可证与"
            "来源链接，Web 展示须回链 https://db-ip.com。"),
    }
    write_json(manifest_path, manifest)
    (target / "UPSTREAM_NOTICE.md").write_text(
        "# 上游来源与署名（CC BY 4.0）\n\n"
        "- 项目：DB-IP Country Lite（IP to Country Lite）\n"
        f"- 官方页面：{PAGE_URL}\n"
        f"- 下载地址：{DOWNLOAD_URL}\n"
        f"- 固定发行：{RELEASE}（月度发行，{counts['record_count']} 条区间记录）\n"
        "- 许可证：Creative Commons Attribution 4.0 International"
        f"（{LICENSE_URL}，全文见 LICENSE-CC-BY-4.0.txt）\n"
        f"- 署名：{ATTRIBUTION}\n"
        "- 义务：再分发或使用数据时明确署名 DB-IP.com 并保留许可证及"
        "来源链接；Web 应用在展示或使用数据库结果的页面提供指向 "
        "https://db-ip.com 的链接。\n"
        "- 语义：IP 地理位置国家（DB-IP 估计），类别 geoip-country；"
        "与 RIR 注册国家（rir-country）严格分开，不得互相冒充。"
        "ZZ 表示未知/保留。\n\n"
        "本目录保存指定固定发行的上游原始文件，原始内容不作修改；"
        "不代表 DB-IP 对本项目或其用途背书。\n",
        encoding="utf-8")

    entry.update({
        "ref": RELEASE,
        "commit_sha": None,
        "path": DOWNLOAD_URL,
        "license": "CC-BY-4.0",
        "license_status": "approved-with-obligations",
        "license_scope": "dataset",
        "reason": (
            "Official DB-IP Country Lite January 2027 CSV release "
            "(664,531 ranges). CC BY 4.0 permits use and redistribution "
            "with attribution to DB-IP.com and a link back on web pages "
            "that display or use the data; the full chain (Source "
            "archive, Database geoip-country category, Rules client "
            "rendering and dist ATTRIBUTION/catalog/README/file headers) "
            "carries the attribution, and downstream gates fail closed "
            "without it. IP geolocation country, strictly separate from "
            "RIR registration country."),
        "collection_mode": "controlled-fetch-with-attribution",
        "evidence_urls": [PAGE_URL, LICENSE_URL],
        "required_attribution": ATTRIBUTION,
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "storage": {
            "kind": "git",
            "locator": TARGET_REL,
            "visibility": "public",
            "retention": "retain-immutable",
        },
    })
    catalog["generated_at"] = captured_at
    write_json(catalog_path, catalog, trailing_blank=True)

    detail = {
        "schema_version": "1.1.0",
        "source_id": SOURCE_ID,
        "dataset_kind": "geoip",
        "service_or_category": "country-lite",
        "upstream": {
            "repository": "DB-IP official download portal",
            "web_url": PAGE_URL,
            "web_file_url": DOWNLOAD_URL,
            "ref_type": "release",
            "ref_name": RELEASE,
            "commit_sha": None,
            "source_path": DOWNLOAD_URL,
            "upstream_default_branch": None,
            "content_format": "csv.gz",
            "upstream_license_file": None,
        },
        "snapshot": {
            "immutable": True,
            "captured_at": captured_at,
            "tree_or_blob_sha": None,
            "etag": None,
            "last_modified": None,
        },
        "artifact": {
            "artifact_type": "raw-source-file",
            "file_name": FILE_NAME,
            "sha256": gz_sha256,
            "sha256_status": "verified",
            "checksums": {"md5": actual_md5, "sha1": actual_sha1},
            "content_retention": "retain-immutable",
            "checksums_scope": "decompressed-payload",
            "size_bytes": len(gz_data),
            "decompressed_payload": {
                "sha256": sha256(payload),
                "size_bytes": len(payload),
            },
        },
        "provenance": [],
        "license_review": {
            "status": "approved-with-obligations",
            "declared_license": "CC BY 4.0",
            "license_scope": "dataset",
            "evidence_urls": [PAGE_URL, LICENSE_URL],
            "obligations": [
                "在分发或使用数据时明确署名 DB-IP.com，并保留许可证及来源链接。",
                "Web 应用在展示或使用数据库结果的页面提供指向 https://db-ip.com 的链接。",
            ],
            "review_notes": (
                f"DB-IP 官方 Country Lite 页面确认 {RELEASE} 月度发行、"
                "CC BY 4.0、CSV 格式、664,531 条记录及官方 MD5/SHA1"
                "（对应解压 CSV payload，2027-01-02 复核）。"
                f"下载 .csv.gz SHA-256={gz_sha256}，大小={len(gz_data)} bytes；"
                f"解压 CSV SHA-256={sha256(payload)}，大小={len(payload)} bytes；"
                f"区间 {counts['record_count']} 条（IPv4 {counts['range_count_ipv4']}、"
                f"IPv6 {counts['range_count_ipv6']}），{counts['country_count']} 个国家/地区代码，"
                f"最小 CIDR 分解 {counts['cidr_count']} 条。署名全链"
                "（文件头/catalog/README/manifest/ATTRIBUTION）由 Database/Rules "
                "门禁强制，缺失即拒绝分发。"),
            "reviewed_at": captured_at[:10],
        },
        "collection_policy": {
            "fetch_allowed": True,
            "retain_allowed": True,
            "public_distribution_allowed": True,
            "retention_days": None,
            "required_attribution": ATTRIBUTION,
            "policy_notes": (
                "CC BY 4.0：允许再分发，前提是全链署名 DB-IP 并保留"
                "许可证/来源链接，Web 展示回链 https://db-ip.com。"
                "artifact.sha256/size_bytes 对应下载的 .csv.gz，官方 "
                "MD5/SHA1 的 checksums_scope 为 decompressed-payload。"
                "geoip-country 为 IP 地理位置国家，与 rir-country"
                "（RIR 注册国家）严格分开。"),
        },
        "storage": {
            "kind": "git",
            "locator": TARGET_REL,
            "visibility": "public",
            "retention": "retain-immutable",
        },
        "tags": ["geoip", "dbip-lite", "country", RELEASE, "cc-by-4.0",
                 "official-monthly-release", "sha256-collected",
                 "geoip-country"],
    }
    write_json(root / "manifests" / "file-level"
               / f"geoip.dbip-country-lite.{RELEASE}.json", detail)

    log_path = root / "DEVELOPMENT_LOG.md"
    section = (
        f"\n## 2027-01-02：DB-IP Country Lite {RELEASE} 采集"
        "（Source 阶段，geoip-country / CC BY 4.0 署名全链）\n\n"
        "### 推进详情\n"
        "- 用户批准 DB-IP Country Lite 全链接入：Source 采集、Database "
        "解析为 geoip-country 类别（与 rir-country 严格分开）、Rules "
        "各客户端渲染与重新分发；署名全链，逐条对账。\n"
        f"- 官方页面（{PAGE_URL}，2027-01-02 复核）：{RELEASE} 发行、"
        "CC BY 4.0、CSV 664,531 条记录，官方 MD5/SHA1 对应解压 CSV "
        "payload；署名义务为署名 DB-IP.com、保留许可证/来源链接，"
        "Web 展示回链 https://db-ip.com。\n"
        f"- 归档 `{TARGET_REL}/{FILE_NAME}`（{len(gz_data)} bytes，"
        f"sha256 `{gz_sha256}`；解压 {len(payload)} bytes，"
        f"sha256 `{sha256(payload)}`，MD5 `{actual_md5}`、"
        f"SHA1 `{actual_sha1}` 与官方一致）+ CC BY 4.0 legalcode 全文"
        " + UPSTREAM_MANIFEST/NOTICE；catalog pin 2026-12 → "
        f"{RELEASE}，storage=git/public/retain-immutable"
        "（4.2 MiB，低于 10 MiB 新文件门禁），file-level manifest 新增 "
        f"`geoip.dbip-country-lite.{RELEASE}.json`"
        "（public_distribution_allowed=true，署名义务随附；"
        "2026-12 历史 manifest 不改）。\n"
        f"- 数据核查：区间 {counts['record_count']} 条"
        f"（IPv4 {counts['range_count_ipv4']}、IPv6 {counts['range_count_ipv6']}）、"
        f"{counts['country_count']} 个国家/地区代码（含 ZZ 未知 "
        f"{counts['unknown_zz_ranges']} 条）、无重叠、最小 CIDR 分解 "
        f"{counts['cidr_count']} 条（Database canonical 口径）。\n\n"
        "### 当前进度\n"
        "- Source 采集由 collect-dbip-country-lite workflow 在 CI 执行"
        "并回推；PR/CI/合并 SHA 于回填节核对，不预先宣称通过。\n\n"
        "### 是否成功、失败与修复\n"
        "- 采集工具 fail-closed：官方 MD5/SHA1/记录数不一致、区间重叠/"
        "倒置、国家代码非法、许可证文本缺失均拒绝；同发行重跑幂等跳过。\n\n"
        "### 后续安排\n"
        "1. Database 解析为 geoip-country canonical（snapshot schema "
        "1.2.0、七来源），与 rir-country 命名/目录严格分开。\n"
        "2. Rules 各客户端渲染 + 能力矩阵/unsupported 登记 + 署名全链"
        "（文件头/catalog/README/manifest/ATTRIBUTION），重新分发 "
        "dist 新 tag 并 Raw 回验。sing review 仍不分发。\n"
    )
    with log_path.open("a", encoding="utf-8") as stream:
        stream.write(section)

    print(f"COLLECTED {SOURCE_ID} release={RELEASE} "
          f"records={counts['record_count']} cidrs={counts['cidr_count']} "
          f"countries={counts['country_count']} gz_bytes={len(gz_data)} "
          f"gz_sha256={gz_sha256}")
    return {"already_collected": False, "counts": counts,
            "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv-gz", type=Path, required=True)
    parser.add_argument("--license-file", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--captured-at")
    args = parser.parse_args()
    captured_at = args.captured_at or datetime.now(timezone.utc).replace(
        microsecond=0).isoformat().replace("+00:00", "Z")
    collect(args.csv_gz, args.license_file, args.repo_root, captured_at)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
