# China Operator IP 上游文件语义分类与拆分

## 固定快照
- 上游：`gaoyifan/china-operator-ip`
- 分支：`ip-lists`
- commit：`84ecef74760e3fb28e4a55a54847b0469c161b68`
- tree：`3fcdd8e4a22e20a04169195ddebb6cecec8f1696`
- tree：34 项，`truncated=false`
- LICENSE 文件：MIT，版权声明为 Copyright (c) 2017 Yifan Gao。
- 许可边界：仓库 MIT 文本已核验，但列表底层 BGP/RIR/运营商数据的生成来源和再分发授权仍待审查，故所有数据文件继续 review。

## 关键文件拆分

| 独立 source_id | 固定路径 | Blob SHA | 字节数 | 语义 |
|---|---|---|---:|---|
| `geoip.china-operator-ip.bgp` | `china46.txt` | `650566656153a74ddbba22e3f230c470428baa24` | 86,933 | BGP 口径 IPv4/IPv6 合并列表；上游构建配置用于 `cn` |
| `geoip.china-operator-ip.rir` | `china-rir46.txt` | `398d78455adb4432007d32984621917e8b86936a` | 154,185 | RIR 注册分配口径 IPv4/IPv6 合并列表；上游构建配置用于 `cn-without-bgp` |
| `geoip.china-operator-ip.operator-asn` | `.operator-asns.txt` | `c8b2ba16b1c3461ea3c0b1811c4bf97dab227754` | 33,364 | 运营商 ASN 输入，不与 CIDR 列表混同 |

以上文件均为固定 commit 的 Git blob 身份和大小，不是下载内容 SHA-256。

## Tree 中其他文件的初步分类

- BGP/网络视角聚合：`china.txt`、`china6.txt`、`china46.txt`。
- RIR 注册视角聚合：`china-rir.txt`、`china-rir6.txt`、`china-rir46.txt`。
- 运营商/教育科研网络分组：`chinanet*`、`cmcc*`、`unicom*`、`cernet*`、`cstnet*`、`drpeng*`。
- 其他独立列表：`googlecn*`。
- 隐藏中间输入：`.china-rir.registered.txt`、`.china-rir.trusted-transit.txt`、`.china.trusted-transit.txt`、`.operator-asns.txt`。
- `stat` 是统计文本，`index.html` 是展示页面，`LICENSE` 是许可文件；它们不应被当作 IP 前缀列表。

后缀 `46` 在该仓库命名中表示 IPv4 与 IPv6 合并文件；`6` 表示 IPv6 文件。后续仍需读取生成脚本/CI 规则来证实每个派生文件的精确生成算法，不能只凭文件名推断其内容集合。

## 已创建的 file-level Manifest

- `manifests/file-level/geoip.china-operator-ip.bgp-china46.json`
- `manifests/file-level/geoip.china-operator-ip.rir-china-rir46.json`
- `manifests/file-level/geoip.china-operator-ip.operator-asns.json`

三个 Manifest 分别使用独立 source_id，并记录 commit、路径、blob SHA、文件大小、来源关系及许可审查状态。当前均为：
- `sha256=null`，`sha256_status=not-yet-collected`
- `fetch_allowed=false`
- `retain_allowed=false`
- `public_distribution_allowed=false`

## 后续规则
1. 查明上游生成脚本、数据输入渠道和更新机制，明确 BGP 与 RIR 的实际来源及时间语义。
2. 分别核验运营商列表、教育科研网络和 Google CN 列表的维护来源。
3. 对每个可采集文件建立独立内容 SHA-256 和采集时间；未通过许可审查前保持禁止采集/保留/公开。
4. Database 必须将 BGP 与 RIR 视为不同分类，不允许默认合并为单一“中国 IP”集合。


## 已核验的上游生成链路（master 源码审计，2026-12-31）

### 源码与发布分支关系
- 仓库默认分支为 `master`；本轮核验到 master HEAD：`0b3040f232618790058cfe2df3094768cd8d2dbe`。
- `master` 保存 Rust 分类器、`operators.yaml`、`justfile`、算法说明和 GitHub Actions 构建流程。
- `ip-lists` 是生成结果分支，固定快照 `84ecef74760e3fb28e4a55a54847b0469c161b68`；它只呈现结果及部分中间文件，不能把它当作完整生成源码。
- 过去仅查看 ip-lists tree 后认为没有生成脚本，是因为检查对象是结果分支；现在通过默认分支 master 找到真实生成链路，纠正了这一认识。

