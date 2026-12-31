# IPverse CC0 GeoIP / ASN 数据源专项审查

- 审查日期：2026-12-31
- 目标：优先采用明确声明可再利用/再分发的数据产品，替代许可不明的原始 RIR、BGP、WHOIS 和商业 GeoIP 数据源。
- 结论仅覆盖下表 ipverse 仓库发布的编译数据产品，不代表其底层所有原始上游源均可由本项目直接抓取、镜像或重新许可。

## 纳入来源

| source_id | 数据产品 | 固定 commit | tree SHA | README blob SHA | 许可 |
|---|---|---|---|---|---|
| geoip.ipverse.country-ip-blocks | ipverse/country-ip-blocks | 69be18f77c1e71c7875682ed4cd3702bb324109a | fb2e43c4e761297c9f437128281e774060c5e55f | 2380abded22eeb69b46147ffc4cff1d25538b411 | CC0-1.0 |
| geoip.ipverse.geo-ip-blocks | ipverse/geo-ip-blocks | 3111af18fd633592809f0610378d726c6c9f7bc1 | df45ca9d82425fd28d10986e5eba9921086e220e | c4e96e0ffbd2dcda3bab78b7b1b023294922995d | CC0-1.0 |
| geoip.ipverse.as-ip-blocks | ipverse/as-ip-blocks | 5e04faf85910a460da324ac2fae514f890fc7d22 | 2203da170367cd3ed7aace2b1dab2baea54db006 | 1e81501f1d7b8f43030d4eb17e3685ada0ba0cbe | CC0-1.0 |
| geoip.ipverse.as-metadata | ipverse/as-metadata | 88e788704a02e73521e64e092fc576ba3fd24787 | 8bdb49255c9e9f46d4589014c0efe99f4c07dd67 | 9c9c866c75f0e51fb440e5d8274b3c000b6f5783 | CC0-1.0 |

country-ip-blocks、as-ip-blocks、as-metadata 三个仓库 README 明确声明数据以 CC0 1.0 Universal 发布；geo-ip-blocks 的 GitHub 仓库元数据标记 CC0-1.0，且固定版本根 LICENSE 为 CC0 1.0 Universal，但 README 未重复许可说明，因此其 license_scope 单独标记为 repository。四个 LICENSE blob SHA 均为 0e259d42c996742e9e3cba14c677129b2c1b6311。证据 URL 固定到 commit SHA，不使用浮动 latest URL。

## 许可适用范围

- 对 ipverse 明确发布并声明 CC0 的编译数据产品，按其 dataset-level CC0 声明登记为 approved，允许本项目获取、保留、修改和公开再分发该产品快照。
- CC0 不要求署名；本项目仍自愿保留来源、版本、commit、SHA256 和来源链接。
- CC0 只适用于 ipverse 在对应仓库发布的编译数据产品。本项目不据此推定 AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC、Potaroo、RouteViews、RIPE RIS、WHOIS、运营商 geofeed 或商业数据库的原始数据自动获得 CC0。
- 本轮不直接下载或镜像上述底层原始输入；只登记固定版本的 ipverse 发布仓库。
- CC0 标准文本由声明者在其拥有相关权利的范围内作出，并不保证已清理所有第三方权利。若发现具体权利争议，应立即隔离相关快照并回退为 review。

## 数据语义

### country-ip-blocks
- 来自五大 RIR delegated registration 数据，只表示资源分配/指派时的注册国家代码。
- Database 字段必须使用 rir_registered_country_code，不得写入 geo_country，也不得称为实际 IP 物理位置。

### geo-ip-blocks
- 来源为 network registration records，覆盖部分子分配/重分配；仍是运营商登记口径，不保证流量实际发出地。
- 不与 country-ip-blocks 合并为同一事实，保留 source_id 和不同语义。

### as-ip-blocks
- 仅包含最近 90 天内至少有一个 BGP announce 的 AS 前缀。
- 是路由可见性，不是完整资源分配登记，也不等于资源所有权。

### as-metadata
- 包含 ASN handle、组织描述、RIR country code、geofeed URL、注册时间及 BGP 派生连接指标。
- metadata.countryCode 只能映射为 rir_registered_country_code；provider/customer/peer、degree、reach、networkRole 可能是派生或启发式元数据。

## 未纳入候选

- ipverse/bot-ip-blocks：仓库声明 CC0，但汇集多个第三方搜索引擎、AI crawler 和监控供应商 feed。由于本轮未逐供应商核对 feed 条款，暂不标为 approved，不进入本轮四项放行清单；后续逐服务拆分许可审核。
- geo-ip-blocks 的批准只覆盖其 CC0 编译产品，不批准直接采集底层 WHOIS/geofeed 原始文件。

## 采集与发布门禁

- 本次只完成来源注册和许可证据登记；没有下载完整数据集、计算数据文件 SHA256、生成 file-level immutable manifests 或对外发布文件。
- 下一步按固定 commit 做小规模文件级采集试点：单国家 JSON、单 ASN JSON、as.json/CSV 小样本；验证格式、CIDR 合法性、IPv4/IPv6 分离、重复与覆盖关系。
- 通过后再评估全量 snapshot。每个实际下载文件必须记录原始 URL、commit、Git blob SHA（若适用）、SHA256、大小、采集时间和 CC0 许可证据。
- 不得混用 rir_registered_country_code、registration_country_code、announced_prefix、asn_registry_metadata 等不同来源语义。
- 未完成文件级 SHA256 和 parser 验证前，不得将已登记许可描述成已完成采集。

## 固定证据链接
- ipverse/country-ip-blocks README: https://github.com/ipverse/country-ip-blocks/blob/69be18f77c1e71c7875682ed4cd3702bb324109a/README.md
- ipverse/country-ip-blocks LICENSE: https://github.com/ipverse/country-ip-blocks/blob/69be18f77c1e71c7875682ed4cd3702bb324109a/LICENSE
- ipverse/geo-ip-blocks README: https://github.com/ipverse/geo-ip-blocks/blob/3111af18fd633592809f0610378d726c6c9f7bc1/README.md
- ipverse/geo-ip-blocks LICENSE: https://github.com/ipverse/geo-ip-blocks/blob/3111af18fd633592809f0610378d726c6c9f7bc1/LICENSE
- ipverse/as-ip-blocks README: https://github.com/ipverse/as-ip-blocks/blob/5e04faf85910a460da324ac2fae514f890fc7d22/README.md
- ipverse/as-ip-blocks LICENSE: https://github.com/ipverse/as-ip-blocks/blob/5e04faf85910a460da324ac2fae514f890fc7d22/LICENSE
- ipverse/as-metadata README: https://github.com/ipverse/as-metadata/blob/88e788704a02e73521e64e092fc576ba3fd24787/README.md
- ipverse/as-metadata LICENSE: https://github.com/ipverse/as-metadata/blob/88e788704a02e73521e64e092fc576ba3fd24787/LICENSE
