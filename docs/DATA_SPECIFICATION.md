# 原始数据与元数据规范

## 基本原则

原始数据只做必要的传输完整性处理，不在 Source 阶段执行跨来源合并、去重或语义改写。

## 来源记录字段

每个上游来源至少登记：

- `source_id`：稳定来源标识。
- `source_name`：来源名称。
- `repository_url` / `source_url`：仓库或数据地址。
- `default_branch`：默认分支（适用时）。
- `commit_sha`：采集对应的固定提交。
- `license_declared`：仓库声明许可证。
- `data_license`：数据内容许可证，允许为 unknown。
- `redistribution_status`：approved / restricted / review / blocked。
- `attribution`：署名要求。
- `checked_at`：审查时间。

## 文件快照字段

- 原始相对路径、原始文件名、原始标签名。
- 来源 ID、commit SHA、采集时间。
- 文件字节数、SHA256。
- 内容格式与解析状态。
- 授权状态和异常说明。

## 命名与路径

来源路径必须包含来源标识，不允许将多个来源写入同一个可覆盖路径。标签原名必须保留；规范化 slug 仅用于索引和关联。

## GeoSite 与 GeoIP

两类数据分别维护清单、快照和 manifest。GeoSite 标签及属性变体原样保存。GeoIP 按国家/地区、ASN、组织和网络服务类型建立来源索引。

## 完整性与失败策略

先写入临时快照并完成文件数、SHA256 和 manifest 校验，验证成功后再标记为有效版本。失败快照隔离保存，不替换 last-known-good。

## ipverse 四产品双格式文件结构（2027-01-01）

Database 全量导入首次执行发现：四个 ipverse 产品并非每个文件都为 JSON；结构化 JSON 与 plaintext IPv4/IPv6 文件是同一产品的替代输出。原始 Source 必须完整归档两种格式，但 Database 规范化只能从结构化 JSON 解析一次，TXT 仍需做逐文件 SHA256/Git blob/size 校验并保留 inventory，禁止重复计数。

| 产品 | 结构化 JSON | Plaintext 替代文件 | 处理策略 |
|---|---|---|---|
| as-ip-blocks | as/<ASN>/aggregated.json | as/<ASN>/ipv4-aggregated.txt、ipv6-aggregated.txt | JSON 生成 ASN prefix records；TXT 只归档与校验 |
| country-ip-blocks | country/<cc>/aggregated.json | country/<cc>/ipv4-aggregated.txt、ipv6-aggregated.txt | JSON 生成 RIR delegation prefix records；TXT 只归档与校验 |
| geo-ip-blocks | country/<cc>/<cc>.json | country/<cc>/<cc>-ipv4.txt、<cc>-ipv6.txt | JSON 生成 network registration prefix records；TXT 只归档与校验 |
| as-metadata | as.csv、as.json | 无 | CSV 先进入 ASN metadata records；as.json 先做原始完整性 inventory，等待 parity review |

上游官方 README：
- https://github.com/ipverse/as-ip-blocks
- https://github.com/ipverse/country-ip-blocks
- https://github.com/ipverse/geo-ip-blocks
- https://github.com/ipverse/as-metadata

不得将 JSON 和对应 TXT 作为两份独立 prefix 数据集导入，否则会造成重复记录。
