# RIR delegated ASN 分配与国家归属关联模型

## 目标

把 Potaroo 提供的 ASN 名称/组织描述，与 RIR delegated-extended 文件中的 ASN 分配范围建立独立关联。国家/地区字段只取自 RIR 明确的 ASN 分配记录，不从 Potaroo 描述尾缀推断。

## RIR delegated-extended ASN 记录

标准记录采用 pipe 分隔字段：
`registry|cc|type|start|value|date|status`。

当 `type=asn` 时：
- `start` 是 ASN 范围起点；
- `value` 是范围内 ASN 数量，不是结束 ASN；
- 结束值按 `start + value - 1` 计算；
- `cc` 是该 RIR delegated 记录明确提供的国家/地区代码；
- `status` 必须保留，不能把 reserved/available 当作已分配归属。

## 本仓库实现

新增 `tools/parse_rir_asn_allocations.py`：
- 复用本地 RIR header parser 校验版本、registry、serial、日期和 UTCoffset。
- 只解析 type=asn 的行；其他资源类型计数后忽略。
- 校验 registry 一致、country code 两字母大写、ASN 起点/数量/结束值在 32-bit public ASN 范围内、日期格式和状态字段。
- 不展开 ASN range，保存起点/结束点/数量，避免不必要的巨大列表。
- `match_asn_to_rir_allocations` 仅将 allocated/assigned 状态用于国家关联；reserved/available 不作为国家归属。
- 多个 RIR 数据集对同一 ASN 指向不同国家时，返回 conflict，不擅自选边。
- 无匹配返回 not-found；单一国家返回 matched。
- 结果始终保留 registry、country_code、status、allocation range、date 等 provenance。

## 测试与边界

- Fixture `tests/fixtures/rir_asn_allocations_sample.txt` 为合成测试数据，不是任何 RIR 的真实快照。
- 本轮不下载真实 delegated 文件，不创建生产映射，不改变 source catalog 的 review / metadata-only 状态。
- Potaroo 描述中出现的 US/GB/EU 等后缀不会覆盖 RIR 国家字段；如两者不一致，后续质量报告应并列展示来源与冲突，不做静默修正。

## 后续

1. 增加对五大 RIR 各自真实文件样本的兼容性验证（只在合法授权范围内使用）。
2. 为不同 RIR 的 ASN allocation 建立 file-level provenance Manifest。
3. 建立 Potaroo ASN 名称与 RIR ASN 范围的 join report，保留 matched/conflict/not-found。
4. 继续许可证审查，未批准前保持 metadata-only。


## 真实数据兼容性补充（2026-12-31）

- RIR 文件中的 summary 行形如 `registry|*|type|*|count|summary`；解析器跳过 summary 行，并分别校验 ASN summary 数量与 version header 的 records 总数。
- ASN 范围允许起点为 0，以保留 RIR 的保留编号范围；Potaroo 的实际 ASN 仍只匹配 1..4294967295。
- RIR header 日期字段允许 `00000000` 作为未知日期哨兵，不把它解释为真实日历日期。
- AFRINIC ASN 状态存在 `assigned-anycast`；匹配器对状态做大小写归一化，将 `allocated`、`assigned`、`assigned-anycast` 作为已分配/指派状态。诸如 `reserved`、`available`、`policy-reserved` 不参与国家归属。
- 同一 RIR 文件内部 ASN allocation range 重叠会失败；跨 RIR 重叠保留为多 registry 命中统计，若 country_code 不同则标记 conflict。
- 真实采集入口以官方端点优先；AFRINIC 官方 HTTPS 主机在 GitHub runner 上出现 TLS 握手问题，已加入 APNIC 的 AFRINIC 镜像作为显式 fallback，并记录 canonical_url、实际下载 URL、fallback_used、SHA256 和字节数。ARIN/LACNIC 同样配置 APNIC mirror fallback。
- 当前 live workflow 仅输出来源元数据、文件摘要、记录数量和聚合匹配统计；不上传原始文件、逐 ASN 关联明细或 artifact。原始文件仅位于 runner TemporaryDirectory，流程退出后清理。
- Potaroo 与 RIR 的再分发许可仍未批准；该实时验证不改变 source catalog 的 review / metadata-only 状态。


