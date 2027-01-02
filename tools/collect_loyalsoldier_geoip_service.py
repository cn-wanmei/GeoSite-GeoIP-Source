#!/usr/bin/env python3
"""Collect the pinned Loyalsoldier/geoip service prefix sets.

User-approved 2027-01-02: GEOIP service sets are included per the
upstream license -- initially google/netflix/telegram/twitter, then
expanded the same day to ten categories (adding cloudflare,
cloudfront, facebook, fastly, tor and private) at the same pinned
release. The upstream repository carries
CC-BY-SA-4.0 (LICENSE) and GPL-3.0 (LICENSE-GPL) side by side without
dividing code/data scope, and its README states both plus the
MaxMind attribution sentence ("This product includes GeoLite2 data
created by MaxMind, available from https://www.maxmind.com."). The ten
service sets mix official feeds (cloudflare/fastly/google/telegram,
AWS ip-ranges filtered to CloudFront, and the Tor bulk exit list),
MaxMind GeoLite2 ASN selections (facebook/netflix/twitter are
ASN-only; cloudflare/fastly/google/telegram union feed and ASN
sets) and the config's private ranges, so the GeoLite EULA
obligations ride along for the set as a whole: attribution, share-alike,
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
    "cloudflare": (917, 837, 80,
                   "b9b3345ec2ea456f847ad7a09719bc68cb3408a40328a9b194a2bf9279ffd581",
                   14257),
    "cloudfront": (249, 184, 65,
                   "53acc0ff699e5a9df9a519bb358264a888ce75b46c6bfe13fd106da5598304fc",
                   4310),
    "facebook": (124, 80, 44,
                 "8e75fbaa099758485b00ab58fa1475e6926ea9854e217b5ac5ef1a6fb7c799dc",
                 2146),
    "fastly": (95, 57, 38,
               "e1f68b3892d0130ed38e119cfb30da3b9c5fc43e52e16d785838505e7dbe698d",
               1593),
    "google": (6733, 3036, 3697,
               "9896acd360e102dbf0beaf4b0f7ab6491cb9c531a2bb269ee6b319ea091e7de8",
               137181),
    "netflix": (122, 36, 86,
                "d7c71269113609b715d66f6986bec29774527d2d131cbc0dea9c7280dcc5c779",
                2245),
    "private": (28, 16, 12,
                "dcde78bca5ce41e7505b5612b0fa2f0f71761abfdb3cdad641759c929ec12440",
                355),
    "telegram": (12, 8, 4,
                 "53437464eec1ac4396b00e8b6ad427ed0cf54bfac6339575a2cef48d8753e961",
                 193),
    "tor": (739, 739, 0,
            "698f1f752c7c8e1fc004a4e642c4d79da26905922aec184f584cb423f265f330",
            12735),
    "twitter": (20, 17, 3,
                "655a38a1c06a6131c4c705783c00b033a187d6c39bf15fde4b936207f4c00961",
                323),
}
CATEGORY_NAMES = sorted(CATEGORIES)
CATEGORY_PATH = "text/{" + ",".join(CATEGORY_NAMES) + "}.txt"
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
    # Idempotent only when the archive already holds every pinned
    # category byte-identical: an archive collected under an older,
    # smaller category set (e.g. the original four) falls through
    # and is topped up to the full set at the same release.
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
            "Service prefix sets (cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter), "
            "category geoip-service; official feeds (cloudflare/"
            "fastly/google/telegram, AWS ip-ranges filtered to "
            "CloudFront, Tor bulk exit list) union MaxMind GeoLite2 "
            "ASN selection (facebook/netflix/twitter ASN-only), "
            "plus config private ranges. Not IP geolocation country "
            "(geoip-country) "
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
        "（cloudflare / cloudfront / facebook / fastly / google / "
        "netflix / private / telegram / tor / twitter）\n"
        "- 上游：https://github.com/Loyalsoldier/geoip\n"
        f"- 固定发行：{RELEASE}（release 分支 commit "
        f"`{RELEASE_COMMIT}`；master commit `{MASTER_COMMIT}`）\n"
        "- 许可证：CC-BY-SA-4.0（LICENSE-CC-BY-SA-4.0.txt）与 "
        "GPL-3.0（LICENSE-GPL-3.0.txt）双文件，上游未划分代码/数据"
        "各自适用范围，两份全文随附、不得只取其一标注。\n"
        f"- 署名：{ATTRIBUTION}\n"
        "- 来源构成：cloudflare/fastly/google/telegram = 官方 feed "
        "∪ MaxMind GeoLite2 ASN 筛选；facebook/netflix/twitter = 纯 "
        "MaxMind GeoLite2 ASN 筛选（无官方 feed）；cloudfront = AWS "
        "ip-ranges 过滤 CLOUDFRONT/CLOUDFRONT_ORIGIN_FACING；tor = "
        "Tor bulk exit list；private = 上游配置私有/保留地址集；"
        "逐条 provenance 上游未标注。\n"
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
        "path": CATEGORY_PATH,
        "license": LICENSE,
        "license_status": "approved-with-obligations",
        "license_scope": "repository",
        "reason": (
            "User-approved 2027-01-02 per upstream license: "
            "Loyalsoldier/geoip service sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter "
            "(9,039 CIDRs at release 202612310016; expanded from "
            "the original four categories the same day) under "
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
            "source_path": CATEGORY_PATH,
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
            "file_name": CATEGORY_PATH,
            "sha256": aggregate,
            "sha256_status": "verified",
            "checksums": {},
            "content_retention": "delete-per-obligations",
            "size_bytes": sum(f["size_bytes"] for f in files),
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
                f"用户 2027-01-02 确认按上游许可纳入 GEOIP 服务类，"
                f"同日由四类别扩至十类别。固定发行 {RELEASE}"
                f"（release commit {RELEASE_COMMIT}）：cloudflare "
                "917 / cloudfront 249 / facebook 124 / fastly 95 / "
                "google 6,733 / netflix 122 / private 28 / "
                "telegram 12 / tor 739 / twitter 20，合计 9,039 "
                "条 CIDR，"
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
        f"\n## 2027-01-02：Loyalsoldier/geoip GEOIP 服务类扩至十类别"
        f"（同一发行 {RELEASE} 补齐采集，geoip-service / "
        "CC-BY-SA+GPL+MaxMind 署名全链）\n\n"
        "### 推进详情\n"
        "- geoip-service 由原四类别（google/netflix/telegram/"
        "twitter，6,887 条）扩至十类别，新增 cloudflare 917"
        "（IPv4 837/IPv6 80）、cloudfront 249（184/65）、"
        "facebook 124（80/44）、fastly 95（57/38）、tor 739"
        "（739/0）、private 28（16/12），合计新增 2,152 条、"
        "总计 9,039 条 CIDR（IPv4 5,010/IPv6 4,029）。新增六类"
        "与原四类同一固定发行 "
        f"{RELEASE}（release 分支 commit `{RELEASE_COMMIT}`，"
        f"master `{MASTER_COMMIT}`），逐文件 SHA-256/条数/家族"
        "拆分/规范形 pin 于采集工具 CATEGORIES 并 fail-closed "
        "校验。\n"
        "- 来源构成：cloudflare/fastly/google/telegram = 官方 "
        "feed ∪ MaxMind GeoLite2 ASN 筛选；facebook/netflix/"
        "twitter = 纯 ASN 筛选；cloudfront = AWS ip-ranges 过滤 "
        "CLOUDFRONT/CLOUDFRONT_ORIGIN_FACING；tor = Tor bulk "
        "exit list；private = 上游配置私有/保留地址集；逐条 "
        "provenance 上游未标注。许可证与署名口径不变："
        "CC-BY-SA-4.0 与 GPL-3.0 双全文随附、MaxMind GeoLite2 "
        "署名、share-alike、下游同等义务、仅最新版分发、旧版 "
        "30 天销毁（docs/GEOIP_SERVICE.md）。\n"
        "- 幂等短路修正口径：仅当归档已含全部十类别且逐文件"
        "哈希与 pin 一致时才 ALREADY-COLLECTED 跳过；已采集旧"
        "四类的归档同发行重跑自动补齐六类并重写 manifest/"
        "catalog/file-level 登记，不重复追加本节于已补齐后。\n"
        "- 同步更新：采集工具 CATEGORIES 与全部文案/计数、"
        "workflow 下载类别清单、tests 期望条数与补齐回归、"
        "docs/GEOIP_SERVICE.md 十类别表、README、"
        "docs/LICENSE_REVIEW_MATRIX.md、"
        "tools/build_file_manifest.py exact_paths；catalog/"
        "manifests 由采集工具运行生成（captured_at 为运行时刻 "
        "UTC）。\n\n"
        "### 当前进度\n"
        "- Source 阶段十类别采集与登记完成（本地运行，未 "
        "push）；Database geoip-service canonical 与 Rules "
        "全客户端渲染须同步扩至十类别后重新分发，PR/CI/合并 "
        "SHA 于回填节核对，不预先宣称通过。\n\n"
        "### 是否成功、失败与修复\n"
        "- 采集 fail-closed：pin 哈希/条数/家族拆分/许可证"
        "文本/catalog 决策不一致均拒绝；旧四类归档补齐路径与"
        "补齐后幂等跳过均有回归测试覆盖。\n\n"
        "### 后续安排\n"
        "1. Database 解析扩至十类别 geoip-service canonical，"
        "与 geoip-country/rir-country 命名/目录严格分开。\n"
        "2. Rules 全客户端渲染十类别 + 署名全链，逐条对账"
        "（合计 9,039）后重新分发 dist 新 tag 并 Raw 回验；"
        "失败保留上一版。sing review 仍不分发。\n"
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
                        help="Dir with the ten category .txt files "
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