### 构建输入及采集端点
| 输入类别 | 上游/端点 | 用途 | 当前 provenance 缺口 |
|---|---|---|---|
| BGP RIB | 通过 `bgpkit-broker latest` 查询 `rrc00`、`rrc21`、`rrc12`、`route-views6` 最新 RIB | 作为 Rust 分类器的路由观测输入 | 每次构建实际选中的 RIB URL、采集时间、文件 SHA-256 未固化到 ip-lists 结果快照 |
| ASN 名称/国家 | `https://bgp.potaroo.net/cidr/autnums.html` | 解析 ASN 名称与国家代码，生成 `asnames.txt`，用于运营商 ASN pattern 和 CN transit 判断 | 原始文件快照、更新时间和 SHA-256 未记录 |
| RIR delegated statistics | AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 五个官方 FTP 的 `delegated-*-extended-latest` | 生成中国注册分配前缀集合，供 `china-rir` fallback 使用 | 每个 registry 文件的实际下载 URL/时间/摘要未绑定到 ip-lists commit |
| 运营商规则配置 | `operators.yaml` | 运营商名称 pattern、排除 ASN、origin-only、可信 transit、RIR fallback country | 配置可由 master commit 固定，生成结果应记录该 commit |

### 生成步骤与分类语义
1. `just prepare_autnums` 下载 Potaroo autnums 页面，提取 ASN 名称和国家代码。
2. `just prepare_registries` 并行下载五个 RIR 的 extended delegated statistics。
3. `just prepare_ribs` 通过 BGPKit Broker 选择四个 collector 的最新 RIB 并下载。
4. Rust 分类器并行解析 RIB ANNOUNCE，记录 prefix、origin ASN、AS_PATH、direct upstream、最长共同后缀及区间边界；排除 IPv4/IPv6 默认路由。
5. `china` 使用 origin-only 口径：从 origin 端检查连续 CN AS_PATH 后缀，至少一条观测路径包含可信国内 transit ASN 才纳入；遇到首个非 CN 或未知国家 ASN 即停止；排除 AS142111、AS45102。
6. `china-rir` 不是纯 RIR 数据集，而是 BGP 分类结果加未观测到任何 BGP 宣告的中国 RIR 注册前缀兜底。算法为 `classified ∪ (registered − announced)`，任何被 RIB 观测到的公告都会阻止 RIR fallback 覆盖该地址。
7. 运营商列表按 `operators.yaml` pattern 从 ASN 名称表筛选 ASN；非 origin-only 分类会利用每个 prefix/origin 的最长共同 AS_PATH 后缀，将下游网络归属给共同路径中的运营商，遇到 operator ASN 边界即停止。多 origin 前缀可能在多个运营商集合中重叠，不保证互斥。
8. `drpeng` 和 `googlecn` 在 README 中明确标记为试验阶段；不能与成熟运营商列表等同对待。README 说明 googlecn 依据 AS24424，drpeng 列表仅覆盖部分自有地址且可能具有电信/联通上级出口。

### CI 更新与发布行为
- master 的 `.github/workflows/build.yml` 包含每日定时构建（cron `45 2 * * *`，UTC）、push、pull_request 和手动触发。
- 构建步骤包括 Rust dependency、`cargo test --locked`、Ruby operator tests、`just` 数据构建（失败最多重试 3 次，每次最多 60 分钟）及 guard 检查。
- 仅当 master 分支的 schedule，或手动触发且 `update_ip_lists=true` 时，Workflow 才 checkout `ip-lists` 分支并执行 `just upload` 更新结果；之后刷新 jsDelivr 缓存。
- `just upload` 将 `result` 目录内的结果和隐藏中间文件移动到 ip-lists 分支，生成 index.html、stat 并提交推送。

### 许可结论与风险
- 仓库 MIT LICENSE 明确覆盖软件/代码及其版权声明义务；不能据此直接认定外部 RIB、RIR delegated statistics、ASN registry data 或生成后的 IP 集合均可按 MIT 再分发。
- 本轮已确认实际存在四类输入链，但尚未逐项审查 BGP collector 原始档案政策、BGPKit Broker 返回数据的授权边界、五个 RIR delegated statistics 的再利用条款及 Potaroo ASN 数据条款。
- 因此本项目三个 China Operator IP Manifest 继续保持 `license_review.status=review`，fetch/retain/public distribution 均关闭；不因发现生成代码而自动放行。
- ip-lists 分支只保存结果快照，不充分保存每轮 RIB、RIR、autnums 的确切输入版本。未来若要建立可复现采集，必须在 Source 自己的采集记录中保存每个输入 URL、captured_at、ETag/Last-Modified（如有）、字节数和内容 SHA-256，并将生成器 commit 与输入 provenance 绑定。
