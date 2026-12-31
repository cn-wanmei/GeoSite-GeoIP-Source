# BGPKIT Broker 响应格式审计与离线解析器

## 审计基线

- 上游仓库：`bgpkit/bgpkit-broker`
- 默认分支：`main`
- 本轮核验 commit：`c979db24e34ef545b9709e10f7aa0e672a738663`（2026-12-06）
- 仓库 LICENSE：MIT（仅表示 Broker 软件代码许可，不代表 RIPE RIS / RouteViews MRT 数据获得相同再分发许可）。
- 官方 API 文档：<https://api.bgpkit.com/docs>
- SDK 默认 API：`https://api.bgpkit.com/v3/broker`
- 主要 SDK 结构：`src/item.rs` 的 BrokerItem；`src/query.rs` 的 BrokerQueryResult / CollectorLatestResult。
- Source 侧审计依据：上游 `README.md`、`src/item.rs`、`src/query.rs`、`src/lib.rs`。

## 已确认的响应结构

Broker 查询响应包含分页元数据及 `data` 数组；常见字段包括 `total`、`count`、`page`、`page_size`、`error`、`data`。单条 BrokerItem 包含：

- `ts_start`、`ts_end`：文件覆盖时间，SDK 使用 ISO 时间序列化。
- `collector_id`：collector 标识，如 rrc00、route-views2。
- `data_type`：`rib` 或 `updates`，必须区分，不能把 UPDATE 误当 RIB。
- `url`：上游 MRT 文件 URL。
- `rough_size`、`exact_size`：文件大小元数据。
- `count`：当前响应页条目数；`total` 是匹配总数，分页时不能要求 total 等于 data 长度。

## 本仓库解析器行为

新增 `tools/parse_bgpkit_broker_response.py`，只读取用户/CI 已保存的 JSON 响应文件，不发起网络请求、不下载 MRT 文件。

解析器：
1. 校验 UTF-8 JSON、顶层 object、error、data 数组和 count/data 数量一致性。
2. 精确筛选调用方指定的 collector_id，仅接受 data_type=rib。
3. 校验时间戳必须带时区，且 ts_end 不早于 ts_start。
4. 校验 URL 为无凭据的绝对 HTTP(S) URL。
5. 校验 rough_size/exact_size 为非负整数。
6. 每个 collector 选择响应中时间最新的 RIB，缺少任何指定 collector 时整体失败，不静默忽略。
7. 对输入 JSON 原始字节计算 broker_response_sha256；输出 per-collector rib_items，保留 collector_id、RIB 时间、URL 和大小。
8. 输出 broker_query_at 必须由调用方明确提供，不由解析器伪造当前时间。

Schema 新增 `metadata.rib_items` 数组，用于保留每个 collector 独立的 RIB 时间与 URL；顶层 `rib_timestamp` 仅作为选中条目中最新时间的汇总字段。

## 许可与采集边界

- `geoip.china-operator-ip.bgp.ripe-ris` 与 `geoip.china-operator-ip.bgp.routeviews` 当前均为 `license_status=review`、`collection_mode=metadata-only`。
- Broker API/SDK 的 MIT 许可证不覆盖 RIS/RouteViews 的原始 MRT 内容或其再分发条件。
- 本轮没有调用 Broker API、没有获取真实 latest/search 响应、没有下载或保留任何 MRT 文件。
- `tests/fixtures/bgpkit_broker_search_sample.json` 是结构测试 fixture，不是上游真实快照，不能用于创建生产 Snapshot Manifest 或宣称真实 collector 有该时刻 RIB。

## 后续

1. 对照官方 API 文档进一步核对分页、错误响应和字段演进。
2. 在数据授权与访问边界明确后，才考虑启用受控 metadata query；即使只查询元数据，也必须记录真实响应原始字节、请求参数、响应时间和 broker 版本。
3. 获取真实响应后，先验证 parser 对真实 JSON 的兼容性，再创建 metadata-only Snapshot；不下载 RIB。
4. RIPE RIS / RouteViews 数据许可证审查完成前，始终禁止 controlled-fetch、retain 和 public distribution。
