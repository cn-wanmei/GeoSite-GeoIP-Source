# Loyalsoldier GeoIP 外部依赖图（固定版本审查）

> 审查基准：`Loyalsoldier/geoip`  
> 配置文件：`config.json`  
> 固定 commit：`18316e94e87170d4888258b87d1920e05ff2b721`  
> 生成配置不是数据授权：本文件只解释配置输入、变换和输出之间的依赖关系，不授予任何上游数据的再分发权。

## 1. 依赖总览

该配置不是单一 GeoIP 数据源，而是把 MaxMind GeoLite2、China Operator IP、多个服务商官方网络前缀、Tor Exit List、ASN 选择器和 private ranges 合并后，生成多种规则格式。必须逐个输入独立登记版本、内容哈希、许可证及限制。

| 输入类别 | 精确输入/选择方式 | 配置中的处理 | 当前项目许可状态 | 工程处置 |
|---|---|---|---|---|
| GeoLite2 Country | GeoLite2-Country-Locations-en.csv、Country-Blocks-IPv4.csv、Country-Blocks-IPv6.csv | Country 基础库；先移除 cn，再叠加自定义 cn 列表 | restricted | 不下载/不永久归档；只保留元数据，等待独立许可与 30 天删除策略评估 |
| GeoLite2 ASN | GeoLite2-ASN-Blocks-IPv4.csv、GeoLite2-ASN-Blocks-IPv6.csv | 依据配置内 ASN allowlist 生成 cloudflare/facebook/fastly/google/netflix/telegram/twitter 等 ASN 集合 | restricted | 与 Country 数据同等隔离；ASN 清单不是 GeoLite2 数据库许可豁免 |
| China Operator BGP | `china46.txt` | 添加为 `cn`，覆盖 IPv4/IPv6 汇总列表 | review | 与 RIR 登记集合分开；须追溯 BGP/RIB 输入与生成过程 |
| China Operator RIR | `china-rir46.txt` | 添加为 `cn-without-bgp` | review | 作为 RIR 注册分配口径，不得与 BGP 观测口径混并 |
| Tor Exit List | `https://check.torproject.org/torbulkexitlist` | 添加为 `tor` | review | 官方 Feed 可识别；再分发许可未确认 |
| Cloudflare IPv4 | `https://www.cloudflare.com/ips-v4` | 添加到 `cloudflare` | review | 单独快照与许可核验 |
| Cloudflare IPv6 | `https://www.cloudflare.com/ips-v6` | 添加到 `cloudflare` | review | 与 IPv4 分开记录，再按同一服务标签合并 |
| Telegram CIDR | `https://core.telegram.org/resources/cidr.txt` | 添加到 `telegram` | review | 官方 Feed；再分发许可未确认 |
| Google 公共前缀 | `https://www.gstatic.com/ipranges/goog.json` | 提取 prefixes 中 ipv4Prefix/ipv6Prefix，添加到 `google` | review | 独立 URL 快照；保留 JSON 路径与原始响应 |
| Google Cloud 前缀 | `https://www.gstatic.com/ipranges/cloud.json` | 提取 prefixes 中 ipv4Prefix/ipv6Prefix，添加到 `google` | review | 不与 Google 公共前缀原始源混成一个 provenance |
| Fastly 前缀 | `https://api.fastly.com/public-ip-list` | 提取 addresses/ipv6_addresses，添加到 `fastly` | review | 保留响应结构与字段路径 |
| AWS CloudFront | `https://ip-ranges.amazonaws.com/ip-ranges.json` | 只选择 service 为 CLOUDFRONT 或 CLOUDFRONT_ORIGIN_FACING 的 IPv4/IPv6 前缀，添加到 `cloudfront` | review | 这是 AWS 大 Feed 的过滤子集；记录过滤谓词，不能当作完整 AWS 地址范围 |
| ASN 选择器 | 配置内静态 ASN 列表 | 从 GeoLite2 ASN 数据筛选服务商/平台 ASN | review（与 GeoLite2 依赖绑定） | 静态 ASN 选择表独立版本化；不等于官方 IP 前缀 Feed |
| Private ranges | 配置内 `private` 输入 | 添加私有/保留地址集合 | internal-derived | 应由项目自有、可测试的 IANA special-purpose registry 规则生成；不得误标为厂商数据 |

## 2. 配置中实际出现的 ASN 分组

配置内静态 ASN allowlist 涉及以下名称：
- cloudflare
- facebook
- fastly
- google
- netflix
- telegram
- twitter

这些 ASN 编号是构建筛选参数，不是官方实时前缀数据。后续必须给 ASN 列表单独设置文件级版本与来源说明，并检查过期/组织变更；不能仅凭 ASN 名称认定所有前缀均由对应品牌持有或运营。

## 3. 输出依赖关系

配置输出包括：
- V2Ray GeoIP DAT（完整、仅中国/私有、ASN 集合及逐列表文件）。
- MMDB（Country、Country-without-asn、Country-only-cn-private、Country-asn 等）。
- sing-box SRS、mihomo MRS。
- 文本 CIDR、Nginx allow/deny 配置。
- Clash classical / ruleset、Surge ruleset。

所有这些输出都是多个输入的派生产物。只要一个输出依赖 restricted GeoLite2 或尚处 review 的 Feed，该输出就不得因为生成成功而自动获得公开分发资格。输出 Manifest 必须保留完整依赖闭包和每项来源的许可状态。

## 4. 本次审查确认的关键语义

1. `cn` 来自 China Operator BGP 口径的 `china46.txt`；`cn-without-bgp` 来自 `china-rir46.txt`。二者是不同统计/观测口径，不是同一列表的两个文件名。
2. Cloudflare 的 IPv4 与 IPv6 是两个独立端点；Google 的 goog.json 与 cloud.json 是两个独立端点。
3. AWS 输入仅抽取 CloudFront 与 CloudFront Origin Facing 服务，不代表完整 AWS IP 范围。
4. ASN 规则由 GeoLite2 ASN CSV 加静态 ASN 编号筛选得到，与官方公开 CIDR Feed 是不同数据路径。
5. private 是内部规则输入，不应误登记为外部供应商源。
6. 当前配置中 GeoLite2 Country/ASN 都处于 restricted；其他第三方 Feed 处于 review。聚合输出整体默认不得公开分发。

## 5. 下一步实施约束

- 为每个 HTTP Feed 建立独立 source_id 与 file-level manifest，记录获取时间、ETag/Last-Modified（若有）、原始响应 SHA-256、解析字段路径和许可证据。
- 将 China Operator BGP、RIR、运营商 ASN 列表拆成独立逻辑来源；每个文件仍保留同一个上游 commit/blob SHA provenance。
- 将 ASN allowlist 从构建配置抽出为可审计静态输入，记录维护责任和变更差异。
- Database 的合并记录必须保存依赖闭包；遇到 restricted/review 输入时传播门禁，不得只看最终仓库 LICENSE。
- 在完成许可复核前，不执行这些 review/restricted 输入的自动公开采集与分发。
