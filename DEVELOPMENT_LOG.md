# 开发日志

## 2026-12-31：仓库初始化

### 本次目标
创建 Source 仓库并建立项目根文档，明确数据范围、追溯要求和分阶段计划。

### 执行结果
- 已确认仓库 `cn-wanmei/GeoSite-GeoIP-Source` 存在。
- 默认分支：`main`。
- 仓库可见性：Public。
- 当前连接具有 admin / push 权限。
- 根目录此前为空；初始化文件作为首批提交写入。
- 已建立 README、开发规划、开发日志、数据规范、目录结构说明。

### 成功项
仓库基础文档初始化成功。

### 未完成项
- P0 上游和许可证审查仍在进行。
- 尚未采集或提交任何上游规则数据。
- 尚未部署采集脚本和 Actions。

### 风险与处理
许可证不明的数据保持 review 状态，不进入公开输出。任何同名异源内容分别保存，避免覆盖。

### 下一步
完成 GeoSite / GeoIP 上游清单和逐来源授权审查，再制定采集器实现方案。

## 2026-12-31：P0 上游首轮实时核验

### 本次目标
重新核验 GeoSite / GeoIP 候选上游的仓库、分支、提交、目录结构和许可证证据，避免沿用旧快照。

### 实际核验
- v2fly/domain-list-community：master，commit `a54b319844636541ebe75d7b0d35cf390cd631a6`；Git tree 1,592 项，data 目录下一级标签 1,572 个；LICENSE 为 MIT。
- SagerNet/sing-geosite：main 分支只有代码/构建文件；实际规则在 rule-set 分支，commit `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`，含 2,032 个 SRS；rule-set-unstable 分支 commit `8faf00604aab4e74f42767c5d8a221d75e1c47c6`，也含 2,032 个 SRS；LICENSE 为 GPL-3.0-or-later。
- 两个 GeoSite 标签名规范化比较：1,569 个共同名称；v2fly 独有 kingdee、nfnews、xinhua 3 个；sing 侧额外 463 个名称，含大量属性变体。该比较尚非内容级差异审计。
- MetaCubeX/meta-rules-dat：master 的 configs 只有三份 YAML；release commit `b6397c21ee7b05fe430dc7263278fba7b6bf5440` 含 28 个生成文件及校验文件；配置引用多个外部数据源。
- MetaCubeX/geo：master commit `a4db326ccfd7e21276d5d05f4f7e512d14415553`，当前核验到的是 GeoSite/GeoIP 实现代码，不作为原始数据主源。
- v2fly/geoip：master commit `bd11b354751ae8b63d3d1b4f9a5d9b8a64da997f`；仓库 CC-BY-SA-4.0，README 声明 DB-IP Lite 数据 CC-BY-4.0，当前配置输入含 DB-IP Country MMDB。
- Loyalsoldier/geoip：master commit `18316e94e87170d4888258b87d1920e05ff2b721`；仓库 CC-BY-SA-4.0，配置引用 GeoLite2 Country/ASN 与多个官方 IP 段来源。
- P3TERX/GeoLite.mmdb：main 分支，GitHub 仓库元数据无 license；README 指向 MaxMind GeoLite2 EULA 与 CC BY-SA 4.0，不能当作无条件再分发许可。

### 第二轮 GeoIP 输入审查
- DB-IP Lite 官方许可页面确认 CC BY 4.0，免费 Lite 数据允许在遵守署名条件时再分发；付费数据库适用不同条款。
- MaxMind GeoLite EULA（2026-02-12 更新）要求署名、下游共享时传递相同或实质相似义务、及时更新并在新版发布后 30 天内销毁旧版本；还禁止将数据用于识别特定家庭/个人/街道地址，并含 FCRA 限制。因 Source 的 immutable 历史二进制归档与旧版本销毁义务冲突，GeoLite2 标记为 restricted。
- gaoyifan/china-operator-ip 仓库元数据许可证 MIT；ip-lists 分支 commit `84ecef74760e3fb28e4a55a54847b0469c161b68`；README 说明其数据基于 BGP/ASN 与 RIR delegated statistics，仍需保留输入 provenance。
- Tor、Cloudflare、Google、AWS、Fastly、Telegram 官方前缀 Feed 已登记为候选；本轮未找到足以批准通用再分发的明确许可证据，暂列 review。

### 成功项
- 已完成第一批候选仓库的实时 commit、tree、目录与 LICENSE/README 核验。
- 已确认 sing-geosite 的实际数据分支，纠正“只看默认分支 main”的遗漏风险。
- 已形成 GeoSite 上游审查记录、GeoIP 外部输入审查记录和许可证矩阵。
- 已识别 GeoLite2 永久快照与 EULA 旧版本销毁要求的冲突，并设置隔离门禁。

### 失败/限制与处理
- GitHub Contents API 单目录分页结果在本次连接中重复返回第一页；改用 Git Trees API 递归读取，获得未截断 tree，解决目录计数不完整问题。
- 标签名比较仅基于文件名规范化，尚未逐文件比较内容、属性和语义，不能据此判定数据一致。
- 聚合仓库许可证不能代替第三方数据授权；除 DB-IP Lite 带义务可用外，所有候选源保持 review/restricted，不自动公开。

### 当前进度
P0 首轮仓库核验与部分 GeoIP 输入审查已完成；完整上游清单、逐文件 provenance、剩余 GeoIP 输入源许可审查仍未完成。没有下载或提交上游规则文件，没有实现采集器、数据库处理器、客户端适配器或发布产物。

### 下一步
继续核验官方 IP Feed 条款和 MetaCubeX release 生成来源；补齐 GeoSite 文件级差异与贡献来源审查；设计支持多来源、多许可证、删除义务和人工复核的机器可读 manifest。P0 完成前不启动自动公开采集/分发。
