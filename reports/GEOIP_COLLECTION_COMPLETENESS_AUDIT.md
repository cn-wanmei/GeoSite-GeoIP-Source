# GeoIP 全量采集完整性审计（2027-01-01）

## 审计结论

**审计状态：未完成**

截至本次审计，GeoIP 不能标记为“全量采集完成”。本报告依据 GitHub main 分支实际目录、`manifests/upstream-sources.json`、`reports/geoip-dry-run-summary.json` 和 file-level manifest 目录核验。此审计不把来源登记、README 声明、dry-run 或样本文件误计为全量归档。

## 一、来源目录现状

实际存在的 `sources/geoip` 目录只有 `ipverse/`，其子目录如下：

- `as-ip-blocks/as/1234/aggregated.json`：仅 ASN 1234 样本。
- `country-ip-blocks/country/ad/aggregated.json`：仅 AD 国家样本。
- `geo-ip-blocks/country/ad/ad.json`：仅 AD 国家样本。
- 未发现 `ipverse/as-metadata` 的归档目录。
- 未发现五大 RIR 全量 delegated-extended 快照目录。
- 未发现 RIPE RIS / RouteViews BGP 全量输入快照目录。
- 未发现 AWS、Cloudflare、Fastly、Google、Telegram、Tor 等官方 feed 的完整固定版本原始归档目录。
- DB-IP Country Lite 2026-12 已登记并有 file-level manifest 元数据，但当前 GeoIP 原始归档目录中未见完整 MMDB/GZIP 数据文件；必须再核验实际受控归档和署名链路，不能以登记状态代替文件归档。

## 二、GeoIP 上游清单统计

从 `manifests/upstream-sources.json` 筛选 `source_id` 以 `geoip.` 开头的条目，共 **26** 项：

| 许可证/采集状态 | 数量 | 说明 |
|---|---:|---|
| approved | 4 | 4 个 ipverse 编译数据产品，CC0 范围只覆盖相应固定版本产品，不扩展到底层原始输入 |
| approved-with-obligations | 1 | DB-IP Country Lite，需全输出署名 |
| review | 20 | 包括 RIR、BGP、云厂商、CDN、ISP、Tor、Telegram、聚合配置等，尚不能进入公开归档链 |
| restricted | 1 | MaxMind GeoLite2 受 EULA 及删除义务限制，不得作为永久不可变二进制归档 |

四个 CC0 产品登记为：
1. `geoip.ipverse.as-ip-blocks`
2. `geoip.ipverse.as-metadata`
3. `geoip.ipverse.country-ip-blocks`
4. `geoip.ipverse.geo-ip-blocks`

其中目前实际目录仅能看到前三类中的三个样本产品路径；as-metadata 未见归档目录，另外三个也只有 ASN 1234 / AD 样本，不是全量快照。

## 三、当前 dry-run 边界

`reports/geoip-dry-run-summary.json` 明确记录：
- mode 为 read-only-dry-run；
- `content_downloaded=false`；
- `content_sha256_computed=false`；
- `raw_files_retained=false`；
- Git 源选择性检查仍为 review；
- BGP/RIR 来源 provenance 和再分发许可仍需单独确认。

因此，历史 dry-run、Git tree SHA、Git blob SHA 均不能证明原始数据已下载、哈希验证或持久化。Git blob SHA 不等于本地内容 SHA256。

## 四、阻断与风险

1. **覆盖缺口**：目前仅有小样本，未完成 ASN、国家/地区、IPv4/IPv6、RIR allocation/delegation、BGP announced prefixes、云/CDN/Hosting/ISP 服务商前缀等全量抓取。
2. **授权缺口**：20 项来源仍为 review；公开可访问不代表允许批量复制、长期保存、衍生数据库或公开再分发。
3. **语义混用风险**：RIR 注册国家、BGP 宣告前缀、ASN 注册信息、真实地理定位不是同一语义。不得把 country registration code 误写成 IP geolocation。
4. **数据新鲜度**：live-feed 必须记录采集时间、响应头/版本 token、原始响应 SHA256、分页/分片完成情况；不能只记录仓库 commit。
5. **失败安全**：全量快照必须先写临时目录，校验文件数、国家/ASN 覆盖、IPv4/IPv6、重复、解析错误和 SHA256，成功后才晋升；失败不得覆盖 last-known-good。
6. **DB-IP 义务**：CC BY 4.0 署名必须随每个适用输出格式传播；不能因下载成功就开放分发。
7. **MaxMind 限制**：不能将受限 GeoLite2 复制进永久公开仓库或不可变 artifact；需遵守 EULA 与删除周期。

