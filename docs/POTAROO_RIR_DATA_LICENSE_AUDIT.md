# Potaroo ASN 与五大 RIR delegated statistics 数据许可审查

- 审查日期：2026-12-31
- 覆盖 source_id：
  - `geoip.china-operator-ip.asn.potaroo`
  - `geoip.china-operator-ip.rir.afrinic`
  - `geoip.china-operator-ip.rir.apnic`
  - `geoip.china-operator-ip.rir.arin`
  - `geoip.china-operator-ip.rir.lacnic`
  - `geoip.china-operator-ip.rir.ripencc`
- 审查目标：确认公开访问、格式标准、临时处理、长期保留、衍生数据库和公开再分发之间的授权边界。
- 本文是工程合规审查记录，不构成法律意见。

## 1. 总结结论

**六个数据来源均未在本轮获得足以批准本项目长期保留或公开再分发的明确许可证证据。六项状态全部保持 `review`，collection_mode 保持 `metadata-only`。**

必须区分：

1. URL 可以匿名下载；
2. 数据格式和字段定义公开；
3. 数据面向研究或互联网社区公开；
4. 允许复制、长期保存、重新打包、制作衍生数据库并向公众再分发。

前三项不能自动推出第四项。NRO/APNIC 格式标准规定每日生成、字段结构、公开可访问和验证方式，但未在本轮查到对本项目这种历史快照归档与下游分发场景的统一、明确授权。

本轮没有改变任何来源的 `license_status`，没有开启长期 retain 或 public distribution，也没有把此前一次性授权的临时验证解释为持续授权。

## 2. 六个来源逐项审查

| 来源 | 官方可访问/内容证据 | 本轮许可证据 | 决定 |
|---|---|---|---|
| Potaroo autnums | 公共 HTML，包含 ASN、组织描述及尾部代码 | 未找到针对该数据文件的明确许可证/再分发条款；站点其他文档版权声明不能直接等同于 autnums 数据许可 | review |
| AFRINIC delegated-extended | 官方说明每日生成 extended statistics，含 available/reserved/allocated/assigned 状态 | 页面说明内容和下载位置，未给出可明确覆盖历史归档/衍生再分发的许可证 | review |
| APNIC delegated-extended | RIR exchange format 规定每日文件、公开可访问、字段及校验 | 格式规范不是开放数据许可证；未确认对第三方长期保留和再分发的授权 | review |
| ARIN delegated-extended | 官方说明按 NRO 标准发布每日 IPv4/IPv6/ASN 统计文件 | 统计页说明数据和下载方式，未找到该文件集明确再分发许可 | review |
| LACNIC delegated-extended | 官方目录 README 说明每日资源分配/指派摘要，列出 IPv4/IPv6/ASN | README 与格式文件未声明本项目所需的明确再分发许可证 | review |
| RIPE NCC delegated-extended | 官方统计文件每日发布，属于 RIR delegated statistics | RIPE Database T&C 对 RIPE Database 数据有再打包/下载/编译/再分发限制；但该条款是否适用于独立的 delegated-extended 文件，不能未经确认直接套用 | review |

### 2.1 Potaroo ASN 名称表

数据 URL：
`https://bgp.potaroo.net/cidr/autnums.html`

- 页面公开 ASN、AS name/description 和两字母/特殊后缀。
- APNIC 文章说明 Geoff Huston 长期维护 CIDR Report；Potaroo 的 papers 页面对其列出的文章声明 Geoff Huston copyright。
- 本轮未找到 `autnums.html` 本身的许可声明、数据集许可证或再分发条款。文章版权页不能证明该 HTML 数据表受相同许可，也不能证明它可自由再分发。
- Potaroo description 中的后缀不得被项目当作实时路由地理位置；本项目关联验证只使用 ASN 作为 join key，原始描述仅作为名称 metadata。
- 决定：保持 review。下一步需取得站点维护者/权利方的书面许可解释，或找到具有明确许可的替代 ASN name source。

### 2.2 AFRINIC

