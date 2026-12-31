# GeoIP 外部输入源审查记录

> 审查日期：2026-12-31  
> 状态：第二轮候选源核验；仍未完成全部 GeoIP 来源的许可放行。  
> 重点：聚合仓库的 LICENSE 不等于每一个上游 IP 数据集的许可证。

## 1. DB-IP Lite

- 官方下载与许可：https://db-ip.com/db/lite.php
- 官方 FAQ：https://db-ip.com/faq.php
- 官方许可：CC BY 4.0。
- 官方说明：DB-IP Lite 免费数据库可用于应用，需署名 DB-IP；FAQ 明确免费数据库可在遵守许可条件时用于商业产品并再分发。
- 数据库更新：官方页面显示按月更新；Country、City、ASN Lite 均有提供。
- 与 v2fly/geoip 的关系：其当前 config 输入使用 DB-IP Country MMDB。
- 工程状态：`approved-with-obligations`（仅限 DB-IP Lite 对应数据集；不是所有 DB-IP 商业数据库）。
- 必须执行：保留 DB-IP 署名与许可证链接；Web 应用若展示/使用查询结果，按 DB-IP 官方要求在相关页面提供回链；记录每月版本和 SHA256。
- 禁止混淆：DB-IP 付费数据库条款与 Lite 免费数据库许可不同。不得将付费数据库误登记为 CC BY 4.0。

## 2. MaxMind GeoLite2

- 官方 EULA：https://www.maxmind.com/en/geolite/eula
- 官方共享说明：https://support.maxmind.com/knowledge-base/articles/who-is-covered-by-the-geolite-end-user-license-agreement
- 官方商业再分发许可说明：https://support.maxmind.com/knowledge-base/articles/commercial-license-for-geolite
- 当前 EULA 页面标注更新日期：2026-02-12。
- EULA 将 CC BY-SA 4.0 纳入相关条款，并要求 MaxMind 署名；向第三方披露/共享数据时，须符合 EULA 对披露的限制，并使接收方承担相同或实质相似的合同义务。
- EULA 还要求：发布更新后的 GeoLite 数据库后，30 天内停止使用并销毁旧版本；不得用于识别特定家庭、个人或街道地址；另有 FCRA 用途限制。
- Loyalsoldier/geoip 的当前 config 明确引用 GeoLite2 Country CSV 和 ASN CSV；P3TERX/GeoLite.mmdb README 也明确引用 MaxMind 版权及 EULA；MetaCubeX release 当前包含 GeoLite2-ASN.mmdb 等产物，但具体生成输入仍需继续核实。
- 工程状态：`restricted`（在取得法律确认或 MaxMind 单独许可前，不得进入 Source 的永久历史原始文件归档和默认公开 Raw 分发）。
- 特殊处理建议：仅保存来源、版本、下载时间、哈希、文件名、上游 commit/ETag 等非数据库内容元数据；如确需临时处理最新数据，必须实现不超过 30 天的旧版本销毁策略、下游 EULA 义务传递和署名机制。当前 Source 的 immutable 原始快照策略与 GeoLite 旧版本销毁要求存在冲突，不能直接套用普通快照策略。
- 不应把 P3TERX 镜像仓库的公开下载权限理解为 MaxMind 的再分发许可。

## 3. China Operator IP

- 上游：https://github.com/gaoyifan/china-operator-ip
- 仓库默认分支：`master`；仓库元数据许可证：MIT。
- `ip-lists` 分支本次提交：`84ecef74760e3fb28e4a55a54847b0469c161b68`（2026-12-30 10:00:44 UTC）。
- README 说明数据依据 BGP/ASN 分析，另提供基于 RIR delegated statistics 的登记兜底集合；每日自动更新。
- 工程状态：`review`。仓库 MIT 许可已核验，但仍需记录 BGP RIB 快照来源、RIR 原始数据版本及各输出列表的生成 provenance。
- 采集要求：BGP 与 RIR 输入分别登记；`china` 与 `china-rir` 列表不能混成同一语义标签；记录生成提交与源快照。

