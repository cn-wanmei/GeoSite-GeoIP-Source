# GeoSite-GeoIP-Source

[![Validate source manifests](https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/workflows/validate-manifest.yml/badge.svg)](https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/workflows/validate-manifest.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 全球 GeoSite / GeoIP 上游数据收集与来源归档项目：原样留存、来源独立、版本可追溯、授权先审查。

本仓库是三项目流水线的第一环，只负责发现、登记、采集并保存上游原始数据，不做跨源规则合并，也不做客户端格式转换：

```text
GeoSite-GeoIP-Source（本仓库：上游采集与归档）
  → GeoSite-GeoIP-Database（解析、标准化、合并与审计）
    → GeoSite-GeoIP-Rules（多客户端规则适配与分发）
```

## 特性

- **固定版本归档**：每个快照记录来源 URL、仓库、分支、commit、采集时间、逐文件 SHA256、Git blob SHA、许可证与审查状态；同名文件跨上游互不覆盖，原始标签名与内容原样保留。
- **许可证先行**：许可证不明确的数据只登记和隔离（review/restricted），不得自动进入公开分发链路；技术规则相同不代表许可证允许合并。
- **不可变清单**：file-level JSONL manifest 以 `source_id@commit_sha` 命名、固定版本不覆盖，下游按清单消费。
- **失败不覆盖**：采集失败不得覆盖最后一次有效快照；历史 CI 失败保留原始结论，审计见 [docs/archive/CI_FAILURE_AUDIT.md](docs/archive/CI_FAILURE_AUDIT.md)。
- **语义不冒充**：RIR 注册国家只表示注册信息，不冒充真实 IP 地理位置。

## 数据范围

- GeoSite：以 v2fly 全部基础标签为主干；同时收录 sing-geosite 的同名标签、属性变体及独有标签；MetaCubeX 等来源独立归档。
- GeoIP：与 GeoSite 分开管理，覆盖国家/地区、ASN、网络组织及云、CDN、Hosting、ISP、安全服务商等来源。
- 目录范围为 all。服务目录按实际发现的数据动态生成，不以手工静态名单限制采集范围。

## 快速开始

本仓库面向下游 Database 消费与审计复核，不提供面向终端用户的订阅地址（公开导出保持关闭，开启须单独批准；客户端规则见 GeoSite-GeoIP-Rules）。

```bash
git clone https://github.com/cn-wanmei/GeoSite-GeoIP-Source.git
cd GeoSite-GeoIP-Source
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v   # 全量回归测试
```

采集与发布由 GitHub Actions 的 `workflow_dispatch` 工作流按固定 pin 执行（见 `.github/workflows/`），不在本地直接改写 `sources/` 快照。

## 目录结构

```text
sources/      上游原始数据快照（按来源独立目录，互不覆盖）
manifests/    source catalog 与不可变 file-level 清单
schemas/      manifest / 快照 JSON Schema 契约
tools/        采集、校验与清单生成工具
tests/        回归与守卫测试（含文档治理一致性守卫）
docs/         现行规范与审计文档；docs/archive/ 为历史归档
reports/      阶段性报告
```

详见 [目录结构](docs/DIRECTORY_STRUCTURE.md) 与 [数据规范](docs/DATA_SPECIFICATION.md)。开发记录见 [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md)（含归档索引），路线图见 [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md)。

## 关键约束

1. 不同上游的同名文件不得互相覆盖。
2. 原始标签名、属性和文件内容必须保留；规范化名称只能作为索引。
3. 每个快照记录来源 URL、仓库、分支、commit、采集时间、文件 SHA256、许可证与审查状态。
4. 许可证不明确的数据可以登记和隔离，但不得自动进入公开分发链路。
5. 采集失败不得覆盖最后一次有效快照。

## 当前进度（历史里程碑，当前真值见文末「当前状态」）

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明与开发文档。
- [x] P0：新增 4 个明确声明 CC0 的 ipverse GeoIP/ASN 编译数据源（许可仅覆盖发布产品，不扩展到底层原始输入）。
- [x] P0：GeoSite 上游许可证直接采集政策已确认；v2fly/domain-list-community MIT 固定版本进入自动采集流程（实际归档以 Actions 验收为准）。
- [x] P1：source catalog 扩展至 31 条，其中新增 4 个明确 CC0 的 ipverse 编译数据产品；CI Run 52960779349 success，94/94 tests。
- [x] P1：country-ip-blocks 与 as-ip-blocks 已完成两份固定版本样本、file-level manifests、SHA256 与 parser 校验（Run 52961193051 success，101/101 tests）。
- [x] GeoSite：v2fly MIT 固定版本 1,572 个原始数据文件已归档；sing-geosite GPL-3.0-or-later stable/unstable 各 2,032 个 SRS 文件已归档。
- [x] GeoSite：MetaCubeX 外部输入已拆分；dnsmasq-china-list、GFWList、WindowsSpyBlocker 已按各自许可证归档；无许可证的 xishang 和含未审查外部输入的 TrackerList 保持 review。
- [x] P2：GeoSite 固定版本原始数据与 file-level manifest 已完成；v2fly 1,572、sing stable/unstable 各 2,032、已批准外部源 10。
- [x] P2：ipverse 四个 CC0 GeoIP 产品已完成固定版本全量采集与 file-level manifest（当前 pin 294,767 个数据文件，Release r2 资产存储，旧 pin Git 树副本已于 2027-01-02 移除）；[ ] 其余 GeoIP 来源许可审查、独立采集与下游署名仍在推进。
- [x] P3：固定 commit 的不可变 file-level JSONL manifest 已发布；Database 已消费主干清单并导入 5,636 条标签元数据（metadata-only）；随后完成 v2fly/sing 规则全量解析、include 展开、stable/unstable 差异、canonical candidates 和 2,032 条映射候选（均未批准公开）。

GeoSite 已完成 v2fly、sing-geosite stable/unstable，以及 MetaCubeX 三个可许可外部输入源的固定版本归档；目前共 5,646 个原始文件、7,243,170 bytes，包含逐文件 SHA256、Git blob SHA、许可证文本和来源鸣谢。GeoIP 方面，ipverse 四个 CC0 产品已完成固定 commit 全量采集（新 pin 294,767 个数据文件，Release r2 资产存储，见下表；此前「仅为小样本」的旧结论已作废），但这不代表所有 GeoIP 来源均已完成，其余来源仍按许可状态隔离推进。下游已消费本仓库固定版本：Database 以 Source commit `477a118e52442c645a323eee95131cb1728d2cd8` 构建基础内部 snapshot（build_id `20270101-ee51cd50a5cb7881`，public_export=false，仅 v2fly+ipverse）；mapping 治理批准 active 2,005 项、pending 30 项，内部合并 snapshot 185,655 条（public_export=false，只存内部），已批准项的 sing 侧规则仅以合并结果进入该内部 snapshot，license_status=review 与公开隔离不变。Rules 阶段 3/4 多客户端内部适配已完成并全量对账，产物未公开、无订阅地址。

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
- Database 已从三份主干清单实际导入 5,636 条标签元数据，Run 52976238093 success（当时尚未解析规则内容；现已完成全量解析、mapping 治理与内部合并 snapshot，仍无可公开分发规则，见文末当前状态）。

## GeoIP 当前真实状态（2027-01-01）

**ipverse 四个 CC0 产品已完成固定 commit 全量采集、归档和 file-level manifest；这不等于所有 GeoIP 来源均已完成。**

| 产品 | 固定 commit | 数据文件数 | 数据字节数 | 校验记录数 |
|---|---|---:|---:|---:|
| as-ip-blocks | 40ffa5748c259b53601693136b2c0c2edeab875e | 293,298 | 58,969,822 | 625,709 |
| as-metadata | 9559136c58f952ffdb49409b60df0b61d646746a | 2 | 78,936,303 | 253,792 |
| country-ip-blocks | fb7e0ec0b31775074eb1c5c6e663561a657ce99c | 708 | 8,736,640 | 250,989 |
| geo-ip-blocks | 30183ebfa7696511c2cb0f0516def6d171176695 | 759 | 25,166,484 | 694,508 |
| **合计** | 4 个独立固定快照（Release r2 资产） | **294,767** | **171,809,249** | **1,824,998** |

当前 pin 数据与逐文件 manifest 只存不可变 Release r2 资产
（`geoip-ipverse-<product>-<pin>-r2`），Git 树只留 summary JSON、
3 个试点样本与 `manifests/ipverse-recovery-manifest.json`
（来源/pin/资产名/SHA256/文件数/恢复步骤）；旧 pin Git 树副本
294,822 文件已于 2027-01-02 经用户批准从当前树移除，不改写
历史、不删 Release，旧 pin 可由 Git 历史（移除前 commit
`5e033a3dd153cbbaf99a73dee98a09e492c6a186`）或上游旧 commit 恢复。

- 四个产品均有独立 UPSTREAM_MANIFEST.json、JSONL 文件清单（在 Release 资产内）、LICENSE/README 证据、Git blob SHA、逐文件 SHA256 和大小；summary JSON 在 Git `manifests/generated/geoip/ipverse/`。
- as-ip-blocks 的 56 个文件存在上游 metadata 字段缺失警告（handle/description），不代表文件完整性失败；需保留 warning 并在下游模型中允许字段缺失。
- as-metadata 包含完整 CSV/JSON 原始文件；不能将它们与逐 ASN prefix 列表混为一类。
- country-ip-blocks 表示 RIR 注册国家，不是实际地理位置；geo-ip-blocks 表示注册国家网络范围，也不等于流量定位。
- 四个产品的 CC0 许可范围仅按各自发布产品登记，不向底层 BGP/RIR/第三方数据源扩张。

**其他 GeoIP 来源仍未全部完成。** DB-IP Country Lite 2027-01（CSV，664,531 条区间，CC BY 4.0）已采集归档于 `sources/geoip/dbip/country-lite/2027-01/`，官方 MD5/SHA1（解压 payload）核验一致，署名义务（IP Geolocation by DB-IP — https://db-ip.com）随 catalog/file-level manifest/UPSTREAM_NOTICE 全链登记，下游为独立 `geoip-country` 类别（IP 地理位置国家，与 RIR 注册国家 `rir-country` 严格分开，见 docs/DBIP_COUNTRY_LITE.md）；Potaroo、五大 RIR、RIPE RIS、RouteViews 等独立来源继续按各自许可状态隔离（Cloudflare/Google/Fastly/Telegram/Tor/AWS CloudFront 官方 feed 的独立采集亦未放行，仅经下述 Loyalsoldier 聚合集纳入）。Loyalsoldier/geoip GEOIP 服务类十类别 cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter（发行 202612310016，合计 9,039 条 CIDR；2027-01-02 由四类别扩至十类别）已按上游 CC-BY-SA-4.0/GPL-3.0 双许可+MaxMind GeoLite2 署名采集归档于 `sources/geoip/loyalsoldier/service/202612310016/`，下游为独立 `geoip-service` 类别（与 `geoip-country`/`rir-country` 严格分开）；仅最新版分发、旧版 30 天销毁，见 docs/GEOIP_SERVICE.md。MaxMind GeoLite2 镜像源仍 restricted。GeoIP 公开分发须逐来源、逐产物通过 Database 与 Rules 的许可门禁。

## 数据来源与许可证

- 上游逐项登记见 `manifests/upstream-sources.json` 与 [docs/LICENSE_REVIEW_MATRIX.md](docs/LICENSE_REVIEW_MATRIX.md)；每个来源附许可证文本、固定 commit 与鸣谢，CC0 等许可仅按各自发布产品口径登记，不向底层原始输入扩张。
- 根目录 [`LICENSE`](LICENSE) 为 MIT（Copyright cn-wanmei），仅覆盖本仓库自有代码与文档，不重新许可归档的上游数据；review/restricted 数据不因该文件获得额外权利。

## 更新与回滚

- 上游升级走同批次 pin 升级流程：新固定版本采集、逐文件哈希复核、manifest 发布，旧 pin 快照保留可回溯。
- 大体积已批准归档走 GitHub Release 资产，Git 树停止新增大文件（存储门禁见 docs/STORAGE_POLICY.md）；ipverse 旧 pin 当前树副本已于 2027-01-02 经用户批准移除，其余存量删除仍须单独批准。

## 参与贡献

- 规则错误、来源建议与许可证线索请通过 Issue 模板提交（见 `.github/ISSUE_TEMPLATE/`）。
- 提交前请运行全量测试；涉及状态数字变更时，须同步更新文末「当前状态」单一事实源段与 `tests/test_docs_governance.py` 守卫断言。

## 当前状态（2027-01-02，单一事实源）

- **本仓库职责不变**：上游原始数据采集与归档。v2fly 1,572 文件（MIT）、sing-geosite stable/unstable 新 pin 各 2,035 SRS（license_status=review，metadata-only 登记+内部归档，legacy Git 快照保留旧 pin；2027-01-02 三上游同批次 pin 升级执行中，ipverse 新快照走 Release 资产待 CI 发布）、ipverse 四产品当前 pin 294,767 文件（CC0 发布产品口径，Release r2 资产存储，旧 pin Git 树副本已移除）等固定版本归档与 file-level manifest 已完成；其余 GeoIP 来源按许可状态隔离推进，未完成者不冒充完成。
- **下游实测状态**：Database mapping active **2,005**、pending **30**，内部合并 snapshot **185,655** 条（public_export=false）；Rules 阶段 3（Mihomo/sing-box/Egern）与阶段 4（Surge/Shadowrocket/Quantumult X/Loon/V2Ray/Xray）内部适配已完成。全部产物只在内部，未公开导出、无订阅地址。
- **许可证**：根目录 `LICENSE` 为 MIT（Copyright cn-wanmei），仅覆盖本仓库自有代码与文档，不重新许可归档的上游数据；review/restricted 数据不因该文件获得额外权利，sing-geosite 继续 review 隔离。
- **存储**：分层存储已采纳（docs/STORAGE_POLICY.md）；ipverse 当前 pin 走 Release r2 资产，旧 pin Git 树副本 294,822 文件已于 2027-01-02 经用户批准从当前树移除（不改写历史，恢复见 manifests/ipverse-recovery-manifest.json），sing legacy SRS 未动。
- **底线**：公开导出保持关闭，开启须用户单独批准；RIR 注册国家不冒充真实 IP 地理位置。

## License

[MIT](LICENSE) © cn-wanmei（仅覆盖本仓库自有代码与文档；上游数据权利归各自权利人，见上文「数据来源与许可证」）。