官方资料：
- `https://www.afrinic.net/ip-resources-management`
- `https://ftp.afrinic.net/stats/afrinic/`

- AFRINIC 说明 extended statistics 每日发布，展示其管理资源的 available、reserved、allocated/assigned 状态；普通 delegated 文件只展示 allocated/assigned。
- 公开发布和下载入口是可验证事实，但该页面没有给出允许第三方长期复制、归档或公开再分发的完整授权条款。
- 本轮真实验证曾因 runner 与 AFRINIC 主站 TLS handshake timeout 使用 APNIC mirror。镜像可用性不改变数据权利归属；canonical source 仍是 AFRINIC，actual download URL 必须独立记录。
- 决定：保持 review；mirror 不得被登记为新的数据权利方。

### 2.3 APNIC

官方资料：
- `https://www.apnic.net/about-apnic/corporate-documents/documents/resource-guidelines/rir-statistics-exchange-format/`
- `https://ftp.apnic.net/stats/apnic/`

- 标准规定文件每日生成、latest 文件名、公开可访问、文件格式、summary、MD5 和可选数字签名。
- 标准说明 `cc` 指资源被分配/指派时组织的法定所在地，不表示 IP 当前实际使用地，不能可靠用于 IP 地理定位。
- 标准列举了非 ISO 3166 代码变体（如 AP、EU、UK）；实现应保留原始代码，不应将所有两位代码自动解释为 ISO 国家。
- 标准的 Data retention 部分说明 RIR 没有义务在新文件发布后继续保留旧文件。这意味着上游不承诺历史快照可用，不代表下游自动取得长期保存许可。
- 标准规定 world-readable/publicly visible，但没有因此明确授予第三方公开再分发权。
- 决定：保持 review；国家代码只能作为登记主体法定所在地 provenance，不得解释为当前路由地理位置。

### 2.4 ARIN

官方资料：
- `https://www.arin.net/reference/research/statistics/nro_stats/`
- `https://ftp.arin.net/pub/stats/arin/`

- ARIN 官方说明 extended delegation statistics 采用 NRO 标准格式，文件每日更新，包含 IPv4、IPv6 和 ASN 分配/指派统计。
- 本轮未找到专门覆盖 delegated-extended 数据文件的明确开放许可证。
- ARIN Routing Registry AUP 对 routing registry data 的限制，以及 Bulk Whois 的 AUP，属于不同数据服务；不得把它们直接套用为 delegated-extended 文件的许可，也不得把它们当成 delegated-extended 获得许可的证明。
- 决定：保持 review；如需商业或公开再分发，必须针对 delegated statistics 单独取得明确条款。

### 2.5 LACNIC

官方资料：
- `https://ftp.lacnic.net/pub/stats/lacnic/README`
- `https://ftp.lacnic.net/pub/stats/lacnic/RIR-Statistics-Exchange-Format.txt`
- `https://ftp.lacnic.net/pub/stats/lacnic/`

- 官方 README 说明目录包含每日分配/指派摘要，资源类型包括 IPv4、IPv6 和 ASN。
- 官方目录提供 daily 文件、MD5 和签名文件；这些是发布与完整性证据。
- README 与格式文件没有给出足以确认第三方长期保存和再分发权的许可条款。
- 决定：保持 review；不得把目录公开或可下载解释为可再分发。

### 2.6 RIPE NCC

官方资料：
- `https://www.nro.net/about/rirs/statistics/`
- `https://ftp.ripe.net/pub/stats/ripencc/`
- `https://www.ripe.net/manage-ips-and-asns/db/support/documentation/terms/`

- NRO 页面将 delegated-extended 描述为每日更新、包含 IPv4、IPv6、ASN 的全球资源统计报告。
- RIPE Database Terms 规定用户不得对 RIPE Database 或其数据进行实质性重新打包、下载、编译、再分发或再利用，除非仅涉及非实质部分或获得 RIPE NCC 许可。
- 该 Terms 明确针对 RIPE Database。delegated-ripencc-extended 是 RIR/NRO 统计交换文件，数据产品和发布目的不同；本轮没有证据足以断言 Database Terms 必然适用于它，也没有证据足以断言它完全豁免。
- 决定：保持 review；需向 RIPE NCC 确认 delegated statistics 文件的独立使用和再分发条款，不得用 Database Terms 替代该确认。

