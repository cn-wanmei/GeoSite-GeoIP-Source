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


## 2026-12-31：GeoSite file-level Manifest 生成器与只读 dry-run
### 实际实现
- 新增 `tools/build_file_manifest.py`：按 source catalog 固定 commit 调用 Git Trees API，拒绝 truncated tree，按来源选择 v2fly `data/` 与 sing-geosite 两分支根目录 `*.srs`。
- 每个文件生成独立 JSONL provenance 记录，包含 source_id、commit SHA、原始路径、Git blob SHA、文件大小、上游文件链接及继承的许可证审查状态。
- 生成器仅读取 Git tree 元数据，不下载文件内容；Git blob SHA 不冒充 SHA-256，sha256 保持 null / not-yet-collected。
- 所有记录强制 fetch_allowed、retain_allowed、public_distribution_allowed 为 false，直到逐文件许可审查放行。
- 新增单元测试，覆盖 truncated tree 拒绝、路径筛选、stable/unstable 比较和许可门禁；新增 dry-run 规范文档。
### 本轮实时上游核验
- v2fly/domain-list-community master：commit `a54b319844636541ebe75d7b0d35cf390cd631a6`，tree 未截断，`data/` 文件 1,572 个。
- sing-geosite rule-set：commit `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`，tree 未截断，根目录 SRS 文件 2,032 个。
- sing-geosite rule-set-unstable：commit `8faf00604aab4e74f42767c5d8a221d75e1c47c6`，tree 未截断，根目录 SRS 文件 2,032 个。
- stable 与 unstable 文件数量相同，但仍须逐路径比较 blob SHA；数量相同不代表内容相同。
### 验证与限制
- 新增测试尚待 GitHub Actions 实际执行；不预报 CI 成功。
- 本阶段不下载原始文件，不计算内容 SHA-256，也不代表许可证已放行。
### 下一步
1. 将生成器测试纳入 CI 并执行 Actions。
2. 生成三份 file-level JSONL 元数据清单和 stable/unstable 差异报告。
3. 扩展逐文件贡献来源/许可审查；放行前保持内容采集与公开分发关闭。
4. 再评估 GeoIP 上游 file-level 清单，GeoSite 与 GeoIP 分开管理。


## 2026-12-31：file-level Manifest dry-run CI 实际验证成功
- 扩展 `.github/workflows/validate-manifest.yml`：安装依赖后运行单元测试、固定版本 manifest 生成，并上传 JSONL 与 dry-run 报告为 Actions artifact（保留 30 天）。
- GitHub Actions Run `52932967064` 成功，head commit `34ad1b679ddba1d1b94ab43c7dbb143686aed7a1`。
- 单元测试 12/12 通过；Manifest 构建成功生成 3 份逐文件 JSONL，共 5,636 条元数据记录：v2fly 1,572、sing stable 2,032、sing unstable 2,032。
- artifact：`geosite-file-manifest-dry-run`，ID `18316691871`，大小 314,938 bytes，保留 30 天；下载入口：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52932967064/artifacts/18316691871
- 本次构建未下载上游文件内容、未计算 SHA-256、未归档原始文件；所有 file-level 许可策略仍关闭 fetch/retain/public distribution。
- stable/unstable 差异统计另见 `reports/geosite-dry-run-summary.json`，以 Git blob identity 进行比较，不作语义等价判断。


## 2026-12-31：Manifest schema 逐文件验证与 CI 二次确认
- 修正 file-level 记录的 `upstream_default_branch`：不再错误地把当前数据分支名填作仓库默认分支；没有权威默认分支信息时保持 null。
- 新增生成记录对 `source-manifest.schema.json` 的 Draft 2020-12 schema 校验测试。
- GitHub Actions Run `52933122646` 成功，head commit `4da51a8176e120aefe52dc2d3b05772cd873f389`；单元测试 13/13 通过，三个来源的 5,636 条 file-level metadata 再次生成成功并上传 artifact。
- stable/unstable 逐文件比较结果：路径集合完全一致（2,032 个共同路径，无单侧新增/删除）；但 2,032 个共同路径的 Git blob SHA 全部不同，0 个相同。说明两个分支的 SRS 编译文件不能互相覆盖或视为相同快照；该差异是对象级证据，不是内容语义差异解释。
- 生成清单仍是 metadata-only；没有内容下载、SHA-256 计算、长期保留或公开发布。
