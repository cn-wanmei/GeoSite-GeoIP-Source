# Source 存储政策（分层存储，已采纳）

> 状态：**已采纳并落地登记与门禁（2027-01-02）**。用户按决策
> 简报 B1–B5 推荐批准：采纳分层、公开 Release 限 approved、
> 私有对象存储暂缓、manifest `storage` 字段先行落地、Git 只停
> 新增不删不改写历史。本政策落地的是**登记与门禁**，不迁移
> 任何存量字节、不删除数据、不改写 Git 历史、不开启公开导出。
>
> 底线不变：review/restricted/blocked 数据不得进入公开分发；
> `public_export=false` 不是访问控制，公开仓库中的任何内容都
> 应视为已公开；技术规则相同不代表许可证允许合并；RIR 注册
> 国家不得冒充真实 IP 地理位置；公开树只留计数/哈希/摘要，
> 明细只存内部。

## 1. 五项决策采纳记录

| # | 决策 | 采纳结果 | 本次落地 |
|---|---|---|---|
| B1 | 分层方案 | 采纳：公开仓留代码/manifest/小体量 approved；大体量 approved 走 Releases；review/restricted 走私有存储或 metadata-only；LFS/分仓不作主方案 | 本政策 + §2 分层表 |
| B2 | 大体量 approved 公开 Release 形态 | 接受，**限 `license_status=approved`**，manifest SHA256 兜底校验 | §3 Release 策略 + 校验门禁 |
| B3 | 私有对象存储选型与费用 | 暂缓：review/restricted 继续 metadata-only + 本地内部存储，零费用、零密钥治理 | §2 第 3 层；`object-storage` 只许 private 登记，选型另行批准 |
| B4 | manifest `storage` 字段 | 落地：kind/locator/visibility/retention + review→private 门禁，向后兼容 minor（schema 1.1.0 / catalog 1.1.0） | §4 字段与校验 + 存量登记 |
| B5 | Git 大体量副本与历史 | 认可默认：只停新增、不删当前树、不改写历史；删除/改写须单独批准 | §5 停新增门禁 |

决策依据与量化现状见 `docs/STORAGE_DECISION_PACK.md`
（原始归档 300,452 文件约 171 MiB + manifest 约 53 MiB）。

## 2. 分层

| 层 | 内容 | 存储 | 可见性 |
|---|---|---|---|
| 1. 公开 Source 仓库 | 代码、schema、manifest（哈希/计数/许可证状态）、文档、小体量 approved 原始文件（v2fly 等） | Git | public（入仓即公开） |
| 2. 大体量 approved 归档 | ipverse 四产品及后续同类大体量 **approved** 数据 | GitHub Releases 不可变资产包（试点迁移另行 PR，未执行） | public，仅限 approved |
| 3. review/restricted 与内部 snapshot | sing 等 review 数据的新内容、内部明细与 snapshot | metadata-only 登记 + 本地内部存储（B3 暂缓私有对象存储选型） | private |
| — | Git LFS、分仓归档 | 不作主方案（个案须单独批准） | — |
| — | Actions artifact | 仅 CI 短期传递，非归档；公开仓 artifact 可公开下载 | public，仅限 approved |

存量如实登记：已在公开 Git 树中的字节（11 个来源：7 个
GeoSite 快照含 sing stable/unstable review 各 2,032 SRS，
加 ipverse 四产品 CC0）登记为 `kind=git`、`visibility=public`、
`legacy=true`。`legacy` 只表示「政策前存量如实登记」，不授权
任何新增公开存储、分发或公开导出；Git 历史无法抹除，如实
记录。其余 27 个来源登记为 `kind=metadata-only`、
`visibility=private`、`locator=null`。

## 3. Release 策略（限 approved）

1. 公开 Release 资产**仅限 `license_status=approved`** 的数据。
   `approved-with-obligations`、`review`、`restricted`、
   `blocked` 一律禁止使用公开 Release（校验器 fail-closed）。
   含任何 review 成分的混合包同样严禁。