## 3. 数据语义与许可之外的使用限制

### 3.1 RIR country code

APNIC 格式标准明确指出，`cc` 表示资源最初分配/指派给的组织法定所在地，不等于 IP 当前实际使用地。因此：
- 字段名建议为 `rir_registered_country_code` 或等价语义，不命名为 `geo_country`。
- `CN` 只表示 RIR 记录中的组织法定所在地代码，不代表前缀当前在中国境内使用。
- 空 country_code 保留为 null；不从 Potaroo 描述、ASN 名称或 BGP 观测结果自动补国家。
- AP/EU/UK 等特殊值保留原始代码并在标准化层显式分类，不应静默映射为 ISO 国家。

### 3.2 Potaroo country suffix

- Potaroo 的描述后缀是名称表中的文本 metadata。
- 不将其当作注册机构的权威国家字段，不用于覆盖 RIR 记录。
- 本次 live join 不依赖 Potaroo 后缀进行 country attribution。

### 3.3 历史快照

- RIR 标准不要求各 RIR 保留所有旧文件。
- 项目自己的 immutable snapshot archive 是独立的复制/保留行为，必须单独取得授权依据。
- 临时处理授权仅覆盖获批的那次 workflow 验证，不自动覆盖定时采集、长期保留、对外镜像或分发。

## 4. 当前仓库门禁

六个来源均保持：
- `license_status=review`
- `collection_mode=metadata-only`
- 不允许将原始数据写入公开仓库
- 不允许将逐 ASN 名称/国家关联明细公开
- 不允许将这些来源作为无条件 approved 输入传入 Database / Rules
- 允许保存本次已核验的公开来源 URL、格式/更新时间说明、文件摘要与聚合验证统计；这些元数据本身也不得被误解为数据许可批准

## 5. 下一步待办

1. 对 Potaroo 维护者确认 autnums 表的版权/许可、复制和再分发权。
2. 分别向 AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 确认 delegated-extended 文件可否用于第三方数据库、长期历史快照、衍生作品和公开再分发。
3. 对商业用途、非商业用途、镜像、缓存、历史归档、衍生数据分别提问，避免只问笼统的“是否开放”。
4. 将书面答复或官方条款 URL、版本/日期、适用数据产品、允许行为和限制逐项写入 source catalog。
5. 只有获得明确依据后，才将状态调整为 approved 或 approved-with-obligations；否则保持 review。
6. 许可审查完成前不启动这些来源的常规永久采集和公开分发。

## 6. 官方证据链接

- NRO RIR Statistics：`https://www.nro.net/about/rirs/statistics/`
- APNIC RIR Statistics Exchange Format：`https://www.apnic.net/about-apnic/corporate-documents/documents/resource-guidelines/rir-statistics-exchange-format/`
- AFRINIC IP Resources Management：`https://www.afrinic.net/ip-resources-management`
- ARIN Extended Delegation Statistics：`https://www.arin.net/reference/research/statistics/nro_stats/`
- LACNIC stats README：`https://ftp.lacnic.net/pub/stats/lacnic/README`
- LACNIC format file：`https://ftp.lacnic.net/pub/stats/lacnic/RIR-Statistics-Exchange-Format.txt`
- RIPE Database Terms：`https://www.ripe.net/manage-ips-and-asns/db/support/documentation/terms/`
- Potaroo autnums：`https://bgp.potaroo.net/cidr/autnums.html`
- Potaroo papers copyright notice：`https://www.potaroo.net/papers.html`
- APNIC article on CIDR Report：`https://blog.apnic.net/2026/03/24/the-why-and-what-of-the-cidr-report/`


