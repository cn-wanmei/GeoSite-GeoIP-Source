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
### 本次目标
实现 Source manifest 基础校验、来源目录唯一性/许可门禁检查和 GitHub Actions 自动测试。

### 实际变更
- 新增 `tools/validate_manifest.py`：校验 Draft 2020-12 schema、file-level manifest 许可门禁、重复 provenance，以及 source catalog 唯一 source_id、许可状态、commit SHA 和 restricted 元数据策略。
- 新增 `tests/test_validate_manifest.py`：覆盖 review/restricted 禁止公开、approved-with-obligations 必须记录义务、catalog 重复 ID、restricted 仅 metadata-only 等场景。
- 新增 `requirements.txt`：声明 jsonschema 依赖。
- 新增 `.github/workflows/validate-manifest.yml`：在相关文件 push/PR 和手动触发时运行校验与单元测试。

### CI 验证
- Workflow Run：52930377467
- 结果：`success`
- Source catalog：16 entries 校验通过。
- JSON Schema：Draft 2020-12 schema 自身检查通过。
- 单元测试：6 项全部通过（6 tests, OK）。
- GitHub Actions 日志确认依赖安装、catalog/schema 校验和 unittest 均成功。
- 运行链接：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52930377467

### 成功项
Manifest validator 和首个 CI 门禁已真实运行成功。当前仓库具备基础的来源目录结构检查和许可证发布限制检查。

### 限制与未完成
- 尚未对真实 file-level manifest 执行批量校验；目前 catalog 是 source-level 登记。
- 尚未下载完整 GeoSite/SRS 文件集合或计算文件 SHA256。
- 尚未实现采集器、内容差异检测、自动 manifest 生成器。
- GeoSite/GeoIP 的完整许可证与来源权利链审查仍未完成。
- Actions 日志有 GitHub runner 对 actions/checkout@v4、setup-python@v5 的 Node 20 弃用提示；当前运行成功，后续应跟踪官方兼容版本。

### 下一步
1. 扩展 source catalog 的结构校验和外部依赖关系检查。
2. 实现 file-level manifest 生成器及 SHA256 计算。
3. 对 v2fly、sing SRS 做可重复的固定 commit 批量采集 dry-run。
4. 在 dry-run 通过且许可状态放行后，再决定是否提交原始文件。