2. 资产不可变：按 `source_id` + 上游 commit 命名标签，新版本
   新标签，不覆盖既有资产；manifest 绑定逐文件 SHA256，取回
   时逐文件校验，校验失败 fail-closed 并保留上一版。
3. `storage.locator` 格式为 `<tag>#<asset-name>`，不得含密钥、
   签名参数、查询串或 URL。
4. ipverse（CC0）字节现已在公开 Git 树中，未来试点移至公开
   Release 不新增暴露面；但试点本身（打包、Database 取回层
   双读、对账、回滚演练）是独立 PR，未在本政策落地中执行，
   试点前 Git 内副本不删除。
5. 公开 Release 是存储形态，不是公开导出批准：Rules 公开
   分发仍关闭，须用户单独批准。

## 4. manifest `storage` 字段（schema 1.1.0）

在 `schemas/source-manifest.schema.json` 以 minor 版本增加
`storage` 对象；`manifests/upstream-sources.json` catalog
同步升至 1.1.0 并为全部 38 个来源登记。向后兼容：1.0.0
条目无 `storage` 仍合法；1.1.0 条目必须带 `storage`；
带 `storage` 的条目必须是 1.1.0。

| 字段 | 取值 |
|---|---|
| `storage.kind` | `git` / `github-release` / `actions-artifact` / `object-storage` / `metadata-only` |
| `storage.locator` | 仓库相对路径、`<tag>#<asset-name>`、artifact 名或对象键；metadata-only 时为 `null`；不得含密钥、签名参数、查询串、URL 或内部绝对路径 |
| `storage.visibility` | `public` / `private`（按真实可达性如实登记：公开仓 Git/Release/artifact 均为 public） |
| `storage.retention` | `retain-immutable` / `metadata-only` / `temporary-processing-only` / `reference-only` / `delete-per-obligations` / `artifact-expiring` |
| `storage.legacy` | 可选布尔；仅政策前存量 Git 登记可为 `true` |

校验门禁（`tools/validate_manifest.py`，CI 强制）：

- review/restricted/blocked 必须 `visibility=private` 或
  metadata-only；唯一例外是政策前 review 存量在公开 Git 树的
  如实登记（`kind=git` + `legacy=true`），不适用于
  restricted/blocked，不延伸到 Release/artifact/对象存储。
- `github-release` 与 `actions-artifact` 限 approved（§3）。
- `object-storage` 只许 private（B3 暂缓，公开对象存储未采纳）；
  restricted 对象存储必须 `retention=delete-per-obligations`。
- `blocked` 只许 metadata-only（不留存内容）。
- 新 Git 文件超过 10 MiB 拒绝登记（§5），legacy 存量除外。

## 5. Git 停新增大体量门禁

- **停新增**：新单文件 >10 MiB 不得入 Git；单个 PR 向
  `sources/` 新增 >1,000 个文件或 >50 MiB 拒绝
  （`tools/check_git_large_additions.py`，validate-manifest
  workflow 在 PR 上对 base diff 强制执行）。
- 大体量 approved 新数据走 Release（§3）；review/restricted
  新数据只许 metadata-only 登记 + 内部存储，不得以任何公开
  形态（Git / 公开 Release / 公开 LFS / 公开 artifact）存放。
- **不删、不改写**：当前树大体量副本与 Git 历史保持原样，
  既有 pin 全部有效；删除当前树副本或改写历史回收体积须
  用户单独批准（决策包 §7 步骤 5），本政策不授权。
- 例外须用户明确批准，并在同一 PR 中修订门禁 allowlist 与
  storage 登记，记录于 `DEVELOPMENT_LOG.md`。

## 6. 后续（未执行，逐项独立批准/PR）

1. Release 试点：选一个 ipverse 产品打包上 Release，
   Database 取回层双读 + 逐文件 SHA256/计数对账 + 回滚演练。
2. 私有对象存储选型与费用上限（B3 解冻时）：访问控制实测、
   删除义务生命周期、密钥进安全存储后才迁 review 数据。
3. Git 瘦身（删当前树副本/改写历史）：单独决策，默认不做。