## 7. 2026-12-31：六个数据产品首轮许可询证已发送

### 7.1 发送结果
已根据项目负责人明确授权，分别向六个来源的官方联系渠道发送独立邮件。邮件服务对六封邮件均返回成功结果：
- Potaroo autnums.html → `gih@apnic.net`，Gmail message ID `1a2cbd9c7777860c`。
- AFRINIC delegated-extended → `membership@afrinic.net`，Gmail message ID `1a2cbd9cd7350cee`。
- APNIC delegated-extended → `info@apnic.net`，Gmail message ID `1a2cbd9d4422f76e`。
- ARIN delegated-extended → `info@arin.net`，Gmail message ID `1a2cbd9da97b38fe`。
- LACNIC delegated-extended → `sugerencias@lacnic.net`，Gmail message ID `1a2cbd9e2370049c`。
- RIPE NCC delegated-extended → `ncc@ripe.net`，Gmail message ID `1a2cbd9ebc35574d`。

逐源收件渠道依据、邮件主题、message ID 和询证问题范围详见 `docs/LICENSE_INQUIRY_REGISTER.md`。RIPE NCC 的 ncc@ripe.net 是其公开联系/法律隐私页面列出的联系地址，邮件已请求转交负责 delegated statistics 的团队。Potaroo 邮件使用 APNIC 公开资料中列出的 Geoff Huston 联系地址；收件方是否为 autnums 数据的最终权利方，仍待对方确认。

发送后已逐封回读 Gmail 邮件元数据：六封邮件均带 `SENT` 标签，发件地址均为 `admin@cnli.top`；UTC 时间依次为 11:26:16、11:26:18、11:26:20、11:26:22、11:26:24、11:26:26（2026-12-31）。这确认邮件已进入发件箱，不等于收件服务器投递或收件人已读。

### 7.2 邮件内容范围
六封邮件分别针对一个数据产品，询问自动化批量下载、临时缓存与历史快照、结构化解析、跨来源衍生数据库、公开再分发、商业用途、署名与下游许可、删除/保留义务，以及是否需要协议、账号或费用。邮件明确说明公开可访问不等于再分发许可，并声明本项目在收到明确答复前保持 metadata-only / review；本次询证不构成接受付费服务或额外合同义务。

### 7.3 执行错误与处理
- 邮件账户身份读取接口首次调用返回内部错误；该读取步骤未发送邮件，后续逐封发送接口均返回成功 message ID。
- 首次创建询证登记文档的本地执行脚本因模板字符串中的反引号未转义而发生语法错误；该次错误发生在 GitHub 写入调用之前，没有产生仓库变更。随后改用普通字符串构造内容，重新执行创建成功，登记文档提交为 `c562b16ef53671647bbe7e83822ceeb4542c44a2`。
- 上述错误均未导致重复发送或半写入；六封邮件各仅获得一条成功发送回执。

### 7.4 当前许可状态与边界
- 六个来源仍全部为 `license_status=review`、`collection_mode=metadata-only`。
- 本次仅发送询证，不代表已获许可，不启动常规自动下载、历史归档、公开镜像、逐 ASN 明细发布或商业分发。
- 邮件发送工具没有返回 RFC3339 发送时间字段，因此登记仅记录发送日期，不推测精确时间。
- 本次为文档和邮件操作，没有修改采集器、解析器、Schema 或 workflow；本轮没有触发 CI。不得把此前 CI 成功误记为本轮 CI 验证。

### 7.5 后续安排
1. 监控六个邮件线程的退信、自动回复、转介与正式答复。
2. 将每个答复按数据产品独立归档，记录答复人、时间、适用条款和行为许可矩阵。
3. 若退信或被转介，使用对应机构官方联系表单/法律或数据团队渠道继续询证，并记录失败原因和替代路径。
4. 仅在书面条款明确覆盖相应行为后，逐项调整 fetch / temporary process / retain / derive / public distribution / commercial use 门禁。
5. 在答复明确之前保持六个来源 review / metadata-only。