## 五、后续执行顺序

### P0：把登记与真实归档对齐
- 对四个 ipverse CC0 产品分别固定 commit、递归遍历完整 tree，下载所有数据文件及 README/LICENSE，逐文件计算 SHA256、字节数和 Git blob SHA。
- 补齐 `as-metadata`，核验四个产品完整路径与文件数，禁止仅按样本判断成功。
- 对 DB-IP 2026-12 执行受控下载、校验官方校验和/文件格式、SHA256、保留期限和署名测试；受控数据不得混入可公开原始归档。
- 建立 `manifests/generated/geoip/` 的版本化、不可变 JSONL manifest。

### P1：逐源授权与覆盖审查
- 对五大 RIR、RIPE RIS、RouteViews、Potaroo、China Operator IP、AWS、Cloudflare、Fastly、Google、Telegram、Tor 等逐一确认数据产品级授权和归档/再分发范围。
- 将明确允许的来源纳入采集；授权不清的继续 metadata-only / review。
- 分别定义 registration、routing、service-prefix、geolocation 数据集，保留来源语义。

### P2：全量采集和质量门禁
- 建立可重跑的定时/手动采集器、失败隔离、last-known-good、SHA256 manifest、来源版本与变更报告。
- 增加国家/地区、ASN、IPv4/IPv6、数据类型、时间戳、重复/冲突和解析完整性测试。
- CI 通过后才可将对应来源状态升级为 collected；许可证仍需独立 gate。

### P3：Database 交接
- 只将已许可且完整验证的数据交接到 Database。
- 保留原始 CIDR、ASN、country code、service、scope、source ID、采集时间、原始字节哈希及许可证义务。
- Rules 输出仍须等待 Database 质量门禁与 Rules 客户端适配完成。

## 六、本轮审计状态

- 审计完成：来源清单与实际目录差距已确认。
- 全量采集：未完成。
- 已批准来源不代表已下载完整：4 个 ipverse 产品仍需全量归档；DB-IP 需受控下载与署名验证。
- 20 个 review 来源继续隔离；1 个 restricted 来源禁止永久归档。
- 本报告不改变任何来源的许可证状态，不开放任何公开分发。


## 七、上游固定快照规模补充核验

本轮读取 catalog 中登记的四个 ipverse 固定 commit，并调用对应 Git tree API：

| 产品 | 固定 commit | Tree 结果 | 文件概况 |
|---|---|---|---|
| as-ip-blocks | `5e04faf85910a460da324ac2fae514f890fc7d22` | 返回 86,610 entries，`truncated=true`，不能当作完整树统计 | 当前可见 64,957 blobs，其中 JSON 21,652、TXT 43,302；需按子树/完整 clone 补全枚举 |
| as-metadata | `88e788704a02e73521e64e092fc576ba3fd24787` | 完整，5 entries | `as.csv` 6,297,901 bytes；`as.json` 72,698,436 bytes，另含 README/LICENSE/.gitignore |
| country-ip-blocks | `69be18f77c1e71c7875682ed4cd3702bb324109a` | 完整，950 entries | 711 blobs：238 JSON、470 TXT，另含 README/LICENSE/.gitignore |
| geo-ip-blocks | `3111af18fd633592809f0610378d726c6c9f7bc1` | 完整，1,016 entries | 762 blobs：253 JSON、506 TXT，另含 README/LICENSE/.gitignore |

说明：上述是上游 Git tree 的固定版本规模，不是本仓库已采集文件数。特别是 as-ip-blocks tree API 返回 truncated，64,957 只是当前 API 响应可见数，不是最终文件总数。当前 Source 仓库仍只有 3 个样本 JSON，不可把上游规模误计为本地归档规模。
