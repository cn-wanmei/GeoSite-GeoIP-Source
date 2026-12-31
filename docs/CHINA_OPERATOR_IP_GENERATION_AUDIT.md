# China Operator IP 生成链路审计

**审计日期：** 2026-12-31  
**上游仓库：** https://github.com/gaoyifan/china-operator-ip  
**默认分支：** `master`  
**本轮核验 master HEAD：** `0b3040f232618790058cfe2df3094768cd8d2dbe`  
**结果分支：** `ip-lists`  
**结果分支固定快照：** `84ecef74760e3fb28e4a55a54847b0469c161b68`

## 1. 审计结论

China Operator IP 的完整生成程序不在 `ip-lists` 结果分支，而在默认分支 `master`。本次已从 README、`docs/algorithm.md`、`justfile`、`operators.yaml`、Rust 源码目录及 `.github/workflows/build.yml` 还原主要构建链路。

结果由动态 BGP RIB、ASN 名称/国家表、五个 RIR delegated statistics 和运营商配置共同生成。结果分支本身没有足够信息重建某次生成实际使用的全部输入版本，因此不能只用结果 commit 作为完整 provenance。

## 2. 代码与配置清单

| 路径 | 作用 |
|---|---|
| `src/main.rs` | CLI 参数、分类器入口、输出 |
| `src/classifier.rs` | MRT/RIB 解析、ANNOUNCE 记录和路径归属 |
| `src/asn.rs` | ASN、AS_PATH 与国家/上游分类逻辑 |
| `src/ip.rs` | IPv4/IPv6 前缀区间、最长前缀匹配和 fallback 差集 |
| `src/cache.rs` | 分类结果缓存 |
| `operators.yaml` | 运营商匹配、排除 ASN、可信 transit 与 fallback 配置 |
| `justfile` | 下载输入、生成列表、统计和发布 |
| `docs/algorithm.md` | 分类算法说明 |
| `.github/workflows/build.yml` | 自动构建与 ip-lists 更新流程 |

## 3. 输入数据依赖

### 3.1 BGP RIB

由 `bgpkit-broker latest` 分别查询以下 collector 的最新 RIB：

- `rrc00`
- `rrc21`
- `rrc12`
- `route-views6`

Broker 返回最新 RIB URL，脚本使用 aria2 下载到 `rib-*` 文件，再由 Rust 分类器解析。具体每次构建使用的 URL 和文件内容会随时间变化；固定 master commit 并不能固定动态 RIB 内容。

### 3.2 ASN 名称和国家

脚本下载：

`https://bgp.potaroo.net/cidr/autnums.html`

提取 ASN、名称和国家代码，生成 `asnames.txt`。该表参与运营商名称 pattern 匹配，也用于判断 AS_PATH 中 ASN 的国家属性。

### 3.3 RIR 注册分配数据

从五个 RIR 下载最新 extended delegated statistics：

- AFRINIC：`https://ftp.afrinic.net/pub/stats/afrinic/delegated-afrinic-extended-latest`
- APNIC：`https://ftp.apnic.net/stats/apnic/delegated-apnic-extended-latest`
- ARIN：`https://ftp.arin.net/pub/stats/arin/delegated-arin-extended-latest`
- LACNIC：`https://ftp.lacnic.net/pub/stats/lacnic/delegated-lacnic-extended-latest`
- RIPE NCC：`https://ftp.ripe.net/ripe/stats/delegated-ripencc-extended-latest`

脚本筛选 country=CN 且 status 为 allocated/assigned 的 IPv4/IPv6 记录，转换为 CIDR。

## 4. 核心生成逻辑

### 4.1 China BGP 集合

`china` 使用 origin-only 分类。程序从 origin ASN 一侧检查 AS_PATH 的连续 CN 后缀；至少一条路径满足可信国内 transit 策略才保留该 origin 的前缀。检查遇到第一个非 CN 或国家未知 ASN 时停止，避免跨过境外 transit 将地址误判为国内。

