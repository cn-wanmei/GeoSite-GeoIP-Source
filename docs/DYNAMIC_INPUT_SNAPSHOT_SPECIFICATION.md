# 动态上游输入快照规范

**状态：** M2 快照 Schema/Validator、M4 RIR version/header 本地解析器及边界校验、M3 BGPKIT Broker 响应离线解析器均已通过 CI（Source 当前 51 项测试）。尚未执行任何真实 Broker/RIR 网络查询，动态来源仍按许可证状态实施 metadata-only 门禁。  
**适用范围：** GeoIP 动态 BGP RIB、RIR delegated statistics、ASN 名称/国家元数据及其派生结果  
**目的：** 解决只固定生成器 commit、却没有固定动态输入版本，导致无法复现历史 IP 列表的问题。

## 1. 基本原则

1. `latest` 是发现入口，不是不可变数据身份。必须记录解析后实际下载的文件 URL、上游快照时间和内容摘要。
2. `captured_at` 表示本项目采集时间；`upstream_snapshot_at` 表示上游数据本身的时间，两者不得混用。
3. Git commit、Git blob SHA、MD5、SHA1、SHA256 各自独立记录，不得互相冒充。
4. 每个外部输入使用独立 `source_id`，聚合输出通过 `dependency_source_ids` 声明完整依赖闭包。
5. 动态输入必须与生成器 commit、配置文件 SHA、工具链版本和最终输出摘要绑定。
6. 未经许可证放行的输入保持 metadata-only；不得因生成器运行成功而自动允许下载、长期保留或公开分发。

## 2. 通用 Snapshot 记录

每次实际构建创建一个唯一 build snapshot，建议字段：

| 字段 | 含义 |
|---|---|
| `snapshot_id` | 对规范化输入身份清单计算的 SHA-256 |
| `build_id` | 本次构建唯一标识 |
| `captured_at` | 本项目采集时间，UTC RFC 3339 |
| `source_id` | 对应 source catalog 的稳定 ID |
| `source_kind` | bgp-rib / rir-delegated / asn-metadata |
| `discovery_url` | 查询 latest 或 broker 的发现入口 |
| `resolved_url` | 本次实际选中的文件 URL |
| `upstream_snapshot_at` | 上游文件对应的快照/序列时间 |
| `etag` / `last_modified` | HTTP 响应头，若上游提供 |
| `content_length` | 实际下载字节数；未下载时为 null |
| `sha256` | 实际文件内容 SHA-256；未下载时为 null |
| `sha256_status` | not-yet-collected / verified / not-applicable / prohibited-to-retain |
| `license_status_at_capture` | 采集时使用的许可证状态快照 |
| `collection_mode` | metadata-only / controlled-fetch / retained |
| `generator_commit` | 生成器仓库固定 commit |
| `config_sha256` | 本次运营商配置内容摘要 |
| `dependency_source_ids` | 本次输出依赖的 source_id 列表 |

## 3. BGP RIB 输入专属字段

每个 collector 必须独立记录，不得把多个 collector 合并为一个无来源的 RIB 输入：

- `collector_id`：例如 rrc00、rrc21、rrc12、route-views6。
- `collector_operator`：RIPE NCC RIS 或 University of Oregon RouteViews。
- `broker_name`、`broker_version`：当前通过 BGPKit Broker 发现 RIB。
- `broker_query_at`：执行 latest 查询的 UTC 时间。
- `broker_response_sha256`：broker 返回的元数据响应原始字节摘要（若响应可保存）。
- `rib_items`：每个 collector 独立的 RIB 时间、URL、rough_size/exact_size；不能把多个 collector 的不同时间压成单一时间值。
- `rib_type`：RIB/bview，不得将 UPDATE 文件误标为 RIB。
- `rib_timestamp`：实际 RIB dump 时间。
- `resolved_url`、`content_length`、`sha256`：最终下载文件的身份。

RIB 内容许可证仍为 review 时，不执行内容下载；可以先保存查询配置和上游条款证据，但不能虚构文件 SHA-256。

## 4. RIR delegated statistics 专属字段

每个 RIR 单独记录：

