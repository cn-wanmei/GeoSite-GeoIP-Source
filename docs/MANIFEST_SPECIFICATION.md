# Source Manifest 规范（v1.1.0）

## 1. 目的

本规范定义 Source 向 Database 交付的机器可读数据契约。它必须同时表达不可变上游版本、原始文件定位、文件哈希、数据来源链、许可证状态和采集/留存/公开分发限制。

本规范不是许可证授予文件。Manifest 中的 `approved` 仅表示本项目审核流程已记录放行证据，不替代权利人的授权或法律意见。

## 2. 文件与版本

- JSON Schema：`schemas/source-manifest.schema.json`，采用 JSON Schema Draft 2020-12。
- 上游登记快照：`manifests/upstream-sources.json`。
- 单文件清单：每个实际采集文件生成一条 manifest entry；不能只登记仓库级 LICENSE。
- schema 版本当前为 `1.1.0`；字段变更必须更新版本并保留迁移说明。
- 向后兼容：`1.0.0` 条目无 `storage` 仍合法；`1.1.0` 条目必须
  带 `storage` 登记；带 `storage` 的条目必须是 `1.1.0`。
  catalog（`manifests/upstream-sources.json`）同步为 1.1.0，
  全部来源均已登记 `storage`。

## 3. 必需字段

| 字段 | 作用 |
|---|---|
| schema_version | Manifest schema 版本 |
| source_id | 稳定、唯一的数据源/文件 ID |
| dataset_kind | geosite、geoip、asn、ip-prefix 等类型 |
| upstream | 仓库、分支/标签、commit、原始路径与格式 |
| snapshot | 捕获时间、blob/tree SHA、ETag 等不可变快照证据 |
| artifact | 文件名、SHA256、大小、内容留存策略 |
| provenance | 该文件从哪些输入派生、合并或转换 |
| license_review | 许可状态、证据 URL、义务和审核备注 |
| collection_policy | 是否允许获取、留存、公开分发及期限 |
| storage（1.1.0） | 存储登记：kind/locator/visibility/retention（+legacy 存量标记），见 §10 |

## 4. 许可状态与门禁

- `approved`：审核证据完整，可按记录范围进入自动化流程。
- `approved-with-obligations`：允许使用，但必须履行署名、回链、相同方式共享或其他义务。
- `restricted`：只允许满足明确限制的隔离流程，默认不公开。
- `review`：证据不足，默认不采集内容、不留存内容、不公开。
- `blocked`：禁止获取、留存和分发。

Rules 默认发布门禁只接受 `approved` 与满足全部 obligations 的 `approved-with-obligations`。任一输入处于 `review`、`restricted` 或 `blocked`，整个派生产物不得进入默认公开目录。

## 5. 不可变性与哈希

- 上游分支名不是版本；每条已采集文件必须绑定 40 位 commit SHA 和文件 blob SHA。
- 本地原始文件计算 SHA256；上游 API 未提供 SHA256 时必须自行计算。
- 相同路径在不同来源、分支或 commit 下必须生成不同记录。
- 任何来源更新都产生新 snapshot，不覆盖历史记录；但受限数据（例如 GeoLite2）必须服从其特定删除义务，不得以通用不可变快照策略覆盖合同限制。
- 文件内容尚未实际下载时，`sha256_status` 必须是 `not-yet-collected`，不得伪造哈希。

## 6. GeoLite2 特别处理

GeoLite2 的 EULA 与普通永久快照机制不兼容。当前 source catalog 将其标记为 `restricted` 与 `metadata-only`。未完成 EULA 下游义务、公开 Raw 共享适用性和 30 天旧版本销毁机制的专项审查前，不允许下载数据库二进制到仓库或公开分发。

## 7. GeoSite 标签身份

- 原始标签名、原始路径、属性后缀必须完整保留。
- v2fly 标签、sing-geosite SRS 标签、属性变体不能互相覆盖。
- 规范化服务 ID 仅用于关联和检索，不替换原始标签。
- 标签名相同不代表规则内容相同；必须比较文件内容并保留多源 provenance。

## 8. 当前登记文件的边界

`manifests/upstream-sources.json` 是 source-level 审查登记，不是完整 file-level manifest。它包含已核验快照与待审依赖。只有真实获取文件、计算哈希、完成许可证审查后，才可生成 file-level manifest 并向 Database 交付。

## 9. 校验要求

后续 Source CI 至少校验：
1. JSON Schema 结构合法。
2. source_id 唯一。
3. commit SHA / blob SHA / SHA256 格式合法。
4. 所有 provenance 引用存在且无循环。
5. `review` / `restricted` / `blocked` 不得声明公开分发许可。
6. `approved-with-obligations` 必须列出非空 obligations 和 required_attribution（若署名适用）。
7. 任何数据源更新时重新检查 LICENSE、NOTICE、README、配置依赖和文件头。

## 10. storage 存储登记（1.1.0，2027-01-02 采纳）

分层存储政策见 `docs/STORAGE_POLICY.md`。`storage` 只登记
字节存在哪里，不改变数据身份、不授予分发权、不开启公开导出：

- `kind`：`git` / `github-release` / `actions-artifact` /
  `object-storage` / `metadata-only`。
- `locator`：仓库相对路径、`<tag>#<asset-name>`、artifact 名
  或对象键；metadata-only 时为 `null`；不得含密钥、签名参数、
  查询串、URL 或内部绝对路径。
- `visibility`：`public` / `private`，按真实可达性如实登记
  （公开仓 Git/Release/artifact 均为 public）。
- `retention`：保留与删除义务，如 `retain-immutable`、
  `metadata-only`、`delete-per-obligations`。
- `legacy`：仅政策前存量 Git 登记可为 `true`（存量 11 个
  来源 kind=git、legacy=true，含 sing review 如实登记；
  其余 27 个来源 metadata-only/private）。

门禁（`tools/validate_manifest.py` 强制）：review/restricted/
blocked 必须 private 或 metadata-only，唯一例外是政策前
review 存量 Git 登记（kind=git + legacy=true）；公开 Release
与 artifact 限 `license_status=approved`；object-storage 只许
private；blocked 只许 metadata-only；新 Git 文件 >10 MiB
拒绝登记。Git 停新增大体量门禁见 STORAGE_POLICY.md §5。
