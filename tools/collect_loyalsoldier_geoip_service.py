#!/usr/bin/env python3
"""Collect the pinned Loyalsoldier/geoip service prefix sets.

User-approved 2027-01-02: GEOIP google/netflix/telegram/twitter are
included per the upstream license. The upstream repository carries
CC-BY-SA-4.0 (LICENSE) and GPL-3.0 (LICENSE-GPL) side by side without
dividing code/data scope, and its README states both plus the
MaxMind attribution sentence ("This product includes GeoLite2 data
created by MaxMind, available from https://www.maxmind.com."). The
four service sets are official-feed (google/telegram only) union
MaxMind GeoLite2 ASN selections (netflix/twitter are ASN-only), so
the GeoLite EULA obligations ride along: attribution, share-alike,
downstream obligations, and -- critically -- only the latest version
is distributed; a superseded version must stop being used and be
destroyed within 30 days of the new version's publication.

Retention policy implemented here and downstream (Database/Rules):
- Source archives exactly one (the latest pinned) version under
  sources/geoip/loyalsoldier/service/<release>/; collecting a newer
  pin removes the superseded archive directory from the tree in the
  same commit (storage.retention=delete-per-obligations). Git
  history/tags cannot be erased by tree deletion and are recorded
  honestly in docs/GEOIP_SERVICE.md; no old version is ever
  re-distributed.
- Rules dist carries only the latest version; previous dist tags
  are retained per the general tag policy but must be deleted
  within 30 days after a GEOIP-bearing successor is published
  (documented obligation, checked at each pin upgrade).

Fail-closed: pinned release/commit, per-file SHA-256, record counts,
canonical CIDR form, duplicates and license texts are all verified;
the catalog entry must already be approved-with-obligations.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
from datetime import datetime, timezone
from pathlib import Path

SOURCE_ID = "geoip.loyalsoldier.geoip"
RELEASE = "202612310016"
RELEASE_COMMIT = "5f9d62ce7792bc54d7ce7597baed6194d9519b3a"
MASTER_COMMIT = "18316e94e87170d4888258b87d1920e05ff2b721"
LICENSE = "CC-BY-SA-4.0 AND GPL-3.0-only"
ATTRIBUTION = (
    "GeoIP service prefix sets by Loyalsoldier/geoip "
    "(CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data "
    "created by MaxMind, available from https://www.maxmind.com.")
TARGET_REL = f"sources/geoip/loyalsoldier/service/{RELEASE}"
# category -> (records, ipv4, ipv6, sha256, size_bytes) at the pin.
CATEGORIES = {
    "google": (6733, 3036, 3697,
               "9896acd360e102dbf0beaf4b0f7ab6491cb9c531a2bb269ee6b319ea091e7de8",
               137181),
    "netflix": (122, 36, 86,
                "d7c71269113609b715d66f6986bec29774527d2d131cbc0dea9c7280dcc5c779",
                2245),
    "telegram": (12, 8, 4,
                 "53437464eec1ac4396b00e8b6ad427ed0cf54bfac6339575a2cef48d8753e961",
                 193),
    "twitter": (20, 17, 3,
                "655a38a1c06a6131c4c705783c00b033a187d6c39bf15fde4b936207f4c00961",
                323),
}
LICENSE_FILES = {
    "LICENSE-CC-BY-SA-4.0.txt": (
        "5e436ff8ffbb77d8607220e9bce20c8915d860010feeb6c1ebef5a85688e9b39",
        "Attribution-ShareAlike 4.0 International"),
    "LICENSE-GPL-3.0.txt": (
        "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986",
        "GNU GENERAL PUBLIC LICENSE"),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, payload: dict, trailing_blank: bool = False) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if trailing_blank:
        text += "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def analyze_category(category: str, data: bytes) -> dict:
    records, v4, v6, digest, size = CATEGORIES[category]
    if len(data) != size or sha256(data) != digest:
        raise SystemExit(
            f"{category}: size/sha256 mismatch vs pin "
            f"(size {len(data)} vs {size}, sha256 {sha256(data)} vs {digest})")
    lines = [line.strip() for line in data.decode("utf-8").splitlines()
             if line.strip()]
    if len(lines) != records or len(set(lines)) != records:
        raise SystemExit(
            f"{category}: record/unique count {len(lines)}/"
            f"{len(set(lines))} != pinned {records}")
    families = {4: 0, 6: 0}
    for line in lines:
        try:
            network = ipaddress.ip_network(line, strict=True)
        except ValueError as exc:
            raise SystemExit(f"{category}: non-canonical CIDR {line!r}: {exc}")
        if str(network) != line:
            raise SystemExit(f"{category}: CIDR not in canonical form {line!r}")
        families[network.version] += 1
    if families[4] != v4 or families[6] != v6:
        raise SystemExit(
            f"{category}: family split {families} != pinned v4={v4} v6={v6}")
    return {"category": category, "path": f"text/{category}.txt",
            "sha256": digest, "size_bytes": size,
            "record_count": records, "cidr_count_ipv4": v4,
            "cidr_count_ipv6": v6}


def collect(input_dir: Path, repo_root: Path, captured_at: str) -> dict:
    root = repo_root.resolve()
    files = []
    payloads = {}
    for category in CATEGORIES:
        data = (input_dir / f"{category}.txt").read_bytes()
        payloads[category] = data
        files.append(analyze_category(category, data))
    license_payloads = {}
    for name, (digest, marker) in LICENSE_FILES.items():
        data = (input_dir / name).read_bytes()
        if sha256(data) != digest or marker not in data.decode("utf-8"):
            raise SystemExit(f"license file {name} mismatch vs pin/marker")
        license_payloads[name] = data

    catalog_path = root / "manifests" / "upstream-sources.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entries = [x for x in catalog["sources"] if x["source_id"] == SOURCE_ID]
    if len(entries) != 1:
        raise SystemExit(f"catalog must contain exactly one {SOURCE_ID} entry")
    entry = entries[0]
    if entry.get("license") != LICENSE or \
            entry.get("license_status") != "approved-with-obligations":
        raise SystemExit(
            "catalog license decision is not "
            f"{LICENSE}/approved-with-obligations; refusing")

    target = root / TARGET_REL
    manifest_path = target / "UPSTREAM_MANIFEST.json"
    if entry.get("ref") == RELEASE and manifest_path.is_file() and all(
            (target / "text" / f"{c}.txt").is_file()
            and sha256((target / "text" / f"{c}.txt").read_bytes())
            == CATEGORIES[c][3] for c in CATEGORIES):
        print(f"ALREADY-COLLECTED {SOURCE_ID} release={RELEASE}; no changes")
        return {"already_collected": True, "files": files}

    # Latest-only retention: a superseded archive leaves the tree in
    # the same commit (30-day destruction obligation; see docstring).
    service_root = root / "sources/geoip/loyalsoldier/service"
    if service_root.is_dir():
        for old in service_root.iterdir():
            if old.is_dir() and old.name != RELEASE:
                raise SystemExit(
                    f"superseded archive {old} present; remove it in the "
                    "pin-upgrade PR (30-day destruction) before collecting")

    (target / "text").mkdir(parents=True, exist_ok=True)
    for category, data in payloads.items():
        (target / "text" / f"{category}.txt").write_bytes(data)
    for name, data in license_payloads.items():
        (target / name).write_bytes(data)
    total_records = sum(f["record_count"] for f in files)
    manifest = {
        "schema_version": "1.0.0",
        "source_id": SOURCE_ID,
        "project_name": "Loyalsoldier/geoip service prefix sets",
        "upstream_repository": "Loyalsoldier/geoip",
        "upstream_url": "https://github.com/Loyalsoldier/geoip",
        "release": RELEASE,
        "release_commit_sha": RELEASE_COMMIT,
        "master_commit_sha": MASTER_COMMIT,
        "license": LICENSE,
        "license_scope": "repository",
        "license_status": "approved-with-obligations",
        "license_files": [
            {"path": name, "sha256": digest,
             "size_bytes": len(license_payloads[name])}
            for name, (digest, _marker) in LICENSE_FILES.items()],
        "attribution": ATTRIBUTION,
        "required_attribution": ATTRIBUTION,
        "captured_at": captured_at,
        "categories": sorted(CATEGORIES),
        "file_count": len(files),
        "total_records": total_records,
        "files": files,
        "semantics": (
            "Service prefix sets (google/netflix/telegram/twitter), "
            "category geoip-service; official feed (google/telegram) "
            "union MaxMind GeoLite2 ASN selection (netflix/twitter "
            "ASN-only). Not IP geolocation country (geoip-country) "
            "and not RIR registration country (rir-country)."),
        "retention": (
            "Latest version only: superseded versions stop being "
            "distributed immediately and are destroyed within 30 "
            "days of the successor's publication (GeoLite EULA); "
            "see docs/GEOIP_SERVICE.md."),
        "notice": (
            "按 CC-BY-SA-4.0 与 GPL-3.0 双许可归档（上游未划分代码/数据"
            "范围，两份许可证全文随附）；含 MaxMind GeoLite2 派生数据，"
            "再分发必须保留署名、share-alike 与下游同等义务，旧版在"
            "新版发布后 30 天内停止使用并销毁。"),
    }
    write_json(manifest_path, manifest)
    (target / "UPSTREAM_NOTICE.md").write_text(
        "# 上游来源与署名（CC-BY-SA-4.0 / GPL-3.0 + MaxMind GeoLite2）\n\n"
        "- 项目：Loyalsoldier/geoip 服务类前缀集"
        "（google / netflix / telegram / twitter）\n"
        "- 上游：https://github.com/Loyalsoldier/geoip\n"
        f"- 固定发行：{RELEASE}（release 分支 commit "
        f"`{RELEASE_COMMIT}`；master commit `{MASTER_COMMIT}`）\n"
        "- 许可证：CC-BY-SA-4.0（LICENSE-CC-BY-SA-4.0.txt）与 "
        "GPL-3.0（LICENSE-GPL-3.0.txt）双文件，上游未划分代码/数据"
        "各自适用范围，两份全文随附、不得只取其一标注。\n"
        f"- 署名：{ATTRIBUTION}\n"
        "- 来源构成：google/telegram = 官方 feed ∪ MaxMind GeoLite2 "
        "ASN 筛选；netflix/twitter = 纯 MaxMind GeoLite2 ASN 筛选"
        "（无官方 feed）；逐条 provenance 上游未标注。\n"
        "- 义务：署名、share-alike、下游承担相同或实质相似义务；"
        "**仅分发最新版，旧版在新版发布后 30 天内停止使用并销毁**"
        "（GeoLite EULA）；不得用于识别特定家庭/个人/街道地址，"
        "FCRA 用途限制适用。\n"
        "- 语义：服务前缀集，类别 `geoip-service`；不是 IP 地理位置"
        "国家（`geoip-country`），也不是 RIR 注册国家"
        "（`rir-country`），三者严格分开、不得互相冒充。\n\n"
        "本目录保存指定固定发行的上游原始文件，原始内容不作修改；"
        "不代表 Loyalsoldier 或 MaxMind 对本项目或其用途背书。\n",
        encoding="utf-8")

    entry.update({
        "ref": RELEASE,
        "commit_sha": RELEASE_COMMIT,
        "path": "text/{google,netflix,telegram,twitter}.txt",
        "license": LICENSE,
        "license_status": "approved-with-obligations",
        "license_scope": "repository",
        "reason": (
            "User-approved 2027-01-02 per upstream license: "
            "Loyalsoldier/geoip service sets google/netflix/telegram/"
            "twitter (6,887 CIDRs at release 202612310016) under "
            "CC-BY-SA-4.0 + GPL-3.0 dual license files (scope not "
            "divided upstream; both texts ship) with MaxMind "
            "GeoLite2 attribution and EULA obligations: share-alike, "
            "downstream obligations, latest-version-only "
            "distribution and destruction of superseded versions "
            "within 30 days. Category geoip-service, strictly "
            "separate from geoip-country (DB-IP geolocation) and "
            "rir-country (RIR registration)."),
        "collection_mode": "controlled-fetch-with-attribution",
        "evidence_urls": [
            "https://github.com/Loyalsoldier/geoip/blob/master/README.md",
            "https://creativecommons.org/licenses/by-sa/4.0/",
            "https://www.maxmind.com/en/geolite/eula",
        ],
        "required_attribution": ATTRIBUTION,
        "license_file": "LICENSE-CC-BY-SA-4.0.txt",
        "storage": {
            "kind": "git",
            "locator": TARGET_REL,
            "visibility": "public",
            "retention": "delete-per-obligations",
        },
    })
    catalog["generated_at"] = captured_at
    write_json(catalog_path, catalog, trailing_blank=True)

    aggregate = sha256("".join(
        f"{f['category']}\0{f['sha256']}\n" for f in files).encode())
    detail = {
        "schema_version": "1.1.0",
        "source_id": SOURCE_ID,
        "dataset_kind": "geoip",
        "service_or_category": "geoip-service",
        "upstream": {
            "repository": "Loyalsoldier/geoip",
            "web_url": "https://github.com/Loyalsoldier/geoip",
            "web_file_url": (
                "https://raw.githubusercontent.com/Loyalsoldier/geoip/"
                f"{RELEASE_COMMIT}/text/google.txt"),
            "ref_type": "release",
            "ref_name": RELEASE,
            "commit_sha": RELEASE_COMMIT,
            "source_path": "text/{google,netflix,telegram,twitter}.txt",
            "upstream_default_branch": "master",
            "content_format": "text-cidr",
            "upstream_license_file": "LICENSE",
        },
        "snapshot": {
            "immutable": False,
            "captured_at": captured_at,
            "tree_or_blob_sha": None,
            "etag": None,
            "last_modified": None,
        },
        "artifact": {
            "artifact_type": "raw-source-file",
            "file_name": "text/{google,netflix,telegram,twitter}.txt",
            "sha256": aggregate,
            "sha256_status": "verified",
            "checksums": {},
            "content_retention": "delete-per-obligations",
            "size_bytes": sum(f["size_bytes"] for f in files),
            "decompressed_payload": None,
        },
        "provenance": [],
        "license_review": {
            "status": "approved-with-obligations",
            "declared_license": LICENSE,
            "license_scope": "repository",
            "evidence_urls": entry["evidence_urls"],
            "obligations": [
                "署名 Loyalsoldier/geoip 并保留 CC-BY-SA-4.0 与 "
                "GPL-3.0 两份许可证全文（上游未划分适用范围）。",
                "保留 MaxMind 署名句：This product includes "
                "GeoLite2 data created by MaxMind, available from "
                "https://www.maxmind.com.",
                "share-alike：改编物同许可分发，下游承担相同或"
                "实质相似义务。",
                "仅分发最新版；旧版在新版发布后 30 天内停止使用"
                "并销毁（GeoLite EULA）。",
            ],
            "review_notes": (
                f"用户 2027-01-02 确认按上游许可纳入 GEOIP 四类别。"
                f"固定发行 {RELEASE}（release commit "
                f"{RELEASE_COMMIT}）：google 6,733 / netflix 122 / "
                "telegram 12 / twitter 20，合计 6,887 条 CIDR，"
                "逐文件 SHA-256 与条数 pin 校验。署名全链"
                "（文件头/catalog/README/manifest/ATTRIBUTION）由 "
                "Database/Rules 门禁强制，缺失即拒绝分发。"),
            "reviewed_at": captured_at[:10],
        },
        "collection_policy": {
            "fetch_allowed": True,
            "retain_allowed": True,
            "public_distribution_allowed": True,
            "retention_days": 30,
            "required_attribution": ATTRIBUTION,
            "policy_notes": (
                "CC-BY-SA-4.0/GPL-3.0 双许可 + MaxMind GeoLite2 "
                "EULA 义务：署名、share-alike、下游同等义务、"
                "最新版分发、旧版 30 天销毁。geoip-service 为服务"
                "前缀集，与 geoip-country/rir-country 严格分开。"),
        },
        "storage": {
            "kind": "git",
            "locator": TARGET_REL,
            "visibility": "public",
            "retention": "delete-per-obligations",
        },
        "tags": ["geoip", "loyalsoldier", "geoip-service", RELEASE,
                 "cc-by-sa-4.0", "gpl-3.0", "maxmind-geolite2",
                 "latest-only", "sha256-collected"],
    }
    write_json(root / "manifests" / "file-level"
               / f"geoip.loyalsoldier-service.{RELEASE}.json", detail)

    log_path = root / "DEVELOPMENT_LOG.md"
    section = (
        f"\n## 2027-01-02：Loyalsoldier/geoip GEOIP 服务类 {RELEASE} "
        "采集（Source 阶段，geoip-service / CC-BY-SA+GPL+MaxMind 署名全链）\n\n"
        "### 推进详情\n"
        "- 用户确认 Claude 审查修复并批准 GEOIP google/netflix/"
        "telegram/twitter 按上游许可全链纳入：Source 采集、Database "
        "标准化为 geoip-service 命名空间（与 rir-country/"
        "geoip-country 严格区分）、Rules 全客户端渲染与重新分发；"
        "署名全链，逐条对账。\n"
        f"- 固定上游最新版 {RELEASE}（release 分支 commit "
        f"`{RELEASE_COMMIT}`，master `{MASTER_COMMIT}`）："
        "google 6,733（IPv4 3,036/IPv6 3,697）、netflix 122"
        "（36/86）、telegram 12（8/4）、twitter 20（17/3），"
        "合计 6,887 条 CIDR，逐文件 SHA-256/条数/规范形 pin 校验。\n"
        "- 许可证证据：上游 LICENSE（CC-BY-SA-4.0）与 LICENSE-GPL"
        "（GPL-3.0）双文件未划分代码/数据范围，README 并列两者并附 "
        "MaxMind 署名句；两份全文随归档，catalog 由 review 改为 "
        "approved-with-obligations，storage=git/public/"
        "delete-per-obligations。\n"
        "- 保留口径：仅最新版分发，旧版只归档不分发且在新版发布后 "
        "30 天内销毁（GeoLite EULA）；Source 只保留最新版目录，"
        "pin 升级同提交移除旧版目录，dist 旧 tag 按 docs/"
        "GEOIP_SERVICE.md 在 30 天内删除；Git 历史无法抹除如实记录。\n\n"
        "### 当前进度\n"
        "- Source 采集工具 collect_loyalsoldier_geoip_service.py + "
        "workflow collect-loyalsoldier-geoip-service.yml 落地；"
        "PR/CI/合并 SHA 于回填节核对，不预先宣称通过。\n\n"
        "### 是否成功、失败与修复\n"
        "- 采集 fail-closed：pin 哈希/条数/家族拆分/许可证文本/"
        "catalog 决策不一致均拒绝；同发行重跑幂等跳过；旧版目录"
        "未移除时拒绝采集新版。\n\n"
        "### 后续安排\n"
        "1. Database 解析为 geoip-service canonical（snapshot "
        "schema 1.4.0、八来源），与 geoip-country/rir-country "
        "命名/目录严格分开。\n"
        "2. Rules 全客户端渲染 + 署名全链（文件头/catalog/README/"
        "manifest/ATTRIBUTION），新门禁全量验证后重新分发 dist "
        "新 tag 并 Raw 回验；失败保留上一版。sing review 仍不分发。\n"
    )
    with log_path.open("a", encoding="utf-8") as stream:
        stream.write(section)

    print(f"COLLECTED {SOURCE_ID} release={RELEASE} "
          f"records={total_records} categories={len(files)}")
    return {"already_collected": False, "files": files,
            "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True,
                        help="Dir with {google,netflix,telegram,twitter}.txt "
                             "+ LICENSE-CC-BY-SA-4.0.txt + LICENSE-GPL-3.0.txt")
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--captured-at")
    args = parser.parse_args()
    captured_at = args.captured_at or datetime.now(timezone.utc).replace(
        microsecond=0).isoformat().replace("+00:00", "Z")
    collect(args.input_dir, args.repo_root, captured_at)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