配置排除 AS142111、AS45102。

### 4.2 China RIR fallback 集合

`china-rir` 不是单纯的 RIR 注册集合，而是在 BGP 结果上补入未被所有输入 RIB 观测到的中国注册前缀：

`result = classified ∪ (registered − announced)`

只要地址空间在任意 RIB 中出现公告，RIR fallback 就不覆盖该部分。输出同时包含 BGP 分类与 RIR 注册兜底两种语义，Database 中必须分字段保留，不能将其描述为纯 RIR 口径。

### 4.3 运营商集合

运营商 ASN 候选通过 `operators.yaml` 中的国家代码、名称 pattern、排除 ASN 规则筛选。非 origin-only 模式根据 prefix/origin 的最长共同 AS_PATH 后缀分配共享上游归属，并在已知运营商 ASN 边界处停止。

同一前缀可能有多个 origin，因此运营商列表不保证严格互斥。README 将 `drpeng`、`googlecn` 标记为试验阶段；其中 googlecn 使用 AS24424 规则。

## 5. 自动构建与发布

Workflow 触发条件包括：

- master 分支 push / pull_request；
- 每日 UTC 02:45 定时构建；
- 手动 workflow_dispatch，可选择是否更新 ip-lists。

构建执行 Rust 测试、Ruby 配置测试、最新输入下载、列表生成和 guard 检查。定时构建或手动选择更新时才会 checkout `ip-lists` 并将生成文件推送到该分支。

## 6. Provenance 缺口

现有 ip-lists 输出 commit 未绑定以下逐次输入快照：

- 各 collector 的实际 RIB URL、采集时间、字节数和 SHA-256；
- 五个 RIR delegated 文件的下载时间、版本/更新时间、字节数和 SHA-256；
- Potaroo autnums 页面快照及 SHA-256；
- 本轮 `operators.yaml`、生成器 commit 与输入快照的组合身份。

因此 Source 项目必须自行建立构建输入 Manifest，不能只保存最终 `china46.txt` 等结果文件的 SHA-256。

## 7. 许可证状态

上游仓库 MIT LICENSE 可用于评估代码，但不能自动覆盖外部 BGP RIB、RIR statistics、ASN metadata 和衍生数据的再分发权利。本轮没有完成四类输入的条款审查，所有 China Operator IP 数据 Manifest 继续标记 review，禁止自动 fetch、retain 和 public distribution。

## 8. 后续工作

1. 分别查阅 BGPKit Broker、RIPE RIS、RouteViews 及相关 collector 的数据使用条款。
2. 核验五个 RIR delegated statistics 的官方再利用条款。
3. 核验 Potaroo autnums 数据的许可/使用条件。
4. 设计可复现的输入快照 Manifest，记录动态输入 URL、captured_at、响应头、SHA-256、字节数及生成器 commit。
5. 继续为每个 China Operator 输出文件建立独立 source_id 和 file-level Manifest；许可未放行前不下载内容。


## 9. 外部数据使用条款首轮审查（2026-12-31）

本节区分“数据可公开访问”“数据格式公开”和“允许再分发/制作衍生数据库”三个不同概念。公开下载不自动等于开放许可证。

### 9.1 RIPE RIS（对应 rrc00、rrc21、rrc12）

- 上游说明 RIS 通过全球 Remote Route Collectors 收集 BGP 路由数据，并公开 RIS MRT 文件归档。
- RIPE NCC 对商业使用另有明确条件：若基于 RIS 数据向第三方提供付费服务、产品、报告或其他衍生物，或将 RIS 数据与其他来源组合包装为商业产品，需遵守其商业使用条件，包括 RIPE NCC 标识、指向 RIPE RIS 的链接及指定说明文字；许可可撤销。
- RIPE Database Terms 另对 RIPE Database 数据的重新打包、下载、编译、再分发和再利用设有限制。该条款针对 RIPE Database 数据，不应未经分析就直接套用到 RIS MRT 数据；两者必须分开建模。
- 当前结论：RIPE RIS 原始 MRT 对本项目的免费公开分发授权边界仍需核对适用的服务条款及具体使用场景。未完成前保持 review。

