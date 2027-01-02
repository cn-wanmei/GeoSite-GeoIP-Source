# 上游许可证审查矩阵（首轮）

> 日期：2026-12-31  
> 状态定义：`approved` 可进入自动公开流程；`restricted` 仅在明确限制条件下使用；`review` 待权利链/条款核实；`blocked` 不得使用。  
> 本表是工程审查记录，不构成法律意见。仓库级 LICENSE 不必然覆盖第三方数据和生成产物。

| 来源 | 仓库声明/证据 | 数据来源或特殊条件 | 当前状态 | 自动公开策略 |
|---|---|---|---|---|
| v2fly/domain-list-community | 固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6 的仓库 LICENSE 为 MIT；README 明确 data/ 是 GeoSite 域名规则数据 | 按用户确认的上游仓库许可政策，允许随原始 LICENSE 一并采集、保留和再分发；不扩展到仓库外部第三方输入 | approved（repository-level） | 直接采集；每份快照附完整 LICENSE、项目名、仓库链接、固定 commit 与鸣谢 |
| SagerNet/sing-geosite（stable / unstable） | 仓库 main 固定 commit dd64ae0ebf2ee69166c0510042b3e96c085f27df 的 LICENSE 为 GPL-3.0-or-later；rule-set 与 rule-set-unstable 各自固定 commit | 按用户确认的上游仓库许可政策，分别采集两分支 SRS；每份快照附完整 GPL LICENSE、分支 commit、项目链接与鸣谢 | approved（repository-level） | 直接采集；stable/unstable 独立目录，不互相覆盖 |
| MetaCubeX/meta-rules-dat | GPL-3.0 LICENSE | 配置引用多个外部数据源；release 是生成产物 | review | 先追踪输入源 |
| MetaCubeX/geo | GPL-3.0 LICENSE | 当前核验主要是 Go 实现代码，不是独立规则数据集 | review | 仅作实现参考 |
| v2fly/geoip | CC-BY-SA-4.0 LICENSE | README 指明 DB-IP Lite 数据 CC-BY-4.0；当前 config 输入 DB-IP Country MMDB | review | 按数据集分别署名/遵守许可 |
| Loyalsoldier/geoip | CC-BY-SA-4.0 LICENSE；另有 LICENSE-GPL（双文件未划分范围） | GeoLite2、China Operator IP、Tor、Cloudflare、Google、AWS、Fastly、Telegram 等混合输入 | approved-with-obligations（仅 cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter 十服务类别固定发行，2027-01-02 用户批准，同日由四类别扩至十类别） | 双许可证全文+MaxMind 署名全链；最新版分发、旧版 30 天销毁（docs/GEOIP_SERVICE.md）；其余类别（如 cn）仍未放行 |
| P3TERX/GeoLite.mmdb | GitHub API 未声明仓库 license；README 链接 MaxMind GeoLite2 EULA 与 CC BY-SA 4.0 | MaxMind 数据版权；共享需遵守 EULA 的下游义务、更新与旧版本销毁要求 | restricted | 不得进入永久快照/默认公开 Raw |
| DB-IP Lite | 官方许可页面 CC BY 4.0 | 免费 Lite 数据可再分发，但必须署名；Web 展示/使用结果需按要求回链 | approved-with-obligations | 仅 Lite 数据、附署名与版本哈希 |
| gaoyifan/china-operator-ip | 仓库元数据 MIT；ip-lists 分支 | 数据来自 BGP/ASN 与 RIR delegated statistics，需保存输入 provenance | review | 待完成来源链审查 |
| Tor Exit List | 官方出口节点 Feed | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |
| Cloudflare IP ranges | 官方 IP 范围页面/API | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |
| Google IP ranges | 官方 JSON Feed | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |
| AWS IP ranges | 官方 JSON Feed | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |
| Fastly IP ranges | 官方 JSON Feed | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |
| Telegram CIDR | 官方 CIDR Feed | 本轮未确认通用第三方再分发许可 | review | 暂不自动公开 |

## MaxMind GeoLite2 特别限制

MaxMind 官方 GeoLite EULA 页面标注更新于 2026-02-12。EULA 将 CC BY-SA 4.0 纳入相关条款，并要求署名；向第三方披露/共享数据时，须符合披露限制，并使接收方承担相同或实质相似的合同义务。发布更新后的 GeoLite 数据库后，旧版本须在 30 天内停止使用并销毁；还禁止用于识别特定家庭、个人或街道地址，并包含 FCRA 用途限制。由于 Source 项目要求保留 immutable 历史快照，GeoLite2 不能直接进入永久二进制归档；在解决冲突前标记为 restricted。

官方资料：
- GeoLite EULA：https://www.maxmind.com/en/geolite/eula
- EULA 适用对象与共享义务：https://support.maxmind.com/knowledge-base/articles/who-is-covered-by-the-geolite-end-user-license-agreement
- 销售/展示 GeoLite 数据：https://support.maxmind.com/knowledge-base/articles/sell-or-display-data-from-geolite-databases-and-web-services
- GeoLite 商业再分发许可：https://support.maxmind.com/knowledge-base/articles/commercial-license-for-geolite