- `registry`：afrinic / apnic / arin / lacnic / ripencc。
- `serial`、`records`、`startdate`、`enddate`、`UTCoffset`：解析文件头获得。
- `status_counts`：按 allocated、assigned、available、reserved 等状态统计。
- `upstream_md5`：上游提供的 MD5（若存在）。
- `signature_url`、`signature_status`：若有 PGP 或其他签名。
- `resolved_url`：实际日期文件 URL；不能只保留 `delegated-*-latest`。
- `content_length`、`sha256`：受控采集后计算。

APNIC 的 RIR statistics exchange format 说明该类文件为每日资源分配/指派状态快照；serial/date 是输入身份的一部分。格式标准不能代替许可证审核。

## 5. ASN 名称/国家元数据专属字段

- `source_url`：当前 Potaroo autnums 页面或经批准的替代源。
- `captured_at`、`etag`、`last_modified`、`content_length`、`sha256`。
- `parsed_record_count`：成功解析的 ASN 记录数。
- `parser_version`：解析器代码 commit。
- `country_code_source`：国家代码字段来源说明。

Potaroo 的再分发许可尚未确认前，保持 metadata-only，不将其内容纳入公开数据库。

## 6. 生成器与输出绑定

每次构建记录：

- Source generator repository + immutable commit SHA。
- `operators.yaml` 内容 SHA-256。
- Rust compiler、Cargo.lock、bgpkit-broker、just、Ruby 等工具版本。
- 完整 classifier 参数、目标 ASN 集合摘要、RIB 输入列表。
- 每个输出文件的相对路径、大小、SHA-256、地址族、分类语义。
- `dependency_source_ids`：输出依赖的所有 RIB、RIR、ASN 输入 ID。
- 构建日志和测试结果链接。

`china-rir` 的依赖闭包必须包含 BGP RIB 输入与五个 RIR 输入；`china` 必须包含 BGP RIB 与 ASN metadata 输入。运营商集合也必须包含其 RIB 和 ASN metadata 依赖。

## 7. Snapshot ID 计算建议

对规范化 JSON 中排序后的输入 source_id、resolved_url、upstream_snapshot_at、content SHA-256、generator_commit 和 config_sha256 做 canonical JSON 序列化，再计算 SHA-256。不得把易变的下载顺序、运行时日志时间或无关展示字段混入身份摘要。

当输入内容 SHA-256 尚不可获得时，只能生成 provisional metadata snapshot，不得标记为 content-verified immutable snapshot。

## 8. 失败与安全门禁

- Broker 无法解析 collector 或无可用 RIB：本轮构建失败，不沿用未标注时间的旧文件。
- RIR latest 文件头 serial/date 不一致或 checksum/signature 验证失败：该 registry 输入失败，禁止 fallback。
- 任一输入缺失、摘要不匹配或生成器 commit 未固定：输出标记 incomplete，不允许发布。
- 依赖闭包中存在 review/restricted/blocked：输出继承最严格许可证状态。
- 数据授权未确认：不下载内容、不长期保留、不公开分发。
- 上游 latest URL 发生变化时，创建新 snapshot，不覆盖历史记录。

## 9. 实施阶段

1. **M1：** 建立 source-level dependency graph（已完成初版）。
2. **M2：** 通用 snapshot JSON Schema、source catalog 关联校验、许可证 metadata-only 门禁和确定性 snapshot_id validator 已实现并通过 CI（Run 52943968414）。
3. **M3：** 已实现保存响应 JSON 的离线解析器、per-collector RIB metadata、fixture 与 Schema，并通过 Run 52945841761；尚未执行真实 Broker metadata discovery。下一步先定义请求参数与原始响应留存规范；真实 metadata query 需在许可证及访问边界确认后另行启用，不下载 RIB。
4. **M4：** 五个 RIR 通用 version/header 本地解析器已实现并通过 CI（Run 52945555928，41 项测试）；支持 registry 匹配、serial/records 非负整数、真实日期与日期顺序、UTCoffset -12:00 至 +14:00 范围验证，并在 version line 后立即停止读取；尚未对五个实时上游执行网络采集。许可证通过后才考虑下载并校验内容。
5. **M5：** 实现 Potaroo ASN metadata parser；许可证通过后再下载。
6. **M6：** 将输入快照与生成输出 SHA-256、generator commit、CI run 绑定。
7. **M7：** Database 消费经过验证的 snapshot；Rules 只允许通过依赖闭包门禁的输出进入 Raw 分发。
