# GeoSite-GeoIP-Source

> 全球 GeoSite / GeoIP 上游数据收集与来源归档项目。

## 项目职责

本仓库负责发现、登记、采集并保存 GeoSite 与 GeoIP 上游原始数据。核心原则是**原样留存、来源独立、版本可追溯、授权先审查**。本仓库不承担跨源规则合并和客户端格式转换。

## 数据范围

- GeoSite：以 v2fly 全部基础标签为主干；同时收录 sing-geosite 的同名标签、属性变体及独有标签；MetaCubeX 等来源独立归档。
- GeoIP：与 GeoSite 分开管理，覆盖国家/地区、ASN、网络组织及云、CDN、Hosting、ISP、安全服务商等来源。
- 目录范围为 all。服务目录按实际发现的数据动态生成，不以手工静态名单限制采集范围。

## 关键约束

1. 不同上游的同名文件不得互相覆盖。
2. 原始标签名、属性和文件内容必须保留；规范化名称只能作为索引。
3. 每个快照记录来源 URL、仓库、分支、commit、采集时间、文件 SHA256、许可证与审查状态。
4. 许可证不明确的数据可以登记和隔离，但不得自动进入公开分发链路。
5. 采集失败不得覆盖最后一次有效快照。

## 目录规划

详见 [目录结构](docs/DIRECTORY_STRUCTURE.md) 与 [数据规范](docs/DATA_SPECIFICATION.md)。

## 当前进度（2027-01-01）

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明与开发文档。
- [x] P0：新增 4 个明确声明 CC0 的 ipverse GeoIP/ASN 编译数据源（许可仅覆盖发布产品，不扩展到底层原始输入）。
- [x] P0：GeoSite 上游许可证直接采集政策已确认；v2fly/domain-list-community MIT 固定版本进入自动采集流程（实际归档以 Actions 验收为准）。
- [x] P1：source catalog 扩展至 31 条，其中新增 4 个明确 CC0 的 ipverse 编译数据产品；CI Run 52960779349 success，94/94 tests。
- [x] P1：country-ip-blocks 与 as-ip-blocks 已完成两份固定版本样本、file-level manifests、SHA256 与 parser 校验（Run 52961193051 success，101/101 tests）。
- [x] GeoSite：v2fly MIT 固定版本 1,572 个原始数据文件已归档；sing-geosite GPL-3.0-or-later stable/unstable 各 2,032 个 SRS 文件已归档。
- [x] GeoSite：MetaCubeX 外部输入已拆分；dnsmasq-china-list、GFWList、WindowsSpyBlocker 已按各自许可证归档；无许可证的 xishang 和含未审查外部输入的 TrackerList 保持 review。
- [x] P2：GeoSite 固定版本原始数据与 file-level manifest 已完成；v2fly 1,572、sing stable/unstable 各 2,032、已批准外部源 10。
- [ ] P2：GeoIP 全量采集及完整性核验仍在推进，当前 ipverse 仅有小样本。
- [x] P3：固定 commit 的不可变 file-level JSONL manifest 已发布；Database 已消费主干清单并导入 5,636 条标签元数据（metadata-only）；随后完成 v2fly/sing 规则全量解析、include 展开、stable/unstable 差异、canonical candidates 和 2,032 条映射候选（均未批准公开）。

GeoSite 已完成 v2fly、sing-geosite stable/unstable，以及 MetaCubeX 三个可许可外部输入源的固定版本归档；目前共 5,646 个原始文件、7,243,170 bytes，包含逐文件 SHA256、Git blob SHA、许可证文本和来源鸣谢。GeoIP 仍处于独立采集阶段，现有 ipverse 内容仅为小样本，不代表完整 GeoIP 数据集。


## GeoSite 新增第三方原始来源（2026-12-31）
- dnsmasq-china-list（WTFPL v2）：3 个文件，3,952,294 bytes。
- GFWList（LGPL-2.1）：原始 gfwlist.txt，102,339 bytes。
- WindowsSpyBlocker（MIT）：3 个 hosts 文件，49,359 bytes。
- 本轮新增 7 个原始文件，4,103,992 bytes；每个来源附许可证、项目链接、固定 commit、SHA256、Git blob SHA、逐文件 manifest 和鸣谢。
- xishang0128/rules 因缺少许可证声明、XIU2 TrackerListCollection 因包含未逐项审查的外部输入，均未采集。


- [x] GeoSite：MetaCubeX 自有 GPL-3.0 配置源文件独立归档（2 个 YAML 配置 + 1 个补丁文件），不与其第三方输入或生成产物混同。


## 不可变 GeoSite file-level Manifest 交接（2026-12-31）

- Source 发布目录：[`manifests/generated/geosite/`](manifests/generated/geosite/)，每份 JSONL 以 `source_id@commit_sha.jsonl` 命名，固定版本不可覆盖。
- 当前发布 7 份清单，共 5,646 条文件级元数据：v2fly 1,572、sing stable 2,032、sing unstable 2,032、其他已批准外部输入 10。
- Publisher 工作流：Run 52975864361 首次发布成功；Run 52975867069 重复执行 7/7 unchanged，证明幂等。
- Database 已从三份主干清单实际导入 5,636 条标签元数据，Run 52976238093 success；尚未解析域名规则内容或生成可分发规则。


## GeoIP 当前真实状态（2027-01-01）

**GeoIP 全量采集尚未完成。** 当前已登记 26 个 GeoIP 来源：4 个 ipverse CC0 产品、1 个需署名的 DB-IP Country Lite、20 个授权待审来源、1 个受限来源。Source 实际 GeoIP 目录目前仅有 ipverse 的少量样本（ASN 1234 与 AD 国家），尚无四个 ipverse 产品全量归档、GeoIP generated manifest 或 RIR/BGP/云/CDN/ISP 完整快照。详见 [GeoIP 完整性审计](reports/GEOIP_COLLECTION_COMPLETENESS_AUDIT.md)。