### AFRINIC 真实 header 与 available 记录兼容性
- 真实 AFRINIC 文件的 UTCoffset 字段观测值为 `00000`。解析器将其规范化为 `0`，同时在 metadata 中保留 `utc_offset_raw=00000`，不丢失原始 header 证据。
- RIR 格式规范允许 available 记录的 cc 为 `ZZ` 或空值；因此非归属状态记录的 country_code 可为 null。allocated / assigned / assigned-anycast 仍必须提供有效的两位大写 country code。
- Schema 同步允许 ASN allocation 的 country_code 为 string 或 null；null 仅用于没有归属国家语义的记录，不参与 matched/conflict 计算。


- RIR ASN allocation 的 date 字段允许空字符串或 `00000000` 表示未知日期；解析结果统一为 null。真实日期仍必须通过 YYYYMMDD 日历校验。
- AFRINIC 的 UTCoffset 原始值 `00000` 规范化为 `0`，同时保留 `utc_offset_raw`；其他有效偏移仍按 signed HHMM 范围校验。


- 不同 RIR 的 version line 已观测到 `2` 与 `2.3` 两种格式版本号；解析器接受这两个已知版本，并将原始版本字符串保存在 header metadata 中。未识别版本仍拒绝解析。


- RIR header 的 startdate/enddate 在真实数据中也可能为空；空值与 `00000000` 均表示未知日期，header metadata 中空值规范化为 null，`00000000` 保留原始哨兵字符串。


- 真实 APNIC 文件中观测到个别 `allocated/assigned` ASN 记录的 country code 为空（与 NRO 规范中的常规两位代码不同）。解析器保留 country_code=null，不推断国家；关联仍可判定 ASN allocation 命中，但聚合报告单独统计 `country_attribution_unavailable_match_count` 与 `rir_attributing_records_without_country_count`。country_code=null 不参与国家冲突判定。


## 五大 RIR 真实数据关联验证完成（2026-12-31）

- Run `52953219870` success；AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 五份真实 delegated-extended 输入均完成解析。
- 五大 RIR 共解析 118,112 条 ASN allocation records；Potaroo 输入为 123,827 个 unique ASN。
- 聚合 join：matched 123,813、not-found 14（14 条均只命中非归属状态）、conflict 0；国家归属未知匹配 1。
- 原始文件在 GitHub runner TemporaryDirectory 中处理后清理；没有 artifact、逐 ASN 关联表或原始数据留存。
- 完整快照 SHA256 和统计报告见 `docs/POTAROO_RIR_LIVE_VALIDATION_2026-12-31.md`。


## RIR country_code 的语义边界（2026-12-31 许可证审查补充）

- APNIC RIR Statistics Exchange Format 明确说明，`cc` 表示资源分配/指派给的组织法定所在地，不是 IP 地址当前实际使用地，也不能可靠地单独用于 IP 地理定位。
- 因此本项目中的 RIR 国家字段应解释为 `rir_registered_country_code`（注册/登记归属代码），不得在 Database/Rules 中直接命名为 `geo_country` 或宣称为用户流量的物理地理位置。
- APNIC 格式文件列出 AP、EU、UK 等两位特殊代码变体；解析器保留原始两位代码，不将其自动转换为 ISO 3166 国家。
- 空 country_code 继续保留 null；不从 Potaroo ASN description、ASN 名称、BGP 路由或其他来源静默补齐。
- RIR 格式标准公开和文件 world-readable 不等于授予第三方历史保留、衍生数据库和公开再分发权。六个来源许可状态保持 review / metadata-only。
