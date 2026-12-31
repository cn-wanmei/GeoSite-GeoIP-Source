# GeoSite 标签覆盖审计报告

审计时间：2026-12-31  
自动化验证：GitHub Actions Run [52973165702](https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52973165702)  
Artifact：`geosite-label-coverage-audit`，ID `18332782259`，16,313 bytes，保留至 2027-03-31。

## 1. 固定上游版本

| 上游 | 分支 | 固定 commit | 许可证 |
|---|---|---|---|
| v2fly/domain-list-community | master | `a54b319844636541ebe75d7b0d35cf390cd631a6` | MIT |
| SagerNet/sing-geosite | rule-set | `5bc9041258ec02e28d4a92d26524bdb3cbb3097f` | GPL-3.0-or-later |
| SagerNet/sing-geosite | rule-set-unstable | `8faf00604aab4e74f42767c5d8a221d75e1c47c6` | GPL-3.0-or-later |
| MetaCubeX/meta-rules-dat | master | `1c2632157e3aa3e80c66d0ac74a9bc620a61e18d` | GPL-3.0（仅仓库配置/补丁范围） |

所有固定 commit 均通过 GitHub API 验证；递归 Git Tree 未截断。

## 2. 标签数量与覆盖关系

| 来源 | 文件/标签数 | 去重基础标签 | 属性变体 |
|---|---:|---:|---:|
| v2fly `data/` | 1,572 | 1,572 | 0 |
| sing-geosite stable | 2,032 | 1,569 | 463 |
| sing-geosite unstable | 2,032 | 1,569 | 463 |

v2fly 与 sing-geosite stable 的基础标签名称比较：

- 同名基础标签：**1,569**
- 仅 v2fly 存在：**3**，分别为 `kingdee`、`nfnews`、`xinhua`
- 仅 sing-geosite 存在：**0**

这意味着 sing-geosite 的基础标签集合是 v2fly 基础标签集合的子集；本次没有发现 sing-geosite 新增的基础标签名。三个 v2fly 独有标签必须保留为来源差异，不能在 Database 归一化时丢弃。

## 3. sing-geosite 属性变体

stable 与 unstable 两个分支均包含 2,032 个 SRS 文件、1,569 个基础标签和 463 个属性变体。属性变体分布：

| 属性 | 文件数 |
|---|---:|
| `@cn` | 157 |
| `@ads` | 135 |
| `@telemetry` | 109 |
| `@!cn` | 62 |
| **合计** | **463** |

stable 与 unstable 的路径集合完全相同（2,032 个共同路径），但 2,032 个共同路径的 Git blob SHA 全部不同（相同 0、不同 2,032）。因此不能把两个分支当成相同内容或互相覆盖；这是 Git 对象差异，不是语义差异结论。

## 4. MetaCubeX 配置键名

固定版本中的配置键名：

- `configs/geosite.yaml`：12 个键。
- `configs/geosite-lite.yaml`：24 个键。
- 去重后：34 个配置键（两份配置共有 `biliintl`、`cn` 两个键）。
- 与 v2fly 基础标签同名：21 个。
- 未与 v2fly 标签同名：13 个。

未同名键：`apple-cn`、`applemusic`、`biliintl`、`gfw`、`google-cn`、`httpdns`、`proxy`、`proxymedia`、`sharepoint`、`tracker`、`win-extra`、`win-spy`、`win-update`。

注意：配置键名是 MetaCubeX 生成规则名称，不等于 v2fly 原始标签，也不代表标签内容语义等价。命名映射必须单独维护。

## 5. 许可证和输入依赖风险

MetaCubeX 自身三个配置/补丁文件的 GPL-3.0 归档批准，仅限已固定的配置/补丁文件，不自动覆盖构建输入或生成产物。

已确认可独立归档的输入（仍受各自固定路径/commit 约束）：

- dnsmasq-china-list：WTFPL v2。
- GFWList 原始数据：LGPL-2.1。
- WindowsSpyBlocker：MIT。
- gfwlist2dnsmasq：GPL-3.0，是转换工具许可，不是 GFWList 原始数据许可。

仍保持 review：

- `xishang0128/rules`：未确认许可证，`biliintl.list` 和 `sharepoint.list` 不得采集或公开分发。
- `XIU2/TrackersListCollection`：仓库 GPL-3.0，但列表汇集多项第三方来源，底层许可未逐项确认；不得因仓库许可证而批准聚合内容。
- MetaCubeX 编译产物（geosite.dat、geosite.db、MRS/SRS）：第三方输入 provenance 与再分发范围未闭环，不批准归档或公开分发。

配置中仍有未解决输入路径：

- `configs/geosite-lite.yaml` 引用 `./community/data/*`，这些路径不在该固定 MetaCubeX 仓库 Git Tree 中。
- `configs/geosite.yaml` 引用 `./gfwlist2dnsmasq/temp-gfwlist.txt`，这是单独工具链生成的中间输入，本项目没有归档其不可变构建输入。

## 6. Database 交接要求

Database 不能只按标签字符串做简单去重。建议至少保存：

- `source_label`：上游原始标签名。
- `normalized_label`：规范化后的标签标识。
- `attribute`：如 `cn`、`ads`、`telemetry`、`!cn`。
- `source_id`、`upstream_commit`、`source_path`。
- `git_blob_sha`、内容 `sha256`（仅实际取得内容后填写）。
- `label_kind`：base、attribute-variant、generator-config-key 或 derived-label。
- `license_status` 与 `redistribution_allowed`。

同名标签不代表内容相同；同内容也不代表许可证或 provenance 相同。不同来源的标签必须保留来源边，不得静默覆盖。

## 7. CI 与限制

- 专项测试：4/4 通过。
- 自动生成：v2fly 1,572、sing stable 2,032、sing unstable 2,032、MetaCubeX 配置键 34。
- JSON 完整报告（含 1,572 个标签名、属性变体、Git blob 比较和配置键）保存在上述 Actions Artifact 中。
- 本审计只比较标签名、路径和 Git blob identity；没有下载或解析全部域名规则，也没有建立跨上游语义等价关系。
- 后续每周自动运行；固定 commit 更新时需人工重新核对许可证和数据范围，不自动提升或覆盖归档。
