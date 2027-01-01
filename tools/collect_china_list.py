#!/usr/bin/env python3
"""Collect the pinned felixonmars/dnsmasq-china-list snapshot (WTFPL, approved).

Scope is exactly the three domain-list files already registered in the
catalog (accelerated-domains/google/apple .china.conf) plus the upstream
LICENSE. bogus-nxdomain, ns-*.txt and upstream scripts are not collected:
they are not domain-category data for the china-list category.

The tool is fail-closed and idempotent: it verifies the upstream checkout
is exactly the pinned commit, re-checks the WTFPL v2 license evidence in
LICENSE and README, and refuses to rewrite an already-collected pin.
It updates, atomically in one CI commit: archived bytes, UPSTREAM_MANIFEST,
UPSTREAM_NOTICE, catalog pin/evidence (storage registration unchanged,
catalog 1.1.0), file-level manifests, the test pin constant and
DEVELOPMENT_LOG. Public export remains closed; this is Source archiving.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SOURCE_ID = "geosite.felixonmars.dnsmasq-china-list"
REPOSITORY = "felixonmars/dnsmasq-china-list"
PIN = "1353593db277f38fc4fad54ead95b9671183c342"
SOURCE_PATHS = [
    "accelerated-domains.china.conf",
    "google.china.conf",
    "apple.china.conf",
]
TARGET_REL = "sources/geosite/felixonmars/dnsmasq-china-list"
ENTRY_RE = re.compile(r"^(?:server|address)=/([^/]+)/")


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True
    ).strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def count_entries(data: bytes) -> dict:
    text = data.decode("utf-8")
    domains: list[str] = []
    entry_lines = 0
    other_lines = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        entry_lines += 1
        match = ENTRY_RE.match(line)
        if match:
            domains.append(match.group(1).lower())
        else:
            other_lines += 1
    unique = sorted(set(domains))
    return {
        "entry_count": entry_lines,
        "domain_entry_count": len(domains),
        "unique_domain_count": len(unique),
        "duplicate_domain_entries": len(domains) - len(unique),
        "other_entry_lines": other_lines,
        "_unique_domains": unique,
    }


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict, trailing_blank: bool = False) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if trailing_blank:
        text += "\n"
    path.write_text(text, encoding="utf-8")


def collect(upstream_dir: Path, repo_root: Path, pin: str, captured_at: str) -> dict:
    upstream = upstream_dir.resolve()
    root = repo_root.resolve()
    actual = git(upstream, "rev-parse", "HEAD")
    if actual != pin:
        raise SystemExit(f"upstream HEAD {actual} != pinned commit {pin}")

    license_data = (upstream / "LICENSE").read_bytes()
    license_text = license_data.decode("utf-8")
    for marker in (
        "Felix Yan",
        "DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE",
        "Version 2, December 2004",
    ):
        if marker not in license_text:
            raise SystemExit(f"LICENSE evidence missing marker: {marker}")
    readme_text = (upstream / "README.md").read_text(encoding="utf-8")
    if "Do What The Fuck You Want To Public License, Version 2" not in readme_text:
        raise SystemExit("README WTFPL v2 statement not found; refusing collection")

    target = root / TARGET_REL
    catalog_path = root / "manifests" / "upstream-sources.json"
    catalog = read_json(catalog_path)
    entries = [x for x in catalog["sources"] if x["source_id"] == SOURCE_ID]
    if len(entries) != 1:
        raise SystemExit(f"catalog must contain exactly one {SOURCE_ID} entry")
    entry = entries[0]
    old_pin = entry.get("commit_sha")
    if entry.get("license") != "WTFPL" or entry.get("license_status") != "approved":
        raise SystemExit("catalog license decision is not WTFPL/approved; refusing")

    files = []
    payloads: dict[str, bytes] = {}
    union_domains: set[str] = set()
    for rel in SOURCE_PATHS:
        data = (upstream / rel).read_bytes()
        counts = count_entries(data)
        union_domains.update(counts.pop("_unique_domains"))
        if counts["domain_entry_count"] == 0:
            raise SystemExit(f"{rel}: no domain entries parsed; refusing")
        blob = git(upstream, "rev-parse", f"{pin}:{rel}")
        if blob != git_blob_sha(data):
            raise SystemExit(f"{rel}: git blob SHA mismatch")
        payloads[rel] = data
        files.append(
            {
                "path": rel,
                "git_blob_sha": blob,
                "sha256": sha256(data),
                "size_bytes": len(data),
                **counts,
            }
        )

    manifest_path = target / "UPSTREAM_MANIFEST.json"
    if old_pin == pin and manifest_path.is_file():
        existing = read_json(manifest_path)
        existing_rows = {row["path"]: row for row in existing.get("files", [])}
        if all(
            existing_rows.get(row["path"], {}).get("sha256") == row["sha256"]
            and (target / row["path"]).is_file()
            and (target / row["path"]).read_bytes() == payloads[row["path"]]
            for row in files
        ):
            print(f"ALREADY-COLLECTED {SOURCE_ID} pin={pin}; no changes")
            return {"already_collected": True, "commit_sha": pin, "files": files}

    target.mkdir(parents=True, exist_ok=True)
    for rel, data in payloads.items():
        (target / rel).write_bytes(data)
    (target / "LICENSE").write_bytes(license_data)

    total_bytes = sum(row["size_bytes"] for row in files)
    manifest = {
        "schema_version": "1.0.0",
        "source_id": SOURCE_ID,
        "project_name": "dnsmasq-china-list",
        "upstream_repository": REPOSITORY,
        "upstream_url": f"https://github.com/{REPOSITORY}",
        "source_branch": "master",
        "source_paths": SOURCE_PATHS,
        "commit_sha": pin,
        "license": "WTFPL",
        "license_scope": "repository",
        "license_file": "LICENSE",
        "license_blob_sha": git(upstream, "rev-parse", f"{pin}:LICENSE"),
        "license_sha256": sha256(license_data),
        "license_size_bytes": len(license_data),
        "captured_at": captured_at,
        "file_count": len(files),
        "total_bytes": total_bytes,
        "total_entry_count": sum(row["entry_count"] for row in files),
        "total_unique_domain_count": len(union_domains),
        "files": files,
        "acknowledgement": "感谢 Felix Yan 及 dnsmasq-china-list 项目维护者和贡献者。",
        "notice": "按上游仓库声明的开源许可证归档；仅覆盖本仓库固定版本中的列明文件，不扩张到仓库外部输入。",
    }
    write_json(manifest_path, manifest)
    (target / "UPSTREAM_NOTICE.md").write_text(
        "# 上游来源与鸣谢\n\n"
        "- 项目：dnsmasq-china-list\n"
        f"- 仓库：https://github.com/{REPOSITORY}\n"
        f"- 固定 commit：{pin}\n"
        "- 原始数据路径：accelerated-domains.china.conf、google.china.conf、apple.china.conf\n"
        "- 许可证：WTFPL（完整原文见 LICENSE）\n"
        "- 鸣谢：感谢 Felix Yan 及 dnsmasq-china-list 项目维护者和贡献者。\n\n"
        "本目录保存指定固定版本的上游原始文件。原始内容不作修改；本项目仅归档并标注来源，不代表上游项目对本项目或其用途背书。\n",
        encoding="utf-8",
    )

    entry["commit_sha"] = pin
    entry["evidence_urls"] = [
        f"https://github.com/{REPOSITORY}/blob/{pin}/LICENSE",
        f"https://github.com/{REPOSITORY}/blob/{pin}/README.md",
    ]
    entry["reason"] = (
        "README and LICENSE explicitly release the project under WTFPL v2 "
        "(re-verified 2027-01-02 at the pinned commit; user approved WTFPL "
        "release and the china-list category); complete LICENSE, fixed "
        "commit, three source files and attribution are archived. Storage "
        "registration unchanged (catalog 1.1.0): git/public/legacy "
        "retain-immutable; public export remains closed."
    )
    catalog["generated_at"] = captured_at
    write_json(catalog_path, catalog, trailing_blank=True)

    reviewed_at = captured_at[:10]
    for row in files:
        rel = row["path"]
        detail_path = (
            root / "manifests" / "file-level" / f"{SOURCE_ID}.{rel}.json"
        )
        detail = read_json(detail_path)
        detail["upstream"]["web_file_url"] = (
            f"https://github.com/{REPOSITORY}/blob/{pin}/{rel}"
        )
        detail["upstream"]["ref_name"] = pin
        detail["upstream"]["commit_sha"] = pin
        detail["snapshot"]["captured_at"] = captured_at
        detail["snapshot"]["tree_or_blob_sha"] = row["git_blob_sha"]
        detail["artifact"]["sha256"] = row["sha256"]
        detail["artifact"]["sha256_status"] = "verified"
        detail["artifact"]["size_bytes"] = row["size_bytes"]
        detail["license_review"]["evidence_urls"] = [
            f"https://github.com/{REPOSITORY}/blob/{pin}/LICENSE",
            f"https://github.com/{REPOSITORY}",
        ]
        detail["license_review"]["review_notes"] = (
            "2027-01-02 复核：上游 LICENSE 原文与 README 声明均为 WTFPL v2，"
            "用户已批准 WTFPL 放行与 china-list 类别；此结论仅覆盖列明固定版本文件，"
            "公开导出仍关闭。"
        )
        detail["license_review"]["reviewed_at"] = reviewed_at
        write_json(detail_path, detail)

    if old_pin and old_pin != pin:
        test_path = root / "tests" / "test_validate_manifest.py"
        test_text = test_path.read_text(encoding="utf-8")
        if test_text.count(old_pin) != 1:
            raise SystemExit(
                f"expected exactly one old pin in {test_path}, "
                f"found {test_text.count(old_pin)}"
            )
        test_path.write_text(test_text.replace(old_pin, pin), encoding="utf-8")

    log_path = root / "DEVELOPMENT_LOG.md"
    rows_md = "\n".join(
        f"| `{row['path']}` | {row['entry_count']} | {row['unique_domain_count']} "
        f"| {row['size_bytes']} | `{row['git_blob_sha']}` | `{row['sha256']}` |"
        for row in files
    )
    section = (
        "\n## 2027-01-02：dnsmasq-china-list 采集（Source 阶段，china-list 类别 / WTFPL 放行）\n\n"
        "### 推进详情\n"
        f"- 用户批准增加 china-list 类别并放行 WTFPL；本阶段只做 Source 采集与登记，不改 Database/Rules，公开导出仍关闭（public_export=false）。\n"
        f"- 上游 `felixonmars/dnsmasq-china-list`（master）固定 commit：`{old_pin}` → `{pin}`。"
        "仓库结构核查：主数据文件为 accelerated-domains/google/apple 三个 `.china.conf`；"
        "`bogus-nxdomain.china.conf`（NXDOMAIN 劫持地址）与 `ns-*.txt`、上游脚本不属于域名类别数据，未采集。\n"
        "- 许可证证据：pin 处 LICENSE 原文为 WTFPL Version 2（December 2004，Copyright © 2013 Felix Yan），"
        "README License 节同声明 WTFPL v2；完整 LICENSE 随数据归档，attribution 保留于 catalog、file-level manifest 与 UPSTREAM_NOTICE。\n"
        "- 登记同步：catalog（1.1.0，storage=git/public/legacy retain-immutable 不变）、UPSTREAM_MANIFEST/NOTICE、"
        "三份 file-level manifest、tests 期望 pin；generated 不可变 metadata manifest 由 publish workflow 按新 pin 发布。\n\n"
        "| 文件 | 条目行 | 唯一域名 | 字节 | Git blob SHA | SHA256 |\n"
        "|---|---:|---:|---:|---|---|\n"
        f"{rows_md}\n\n"
        f"- 合计：{len(files)} 文件、{manifest['total_entry_count']} 条目行、"
        f"跨文件唯一域名 {manifest['total_unique_domain_count']}、{total_bytes} bytes；"
        f"采集时间 {captured_at}（CI）。\n\n"
        "### 当前进度\n"
        "- Source 采集由 collect-china-list workflow 在 CI 执行并回推；PR/CI/合并 SHA 于回填节核对，不预先宣称通过。\n\n"
        "### 是否成功、失败与修复\n"
        "- 采集工具 fail-closed：上游 HEAD 与 pin 不一致、LICENSE/README 证据缺失、域名条目为零均拒绝；同 pin 重跑幂等跳过。\n\n"
        "### 后续安排\n"
        "1. dispatch validate-external-geosite 独立复核四来源不可变归档；publish-geosite-file-manifests 发布新 pin generated manifest 并核对 license-policy-index。\n"
        "2. Database 阶段新增 china-list 类别并消费本 pin；Rules 适配随后，公开导出仍须用户单独批准。\n"
    )
    with log_path.open("a", encoding="utf-8") as stream:
        stream.write(section)

    print(
        f"COLLECTED {SOURCE_ID} pin={pin} files={len(files)} "
        f"entries={manifest['total_entry_count']} "
        f"unique_domains={manifest['total_unique_domain_count']} "
        f"total_bytes={total_bytes}"
    )
    for row in files:
        print(
            f"  {row['path']}: entries={row['entry_count']} "
            f"unique_domains={row['unique_domain_count']} "
            f"bytes={row['size_bytes']} sha256={row['sha256']}"
        )
    return {"already_collected": False, "commit_sha": pin, "files": files,
            "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-dir", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--pin", default=PIN)
    parser.add_argument("--captured-at")
    args = parser.parse_args()
    captured_at = args.captured_at or datetime.now(timezone.utc).replace(
        microsecond=0
    ).isoformat().replace("+00:00", "Z")
    collect(args.upstream_dir, args.repo_root, args.pin, captured_at)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
