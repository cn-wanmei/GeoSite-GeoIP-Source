# Workflow Action 钉版方案（2027-01-02 审计）

> 状态：**Source 已落地（2027-01-02，PR #9，合并提交 `03540e2186c047bec8d26ae5efe278e0fbabc52c`）；Database / Rules 待逐仓落地。** Source 13 个 workflow 文件共 27 处 `uses:` 已按本表替换为 commit SHA 钉版（只改 `uses:` 行；2027-01-02 新增 collect-china-list.yml 2 处，创建时即钉版并登记本清单）；本文件仍是三仓库统一的钉版依据，后续逐仓按本表替换并逐仓验证 CI。未被 PR 触发的 workflow 不得宣称已验证。
>
> 底线不变：公开导出保持关闭；sing-geosite 保持 review 隔离。本方案不改变任何数据、pin、许可证或分发状态。

## 1. 审计范围与方法

- 范围：`cn-wanmei/GeoSite-GeoIP-Source`、`cn-wanmei/GeoSite-GeoIP-Database`、`cn-wanmei/GeoSite-GeoIP-Rules` 三仓库 `.github/workflows/*.yml` 全部 `uses:` 引用。
- 基线：Source main `515e238080b0d4153f37dc01e3c5c92cbb85b5ec`、Database main `0464d6182c485c8c05e019108dab5a981cd328a2`、Rules main `1a0a1ecbb4f7b9cc31de5cdc180f6ab5bf284e36`。本地克隆 27 个 workflow 文件的 Git blob SHA 与远端 main 逐文件一致，清单以此为准。
- 结果：28 个 workflow 文件、**75 处** `uses:`（含 2027-01-02 新增 collect-china-list.yml 2 处，创建时即钉 commit SHA）；其余为可变大版本标签（`@v4`/`@v5`/`@v6`）。分布：Source 27 处、Database 46 处、Rules 2 处。
- 最新稳定版核查：2027-01-02 查各 action 官方 releases（最新非预发布版），并以 GitHub 连接器 `list_commits(sha=<tag>)` 独立复核 tag 指向的 commit SHA，下表 SHA 与官方 tag 一致。落地当天须按第 5 节重新复核，避免方案过期。

## 2. 目标版本（最新稳定版 + commit SHA）

