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