## 4. 官方网络前缀 Feed（当前未发现明确的数据再分发许可）

以下来源由服务商/项目官方发布，适合识别其网络前缀，但本次查阅到的文档未能确认对任意第三方长期镜像/再分发的明确许可。不能因其是公开 API 就自动视为 CC0/MIT。

| 数据源 | 官方输入地址 | 已确认用途/说明 | 当前状态 |
|---|---|---|---|
| Tor Exit List | https://check.torproject.org/torbulkexitlist | Tor 官方出口节点列表 | review |
| Cloudflare | https://www.cloudflare.com/ips/ | Cloudflare 官方 IP 范围 | review |
| Google | https://www.gstatic.com/ipranges/goog.json、https://www.gstatic.com/ipranges/cloud.json | Google 公布的 IP 前缀 JSON | review |
| AWS | https://ip-ranges.amazonaws.com/ip-ranges.json | AWS 官方 IP 范围 JSON | review |
| Fastly | https://api.fastly.com/public-ip-list | Fastly 官方 CDN IP 范围 JSON | review |
| Telegram | https://core.telegram.org/resources/cidr.txt | Telegram 官方 CIDR 文本 | review |

工程处理：
- 先保存官方文档 URL、API URL、获取时间、响应头、内容哈希和数据用途说明。
- 在许可/条款未明确前，允许进行来源研究和受控的内部兼容性测试，不进入公开再分发。
- 不得把厂商官方 feed 与第三方整理的“某品牌 IP 列表”混为一类；前者应按原样记录，后者另行审查来源。

## 5. 当前 GeoIP 结论

- DB-IP Lite：许可较明确，可在满足 CC BY 4.0 署名要求后单独纳入；需确保不是商业版数据。
- MaxMind GeoLite2：标记 restricted。30 天旧版本销毁义务与永久原始快照存在直接冲突，必须隔离处理或取得额外许可/法律确认。
- China Operator IP：仓库 MIT，但输入由 BGP 与 RIR 组成，继续审查 provenance。
- Tor、Cloudflare、Google、AWS、Fastly、Telegram：本轮只确认官方发布端点/用途，未确认通用再分发许可，全部 review。
- GeoIP 任何混合产物都必须保留来源组成关系；只要包含一个 restricted/review 输入，整体不得进入默认公开输出。

## 6. 后续动作

1. 核实 MaxMind GeoLite2 EULA 对公开 Raw 订阅、第三方下载和版本保留的具体适用方式；未解决前不采集数据库二进制。
2. 为 DB-IP Lite 建立单独 source id 和署名模板。
3. 对 China Operator IP 获取 BGP/RIR 输入快照与生成过程版本。
4. 对官方厂商 Feed 逐项检查网站/API Terms、robots/API usage、明确许可或书面授权。
5. 将状态和约束固化到 manifest schema 与 CI 发布门禁。


## 7. DB-IP Country Lite 2026-12 官方发行复核（2026-12-31）

- 官方下载页：https://db-ip.com/db/download/ip-to-country-lite
- 官方直接下载地址：https://download.db-ip.com/free/dbip-country-lite-2026-12.mmdb.gz
- 发行版本：2026-12；格式：MMDB gzip；官方页面显示 711,243 条记录，8.0 MB。
- 官方 MD5：`7e1ded689363cdb717d68a6fa678accb`；官方 SHA1：`4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`。
- 许可证：CC BY 4.0。官方要求署名 DB-IP.com；Web 应用在展示或使用查询结果的页面提供 DB-IP 链接。
- 当前处理：建立独立 file-level Manifest，登记直接 URL、月度版本、官方 MD5/SHA1、署名义务。项目 SHA-256 尚未下载计算，不能将官方 MD5/SHA1 误记为 SHA-256。
- 采集门禁：允许受控下载和保留；在 Raw、客户端适配输出及网页端署名链路落实前，公开分发保持关闭。
- 范围限制：只适用于 DB-IP Lite Country 2026-12，不适用于 DB-IP 付费数据库、City Lite 或 ASN Lite。