| Action | 最新稳定版 | commit SHA | tag 提交日期 | 钉版写法 |
|---|---|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` | 2026-07-17 | `uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| `actions/setup-python` | v7.1.0 | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | 2026-10-22 | `uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| `actions/setup-go` | v7.1.0 | `d8cbb8045d7f43706b9177cceb36c1f91a6644d5` | 2026-11-17 | `uses: actions/setup-go@d8cbb8045d7f43706b9177cceb36c1f91a6644d5 # v7.1.0` |
| `actions/upload-artifact` | v7.0.2 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` | 2026-10-07 | `uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| `actions/download-artifact` | v8.0.2 | `9000827ccba6bdab643e8b6fd33ac0654aef8333` | 2026-10-07 | `uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |

官方 releases：<https://github.com/actions/checkout/releases>、<https://github.com/actions/setup-python/releases>、<https://github.com/actions/setup-go/releases>、<https://github.com/actions/upload-artifact/releases>、<https://github.com/actions/download-artifact/releases>。

## 3. 现状汇总（按引用）

| 当前引用 | 处数 | 目标版本 | 目标 SHA |
|---|---:|---|---|
| `actions/checkout@v4` | 34 | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/checkout@v5` | 2 | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/download-artifact@v4` | 9 | `v8.0.2` | `9000827ccba6bdab643e8b6fd33ac0654aef8333` |
| `actions/setup-go@v6` | 2 | `v7.1.0` | `d8cbb8045d7f43706b9177cceb36c1f91a6644d5` |
| `actions/setup-python@v5` | 11 | `v7.1.0` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` |
| `actions/setup-python@v6` | 2 | `v7.1.0` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` |
| `actions/upload-artifact@v4` | 12 | `v7.0.2` | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |

## 4. 兼容性核查（结合三仓库实际用法）

逐项核对了 75 处的 `with:` 输入（`fetch-depth`/`ref`/`repository`/`path`/`sparse-checkout`、`python-version`、`go-version-file`/`cache`/`cache-dependency-path`、`name`/`path`/`retention-days`/`if-no-files-found`/`compression-level`、`pattern`/`merge-multiple`/`artifact-ids`/`run-id`/`github-token`），跨大版本影响如下：

- **checkout v4/v5 → v7.0.1**：v7 拒绝在 `pull_request_target`/`workflow_run` 中检出 fork PR 代码。三仓库无 `pull_request_target`；Source 两处 `workflow_run`（`publish-geosite-file-manifests.yml` 检出 `ref: main`、`publish-ipverse-snapshots.yml` 限 `head_branch == 'main'`）不检出 fork 代码，不受影响。凭据持久化等其余输入未被使用或语义不变。Node 24 运行时要求 runner ≥ v2.327.1，GitHub 托管 `ubuntu-latest` 满足。
- **setup-python v5/v6 → v7.1.0**：v7 移除 `pip-install` 输入，三仓库均未使用；仅用 `python-version: '3.12'`，不受影响。
- **setup-go v6 → v7.1.0**：v7 为 ESM 迁移，输入/输出/行为不变；现用 `go-version-file: sing-box-src/go.mod` 与 cache 输入保持。注意 v6 起 cache key 默认基于 `go.mod`、且读取 `toolchain` 指令——当前已是 v6，升级不新增此变化，但落地验证时仍须确认 Go 版本解析与 cache 命中正常。
- **upload-artifact v4 → v7.0.2**：v7 新增可选 `archive`（未压缩上传）输入，默认仍 zip 打包；现用输入语义不变。Node 24 运行时要求同上。
- **download-artifact v4 → v8.0.2（唯一需实测项）**：v5 起按 `artifact-ids` 下载单个 artifact 时的落盘路径语义变化，Database 有 5 处 `artifact-ids` 用法（`audit-geosite-disjoint-batch.yml`、`audit-geosite-disjoint-batch-v2.yml`、`audit-geosite-include-provenance.yml`、`audit-geosite-mapping-classes.yml`、`materialize-geosite-mapping-proposals.yml`），落地时必须逐一验证下载后目录结构与后续 `--artifact-dir` 等路径预期一致，必要时调整 `path`。v8 起 digest 不匹配默认失败（原为警告）、未压缩文件不再自动解压：本项目 artifact 均为 zip 产物，digest 失败改为硬失败与 fail-closed 底线一致，属期望行为。`pattern`+`merge-multiple` 用法语义不变。
- 旧版 `@v4` 多为 Node 20 运行时，GitHub 已弃用并强制 Node 24 运行；升级同时消除弃用警告与强制兼容风险。

## 5. 落地步骤（权限解锁后执行）

1. **解锁权限**：用户在 GitHub Installed GitHub Apps 中为 Muse 应用批准 Workflows 权限（或手动在网页改 workflow 文件）。未解锁前不重试 403 写入。
2. **复核版本**：落地当天重新查五 action 官方 releases 最新稳定版与 tag commit SHA；若已有新版，更新本文件目标表后再替换，不得直接套用过期 SHA。
3. **逐仓替换**：每仓一个分支/PR，按第 6 节清单逐行替换为 `action@<SHA> # vX.Y.Z`，除 `uses:` 行外不改其他内容（download-artifact `artifact-ids` 路径如需调整，单独说明并附验证）。顺序建议 Rules（2 处）→ Source（27 处）→ Database（46 处），先小后大。
4. **逐仓验证**：每仓 PR 触发的 CI 必须 success；未被 PR 路径触发的 workflow 用 `workflow_dispatch`（如有）或等下一次真实触发验证，不得宣称已验证。重点实测：Database 5 处 `artifact-ids` 下载路径、setup-go 的 Go 版本解析、upload/download artifact 往返、checkout 的 `sparse-checkout` 与跨仓 `repository`/`ref` 检出。
5. **防回退门禁**：落地后在各仓加检查（测试或 CI 步骤），断言 `.github/workflows/**` 的 `uses:` 全部为 40 位 SHA + 版本注释，新增 workflow 不得再用可变标签。Source 已先行加 `tests/test_workflow_action_pinning_plan.py` 守卫本方案与 Source 清单一致性；落地时升级为全量 SHA 断言。
6. **记录**：每仓 DEVELOPMENT_LOG 中文记录替换处数、目标版本/SHA、CI run、失败与修复；同步 GOAL.md。公开导出与 sing review 隔离全程不变。

## 6. 逐处清单（75 处）

