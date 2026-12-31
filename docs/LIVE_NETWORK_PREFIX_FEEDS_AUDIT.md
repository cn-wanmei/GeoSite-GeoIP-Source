# 动态网络前缀 Feed 专项审查

- 审查日期：2026-12-31
- 范围：Cloudflare、Google、Fastly、Telegram、Tor 官方公开 IP/CIDR feed
- 目标：核对 feed 的实际语义、官方文档支持范围、输入拆分方式和公开再分发授权证据
- 结论：本轮未找到足以批准第三方公开再分发的明确许可条款；相关 source 均维持 `review` / `metadata-only`。
- 限制：本轮读取官方文档和当前公开 feed 响应以确认格式/语义；未将 feed 内容保存进仓库、未建立快照、未进行下游分发。

## 1. Cloudflare IP ranges

**官方来源**
- 当前 IPv4 列表：<https://www.cloudflare.com/ips-v4>
- 当前 IPv6 列表：<https://www.cloudflare.com/ips-v6>
- Cloudflare 文档：<https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/>

**已核实语义**
- 官方文档将这些共享前缀用于 proxied hostname 到 origin 的流量，以及 origin firewall allowlisting。
- 文档明确说明 Cloudflare 还有其他产品/服务使用的 IP ranges，但这些地址不会用于连接客户 origin。
- 因此 Source 中的 `geoip.cloudflare-prefixes` 仅指官方 ips-v4 / ips-v6 页面所列 proxy/origin-facing ranges，不应扩展解释为 Cloudflare 全部产品 IP 空间。
- 官方文档说明 IP range 更新时会先加入公开列表，再投入生产；可通过 API 维护配置。

**许可结论**
- 本轮查到的官方 IP ranges 页面和技术文档说明用途、来源和更新方式，但没有找到明确授权第三方长期缓存、历史留存、衍生数据库和公开再分发的许可文本。
- 维持 `review` / `metadata-only`。

## 2. Google IP ranges：必须拆分 goog.json 与 cloud.json

**官方来源**
- Google-owned ranges：<https://www.gstatic.com/ipranges/goog.json>
- Google Cloud customer resource ranges：<https://www.gstatic.com/ipranges/cloud.json>
- 官方说明：<https://docs.cloud.google.com/vpc/docs/configure-private-google-access>
- 相关操作说明：<https://docs.cloud.google.com/vpc/docs/access-apis-external-ip>

**已核实语义**
- `goog.json` 是 Google 发布的 Google-owned IP ranges feed。
- `cloud.json` 是 Google Cloud 客户可用的 global/regional external IP ranges，包含 `service`、`scope` 等字段。
- 两个 feed 都提供 `syncToken` 和 `creationTime`，应作为两个独立输入保留各自 SHA256、时间戳和原始 JSON。
- Google 官方文档描述：若要生成默认域名 Google APIs/services 的特定范围集合，需要按其方法从 goog 集合中扣除 cloud 集合；不能简单把两个 feed 合并后称作 Google APIs ranges。
- 不得把 Google Cloud 客户资源地址统称为 Google 自营基础设施，也不得丢弃 service/scope 字段。

**许可结论**
- 官方文档确认 feed 的发布目的、结构和更新方式，但本轮没有找到对第三方长期历史归档、衍生数据库和公开再分发的明确授权。
- Source Catalog 将原有 `geoip.google-prefixes` 保留为 composite descriptor，并新增 `geoip.google-prefixes.goog`、`geoip.google-prefixes.cloud` 两个独立输入条目。
- 三个条目均为 `review` / `metadata-only`。

## 3. Fastly：CDN Public IP 与 Agent Relay Feed 不得混合

**官方来源**
- CDN Public IP API：<https://api.fastly.com/public-ip-list>
- API 文档：<https://www.fastly.com/documentation/reference/api/utils/public-ip-list/>
- IP range 概览：<https://www.fastly.com/documentation/guides/getting-started/concepts/fastly-ip-address-ranges/>
- Agent Relay geofeed：<https://ip-geolocation.fastly.com/agent-relay>

**已核实语义**
- `/public-ip-list` JSON 返回 `addresses` 和 `ipv6_addresses`，用于 Fastly 网络到客户 origin 的连接；Fastly 文档称该列表覆盖 Fastly-owned public ranges。
- Agent Relay 是另一份 CSV geofeed，按 RFC 8805 风格提供 prefix、country、region、city、postal code 字段，描述通过 Fastly relay 的 privacy products 和 AI agents。
- Agent Relay 前缀不属于 CDN public IP list；文档还说明 feed 不指出每个 prefix 对应哪一个 privacy product 或 AI agent。
- 因此新增独立 source_id `geoip.fastly-agent-relay-prefixes`，不能并入 `geoip.fastly-prefixes`。