## DB-IP Lite 特别说明

DB-IP 官方将免费 Lite 数据库授权为 CC BY 4.0；允许在满足许可条件时使用和再分发，并要求署名。DB-IP 付费数据库适用不同条款，不得混用。当前只将 DB-IP Lite 标记为带义务可用，不自动批准 DB-IP 商业版。

官方资料：
- Lite 下载与许可：https://db-ip.com/db/lite.php
- FAQ（免费数据库再分发）：https://db-ip.com/faq.php

## 工程强制规则

- 不得将 GitHub 仓库的 `license.spdx_id` 直接复制为每个数据文件的最终许可结论。
- manifest 必须允许一个文件关联多个数据来源与多个许可义务。
- 每个数据集必须记录：原始来源、上游版本/commit、原始路径、版权声明、许可证 URL/SPDX（若可确认）、署名文本、ShareAlike/下游条款、更新时间/删除义务、审核状态和审核证据。
- `review`、`restricted`、`blocked` 均不得进入默认公开聚合产物；`restricted` 只能进入明确隔离且满足条件的独立流程。
- 每次源文件更新都应重新检查 LICENSE、NOTICE、README、文件头和来源配置变化；许可证变化触发人工复核。


## DB-IP Lite 2026-12 发行级证据更新

2026-12-31 从 DB-IP 官方 Country Lite 下载页核验到 2026-12 发行：MMDB 格式，711,243 条记录，官方列出 MD5 `7e1ded689363cdb717d68a6fa678accb` 与 SHA1 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`。官方页面明确 CC BY 4.0，要求署名 DB-IP.com；Web 应用在展示或使用结果的页面提供 DB-IP 回链。该具体月度文件的 file-level Manifest 已建立，项目 SHA-256 尚待实际下载后计算。状态维持 `approved-with-obligations`；允许受控下载/保留，但在所有分发形式落实署名前，公开分发关闭。

官方证据：https://db-ip.com/db/download/ip-to-country-lite


## Potaroo ASN 与五大 RIR delegated statistics 专项复核（2026-12-31）

| 来源 | 本轮官方证据 | 未解决问题 | 当前状态 | 自动公开策略 |
|---|---|---|---|---|
| Potaroo autnums | https://bgp.potaroo.net/cidr/autnums.html；https://www.potaroo.net/papers.html；APNIC 对 CIDR Report 的介绍 | 未找到 autnums 数据文件自身明确许可证；其他文章的版权声明不能自动套用到该数据表 | review | 暂不自动公开 |
| AFRINIC delegated-extended | https://www.afrinic.net/ip-resources-management；NRO statistics | 确认每日公开发布，未确认第三方历史保留/衍生/再分发授权 | review | 暂不自动公开 |
| APNIC delegated-extended | https://www.apnic.net/about-apnic/corporate-documents/documents/resource-guidelines/rir-statistics-exchange-format/ | 标准规定公开可访问与格式，但未发现第三方再分发许可；旧文件无上游保留义务 | review | 暂不自动公开 |
| ARIN delegated-extended | https://www.arin.net/reference/research/statistics/nro_stats/ | 确认公开每日统计文件，未确认该数据产品的第三方再分发许可 | review | 暂不自动公开 |
| LACNIC delegated-extended | https://ftp.lacnic.net/pub/stats/lacnic/README；https://ftp.lacnic.net/pub/stats/lacnic/RIR-Statistics-Exchange-Format.txt | README/格式和签名文件未明确授权第三方长期保存和再分发 | review | 暂不自动公开 |
| RIPE NCC delegated-extended | https://www.nro.net/about/rirs/statistics/；https://ftp.ripe.net/pub/stats/ripencc/；RIPE Database Terms | RIPE Database Terms 的适用对象与 delegated-extended 文件是否相同尚未确认 | review | 暂不自动公开 |

补充：RIR `cc` 表示资源持有组织的法定所在地，不是 IP 当前实际使用地；APNIC 标准明确不建议将其直接作为 IP 地理定位依据。详细审查见 `docs/POTAROO_RIR_DATA_LICENSE_AUDIT.md`。


## 动态网络前缀 Feed 专项审查（2026-12-31）

详见 `docs/LIVE_NETWORK_PREFIX_FEEDS_AUDIT.md`。本轮核对了 Cloudflare、Google、Fastly、Telegram、Tor 官方 feed 的实际语义和文档边界；没有找到足以批准第三方长期留存、衍生数据库和公开再分发的明确许可，因此维持 review / metadata-only。

关键数据语义约束：
- Cloudflare ips-v4/ips-v6 是官方文档所述 shared proxy/origin-facing ranges，不代表所有 Cloudflare 产品网络。
- Google goog.json 与 cloud.json 必须独立保留；前者是 Google-owned ranges，后者是 Google Cloud customer resource ranges。官方对特定 Google APIs 默认域名范围的推导方法涉及集合扣除，不可粗暴合并。
- Fastly CDN Public IP List 与 Agent Relay geofeed 是两种不同用途、不同格式的 feed，已分别登记。
- Telegram resources/cidr.txt 是官方 CIDR 列表；help.getConfig 返回的 DC endpoints 动态变化，不能等同于静态全服务 IP 清单。
- Tor Bulk Exit List 是出口地址 feed，不是全部 Tor relay；exporter 软件许可证不能自动推导 feed 数据许可。

## CC0 替代数据源：ipverse 编译数据产品（2026-12-31）

| 来源 | 固定版本 | 数据集许可 | 当前状态 | 语义限制 |
|---|---|---|---|---|
| ipverse/country-ip-blocks | 69be18f77c1e71c7875682ed4cd3702bb324109a | CC0-1.0 | approved | RIR delegation country；只能作为 rir_registered_country_code |
| ipverse/geo-ip-blocks | 3111af18fd633592809f0610378d726c6c9f7bc1 | CC0-1.0 | approved | network-registration country，不等于实际流量地理位置 |
| ipverse/as-ip-blocks | 5e04faf85910a460da324ac2fae514f890fc7d22 | CC0-1.0 | approved | 最近 90 天有 BGP announcement 的聚合前缀 |
| ipverse/as-metadata | 88e788704a02e73521e64e092fc576ba3fd24787 | CC0-1.0 | approved | RIR countryCode 为注册国；拓扑字段可能是派生/启发式 |

四个仓库 README 均声明其数据以 CC0 1.0 Universal 发布，LICENSE blob SHA 均为 0e259d42c996742e9e3cba14c677129b2c1b6311。许可范围仅覆盖 ipverse 发布的编译数据产品，不扩展到底层 RIR、BGP、WHOIS、RouteViews、RIPE RIS 或运营商 geofeed 原始数据。详细证据与数据语义见 docs/IPVERSE_CC0_DATASET_AUDIT.md。

不纳入本轮放行：ipverse/bot-ip-blocks 虽声明 CC0，但其数据汇集多个第三方供应商 feed；逐供应商条款尚未审核，暂列候选，不采集。

## GeoSite 上游仓库许可证直接采集政策（2026-12-31）

用户确认：对 GeoSite 上游，若上游仓库开源许可证允许复制和再分发，则按该仓库许可证直接采集；随数据保留项目名称、仓库链接、许可证名称/文本、固定 commit、原始路径、校验信息和鸣谢。此政策不扩大到仓库外部第三方输入、另行授权数据或未被上游许可覆盖的内容。每个来源必须携带原始 LICENSE/NOTICE（如存在），并保留 provenance。

首批放行：v2fly/domain-list-community，MIT，固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6，范围 data/。详见 docs/GEOSITE_REDISTRIBUTION_POLICY.md。


## MetaCubeX GeoSite 外部输入许可复核（2026-12-31）

| 来源 | 许可证证据 | 状态 | 采集决策 |
|---|---|---|---|
| felixonmars/dnsmasq-china-list | README 明确 WTFPL v2，固定 LICENSE | approved | 已采集 3 个配置数据文件 |
| gfwlist/gfwlist | 仓库 LGPL-2.1 metadata，COPYING.txt 为 LGPL 2.1 | approved | 已采集原始 gfwlist.txt；转换工具另行登记 |
| crazy-max/WindowsSpyBlocker | README 明确 MIT，hosts 文件头含 MIT | approved | 已采集 3 个 hosts 数据文件 |
| cokebar/gfwlist2dnsmasq | GPL-3.0 | approved（工具引用） | 仅作为转换工具，不作为数据许可 |
| xishang0128/rules | 未发现 LICENSE 或 license metadata | review | 不采集、不公开分发 |
| XIU2/TrackersListCollection | GPL-3.0，但 README 列出多个外部数据输入 | review | 等待逐输入许可核验，不采集 |

MetaCubeX/meta-rules-dat 本身 GPL-3.0 不自动覆盖其配置引用的第三方输入或编译产物。


## MetaCubeX 自身配置与生成产物边界（2026-12-31）

| 对象 | 许可证/来源 | 状态 | 处理 |
|---|---|---|---|
| MetaCubeX configs/geosite.yaml、geosite-lite.yaml、patches/cn-remove.txt | 仓库 GPL-3.0，固定 commit 1c2632157e3aa3e80c66d0ac74a9bc620a61e18d | approved（仅仓库自有配置文件） | 已归档并附完整 LICENSE、manifest、notice |
| MetaCubeX geosite.dat / geosite.db / geosite-lite 等生成产物 | 包含 v2fly、dnsmasq、GFWList、WindowsSpyBlocker、xishang、Tracker 等不同输入 | review | 不因仓库 GPL-3.0 自动放行；待全部依赖许可和生成链路确认 |
