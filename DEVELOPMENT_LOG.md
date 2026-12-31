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
- 新增 JSON Schema、16 项 source-level 上游登记、Manifest 规范文档。
- Database 新增 Source Manifest 输入契约；Rules 新增 Manifest 许可发布门禁。
- schema 与 catalog 已从 GitHub 回读，均为合法 JSON；catalog 是 source-level 登记，不是 file-level manifest，不包含伪造的文件 SHA256。

## 2026-12-31：Manifest 校验器与 CI 实现
- 新增 `tools/validate_manifest.py`、`tests/test_validate_manifest.py`、`requirements.txt` 和 `.github/workflows/validate-manifest.yml`。
- 校验器检查 Draft 2020-12 schema、文件级许可门禁、重复 provenance、source_id 唯一性、commit SHA 和 restricted metadata-only 策略。
- Workflow Run 52930377467 成功：16 项 source catalog 校验通过，6 项测试通过。

## 2026-12-31：非 Git 官方 Feed 契约修正
### 修正原因
初版 schema 将所有上游都要求为 Git commit/tree SHA，不适用于 Cloudflare、Tor、AWS、Google 等官方 HTTP Feed。不能为非 Git 来源伪造 commit SHA。

### 实际变更
- 扩展 `ref_type`，支持 `live-feed` 与 `url`。
- `commit_sha` 和 `tree_or_blob_sha` 允许为 null；非 Git 来源通过 captured_at、ETag、Last-Modified、下载内容 SHA256 建立快照证据。
- 新增 `tests/test_schema_contract.py`，覆盖非 Git Feed 不使用伪造 commit SHA 的场景。
- Workflow Run 52930595879 成功：16 项 catalog 校验通过，8 项单元测试全部通过。
- 运行链接：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52930595879

### 当前状态
Manifest schema、基础 validator、source catalog 和 CI 均已建立并通过 Actions。仍然只有 source-level catalog，尚无批量 file-level manifest，也没有下载上游规则文件。

### 下一步
1. 扩展外部依赖图和配置解析，固定每个外部 Git 输入的 commit。
2. 实现 file-level manifest 生成器与 SHA256 计算。
3. 对 v2fly 和 sing-geosite 做固定 commit 的只读 dry-run。
4. 完成许可证审核后再决定是否实际归档规则内容。