官方证据：
- https://www.ripe.net/analyse/internet-measurements/routing-information-service-ris/
- https://www.ripe.net/analyse/internet-measurements/routing-information-service-ris/commercial-use/
- https://www.ripe.net/manage-ips-and-asns/db/support/documentation/terms/

### 9.2 RouteViews（对应 route-views6）

- RouteViews 提供公开 BGP RIB/UPDATE archive；官方材料对将 RouteViews 数据用于产品或服务的使用者提出来源致谢要求。
- 本轮未找到足以确认所有非商业/商业再分发场景的完整通用数据许可证文本。来源致谢要求不能替代再分发授权判断。
- 当前结论：记录 RouteViews 为独立 BGP 输入源，保存 collector、实际 RIB URL、时间和摘要；公开衍生数据前需进一步确认许可范围。保持 review。

官方证据：
- https://archive.routeviews.org/
- https://api.routeviews.org/
- https://assets.routeviews.org/presos/RV-AfPIF2025.pdf

### 9.3 五个 RIR delegated statistics

- APNIC 发布的 RIR Statistics Exchange Format 规定统计文件按日生成，描述当前分配/指派状态快照，并规定文件命名、字段、校验和与交换方式；该规范本身是数据格式/交换规范，不等同于对下游再分发权利的完整授权。
- AFRINIC 官方说明 extended statistics 每日发布，覆盖其管理的资源状态；delegated statistics 仅显示 allocated/assigned 资源。
- 本轮未取得五个 RIR 对应数据文件的统一开放数据许可证证据，不能把 APNIC 格式规范推断为五个 RIR 的统一许可。
- 当前结论：五个 RIR 分别登记为独立输入，逐个保留官方来源、更新时间、文件头 serial/date、MD5/签名、内容 SHA-256 和实际采集时间；许可状态继续 review。

官方证据：
- https://www.apnic.net/about-apnic/corporate-documents/documents/resource-guidelines/rir-statistics-exchange-format/
- https://www.afrinic.net/ip-resources-management
- https://www.arin.net/reference/research/statistics/nro_stats/

### 9.4 Potaroo autnums

- 上游生成脚本下载 `https://bgp.potaroo.net/cidr/autnums.html`，提取 ASN 名称和国家代码。
- 本轮定位到 CIDR Report 页面，但未找到明确的数据许可证或再分发条款。不能将网页可访问或 ASN 信息公开视为自动开放授权。
- 当前结论：Potaroo ASN 名称/国家表单独登记为 review；优先寻找其原始权威来源或获得可明确再利用的替代 ASN metadata 源。

官方入口：
- https://bgp.potaroo.net/cidr/

### 9.5 许可证门禁决定

- 本轮仅完成条款定位与风险分类，不代表任何输入已获项目再分发批准。
- 上游仓库 MIT 仅作为代码许可证证据；不覆盖上述外部数据。
- 对每个输出文件执行依赖闭包检查：若其生成依赖任何 review/restricted 输入，则不得进入 public distribution。
- 在许可证状态有证据地变更前，China Operator IP 的三个现有 file-level Manifest 继续保持 review，所有自动 fetch/retain/public distribution 继续关闭。


### 9.6 RIR 国家代码的语义限制
APNIC 的 RIR statistics exchange format 明确：记录中的 `cc` 是资源最初分配/指派给的组织所在国家代码，并不构成该地址空间当前实际使用地的权威声明。因此 `china-rir` 只能描述为“登记国家代码为 CN 的 RIR 前缀兜底”，不能把它直接解释成“当前位于中国境内的全部 IP”。该语义限制必须传递到 Database 分类字段和 Rules 文档。
