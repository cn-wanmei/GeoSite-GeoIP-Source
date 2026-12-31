# 上游许可证审查矩阵（首轮）

> 日期：2026-12-31  
> 状态定义：`approved` 可进入自动公开流程；`restricted` 仅在明确限制条件下使用；`review` 待权利链/条款核实；`blocked` 不得使用。  
> 本表是工程审查记录，不构成法律意见。仓库级 LICENSE 不必然覆盖第三方数据和生成产物。

| 来源 | 仓库声明/证据 | 数据来源或特殊条件 | 当前状态 | 自动公开策略 |
|---|---|---|---|---|
| v2fly/domain-list-community | MIT LICENSE | 贡献者与域名数据权利链仍需抽样/逐项确认 | review | 暂不自动放行 |
| SagerNet/sing-geosite | GPL-3.0-or-later LICENSE | SRS 生成数据是否全部受该许可覆盖需分析；标签 provenance 待核验 | review | 暂不自动放行 |
| MetaCubeX/meta-rules-dat | GPL-3.0 LICENSE | 配置引用多个外部数据源；release 是生成产物 | review | 先追踪输入源 |
| MetaCubeX/geo | GPL-3.0 LICENSE | 当前核验主要是 Go 实现代码，不是独立规则数据集 | review | 仅作实现参考 |
| v2fly/geoip | CC-BY-SA-4.0 LICENSE | README 指明 DB-IP 数据 CC-BY-4.0；config 还含 private/test 输入 | review | 按数据集分别署名/遵守许可 |
| Loyalsoldier/geoip | CC-BY-SA-4.0 LICENSE；另有 LICENSE-GPL | GeoLite2、China Operator IP、Tor、Cloudflare、Google、AWS、Fastly、Telegram 等混合输入 | review | 每个输入源独立审查 |
| P3TERX/GeoLite.mmdb | GitHub API 未声明仓库 license；README 链接 MaxMind GeoLite2 EULA 与 CC BY-SA 4.0 | MaxMind 数据版权；共享时须遵守 EULA 的署名、下游义务、数据更新及旧版本销毁等条款 | review | 不得视作无条件镜像许可 |

## MaxMind GeoLite2 特别限制

MaxMind 官方 GeoLite EULA 页面标注更新于 2026-02-12。官方说明：使用 GeoLite 数据者受 EULA 约束；共享数据库/数据时，需使接收者承担相同或实质相似的合同义务，并遵守旧版本删除要求；公开产品/应用需按要求署名。若将 GeoLite 数据作为产品提供给客户，可能需要 Commercial Redistribution License。项目不得将 GeoLite 文件无条件放入公开下载目录。

官方资料：
- GeoLite EULA：https://www.maxmind.com/en/geolite/eula
- EULA 适用对象与共享义务：https://support.maxmind.com/knowledge-base/articles/who-is-covered-by-the-geolite-end-user-license-agreement
- 销售/展示 GeoLite 数据：https://support.maxmind.com/knowledge-base/articles/sell-or-display-data-from-geolite-databases-and-web-services
- GeoLite 商业再分发许可：https://support.maxmind.com/knowledge-base/articles/commercial-license-for-geolite

## 工程强制规则

- 不得将 GitHub 仓库的 `license.spdx_id` 直接复制为每个数据文件的最终许可结论。
- manifest 必须允许一个文件关联多个数据来源与多个许可义务。
- 每个数据集必须记录：原始来源、上游版本/commit、原始路径、版权声明、许可证 URL/SPDX（若可确认）、署名文本、ShareAlike/下游条款、更新时间/删除义务、审核状态和审核证据。
- `review`、`restricted`、`blocked` 均不得进入默认公开聚合产物；`restricted` 只能进入明确隔离且满足条件的独立流程。
- 每次源文件更新都应重新检查 LICENSE、NOTICE、README、文件头和来源配置变化；许可证变化触发人工复核。