| 仓库 | workflow 文件 | 行 | 当前引用 | 目标引用 |
|---|---|---:|---|---|
| GeoSite-GeoIP-Source | `audit-geosite-coverage.yml` | 26 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `audit-geosite-coverage.yml` | 28 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `audit-geosite-coverage.yml` | 36 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Source | `collect-china-list.yml` | 19 | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-china-list.yml` | 24 | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `collect-dbip-country-lite.yml` | 31 | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-dbip-country-lite.yml` | 36 | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `collect-loyalsoldier-geoip-service.yml` | 32 | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-loyalsoldier-geoip-service.yml` | 37 | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `collect-geosite.yml` | 24 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-ipverse-snapshots.yml` | 37 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-ipverse-snapshots.yml` | 57 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Source | `collect-ipverse-snapshots.yml` | 68 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `collect-ipverse-snapshots.yml` | 73 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Source | `collect-sing-geosite.yml` | 24 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `publish-geosite-file-manifests.yml` | 26 | `actions/checkout@v5` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `publish-geosite-file-manifests.yml` | 30 | `actions/setup-python@v6` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `publish-ipverse-snapshots-recovery.yml` | 23 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `publish-ipverse-snapshots-recovery.yml` | 38 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Source | `publish-ipverse-snapshots.yml` | 24 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `publish-ipverse-snapshots.yml` | 30 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Source | `validate-external-geosite.yml` | 32 | `actions/checkout@v5` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `validate-external-geosite.yml` | 34 | `actions/setup-python@v6` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `validate-manifest.yml` | 40 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `validate-manifest.yml` | 42 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `validate-manifest.yml` | 71 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Source | `validate-potaroo-rir-live.yml` | 32 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Source | `validate-potaroo-rir-live.yml` | 34 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Source | `verify-ipverse-snapshots.yml` | 20 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch-v2.yml` | 20 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch-v2.yml` | 26 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch-v2.yml` | 32 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch.yml` | 21 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch.yml` | 27 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-disjoint-batch.yml` | 33 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `audit-geosite-include-provenance.yml` | 20 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-include-provenance.yml` | 25 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-include-provenance.yml` | 31 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 24 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 28 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 34 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 53 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 64 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-geosite-mapping-classes.yml` | 68 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `audit-metacubex-geosite-configs.yml` | 15 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `audit-metacubex-geosite-configs.yml` | 16 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `audit-metacubex-geosite-configs.yml` | 45 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 16 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 18 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 25 | `actions/setup-go@v6` | `actions/setup-go@d8cbb8045d7f43706b9177cceb36c1f91a6644d5 # v7.1.0` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 33 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 41 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `build-canonical-geosite.yml` | 111 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `classify-geosite-disjoint-evidence.yml` | 18 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `import-ipverse-geoip.yml` | 31 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `import-ipverse-geoip.yml` | 34 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `import-ipverse-geoip.yml` | 46 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `import-ipverse-geoip.yml` | 78 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `materialize-geosite-mapping-proposals.yml` | 20 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `materialize-geosite-mapping-proposals.yml` | 24 | `actions/download-artifact@v4` | `actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2` |
| GeoSite-GeoIP-Database | `materialize-geosite-mapping-proposals.yml` | 43 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `parse-sing-geosite-srs.yml` | 16 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `parse-sing-geosite-srs.yml` | 18 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `parse-sing-geosite-srs.yml` | 25 | `actions/setup-go@v6` | `actions/setup-go@d8cbb8045d7f43706b9177cceb36c1f91a6644d5 # v7.1.0` |
| GeoSite-GeoIP-Database | `parse-sing-geosite-srs.yml` | 33 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `parse-sing-geosite-srs.yml` | 74 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `parse-v2fly-geosite.yml` | 16 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `parse-v2fly-geosite.yml` | 18 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `parse-v2fly-geosite.yml` | 62 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Database | `triage-geosite-disjoint-decisions.yml` | 19 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `validate-database-manifest.yml` | 28 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `validate-database-manifest.yml` | 30 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `validate-geosite-label-index.yml` | 34 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Database | `validate-geosite-label-index.yml` | 36 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |
| GeoSite-GeoIP-Database | `validate-geosite-label-index.yml` | 85 | `actions/upload-artifact@v4` | `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2` |
| GeoSite-GeoIP-Rules | `validate-attribution.yml` | 28 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` |
| GeoSite-GeoIP-Rules | `validate-attribution.yml` | 30 | `actions/setup-python@v5` | `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` |

## 7. 结论

- 75 处引用涉及 5 个官方 action，目标版本与 SHA 已逐个核实（第 2 节），兼容性风险集中在 download-artifact `artifact-ids` 路径一处，其余为无影响或期望的 fail-closed 变化。
- Source 已于 2027-01-02 按本方案落地 27 处钉版（PR #9 首批 24 处，合并提交 `03540e2186c047bec8d26ae5efe278e0fbabc52c`；collect-china-list.yml 新增 2 处创建时即钉版；collect-dbip-country-lite.yml 改采集后 2 处创建时即钉版；collect-loyalsoldier-geoip-service.yml 新增 2 处创建时即钉版）；Database 46 处、Rules 2 处待按第 5 节逐仓执行与验证。未被 PR 触发的 workflow 不得宣称已验证，须待其实际运行成功后另行记录。

