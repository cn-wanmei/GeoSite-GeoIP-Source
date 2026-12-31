# 开发日志

## 2026-12-31：仓库初始化
- 创建并核验 `cn-wanmei/GeoSite-GeoIP-Source`，Public，默认分支 main。
- 初始化 README、开发规划、开发日志、数据规范、目录结构、许可证策略文档。
- 尚未建立采集器或实际数据归档。

## 2026-12-31：P0 上游首轮核验
- v2fly/domain-list-community：master，commit `a54b319844636541ebe75d7b0d35cf390cd631a6`；递归 tree 未截断，`data/` 一级标签 1,572 个；仓库 LICENSE 为 MIT。
- SagerNet/sing-geosite：实际 SRS 数据在 `rule-set` 和 `rule-set-unstable` 分支，而不是默认 main；分别登记稳定/不稳定快照，不允许互相覆盖。
- 标签名归一化比较：v2fly 1,572 个基础标签；sing SRS 2,032 个文件；1,569 个同名，v2fly 独有 3 个，sing 侧多出 463 个名称（含属性变体）。这是名称比较，不是内容语义等价证明。
- MetaCubeX/meta-rules-dat：master 配置仓库与 release 生成产物分开登记；release tree 28 个文件，包含 GeoSite/GeoIP、MMDB 与校验和。
- MetaCubeX/geo 当前核验到的是格式/数据库实现代码，不作为规则数据主源。
- v2fly/geoip、Loyalsoldier/geoip、P3TERX GeoLite 镜像作为 GeoIP 候选源继续审查。

## 2026-12-31：GeoIP 外部输入许可审查
- DB-IP Lite 官方许可为 CC BY 4.0；仅 Lite 数据在履行署名和许可链接等义务后可纳入，付费数据库不适用。
- MaxMind GeoLite2 EULA 存在署名、下游义务和新版发布后 30 天旧版销毁要求，与永久历史二进制快照策略冲突；标记 restricted，当前仅允许登记非数据库内容元数据。
- China Operator IP 的 `ip-lists` 分支 tree 有 34 项，包含 china、china-rir、运营商列表及 IPv4/IPv6 文件。BGP 与 RIR 登记集合必须分开建模。
- Loyalsoldier 的 config.json 实际引用 GeoLite2 Country/ASN CSV、China Operator IP、Tor、Cloudflare、Telegram、Google、Fastly、AWS CloudFront 以及私有网段；每种输入必须独立登记许可与 provenance。
- MetaCubeX 的 geosite 配置实际引用 v2fly community data、dnsmasq-china-list、gfwlist2dnsmasq、WindowsSpyBlocker、xishang0128/rules、XIU2/TrackersListCollection；不能仅按 MetaCubeX 仓库许可证判断输出数据权利。
- MetaCubeX release 产物含 `GeoLite2-ASN.mmdb`，需确认构建输入及 GeoLite2 EULA 义务；当前不采集二进制。

## 2026-12-31：Manifest 契约与来源登记
### 本次目标
把上游审查结果固化为 Source → Database → Rules 共用的机器可读契约，防止后续采集遗漏来源和许可义务。

### 实际变更
新增：
- `schemas/source-manifest.schema.json`：JSON Schema Draft 2020-12，定义 source_id、数据类型、上游仓库/分支/commit/路径、快照、blob/tree SHA、SHA256、provenance、license_review、collection_policy。
- `manifests/upstream-sources.json`：登记 16 个候选上游/外部输入，标记当前分支、commit、目录/路径、许可证状态和采集策略。
- `docs/MANIFEST_SPECIFICATION.md`：解释 file-level manifest、不可变快照、许可门禁、GeoLite2 例外和校验要求。
- `docs/GEOIP_INPUT_SOURCE_AUDIT.md`、`docs/LICENSE_REVIEW_MATRIX.md`、`docs/UPSTREAM_AUDIT.md`：记录来源和许可审查证据。

### 验证结果
- GitHub API 已回读 Source 根目录树，新增 schema、manifest、规范文档均存在。
- 已回读 `source-manifest.schema.json` 与 `upstream-sources.json`，两者均可解析为合法 JSON。
- catalog 当前有 16 个 source-level 登记项；它不是 file-level manifest，也没有伪造任何文件 SHA256。
- Database 已新增 `docs/SOURCE_MANIFEST_CONTRACT.md`。
- Rules 已新增 `docs/MANIFEST_PUBLICATION_GATE.md`。
- 三个仓库本轮文档/契约写入均成功；当前仍未部署 schema validator 或 CI。

### 成功项
- 固定了三项目之间的数据契约和许可状态枚举。
- 将 GeoLite2 restricted、DB-IP Lite approved-with-obligations、官方 IP Feed review 等状态写入来源登记。
- 将 MetaCubeX 与 Loyalsoldier 的外部输入依赖拆分登记。
- 明确任何 review/restricted 输入均不得进入默认公开 Rules 产物。

### 限制与未完成
- 本次仅建立 source-level catalog；尚未逐个下载 1,572 个 v2fly 标签和 2,032 个 SRS 计算文件 SHA256。
- 许可证审查仍未完成全部文件级权利链和官方 Feed 再分发条款。
- JSON 已通过解析验证，但尚未运行正式 JSON Schema validator。
- 尚未实现采集器、数据库 parser/normalizer、客户端适配器、Actions 或 Raw 产物。

### 下一步
1. 补齐 MetaCubeX 所有外部输入的版本固定和许可证据。
2. 完成 GeoSite 文件级差异、属性和内容 provenance 审查。
3. 完成 GeoIP Feed 条款审查，确认 DB-IP Lite 署名流程。
4. 实现 manifest schema validator 与 catalog consistency tests。
5. 只有 P0 门禁满足后，才启动受许可约束的 Source 采集器。
