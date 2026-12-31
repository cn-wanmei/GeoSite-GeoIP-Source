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
