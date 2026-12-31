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


## 2026-12-31：geo-ip-blocks 与 as-metadata 文件级试点

### geo-ip-blocks
- 固定 commit：`3111af18fd633592809f0610378d726c6c9f7bc1`；完整 Git tree 1,016 项，未截断。
- Andorra 文件路径为 `country/ad/ad.json`（不是 country-ip-blocks 的 `country/ad/aggregated.json`）；上游 Git blob SHA `dfa1c9e790964701a445405c3a1c8c726a5b9b37`。
- 实际归档 `sources/geoip/ipverse/geo-ip-blocks/country/ad/ad.json`，3,084 bytes，SHA256 `c342a892ee6b72e3c8ebd38d2e01a00e7c60484c49228031e00cf6c503921da1`。
- 新增独立 `registration-country` parser kind。该数据没有 `delegationStatus` 字段；不能套用 country-ip-blocks parser。两者仍分别保留不同来源与字段语义。
- 许可证范围继续按 repository-level CC0 记录；仅覆盖固定版本仓库发布的编译数据。

### as-metadata
- 固定 commit：`88e788704a02e73521e64e092fc576ba3fd24787`；tree 未截断，包含 `as.csv` 与 `as.json`。
- `as.csv` 上游 Git blob SHA：`164eb1c7349810b46080f55fc61430fea50e278b`；大小 6,297,901 bytes；完整读取内容 SHA256 `76f3e3e551d6c13ac1589a760ad5ef3f9dfc7aa6e0f37bbcbf644f40be2e9b46`。
- 对完整 CSV 执行 RFC4180 状态机扫描：126,882 条记录、0 重复 ASN、0 列数错误、0 country-code 格式错误，覆盖 241 个国家/地区代码（含 XX 未知代码）。
- GitHub 连接层通过 contents API / git blob API 写入 6.3 MB 文件时均返回 `h2 protocol error: error reading a body from connection`；随后回读确认文件不存在。因此**没有**将完整 CSV 标记为已归档。
- 采用安全回退：仓库只加入 30 行上游真实记录的测试 fixture；file-level manifest 使用 `source-metadata-only` 与 `metadata-only`，同时记录完整上游 CSV 的 SHA256（已由完整内容计算，且 Git blob SHA / size 与上游 tree 一致）。该 SHA256 是上游固定文件摘要，不代表完整 CSV 已存入本仓库。
- `as.json` 上游 Git tree 显示 72,698,436 bytes；当前连接器读取时返回 oversized decoded message（164,516,812 bytes），未下载、未保存、未计算 SHA256。
- 新增 CSV 验证器：检查固定四列、ASN 范围、重复 ASN、handle/description 非空和 country-code（ISO 两字母或 XX）。完整数据的扫描结果尚未在 GitHub Actions 通过仓库内文件重跑；CI 当前只验证 30 行 fixture。

### 本轮失败与修复/回退
- 失败：尝试通过 GitHub contents API 创建完整 CSV，连接返回 h2 protocol error；再尝试 Git Data blob API 仍出现相同连接层错误。
- 核验：回读目标路径为 404，确认失败操作未留下半成品文件。
- 回退：不重试大 payload、不伪造归档状态；改为提交小型测试 fixture + source metadata manifest，并把完整归档列为后续待办。

### 当前边界
- geo-ip-blocks Andorra JSON：已实际归档并有 SHA256 / Git blob / file-level manifest。
- as-metadata：许可证与完整 CSV 内容结构已审查；完整 CSV 未进入仓库，JSON 未读取成功；当前仅 source metadata + test fixture。
- 全量 country / ASN 文件仍未全部采集。


### CI 验收结果
- Run `52962795071` / Job `163979506779`：success，107/107 tests。
- country / registration-country / asn 三种 JSON parser 以及 30 行 as-metadata CSV fixture 均通过。
- GeoSite 5,636、GeoIP 33 条 metadata dry-run 成功；artifact ID `18328343050`。
- 该 CI 不会将 as-metadata 完整 CSV / JSON 变成已归档文件；两者仍为后续采集任务。


### 上游摘要与仓库归档状态澄清
- `as.csv` 完整上游内容的 SHA256 已写入 `manifests/file-level/geoip.ipverse.as-metadata.csv-source.json`，状态为 `verified`；`content_retention` 仍为 `metadata-only`。
- 因此可以用该 SHA256 校验后续下载的完整上游文件，但不得据此宣称本仓库已保存 6.3 MB 原始 CSV。


### as.csv SHA256 回归验证
- 上游完整 CSV SHA256：`76f3e3e551d6c13ac1589a760ad5ef3f9dfc7aa6e0f37bbcbf644f40be2e9b46`，size `6,297,901` bytes，Git blob `164eb1c7349810b46080f55fc61430fea50e278b`。
- SHA256 已写入 metadata-only manifest；Run `52963227412` / Job `163980939252` success，107/107 tests，file manifest schema 校验通过。
- 完整 CSV 原文仍未归档；SHA256 只作为固定上游文件的已验证校验值。