**许可结论**
- 官方 API 文档说明数据结构和运维用途，但未发现覆盖第三方长期保存、衍生和公开再分发的明确许可。
- 两份 feed 均为 `review` / `metadata-only`。

## 4. Telegram CIDR

**官方来源**
- 官方 CIDR 文本：<https://core.telegram.org/resources/cidr.txt>
- Telegram API 数据中心文档：<https://core.telegram.org/api/datacenter>

**已核实语义**
- 官方 CIDR 文本端点当前返回 IPv4/IPv6 CIDR 列表。
- Telegram API 文档另行说明客户端可通过 `help.getConfig` 获得当前 DC access points；这些 IP/端口可能随负载和用户位置变化。
- 因此 `resources/cidr.txt` 是当前官方发布的 CIDR 输入，但不能据此声称覆盖所有 Telegram DC endpoints 或所有 Telegram 服务地址；动态 `help.getConfig` 也不能直接等同于静态 CIDR feed。
- 当前 catalog 中 Telegram 条目限定为该官方 CIDR 文本，不把第三方文档中列出的旧 DC IP 当作权威 feed。

**许可结论**
- 本轮未找到明确授权第三方长期留存、衍生数据库或公开再分发该 CIDR feed 的许可。
- 维持 `review` / `metadata-only`。

## 5. Tor Exit List

**官方来源**
- Bulk Exit List exporter：<https://check.torproject.org/api/bulk>
- 当前 exit address feed：<https://check.torproject.org/torbulkexitlist>
- 历史数据入口：<https://collector.torproject.org/>

**已核实语义**
- Tor 官方 exporter 描述该列表为近实时 Tor exits 的权威来源，面向服务提供者判断可能连接其服务器的 Tor exit；页面说明服务端不会记录查询者为请求列表提供的 IP。
- exporter 页面将其软件称为 Free Software，并链接到源代码仓库；软件代码的自由软件许可不能自动推导生成的 live exit address 数据、历史 CollecTor 数据或衍生数据的许可证。
- 当前端点返回逐 IP 地址，不应将其描述为 CIDR 聚合或完整 Tor relay inventory。
- 本轮没有抓取/保存该列表的历史版本，也没有将逐 IP 内容写入项目仓库。

**许可结论**
- 未找到清楚覆盖第三方批量复制、历史留存、衍生数据库、公开再分发和商业使用的 feed-level 授权。
- 维持 `review` / `metadata-only`。

## 6. Source Catalog 变更

- `geoip.cloudflare-prefixes`：限定为 Cloudflare 官方 proxy/origin-facing ips-v4 / ips-v6 列表。
- `geoip.google-prefixes`：标记为 composite descriptor，显式依赖两个独立 feed。
- 新增 `geoip.google-prefixes.goog`：Google-owned ranges。
- 新增 `geoip.google-prefixes.cloud`：Google Cloud customer resource ranges。
- `geoip.fastly-prefixes`：明确限定为 CDN Public IP API。
- 新增 `geoip.fastly-agent-relay-prefixes`：Fastly Agent Relay geofeed。
- `geoip.telegram-prefixes`：注明静态 CIDR 文件与动态 `help.getConfig` 的语义边界。
- `geoip.tor-exit-list`：注明 feed 仅为 exit addresses，不是全部 Tor relay，也不自动继承 exporter 软件许可证。
- 所有新增和既有条目均保持 `license_status=review`、`collection_mode=metadata-only`；未增加下载、保留或公开分发许可。

## 7. 官方证据索引

- Cloudflare 文档：<https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/>
- Cloudflare IPv4 / IPv6：<https://www.cloudflare.com/ips-v4> / <https://www.cloudflare.com/ips-v6>
- Google Private Google Access：<https://docs.cloud.google.com/vpc/docs/configure-private-google-access>
- Google IP ranges：<https://www.gstatic.com/ipranges/goog.json> / <https://www.gstatic.com/ipranges/cloud.json>
- Fastly IP ranges：<https://www.fastly.com/documentation/guides/getting-started/concepts/fastly-ip-address-ranges/>
- Fastly API schema：<https://www.fastly.com/documentation/reference/api/utils/public-ip-list/>
- Telegram CIDR：<https://core.telegram.org/resources/cidr.txt>
- Telegram DC API：<https://core.telegram.org/api/datacenter>
- Tor Bulk Exit exporter：<https://check.torproject.org/api/bulk>
- Tor historical data：<https://collector.torproject.org/>

