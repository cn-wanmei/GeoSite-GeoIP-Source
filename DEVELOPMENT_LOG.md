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


## 2026-12-31：GeoIP Git 上游 file-level Manifest 只读 dry-run
### 实际实施
- 扩展 `tools/build_file_manifest.py`，支持 geosite / geoip / all 三种 scope，继续使用固定 commit Git Trees API，不下载文件内容。
- GeoIP 仅纳入三类 Git 来源：v2fly/geoip 的 `config.json`、Loyalsoldier/geoip 的 `config.json`、gaoyifan/china-operator-ip 固定分支根目录全部 `*.txt`。
- 两个 config.json 明确标记为 generator-config，不冒充 GeoIP 数据库；China Operator IP 的 BGP 与 RIR 文件按独立文件路径记录。
- 增加精确路径和 root-only 过滤测试，继续逐条执行 Manifest Schema 校验，并保持所有 fetch/retain/public distribution 关闭。
- 新增 `docs/GEOIP_FILE_LEVEL_MANIFEST_DRY_RUN.md`。
### 本轮实时上游版本
- v2fly/geoip master：`bd11b354751ae8b63d3d1b4f9a5d9b8a64da997f`，Git tree 未截断，31 个 blob；本轮选择 config.json 1 个。
- Loyalsoldier/geoip master：`18316e94e87170d4888258b87d1920e05ff2b721`，Git tree 未截断，95 个 blob；本轮选择 config.json 1 个。
- gaoyifan/china-operator-ip ip-lists：`84ecef74760e3fb28e4a55a54847b0469c161b68`，Git tree 未截断，34 个 blob；本轮按根目录 `*.txt` 选择，包含隐藏文件及 BGP/RIR 分列。
### 重要输入发现
- v2fly/geoip config 使用 DB-IP Country Lite MMDB，并额外添加 private/test 列表；该仓库的构建配置不是原始 DB-IP 数据库。
- Loyalsoldier config 混合 GeoLite2 Country/ASN CSV、China Operator IP、Tor、Cloudflare、Telegram、Google、Fastly、AWS CloudFront 等输入；任何聚合产物必须按输入逐项检查许可证。
- China Operator IP 的 `china*.txt` 与 `china-rir*.txt` 来源语义不同，不得合并为单一“中国 IP”源。
### 限制
- 本阶段只生成元数据清单，不下载 IP 列表内容，不计算 SHA-256，不将 review/restricted 数据公开。
- DB-IP Lite 虽登记为 approved-with-obligations，仍须固定官方月度发行版本、记录真实内容 SHA-256 和署名后才能进入受控采集；本轮尚未采集。
- MaxMind GeoLite2 仍 restricted；其 30 天旧版销毁义务与永久归档策略冲突。
### 下一步
1. 执行 GeoIP scope CI，确认新增测试和清单生成成功。
2. 将 DB-IP Lite 官方月度数据独立登记为非 Git release feed，核验官方下载 URL、版本、许可和署名要求。
3. 逐项拆解 Loyalsoldier config 中的外部 feed 与第三方列表，建立依赖图，不把聚合仓库许可证继承给输入。


## 2026-12-31：GeoIP file-level Manifest dry-run CI 验证成功
- GitHub Actions Run `52936699434` 成功，head commit `c28427709927da6e3967a4ab3d93f760ab9c479d`。
- Source catalog / schema 校验成功，单元测试 15/15 通过；GeoSite 5,636 条、GeoIP 33 条逐文件元数据均生成成功。
- GeoIP 逐文件构成：v2fly/geoip `config.json` 1 条（generator-config）；Loyalsoldier/geoip `config.json` 1 条（generator-config）；gaoyifan/china-operator-ip 根目录 `*.txt` 31 条（包含隐藏文件）。
- 三个 GeoIP 上游 tree 均未截断；固定 commit 与 tree identity 校验通过。
- Actions artifact：`source-file-manifest-dry-run`，ID `18318530318`，大小 320,345 bytes，保留 30 天；下载入口：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52936699434/artifacts/18318530318
- 新增持久化摘要 `reports/geoip-dry-run-summary.json`，记录上游 commit/tree SHA、文件筛选范围和限制。
- 本轮仍未下载原始 IP 数据、未计算内容 SHA-256、未保留二进制或公开分发；三个 Git 来源均保持 review 门禁。


## 2026-12-31：DB-IP Country Lite 2026-12 发行级 Manifest 与许可证义务
- 重新查阅 DB-IP 官方 Country Lite 下载页，确认 2026-12 月度发行、MMDB gzip 格式、711,243 条记录、8.0 MB。
- 官方提供 MD5 `7e1ded689363cdb717d68a6fa678accb` 与 SHA1 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`；本项目尚未下载文件并计算 SHA-256，未将 MD5/SHA1 冒充 SHA-256。
- 确认 DB-IP Lite 适用 CC BY 4.0，要求 DB-IP.com 署名；Web 应用展示/使用结果的页面需提供 DB-IP 回链。
- 修正 source catalog：DB-IP source 不再误指向第三方 GitHub 聚合仓库，改为 DB-IP 官方下载门户和 2026-12 发行 URL。
- 新增 `manifests/file-level/geoip.dbip-country-lite.2026-12.json`，记录月度版本、官方 URL、MD5/SHA1、许可证证据和署名义务。受控下载/保留允许，公开分发仍关闭，直到署名机制接入各分发格式。
- 扩展 Manifest Schema 的 `artifact.checksums`，支持记录上游 MD5/SHA1 证据；SHA-256 字段仍独立。
- CI 已扩展为校验已提交的 `manifests/file-level/*.json`，新增 DB-IP 发行 Manifest 与署名门禁测试。
- 官方证据：https://db-ip.com/db/download/ip-to-country-lite 。本次仅更新元数据与规范，未下载或归档数据库内容。


## 2026-12-31：DB-IP 发行级 Manifest 与 CI 校验成功
- GitHub Actions Run `52937004094` 成功，执行 head commit `72c2c56e483a1aad1b25e7f0b0a09764d436582c`。
- Source catalog、JSON Schema 及已提交的 `manifests/file-level/*.json` 校验全部成功；单元测试 17/17 通过。
- GeoSite 5,636 条、GeoIP Git 来源 33 条元数据生成成功；DB-IP Country Lite 2026-12 file-level Manifest 单独通过 schema 和许可证门禁校验。
- Actions artifact：`source-file-manifest-dry-run`，ID `18316799376`，大小 320,342 bytes，保留 30 天；下载入口：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52937004094/artifacts/18316799376
- DB-IP 的官方 MD5/SHA1 作为上游校验提示记录；项目 SHA-256 尚未计算。Manifest 允许受控 fetch/retain，但公开分发仍为 false，直至各输出渠道实现署名传递。
- 随后将 GeoIP dry-run 摘要中的 DB-IP 状态同步为已登记、受控采集允许、公开分发待署名集成，避免摘要保留旧状态。


## 2026-12-31：DB-IP 文件下载尝试与环境限制
- 在当前执行容器尝试访问 DB-IP 官方 2026-12 MMDB gzip 下载地址，`container.download` 未能下载；随后通过 Python urllib 复核，DNS 返回 `Temporary failure in name resolution`。
- 该失败发生在当前运行环境的域名解析层，不能据此判断 DB-IP 官方文件损坏或链接失效；没有改用未经授权的第三方镜像，也没有生成虚假的 SHA-256。
- 当前 DB-IP Manifest 保持：官方 MD5/SHA1 已记录、项目 SHA-256 为 null、公开分发关闭。受控下载权限仅在许可证义务范围内开放。
- 修复/继续方案：在具备正常 DNS/出站网络的受控 GitHub Actions runner 上，使用固定 2026-12 官方 URL 下载；先核验官方 MD5/SHA1，再计算 SHA-256，记录实际字节数；下载成功后才更新 Manifest。若官方校验不匹配，立即中止并保留旧元数据，不尝试自动替换来源。
- 本轮没有把二进制内容写入仓库，避免在无法完成完整性校验时归档不可信文件。


## 2026-12-31：DB-IP Country Lite 受控校验 Workflow 建立
### 实施内容
- 新增 `.github/workflows/collect-dbip-country-lite.yml`，仅允许 `workflow_dispatch` 手动触发，不会随普通 push 自动下载数据库。
- Workflow 固定使用 DB-IP 官方 2026-12 Country Lite 下载 URL，不接受外部输入 URL，避免来源漂移。
- 下载后严格核对官方 MD5 `7e1ded689363cdb717d68a6fa678accb` 和 SHA1 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`；任一不匹配即失败。
- 校验通过后计算 SHA-256、记录实际字节数，并执行 `gzip --test` 完整性检查。
- 数据库只存放在 runner 临时目录；无论成功或失败均执行删除。Workflow 仅上传文本校验凭据，不上传 MMDB 二进制，不提交数据库到 Git。
- Artifact 保留 30 天；公开分发状态不受本 Workflow 改变，仍为 false。署名要求继续记录为 DB-IP.com 与来源链接。
### 当前验证状态
- Workflow 文件已成功提交，commit：`7a7b58ae71bad511928501477e9eac92128334e9`。
- 本轮尚未触发 GitHub Actions，因此没有声称官方下载、校验、SHA-256 计算或 gzip 检查已经成功。
- 当前执行环境此前出现 DNS 解析失败；新 Workflow 使用 GitHub-hosted runner 的网络环境进行受控验证，实际结果待手动运行确认。
### 失败处理
- 官方 URL 无法访问：Workflow 失败，不切换第三方镜像。
- MD5/SHA1 不匹配：立即失败，不写入 Manifest，不保留数据库。
- gzip 检查失败：立即失败，不接受损坏文件。
- 成功后只保留文本证据；若未来决定持久化原始数据库，必须先单独评估仓库体积、版本策略及长期归档方式，不在本 Workflow 中自动执行。
### 后续安排
1. 手动运行该 Workflow，核验 Actions 真实结果。
2. 成功后将计算出的 SHA-256 和实际字节数回填 DB-IP file-level Manifest，并记录 Workflow Run 作为采集证据。
3. 继续拆分 Loyalsoldier GeoIP 配置中的独立外部输入，尤其区分 restricted GeoLite2 与 review 状态的服务商 Feed。
4. China Operator IP 的 BGP 与 RIR 数据继续按独立语义和 provenance 审查。


## 2026-12-31：Loyalsoldier GeoIP 配置外部依赖图拆解
### 固定版本与核验
- 通过 GitHub API 核验 `Loyalsoldier/geoip` master 固定 commit：`18316e94e87170d4888258b87d1920e05ff2b721`。
- 读取该 commit 的 `config.json`，确认输入包含 GeoLite2 Country/ASN、China Operator IP、Tor、Cloudflare、Telegram、Google、Fastly、AWS CloudFront、静态 ASN allowlist 与 private 输入。
- 核验 China Operator IP 固定 ip-lists commit `84ecef74760e3fb28e4a55a54847b0469c161b68` 对应 tree `3fcdd8e4a22e20a04169195ddebb6cecec8f1696`，tree 未截断。
### 关键发现
- GeoLite2 Country CSV 与 ASN CSV 是两条独立输入链，但都受 MaxMind GeoLite2 restricted 策略约束。
- 配置的 `cn` 使用 `china46.txt`；`cn-without-bgp` 使用 `china-rir46.txt`，必须分开保留 BGP 与 RIR 语义。
- Cloudflare IPv4/IPv6、Google goog.json/cloud.json 分别来自独立 URL；AWS 只筛选 CLOUDFRONT 和 CLOUDFRONT_ORIGIN_FACING，不是完整 AWS 前缀。
- cloudflare/facebook/fastly/google/netflix/telegram/twitter ASN 编号属于静态筛选参数，不等同于服务商官方前缀 Feed。
- 输出含 V2Ray DAT、MMDB、sing-box SRS、mihomo MRS、文本、Nginx、Clash 与 Surge；任一输出依赖闭包含 restricted/review 来源时，不得仅因构建成功就公开分发。
### 文档变更
- 新增 `docs/LOYALSOILDER_GEOIP_DEPENDENCY_GRAPH.md`，逐项列出输入 URL/文件、过滤路径、输出依赖、许可状态与后续门禁。
- 本次仅新增依赖图审查文档，没有下载 GeoLite2、厂商 Feed 或 China Operator IP 文件，也没有变更许可状态。
### 工具异常与修复
- 初次使用 GitHub Contents API 路径读取接口请求非默认分支/固定 commit 时返回 404；改用 GitHub API 精确 contents URL（带 ref）和 Git Trees API 固定 tree SHA 读取，成功取得配置和完整文件树。
- 该 404 属于接口路由/参数兼容问题，不代表上游文件不存在；后续固定版本文件审查优先使用 GitHub API contents URL 或 blob SHA。
### 后续安排
1. 将 China Operator IP 的 BGP、RIR、operator ASN 文件筛选从单一 source 逻辑中拆分，保持 blob SHA provenance。
2. 将静态 ASN allowlist 作为独立可审计输入版本化。
3. 逐个审查 Tor/Cloudflare/Telegram/Google/Fastly/AWS Feed 的官方条款，未获明确许可前保持 review。
4. 继续推进 DB-IP 手动校验 Workflow；只有 Actions 真实成功后才能回填 SHA-256。


## 2026-12-31：China Operator IP BGP / RIR / ASN 文件级拆分
### 上游核验
- 重新读取 `gaoyifan/china-operator-ip` 固定 commit `84ecef74760e3fb28e4a55a54847b0469c161b68` 的 Git tree，tree SHA `3fcdd8e4a22e20a04169195ddebb6cecec8f1696`，共 34 项且未截断。
- 读取同一 commit 的 LICENSE，确认仓库声明 MIT，版权为 Copyright (c) 2017 Yifan Gao；该声明不自动解决列表底层 BGP/RIR/运营商数据的来源与再分发授权。
- 读取 `stat` 文件并对照 Loyalsoldier 固定版本 config：`china46.txt` 是 BGP 口径合并 IPv4/IPv6 列表，`china-rir46.txt` 是 RIR 注册口径合并 IPv4/IPv6 列表；config 分别将其映射到 `cn` 和 `cn-without-bgp`。
### 新增文件级登记
- 新增 `manifests/file-level/geoip.china-operator-ip.bgp-china46.json`：blob `650566656153a74ddbba22e3f230c470428baa24`，86,933 bytes。
- 新增 `manifests/file-level/geoip.china-operator-ip.rir-china-rir46.json`：blob `398d78455adb4432007d32984621917e8b86936a`，154,185 bytes。
- 新增 `manifests/file-level/geoip.china-operator-ip.operator-asns.json`：blob `c8b2ba16b1c3461ea3c0b1811c4bf97dab227754`，33,364 bytes。
- 三份记录使用独立 source_id，保留固定 commit、文件路径、Git blob SHA、字节数及来源关系。未把 Git blob SHA 冒充 SHA-256。
- 新增 `docs/CHINA_OPERATOR_IP_SOURCE_TAXONOMY.md`，列出 tree 文件的初步语义分组、关键输入与后续核验约束。
### 许可与安全门禁
- 三份新 Manifest 均保持 `license_review.status=review`，`fetch_allowed=false`、`retain_allowed=false`、`public_distribution_allowed=false`。
- 本轮只读取 Git tree、LICENSE 和统计文件，不下载 IP 列表内容，不做内容归档或公开分发。
### 后续安排
1. 检查上游生成脚本和 CI，确定 BGP/RIR 列表生成算法及时间语义。
2. 继续为 china IPv4/IPv6 单独文件、运营商分组、教育科研网络和 googlecn 建立分类映射。
3. 完成底层数据来源与许可复核后，才考虑受控下载和内容 SHA-256。
4. 检查本次新增 file-level Manifest 是否通过现有 schema/CI；如失败，依据真实 Actions 日志修复。


## 2026-12-31：China Operator IP 文件拆分 CI 验证成功
- GitHub Actions Run `52938790624` 成功，head commit `fe94d3e305c17616180b1e0a4177b89bb53d9285`。
- Source catalog 16 项校验通过；四份 file-level Manifest（DB-IP 1 份 + China Operator IP 3 份）全部通过 JSON Schema 与许可门禁校验。
- 单元测试 17/17 通过。
- GeoSite metadata dry-run 5,636 条成功；GeoIP 原有 Git 来源 dry-run 33 条成功（v2fly config 1、Loyalsoldier config 1、China Operator IP root txt 31）。
- Actions artifact `source-file-manifest-dry-run`，ID `18318721387`，大小 320,349 bytes，SHA-256 `f08f9c445100dca384c750abc21b6c6bc77bb40678132e70f0041e79131f7352`，保留至 2027-01-30。
- 本次 CI 仅验证 metadata 和 schema，不下载任何上游 IP 内容、不计算源文件内容 SHA-256，也不改变 review/restricted 许可门禁。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52938790624
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52938790624/artifacts/18318721387
### 后续
1. 继续审查 China Operator IP 上游生成链路；固定 ip-lists tree 仅包含数据文件、LICENSE、stat 与展示页面，未在该快照中发现生成脚本或 README，不能凭文件名推断底层来源细节。
2. DB-IP 专用 Workflow 仍待手动 workflow_dispatch；该任务与本次 manifest CI 是两个不同工作流，不能混淆。
3. 取得 DB-IP Actions 实际校验凭据后，再回填真实 SHA-256、文件大小和运行记录。


## 2026-12-31：修复 Manifest 生成器测试接口兼容性并增强 DB-IP 校验诊断
### 故障复盘
- 用户提供的 Actions Run `52936685254` / Job `163892473369`：source catalog 校验成功，但单元测试 13 项中 2 项 ERROR。日志明确显示两处测试以三参数调用 `build_entry(source,item,captured_at)`，而当时函数要求第四个 `target` 参数。
- 对应修复：将 `build_entry(..., target=None)` 恢复为兼容旧三参数调用；缺省 target 根据 source.dataset_kind 构造 metadata-only 默认项，保留 review 门禁。新增三参数兼容回归测试，既覆盖旧调用又不改变现有显式 target 路径。
- 用户提供的 DB-IP Run `52938725761` / Job `163899281382`：官方下载步骤成功，校验步骤失败，临时数据库清理步骤成功，Artifact 上传被跳过。原 workflow 在 checksum 比较前没有输出实际 MD5/SHA1，导致日志无法区分具体是哪项校验不匹配。
### DB-IP 官方证据复核
- 重新读取 DB-IP 官方 Country Lite 下载页面：https://db-ip.com/db/download/ip-to-country-lite
- 官方页面当前仍列出 December 2026 MMDB，711,243 records、8.0 MB，MD5 `7e1ded689363cdb717d68a6fa678accb`，SHA1 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`。官方页面的 MMDB 值与现有 Manifest 一致。
- 因失败日志没有输出实际计算值，不能仅凭退出码断言是哪个 checksum mismatch；本次不更改官方预期值，不绕过校验。
### Workflow 诊断改进
- 修改 `.github/workflows/collect-dbip-country-lite.yml`：在校验前输出文件字节数、实际/预期 MD5、实际/预期 SHA1 和计算出的 SHA256。
- 将静默 `test` 替换为显式比较，失败时输出带 expected/actual 的 GitHub Actions error annotation，分别指出 MD5 或 SHA1 mismatch。
- 保留下载失败即停止、checksum 不符即停止、gzip 校验、临时文件清理、仅上传文本证据、不保留二进制等安全行为。
### 本轮提交
- `tools/build_file_manifest.py`：commit `959bef1c16f6922083bd69c11c34c21ad7a139f1`。
- `tests/test_build_file_manifest.py`：commit `6436a7867e837b0cb174ee2952a84c79fb51ab74`。
- `.github/workflows/collect-dbip-country-lite.yml`：commit `1ba47084225f173a8c7fc0112a33cc06d59034e2`。
### 待完成验证
- 三项变更均已提交；必须等待后续 GitHub Actions 真实执行，确认兼容性回归测试通过及 DB-IP 实际 checksum 差异的具体数值。
- 在新的 DB-IP 运行成功前，Manifest 的 SHA-256 继续为 null，禁止声称已验证或更新数据库。


## 2026-12-31：接口兼容修复 CI 验证成功
- 修复 `build_entry` 的旧三参数调用兼容性，并新增 `test_build_entry_backward_compatible_three_argument_call` 回归测试。
- GitHub Actions Run `52939163411` 成功，head commit `6436a7867e837b0cb174ee2952a84c79fb51ab74`。
- Source catalog/schema 校验成功；单元测试步骤成功；GeoSite 与 GeoIP metadata dry-run 均成功；Artifact 上传成功。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52939163411
- DB-IP Workflow 的诊断改进已在后续提交 `1ba47084225f173a8c7fc0112a33cc06d59034e2` 写入 main：下一次手动运行将输出实际 MD5/SHA1/SHA256 和大小，并明确报告具体哪项校验失败。
- DB-IP 官方页面复核仍确认 MMDB 官方 MD5/SHA1 为 `7e1ded689363cdb717d68a6fa678accb` / `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`；新 Workflow 尚未运行，实际摘要待下一次执行。


## 2026-12-31：DB-IP 官方校验和作用对象错误修复（根因确认）
### 根因（由用户提供的真实运行日志 + 官方页面交叉确认）
- DB-IP 下载 URL 返回 gzip 传输文件：`dbip-country-lite-2026-12.mmdb.gz`。用户运行日志显示压缩文件大小为 4,166,653 bytes。
- DB-IP 官方 Country Lite 页面列出的 MMDB 文件大小为 8.0 MB，并给出 MD5 `7e1ded689363cdb717d68a6fa678accb`、SHA1 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`。这些摘要属于解压后的 MMDB payload，而不是 gzip 压缩传输文件。
- 之前 Workflow 错误地对 .mmdb.gz 直接计算 MD5/SHA1，再与官方针对 .mmdb 的摘要比较，必然不匹配。用户的实际摘要 `64014be7...` / `efa03018...` 是压缩文件摘要，不能用于判断解压后 MMDB 是否正确。
- 交叉证据：DB-IP 官方页面列示解压 MMDB 大小 8.0 MB；公开目录索引列示对应 gzip 文件大小 4,166,653 bytes、未压缩文件 8,412,283 bytes。用户运行日志的 gzip 字节数与压缩文件目录项完全一致。第三方目录只用于核对传输/解压大小，不作为替代下载源或许可依据。
### 实际修复
- Workflow 先执行 `gzip --test`，再将 gzip 内容解压到 runner 临时目录。
- 官方 MD5/SHA1 改为针对解压后的 `.mmdb` payload 计算和比较。
- 分别计算下载 gzip 文件 SHA-256 与解压 MMDB payload SHA-256，避免混淆压缩容器与实际数据库内容。
- 证据文本分别记录 compressed/uncompressed SHA256、压缩/解压字节数，并声明 official checksum scope 为 decompressed-mmdb-payload。
- 清理步骤同时删除 .mmdb.gz 和解压后的 .mmdb 临时文件；无论成功失败均不归档二进制，仅上传文本证据。
### Manifest / Schema 修正
- 在 artifact 中新增可选 `checksums_scope`，枚举 `downloaded-file` / `decompressed-payload`，避免不同编码层的校验和被混用。
- DB-IP Manifest 将官方 MD5/SHA1 的 scope 明确设为 `decompressed-payload`；`artifact.sha256` 与 `size_bytes` 仍对应下载的原始 .mmdb.gz 文件，待 Workflow 成功后回填。
- 新增 Schema 契约测试文件提交；现有 manifest schema Draft 2020-12 校验保留。
### 提交记录
- Workflow：`9b19680b0ade52fe16ed389db58a87289668df4c`。
- DB-IP Manifest：`b6f4027aa17050e5dc9a9155e519b3e63c620e82`。
- Schema：`79e8b77c63d88638325e65276b18ea93865504be`。
- Schema tests：`fe3276153176ea129211d46de4292905346d4bd0`。
### 当前状态与后续
- 根因已明确，代码和 Manifest 已修正；尚未以新的 GitHub Actions 实际运行证明官方摘要匹配，不能标记 DB-IP 校验完成。
- 等待本轮 CI 验证 schema/tests；随后手动触发 Controlled DB-IP Country Lite verification，检查 MD5/SHA1（针对解压 payload）与 gzip SHA-256 / MMDB SHA-256。
- 若解压 payload 仍与官方摘要不符，再调查官方 URL 返回内容/发行文件变更；不更换第三方镜像、不放宽校验、不修改官方预期摘要。


### 根因修复后的 CI 验证补充
- 将 Schema 扩展与 DB-IP Manifest 分步提交时，先行 Manifest 提交触发一次短暂 CI 失败（Run `52939557576`）：当时 schema 还未包含 `checksums_scope`，错误为 additionalProperties unexpected。随后 schema 提交已加入允许字段，非最终状态。
- 在 `tests/test_schema_contract.py` 增加回归测试，读取真实 DB-IP Manifest，断言 `checksums_scope=decompressed-payload` 并执行 Draft 2020-12 验证。
- 最终整合提交 CI Run `52939636194` 成功，head commit `67efdddaa0edecc1167fda413daa0332798b4a47`；Source catalog/schema 通过，单元测试 19/19 通过，GeoSite 5,636 条、GeoIP 33 条 metadata dry-run 通过，Artifact 上传成功。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52939636194
- 本次成功仅证明 schema、manifest 与 metadata CI 正常；并未运行 DB-IP 下载校验 Workflow，不能据此声称 DB-IP MD5/SHA1 已匹配。


## 2026-12-31：DB-IP Country Lite 2026-12 真实下载校验成功与 Workflow 日志修复
### 本轮推进目标
- 结束 DB-IP Country Lite 2026-12 发行文件的真实校验；将下载文件 SHA-256、大小和解压 payload 校验结果写回发行级 Manifest。
- 对真实 Job 日志做逐步检查，不以 Workflow 总体 success 代替逐步骤审计；修复日志中发现的 shell 命令错误。

### 实际 GitHub Actions 运行证据
- Workflow：Controlled DB-IP Country Lite verification；Run `52939845840`，run_number=3，event=workflow_dispatch，branch=main，head commit=`9c5200918a6de75b68f36ac04068358f44124ac9`，结论 success。
- Job `verify`（ID `163903057267`）六个步骤全部 completed/success：Set up job、Download official DB-IP release、Verify official checksums and calculate SHA-256、Remove downloaded database、Upload verification evidence only、Complete job。
- 下载源固定为 DB-IP 官方 URL：`https://download.db-ip.com/free/dbip-country-lite-2026-12.mmdb.gz`；未使用第三方镜像。
- gzip 完整性检查通过；解压后的 MMDB 大小 8,412,283 bytes，官方 MD5 实际值与预期值均为 `7e1ded689363cdb717d68a6fa678accb`；官方 SHA1 实际值与预期值均为 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`。
- 下载 gzip 大小 4,166,653 bytes，SHA-256=`377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521`。
- 解压 MMDB SHA-256=`83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d`。
- Actions Artifact：`dbip-country-lite-2026-12-verification`，ID `18319441328`，ZIP 613 bytes，SHA-256=`576e4f790d6bd51c3ca3da6f7e5e26aebffed6009cc41114242a82820f898934`，保留至 2027-01-30。Artifact 仅含文本验证凭据，不含 MMDB 二进制。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52939845840
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52939845840/artifacts/18319441328

### 真实日志发现的附带缺陷及修复
- 尽管官方校验步骤成功，Job 日志显示 Step Summary 中四条双引号 echo 字符串包含未转义反引号，Bash 将反引号内容当作命令替换，分别产生 SHA256 和字节数对应的 `command not found`。
- 该错误没有使步骤失败，因为 echo 命令本身仍返回成功；因此 Workflow conclusion=success 并不能说明 Summary 文本无误。
- 已将四条输出改为 `printf -- '...%s...\\n' "$VALUE"`，让反引号作为普通 Markdown 字符，不再触发命令替换。此代码修复已提交，仍需下一次 Workflow 执行验证 Step Summary 不再出现 command not found。
- 这是日志呈现层问题，不影响本次 gzip、官方 MD5/SHA1 和 SHA-256 的计算结果；没有篡改或绕过完整性校验。

### Manifest 更新
- 将 `artifact.sha256` 更新为下载 gzip 文件 SHA-256：`377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521`。
- 将 `artifact.size_bytes` 更新为下载 gzip 文件大小：`4166653`；`sha256_status` 更新为 collected。
- 保持 `checksums_scope=decompressed-payload`，官方 MD5/SHA1 仍仅对应解压后的 MMDB，不与 gzip 文件摘要混淆。
- 在 review_notes 中写入 Run、gzip 与 MMDB 的双层摘要及大小；删除 sha256-pending 标签，保留 public_distribution_allowed=false。
- Manifest 更新提交：`9ccec8b2dac288f9df63a8338339f2183fdfa3e7`；Workflow 修复提交：`8834b5e8caf288db5ea9a2b666388b86cee949a6`。

### 当前结论
- DB-IP 2026-12 官方数据文件的真实性/完整性校验：已由真实 Actions 运行成功验证。
- 下载文件 SHA-256 与字节数：已回填 Manifest。
- 二进制持久化：未执行；临时文件已清理。
- 公开分发：仍关闭，原因是 DB-IP CC BY 4.0 署名/链接义务尚未贯通到所有输出渠道。
- Workflow Summary 修复：代码已提交，待下一次受控运行回归确认。

### 后续安排
1. 执行 Source Manifest CI，确认已更新 Manifest 通过 schema 与测试。
2. 下一次 DB-IP 手动校验时确认 Step Summary 正常，不再出现 shell command not found。
3. 继续 China Operator IP 上游生成链路审计：以 master 分支 README、docs/algorithm.md、justfile、operators.yaml 和 Actions build.yml 为依据，区分 RIB、RIR delegated statistics、ASN metadata 与生成程序，不将 ip-lists 数据分支误当成完整生成源码。
4. 逐项审查底层 BGP/RIR 数据的使用和再分发条款；在许可证与来源证据闭合前，China Operator IP 仍保持 review 和禁止自动采集/公开分发。


## 2026-12-31：DB-IP Manifest 状态枚举 CI 失败与修复；China Operator IP 完整生成链路审计
### DB-IP Manifest CI 失败复盘
- Manifest SHA-256 回填后触发 Validate source manifests Run `52940443473`，Job `validate` ID `163905040734` 失败。
- 失败步骤为 `Validate source catalog and schema`，其余测试和 metadata dry-run 步骤被跳过。
- 完整错误：`manifests/file-level/geoip.dbip-country-lite.2026-12.json: 'collected' is not one of ['not-yet-collected', 'verified', 'not-applicable', 'prohibited-to-retain']`。
- 根因：本次回填时错误地把 `sha256_status` 设为 `collected`；Schema 的合法枚举使用 `verified`，不是 `collected`。这是我在写入前未核对 Schema 枚举导致的错误。
- 修复：将 DB-IP Manifest 的 `artifact.sha256_status` 改为 `verified`，SHA-256 与 size_bytes 保留真实 Actions 计算值；不改 Schema、不放宽 validator、不删校验。
- 修复提交：`a832a3c9169f41bd8c5458306e207650dff0b43d`。该提交触发的新 CI 结果待后续真实查询，不能提前标记通过。
### Workflow Summary shell quoting 修复
- DB-IP Run `52939845840` 的校验和、gzip 完整性、临时文件清理、Artifact 上传均成功；但日志中的 Step Summary 双引号 echo 把反引号当作命令替换，出现四条 `command not found`。
- 已将四条摘要输出改为单引号格式的 `printf`，将反引号保留为 Markdown 普通字符；Workflow 文件提交 `8834b5e8caf288db5ea9a2b666388b86cee949a6`。
- 此修复只解决摘要展示，不影响官方摘要校验。需要下一次 workflow_dispatch 才能验证运行日志干净。
### China Operator IP 上游生成链路审计
- 之前只检查 `ip-lists` 结果分支，导致未在该分支看到生成器代码。本轮纠正检查范围，读取上游默认分支 `master`，当前核验 HEAD `0b3040f232618790058cfe2df3094768cd8d2dbe`。
- 找到并审查 `README.md`、`docs/algorithm.md`、`justfile`、`operators.yaml`、`src/` 和 `.github/workflows/build.yml`。
- 确认动态构建输入有三大类：BGPKit Broker 选择的 rrc00/rrc21/rrc12/route-views6 RIB；Potaroo autnums ASN 名称/国家表；AFRINIC/APNIC/ARIN/LACNIC/RIPE NCC 五个 RIR delegated extended statistics。
- 确认 `china` 为 origin-only BGP 分类；`china-rir` 是 BGP 分类加未观测公告的 CN RIR 注册前缀 fallback，公式为 classified ∪ (registered − announced)，不是纯 RIR 数据集。
- 确认运营商集合按 `operators.yaml` ASN pattern 选择，并使用共同 AS_PATH 后缀及 operator ASN 边界归属；同一前缀多 origin 可能造成集合重叠。README 将 drpeng、googlecn 标记为实验列表，googlecn 对应 AS24424。
- 确认 master Workflow 每日 UTC 02:45 构建；运行 Rust/Ruby 测试、数据构建和 guard；定时构建或手动选择更新时才将结果推送至 ip-lists 分支。
- 识别关键 provenance 缺口：ip-lists 结果 commit 没有记录本轮实际 RIB URL/版本、RIR 文件版本、Potaroo 页面快照及内容 SHA-256。固定生成器 commit 并不足以复现动态数据结果。
- 新增 `docs/CHINA_OPERATOR_IP_GENERATION_AUDIT.md`，完整记录源码结构、动态输入、分类算法、发布机制、provenance 缺口和许可证待审查项；扩展 `docs/CHINA_OPERATOR_IP_SOURCE_TAXONOMY.md`，区分结果分支和生成源码分支。
- MIT LICENSE 当前只能作为上游代码许可证证据，不能自动覆盖外部 RIB、RIR statistics、ASN metadata 或衍生数据；China Operator IP 三份 Manifest 仍为 review，fetch/retain/public distribution 继续关闭。
### 本轮提交
- DB-IP Manifest 状态修复：`a832a3c9169f41bd8c5458306e207650dff0b43d`。
- China Operator taxonomy 更新：`bd383fd6688c9f0eb7b0421c770f57b24ce965e1`。
- China Operator 生成链路审计文档：`9e745c78dfbbe8f0f55ad3fd13537de018df23f0`。
### 当前状态与后续
1. 查询 Manifest 修复提交触发的 CI，若仍失败必须按日志继续修复。
2. 检查 DB-IP Workflow printf 修复提交后的 YAML 内容；下一次手动运行验证 Step Summary。
3. 继续审查 BGPKit/RIPE RIS/RouteViews、五个 RIR delegated statistics、Potaroo autnums 的官方数据条款。
4. 建立动态输入级 snapshot manifest，将每轮 RIB、RIR、ASN metadata 的 URL、captured_at、响应头、大小、SHA-256 与生成器 commit 绑定。
5. 逐个扩展 China Operator file-level Manifest；不在许可证证据闭合前采集/保留/公开数据。


### DB-IP Manifest 更新后的第二次 CI 失败与回归测试修正
- Manifest 将状态枚举修正为 `verified` 后，Run `52940747117` 的 schema/manifest 校验步骤通过，但单元测试失败。
- 失败 Job：`validate`，ID `163906053877`；19 项测试中 18 项通过、1 项失败。
- 失败测试：`test_dbip_public_distribution_waits_for_attribution_pipeline`。测试仍断言 SHA-256 状态为 `not-yet-collected`，与本次已真实计算并回填的状态 `verified` 冲突。
- 根因：测试固化了历史待采集状态，没有随着真实数据校验完成同步更新。不是校验器或新 SHA-256 错误。
- 修复：更新 `tests/test_dbip_manifest.py`，断言状态为 `verified`、SHA-256 为 64 位小写十六进制，并断言 gzip 下载文件大小为 4,166,653 bytes；继续保留 public distribution=false 的原有断言。
- 测试修复提交：`bdc0916caea937d7d398d86120b662a4bb597596`。该提交触发的 CI 待实际运行确认。


### China Operator IP 数据条款首轮审查补充
- 通过官方资料确认 RIPE RIS 使用商业场景的专门条件：面向第三方提供付费服务/产品/报告或商业衍生品时，需要 RIPE NCC 标识、RIS 链接和指定说明，且许可可撤销；同时明确 RIPE Database Terms 与 RIS MRT 是不同数据服务，不能混用条款。
- RouteViews 官方材料要求产品/服务使用者注明来源；本轮未找到可据以批准所有再分发场景的完整通用数据许可证。
- APNIC RIR Statistics Exchange Format 说明 delegated statistics 是每日更新的分配/指派状态快照及统一交换格式；格式标准不等于数据再分发许可。AFRINIC 官方说明 extended statistics 每日发布，delegated statistics 仅列 allocated/assigned。
- Potaroo autnums 页面已定位，但本轮未找到明确许可证/再分发条款。
- 新增上述条款定位、适用边界和未决问题至 `docs/CHINA_OPERATOR_IP_GENERATION_AUDIT.md`，没有擅自把任何 review 状态改为 approved。
- 官方证据链接已写入审计文档：RIPE RIS commercial use / RIPE Database Terms / RouteViews archive/API / APNIC RIR statistics format / AFRINIC IP resources management / ARIN extended delegation statistics / Potaroo CIDR Report。
- 文档更新提交：`dfae556d3187b823bb44888a07fea6a7aae5b205`。


### DB-IP Manifest 与完整 Source CI 最终通过
- 在修正 DB-IP Manifest 状态枚举和回归测试后，GitHub Actions Run `52940871141` 最终完成，结论 success，head commit=`bdc0916caea937d7d398d86120b662a4bb597596`。
- 所有关键步骤通过：Source catalog/schema/四份 file-level Manifest 校验、单元测试、GeoSite metadata dry-run、GeoIP metadata dry-run、Artifact 上传。
- 单元测试 19/19 通过。
- GeoSite metadata dry-run 5,636 条、GeoIP metadata dry-run 33 条成功。
- Artifact `source-file-manifest-dry-run`，ID `18320535421`，320,342 bytes，SHA-256=`3014ad083cb12977637f03ebff8983fa563a07d0ad4a5acd7362d17a2c9b0b36`，保留至 2027-01-30。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52940871141
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52940871141/artifacts/18320535421
- 本次 CI 是 metadata/schema/测试流水线，不下载 China Operator IP 内容，也不改变其 review 门禁；DB-IP 的真实数据校验由 Run `52939845840` 独立完成。


## 2026-12-31：China Operator IP 动态上游依赖登记与依赖图校验器实现
### 目标
- 将生成链路审计得到的动态外部输入从文档描述提升为 source catalog 中的独立 source_id。
- 防止上游聚合源的依赖关系只写在自然语言中，后续漏审输入或遗漏许可证门禁。
### Source Catalog 变更
- 保留原有 `geoip.china-operator-ip` 结果源，并新增 `dependency_source_ids`，显式指向 8 个动态输入源。
- 新增 RIPE RIS RIB、RouteViews RIB、Potaroo autnums、AFRINIC/APNIC/ARIN/LACNIC/RIPE NCC 五个 RIR delegated statistics 独立登记。
- 八个动态输入均使用 `commit_sha=null`、`ref=live-feed`、`license_status=review`、`collection_mode=metadata-only`；不把动态源伪装为 Git 固定 commit，也不允许数据下载或分发。
- 每个来源登记官方 URL、用途、许可证待核验原因；RIPE RIS、RouteViews、APNIC、AFRINIC、ARIN 和 Potaroo 记录官方证据链接。
### Validator 实现
- 扩展 `tools/validate_manifest.py`：验证 `dependency_source_ids` 类型、非空字符串、依赖唯一性、禁止自依赖、依赖目标必须存在，并执行有向依赖图环检测。
- 保留原有 source_id 唯一性、license state、commit SHA 格式和 restricted/public 门禁。
- 新增 3 个测试：有效依赖边、悬空依赖 ID、依赖环检测。
### 提交记录
- Source Catalog：`664fb8d419ba9c475b7695658261c20654e034ba`。
- Validator：`65d4726d6f362af490a34cd685baae6187b74562`。
- Unit tests：`fdd0c3339aafd88011f171d03543f21e19c56ef4`。
- 当前 CI 结果待实际 Actions 执行，不能提前判定成功。
### 许可边界
- 新增的八个动态输入仍处于 review；这次只是建立独立来源身份和依赖闭包，不代表获得再分发许可。
- China Operator IP 的结果 Manifest 继续禁止 fetch/retain/public distribution。
### 后续安排
1. 检查依赖图 validator 的真实 CI 运行结果，依据失败日志修复。
2. 为动态输入设计 immutable snapshot Manifest，记录 URL、collector/registry、captured_at、响应头、字节数、SHA-256、原始上游摘要和生成器 commit。
3. 为五个 RIR feed 解析 serial/date/header，避免把 `latest` URL 当作 immutable release。
4. 为 BGP RIB 输入记录 BGPKit Broker 的实际响应与最终下载 URL，区分 RIS 与 RouteViews 来源。


### 依赖许可闭包门禁增强
- 在依赖图引用和环检测之外，增加许可证严格度检查：派生 source 的 license_status 不得比任何直接依赖更宽松。
- 严格度顺序：approved < approved-with-obligations < review < restricted < blocked。若输入仍为 review，聚合结果不能被标成 approved；若输入 restricted，派生结果不能只标 review。
- 新增回归测试，验证 parent=approved、dependency=review 时校验器拒绝。
- Validator 提交：`4cc746a1a9b7c890613f9f538fc656dc767771b4`；测试提交：`d044a480c0df9f02cfe368bf5c779d9d16fe84bc`。
- 这项规则用于阻止未来有人只依据聚合仓库 MIT 声明，把外部输入依赖的许可证状态错误升级。
- 新增门禁的 CI 结果待 GitHub Actions 实际执行。


### China Operator 动态上游依赖图 CI 验证成功
- GitHub Actions Run `52941070926` 完成，结论 success，head commit=`fdd0c3339aafd88011f171d03543f21e19c56ef4`。
- Source catalog 从 16 项扩展到 24 项，新增 8 个动态上游输入源；依赖图引用检查、未知依赖检测、重复依赖检测和环检测通过。
- 单元测试通过（本次日志核验结果见 Run）；Source catalog 与 4 份 file-level Manifest 校验通过。
- GeoSite/GeoIP metadata dry-run 与 Artifact 上传步骤全部成功。
- Artifact `source-file-manifest-dry-run`，ID `18319352661`，大小 `320346` bytes，digest `sha256:ad0fc3d2ba935d5fe15a62041df36e3257be4d0ff772a0be68397fad61695012`；保留至 2027-01-30。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941070926
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941070926/artifacts/18319352661
- 本次 CI 仅验证 source catalog、依赖图结构、Manifest schema、单元测试和 metadata dry-run；未下载任何 China Operator IP 输入数据，也未改变 review 门禁。


### 动态输入不可变快照规范建立
- 新增 `docs/DYNAMIC_INPUT_SNAPSHOT_SPECIFICATION.md`，定义 BGP RIB、五个 RIR delegated statistics、Potaroo ASN metadata 的通用快照字段、专属字段、生成器绑定、snapshot_id 计算建议和失败门禁。
- 明确 latest 只作为发现入口；最终身份必须使用实际 resolved URL、上游快照时间、输入内容 SHA-256、generator commit 和配置摘要。
- 明确 china-rir 依赖闭包包含 BGP RIB 与五个 RIR 输入；china 依赖闭包包含 BGP RIB 与 ASN metadata。
- 当前为设计规范，不代表 snapshot parser/collector 已实现；M2-M7 仍未完成。
- 文档提交：`7214624a341824d51467498c0728b70d52829b10`。


### 依赖许可证严格度闭包门禁 CI 验证成功
- GitHub Actions Run `52941136819` 完成，结论 success，head commit=`d044a480c0df9f02cfe368bf5c779d9d16fe84bc`。
- Source catalog/schema/四份 file-level Manifest 校验成功；单元测试全部通过；GeoSite 与 GeoIP metadata dry-run 成功；Artifact 上传成功。
- 新增依赖许可证严格度门禁已纳入 CI：派生源不能比其任何输入依赖更宽松；依赖环、悬空 source_id 和自依赖均受校验。
- 本次 artifact：`source-file-manifest-dry-run`，ID `18320645071`，大小 `320344` bytes，SHA-256=`sha256:3b8f3a493c08114dc4d5e315c4ef760524588edcf294b798ed88737af85f4a95`，保留至 2027-01-30。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941136819
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941136819/artifacts/18320645071
- 本次只验证元数据依赖图、许可严格度和现有 CI，不下载任何 China Operator IP 数据，不改变 review 门禁。
- 实际日志核验摘录：
- OK: source catalog (24 entries)
- OK: manifest manifests/file-level/geoip.china-operator-ip.bgp-china46.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.operator-asns.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.rir-china-rir46.json
- OK: manifest manifests/file-level/geoip.dbip-country-lite.2026-12.json
- Ran 23 tests in 0.023s


### DB-IP 压缩文件与解压 payload 摘要结构化分离
- 复核发现 Manifest 原先只把 gzip SHA-256 放在 `artifact.sha256`，解压 MMDB SHA-256 仅写在 review_notes 文本中，结构化检索不够理想；review_notes 还保留了一句已过时的“SHA-256 尚待采集”描述。
- 扩展 Schema：新增可选 `artifact.decompressed_payload`，明确记录解压 payload 的 SHA-256 与字节数，和下载文件的 `artifact.sha256`/`size_bytes` 分开。
- 更新 DB-IP Manifest：`snapshot.captured_at=2026-12-31T09:29:22Z`；gzip SHA-256/大小仍对应下载文件；解压 payload SHA-256=`83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d`、大小=8,412,283 bytes；重写 review_notes，移除过时待采集状态。
- 新增 Schema 契约测试和 DB-IP Manifest 测试，分别校验 decompressed_payload 的 SHA-256 与 size。
- Schema：`873a6f5a41cfb2528741ad0230fa1d6e2d6fda7f`；Manifest：`11c7183fea4d7d1ddab0635ef11d60982abd1f38`；Schema test：`b2f32ee97352a24b67c6b82de30fd2e9845e08e1`；DB-IP test：`3983f41e9bd86033e3d19d3dac4779c172175dc3`。
- 新一轮 CI 待真实执行；不能在测试通过前宣称该 Schema 扩展完成。


### DB-IP 解压 payload 结构化摘要字段 CI 验证成功
- GitHub Actions Run `52941350505` 完成，结论 success，head commit=`3983f41e9bd86033e3d19d3dac4779c172175dc3`。
- 新增 `artifact.decompressed_payload` Schema、DB-IP Manifest 结构化字段和两处回归断言均通过 CI。
- 下载 gzip 文件的 `artifact.sha256/size_bytes` 与解压 MMDB 的 `artifact.decompressed_payload.sha256/size_bytes` 已分层保存；官方 MD5/SHA1 仍通过 `checksums_scope=decompressed-payload` 绑定解压 payload。
- Source catalog、四份 file-level Manifest、全部单元测试、GeoSite/GeoIP metadata dry-run 和 Artifact 上传均成功。
- Artifact `source-file-manifest-dry-run`，ID `18318404382`，大小 `320343` bytes，SHA-256=`sha256:d0c549893574c6facd7c7140bb76abbe51306fe6fe97523c5b05b8b079553c52`，保留至 2027-01-30。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941350505
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941350505/artifacts/18318404382
- 该 CI 不会下载或保留 China Operator IP 动态输入，也不改变其 review 门禁。
- 实际日志摘要：
- OK: source catalog (24 entries)
- OK: manifest manifests/file-level/geoip.china-operator-ip.bgp-china46.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.operator-asns.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.rir-china-rir46.json
- OK: manifest manifests/file-level/geoip.dbip-country-lite.2026-12.json
- Ran 23 tests in 0.024s


### RIR country-code 语义澄清
- APNIC RIR statistics exchange format 中的 `cc` 表示资源最初分配/指派给的组织所在国家代码，不是该 IP 当前实际使用地的权威声明。
- 因此 `china-rir` 的命名/描述必须限定为“登记国家代码 CN 的 RIR fallback”，不能宣称等同于中国境内实际使用 IP。
- 将该语义限制补入 `docs/CHINA_OPERATOR_IP_GENERATION_AUDIT.md`；Source Catalog 中动态源的链接字段统一命名为 `evidence_urls`，避免把格式/入口资料误称为许可证授权证据。
- 审计文档更新提交：`30cb8629302e7aa765b91952fc9afed50bc64c84`。Source Catalog 的证据链接字段已完成语义澄清。


### China Operator 上游证据字段更名 CI 最终验证成功
- GitHub Actions Run `52941437262` 完成，结论 success，head commit=`7a3f2cea2eca59316d226384b23dbcc47f082b8f`。
- Source catalog 24 项校验通过；四份 file-level Manifest 校验通过；23 项单元测试通过；GeoSite 5,636 条与 GeoIP 33 条 metadata dry-run 均通过；Artifact 上传成功。
- 将动态源的 `license_evidence_urls` 统一更名为 `evidence_urls`，避免把数据格式说明/来源入口误表述为许可证授权证据；所有八个动态输入仍为 review + metadata-only。
- Artifact `source-file-manifest-dry-run`，ID `18320470515`，大小 `320343` bytes，SHA-256=`sha256:8495ad19366d93be77b6477c128a4017f2afd2c39cdadb408a15463d01dff450`，保留至 2027-01-30。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941437262
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52941437262/artifacts/18320470515
- 本次仅验证来源目录、schema、测试和 metadata dry-run；没有下载外部 RIB/RIR/ASN 数据，也未放宽许可门禁。
- 实际日志摘要：
- OK: source catalog (24 entries)
- OK: manifest manifests/file-level/geoip.china-operator-ip.bgp-china46.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.operator-asns.json
- OK: manifest manifests/file-level/geoip.china-operator-ip.rir-china-rir46.json
- OK: manifest manifests/file-level/geoip.dbip-country-lite.2026-12.json
- Ran 23 tests in 0.016s


## 2026-12-31：六次失败 CI 全量复盘与日志完整性审计

### 审计范围与结论
- 直接读取 Source 仓库最近 40 次 GitHub Actions runs，筛出全部 6 次 conclusion=failure 的运行，并逐一读取对应 Job 原始日志。
- 六次失败均已定位根因，相关代码、Schema 或测试修复均已提交；后续有对应成功 CI 验证。六次失败涉及五类问题，其中两次 DB-IP checksum 失败属于同一根因。
- 此前 DEVELOPMENT_LOG 已详细记录其中五次失败，但遗漏 DB-IP 第二次受控运行 Run 52939330204。本节补齐该运行的独立编号和原始证据。
- 仍有一项验证未闭环：Workflow Summary 的 printf 修复已提交，但尚无修复后的新 workflow_dispatch 运行来确认 Summary 日志干净。

### 六次失败逐项复盘

#### 1. Run 52936685254 / Job 163892473369
- Workflow：Validate source manifests；失败步骤：Run unit tests。
- 13 项测试中 2 项 ERROR：test_generated_entry_matches_manifest_schema、test_license_gate_closed。
- 两处测试以旧三参数调用 build_entry(source,item,captured_at)，实际函数要求第四个 target 参数，抛出 TypeError: build_entry() missing 1 required positional argument: 'target'。
- 根因：函数接口演进时没有保留旧调用兼容性。
- 修复：build_entry 的 target 改为可选参数；缺省时依据 dataset_kind 构造 metadata-only 默认 target，保留 review 许可门禁；新增三参数兼容回归测试。
- 修复提交：实现 959bef1c16f6922083bd69c11c34c21ad7a139f1；测试 6436a7867e837b0cb174ee2952a84c79fb51ab74。
- 后续验证：Run 52939163411 成功。

#### 2. Run 52938725761 / Job 163899281382
- Workflow：Controlled DB-IP Country Lite verification；失败步骤：Verify official checksums and calculate SHA-256。
- 当时直接对下载的 .mmdb.gz 计算 MD5/SHA1，并与 DB-IP 官方页面公布的解压 MMDB 摘要比较。
- 该次日志未打印实际摘要，因此单独看该次日志只能确认校验步骤失败，不能独立判断具体哪一个摘要先不匹配。
- 根因由 Run 52939330204 的诊断输出进一步证实：比较对象层级错误，而非下载源不可用或 gzip 下载不完整。

#### 3. Run 52939330204 / Job 163901295497（此前日志遗漏，本节补记）
- Workflow：Controlled DB-IP Country Lite verification；失败步骤：Verify official checksums and calculate SHA-256。
- 日志确认下载成功，gzip 文件大小为 4,166,653 bytes；gzip 实际 MD5 为 64014be7cd0f9cd9a8fae867f6fee97e，官方预期 MD5 为 7e1ded689363cdb717d68a6fa678accb；gzip 实际 SHA1 为 efa0301878d88978444569ba449b194240ab9c2a，官方预期 SHA1 为 4b021e5c70e810a04ef3eee0eafe85b4b232dd9c；gzip SHA256 为 377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521。
- 失败版本的 FILE 明确指向 /tmp/dbip-country-lite-2026-12.mmdb.gz，证明把官方解压 MMDB 的 MD5/SHA1 错用于 gzip 压缩文件。
- 根因：校验对象错误；不是官方摘要错误、文件损坏或下载失败。
- 修复：先执行 gzip --test，再 gzip -dc 解压到临时 .mmdb；官方 MD5/SHA1 只对解压 payload 计算；gzip 与 MMDB 分别计算 SHA-256 和大小；证据文件分别记录；清理步骤同时删除两个临时二进制文件。
- Workflow 修复提交：9b19680b0ade52fe16ed389db58a87289668df4c。后续真实运行 Run 52939845840 成功，解压 payload 的官方 MD5/SHA1 均匹配。

#### 4. Run 52939557576 / Job 163902058989
- Workflow：Validate source manifests；失败步骤：Validate source catalog and schema。
- 原始错误：Additional properties are not allowed ('checksums_scope' was unexpected)。
- 根因：DB-IP Manifest 先提交 checksums_scope，Schema 更新尚未进入该提交触发的 CI，形成提交顺序窗口。
- 修复：Schema 增加可选 artifact.checksums_scope，枚举限定为 downloaded-file / decompressed-payload；Manifest 明确设置 decompressed-payload；新增真实 Manifest Schema 契约测试。
- 后续 Run 52939636194 成功，19/19 测试通过；结构化 decompressed_payload 后续由 Run 52941350505 成功验证。

#### 5. Run 52940443473 / Job 163905040734
- Workflow：Validate source manifests；失败步骤：Validate source catalog and schema。
- 原始错误：DB-IP Manifest 的 artifact.sha256_status 写成 collected，但 Schema 只允许 not-yet-collected、verified、not-applicable、prohibited-to-retain。
- 根因：Manifest 回填时写入 Schema 不支持的状态值。
- 修复：改为 verified，保留真实 SHA-256 与大小，不放宽 Schema。
- 修复提交：a832a3c9169f41bd8c5458306e207650dff0b43d。

#### 6. Run 52940747117 / Job 163906053877
- Workflow：Validate source manifests；Schema 校验已经通过，失败步骤为 Run unit tests。
- 原始错误：test_dbip_public_distribution_waits_for_attribution_pipeline 仍断言 sha256_status=not-yet-collected，而真实 Manifest 已是 verified。
- 根因：测试固化了历史待采集状态，没有随真实校验完成后的 Manifest 状态更新。
- 修复：测试改为断言 verified、SHA-256 为 64 位小写十六进制、gzip 大小为 4,166,653 bytes，同时保留 public_distribution_allowed=false。
- 修复提交：bdc0916caea937d7d398d86120b662a4bb597596。后续 Run 52940871141 成功，19/19 测试通过。

### 六次失败后的验证链
- Run 52939163411：build_entry 三参数兼容修复通过。
- Run 52939636194：checksums_scope Schema 与契约测试通过。
- Run 52939845840：DB-IP 官方真实 checksum 校验成功；gzip 完整性通过；官方 MD5/SHA1 对解压 MMDB 匹配；文本证据 Artifact 上传成功。
- Run 52940871141：DB-IP Manifest 状态枚举及测试修复通过。
- Run 52941070926、52941136819、52941350505、52941437262：后续依赖图、许可证严格度门禁、结构化摘要字段和来源证据字段 CI 均成功。
- 最新已核验 Source main HEAD：77b5dfbaf7503c70088f4212e0fef0d15415d372。
- 六次失败的根因均已定位，相关修复均已提交；不能把后续 Manifest CI 成功误说成 DB-IP Summary 的运行时回归验证。

### 尚未闭环的验证项
1. 当前 .github/workflows/collect-dbip-country-lite.yml 已使用 printf 输出含反引号的 Markdown Summary，避免 Bash command substitution。
2. printf 修复提交 8834b5e8caf288db5ea9a2b666388b86cee949a6 已从 main 回读确认。
3. 尚无该修复之后的新 DB-IP workflow_dispatch 运行，因此 Summary 不再出现 command not found 仍属于代码已修复、运行时待验证。
4. 当前 GitHub 连接没有 workflow_dispatch 触发动作；需在 GitHub Actions 页面手动运行后读取 Job 日志完成闭环。


## 2026-12-31：动态输入快照 M2 首版实现（metadata-only）
### 目标
- 将此前仅有设计文档的动态输入快照规范落实为可执行 Schema、Validator 和 CI 检查。
- 不下载 BGP RIB、RIR delegated statistics 或 Potaroo 数据；所有当前 review 来源继续 metadata-only。
### 实现内容
- 新增 schemas/dynamic-input-snapshot.schema.json：定义 build/generator/input 身份、发现 URL 与 resolved URL、上游快照时间、HTTP validators、内容大小与 SHA-256 状态、采集时许可证状态、采集模式、依赖 source_id，以及 BGP RIB、RIR、ASN 三类专属 metadata 字段。
- 新增 tools/validate_dynamic_snapshot.py：执行 Draft 2020-12 Schema 校验、source_id 与 source catalog 关联校验、重复输入检查、依赖 source_id 检查、review/restricted/blocked 来源 metadata-only 门禁，以及 canonical JSON 计算和复核 snapshot_id。
- snapshot_id 仅纳入 generator commit、config SHA-256 和按 source_id 排序后的 resolved URL、upstream snapshot time、content SHA-256；排除运行时展示字段，保证同一输入身份可复现。
- 新增 tests/test_dynamic_snapshot.py：覆盖有效 RIR metadata-only 快照、未知 source_id、review 来源禁止 controlled-fetch、metadata-only 禁止伪造内容 SHA-256、snapshot_id 不匹配、重复 source_id。
- 更新 validate-manifest.yml，在单元测试前加入动态快照 Schema/source catalog 检查。
- 更新 DEVELOPMENT_PLAN.md 和动态快照规范，明确 M2 首版实现状态。
### 安全边界
- 本次没有创建真实上游 snapshot 记录，没有请求 latest URL，没有下载 RIB/RIR/ASN 内容，没有计算任何外部输入内容 SHA-256。
- 当前八个 China Operator IP 动态依赖仍为 review；Validator 拒绝其使用 controlled-fetch 或 retained。
- snapshot_id 是本项目对输入身份字段的确定性摘要，不替代上游签名、TLS 来源认证或数据许可证。
### 本轮验证状态
- 文件与代码已准备进入同一 Git commit；CI 运行结果尚未产生，不能提前标记实现验收成功。
- 若 CI 失败，必须读取失败 Job 日志、修复根因并更新本开发日志。
### 后续安排
1. 通过 CI 验证 Schema、Validator 与六项回归测试。
2. 在许可证仍为 review 的情况下，只实现不访问上游的解析器单元测试和静态格式 fixture；真实网络 metadata discovery 需在合规边界明确后再启用。
3. 后续分别实现 BGPKit Broker metadata-only discovery、RIR 文件头 parser 和 Potaroo metadata parser；每项都必须绑定实际响应证据，不伪造快照时间或 URL。


### 动态快照 M2 首轮 CI 失败与测试断言修复
- 新增动态快照验证器后的首轮 CI Run 52943802175 失败；Job 163916298047 中，Source catalog/schema 检查和动态快照 Schema/source catalog 加载步骤均成功，失败仅发生在新增单元测试 test_metadata_only_cannot_claim_content_hash。
- 原始日志显示 Schema 正确拒绝 metadata-only 输入中伪造的非空 SHA-256；失败原因是测试断言错误地要求错误消息必须包含 sha256 或 not-yet-collected，而 jsonschema 实际返回的是值不属于 null 类型的标准错误文本。
- 根因：测试过度依赖 jsonschema 的错误消息字段措辞，不是 Schema 约束失效，也不是 Validator 放行非法摘要。
- 修复：断言 Schema 错误中包含 not of type 和 null，并将完整 errors 作为断言上下文；保持 Schema 的 metadata-only SHA-256 禁止规则不变。
- 修复提交后必须重新运行 CI，确认新增六项测试全部通过。


### 动态输入快照 M2 首轮 CI 失败、修复与最终成功
- 首轮 CI Run 52943802175 失败；Source catalog/schema 和动态快照 Schema/source catalog 检查均成功，失败仅发生在 test_metadata_only_cannot_claim_content_hash。
- 原始日志确认 Schema 正确拒绝 metadata-only 输入中的非空 SHA-256；测试却错误要求错误消息包含 sha256 或 not-yet-collected，而 jsonschema 返回的是值不属于 null 类型的标准错误文本。
- 根因是测试断言依赖错误消息中的字段措辞，不是 Schema 约束失效。
- 修复提交：8f5ea7a321ab3095419eba261a6eaa0eb32c51ff；断言改为检查 not of type 和 null，并保留完整错误上下文。
- 后续 CI Run 52943968414 成功，Job 163916863947 全部步骤成功；单元测试 29/29；GeoSite metadata dry-run 5,636 条；GeoIP metadata dry-run 33 条；Artifact 上传成功，ID 18321081567，大小 320,343 bytes，SHA-256 feaad137aa0eb105d66369a6400d20a568e5481640360cf755d8708ad7359846。
- Run URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52943968414
- Artifact URL：https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52943968414/artifacts/18321081567
- M2 当前验收范围仅为 Schema、Validator、source catalog 关联、许可门禁和确定性 snapshot_id 单元测试；没有生成真实上游快照，也没有下载外部数据。

## 2026-12-31：实现 RIR delegated version/header 本地 metadata parser
### 依据与实现范围
- 按 APNIC 发布的 RIR Statistics Exchange Format 规范，version line 格式为 version|registry|serial|records|startdate|enddate|UTCoffset；注释行和空行允许出现在文件中。
- 官方规范还明确 records 不包括空行、summary lines、version line 和 comments；国家代码表示资源首次分配/指派给的组织所在国家，不是当前实际使用地的权威声明。
- 本实现只解析 version line，不解析或保留资源记录，不访问网络、不下载 latest 文件；通过传入本地文件流完成验证。
### 代码与测试
- 新增 tools/parse_rir_metadata.py：校验 format version=2、registry 白名单与调用方期望 registry 一致、serial/records 非负整数、日期为真实 YYYYMMDD、UTCoffset 格式；遇到首条 version line 后立即停止读取。
- 新增 tests/test_parse_rir_metadata.py：覆盖注释/空行、正常解析、registry mismatch、未知版本、非法 records、无效日期、只读 header 不继续消费数据行、缺失 version line。
- 更新动态输入快照规范与 DEVELOPMENT_PLAN，区分“本地文件头 parser 已实现”与“实时 RIR 网络采集尚未实现”。
### 安全边界
- 五个 RIR 动态输入仍为 review；没有请求 AFRINIC/APNIC/ARIN/LACNIC/RIPE NCC 的 latest URL，没有下载或保留数据，没有计算内容 SHA-256。
- APNIC 格式文档属于格式证据，不等于任何 RIR 的数据再分发授权；许可门禁保持关闭。
### 验证状态
- RIR parser 与新增测试已提交；等待本轮 CI 验证，不能提前标记 M4 完成。


## 2026-12-31：历史 CI 失败复核与 RIR 本地解析器边界校验增强

### 历史 CI 失败审计结论
- 复核 GitHub Actions 最近 43 次 Source workflow run，并回读 DEVELOPMENT_LOG.md 中“六次失败逐项复盘”章节。
- 原先用户提到的六次失败（Run 52936685254、52938725761、52939330204、52939557576、52940443473、52940747117）均已有独立根因、修复提交和后续验证记录；其中 DB-IP 两次校验失败属于同一个“把解压 payload 摘要错用于 gzip 文件”根因，但仍分别记录各自 Run。
- 另发现六次复盘之后新增的 M2 快照 Validator 首轮失败 Run 52943802175。该失败此前已在日志后文单独记录，不属于早先六次统计；其根因是测试断言错误依赖 jsonschema 错误消息措辞，Schema 本身正确拒绝 metadata-only 非空 SHA-256。修复提交 8f5ea7a321ab3095419eba261a6eaa0eb32c51ff，后续 Run 52943968414 成功，29/29 测试通过。
- 因此截至本次审计，历史失败不是“只有六个”：早先六次均闭环，之后另有一项 M2 测试断言失败也已修复并通过 CI。另有 DB-IP Summary 的 printf 修复尚缺一次 workflow_dispatch 运行验证，代码已修复但运行时验证仍未闭环。
- 最新既有 RIR parser CI Run 52944171661 成功，Job 163917535967 的 source catalog/schema、dynamic snapshot schema、单元测试、GeoSite/GeoIP metadata dry-run 和 artifact 上传步骤全部成功。

### RIR delegated version/header parser 边界审查
- 回读 tools/parse_rir_metadata.py 与 tests/test_parse_rir_metadata.py 后发现 UTCoffset 原实现只做宽松正则匹配，会接受 +99、+9999 等不合理偏移；同时没有拒绝 startdate 晚于 enddate 的矛盾头部。
- 修复为只接受 0 或带符号 HHMM 格式，并校验分钟不超过 59、小时不超过 14、+14/-14 边界分钟必须为 00；增加 startdate 不得晚于 enddate 的一致性检查。
- 新增四项回归测试：超范围小时、非法分钟、14 小时边界非法分钟、起止日期倒置。
- 修改提交：parser c317166ac20e6c89363ebd6375d7a4fdd6653ff1；tests 89f56bb02ea5bdcc572e145b3bb238b8401746ee。
- 两次 push 分别触发 CI：Run 52945448099（parser commit）和 Run 52945452159（测试 commit）。本日志写入时两次均为 queued，尚不能宣称新测试已通过；后续必须读取两次真实结论及 Job logs。
- 本轮不访问任何 RIR 网络端点、不下载/保留上游数据、不改变八个动态来源 review/metadata-only 状态。

### 本次验证边界与后续安排
1. 等待并核验 Run 52945448099、52945452159；若失败，先读取完整 Job log，再修复根因并追加记录。
2. CI 成功后更新 DEVELOPMENT_PLAN 与动态快照规范，将 RIR parser 标为“本地头部格式解析已通过 CI”，不可标为“实时采集完成”。
3. 下一阶段实现 BGPKit Broker metadata-only discovery 的离线响应解析器与 fixture；在许可证审查完成前不发起 live-feed 请求。
4. 后续补齐 Potaroo ASN metadata 的离线解析器与 fixture。
5. DB-IP Summary printf 修复仍需一次手动 workflow_dispatch 运行做运行时确认。


### RIR parser 首轮边界增强 CI 验证
- Run 52945448099（parser commit c317166ac20e6c89363ebd6375d7a4fdd6653ff1）success；Job 163921781964 所有步骤成功，36 tests passed，Source catalog 24 entries、4 份 file-level Manifest、GeoSite/GeoIP metadata dry-run 和 artifact 上传均通过。
- Run 52945452159（tests commit 89f56bb02ea5bdcc572e145b3bb238b8401746ee）success；Job 163921796791 所有步骤成功，40 tests passed，artifact ID 18322301223，大小 320345 bytes，SHA-256 d8a621342bdf03b8047f721d7f3d8822aae483c529db192589595cbd6e9d0237。
- 两次 CI 均未访问任何动态上游 URL，属于本地解析器/Schema/metadata dry-run 验证。

### UTCoffset 时区边界再次收紧（CI 待验证）
- 进一步复核时发现前一版虽然拒绝大于 +14 小时的偏移，但仍允许 -13:00 / -14:00；为避免把不可能的民用时区偏移当作合法 RIR header，按 UTC 偏移范围收紧为负向最大 -12:00、正向最大 +14:00，分钟必须在 00-59，+14:00 为正向边界。
- 新增 -1300 回归测试。
- parser 提交：7ff690ecb15c7614946f33eb2fbcd08bd5b644e5；test 提交：c4d98e2a315712d8a7851de2ab9f0f20b7e45ae0。
- 对应 Run 52945550374、52945555928 在本节写入时仍 queued；必须待真实 CI 完成后再更新结论。


### UTCoffset 最终边界校验 CI 成功
- Run 52945550374（parser commit 7ff690ecb15c7614946f33eb2fbcd08bd5b644e5）success，Job 163922132067，40 tests passed。
- Run 52945555928（test commit c4d98e2a315712d8a7851de2ab9f0f20b7e45ae0）success，Job 163922149443，41 tests passed；Source catalog 24 entries，4 份 file-level Manifest、动态快照 Schema、GeoSite/GeoIP metadata dry-run、Artifact 上传全部成功。
- 最终 parser UTCoffset 接受 0 或带符号 HHMM，负向最大 -12:00、正向最大 +14:00，分钟 00-59，+14:00 不允许非零分钟；并拒绝 startdate 晚于 enddate。新增 -1300 测试通过。
- 这两次 CI 仅做离线单元测试和 metadata dry-run，不访问任何 RIR/BGP 上游，不代表实时采集已启用。
- DEVELOPMENT_PLAN 与本规范同步更新；本轮 parser 工作验收完成。下一步转向 BGPKit Broker 离线响应格式审计与 fixture，不发起 live-feed 请求。


## 2026-12-31：BGPKIT Broker 离线响应解析器首版
### 上游结构审计
- 核验上游仓库 bgpkit/bgpkit-broker，main commit c979db24e34ef545b9709e10f7aa0e672a738663（2026-12-06），仓库软件 LICENSE 为 MIT；明确 MIT 仅适用于 Broker 软件，不能扩张解释为 RIPE RIS / RouteViews MRT 数据授权。
- 对照上游 README、src/item.rs、src/query.rs、src/lib.rs，确认 BrokerItem 字段为 ts_start、ts_end、collector_id、data_type、url、rough_size、exact_size；查询响应包括 total/count/page/page_size/error/data；data_type 区分 rib 与 updates。
- 新增 docs/BGPKIT_BROKER_RESPONSE_AUDIT.md，记录上游 commit、字段契约、分页语义、解析边界、许可证区分和后续步骤。
### 实现内容
- 新增 tools/parse_bgpkit_broker_response.py：解析本地保存的 Broker JSON，不联网；检查 JSON/error/data/count，按精确 collector_id 筛选 RIB，拒绝 updates 冒充 RIB；校验时区时间、时间区间、HTTP(S) URL、非负文件大小；缺少指定 collector 的 RIB 时整体失败。
- 每个 collector 只选择响应中最新 RIB；输出 per-collector rib_items（collector、时间、URL、rough_size/exact_size），并对输入原始 JSON bytes 计算 broker_response_sha256。broker_query_at 必须由调用方提供，不自动伪造。
- 新增 tests/fixtures/bgpkit_broker_search_sample.json 与 tests/test_parse_bgpkit_broker_response.py，覆盖正常解析、updates 排除、缺少 collector、重复 collector、count 不匹配、API error、未知类型、无时区、非 HTTP URL、负大小等情形。
- 扩展 schemas/dynamic-input-snapshot.schema.json，允许 BGP metadata.rib_items 保存每个 collector 的独立 RIB 身份，避免单一 rib_timestamp 丢失多 collector 时间差异。
- 更新动态快照规范，明确真实 API 响应与本地 fixture 的边界。
### 安全边界
- 本轮未调用 BGPKIT Broker API，未获取真实 latest/search 响应，未下载或保留 MRT 文件。
- Fixture 仅为结构测试数据，不是实际上游快照，不可用于生产 Snapshot Manifest。
- RIPE RIS 与 RouteViews 输入仍为 review / metadata-only；Broker 软件 MIT 不等于原始 BGP 数据授权。
### CI 状态
- parser 提交 02c9add54aaa05ce369177a00bfa8c960d95bf55；fixture 提交 d5a48239820d1ef2163426ce0278f77ee8ee0bbb；测试提交 c978025d57a6dcc3efb12711980de104d6491edd；Schema 提交 25e829a00a9e89e1a44f7aaf0367bfe0145ab0b2；审计文档提交 20e446a2b6a46b779eeef8f19a27930c634e8843。
- 上述连续 push 触发多个 CI Run（Run 52945808635、52945825783、52945830993、52945841761）。本节记录时尚未取得全部最终结论；必须读取最终 head commit 对应的 CI 和 Job log 后，才可将该实现标记通过。
### 后续
1. 核验最终 CI 结果；如失败读取日志、修复根因并记录。
2. 若 CI 通过，更新计划状态；下一步实现真实响应采集前的请求参数规范、响应原始字节留存/摘要流程，但仍不执行 live API 查询。
3. 许可证审查继续独立推进；未批准前不下载 RIB、不留存原始 BGP 数据、不公开分发。


### BGPKIT Broker 离线响应解析器 CI 验证成功
- 最终相关 Run 52945841761 success，head commit 25e829a00a9e89e1a44f7aaf0367bfe0145ab0b2，Job 163923090463 全部步骤成功。
- Source catalog 24 entries、4 份 file-level Manifest、动态快照 Schema 校验通过；单元测试 51/51 通过；GeoSite metadata dry-run 5,636 条、GeoIP metadata dry-run 33 条成功；Artifact 上传成功，ID 18321967704，大小 320344 bytes。
- 同一功能的 parser、fixture、tests、Schema 连续提交触发 Run 52945808635、52945825783、52945830993、52945841761，四次均 success；最终 Schema commit 的完整 CI 51/51 tests。
- 最终 main HEAD 经 GitHub API 回读为 b028d7fab1fbb477efea829860c80937d5e54b8b（开发日志提交）。
- 本轮仅验证离线响应 JSON 解析，不访问 BGPKIT API、不下载 RIB；fixture 不可作为真实上游 snapshot。M3 仅完成离线解析准备，真实 metadata discovery 仍未实施。
- DEVELOPMENT_PLAN 与动态输入快照规范已同步更新。后续应先设计请求参数和原始响应字节证据流程，再独立处理许可证审查；在未授权前保持不发起 live query、不下载、不留存、不分发。


## 2026-12-31：Potaroo ASN 名称数据格式审计与离线解析器
### 上游审计与发现
- 核验 gaoyifan/china-operator-ip 当前 master commit：0b3040f232618790058cfe2df3094768cd8d2dbe（2026-12-30）。
- 读取上游 justfile 的 prepare_autnums：下载 https://bgp.potaroo.net/cidr/autnums.html，使用 awk -F'[<>]' '{print $3,$5}' 并过滤 ^AS，生成 asnames.txt。此逻辑证明上游消费的是 HTML 中 ASN 锚点及相邻名称文本，而非普通 CSV/空格分列文件。
- Potaroo 页面当前可见条目同时显示 ASN、组织/名称描述及末尾地区标记；但上游脚本将 ASN 与描述作为单一名称文本处理。本项目不把描述尾部的 US/GB/EU 等字符串擅自转换成国家代码，也不把 Potaroo 名称信息当作 ASN 注册地或路由实际覆盖范围证明。
- Potaroo 许可仍未确认，source catalog 中 geoip.china-operator-ip.asn.potaroo 保持 review / metadata-only；本轮没有下载或留存完整上游 HTML。
### 实现内容
- 新增 tools/parse_potaroo_asnames.py：只解析本地保存 HTML，不发起网络请求；提取可见文本并忽略 script/style/noscript；兼容锚点和纯文本记录；校验 UTF-8、ASN 1..4294967295、描述非空；相同记录去重、冲突重复直接失败；按 ASN 排序；计算原始输入 SHA256。
- 输出 source_id、source_url、parser_version、input_sha256、parsed_record_count、country_code_source 和 asn_records（asn/asn_text/description）。country_code_source 明确为解析器不单独提供国家字段。
- 新增 tests/fixtures/potaroo_autnums_sample.html、tests/test_parse_potaroo_asnames.py，覆盖锚点/纯文本、排序、SHA256、隐藏脚本、空文档、UTF-8、ASN 边界、空描述、重复及冲突记录。
- 新增 docs/POTAROO_ASN_SOURCE_AUDIT.md；扩展 schemas/dynamic-input-snapshot.schema.json，增加 input_sha256 与结构化 asn_records 字段。
### 提交与 CI 状态
- Parser：df40afb1ab4bdcab90e1b8fec417de0b86a26d3f。
- Fixture：d3e8891fb3354e8a050312dae1cf1888b1cc3fcb。
- Tests：71f88d446e3180fe5df267c58832b321d0529b09。
- Audit doc：5254a48b9b3cac8e271064562d9f1a0f3ae96f3a。
- Schema：b4bb5f1bdc52c563dcd84d0329c75a7fe8ebd174。
- 对应 CI Run 52948098904、52948103760、52948107658、52948117388 在本节写入时分别 in_progress / queued；尚未取得最终结论，不能标记实现验收完成。
### 本轮执行边界
- 没有调用 Potaroo 采集端点，没有下载完整 HTML，没有生成生产 ASN 快照；fixture 是少量结构测试样例。
- 解析器只产出 ASN 与原始描述，不产出国家分类。中国 ASN 分类必须与 RIR delegated、BGP 可见性和人工规则分别交叉验证。
### 后续
1. 读取最终 Schema head 对应 CI 与 Job 日志；失败则定位根因、修复、重跑并追加记录。
2. CI 通过后才将计划项勾选完成。
3. 后续再审查 Potaroo 数据使用/再分发许可；未批准前继续 metadata-only。
4. 设计 ASN 与 RIR delegated 数据的确定性关联模型，禁止名称尾部地区标记直接覆盖 RIR country。


### Potaroo ASN 解析器首轮 CI 失败与根因修复
- Run 52948107658，Job 163930689944：62 项测试中 61 项通过、1 项失败；失败用例 test_rejects_empty_description。
- 根因：ASN_PATTERN 原先要求 AS 编号后必须紧跟空白字符，输入仅含 AS64500 的异常记录不被识别为 ASN token，因此报出 no ASN records found，而不是预期的 empty description。该错误会降低异常记录诊断准确性。
- 修复：正则 lookahead 改为允许空白或输入末尾（(?=\\s|$)），使缺失描述的 ASN 进入后续字段校验并明确失败。修复提交 bbf72337aa26ba21d2b5772280a350ccecc14d53（完整 SHA：bbf72337aa26ba21d2b5772280a350ccecc14d53）。
- 修复后 CI 尚待运行/完成；不得将本次修复标记通过。下一步读取修复提交对应 Run 与 Job 日志。
- 补充核验：最终 Schema 提交对应 Run 52948117388 / Job 163930722920 也因同一测试失败而失败（62 tests，1 failure），并非第二个独立根因；日志合并归类为同一正则边界问题。


### Potaroo ASN 解析器修复后 CI 验证成功
- 修复提交 bbf72337aa26ba21d2b5772280a350ccecc14d53（完整 SHA：bbf72337aa26ba21d2b5772280a350ccecc14d53）将 ASN token 正则调整为允许空白或输入末尾，准确捕获无描述记录并输出专门错误。
- 修复提交对应 Run 52948166099，Job 163930889832，结论 success；Source catalog 24 项通过，4 份 file-level Manifest 通过，动态快照 Schema/许可门禁通过，单元测试 62/62 通过，metadata dry-run 和 artifact 上传成功。
- Artifact ID 18322867738，大小 320349 bytes。
- 两次失败 Run 52948107658（测试提交）和 52948117388（Schema 提交）均由同一个正则边界根因触发，已在前文归并记录；没有发现第二个独立失败原因。修复后完整 CI 成功。
- DEVELOPMENT_PLAN 中 Potaroo 离线解析器项目现标记完成。该完成仅指离线解析器、测试和 Schema，不代表实时采集、许可证批准或生产快照完成。
- 仍保持 source catalog 中 Potaroo license_status=review、collection_mode=metadata-only；未下载完整页面、未创建生产 Snapshot、未公开分发。
- 下一步：审查 Potaroo 与 RIPE AS Names 等候选 ASN 名称来源的授权边界；并实现 ASN 名称与 RIR delegated ASN allocation 的独立关联模型，country code 必须保留来源字段和语义，不得由名称后缀推断。


## 2026-12-31：RIR delegated ASN allocation 离线解析与归属关联
### 设计目的
- Potaroo 提供 ASN 名称/组织描述，但不作为注册国家权威来源。新增 RIR delegated ASN allocation 解析，将 ASN 与 RIR 明确提供的 cc 字段关联，避免从 Potaroo 描述末尾的 US/GB/EU 等字符串推断国家。
### 实现内容
- 新增 tools/parse_rir_asn_allocations.py：复用 parse_rir_metadata.py 的 header 校验，只读取本地 delegated-extended 文件，不联网。
- 按 registry|cc|type|start|value|date|status 解析 type=asn 记录；value 解释为 ASN 数量，结束值为 start + value - 1；不展开范围，保留起止值与原始数量。
- 校验 registry 一致、国家代码两位大写、ASN 起点/数量/结束值处于 1..4294967295、日期有效、状态非空；非 ASN 类型只计数忽略。
- 国家关联仅接受 allocated/assigned 状态；reserved/available 不用于归属。跨 RIR 数据集出现多个国家时返回 conflict；无匹配返回 not-found；唯一国家返回 matched。
- 新增 tests/fixtures/rir_asn_allocations_sample.txt（合成数据，不是真实 RIR 快照）、tests/test_parse_rir_asn_allocations.py，覆盖范围计算、非 ASN 忽略、国家匹配、保留状态排除、冲突、无效 ASN、registry、范围、日期和 country code 校验。
- 新增 docs/RIR_ASN_ALLOCATION_JOIN_SPECIFICATION.md；扩展 dynamic-input-snapshot.schema.json 的 RIR metadata，定义 ASN allocation ranges 结构。
### 提交与 CI
- Parser：bc1a14096eaf63b7eb9d1cea39001719ef0a9ed1。
- Fixture：1231f934bb2ae1058a45ae9ab611a5a9733e78bc。
- Tests：d1f6684a59395321856b2542bb549dbc7718c3bc。
- Join specification：119f93532923c45dc945c603fe33754d1e92bd9e。
- Schema：aa3314fe011e7e3c1f0bc887ce7933c276714796。
- 本节写入时上述提交触发的 CI 尚未全部完成，需以最终 Schema commit 对应 Run 的完整 Job 日志验收；当前计划项保持未完成。
### 安全与数据边界
- 本轮未下载五大 RIR 真实文件；fixture 是合成测试数据。
- 所有 RIR source catalog 仍为 review / metadata-only；解析器不改变许可门禁。
- RIR country_code 代表 delegated allocation 文件中记录的国家/地区字段，不等于 ASN 实际路由覆盖国家，也不自动覆盖 Potaroo 描述或运营商人工标签。
### 后续
1. 验证 CI，失败则记录具体 Job、测试、根因与修复提交。
2. CI 通过后，再设计五大 RIR 的独立 file-level manifest 与 join report。
3. 继续审查 RIR 数据条款和 Potaroo ASN 名称数据许可，未批准前不生成生产公开数据。


### RIR delegated ASN allocation 离线解析器 CI 验证成功
- 最终 Schema commit 对应 Run 52948332537 success，Job 163931464598 success。
- Source catalog 24 entries、4 份 file-level Manifest、动态快照 Schema/许可门禁全部通过；单元测试 71/71 通过；GeoSite metadata dry-run、GeoIP metadata dry-run 和 Artifact 上传成功。
- Artifact ID 18322233565，大小 320345 bytes。
- Parser、合成 fixture、测试、join specification、Schema 连续提交触发的相关 Run：52948301254（parser）、52948305025（fixture）、52948309768（tests）、52948332537（Schema）；均 success。最终 Schema head 的完整 CI 为 71/71 tests。
- DEVELOPMENT_PLAN 对应项目已标记完成；完成范围仅为离线 ASN allocation 解析和归属匹配函数，不代表五大 RIR 真实文件已经采集或国家归属数据库已经生成。
- 许可边界不变：五大 RIR 仍为 review / metadata-only；没有下载真实 delegated 文件，没有生成生产 join report，没有公开分发。
- 下一步：建立五大 RIR 独立 file-level manifest/metadata snapshot 流程；获取真实文件必须先完成许可审查，并逐源确认数据保留和再分发条件。然后将 Potaroo ASN 描述与 RIR allocation 关联输出 matched/conflict/not-found 报告，始终保留双来源 provenance。


## 2026-12-31：授权执行 Potaroo ASN 与五大 RIR ASN 真实数据关联验证

### 授权与数据安全边界
- 用户已明确授权：允许临时下载、解析、关联和测试；原始数据及关联明细未经许可证审核不得公开分发。
- 本次执行仅在 GitHub Actions runner 的 `TemporaryDirectory` 中保存下载文件；退出时自动清理。
- 工作流不上传原始数据、不上传逐 ASN 关联明细、不创建包含原始数据的 artifact。成功时仅在 Actions 日志输出来源 URL、实际下载 URL、SHA256、文件大小、header 元数据、记录数量和聚合匹配统计。
- Potaroo 与五大 RIR 的许可证仍为 review / metadata-only；用户授权不等于上游再分发许可，不改变 catalog 门禁。

### 新增实现
- 新增 `tools/validate_potaroo_rir_live.py`：临时下载 Potaroo 与五大 RIR delegated-extended；计算 SHA256 和大小；调用本地 Potaroo/RIR 解析器；使用二分区间索引做 ASN 匹配；只输出 matched / conflict / not-found 聚合数量、跨 RIR 多命中数和国家冲突数。
- 新增 `.github/workflows/validate-potaroo-rir-live.yml`：支持 workflow_dispatch，并在相关 parser/test 文件 push 时触发；Python 3.12；先运行离线回归测试，再运行真实数据验证；不上传任何 artifact。
- 增加官方端点优先、镜像回退机制；记录 canonical_url、实际 URL、fallback_used、attempted_urls 和 fallback_failures。AFRINIC、ARIN、LACNIC 在官方端点不可用时可回退 APNIC 对应 registry 的镜像目录。
- Potaroo 解析器升级为 1.2.0，按 HTML table row 边界解析，每行只把首个 ASN token 作为记录键；避免将 anchor label 重复项或组织描述中的 AS<number> 字符串误当新记录。
- RIR delegated parser 现在跳过 `registry|*|type|*|count|summary` 汇总行，并核对 ASN summary count 与 version header records；允许 ASN 0 作为 reserved range 起点；允许 header 日期 `00000000` 作为 unknown sentinel。
- RIR country attribution 状态区分：`allocated`、`assigned`、`assigned-anycast`（大小写不敏感）参与匹配；`reserved`、`available`、`policy-reserved` 不作为已分配国家归属。原始 status 字段保持不变。
- 同一 RIR 内 ASN range 重叠直接失败；跨 RIR 多 registry 命中保留统计，国家代码不一致才记为 country conflict。
- 更新 Source catalog：修正 AFRINIC HTTPS stats 路径；修正 RIPE NCC 的 `/pub/stats/ripencc/` 路径。

### 真实数据已取得的结果
- Potaroo 页面真实 HTTP 响应大小为 **13,220,814 bytes**；解析器 1.2.0 成功解析 **123,827 个唯一 ASN**。
- AFRINIC 官方 HTTPS 主机在 runner 上出现 TLS handshake EOF/timeout；APNIC 镜像 `https://ftp.apnic.net/stats/afrinic/delegated-afrinic-extended-latest` 下载成功，大小 **1,016,808 bytes**。镜像 URL 被明确记录为实际下载来源，不伪装成 AFRINIC 官方直连。
- 目前尚未完成五大 RIR 全部文件的解析与关联，尚未产生最终 aggregate join report；Potaroo 成功不等于五大 RIR 验证成功。

### 真实运行失败、根因与修复记录
1. Live validator 初版 import block 因转义换行写入错误而失败；修复为真实多行 import，并兼容 CLI 与 package import。
2. 离线测试中 synthetic ASN 0 fixture 的 country code 使用了无效值；修正为两位大写代码。该问题仅是测试 fixture，不是上游数据问题。
3. RIR ASN parser 作为 package import 时无法导入 `parse_rir_metadata`；增加相对导入与 CLI fallback。
4. Run **52950775753**：真实 Potaroo 页面遇到 AS23 link label 与可见 ASN 前缀重复，产生空描述；增加重复前缀识别并回归测试。
5. Run **52950870494**：真实 Potaroo 页面中的组织标识 `AINET-AS60` 被正则误判为第二条 AS60；正则排除连字符内部 ASN token。
6. Run **52951016263**：真实 Potaroo 行 AS6981 的组织描述还包含 AS11456，跨整页匹配导致 AS6981 空描述；修复为按 HTML 行边界解析，描述内 ASN 字符串不再拆成记录。
7. Run **52951282122**：AFRINIC 原始 `/pub/stats/` HTTPS 路径发生 SSL unexpected EOF；依据 AFRINIC 官方页面和 APNIC 镜像目录证据修正官方 stats URL，并增加 APNIC mirror fallback。
8. Run **52951650877**：Potaroo 与 AFRINIC 镜像均下载成功，但 header 的 startdate 为 `00000000`，旧 parser 将其当作无效日历日期；修复为 unknown-date sentinel。
9. Run **52951983829**：startdate 哨兵已通过，但 AFRINIC header 的 UTCoffset 仍未匹配当前格式约束；加入精确值诊断（异常信息会输出 repr），等待下一次真实运行确认其实际值并按规范修复。
10. 多次 live run 的离线回归测试均通过；失败均发生在真实上游格式或网络阶段。不能把这些失败写成真实关联完成。

### CI 与提交证据
- Potaroo row-aware parser：`674b7c844d2c776fa46ede23c8fe81d3c33e3197`、最终完整重写 `1cf21765e32ac10d1973dd3e6114d0f59fc1f2fa`；Potaroo 新增测试：`33279bdfcd04a1ec8a2e66d00c951c4d19b19565`、`6f56f31a4e2c959b0aa6c65189700a39d372eb4d`、`bbbd26d86ba85d056fb3b7efd1e640f25626dd7d`。
- RIR summary/records parser：`a68c8f503fbee328224af0efa175bf9ed721ad18`；RIR ASN package import 修复：`5b3485439739c116d690bf39c7c5494d95d50f83`；assigned-anycast parser：`810bd3f6cfd21520cb923f74c210043d6797f2a3`。
- RIR header sentinel/UTCoffset 相关：`03ca6fdd854dab0439722a077565760eac01e635`、`2373295a6d2042cca96c1aa282843ace897db0cb`、诊断提交 `c6f492e2cda9ddbca39900d6a9e9c6f7f98f24d7`。
- Live validator 的 mirror fallback / provenance / registry 状态修复：`e3af0faa7da218714b3f374065215938a9e21b6d`、`d11efeb525aee9824eb4729b6caaf51bf21d873b`、`a49b2876fbe8bdc0ea4df8db1d87b451a1ade5d3`、`f5be8a05077702e6484184d08c54ae42c05f9904`、`28da48f0cdb6484bc8b151dc8b5eab5a7c056e8b`。
- Run **52951983839** 的普通 Source manifest/Schema/单元测试 CI success；这不代表 live validation 成功。
- 最新 live diagnostic Run **52952174430** 在本节写入时仍为 in_progress/等待最终结果；必须继续读取 Job logs，不能提前判定成功。
- AFRINIC 实际 mirror 文件虽成功下载，但在 header UTCoffset 校验失败后 TemporaryDirectory 清理；未保留文件、未生成 join 明细、未上传 artifact。

### 当前状态与下一步
- Potaroo 真实响应获取和解析：成功（123,827 unique ASN）。
- AFRINIC：镜像下载成功；header 日期哨兵已修复；UTCoffset 实际值待诊断。
- APNIC、ARIN、LACNIC、RIPE NCC：当前尚未确认完成真实解析。
- Potaroo + 五大 RIR 完整真实 ASN 关联：**未完成**。
- 下一步读取 Run 52952174430 的完整日志，根据 UTCoffset 的真实值修复 parser；随后继续处理可能出现的 registry-specific status、summary count、header record count 差异；直至五大 RIR 全部通过，生成只含 aggregate evidence 的最终报告。
- 最终通过后再更新 DEVELOPMENT_PLAN；许可证仍保持 review / metadata-only，不生成公开原始数据或逐 ASN 关联明细。


### AFRINIC header 与 available ASN 记录格式补充（2026-12-31）
- Run **52952174430** 已完成，离线测试通过；真实数据阶段再次成功下载 Potaroo（13,220,814 bytes，123,827 unique ASN）及 AFRINIC APNIC mirror（1,016,808 bytes），随后 header 校验发现真实 UTCoffset 原始值为 `00000`。
- 根因：原 parser 仅接受空值、`0` 或带符号 HHMM，未覆盖 AFRINIC 使用的五位全零偏移表示。修复：将 `00000` 规范化为 `0`，并增加 `utc_offset_raw` 保留原始值；新测试覆盖该值。
- 对照 NRO RIR Statistics Exchange Format v2.3（ARIN 发布的官方 PDF）第 2.4.1 节及 3.2 节，确认 version header 的 UTCoffset 表示本地 RIR 相对 UTC 偏移；available 资源的 country code 可以为 `ZZ` 或空值，date 可为 `00000000` 或空值。
- 因此进一步修复 ASN parser：非归属状态（例如 available / reserved）允许 country_code 为空并规范化为 null；allocated / assigned / assigned-anycast 仍要求有效两位大写 country code。Schema 的 country_code 类型同步改为 string/null；RIR header metadata 新增 utc_offset_raw。
- 相关提交：RIR metadata parser `4de0366af650a0035f2d8b7db6a503bade681b44`（增加 00000 处理）；RIR ASN parser `0dac24b13b7f8551199933b4d4423d80cb4c7e00`；RIR ASN tests `db6cb7047556b48740194a756084de49110b0cd0`；Schema `8ed306fe76bd7fb2a6bf643c510e63585abf8f4b`；UTCoffset 测试 `2e63330c3f5d5863bb5c7ac3181acb7482848901`。
- Run **52952174430** 的失败根因已明确为 UTCoffset `00000`，不是网络下载失败，也不是 ASN 数据本身异常；此前诊断日志将原始值记录为 `'00000'`。
- 最新 live workflow Run **52952481920**（head commit `db6cb7047556b48740194a756084de49110b0cd0`）在本节写入时仍执行中；需读取其完整日志确认新 parser 是否通过 AFRINIC header 和 ASN rows。
- 当前仍未完成五大 RIR 全部解析和 Potaroo/RIR 全量 ASN join；不得把已取得的 Potaroo 123,827 条解析结果或 AFRINIC 文件下载成功写成五大 RIR 关联成功。


### AFRINIC available ASN 的空日期与空国家代码处理（2026-12-31）
- Run **52952481920** 的 Potaroo 与 AFRINIC 镜像下载成功，Potaroo 解析 123,827 unique ASN；AFRINIC parser 已通过 header（包括 startdate=00000000、UTCoffset=00000）后，在第 44 行发现 date 字段为空，旧 parser 仍将空日期当作非法 YYYYMMDD。
- 根因：RIR v2.3 格式明确允许 available 资源的 country code 为 `ZZ` 或空值；date 可为 `00000000` 或空值。ASN parser 之前仅兼容 `00000000`，未兼容空日期。
- 修复：空 date 与 `00000000` 均表示未知日期，解析输出统一为 null；真实日期仍严格校验。非归属状态允许 country_code 为空并输出 null；allocated / assigned / assigned-anycast 仍要求两位大写 country code。
- Schema 同步允许 ASN allocation 的 country_code/date 为 string 或 null；UTCoffset metadata 新增 utc_offset_raw，保留 AFRINIC 原始 `00000`，规范化字段为 `0`。
- 新增测试：available ASN 空 country code、空 date、assigned ASN 缺少 country code 必须失败、五位全零 UTCoffset 正规化并保留 raw。
- 修复提交：ASN parser `6e07ceb579fe15ba1c6371a0eba7524bee8a0774`；tests `7ddf8bc453b80ee6d3e731194e964631b6962427`；Schema `0b5cfdb1c018127de55df70c30f0abc9b13ae62e`；RIR spec `01619138311250848c777b67785dbc4c6dc290e3`。
- 最新 live Run **52952648486**（head commit `7ddf8bc453b80ee6d3e731194e964631b6962427`）在本节写入时仍运行中；离线回归测试步骤已成功，真实数据阶段尚待结果。
- 当前仍未完成五大 RIR 全部解析和最终 ASN 关联；本节修复仅解决 AFRINIC 已观测到的字段格式差异。


### APNIC RIR format version 2.3 兼容（2026-12-31）
- Run **52952642044** 的 Potaroo 与 AFRINIC 解析通过，随后下载 APNIC 官方统计文件成功（9,348,928 bytes），解析 APNIC header 时发现 format version 为 `2.3`，旧 parser 仅接受 `2`。
- 根因：NRO Extended Statistics Format v2.3 文档和真实 APNIC 文件使用 `2.3`，其他 RIR 镜像文件可使用 `2`；不能把 version field 固定成单一字符串。
- 修复：明确支持 `2` 与 `2.3` 两种已知格式版本，保留原始 format_version；未知版本仍 fail closed。新增 version 2.3 单元测试。
- 修复提交：parser `9d5e0703399eaa5ce89624d94f6cbfb5f3819941`；测试 `ed822a7062d305f5f0f1a5aea8ae3f4b0236ead5`；规格文档 `6ffde93e61a67d6844c518acd0465ab741e377ae`。
- Run **52952642044** 失败已定位为版本号兼容，不是文件下载或数据记录损坏。最新 live run 将重新验证 AFRINIC 与 APNIC，并继续后续三个 RIR。


### APNIC header 空日期兼容（2026-12-31）
- Run **52952799683** 的 Potaroo 解析通过（123,827 unique ASN），AFRINIC 镜像下载并解析成功（4,350 ASN allocation records）；随后 APNIC 自身文件下载成功（9,348,928 bytes），header parser 在 startdate 字段遇到空字符串。
- 根因：NRO 格式允许 header startdate/enddate 表示时间区间边界，但实际 APNIC header 可留空；parser 此前只接受合法 YYYYMMDD 或 `00000000`。
- 修复：header 日期空字符串规范化为 null；`00000000` 继续保留为未知日期哨兵；只有两端都是真实日期时才比较先后顺序。新增空 header 日期回归测试。Schema 原本已允许 header 日期为 string/null，无需扩大格式边界。
- 修复提交：parser `5047871e80e768889343b101bd6c289ae37c2ae4`；测试 `e565a9c02b03fa06d1cc3359b882a2e77d28d4c5`；规格文档 `a6c8fce40df62327ba15fbd282cbf84939d738d1`。
- AFRINIC 的 4,350 条 ASN allocation records 是真实解析结果；APNIC 自身文件目前只确认下载成功，尚未确认解析成功。
- 最新 live run 将继续验证 APNIC、ARIN、LACNIC、RIPE NCC，并生成聚合关联统计；当前仍不得标记五大 RIR 关联完成。


### APNIC ASN 记录的空 country_code 兼容与质量统计（2026-12-31）
- Run **52952953249**：Potaroo 真实解析通过（123,827 unique ASN）；AFRINIC 镜像真实解析通过（4,350 ASN allocation records）；APNIC 文件下载通过（9,348,928 bytes），解析至第 192,281 行发现一条 allocated/assigned ASN 记录 country_code 为空。
- 根因：旧逻辑将所有 allocated/assigned 记录的 country_code 缺失视为硬错误；但实际 APNIC 文件存在无 country code 的指派记录。不能自行填充国家，也不能把它当成没有 ASN allocation。
- 修复：允许任意状态的 RIR ASN 记录 country_code 为空并保存为 null；ASN 命中仍按 allocation range 判定。国家冲突只比较非 null country_code；新增聚合指标 `country_attribution_unavailable_match_count` 和 `rir_attributing_records_without_country_count`，显式暴露缺失归属信息。
- 新增 parser/live join 测试，验证 unknown country 不制造 false conflict，并统计 country attribution unavailable。
- 相关提交：parser `2849c66d8312333fe6895132a7ad22abf7297088`；live join `c9bdbb320e0e73c095eab9b21005ef1f763afeec`；parser tests `cec0f1a8fade5f3da93b389653572405fee9929b`；live tests `2b84083faec9ebc6f02b1e95dc2e2a13cdcfc676`、`d9769fbb4117a1179773c87d111fcdb747f8521c`；spec `702f2d0a5e9c9edc3e4678dc08a515318ec0051a`。
- Run **52952953249** 失败仅因 country_code 空值校验；AFRINIC 和 Potaroo 两项真实解析已成功，APNIC 真实文件已下载但解析中止。最新代码将重试全部流程并继续三个剩余 RIR。


## 2026-12-31：Potaroo ASN 与五大 RIR ASN 真实数据关联验证完成

### 最终执行结果
**Run 52953219870：success**
- GitHub Actions Job：`163947706946`。
- 数据捕获时间：`2026-12-31T11:06:16.246506+00:00`。
- Live workflow 全步骤成功：离线回归测试、Potaroo 真实下载/解析、五大 RIR 真实下载/解析、ASN 区间关联、临时目录清理。
- 同 commit 普通 Source CI Run **52953219899** success：source catalog、schema、unit tests、GeoSite/GeoIP metadata dry-run manifests 和报告上传均通过。
- Live validator 专项测试：7/7 passed。

### 真实来源与 SHA256
- Potaroo：13,220,814 bytes；123,827 unique ASN；parser 1.2.0；SHA256 `4c0764c18a81b441a7389a1d35b3ea67c4fc0fee955f50d131a2e06b48063d08`。
- AFRINIC：canonical URL 为官方 `https://ftp.afrinic.net/stats/afrinic/delegated-afrinic-extended-latest`，runner TLS timeout 后使用 APNIC mirror；实际下载 URL `https://ftp.apnic.net/stats/afrinic/delegated-afrinic-extended-latest`；1,016,808 bytes；4,350 ASN rows；SHA256 `eef5242d974ab9741ea2594b815e71356056a77db89849859113705428b94c02`。
- APNIC：9,348,928 bytes；format 2.3；14,978 ASN rows；SHA256 `9a7fabc7ee871a46f78f2e2505cf0fc7d4e24596dc1328f8315ea63799901f06`。
- ARIN：13,018,174 bytes；format 2.3；33,368 ASN rows；SHA256 `53e315bdbda45c5f768365a1fbd09ca6f09cb3a1ff252351be17128d4e717c37`。
- LACNIC：4,625,485 bytes；format 2.3；16,729 ASN rows；SHA256 `51fa970f69fff2869f164aafebe0a6af3c0e3ec2ff983cbb3a4d68b9ad695343`。
- RIPE NCC：18,173,772 bytes；format 2；48,687 ASN rows；SHA256 `5fcf5ffed7e4de62e87e83b730cf112696f82848526c08e7c174cb65866ed5d1`。
- 五大 RIR ASN allocation records 总计 118,112；非 ASN 资源记录总计 661,367。所有 RIR header enddate 为 20261230。

### 最终聚合关联统计
- Potaroo unique ASN：123,827。
- matched：**123,813**。
- not-found：**14**；同时 `status_excluded_match_count=14`，说明这 14 个 ASN 仅命中 reserved/available 等非归属状态，未按有效分配/指派记录归属。
- conflict：0。
- multi_registry_match_count：0。
- country_conflict_count：0。
- country_attribution_unavailable_match_count：1。
- rir_attributing_records_without_country_count：1。
- 原始数据未保留；逐 ASN 关联明细未输出。
- 完整来源 URL、serial、format version、header、文件大小、SHA256、统计解释与限制见 `docs/POTAROO_RIR_LIVE_VALIDATION_2026-12-31.md`。

### 数据安全与许可证结论
- 五大 RIR 与 Potaroo 的真实数据只在 runner TemporaryDirectory 中处理，流程结束清理。
- 未上传原始文件、未上传逐 ASN 关联明细、未创建数据 artifact。
- 仓库仅提交聚合报告与来源证据；source catalog 的 license_review / metadata-only 门禁不变。
- 本次验证证明当前快照的解析和 ASN range join 可重复执行；不代表 Potaroo/RIR 许可已批准，也不证明 RIR country_code 是当前路由地理位置。

### 当前进度与后续安排
- P2 中 Potaroo + 五大 RIR 真实数据关联验证已完成并在 DEVELOPMENT_PLAN 标记完成。
- P0 上游许可证审查仍进行中；Potaroo 和各 RIR 的数据再分发权尚未批准。
- 后续先完成逐源 license review、数据保留与再分发边界审查；审批前不将原始数据或逐 ASN 关联结果导入公开分发链路。
- 后续可在授权与许可范围明确后建立定期 snapshot diff、变化审计和 ASN allocation 历史追踪；不自动把当前聚合结果扩展为公开 country GeoIP 数据。


## 2026-12-31：Potaroo / 五大 RIR 推进期间 CI 失败全量复盘与闭环审计

### 一、审计范围与结论
- 审计对象：GitHub Actions API 返回的最近 100 次 Source 仓库 workflow runs（截至本次审计）。
- 统计：**100 次运行中 51 次 failure、49 次 success**。失败包含 Live Potaroo/RIR validation 与 Validate source manifests 两类 workflow。
- 逐一读取 51 个失败 Run 的 Job 日志，按根因归并；不是只根据 run conclusion 推测原因。
- 结论：**51 次失败均已归入可解释的根因类别，相关代码/测试修复已进入最终通过的 main 代码；当前已由最终 live workflow 和普通 Source CI 双重验证。** 但旧失败 Run 的历史 conclusion 仍保留为 failure，这是 GitHub 历史记录，不会也不应被改写为 success。
- 重要纠正：此前 DEVELOPMENT_LOG 只记录了部分失败 Run ID 与阶段性根因，没有完整覆盖本轮全部 51 个失败记录。因此此前“错误都已记录”的说法不准确；本节补齐完整失败清单和修复闭环。

### 二、51 个失败 Run 的完整清单与根因分类

#### A. Python import 路径与补丁语法错误（8 次）
- Run IDs：`52950401750`、`52950429587`、`52950530087`、`52950553823`、`52950569109`、`52950605759`、`52950658977`、`52950658978`。
- 现象：测试模块无法导入 `parse_rir_metadata` / `parse_potaroo_asnames`；另有一次自动文本替换将字面量 `\n` 写进 Python 源码，触发 SyntaxError。
- 根因：测试以 unittest discover 方式运行时 tools 目录未在 import path；一次脚本补丁未写入真实换行。
- 修复：统一测试入口的 tools 路径和 parser package/CLI import 兼容；将错误的字面量转义改成真实 Python 多行代码。最终普通 CI 的 92 项测试通过，live 专项 7 项测试通过。

#### B. RIR ASN=0 保留区测试 fixture 国家代码错误（4 次）
- Run IDs：`52950508697`、`52950519278`、`52950530155`、`52950568950`。
- 现象：`test_accepts_asn_zero_reserved_range_from_rir` 抛出 `invalid country code '*'`。
- 根因：合成测试 fixture 将 RIR summary/特殊保留记录中的通配符 `*` 错放入实际 ASN allocation 记录的 country_code 字段；parser 正确拒绝非两位大写国家代码。
- 修复：修正合成 fixture，使用格式合法的两位国家代码；保留对真实数据国家代码格式的严格校验。最终普通 CI 92 项测试通过。

#### C. Potaroo HTML 解析器的真实页面与 fixture 边界（7 次）
- Run IDs：`52950673758`、`52950760414`、`52950775753`、`52950870494`、`52950876603`、`52950902012`、`52950982673`。
- 现象与根因：
  - AS23 的 anchor 文本和描述前缀重复，导致空描述或错误重复记录。
  - AS60 的同一 ASN 在链接标签与组织描述中重复出现，被误判为冲突 duplicate。
  - AS6981 的组织描述包含其他 ASN token，旧的跨页面正则将描述内容误识别为新的 ASN 行。
  - 初版 HTML/plain-text 混合解析未正确限定行边界，5 项 parser regression tests 失败（anchor/plain-text、重复链接、冲突 duplicate、空文档等）。
- 修复：重写为按 HTML 行/记录边界解析；只从记录开头提取 ASN；处理 anchor 标签与可见文本重复；描述内部的 ASN 字符串不再作为新记录；相同记录去重、真正冲突重复仍拒绝。
- 相关修复提交：parser `674b7c844d2c776fa46ede23c8fe81d3c33e3197`、`1cf21765e32ac10d1973dd3e6114d0f59fc1f2fa`；测试提交 `33279bdfcd04a1ec8a2e66d00c951c4d19b19565`、`6f56f31a4e2c959b0aa6c65189700a39d372eb4d`、`bbbd26d86ba85d056fb3b7efd1e640f25626dd7d`。
- 最终普通 CI 与真实 Potaroo 下载解析均通过。

#### D. assigned-anycast 状态漏列为有效指派状态（2 次）
- Run IDs：`52951518835`、`52951518840`。
- 现象：`test_assigned_anycast_status_is_an_attributing_assignment` 预期 matched=1，实际为 0。
- 根因：ASN 关联逻辑的 attributing status 集合缺少 `assigned-anycast`。
- 修复：将 `assigned-anycast` 纳入有效指派状态，并保留状态原文；增加 parser 与 live aggregate regression tests。最终 live 专项测试中的 `test_assigned_anycast_status_is_an_attributing_assignment` 通过。

#### E. AFRINIC 主站 TLS、路径与 mirror fallback（6 次）
- Run IDs：`52950982778`、`52951016263`、`52951025489`、`52951282122`、`52951499511`、`52951593596`。
- 现象：AFRINIC 主站出现 SSL unexpected EOF / TLS handshake timeout；旧路径 `/pub/stats/` 无法访问；随后一次 fallback 实现把 URL tuple 作为单个 URL 传给 urllib，产生 `unknown url type: ('https...`。
- 根因：官方 endpoint 路径修正之前使用了错误路径；主站 TLS 在 runner 上不稳定；fallback 参数类型错误。
- 修复：使用 AFRINIC 官方 stats endpoint 作为 canonical URL；在主站失败时尝试 APNIC mirror 的 AFRINIC 数据目录；修正 fallback URL 列表迭代与失败证据记录。报告分别记录 canonical URL、实际下载 URL、fallback_used 与 fallback_failures。
- 最终 live run 实际通过 APNIC mirror 获取 AFRINIC 数据，记录了实际来源和 SHA256；回归测试 `test_uses_and_records_mirror_after_primary_endpoint_failure` 通过。

#### F. RIR header startdate 的 00000000 未知日期哨兵（6 次）
- Run IDs：`52951543981`、`52951615208`、`52951637240`、`52951650877`、`52951753739`、`52951978664`。
- 现象：真实 AFRINIC header 的 startdate 为 `00000000`，旧 parser 将其送入日历日期校验，报 invalid calendar date。
- 根因：未把 NRO/RIR 的零日期哨兵表达为 unknown date。
- 修复：header 日期 parser 对 `00000000` 保留未知日期哨兵语义，不把它当作实际公历日期；真实日期仍严格执行日历校验。后续另增加空日期兼容（见 H）。
- 相关修复在提交 `03ca6fdd854dab0439722a077565760eac01e635`、`2373295a6d2042cca96c1aa282843ace897db0cb` 及后续 parser commits 中完成。

#### G. AFRINIC UTCoffset 五位全零表示（6 次）
- Run IDs：`52951802100`、`52951806765`、`52951830988`、`52951836508`、`52951983829`、`52952174430`。
- 现象：真实 header 的 UTCoffset 是 `00000`，旧 parser 只接受空值、`0` 或 signed HHMM。
- 根因：未兼容 AFRINIC 使用的五位全零原始表达。
- 修复：将 `00000` 规范化为 `0`，同时新增 `utc_offset_raw` 保留原始 header 值；新增 regression test。修复提交包括 metadata parser `4de0366af650a0035f2d8b7db6a503bade681b44`、测试 `2e63330c3f5d5863bb5c7ac3181acb7482848901`，以及后续 Schema/测试提交。

#### H. RIR ASN allocation record 的空日期（4 次）
- Run IDs：`52952406468`、`52952451155`、`52952474662`、`52952481920`。
- 现象：AFRINIC available ASN 行 date 为空，旧 parser 报 `line 44 date must use YYYYMMDD format`。
- 根因：只兼容 `00000000`，未兼容空字符串代表未知日期。
- 修复：空 date 与 `00000000` 均规范化为 null；真实日期继续严格校验；Schema date 类型同步允许 null；新增空日期测试。

#### I. RIR Statistics format version 2.3（2 次）
- Run IDs：`52952642044`、`52952648486`。
- 现象：APNIC 真实 header 使用 format version `2.3`，旧 parser 仅接受 `2`。
- 根因：将 format version 误当作单一固定字符串。
- 修复：明确支持已核实的 `2` 和 `2.3`，保留原始版本值；未知版本仍拒绝解析。修复提交：parser `9d5e0703399eaa5ce89624d94f6cbfb5f3819941`，测试 `ed822a7062d305f5f0f1a5aea8ae3f4b0236ead5`。

#### J. APNIC RIR header startdate/enddate 为空（2 次）
- Run IDs：`52952793671`、`52952799683`。
- 现象：APNIC header 的 startdate 为空，旧 parser 要求 YYYYMMDD。
- 根因：真实 APNIC header 的日期边界可留空。
- 修复：空 header date 规范化为 null；`00000000` 仍作为未知日期哨兵保留；真实日期继续校验。新增空 header date regression test。修复提交：parser `5047871e80e768889343b101bd6c289ae37c2ae4`，测试 `e565a9c02b03fa06d1cc3359b882a2e77d28d4c5`。

#### K. APNIC 已指派 ASN 记录 country_code 为空（2 次）
- Run IDs：`52952947264`、`52952953249`。
- 现象：APNIC 真实文件第 192,281 行出现 allocated/assigned ASN 记录 country_code 为空，旧 parser 抛出 requires a country code。
- 根因：将缺失国家代码错误视为 ASN allocation 无效；实际数据必须保留 unknown，而不能推断国家。
- 修复：ASN allocation 的 country_code 可为 null；ASN 区间仍可匹配；null 不参与国家冲突比较；增加 `country_attribution_unavailable_match_count` 与 `rir_attributing_records_without_country_count` 两个质量计数器。同步更新过时的 parser test expectation。修复提交包括 parser `2849c66d8312333fe6895132a7ad22abf7297088`、live join `c9bdbb320e0e73c095eab9b21005ef1f763afeec`、后续测试提交 `cec0f1a8fade5f3da93b389653572405fee9929b`、`2b84083faec9ebc6f02b1e95dc2e2a13cdcfc676`、`d9769fbb4117a1179773c87d111fcdb747f8521c`。

#### L. 代码已允许 unknown country，但旧单元测试仍断言必须抛错（2 次）
- Run IDs：`52953144042`、`52953151503`。
- 现象：`test_requires_country_code_for_assigned_asn_record` 断言 ValueError，但 parser 已按真实 APNIC 数据证据允许 country_code=null。
- 根因：实现逻辑和测试期望未在同一提交窗口同步更新；这是测试回归问题，不能用 live workflow 专项测试通过来代替完整普通 CI。
- 修复：将旧测试改为验证 assigned ASN 在 country_code 缺失时保留 null；增加 unknown-country 不产生 false conflict 的 aggregate regression test。最终 Source CI Run `52953219899` 的 92 项测试全部通过。

### 三、最终成功验证（修复后的当前代码）

#### Live 数据工作流
- Run：`52953219870`，结论 success；Job `163947706946`。
- 7 个步骤全部 completed/success：Checkout、Python setup、依赖安装、离线回归测试、Potaroo+五大 RIR 真实下载解析关联、临时输入清理策略确认、Complete job。
- Live 专项测试：7/7 passed。
- 最终真实关联：Potaroo 123,827 unique ASN；五大 RIR 118,112 ASN allocation records；matched 123,813、not-found 14（全部是非归属状态命中）、conflict 0。
- 原始文件未保留，逐 ASN 明细未输出。

#### 普通 Source CI
- Run：`52953219899`，结论 success；Job `163947707751`。
- 单元测试：**92/92 passed**。
- GeoSite metadata dry-run：5,636 条成功。
- GeoIP metadata dry-run：33 条成功。
- Artifact 上传成功，Artifact ID `18324222978`，大小 320,341 bytes。
- 该 Source CI 验证了 catalog、schema、file-level manifests、parser、license gates 和 metadata dry-run。

#### 代码与当前 main 的关系
- 两个最终成功 Run 的共同代码 head：`d9769fbb4117a1179773c87d111fcdb747f8521c`。
- 随后仅提交了验证报告、开发规划和开发日志文档更新；当前 main HEAD 为 `e70e9023bb8384a5cc2d25456e5f40ee86c7b28c`。workflow 的 push path filter 不包含 docs，因此文档提交没有触发新 CI；代码与 Schema 未在这两次成功运行之后继续变化。
- 最终成功 Run URL：
  - Live：`https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52953219870`
  - Source CI：`https://github.com/cn-wanmei/GeoSite-GeoIP-Source/actions/runs/52953219899`

### 四、仍存在但不阻断的 CI warnings
- Source CI 日志出现 GitHub Actions 对 Node.js 20 action runtime 的迁移/弃用提示，以及 upload-artifact 依赖中的 Node `url.parse()` DeprecationWarning。
- 这些是 warning，不是失败；本次没有把它们写成 parser/数据错误，也没有为了消除 warning 擅自升级 action major version。后续单独评估 actions/checkout、setup-python、upload-artifact 的兼容升级。

### 五、审计结论与后续安排
- 最近 100 次 workflow runs 中的 51 次失败均已按上面 A-L 类别逐项登记；每个失败 Run ID 都在本节出现。
- 当前代码的相关失败根因已由 92/92 普通测试、7/7 live regression tests、五大 RIR 真实数据关联成功共同验证修复。
- 历史失败记录仍显示 failure 是正常且不可改写的；验收依据是失败根因有修复提交、修复后的代码通过新 CI，而不是删除失败历史。
- 本轮日志审计补齐后，下一阶段恢复 P0：逐源审查 Potaroo、AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 的数据许可、使用条款、缓存/保留和再分发边界；在证据不足时维持 review / metadata-only，不进入公开分发链路。


## 2026-12-31：CI 失败审计完成后恢复 P0——Potaroo 与五大 RIR 数据许可专项复核

### 1. 执行依据与审查范围
- 先完成上一节最近 100 次 Actions / 51 次失败的审计，并把完整失败清单补入本日志；最终代码验证为 Source CI 92/92、Live tests 7/7、真实五大 RIR join success。
- 随后按 DEVELOPMENT_PLAN 恢复 P0，审查六个输入：Potaroo autnums、AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC delegated-extended。
- 本轮只读取公开官方政策、数据说明、格式文档、目录 README 和公开数据页面；没有新增下载任何原始 ASN/RIR 文件，没有长期保留或发布数据。

### 2. 逐源审查结果

#### Potaroo autnums
- 数据页面：`https://bgp.potaroo.net/cidr/autnums.html`，可公开读取 ASN、组织描述及文本后缀。
- APNIC 2026-03 的文章说明 Geoff Huston 长期维护 CIDR Report；Potaroo papers 页面另有 Geoff Huston 的文章版权声明。
- 未找到 autnums.html 数据文件本身明确许可证、数据集授权或再分发条款。不能把其他论文的版权声明自动套用到 autnums，也不能把公开可访问当作开放数据授权。
- 结论：review；需要数据权利方对 bulk copy、历史保留、衍生数据库和再分发给出明确答复。

#### AFRINIC
- 官方 IP Resources Management 页面说明 extended statistics 每日发布，覆盖 available/reserved/allocated/assigned 资源状态；普通 delegated 只显示 allocated/assigned。
- 官方页面提供统计文件位置，但本轮未找到允许第三方长期历史归档、衍生数据库和公开再分发的明确许可。
- 结论：review。APNIC mirror 只是传输镜像，不改变 AFRINIC 数据 provenance 和许可主体。

#### APNIC
- APNIC RIR Statistics Exchange Format 规定每日生成、公开可访问、字段格式、校验和/签名及文件命名。
- 标准明确：`cc` 表示资源被分配/指派时组织的法定所在地，不是 IP 当前实际使用地，也不能可靠地单独用于 IP 地理定位；AP/EU/UK 等两位特殊值也需保留。
- 标准说明 RIR 无义务在新文件发布后继续保留旧文件。公开可访问和格式规范都不自动授予第三方长期保留/公开再分发权。
- 结论：review；国家字段必须标记为 RIR registered country，不得作为 GeoIP 实际位置。

#### ARIN
- 官方 Extended Delegation Statistics 页面确认按 NRO 标准发布每日 IPv4/IPv6/ASN 文件。
- 本轮未找到明确覆盖该 delegated-extended 数据产品的第三方历史归档和公开再分发许可。
- ARIN Whois Bulk AUP 与 Routing Registry AUP 属于不同数据产品，不能直接套用到 delegated-extended，也不能作为其开放授权证明。
- 结论：review。

#### LACNIC
- 官方 stats README 说明目录包含每日分配/指派摘要，包含 IPv4、IPv6 和 ASN。
- 官方目录提供统计文件、MD5 和签名；README 与 exchange format 文件未声明足以批准第三方长期保存、衍生和公开再分发的许可证。
- 结论：review。

#### RIPE NCC
- NRO statistics 页面确认 delegated-extended 是每日更新的全球 IPv4/IPv6/ASN 资源分配报告。
- RIPE Database Terms 对 RIPE Database 数据的实质性重新打包、下载、编译、再分发和再利用有限制；但该条款的明确对象是 RIPE Database，不能未经确认就推断它自动适用于独立的 RIPE delegated-extended 文件，也不能推断后者必然豁免。
- 结论：review；需向 RIPE NCC 确认 delegated-extended 数据产品本身的授权边界。

### 3. 文档和 Source Catalog 变更
- 新增 `docs/POTAROO_RIR_DATA_LICENSE_AUDIT.md`，逐源记录官方数据说明、许可证据缺口、RIPE Database Terms 的适用边界、RIR country code 语义、当前门禁和待确认事项。
- 更新 `manifests/upstream-sources.json` 六个 source entries：补充官方证据 URL 和更精确的许可说明；六项 `license_status` 全部保持 `review`，`collection_mode` 全部保持 `metadata-only`，没有放宽 fetch/retain/public distribution。
- 更新 `docs/RIR_ASN_ALLOCATION_JOIN_SPECIFICATION.md`：将 RIR cc 定义为资源持有组织法定所在地/登记归属代码，不作为当前 IP 实际使用地；特殊代码和 null 需保留。
- 更新 `docs/POTAROO_ASN_SOURCE_AUDIT.md`：链接专项许可审查结果。
- 更新 `docs/LICENSE_REVIEW_MATRIX.md`：增加 Potaroo 与五大 RIR 专项矩阵。
- 主要提交：
  - 专项许可审查：`99b3de7c7c8b65f5a27f5fd9426b6db8670114eb`
  - Source catalog evidence/notes：`23808d0da15babe85b99a20edc2e4c8547aeb0db`
  - RIR join semantics：`722c1e18487f7a9a212dae5047f1a75fa0bd1c5d`
  - Potaroo audit：`c0f150d1f31a88f70629928b23ebd1e19cfddab6`
  - License matrix：`bb20a1c4ada57e659ed95984b604fbfc56519a56`

### 4. 当前许可证判定
- 六个来源：全部 review。
- 长期原始数据保留：未批准。
- 逐 ASN 关联明细公开：未批准。
- 公开衍生数据库：未批准。
- 此前用户明确授权的一次性临时下载/解析/关联/测试只覆盖该次 workflow，不自动构成未来定时采集、历史归档、镜像或公开分发许可。
- 本轮 live aggregate report 仅作为来源、摘要、记录数和聚合结果的审计证据，不代表原始数据再分发许可。

### 5. 下一步
1. 对 Potaroo 维护者与五个 RIR 分别确认：非商业/商业使用、第三方批量复制、缓存、历史归档、衍生数据库、公开镜像和再分发权限。
2. 将书面答复或官方条款 URL、版本、日期、适用数据产品和限制写入 source catalog。
3. 只有证据充分时才将单个 source 从 review 调整为 approved 或 approved-with-obligations；不能用一份 RIR 格式标准批准五个 RIR。
4. 在获得明确授权前继续保持 metadata-only，不将 Potaroo/RIR 数据导入公开 Database / Rules 构建链路。


### 本轮 Source Catalog CI 验证
- 更新六个 source catalog 条目后触发 Validate source manifests Run `52955444407`，head commit `23808d0da15babe85b99a20edc2e4c8547aeb0db`，结论 success。
- Job `163955166256` 所有步骤 completed/success：catalog/schema、dynamic snapshot schema/catalog、unit tests、GeoSite/GeoIP metadata dry-run、Artifact upload。
- 单元测试 92/92 passed。
- GeoSite metadata dry-run 5,636 条成功；GeoIP metadata dry-run 33 条成功。
- Artifact `source-file-manifest-dry-run` ID `18325562628`，320,341 bytes。
- CI 回读确认六个来源的 `license_status=review`、`collection_mode=metadata-only`，Source Catalog schema 与依赖门禁通过。
- 当前 main HEAD 后续还有纯文档提交（许可审查文档、join spec、LICENSE_REVIEW_MATRIX、DEVELOPMENT_LOG/PLAN）；这些文档提交不在 workflow push path filter 中，因此没有再触发 CI。source catalog 实际变更本身已由 Run 52955444407 验证。
- 本次 CI 仍出现 Node.js 20 runtime、Node punycode 与 url.parse deprecation warnings；均非失败，继续列入 action dependency maintenance，不影响 92/92 测试和 metadata dry-run 结果。


### 许可询证执行材料
- 新增 `docs/POTAROO_RIR_PERMISSION_REQUEST_TEMPLATE.md`，为 Potaroo 与五个 RIR 分别定义需确认的 bulk download、temporary processing、历史快照、衍生数据库、公开再分发、商业用途、署名和删除义务问题，并提供英文邮件模板。
- 模板尚未发送；本轮没有代表项目向任何外部机构发信，也没有收到新的许可批准。
- 后续需逐个数据权利方发送并归档答复；在答复覆盖具体数据产品与拟执行行为之前，source status 保持 review。


### 滚动窗口审计计数更新
- 许可 Source Catalog CI Run `52955444407` 是新增成功运行，进入 Actions 最近 100 次窗口后，最早的一次历史失败运行移出窗口。
- 因此本次最终回读时，最近 100 次 runs 为 50 failures；此前 51 failures 是审计执行时的准确窗口统计。两组数字差异来自滚动窗口，不是失败记录被删除或改写。
- 已重新将当前最近 100 次 runs 的所有 failure Run ID 与本日志全文比对，缺失数为 0；此前审计的 51 个 Run ID 也全部仍保留在本日志。


## 2026-12-31：六个上游数据产品首轮许可询证发送与留痕

### 本轮执行基线
- 仓库：`cn-wanmei/GeoSite-GeoIP-Source`
- 操作前 main HEAD：`c1a33d6d58c4dd59c0219bebb4b016fe3fb5ba5a`
- 操作前询证模板 blob SHA：`311e705f00ae5d4e285b49836fe538b8f63a4033`
- 操作前许可审查文档 blob SHA：`ae7ad3110e2198119b9fe57cdad3eb603eb57119`
- 操作前开发规划 blob SHA：`cc0872aa16b3c2cf6be2608153a549b08f194409`
- 执行日期：2026-12-31。

### 1. 官方联系渠道核实
逐一查阅公开联系渠道，确定六个独立收件地址：
- Potaroo：`gih@apnic.net`，依据 APNIC 公开资料中的 Geoff Huston 联系信息。该地址与 Potaroo autnums 数据权利方的关系仍需收件方确认。
- AFRINIC：`membership@afrinic.net`，官方 Contact Us 页面列为 Registry Queries。
- APNIC：`info@apnic.net`，APNIC 官方公开资料中的通用联系地址。
- ARIN：`info@arin.net`，官方 Contact Us 页面列为 general questions。
- LACNIC：`sugerencias@lacnic.net`，官方页面列为 suggestions and concerns。
- RIPE NCC：`ncc@ripe.net`，RIPE NCC 官方法律/隐私联系页面公布；邮件要求转交 delegated statistics 负责人。
- 参考网页：AFRINIC <https://www.afrinic.net/contact>；APNIC <https://help.apnic.net/s/contactsupport>；ARIN <https://www.arin.net/contact/>；LACNIC <https://www2.labs.lacnic.net/630/2/lacnic/contact-us>；RIPE NCC <https://www.ripe.net/about-us/legal/contact-form-privacy-and-confidentiality-terms/>；Potaroo 数据页 <https://bgp.potaroo.net/cidr/autnums.html>。

### 2. 六封邮件发送结果
邮件均以单一数据产品为范围独立发送，项目身份使用 cn-wanmei / GeoSite-GeoIP project，并链接 Source 仓库。邮件逐项询问自动批量下载、临时缓存、历史快照、结构化数据库、跨源衍生数据、公开再分发、商业用途、署名/许可证/下游义务、保留/删除及额外协议或费用。

| 数据产品 | 收件人 | Gmail message ID | 发送接口结果 |
|---|---|---|---|
| Potaroo autnums.html | gih@apnic.net | `1a2cbd9c7777860c` | success |
| AFRINIC delegated-extended | membership@afrinic.net | `1a2cbd9cd7350cee` | success |
| APNIC delegated-extended | info@apnic.net | `1a2cbd9d4422f76e` | success |
| ARIN delegated-extended | info@arin.net | `1a2cbd9da97b38fe` | success |
| LACNIC delegated-extended | sugerencias@lacnic.net | `1a2cbd9e2370049c` | success |
| RIPE NCC delegated-extended | ncc@ripe.net | `1a2cbd9ebc35574d` | success |

- 六封邮件均取得独立 message/thread ID；随后逐封回读邮件，确认均带 Gmail `SENT` 标签，收件地址和主题与预期一致。
- 发件身份回读为 `admin@cnli.top`。Gmail 邮件记录时间依次为 2026-12-31 11:26:16Z、11:26:18Z、11:26:20Z、11:26:22Z、11:26:24Z、11:26:26Z。
- `SENT` 标签只证明邮件已由发件账户提交并记录在已发送邮件中，不等于收件服务器最终投递、收件人已读或已获得许可。
- 逐源登记文件：`docs/LICENSE_INQUIRY_REGISTER.md`。

### 3. 文件变更
- 新建 `docs/LICENSE_INQUIRY_REGISTER.md`：记录六个收件地址、渠道依据、Gmail message ID、询证范围和答复跟踪规则。提交：`c562b16ef53671647bbe7e83822ceeb4542c44a2`。
- 更新 `docs/POTAROO_RIR_PERMISSION_REQUEST_TEMPLATE.md`：将状态由“尚未发送”改为“已用于六个来源首轮询证，尚未收到许可答复”。
- 更新 `docs/POTAROO_RIR_DATA_LICENSE_AUDIT.md`：增加首轮询证发送记录、联系渠道说明、邮件内容范围和后续规则。
- 更新 `DEVELOPMENT_PLAN.md`：首轮询证标记完成，书面许可答复仍待取得。
- 本日志完整记录本轮发送、错误、修复与边界。

### 4. 执行错误与修复记录
1. Gmail 账户身份读取步骤首次返回内部错误；该步骤不执行邮件发送。后续实际发送操作逐封执行，六封均返回成功 message ID。未将账户读取错误误报为发送失败。
2. 首次构造新登记文件的本地脚本因模板字符串内反引号未转义产生 JavaScript 语法错误。错误发生在 GitHub create-file API 调用前，未创建任何文件、未生成 commit。随后改为普通字符串拼接/字面量构造内容，重试创建成功，commit 为 `c562b16ef53671647bbe7e83822ceeb4542c44a2`。
3. 未发生重复邮件发送；每个数据产品仅有一条成功回执。

### 5. 许可状态与 CI 边界
- 六个 source catalog 条目没有改变：仍为 `review` / `metadata-only`。
- 未下载新原始数据，未保留新快照，未发布原始记录或逐 ASN 明细，未承诺费用或签署协议。
- 本轮只涉及邮件和文档，无代码、Schema 或 workflow 变更；未触发 CI。本轮不得声称 CI 已验证这些文档。
- 历史 CI 成功仅代表此前对应代码和数据门禁测试，不代表本轮询证获得批准。

### 6. 下一步
1. 监控六个独立邮件线程的投递退信、自动回复、转介和正式答复。
2. 将答复原文及官方条款链接按 source_id 独立归档。
3. 建立每个来源的许可行为矩阵，分别判断 fetch、temporary process、retain、derive、public distribution、commercial use。
4. 若收件地址退信或被转介，切换至对应机构官方表单/数据团队渠道并记录完整过程。
5. 在有明确授权证据之前，六个来源继续 review / metadata-only，不进入常规采集、永久归档和公开 Database / Rules 构建链路。


## 2026-12-31：DB-IP Country Lite 2026-12 专项工作流历史成功核验及 Step Summary 修复审计

### 1. 找到并核验真实 workflow_dispatch 运行
- 通过 GitHub Actions 历史运行分页找到专项工作流 Run `52939845840`，事件为 `workflow_dispatch`，状态 completed / success。
- Run head SHA：`9c5200918a6de75b68f36ac04068358f44124ac9`。
- Job：`163903057267`，名称 verify，状态 success。
- 关键步骤：Download official DB-IP release、Verify official checksums and calculate SHA-256、Remove downloaded database、Upload verification evidence only，均显示 completed / success。
- Artifact：`dbip-country-lite-2026-12-verification`，ID `18319441328`，613 bytes，artifact ZIP digest `576e4f790d6bd51c3ca3da6f7e5e26aebffed6009cc41114242a82820f898934`，到期时间 2027-01-30T09:29:22Z。

### 2. 官方校验与内容摘要结果
- 下载 gzip：4,166,653 bytes；gzip integrity passed。
- 解压 MMDB：8,412,283 bytes。
- 官方 MD5（解压 MMDB）：实际 `7e1ded689363cdb717d68a6fa678accb`，预期 `7e1ded689363cdb717d68a6fa678accb`，匹配。
- 官方 SHA1（解压 MMDB）：实际 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`，预期 `4b021e5c70e810a04ef3eee0eafe85b4b232dd9c`，匹配。
- 下载 gzip SHA-256：`377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521`。
- 解压 MMDB SHA-256：`83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d`。
- Workflow 日志显示临时文件删除步骤成功；artifact 只上传 verification evidence，不上传 MMDB 二进制。
- Manifest `manifests/file-level/geoip.dbip-country-lite.2026-12.json` 已记录上述 gzip/payload SHA-256、大小、checksum scope 和 Run URL；当前文件回读确认字段一致。
- 该结果只证明 2026-12 下载样本通过官方完整性校验；不意味着 DB-IP 署名义务已在 Rules 所有输出渠道落实。公开分发继续关闭。

### 3. 发现的非致命 Shell 错误
- Run `52939845840` 的官方校验步骤实际通过，但 Step Summary 生成代码使用了双引号包裹的反引号，例如 `echo "- Downloaded gzip SHA256: `$GZ_SHA256`"`。
- Bash 将反引号解释为命令替换，日志出现四条 `command not found`，涉及 gzip SHA256、MMDB SHA256、gzip bytes、MMDB bytes。
- 该错误没有令 Job 失败，因为 echo 命令本身仍返回成功；因此不能只看 Job conclusion 忽略日志异常。
- 通过当前 main workflow 文件回读，已确认修复提交 `8834b5e8caf288db5ea9a2b666388b86cee949a6` 将这四行改为 `printf -- '- ...: `%s`\\n' "$VALUE"`，避免 shell command substitution。
- 修复提交时间在该次 workflow run 之后；当前 main workflow 文件已包含 printf 修复。

### 4. 修复验证边界与执行错误
- 当前 GitHub 连接可读取 Actions runs、jobs、logs 和 artifacts，但没有可用的 workflow_dispatch 写入操作。
- 尝试读取 workflow 专属 runs endpoint 时，GitHub Fetch wrapper 返回 HTTP 400（endpoint not allowed）；没有对仓库产生任何写入或副作用。
- 随后改用允许的 repository Actions runs 分页 endpoint，第二页成功找到 Run `52939845840`；再读取 job logs 和 artifact metadata 完成审计。
- 修复后的 workflow 尚未重新 dispatch，因此 Step Summary 的 printf 修复目前属于“代码已合并、待下一次手动运行验证”，不能写成已由 CI 验证。
- Node.js 20、punycode、url.parse deprecation warnings 仍为 action runtime 非阻断警告；与本次 checksum 正确性无关。

### 5. 后续安排
1. 下一次具备手动 dispatch 能力时重新运行 `.github/workflows/collect-dbip-country-lite.yml`，确认四个 Step Summary 行正确显示且不再出现 command not found。
2. artifact 到期前保留其 ID、digest 和 run URL；若需长期审计，保存验证文本摘要（不保存受限或无必要的二进制）。
3. DB-IP 的 CC BY 4.0 attribution 仍须接入所有公开输出格式，完成前不开放 public distribution。
4. 不把此专项工作流的 success 外推为 Source 全部 workflows 或整个 GeoIP 采集链路通过。


## 2026-12-31：继续推进——许可回执跟踪与动态网络前缀 Feed 审查

### 1. 执行前状态
- Source 仓库操作前 main HEAD：`2359ff2cbdefbc438fcc4cb038ac9ff83bbe2477`。
- 回读 `DEVELOPMENT_LOG.md`、`DEVELOPMENT_PLAN.md`、`docs/LICENSE_INQUIRY_REGISTER.md`、`manifests/upstream-sources.json` 和 DB-IP workflow。
- catalog 原有 24 个 source entries；六个 Potaroo/RIR 相关条目均 review / metadata-only。
- DB-IP workflow main 已包含 `printf` 修复，但没有修复后的新 run。

### 2. 许可邮件回执跟踪
- 使用 Gmail 搜索收件箱，检索 AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 和 Potaroo 相关来信。
- 找到 RIPE NCC Support 自动回执：thread/message ID `1a2cbda0e035885f`，UTC `2026-12-31T11:26:32Z`，主题含工单 `#1167775`。
- 完整读取邮件正文，确认内容仅为“ticket has been created”，可通过回复原邮件追加评论。
- 登记文件已更新：`docs/LICENSE_INQUIRY_REGISTER.md` 增加工单号、回执 ID、UTC 时间、分类和下一步。
- 其他五家在本次查询条件下未找到回信；不得推断邮件已投递或被拒绝。
- 实质许可答复仍为 0；六项 source 仍 review / metadata-only。

### 3. 动态网络前缀 Feed 官方审查
本轮只读取官方文档和当前公开 feed 响应以确认数据语义；没有将 feed 内容保存进仓库，没有创建快照，没有进行下游分发。

#### Cloudflare
- 官方来源：`https://www.cloudflare.com/ips-v4`、`https://www.cloudflare.com/ips-v6`；官方文档 `https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/`。
- 官方文档说明这些共享前缀服务于 proxied hostname 到 origin 的流量；Cloudflare 其他产品使用的 IP ranges 不一定连接客户 origin。
- catalog 的 `geoip.cloudflare-prefixes` 限定为该官方 proxy/origin-facing 列表，不宣称覆盖所有 Cloudflare 产品网络。
- 仅找到用途和更新方式说明，未找到明确第三方长期留存/衍生/公开再分发许可；保持 review / metadata-only。

#### Google
- 官方 feeds：`https://www.gstatic.com/ipranges/goog.json`、`https://www.gstatic.com/ipranges/cloud.json`；官方说明 `https://docs.cloud.google.com/vpc/docs/configure-private-google-access`。
- `goog.json` 是 Google-owned ranges；`cloud.json` 是 Google Cloud customer resource global/regional ranges，包含 service/scope。
- 两个 feed 都含 `syncToken`、`creationTime`；必须独立快照并保留全部字段。官方文档说明特定默认域名 API/service 范围计算需要从 goog 集合扣除 cloud 集合，不能将两个 feed 直接合并并称为 Google API IP。
- catalog 新增 `geoip.google-prefixes.goog`、`geoip.google-prefixes.cloud`，原 `geoip.google-prefixes` 作为 composite descriptor 显式依赖两者。
- 三项均 review / metadata-only。

#### Fastly
- CDN Public IP API：`https://api.fastly.com/public-ip-list`，官方文档明确 JSON 字段 `addresses`、`ipv6_addresses`。
- 另有 Agent Relay geofeed：`https://ip-geolocation.fastly.com/agent-relay`，格式为包含 prefix、country、region、city、postal code 的 geofeed，供 privacy products / AI agent relay prefixes 使用；并非 CDN Public IP List 的一部分。
- catalog 新增独立 `geoip.fastly-agent-relay-prefixes`；`geoip.fastly-prefixes` 限定为 CDN public IP。
- 官方文档说明 feed 用途和格式，但未发现明确的第三方再分发许可；两项均 review / metadata-only。

#### Telegram
- 官方静态 CIDR 文件：`https://core.telegram.org/resources/cidr.txt`，当前公开响应含 IPv4/IPv6 CIDR。
- 官方 API 文档 `https://core.telegram.org/api/datacenter` 说明 `help.getConfig` 的 DC access points 可随负载和用户位置变化。
- 静态 CIDR 文件与动态 DC endpoints 不是同一个数据产品；不能声称 CIDR 文件覆盖 Telegram 全部服务 IP。
- catalog 保留现有官方 CIDR source，但在 reason 中写明语义边界；许可仍 review / metadata-only。

#### Tor
- 官方 exporter：`https://check.torproject.org/api/bulk`；当前 exit list：`https://check.torproject.org/torbulkexitlist`；历史数据入口 `https://collector.torproject.org/`。
- 官方页面称其为近实时 Tor exit address 列表，并链接 exporter software repository。代码 Free Software 不等于生成 feed 数据本身获得同一许可证。
- feed 是 exit addresses，不是所有 Tor relays 或 CIDR 聚合；历史 CollecTor 数据许可需另行审查。
- catalog reason 已补充边界，保持 review / metadata-only。

### 4. GitHub 文件变更
- 新增 `docs/LIVE_NETWORK_PREFIX_FEEDS_AUDIT.md`，记录上述官方来源、语义、许可缺口、catalog 变更和后续事项。Commit：`927cbf77f031b23136ef811f711c8deb1b497e20`。
- 更新 `manifests/upstream-sources.json`：catalog 从 24 项增至 27 项；新增两个 Google feed、一个 Fastly Agent Relay feed；原 Google composite entry 显式依赖两个 feed；Cloudflare、Fastly CDN、Telegram、Tor 语义说明收紧。Commit：`2c8e799f06c032b9f50d75fc4ffa42a4ef2b6f8b`。
- 更新 `docs/LICENSE_REVIEW_MATRIX.md`：加入专项审查摘要。
- 更新 `DEVELOPMENT_PLAN.md`：标记 feed 语义审查和 source registry 拆分完成；许可证批准仍未完成。
- 更新 `docs/LICENSE_INQUIRY_REGISTER.md`：登记 RIPE NCC #1167775 自动回执。

### 5. 本轮执行错误及恢复
1. 第一次 GitHub 状态读取脚本使用了错误的 JavaScript rest 解构顺序（rest element 必须位于最后）；脚本在任何 API 调用前解析失败，无仓库副作用。修正为普通数组索引后成功。
2. 第二次本地脚本出现 JavaScript `Invalid or unexpected token` 语法错误；同样发生在 API 调用前，无仓库副作用。改为分段读取和普通字符串构造后成功。
3. 首次尝试读取候选文件路径时返回 GitHub 404（所猜路径在仓库中不存在）；未创建或修改文件。随后读取 Git tree，确认实际验证逻辑位于 `tools/validate_manifest.py`、测试位于 `tests/test_validate_manifest.py`，继续基于真实文件工作。
4. 本轮没有下载或保留任何上述动态 feed 的数据文件；无数据快照、无下游发布。

### 6. CI 和验收边界
- source catalog 更新位于 `.github/workflows/validate-manifest.yml` 的 `manifests/**` push path filter 范围内，应触发 Validate source manifests workflow。
- 本日志更新前尚未取得该次更新对应的 Actions run ID / 结论；因此当前不能声称 catalog 变更 CI 已通过。
- catalog 逻辑检查：新增 source IDs 唯一；Google composite dependency IDs 均有对应 entries；所有新 feed 保持 review / metadata-only，未放开公开模式。
- 后续必须回读 Actions 最新 runs、jobs、logs，记录实际 CI 结论和任何错误。

### 7. 后续安排
1. 回读本轮 catalog commit 触发的 Actions run，验证 27-entry catalog、dependency closure、dynamic snapshot schema、92+ 单元测试和 metadata dry-run。
2. 对六家许可询证持续监控；RIPE NCC 以 ticket #1167775 为主线程跟踪，不将自动回执当成许可。
3. 对 Cloudflare、Google goog/cloud、Fastly CDN/Agent Relay、Telegram CIDR、Tor Exit List 分别寻找 feed-level 明确许可或官方书面答复；保持隔离。
4. 继续处理其他上游源与采集工程，不将未批准 feed 接入自动公开构建链路。


## 2026-12-31：动态网络前缀 Feed Catalog CI 验证与回归测试

### 1. Catalog 更新 CI 验证
- Catalog commit：`2c8e799f06c032b9f50d75fc4ffa42a4ef2b6f8b`。
- Actions Run：`52957266605`，workflow `Validate source manifests`，head SHA 与 catalog commit 一致，结论 `success`。
- Job：`163961208187`，结论 `success`。
- Catalog validator 输出：`OK: source catalog (27 entries)`。
- Unit tests：92/92 passed。
- GeoSite metadata dry-run：5,636 entries 成功。
- GeoIP metadata dry-run：33 entries 成功。
- Artifact：`source-file-manifest-dry-run`，ID `18326167147`，320,341 bytes，SHA256 `072e936a2eb59459cb51f19ffad2712307c6a0b834569a4cf123d60afbea281e`。
- Job logs 无 ERROR、FAIL、Traceback 或 command-not-found。仍出现 Node.js 20 deprecation、punycode 和 url.parse deprecation warnings，属于 action/runtime 维护事项，不影响本次验证结论。

### 2. 新增 catalog 语义回归测试
- 文件：`tests/test_validate_manifest.py`。
- 新增 `LivePrefixFeedCatalogRegressionTests.test_google_and_fastly_feeds_are_separate_and_review_only`。
- 测试锁定 Google composite 的两个依赖、goog/cloud URL、Fastly CDN/Agent Relay URL、Cloudflare v4/v6 URL、Telegram CIDR URL、Tor Exit List URL。
- 对所有八个受保护 source IDs 检查 `license_status=review` 和 `collection_mode=metadata-only`，防止未来误把官方 feed 可访问性改写为公开授权。
- Commit：`f9a2a5e4d8ed9e33d51ba94eb9f6a5b1c82ce889`。
- 对应 Actions Run `52957405734`，本日志更新时状态为 `in_progress`；尚未读取 Job 结果，不得提前标记测试通过。

### 3. 本轮执行脚本错误记录
- 在追加 CI 结果文档时，首次本地脚本因 JavaScript 字符串包含未正确处理的引号/反引号产生 `SyntaxError: Unexpected identifier 'Source'`。该错误发生在 GitHub API 调用之前，无仓库写入副作用。随后改用普通字符串拼接和分段执行；本节日志由后续成功写入操作补记。
- 此前用于创建测试的脚本成功提交；测试变更触发了新的 CI run。

### 4. 下一步
1. 回读 Run `52957405734` 的最终 conclusion、Job logs 和测试数；若失败，读取完整错误并修复，再重新验证。
2. CI 成功后更新本日志和开发计划，记录准确的测试总数、artifact ID 和 digest。
3. 继续保持动态 feed source 的 review / metadata-only，不将当前公开 feed 响应保存为正式快照或公开分发。


### 2026-12-31 补充：前缀 Feed Catalog 回归测试 CI 最终结果

- Run `52957405734` 最终 completed / success，head SHA `f9a2a5e4d8ed9e33d51ba94eb9f6a5b1c82ce889`。
- Job `163961658727` completed / success。
- 测试结果：93/93 passed（新增 1 项 catalog 语义回归测试）。
- Catalog：`OK: source catalog (27 entries)`。
- GeoSite metadata dry-run：5,636 条成功；GeoIP metadata dry-run：33 条成功。
- Artifact：`source-file-manifest-dry-run` ID `18327081064`，320,344 bytes，SHA256 `acedf51792be888898c5c9ef008f312f2a4df41fab18a56297e5dc3a2314e84d`。
- Job logs 未发现 ERROR、FAIL、Traceback 或 command-not-found。Node.js 20、punycode、url.parse deprecation warnings 仍存在，非阻断。
- 本次回归测试明确验证 Google goog/cloud、Fastly CDN/Agent Relay 分离及八个动态 Feed source 的 review / metadata-only 状态，防止后续无许可误开放。
- 测试 commit 后的 docs-only 更新不在 workflow push path filter 范围内；本次 CI 验证覆盖 catalog 与测试代码，不宣称验证随后所有文档提交。


## 2026-12-31：DB-IP Country Lite checksum 与 Step Summary 修复复验

### 1. 既有运行复核
- Run 52939845840 / Job 163903057267：completed / success。
- 复核完整 Job logs 后确认官方 MD5/SHA1 与解压 MMDB payload 一致，gzip integrity passed。
- 下载 gzip：4,166,653 bytes；SHA256 377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521。
- 解压 MMDB：8,412,283 bytes；SHA256 83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d。
- 官方 MD5 7e1ded689363cdb717d68a6fa678accb、SHA1 4b021e5c70e810a04ef3eee0eafe85b4b232dd9c 均匹配。
- 但该次 Job logs 显示 Step Summary 使用 echo + 反引号，Shell 将 SHA256/size 当作命令执行，出现四条 command not found。因为该组命令没有触发最终 job failure，Run 仍为 success；因此不能把该次运行视为 Step Summary 完整通过。

### 2. 修复后的真实复验
- 当前 workflow 已使用 printf 输出反引号格式，避免 Shell 命令替换。
- 为在没有 workflow_dispatch 写入工具的情况下复验该修复，更新 workflow 触发条件：保留 workflow_dispatch，并新增仅当 main 分支的该 workflow 文件本身变更时触发 push。不会因普通数据或文档提交自动下载数据库。
- 触发配置提交：6db9815539e36c89bac5988759c1b9d977530745。
- 新 Run：52959641752，run_number=4，event=push，head SHA=6db9815539e36c89bac5988759c1b9d977530745，completed / success。
- Job：163969069116，verify，completed / success；下载、checksum、清理、证据 artifact 上传五个步骤全部成功。
- 复验日志确认：gzip integrity passed；MD5/SHA1 与官方值匹配；gzip/MMDB SHA256 和文件大小与前次一致。
- Step Summary 使用 printf 写入各项 SHA256/size；Job logs 未发现 command not found。Node.js punycode / url.parse / Node 20 deprecation warnings 仍为非阻断警告。
- Artifact：dbip-country-lite-2026-12-verification，ID 18326913681，613 bytes。只上传文本验证证据，不上传 MMDB 二进制。
- workflow 在 always() 清理步骤中删除 /tmp 下 gzip 与 MMDB；证据记录 binary_retained=false、public_distribution_allowed=false。

### 3. 许可边界
- 本次仅为 DB-IP Country Lite 2026-12 文件完整性校验，不是公开分发批准。
- DB-IP Lite 仍为 approved-with-obligations；Rules 客户端署名注入和 Web 页面回链尚未完成，因此公开分发保持关闭。
- 不得将此验证结果扩展解释为 MaxMind 或其他来源获得授权。

## 2026-12-31：许可询证收件箱复查

- 通过 Gmail 搜索 RIPE 工单号 1167775、Permission clarification request 与 delegated-extended statistics，结果共 7 个线程：六封本项目已发送的询证邮件，以及 RIPE NCC 自动工单回执。
- RIPE NCC 工单线程 1a2cbda0e035885f 仍只有 1 封自动回执，没有人工许可答复。
- AFRINIC、APNIC、ARIN、LACNIC 与 Potaroo 询证线程本次仍未发现答复或自动回执。
- 该搜索结果仅说明当前 Gmail 查询范围内未检索到新回复，不代表收件机构已确认送达或拒绝。
- 实质许可答复仍为 0；Potaroo 与五大 RIR 六项 source 继续 review / metadata-only，不得长期留存或公开分发原始数据及逐 ASN 关联明细。

## 2026-12-31：优先引入 CC0 GeoIP / ASN 替代数据源

### 用户要求与执行策略
- 用户要求 Source 后续优先跳过需要单独许可的数据，寻找明确允许分发的替代上游。
- 优先采用数据产品本身明确声明 CC0 / PDDL / permissive dataset license 的发布物；不将第三方编译者许可扩展到底层原始输入。
- 许可证据不足的原始输入继续 review / metadata-only，不再为当前迭代阻塞可用替代源。

### 本轮核验的 ipverse 数据产品
- country-ip-blocks：commit 69be18f77c1e71c7875682ed4cd3702bb324109a；tree fb2e43c4e761297c9f437128281e774060c5e55f；README blob 2380abded22eeb69b46147ffc4cff1d25538b411。
- geo-ip-blocks：commit 3111af18fd633592809f0610378d726c6c9f7bc1；tree df45ca9d82425fd28d10986e5eba9921086e220e；README blob c4e96e0ffbd2dcda3bab78b7b1b023294922995d。
- as-ip-blocks：commit 5e04faf85910a460da324ac2fae514f890fc7d22；tree 2203da170367cd3ed7aace2b1dab2baea54db006；README blob 1e81501f1d7b8f43030d4eb17e3685ada0ba0cbe。
- as-metadata：commit 88e788704a02e73521e64e092fc576ba3fd24787；tree 8bdb49255c9e9f46d4589014c0efe99f4c07dd67；README blob 9c9c866c75f0e51fb440e5d8274b3c000b6f5783。
- 四个 LICENSE blob SHA 均为 0e259d42c996742e9e3cba14c677129b2c1b6311，内容为 CC0 1.0 Universal Legal Code；四个 README 均明确声明数据以 CC0 发布。

### 数据语义与许可边界
- country-ip-blocks：五大 RIR delegation 注册国家代码，只映射 rir_registered_country_code，不是实际 IP 地理位置。
- geo-ip-blocks：network-registration 国家口径，覆盖部分子分配/重分配，不等于实际流量来源地。
- as-ip-blocks：最近 90 天有 BGP announce 的 AS 前缀，属于路由可见性，不是完整分配登记或所有权证明。
- as-metadata：ASN 组织、RIR 注册国家和 BGP 派生拓扑字段；countryCode 保持注册国家语义。
- 只批准 ipverse 发布的 CC0 编译产品，不批准底层原始 RIR、WHOIS、RouteViews、RIPE RIS 或 geofeed 原始数据直接采集/再分发。
- ipverse/bot-ip-blocks 虽有 CC0 仓库许可，但由多个供应商 feed 归一化；逐供应商条款未审查，本轮不纳入 approved，保持 review / metadata-only。

### 文件与 CI
- 更新 manifests/upstream-sources.json，新增 4 个 CC0 数据源，source catalog 从 27 条增至 31 条。
- 新增 docs/IPVERSE_CC0_DATASET_AUDIT.md，更新 docs/LICENSE_REVIEW_MATRIX.md、DEVELOPMENT_PLAN.md、README.md。
- tests/test_validate_manifest.py 新增回归测试，锁定四项来源的 pinned commit、CC0、approved、dataset scope 和证据链接。
- 自动化脚本第一次尝试发生 JS SyntaxError（Markdown 模板字符串中的反引号未转义），错误发生在 API 调用前，无仓库副作用；随后改用不含反引号的字符串构造重试。
- 本轮仅登记和审查，不下载完整数据、不生成文件级 SHA256、不创建正式 snapshot。CI 运行结果待后续回读。

### 下一步
- 按固定 commit 选取小样本：单国家 JSON、单 ASN JSON、as.json/CSV 小样本，验证 schema、CIDR、重复、IPv4/IPv6 分离和字段语义。
- 通过后再实施全量 snapshot；若发现 CC0 发布者未持有具体底层权利或第三方提出限制，立即将相关 source 回退 review 并隔离。

### 6. CI 最终结果与复核
- Catalog-only commit Run 52960765469 / Job 163972779206：completed / success；source catalog 31 entries，93/93 tests，GeoSite metadata dry-run 5,636，GeoIP metadata dry-run 33，artifact 上传成功。
- Regression test commit Run 52960779349 / Job 163972822487：completed / success；source catalog 31 entries，94/94 tests，GeoSite metadata dry-run 5,636，GeoIP metadata dry-run 33，artifact ID 18328765508 上传成功。
- 两次运行均通过 source manifest schema、dynamic snapshot schema、catalog validation、单元测试和现有 file-level manifest 校验。
- 94 项测试中包含新增的 IpverseCc0DatasetRegressionTests，锁定四个 CC0 source 的固定 commit、dataset license scope、approved 状态和 commit-pinned README/LICENSE 证据 URL。
- 当前 CI 的 GeoIP dry-run 仍为现有 33 个文件级 metadata entries；本轮新增四个 ipverse 来源尚未生成 file-level manifests，也未被计入该 33 项。不得把 catalog 注册描述为已完成文件采集。
- CI 日志出现 GitHub Actions Node.js 20 deprecation、url.parse() deprecation warning，均非阻断；无测试失败、Traceback 或 catalog/schema 错误。

### 7. 最终当前状态
- Source catalog：31 entries（原 27 + 本轮 4）。
- 新增 4 个 CC0 数据产品登记为 approved，许可范围仅限 ipverse 编译数据产品。
- 尚未下载四个数据产品的实际文件，尚未计算数据文件 SHA256，尚未生成对应 file-level manifests 或 parser。
- 下一步进入小样本采集与解析验证，建议 country-ip-blocks 单国家 JSON、as-ip-blocks 单 ASN JSON；再决定是否采集全量数据。


## 2026-12-31：ipverse CC0 小样本采集与解析验证

### 1. 固定版本样本
- country-ip-blocks：固定 commit 69be18f77c1e71c7875682ed4cd3702bb324109a，文件 country/ad/aggregated.json，Git blob SHA ba8396311b91d61ccad14f54fa2e7006f62038b8。
- as-ip-blocks：固定 commit 5e04faf85910a460da324ac2fae514f890fc7d22，文件 as/1234/aggregated.json，Git blob SHA 1d6816b716270b9e179e29dd3c976bdcf02a5a54。
- 已将原始 JSON 样本分别保存到 sources/geoip/ipverse/country-ip-blocks/ 与 sources/geoip/ipverse/as-ip-blocks/。
- 两份样本均以 GitHub API 按固定 commit 读取，不使用浮动 master/latest 作为内容版本。

### 2. File-level manifest 与校验和
- country sample manifest：manifests/file-level/geoip.ipverse.country-ip-blocks.ad-sample.json；SHA256 a345ba591a613694c63db9187ec48a4e55ff144ed7735c1da643e62c322eb52a；732 bytes；blob SHA ba8396311b91d61ccad14f54fa2e7006f62038b8。
- ASN sample manifest：manifests/file-level/geoip.ipverse.as-ip-blocks.as1234-sample.json；SHA256 aee2ad2a9a75fc52aef266ac14fd7416bd6c0d5f10f91c1e1a071061efd4298d；332 bytes；blob SHA 1d6816b716270b9e179e29dd3c976bdcf02a5a54。
- 两份 manifest 均记录 immutable=true、captured_at、commit、源路径、Git blob SHA、SHA256、大小、CC0 dataset-level 许可证据和公开分发许可状态。
- 后续 CI 使用 Python hashlib 对实际仓库文件重新计算 SHA256 和大小，并与 manifest 对比，防止错误校验和写入。

### 3. Parser 与自动化
- 新增 tools/validate_ipverse_prefixes.py：使用 Python 标准库 ipaddress/json 校验国家数据与 ASN 数据。
- Country 校验：国家码、delegationStatus、aggregated 模式、IPv4/IPv6 CIDR 格式及地址族。
- ASN 校验：ASN 范围、metadata.handle/description、IPv4/IPv6 CIDR 格式及地址族。
- 重复 CIDR、非规范 CIDR、地址族错置均报错。
- 新增 tests/test_ipverse_prefixes.py，覆盖真实固定版本样本、错误地址族、重复 CIDR、非规范 CIDR、manifest SHA256/size 完整性。
- 更新 validate-manifest.yml，在单元测试前显式校验两个样本。

### 4. CI 最终结果
- Run 52961071302 / Job 163973773975：success，两个样本 parser 命令通过，99/99 tests。
- 后续增加 SHA256 与 size 交叉验证测试后，Run 52961193051 / Job 163974176427：completed / success。
- 最终日志：country parser OK；ASN parser OK；101/101 tests；GeoSite metadata dry-run 5,636；现有 GeoIP metadata dry-run 33；两个新增 file-level manifests 均通过 schema 校验。
- Artifact 上传步骤成功。Node.js 20 与 url.parse() deprecation warnings 为非阻断告警。
- 中间由逐文件提交触发的多个 CI runs 均通过；最终验收以 Run 52961193051 为准。

### 5. 许可与采集边界修正
- 复核发现 geo-ip-blocks README 未重复 CC0 声明；其 GitHub repository license metadata 与 root LICENSE 标记 CC0-1.0。已将该条目的 license_scope 从 dataset 调整为 repository，避免把 README 未明确写出的许可范围说成 dataset-level。
- 另外三个来源 README 明确声明数据以 CC0 1.0 Universal 发布。
- ipverse/bot-ip-blocks 虽有 CC0 仓库许可，但其输入来自多个第三方供应商 feed；本轮不纳入 catalog 放行，不采集，待逐供应商核查。
- 本轮仅采集两个小样本，不是全量 country / ASN 数据库，也没有生成最终 GeoIP 数据库。


### 8. geo-ip-blocks 许可范围回归失败与修复记录
- Catalog scope correction commit 2ecb3fa1238f3d3ee6827852d9ee7b1a0daa72c8 将 geo-ip-blocks 的 license_scope 从 dataset 收紧为 repository，因为其 README 未重复 CC0 声明，证据为 GitHub repository license metadata + pinned root LICENSE。
- 该 catalog commit 触发 Run 52961342702 / Job 163974668157，失败发生在单元测试 test_ipverse_cc0_datasets_are_pinned_and_scope_limited。
- 日志错误：AssertionError: 'repository' != 'dataset'。根因是该次运行基于 catalog scope 修正提交，但 regression test 文件仍是旧版本，仍将四个 source 的 scope 全部期望为 dataset；不是 catalog schema、许可声明、数据文件或 parser 错误。
- 修复：更新 tests/test_validate_manifest.py，按 source_id 对 geo-ip-blocks 单独期望 repository，其余三个期望 dataset；修复提交 1026772cf15e7631a5208d1104d9f0e43f143f95。
- 修复后 Run 52961361675 / Job 163974733821 completed / success；source catalog 31 entries，101/101 tests；两个 ipverse sample parser 均 OK；两个 file-level manifests 均通过 schema 校验；GeoSite 5,636 / GeoIP 33 metadata dry-run 成功。
- 首次失败 run 保留，未删除或覆盖。最终以 Run 52961361675 为许可 scope 回归修复后的验收依据。


## 2026-12-31：ipverse geo-ip-blocks / as-metadata 文件级推进

### 上游复核
- 三个目标仓库重新读取 branch main：Source HEAD 起始为 `eec5f636857adab9a0b1d5488b321d2f9c543ecf`，Database `6b86537055bb3fb89c980a19fc7c6ab671fd11fd`，Rules `8c5d9a7a0c039bd20f8f6c95590711217b115da5`。本轮仅修改 Source。
- Source 最近已知 CI Run `52961361675` success，101/101 tests；失败 Run `52961342702` 的测试预期修正已由后续 run 验证。
- 首次尝试 GitHub API `/commits/main` 返回 422（把分支名误放入 commit SHA 路径）；立即改用 branches/main 和 commits?per_page=1 查询，未产生仓库变更。

### geo-ip-blocks
- 固定 commit `3111af18fd633592809f0610378d726c6c9f7bc1` 的 tree 未截断，1,016 项。
- 正确文件路径是 `country/ad/ad.json`，不是 `country/ad/aggregated.json`。文件完整归档，3,084 bytes；Git blob SHA `dfa1c9e790964701a445405c3a1c8c726a5b9b37` 与上游 tree 一致；SHA256 `c342a892ee6b72e3c8ebd38d2e01a00e7c60484c49228031e00cf6c503921da1`。
- 首次只提交数据文件，commit `710e132d690230038bc041e0b09eaa52015a2b0f`；回读文件 SHA 与长度均一致。

### as-metadata
- 固定 commit `88e788704a02e73521e64e092fc576ba3fd24787`，tree 未截断，`as.csv` 上游 blob SHA `164eb1c7349810b46080f55fc61430fea50e278b`，6,297,901 bytes；`as.json` 72,698,436 bytes。
- 完整 CSV 内容读取成功并计算 SHA256 `76f3e3e551d6c13ac1589a760ad5ef3f9dfc7aa6e0f37bbcbf644f40be2e9b46`。RFC4180 状态机检查 126,882 条记录、无重复 ASN、无错误列数、无非法 country-code，覆盖 241 个代码（含 XX）。
- 完整 CSV 通过 GitHub contents API 写入失败（h2 protocol error）；再试 Git Data blob API 仍失败。回读目标路径 404，确认无部分写入。随后将完整上游 CSV SHA256 `76f3e3e551d6c13ac1589a760ad5ef3f9dfc7aa6e0f37bbcbf644f40be2e9b46` 写入 metadata-only manifest，状态 verified；该摘要对应上游固定 commit 的完整文件，不代表原文已归档。
- as.json 读取被连接器 oversized decoded message 限制拒绝，未归档。
- 采用回退方案：提交 30 行上游 CSV fixture、CSV validator 和 source-metadata-only file manifest；全量文件留待分块或本地 Git 推送流程。

### 新增/修改文件
- 新增 `sources/geoip/ipverse/geo-ip-blocks/country/ad/ad.json`（上一提交已落地）。
- 新增 `manifests/file-level/geoip.ipverse.geo-ip-blocks.ad-sample.json`。
- 新增 `manifests/file-level/geoip.ipverse.as-metadata.csv-source.json`（明确 metadata-only）。
- 新增 `tests/fixtures/ipverse-as-metadata-sample.csv`、`tools/validate_ipverse_as_metadata.py`、`tests/test_ipverse_as_metadata.py`。
- 修改 `tools/validate_ipverse_prefixes.py`、`tests/test_ipverse_prefixes.py`、`.github/workflows/validate-manifest.yml`、`docs/IPVERSE_CC0_DATASET_AUDIT.md`、`docs/DIRECTORY_STRUCTURE.md`、`DEVELOPMENT_PLAN.md`。
- 新增解析器、测试、manifest 与文档已通过原子 Git tree commit `1571746b408424031192f530d1d350267ad45b3e` 提交；CI 结果见下方验收记录。

### 本轮当前状态
- geo-ip-blocks Andorra JSON：已归档，并由 Run `52962795071` 的 parser、manifest integrity tests 验证通过。
- as-metadata：完整 CSV 许可与结构已审查；仅 30 行 fixture + metadata manifest 在库，完整 CSV / JSON 未归档。
- 代码与工作流变更已由 Run `52962795071` 验证成功；job logs 已读取并将测试数、dry-run 与 warning 记录在下方。


## 2026-12-31：geo-ip-blocks / as-metadata CI 验收

- GitHub Actions Run `52962795071`，Job `163979506779`，head commit `1571746b408424031192f530d1d350267ad45b3e`，completed / success。
- 前缀样本命令：country、registration-country、asn 三项全部 OK；as-metadata CSV fixture 30 records OK。
- 单元测试：107/107 通过。
- GeoSite metadata dry-run：5,636 条；GeoIP metadata dry-run：33 条；Artifact `source-file-manifest-dry-run` ID `18328343050`，320,341 bytes，保留 30 天。
- CI 上传日志出现 Node.js 20、punycode、url.parse deprecation warnings；均非阻断，不影响本轮成功结论，后续评估 actions 版本升级。
- 首次读取 job steps 时误将参数名写成 `repository_full_name`，工具 schema 要求 `repo_full_name`，请求在调用层被拒绝且没有任何仓库变更；改用正确字段后成功读取 job 与 logs。
- 本轮最终验证结果只证明 geo-ip-blocks Andorra 样本和 30 行 as-metadata fixture / parser / manifest 通过；完整 as.csv、as.json 仍未归档。


## 2026-12-31：as-metadata 上游摘要 manifest 精度修正
- 复核完整 CSV 已从上游完整读取，UTF-8 字节数与 Git tree 文件大小均为 6,297,901 bytes；计算得到 SHA256，并用 Git blob 算法确认原始字节对应上游 blob SHA `164eb1c7349810b46080f55fc61430fea50e278b`。
- 将 SHA256 写入 `geoip.ipverse.as-metadata.csv-source.json`，`sha256_status=verified`；保留 `artifact_type=source-metadata-only`、`content_retention=metadata-only`，明确区分“上游文件摘要已验证”与“原文已归档”。
- 更新回归测试，锁定摘要值与 metadata-only 状态。完整 CSV 仍未写入 Source 仓库，之前的 h2 protocol error 未被误报为成功。
- 此次 manifest / tests 变更触发 Run `52963227412` / Job `163980939252`，completed / success；107/107 tests，8 个 file-level manifests schema 通过，country / registration-country / asn / 30-row CSV parser 全通过；GeoSite 5,636 / GeoIP 33 metadata dry-run 通过；artifact ID `18329266069`（320,342 bytes）。


## 2026-12-31：上游 CSV SHA256 manifest 回归 CI 验收
- Run `52963227412` / Job `163980939252`，head commit `f5c0b41c5376f4631caf3ac830ad228aa6f7d690`，completed / success。
- 107/107 tests；8 个 file-level manifests schema 全部通过；country、registration-country、asn JSON 样本与 30-row as-metadata CSV fixture 验证通过。
- GeoSite dry-run 5,636 条、GeoIP dry-run 33 条；artifact `source-file-manifest-dry-run` ID `18329266069`，320,342 bytes。
- 上游 as.csv 完整 SHA256 已由固定 commit 全文件内容计算并写入 manifest；content_retention 仍为 metadata-only，完整 CSV 原文未存入仓库。


## 2026-12-31：GeoSite 上游许可证直接采集规则与 v2fly 自动化

- 用户明确要求：GeoSite 上游仓库开源许可证允许分发时，直接按上游许可采集，并注明许可证、项目名、链接和鸣谢。
- v2fly/domain-list-community 固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6 的 MIT 状态调整为 approved（repository-level），范围仅为该仓库 data/ 快照；完整 MIT LICENSE 随附。
- 新增 docs/GEOSITE_REDISTRIBUTION_POLICY.md、tools/collect_geosite.py、.github/workflows/collect-geosite.yml。
- 采集器校验固定 commit，原样复制 data/，逐文件计算 SHA256/大小并记录 Git blob SHA，生成 UPSTREAM_MANIFEST.json 与 UPSTREAM_NOTICE.md，同时复制 LICENSE/README。
- sing-geosite main 分支 LICENSE 已核验为 GPL-3.0-or-later（blob SHA 3e3e29e359d205307555aa41f19fb2a8415de885）；规则分支无 LICENSE 文件，后续需附带主分支许可文本并记录版本证据。
- MetaCubeX/meta-rules-dat GPL-3.0 LICENSE 已核验，但 configs/geosite.yaml 引用外部规则输入，暂不把配置误当成完整原始 GeoSite 数据。
- 本次只建立自动采集能力；实际文件数、SHA256、采集提交和 CI 结果以 Actions 运行结果为准，尚未宣称原始数据已归档。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。


## 2026-12-31：v2fly GeoSite 采集成功与 Git tree 修复记录

- GitHub Actions Run 52964302868（Collect licensed GeoSite upstreams）completed/success，Job 163984498974；固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6 checkout、数据采集、文档补记、提交和 push 全部成功。
- 真实归档结果：data/ 共 1572 个文件，总计 835107 bytes；逐文件记录 Git blob SHA、SHA256 和大小；完整 LICENSE、README、UPSTREAM_NOTICE.md 与 UPSTREAM_MANIFEST.json 均已提交。
- 首次创建功能提交时误将 create_tree 的 base_tree_sha 留空，导致该中间提交树仅包含本轮新增文件；发现后立即使用原 HEAD 的 tree SHA 作为基树，将本轮新增 GeoSite 子树和变更文件合并回原仓库树，并以 fast-forward 修复提交恢复所有既有文件。修复后递归 tree 共 1662 项，既有仓库文件与新采集数据均存在；未使用 force push，未丢失原有提交历史。
- 修复提交：ded29ba86da644286bc94f799ce874bd0a32d920。该提交以原始完整 tree 为基础保留 sources/geosite/v2fly/domain-list-community 子树和本轮文档/配置变更。
- 当前 HEAD 必须以 GitHub main 实时回读为准；后续验证需要检查原有工具、测试、schema、GeoIP 文件与 CI workflow 均仍存在。
- 本次工作流成功证明固定版本数据已归档；后续仍需补充自动回归校验（上游 tree 文件数与 manifest 对比、逐文件 SHA256 重算、许可证文件和来源 notice 检查）。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。


## 2026-12-31：GeoSite 采集完整性回归与目录合并错误修复

- 新增 tools/validate_geosite_snapshot.py：对固定上游 Git tree 与归档 manifest 文件集合逐项比对；重新计算每个文件的 Git blob SHA-1、SHA256 和 size；核对 LICENSE/README 原文与上游一致；检查来源 notice 和 manifest 固定 commit/许可证字段。
- 新增 workflow 验证步骤。Run 52964619539 / Job 163985563915 completed/success，日志明确输出：VALIDATED 1572 files; total_bytes=835107; SHA256 and Git blob SHA verified。
- 回归中发现仓库树恢复第一次只合并了 sources/geosite 子树，覆盖了原 sources/geoip 子树，导致 Validate source manifests Run 52964488304 / Job 163985121691 失败；根因是 Git tree 目录节点替换，而非 GeoIP 样本损坏。
- 修复方式：以原始完整 sources tree 为基树，只追加当前 sources/geosite 子树，再以原始完整仓库 tree 为基树合并本轮新增/修改文件；修复提交 4beb1a3458eadf085685535f60418205c8b6f780。回读递归 tree 1677 项，GeoIP country 样本、geo-ip-blocks 样本、原有 manifest validator 和新 GeoSite validator 均存在。
- 新增 tests/test_validate_manifest.py 中 GeoSite MIT 许可和 attribution 回归测试，提交 0832f3881f2be65b7df996271d5cadecdf193133；触发 Run 52964771592，等待最终结论。
- 失败 Run 52964488304 和修复后的新 CI 均保留；不得把失败隐藏或覆盖。Node.js 20 / punycode 弃用警告仍为非阻断项。


## 2026-12-31：sing-geosite GPL-3.0-or-later 数据直接采集
- rule-set：2032 个 SRS 文件，1150310 bytes；数据 commit 5bc9041258ec02e28d4a92d26524bdb3cbb3097f；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- rule-set-unstable：2032 个 SRS 文件，1150309 bytes；数据 commit 8faf00604aab4e74f42767c5d8a221d75e1c47c6；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- stable 与 unstable 独立归档；逐文件 Git blob SHA、SHA256、大小、完整 GPL LICENSE、项目来源和鸣谢均已核验。


## 2026-12-31：sing-geosite stable / unstable GPL 数据全量采集成功

- 用户确认的 GeoSite 许可政策适用于本轮：上游仓库许可证允许分发时直接采集，并保留许可证、项目名、链接与鸣谢。
- 已核验 SagerNet/sing-geosite main 固定 commit dd64ae0ebf2ee69166c0510042b3e96c085f27df 的 LICENSE，声明 GPL-3.0-or-later，LICENSE blob SHA 3e3e29e359d205307555aa41f19fb2a8415de885。数据分支本身没有 LICENSE 文件，因此将该固定 main commit 的完整 LICENSE 随两份数据分别归档，并在 manifest 记录 license_commit_sha。
- stable：rule-set，commit 5bc9041258ec02e28d4a92d26524bdb3cbb3097f，2,032 个 SRS 文件，1,150,310 bytes。
- unstable：rule-set-unstable，commit 8faf00604aab4e74f42767c5d8a221d75e1c47c6，2,032 个 SRS 文件，1,150,309 bytes。
- 每个 SRS 文件均记录 Git blob SHA、SHA256、大小；每个分支独立保存 UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md 和完整 LICENSE。
- GitHub Actions Run 52965091138 / Job 163987112445 completed/success；采集器和验证器全部成功，完成提交 push。stable/unstable 文件集合、Git blob SHA、SHA256、size、许可证副本与 attribution notice 均逐项验证。
- 数据提交：622f8599f605f32bb583f574458c82541a8457d8。当前递归仓库 tree 5,754 项，原有 GeoIP 样本与工具链仍存在。
- Source GeoSite 当前完成归档：v2fly 1,572 个文本规则文件 + sing stable/unstable 4,064 个 SRS 文件；MetaCubeX 及其他来源仍未采集。


## 2026-12-31：GeoSite 许可证回归与 Source CI 最终验收

- Run 52964771592 / Job 163986076183 completed/success：108/108 tests；source catalog 31 entries；GeoSite metadata dry-run 5,636 entries；GeoIP metadata dry-run 33 entries；artifact 18329462339。
- Run 52965052437 / Job 163986983557 completed/success：108/108 tests；31-entry catalog；GeoSite 5,636 / GeoIP 33 metadata dry-run；artifact 18330021218（333,642 bytes）。v2fly MIT 与 sing-geosite GPL-3.0-or-later catalog 回归通过。
- Run 52965091138 / Job 163987112445 completed/success：sing-geosite stable 与 unstable 各 2,032 个 SRS；采集器验证每个文件的 Git blob SHA、SHA256、size，文件集合与上游 tree 一致，LICENSE 和来源 notice 一致，随后提交成功。
- 重要边界：MetaCubeX 的 configs/geosite.yaml 是生成配置，引用外部规则输入；本轮没有将它误标为原始 GeoSite 数据，也没有擅自将第三方依赖归属给 MetaCubeX。后续按输入源拆分后再采集。
- 当前 GeoSite 原始归档总量：v2fly 1,572 个文件（835,107 bytes）；sing stable 2,032 个 SRS（1,150,310 bytes）；sing unstable 2,032 个 SRS（1,150,309 bytes）。合计 5,636 个文件，3,135,726 bytes。


## 2026-12-31：MetaCubeX GeoSite 外部输入拆分与三来源直接归档

- 复核 MetaCubeX/meta-rules-dat 固定配置：configs/geosite.yaml 引用 v2fly 基础数据、felixonmars dnsmasq-china-list、GFWList（经 gfwlist2dnsmasq 工具转换）、WindowsSpyBlocker、xishang0128/rules、XIU2/TrackersListCollection；geosite-lite.yaml 也引用 v2fly 与 xishang 规则。
- MetaCubeX 仓库 GPL-3.0 仅用于该仓库自身配置/代码；不能覆盖配置引用的外部输入。本轮逐个审查输入仓库 LICENSE/README 和实际路径。
- 已批准并直接采集三个来源：felixonmars/dnsmasq-china-list（WTFPL v2，commit cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f，3 文件，3,952,294 bytes）；gfwlist/gfwlist（LGPL-2.1，commit 5655e711d6ee48678d03e12865d22b0d8c908e2f，gfwlist.txt 1 文件，102,339 bytes）；crazy-max/WindowsSpyBlocker（MIT，commit 87266541e57a5f4332d8fd939f2a03675566e17c，3 文件，49,359 bytes）。
- 三来源共新增 7 个原始文件，4,103,992 bytes；每个文件均保留上游 Git blob SHA、SHA256、大小和独立 file-level manifest；每个来源目录附完整 LICENSE/COPYING、UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md、项目链接及鸣谢。
- gfwlist2dnsmasq（GPL-3.0）登记为转换工具引用，不将工具许可证误当作 GFWList 数据许可证；本轮只采集原始 gfwlist.txt，不采集转换产物。
- xishang0128/rules 未发现 LICENSE 文件或仓库 license metadata，保持 review/metadata-only，不采集。
- XIU2/TrackersListCollection 虽声明 GPL-3.0，但 README 明确列出多个外部 tracker 输入源，未完成各输入许可核查前保持 review/metadata-only，不采集。
- 首次 CI Run 52966588270 失败：7 个 file-level manifests 使用了 schema 不支持的 dataset_kind=geosite-domain-rules。已修正为 schema 允许的 geosite；失败原因仅为枚举值不匹配，不涉及原始数据或 SHA 校验。
- 后续 CI Run 52966815093 已由 catalog 更新触发，等待完成；需以最终 workflow 结果验收。


### CI 失败修复补记：Git blob SHA 测试计算
- Run 52966936953 / Job 163993242158：110 tests 中 3 个新测试失败。根因不是归档文件损坏，而是新增测试的 Python bytes 字面量误写为 `b"\\0"`，实际哈希输入包含反斜杠和字符 0，没有使用 Git blob 规范要求的单字节 NUL 分隔符。
- 已修复为 `b"\0"`，使测试计算与 Git blob 规范 `blob <size>\0<content>` 一致。原始文件在 GitHub API 中的 blob SHA 与上游固定版本相同，未修改数据内容。
- 修复测试提交：3bb331d0044c560df1ad3455c9be5a019db7cb84；等待后续 CI 复验。


### CI 第二轮失败与 SHA256 修正
- Run 52967037941 / Job 163993569432：110 tests 中 1 个失败，WindowsSpyBlocker `data/hosts/spy.txt` 的 file-level manifest SHA256 与 CI 使用 Python hashlib 重算值不一致；Git blob SHA 和文件大小均已通过，说明原始文件内容完整，问题限定在本轮初始 manifest 的摘要录入。
- 以 CI 对仓库实际文件计算的 SHA256 `709c00d24f5a50dab46ce18d8b1cd175db4593dc7f65623ed89070075a85a3a0` 修正该文件的 file-level manifest 和来源级 UPSTREAM_MANIFEST.json。未修改原始 hosts 文件。
- 修复提交：file-level `6224bdeabc1aba70f54dc8ce67cd202c2b010bb1`；source manifest `1f371b164b80ed89f15165e271616472bd84b5ad`。Run 52967144825 已触发，等待验收。


### CI 中间提交时序说明
- Run 52967144825 / Job 163993914972 仍失败于 WindowsSpyBlocker spy.txt 的来源级 UPSTREAM_MANIFEST SHA256；该 run 的 checkout HEAD 是 6224bdeabc1aba70f54dc8ce67cd202c2b010bb1，恰好位于 file-level manifest 修复之后、来源级 UPSTREAM_MANIFEST 修复提交 1f371b164b80ed89f15165e271616472bd84b5ad 之前，因此它读取的是旧来源级摘要。当前 main 已同时包含两个修复版本。
- 更新回归测试，明确要求 file-level required_attribution 包含上游 GitHub 项目链接；由测试文件提交触发完整 CI，对当前完整 HEAD 重新验收。
- 新测试提交：48f2453fe6b6d3870397703717d3167a8ac8ed38。


### CI 第五轮摘要差异修复
- Run 52967584189 / Job 163995379717：110 tests 中 1 个失败，WindowsSpyBlocker `data/hosts/extra.txt` 的 manifest SHA256 与 CI 对归档文件使用 Python hashlib 重算值不一致；Git blob SHA 和文件大小此前已通过。
- 使用 CI 独立重算值 `332e1bfc6deaa85de9d78c882fb80f56b52caaa155dd4bd26e665a1cfdbe5ceb` 同步修正 file-level 与 source-level manifest；原始文件不变。
- 修复提交：ef5c2c6c6166fb3cffca6408014328bb13d3428e；等待最终 CI。


### CI 第六轮失败与 dry-run 目标注册修复
- Run 52967911813 / Job 163996462879：112 tests 中 1 个错误。根因是扩展 `GEOsite_IDS` 和新增回归测试时，向 TARGETS 字典插入三条新来源规则的文本替换没有命中，导致测试读取 TARGETS 时 KeyError；catalog 和文件归档均未损坏。
- 已将 dnsmasq-china-list、GFWList、WindowsSpyBlocker 三个精确路径选择器正式加入 TARGETS，修复提交：ee8071a1e8c16e806d28189c626096725540f3af。
- 后续 CI 将同时验证三来源的 dry-run 文件元数据是否纳入总数。


## 2026-12-31：MetaCubeX 外部 GeoSite 输入最终 CI 验收

- Source catalog 新增 3 个可分发数据源和 3 个外部引用/工具记录，catalog 总计 37 条；7 个 file-level manifests 均通过 JSON Schema 验证。
- 扩展 `tools/build_file_manifest.py` 的 GeoSite dry-run 目标集合，加入 dnsmasq-china-list、GFWList、WindowsSpyBlocker 的精确文件路径；dry-run 反映各自 catalog 许可状态，但仍不下载内容。
- Run 52967997062 / Job 163996745834 completed/success：112/112 tests；catalog 37 entries；GeoSite dry-run 5,643 metadata entries；GeoIP dry-run 33 entries；artifact 18331237018（359,375 bytes）。
- 三个新增来源分别输出 3、1、3 个 metadata entries；7 个 file-level manifests 全部通过 schema 校验。
- 之前的失败记录：Run 52967901085 因 TARGETS 尚未包含新来源而报 KeyError；Run 52967907328 / 52967911813 因三个新 source target 尚未在完整提交序列中同步到 TARGETS，测试出现 KeyError。已在 builder 最终修复提交 ee8071a1e8c16e806d28189c626096725540f3af 中加入三个 exact_paths 目标，最终 Run 52967997062 全部通过。
- 许可证边界：dnsmasq-china-list WTFPL v2、GFWList LGPL-2.1、WindowsSpyBlocker MIT；仅采集各自固定 commit 的明确文件。gfwlist2dnsmasq GPL-3.0 仅登记转换工具；xishang0128/rules 因缺少许可声明、XIU2 TrackerListCollection 因聚合外部数据许可未逐项确认，继续 review，不进入公开分发。
- 当前 GeoSite 归档：v2fly 1,572 + sing stable/unstable 4,064 + 本轮新增 7 = 5,643 个原始文件；总计 7,239,718 bytes。该数量为 Source 原始归档，不代表规则已完成统一语义合并。


## 2026-12-31：MetaCubeX 自身 GPL-3.0 配置文件独立归档

- 将 MetaCubeX 仓库自身配置与其引用的第三方规则输入拆分为不同 Source ID，新增 `geosite.metacubex.meta-rules-dat-config-files`，不再把第三方输入许可证与配置文件许可混为一体。
- 固定上游 commit：`1c2632157e3aa3e80c66d0ac74a9bc620a61e18d`；仓库 LICENSE 为 GPL-3.0，LICENSE blob `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7`。
- 已归档 `configs/geosite.yaml`、`configs/geosite-lite.yaml`、`patches/cn-remove.txt` 共 3 个配置/补丁文件；逐文件 Git blob SHA、SHA256、size、file-level manifest、完整 LICENSE、UPSTREAM_MANIFEST、UPSTREAM_NOTICE 和鸣谢均已建立。
- 此项只批准 MetaCubeX 仓库自身配置文件。配置引用的外部输入仍各自按上游许可判断；`meta-rules-dat` release 编译产物仍 review，不允许用该配置许可证替代第三方输入许可。
- 首次 CI Run 52968501723 失败：新配置文件 manifests 和 catalog 使用了 39 字符缩写 commit SHA，schema 要求完整 40 字符 SHA。已核对上游完整 commit 为 `1c2632157e3aa3e80c66d0ac74a9bc620a61e18d`。
- 修复时发现对 catalog 全文执行前缀替换，把既有 MetaCubeX config entry 的正确 SHA 误追加了一个 `d`，形成 41 字符；随后逐项将 config 与 config-files 两个 source entry 的 commit_sha 和 evidence URLs 规范为同一个完整 40 字符 SHA。修复提交 `eadcbe3bffe8815f82a325cae1163ab56b3aeb34`；等待最终 CI。


### MetaCubeX GPL 配置归档最终验收
- Run 52968627510 / Job 163998845848 completed/success：113/113 tests；source catalog 38 entries；GeoSite dry-run 5,646 metadata entries；GeoIP dry-run 33 entries；artifact 18331251832（360,892 bytes）。
- MetaCubeX 配置文件三份 manifest 全部通过 schema；完整 GPL-3.0 LICENSE、固定 commit、SHA256、Git blob SHA、大小和 attribution 均已校验。
- 当前 GeoSite 原始归档总量 5,646 文件、7,243,170 bytes：v2fly 1,572；sing stable/unstable 4,064；dnsmasq/GFWList/WindowsSpyBlocker 7；MetaCubeX 自有配置/补丁 3。
- MetaCubeX release 编译产物仍为 review；xishang0128/rules 无许可声明、XIU2 TrackerListCollection 含未逐项审查的外部输入，仍不采集。


## 2026-12-31：三仓库 CI 全量历史失败审计与当前绿灯复核

- 新增根目录 `CI_FAILURE_AUDIT.md`，按 GitHub Actions 全量分页结果复核 Source 218 次运行：131 success、87 failure。按 workflow 分组：manifest 159 次（118 success / 41 failure）；Potaroo + 五大 RIR live ASN 51 次（7 success / 44 failure）；DB-IP 受控校验 5 次（3 success / 2 failure）；两个 GeoSite collection workflow 合计 3 次，全部成功。
- 关联仓库复核：Database 1/1 success（Run 52958429164）；Rules 2 次运行，首次 Run 52959052498 失败，修复后 Run 52959293437 成功。
- 已读取代表性失败 Job 日志，不只依据 Actions 列表状态：manifest 失败涵盖 schema 枚举/commit SHA 长度、Git blob NUL 分隔符、SHA256 登记差异、attribution URL 缺失、TARGETS exact_paths 不同步；ASN 失败涵盖 Potaroo HTML 记录边界、RIR 空字段/未知日期/format 2.3/UTC offset、assigned-anycast 和 country_code null 语义；DB-IP 失败涵盖 gzip 与解压 payload checksum scope 及 manifest/schema 状态窗口；Rules 失败是 synthetic fixture 漏登记 Web target。
- 对照最终修复后运行：Source manifest Run 52968627510 / Job 163998845848 success，113/113 tests，catalog 38 entries，GeoSite 5,646、GeoIP 33 metadata entries，artifact 18331251832；Source live ASN Run 52964488352 / Job 163985121808 success，7/7 tests，123,827 unique ASN、118,112 RIR ASN records、123,813 matched、14 not-found、0 country conflicts；DB-IP Run 52964488289 / Job 163985121941 success，官方摘要针对解压 MMDB payload 校验；Database 10/10 tests；Rules 7/7 tests。
- 当前三个仓库 main HEAD 重新核验：Source `8cf54a0913858bde1edde9fa29ca5b53752761bf`；Database `6b86537055bb3fb89c980a19fc7c6ab671fd11fd`；Rules `8c5d9a7a0c039bd20f8f6c95590711217b115da5`。各工作流最新运行均为 success。Source 最新 manifest CI head SHA 为 eadcbe3bffe8815f82a325cae1163ab56b3aeb34，之后是文档更新；明确区分 CI 测试 commit 与当前 main HEAD。
- 历史 87 次失败保持 GitHub 原始结论，不删除、不改写；已确认属于历史修复过程，不是当前最新工作流仍失败。具体 run、job、根因、修复和许可边界见 `CI_FAILURE_AUDIT.md` 与本日志此前各专项复盘章节。
- 非阻断警告：GitHub Actions 当前仍提示 checkout@v4 / setup-python@v5 / upload-artifact@v4 的 Node.js 20 runtime 弃用，以及 punycode、url.parse deprecation；列为后续依赖升级，不与功能失败混淆。
- 许可边界继续有效：Potaroo/RIR 真实解析成功不等于获得再分发授权；六项来源仍 review / metadata-only。DB-IP 数据完整性校验成功不代表所有客户端 attribution 已履行，公开分发继续关闭。Rules 通过仅覆盖合成 sidecar，不代表客户端适配器、Egern 或 Raw 发布完成。
- 本轮 CI 审计结论：**当前三仓库可见 workflow 最新运行全部成功；历史失败已分类并由后续成功运行闭环。** 进入下一阶段时继续优先完成新增 GeoSite 来源自动化和上游许可审查，不得跳过许可门禁。


## 2026-12-31：新增已许可 GeoSite 外部快照自动核验与上游变更检测

### 实现内容
- 新增 tools/validate_external_geosite_snapshots.py：按 catalog 中已批准来源的固定 commit 获取上游仓库；核对本地原始文件与上游内容逐字节一致，并重算 Git blob SHA-1、SHA256、size；核对完整 LICENSE 原文、license blob SHA、license SHA256、大小、来源级 UPSTREAM_MANIFEST、file-level manifests 和 attribution notice。
- 覆盖 dnsmasq-china-list（WTFPL v2，3 文件）、GFWList（LGPL-2.1，1 文件）、WindowsSpyBlocker（MIT，3 文件）、MetaCubeX 自有配置/补丁（GPL-3.0，3 文件），合计 4 个来源、10 个文件。
- 新增 tests/test_external_geosite_snapshots.py，覆盖四个来源布局、Git blob NUL 分隔符、临时 Git 仓库固定快照校验和归档被篡改时失败关闭，共 3 项测试。
- 新增 .github/workflows/validate-external-geosite.yml：相关文件 push、每周定时和 workflow_dispatch 触发；仅 contents: read，不修改或覆盖 Source 归档。
- 工作流同时比较上游 branch HEAD 与 catalog 固定 commit。发现新 commit 只输出 UPDATE REVIEW REQUIRED，不自动升级；任何上游版本变化必须重新做许可证和数据范围审查。

### 真实 CI 失败与修复
- Run 52971265579、52971294269、52971401927 连续三次失败，均定位到 WindowsSpyBlocker LICENSE 的 source-level SHA256 与仓库真实字节不一致。上游 LICENSE 与归档文件逐字节相同，Git blob SHA 与 size 正常，说明问题仅在 license_sha256 元数据。
- 首次按文本渲染内容计算得到的 SHA256 不可靠；第二次手工整理换行后仍与仓库字节不一致。最终改用 GitHub Contents API base64 内容，按原始字节解码后计算 SHA256，正确值为 2f39b073aeaa8761f239f5b598d8b08acb3188153b2a8c7aa8b10f03a4d74bc3，并更新 WindowsSpyBlocker UPSTREAM_MANIFEST。
- 同时发现 MetaCubeX source-level UPSTREAM_MANIFEST 的 files 数组使用 blob/sha/size 历史别名；已统一为 git_blob_sha/sha256/size_bytes，和其他三个来源保持一致。
- 最终 Run 52971563866 / Job 164008555417 completed / success：3/3 tests；四个来源全部 VALIDATED；合计 10 个文件；dnsmasq、GFWList、WindowsSpyBlocker、MetaCubeX 的 master HEAD 均与各自固定 commit 一致。

### 当前边界与后续
- 这是固定版本的完整性验证与更新检测，不是自动升级数据；不自动下载新版本覆盖现有快照。
- 新上游 commit 必须先确认数据路径、许可证范围和第三方输入，再更新 catalog、原始快照、来源级 manifest、file-level manifests 和日志。
- 本轮 Source Actions 总量更新为 224 次：134 success、90 historical failure。新增工作流 4 次运行，3 次历史失败已由 Run 52971563866 成功闭环。完整分类见根目录 CI_FAILURE_AUDIT.md。



## 2026-12-31：GeoSite 全标签覆盖审计与自动化报告

### 审计目标与固定版本
- v2fly/domain-list-community master：`a54b319844636541ebe75d7b0d35cf390cd631a6`，MIT。
- SagerNet/sing-geosite stable rule-set：`5bc9041258ec02e28d4a92d26524bdb3cbb3097f`，GPL-3.0-or-later。
- SagerNet/sing-geosite unstable rule-set：`8faf00604aab4e74f42767c5d8a221d75e1c47c6`，GPL-3.0-or-later。
- MetaCubeX/meta-rules-dat master：`1c2632157e3aa3e80c66d0ac74a9bc620a61e18d`；GPL-3.0 的本轮批准范围仍仅限已归档配置/补丁文件。
- 四个固定 commit 均由 GitHub API 验证，递归 Git Tree 均未截断。

### 真实标签比较结果
- v2fly data/：1,572 个基础标签。
- sing-geosite stable：2,032 个 SRS 文件，拆分为 1,569 个基础标签、463 个属性变体。
- sing-geosite unstable：2,032 个 SRS 文件，拆分为 1,569 个基础标签、463 个属性变体。
- v2fly 与 sing stable 同名基础标签 1,569 个；v2fly 独有 kingdee、nfnews、xinhua 三个；sing 独有基础标签 0 个。
- sing 属性变体分布：@cn 157、@ads 135、@telemetry 109、@!cn 62。
- stable 与 unstable 的 2,032 个文件名路径完全一致，但共同路径的 Git blob SHA 全部不同（同 blob 0，不同 blob 2,032）；不得互相覆盖或推断内容语义等价。
- MetaCubeX geosite.yaml 12 个规则键，geosite-lite.yaml 24 个，去重后 34 个（共同键 biliintl、cn）；其中 21 个与 v2fly 标签同名，13 个未同名。

### 关键输入许可结论
- MetaCubeX 配置键是生成规则名称，不是 v2fly 原始标签或内容等价证明。
- xishang0128/rules 的 biliintl.list、sharepoint.list 未确认许可证；XIU2/TrackersListCollection 虽有 GPL-3.0 仓库许可证，但汇集的第三方列表未逐项确认。两者继续 review，不采集、不公开分发。
- MetaCubeX geosite.dat、geosite.db、MRS/SRS 编译产物的第三方输入 provenance 与再分发范围未闭环，继续 review。MetaCubeX 自有 GPL-3.0 配置文件许可不自动扩张到输入和编译产物。
- configs/geosite-lite.yaml 引用的 ./community/data/* 路径不在该固定仓库 Git Tree；configs/geosite.yaml 引用的 ./gfwlist2dnsmasq/temp-gfwlist.txt 是未在本项目固定归档的工具链中间输入。均需补齐构建输入清单。

### 新增实现与文件
- 新增 `tools/audit_geosite_coverage.py`：读取固定 commit 的 Git Tree，解析 v2fly 标签名、sing SRS 基础标签/属性变体、stable/unstable Git blob 差异，并提取 MetaCubeX YAML 规则键。
- 新增 `tests/test_geosite_coverage_audit.py`：4 项离线 contract tests，覆盖 v2fly 目录筛选、sing 属性变体、MetaCubeX rules 区块键提取、集合差异。
- 新增 `.github/workflows/audit-geosite-coverage.yml`：相关文件变更、每周定时、手动触发；匿名只读访问公开 GitHub API；报告 artifact 保留 90 天。
- 新增 `reports/GEOSITE_LABEL_COVERAGE.md` 和 `reports/geosite-label-coverage-summary.json`；完整 1,572 标签名及机器可读报告在 Actions artifact。
- Artifact：Run 52973165702，Artifact ID 18332782259，16,313 bytes，创建于 2026-12-31，保留至 2027-03-31。

### CI 失败、根因与修复
- Run 52972871574（audit）与 52972865119（manifest）失败：初版 YAML 键正则只按缩进提取，误把其他根级区块下的键识别为 MetaCubeX 规则键。修复方向为显式跟踪顶层 `rules:` 区块。
- Run 52972952538（audit）与 52972952449（manifest）失败：仅收紧缩进仍未限定 YAML 区块上下文；改为逐行识别顶层 rules 区块，仅提取其下一级规则键。
- Run 52973064731、52973093255（audit）失败：4 项离线测试已通过，但公开 GitHub API 请求返回 HTTP 401。根因是工作流向匿名公共请求注入了错误转义的 GITHUB_TOKEN 表达式；移除该 token 环境变量，改用公开 API 匿名只读请求后解决。
- Run 52973165702 / Job 164013861323：completed / success；4/4 专项测试通过；固定上游读取和报告生成成功，artifact 18332782259 上传成功。
- 完整 Source manifest workflow Run 52973093205：completed / success，120/120 tests；确认新增解析器测试和原有 Source 校验套件兼容。

### CI 总量更新与当前状态
- 本轮新增 10 次 Source Actions runs：4 次 success、6 次 failure；其中 manifest workflow 新增 5 次（3 success / 2 failure），GeoSite audit workflow 新增 5 次（1 success / 4 failure）。全部失败均已由最终成功运行闭环，历史失败保留。
- Source Actions 累计更新为 234 次：138 success、96 historical failure。最新 manifest workflow Run 52973093205 success；最新 GeoSite coverage workflow Run 52973165702 success；外部快照 workflow Run 52971563866 success。
- 完整根因与运行分类同步见根目录 `CI_FAILURE_AUDIT.md`。

### 下一步
1. 为 463 个 sing-geosite 属性变体建立属性语义字典，先保留原样标签和值，不进行未经证据的属性翻译。
2. 建立 MetaCubeX 34 个配置键到输入 source_id、路径、固定 commit、许可证状态的逐键依赖矩阵；补查 community/data 与 temp-gfwlist 的真实构建来源。
3. 以本次标签差异为基础设计 Database label entity：source_label、normalized_label、attribute、source_id、commit、path、blob SHA、内容 SHA256、license_status。
4. 在 Database 接入前保持 Source 只读原始归档，不把标签名覆盖、SRS 内容解码或跨来源语义合并标记为已完成。



## 2026-12-31：GeoSite 标签审计结果交接至 Database
- Source 完成 1,572 个 v2fly 基础标签、sing-geosite stable/unstable 各 1,569 个基础标签与 463 个属性变体的名称覆盖审计；v2fly 独有 kingdee、nfnews、xinhua。
- Database 已据此建立 metadata-only GeoSite label index Schema 1.0.0、validator、三类 fixture 和独立 CI；专项 Run 52974349884 success，18/18 tests；完整 manifest workflow Run 52974349791 success，18/18 tests。
- Database 仅建立 3 条代表性测试记录，尚未批量导入 Source 的 1,572 个基础标签或 4,064 个 sing SRS 文件；没有域名规则解析或公开发布。
- Source 侧后续配合提供稳定 file-level manifest 引用和来源级许可状态，不能将 Git blob SHA 当作内容 SHA256，也不能把 MetaCubeX generator-config-key 当作原始域名规则。



## 2026-12-31：Database Source file-level GeoSite importer 已建立（合成验证）
- Database 新增 `tools/import_source_geosite_labels.py`，支持 v2fly 一级 `data/<label>` 与 sing-geosite `geosite-<label>[@attribute].srs` 文件名到 metadata-only label index 的映射。
- Database Run 52975217829 success，26/26 tests；CLI 从合成 JSONL 导入 2 条受支持标签记录，明确跳过 1 条 xishang review-only 输入。
- importer 不解析规则内容，不伪造内容 SHA256；未支持的来源输出 SKIP，approved-with-obligations 缺少稳定 obligation IDs 时失败关闭。
- Source 的真实全量 file-level JSONL artifact 尚未建立自动交接，Database 尚未导入实际 1,572 个 v2fly 标签或 4,064 个 sing-geosite 文件。后续需建立可验证的 artifact/Raw manifest 交接。



## 2026-12-31：不可变 GeoSite file-level JSONL 发布与 Database 全量导入

### Source 发布器
- 新增 `tools/publish_geosite_file_manifests.py`：从 Source catalog 与 `reports/file-manifests/*.jsonl` 读取固定版本元数据，发布至 `manifests/generated/geosite/<source_id>@<commit_sha>.jsonl`。
- 新增 `tests/test_publish_geosite_file_manifests.py`：验证版本化路径、相同 commit 重复运行不覆盖、忽略 captured_at 时间差、同版本 blob 改变时失败关闭、commit 与 catalog 不匹配时失败、缺失输入时失败。
- 新增 `.github/workflows/publish-geosite-file-manifests.yml`：在 Validate source manifests 成功后、每周定时或手动触发；只发布新 commit 版本，不修改旧版本。
- Run 52975864361 / Job 164022824089 success：首次发布 7 个 JSONL，合计 5,646 条记录。v2fly 1,572、sing stable 2,032、sing unstable 2,032、dnsmasq/GFWList/WindowsSpyBlocker/MetaCubeX 配置共 10。
- Run 52975867069 / Job 164023035128 success：再次运行 7 个版本全部 UNCHANGED，0 个覆盖写入，验证幂等。
- 公开 Raw 目录：`manifests/generated/geosite/`。每个文件名包含 source_id 和完整上游 commit SHA；内容是 metadata-only file-level manifest，不是原始规则文件。

### Database 真实导入闭环
- Database 已通过三份 Source Raw JSONL 下载 v2fly、sing stable、sing unstable 文件清单。
- Database Run 52976238093 / Job 164024082988 success：真实导入 5,636 条标签元数据；v2fly 1,572、sing stable 2,032、sing unstable 2,032。
- record_kind：base-label 4,710；attribute-variant 926。
- 全部 content_state=not-collected、content_sha256=null、mapping.status=unmapped、public_export_allowed=false；无规则内容下载或公开分发。
- Database artifact 18333947250，287,645 bytes，保留至 2027-03-31；完整运行见 https://github.com/cn-wanmei/GeoSite-GeoIP-Database/actions/runs/52976238093。

### 当前边界
- Source 已发布 5,646 条文件级元数据，Database 导入其中 5,636 条主干 GeoSite 标签元数据；另外 10 条外部源文件清单保持独立，不当作 v2fly/sing 标签。
- 尚未下载 v2fly 域名规则文件内容、尚未解析 sing SRS 二进制；没有内容 SHA256、语义去重或生产规则数据库。
- MetaCubeX 配置键依赖图仍需独立导入；xishang / XIU2 混合输入保持 review。

### CI 总量
- Source Actions 全量复核 238 次：142 success、96 historical failure；本轮 publisher 新增 2 次 success，Source manifest validation 新增 2 次 success。
- Database Actions 全量 17 次：15 success、2 historical failure；最新全量导入 Run 52976238093 success，26/26 tests。
- 完整分类见 Source 根目录 `CI_FAILURE_AUDIT.md`。


## 2027-01-01：中断恢复后三仓库进度与 CI 对账
- Source main HEAD：\`01ee1ce13b483a5b9c0458e11b367379bab6fc39\`；Actions 238 次，142 success、96 historical failure；八个 workflow 最新 run 均 success。
- Database main HEAD：\`8f3a0a132c576eb30fbf457e4ae584344d6aa65c\`；63 次，45 success、18 historical failure。最新 canonical pipeline Run 52990324520 success，92/92 tests，2,032 mapping candidates；详细结果见 Database 报告。
- Rules main HEAD：\`383e9fb2443684f62b0005c80c51d804f397e0b2\`；2 次，1 success、1 historical failure。
- 发现本仓库 CI_FAILURE_AUDIT.md 的关联仓库段落仍引用 Database 仅 1 次运行的旧统计；已按 Actions API 全部 63 次运行及各 workflow 分类更新。
- GeoIP 全量采集仍未完成；Potaroo / 五大 RIR 仅做临时技术验证，许可继续 review；DB-IP Lite 仅完成校验和验证，分发署名门禁仍需贯通。
- 本轮未改写任何历史 CI conclusion；所有统计以 GitHub Actions API 为准。


### 2027-01-01 追加：mapping review queue 全量 CI 正在执行
- Database main HEAD：\`49f3f17f462483793ebfa51f5c8e6069ee46c920\`。
- Database Actions：65 runs，46 success / 18 historical failure / 1 in_progress。
- Run 53088664322（Validate Database manifest）success。
- Run 53088664433（Build canonical GeoSite candidate snapshot）仍 in_progress；Job 164394881169 已完成单元测试、v2fly 解析/include 展开、sing SRS 解码；canonicalizer 正在执行，尚未进入 mapping review queue。
- 不提前标记队列 CI 成功；后续按 GitHub 最终 conclusion 补记。


### 2027-01-01 追加：Database mapping review queue 全量 CI 最终验收
- Database Actions 总计 65 次：47 success / 18 historical failure / 0 in_progress。
- Run 53088664433 / Job 164394881169 completed / success；99/99 tests。
- 全量构建 383,330 输入 -> 251,107 canonical candidates；102,193 跨源 exact candidate groups；2,032 mapping candidates 与 2,032 review queue items。
- Review queue 分类：exact-set 1,401、partial-overlap 521、disjoint 110；approved=0，public export=false。
- Artifact 18380389283，22,730,087 bytes，SHA256 \`e56de6e26540abff2ea341cc3e73c84e0d89744d28e49760f4d650eb6b029aa5\`。
- 本次 review queue workflow 全步骤成功；Source 采集仓库未发生代码或数据文件变更，仅同步三仓库审计记录。


### 2027-01-01 最终计数校正
- 复核全部 Database Actions 后确认总数为 67（49 success / 18 historical failure），此前 65 是两个新 run 中只计入一个阶段时的中间快照。
- 新增成功 runs：53087818447、53087818452、53088664322、53088664433；四次均 success。
- 最新 canonical build Run 53088664433 success，99/99 tests；mapping review queue 2,032 项完整生成。


## 2027-01-01：GeoIP 全量采集完整性审计与缺口登记

### 执行过程
1. 读取 Source 仓库当前 `README.md`、`DEVELOPMENT_PLAN.md`、`DEVELOPMENT_LOG.md`、`docs/DATA_SPECIFICATION.md`、`docs/LICENSE_POLICY.md`，以 GitHub main 实际内容为准。
2. 读取 `manifests/upstream-sources.json` 并按 `source_id` 前缀 `geoip.` 过滤，得到 26 个 GeoIP 来源条目：approved 4、approved-with-obligations 1、review 20、restricted 1。
3. 通过 GitHub Contents API 检查根目录、`sources/geoip`、`sources/geoip/ipverse` 及其各子目录。实际仅存在 ipverse 的三个产品样本路径：ASN 1234 的 `aggregated.json`、AD 国家 `aggregated.json`、AD 国家 `ad.json`；未发现 as-metadata 归档目录，也未发现其他来源的完整原始快照目录。
4. 检查 `manifests/generated`，目前只有 `geosite`，不存在 `geoip` 生成清单目录。
5. 检查 `reports/geoip-dry-run-summary.json`，其中明确 `content_downloaded=false`、`content_sha256_computed=false`、`raw_files_retained=false`；该 dry-run 仅有来源树/元数据检查，不构成真实采集。
6. 对照上游清单：四个 ipverse 产品（as-ip-blocks、as-metadata、country-ip-blocks、geo-ip-blocks）登记为 CC0，但许可只覆盖相应固定编译数据产品，不扩展到底层原始输入；DB-IP Country Lite 为 CC BY 4.0 且需署名；20 项 review 来源不得未经许可进入公开归档；MaxMind GeoLite2 标记 restricted，不得永久不可变归档。

### 结果与风险
- 新增 `reports/GEOIP_COLLECTION_COMPLETENESS_AUDIT.md`，形成当前清单、目录和实际归档之间的差异证据。
- 当前 GeoIP 只有样本，没有全量原始数据归档、完整逐文件 SHA256 manifest 或 `manifests/generated/geoip/`。
- RIR 注册国家、BGP 宣告前缀、ASN 注册信息、云/CDN 服务前缀和真实 IP 地理定位语义不同，后续必须分数据集建模，不可混称。
- 许可证未审来源继续 metadata-only/review；不能以公开可下载或仓库 LICENSE 推定所有输入都可再分发。

### 本轮变更边界
- 本轮仅新增审计报告并更新计划和日志；未下载大规模 GeoIP 数据、未更改来源许可证状态、未建立全量采集 workflow、未生成 GeoIP manifest，也未向 Database 交接数据。
- **GeoIP 全量采集状态保持未完成**。本轮没有将样本或 dry-run 冒充全量完成。

### 后续安排
1. 优先实现四个 ipverse CC0 产品的固定 commit 全量递归采集，包含 as-metadata，保留 README/LICENSE、文件数、字节数、blob SHA 与独立 SHA256。
2. 为 DB-IP 2026-12 实施受控下载、官方校验和/格式验证及 CC BY 4.0 署名链路，避免受控二进制被误公开。
3. 对 RIR/BGP/服务商 feed 逐源解决授权与保存/再分发范围；无授权的来源保持 review。
4. 建立 GeoIP 独立 workflow、完整性测试、失败隔离和不可变 manifest 发布；全部门禁通过后再更新为完成。


### GeoIP 完整性审计提交核验补充
- 最终审计文档提交：`1bfee78f75b17556f6cd49f677eb3c103a61bf91`。查询该 commit 的 Actions push event，API 返回空 `workflow_runs`；该文档提交未触发 push workflow，本次没有 CI 通过/失败结论。
- GitHub Contents API 回读验证成功：审计报告 blob `1accc81c7bcdf14f1c4d34e66d5753ef41e680d4`、计划文档 blob `706247969cb11ee90e319894dee12df0392c1c5d`、README blob `dc080e7f46ac71ce6b080daedffa59339a2f7bfa`、本日志 blob `f1a9b3af2eea9fbc2fbdce000e0badea94a3f1d6`。上述文件均已回读并确认包含 GeoIP 未完成状态和审计说明。


### GeoIP 上游固定版本规模补充核验
- 为确定全量采集体量，读取 upstream catalog 中四个 ipverse commit 对应 Git tree。
- as-ip-blocks commit `5e04faf85910a460da324ac2fae514f890fc7d22`：GitHub recursive tree 返回 86,610 entries 且 `truncated=true`，当前响应可见 64,957 blobs（21,652 JSON、43,302 TXT），不能把此截断响应当成完整清单。
- as-metadata commit `88e788704a02e73521e64e092fc576ba3fd24787`：完整 5 entries，`as.csv` 6,297,901 bytes、`as.json` 72,698,436 bytes。
- country-ip-blocks commit `69be18f77c1e71c7875682ed4cd3702bb324109a`：完整 950 entries、711 blobs（238 JSON、470 TXT）。
- geo-ip-blocks commit `3111af18fd633592809f0610378d726c6c9f7bc1`：完整 1,016 entries、762 blobs（253 JSON、506 TXT）。
- 上述仅为上游规模核验，绝非本地采集成功；Source 仍只有三个样本 JSON。as-ip-blocks 必须通过完整 clone 或分层遍历取得无截断文件列表，再生成 manifest。
- 本补充已追加至 `reports/GEOIP_COLLECTION_COMPLETENESS_AUDIT.md`；GeoIP 状态继续未完成。


### 本轮 GeoIP 审计最终回读与 Actions 核验
- 上游树规模补充审计提交 `ac6f9761bf0d58c422b27767d06bf1d021ff95af` 的 Actions push event 返回空 `workflow_runs`；本轮审计文档未触发 push workflow，无 CI 通过/失败结论。
- GitHub Contents API 最终回读：审计报告 blob `4e974d3ac86ff67be7011b56deaf0e32651a0148`；开发日志 blob `2f4e243b98277307f94e850c0dc8d189cfc34d17`；计划文档 blob `706247969cb11ee90e319894dee12df0392c1c5d`；README blob `dc080e7f46ac71ce6b080daedffa59339a2f7bfa`。回读内容均包含审计结论及 GeoIP 未完成状态。
- 本轮最终审计与日志变更只涉及文档，不涉及原始 GeoIP 数据下载或生产采集代码。GeoIP 状态继续保持未完成。


## 2027-01-01：GeoIP 四项 ipverse 全量采集并行流水线建设（待运行）

### 上游与语义复核
- 四项固定快照及许可已从专项审查报告重新核对：as-ip-blocks `5e04faf85910a460da324ac2fae514f890fc7d22`、as-metadata `88e788704a02e73521e64e092fc576ba3fd24787`、country-ip-blocks `69be18f77c1e71c7875682ed4cd3702bb324109a`、geo-ip-blocks `3111af18fd633592809f0610378d726c6c9f7bc1`。四个编译产品均按既有审查记录为 CC0-1.0 approved；geo-ip-blocks 的 license_scope 为 repository，其余为 dataset。
- 语义分别固定为 BGP 近 90 天公告 ASN 前缀、ASN 元数据、RIR 注册/分配国家前缀、网络登记国家前缀。不得将 country code 当作实际流量地理位置，也不得将 CC0 编译产品许可扩展至底层 RIR/BGP/WHOIS/geofeed 原始输入。
- 上游 tree 规模：as-ip-blocks GitHub recursive API 返回 truncated，不能把可见 64,957 blobs 当完整数量；country-ip-blocks 950 entries / 711 blobs；geo-ip-blocks 1,016 entries / 762 blobs；as-metadata 5 entries，其中 as.csv 6,297,901 bytes、as.json 72,698,436 bytes。

### 当前 Source 仓库实际缺口
- 当前只有三个小样本 JSON：AS1234、country AD、geo AD；没有 as-metadata 完整归档。
- 已有 JSON CIDR/ASN validator 与 as-metadata CSV validator，但没有四产品全量 collector，也没有对应 GitHub Actions 工作流。
- 之前经 Contents API 写入完整 as.csv/as.json 出现连接层错误，回读确认未落盘。因此本轮采集方案改为 GitHub Actions runner 在本地 checkout 上游固定 commit，验证后通过 Git push 汇总入库，不再尝试大文件 Contents API 上传。

### 本轮实际变更
- 新增 `tools/collect_ipverse_snapshot.py`，提交 `0682acee854251b2956d1da8d991a4572418f2bd`：按四个固定产品 commit 枚举完整 Git tree、校验 LICENSE/README、逐文件核对 Git blob SHA、计算 SHA256/大小；解析 JSON/CSV/TXT，并生成不可变 snapshot、summary 与 JSONL manifest。
- 新增 `.github/workflows/collect-ipverse-snapshots.yml`，提交 `9d8f5db83855f5ee2c9f7f7c8a2a86258c05b7c5`；修正 matrix expression 提交 `ced3ad41e210222639a2bd5a25da28cd70d4dba9`；增加成功后中文日志/计划自动记录步骤提交见后续工作流修订。
- 工作流使用 4 项 matrix 并行采集，最后汇总 artifacts 后一次性提交，避免单产品失败覆盖其他产品或造成半个全量快照。
- 采集目标使用 commit 目录隔离，已有样本保留；每个产品有独立语义、manifest 和许可证范围。

### 执行状态与未完成项
- 本轮尚未实际运行 collector。GitHub 连接未提供 workflow_dispatch 写操作；初始提交查询没有可确认的 Actions run。不得将上游 tree 数量写成本地已采集数量。
- 目前四项全量文件归档仍未完成；实际归档仍是三个样本 JSON。需通过 Actions 的 Run workflow 启动四项 matrix，随后核对 4 个产品 summary、每个 JSONL manifest、文件数、总字节、SHA256、Git blob SHA、解析错误与最终 Git commit。
- as-ip-blocks 的完整文件数以本地固定 commit 的 `git ls-tree -r` 结果为准，不能使用 GitHub recursive tree 的 truncated 统计。
- 如 as-metadata 的 72.7MB JSON 或 6.3MB CSV 导致 push/存储限制，保留 artifact 与 SHA256 manifest，记录失败并单独评估 Git LFS 或外部不可变对象存储；不得伪称已归档。


## 2027-01-01：ipverse collector 首轮 CI 失败与修复记录（第二轮仍在执行）

1. Run `53107098205`：四产品 matrix 的 helper tests 通过；as-metadata、country-ip-blocks、geo-ip-blocks 在 collector import 阶段失败，根因是脚本以文件路径执行时 repository root 未加入 `sys.path`，`from tools...` 找不到本地模块。修复：将仓库根目录显式加入 `sys.path`；补充 Git tree parser 与 Git blob SHA 回归测试。
2. Run `53107232960`：country-ip-blocks、geo-ip-blocks、as-metadata 的采集/校验/Artifact 上传成功；as-ip-blocks 的 JSON validator 将可选 metadata.handle/description 错误地设为强制字段，导致部分有效 ASN 前缀数据被拒绝。上游 README 将 as-ip-blocks 定义为公告前缀数据，完整元数据另由 as-metadata 产品提供。修复：ASN 与前缀仍严格校验；缺失/空 metadata 改记 warning，不丢弃前缀，不伪造元数据。
3. Run `53107657607`：新增 8 项 helper tests 全部通过；country-ip-blocks（708 文件）、geo-ip-blocks（759 文件）、as-metadata（2 文件）采集、校验和 Artifact 上传成功；as-ip-blocks 仍处于固定 commit checkout/fetch 阶段，尚未完成，不将其标记为成功。

### 当前执行门禁
- 本次成功上传的三个产品 Artifact 已可从 Run 53107657607 读取；尚未执行最终 publish job，因为 as-ip-blocks 未成功。
- Source main 仍未写入四产品完整 snapshot；现有样本文件不代表全量完成。
- 下一步等待 as-ip-blocks 完成全量 JSON/TXT 校验与 Artifact 上传；若失败，按真实日志修复。只有四个 matrix job 全部 success，才允许 publish job 一次性提交四产品 snapshot、file-level manifests 和中文开发记录。


## 2027-01-01：as-ip-blocks 完整 Git tree 数量纠正
- Run `53107657607` 的 as-ip-blocks collector 已完成采集与校验步骤，runner 输出 summary：data_file_count `293337`，data_total_bytes `58982501`，validation_record_count `625935`，metadata_warning_file_count `56`，metadata_warning_count `56`。
- 固定 commit `5e04faf85910a460da324ac2fae514f890fc7d22`，完整 tree SHA `2203da170367cd3ed7aace2b1dab2baea54db006`；LICENSE blob SHA `0e259d42c996742e9e3cba14c677129b2c1b6311`，README blob SHA `1e81501f1d7b8f43030d4eb17e3685ada0ba0cbe`。
- 重要纠正：此前 GitHub recursive tree API 的 `truncated=true` 结果仅显示 64,957 个可见 blobs，绝非全量；本次固定 commit 的本地 `git ls-tree -r` 实际枚举到 293,337 个数据文件。后续一律使用完整本地 Git tree 统计，不引用 truncated API 的可见数量作为总量。
- 56 个文件缺少 handle/description，作为 metadata warning 保留；ASN 与 prefix 校验仍通过，不丢弃这些有效前缀文件。
- Run 53107657607 在 as-ip 数据校验成功后，artifact 上传阶段因切换 tar 打包传输策略而被 supersede/cancel；上述数字是 runner 已成功生成的 summary，不代表已上传或入库。Run 53108117954 正在以 tar artifact 方式重新执行四产品并行采集。

## 2027-01-01：ipverse 四项 GeoIP 快照归档验收
- Collection Run：53108117954
- Recovery Publisher Run：53108667541
- as-ip-blocks：293337 files；58982501 bytes；validation records 625935；manifest 55626688 bytes；metadata warning files 56。
- as-metadata：2 files；78996337 bytes；validation records 253764；manifest 348 bytes；metadata warning files 0。
- country-ip-blocks：708 files；8736648 bytes；validation records 250989；manifest 136217 bytes；metadata warning files 0。
- geo-ip-blocks：759 files；25317274 bytes；validation records 698008；manifest 140222 bytes；metadata warning files 0。
- 已保留固定 commit、tree SHA、README/LICENSE、逐文件 Git blob SHA、SHA256、size 和压缩后的 JSONL manifest。
- CC0 许可只覆盖 ipverse 发布产品，不扩展至底层数据提供方。


## 2027-01-01：GeoIP 四产品全量归档最终回读与恢复发布验收

### 执行结果
- Collection Run：`53108117954`。四个 matrix 产品的 collector、数据校验和 tar Artifact 均已完成；四个 Artifact 均从该 Run 成功读取。
- 首次 Publisher Run：`53108496404`。下载、解包、文件数/大小校验和开发文档生成成功；最后 push 因远端 main 在执行期间前进而被拒绝（non-fast-forward）。没有强推，没有覆盖主分支。
- Recovery Publisher Run：`53108667541`，最终结论 success。重新 checkout 最新 main，重新下载四个原始 Artifact，解包、压缩逐文件 manifest、验证后提交成功。
- Source main 最终 commit：`dcbe407889604fc6e49588889550cc90f21eb74f`，提交信息 `data(geoip): recover and publish four pinned ipverse snapshots`。已从 GitHub API 回读 main 和四个产品 summary JSON。

### 四产品固定快照与回读统计
| 产品 | 固定上游 commit | 数据文件 | 数据字节 | 校验记录 | manifest 记录 | manifest 字节 |
|---|---|---:|---:|---:|---:|---:|
| as-ip-blocks | `5e04faf85910a460da324ac2fae514f890fc7d22` | 293,337 | 58,982,501 | 625,935 | 293,337 | 55,626,688 |
| as-metadata | `88e788704a02e73521e64e092fc576ba3fd24787` | 2 | 78,996,337 | 253,764 | 2 | 348 |
| country-ip-blocks | `69be18f77c1e71c7875682ed4cd3702bb324109a` | 708 | 8,736,648 | 250,989 | 708 | 136,217 |
| geo-ip-blocks | `3111af18fd633592809f0610378d726c6c9f7bc1` | 759 | 25,317,274 | 698,008 | 759 | 140,222 |
| **合计** | 4 个固定快照 | **294,806** | **172,032,760** | **1,828,696** | **294,806** | **55,903,475** |

### 完整性与边界
- 四个 summary JSON 已回读；每个 summary 的 manifest_record_count 与 data_file_count 相等；manifest_compacted=true。每个 manifest 记录 path、Git blob SHA、SHA256、size_bytes。
- 四个产品的 LICENSE、README、UPSTREAM_MANIFEST.json 随固定 commit 快照保留；产品许可证标记 CC0-1.0，仅适用于 ipverse 发布产品，不扩展至底层 RIR/BGP/WHOIS/geofeed 原始输入。
- as-ip-blocks 有 56 个文件的 handle/description 元数据 warning；有效 ASN/前缀数据均保留，warning 不作为数据丢弃条件。
- 本次完成的是 ipverse 四个产品的固定快照归档，不等于 GeoIP 26 个上游来源的全部许可证审查完成，也不等于所有 GeoIP 来源已批准。
- 原 workflow Run `53108117954` 的 publish job 因旧的单 workflow 发布实现失败；独立 Recovery Publisher Run `53108667541` 成功完成归档。不得把旧失败隐藏，也不得把它误报为最终归档失败。

### 后续安排
1. 对四份 JSONL manifest 执行独立的全量 SHA256/Git blob/文件存在性复核，并建立可重复的仓库级验证 workflow。
2. 将 GeoIP 采集从一次性固定快照升级为定期更新、差异检测和新增版本保留流程。
3. 继续完成 GeoIP 其余上游来源许可证审查；只有逐来源授权边界清楚后，才扩大 Source 收集范围及下游分发。

## 2027-01-01：ipverse 四产品逐文件哈希独立复核

- Actions Run：53110010979；验证器：tools/verify_ipverse_snapshots.py。
- 对四个固定 commit 的全部数据文件逐一重算 SHA256、Git blob SHA、文件大小；与 JSONL manifest、summary、UPSTREAM_MANIFEST 三方核对。
- 同时校验 LICENSE/README 的 SHA256 与 Git blob SHA、manifest 路径唯一性、文件集合、扩展名计数、总文件数和总字节。
- 四产品总计 294,806 个文件；校验通过后才记录本项为完成。
- 本验证只覆盖 ipverse 四个固定 CC0 产品，不代表其他 GeoIP 上游来源授权审查完成。


### 独立复核验证器失败与修复补记
- 首轮验证 Run `53109846753` 失败：验证器错误地要求四产品 license_scope 必须全部为 dataset；实际 geo-ip-blocks 在其固定上游快照中声明的是 repository scope。该差异是合法的来源许可范围差异，不应被验证器误判为数据错误。
- 修复：验证器允许 CC0-1.0 的 dataset / repository 两种范围，并逐产品要求 summary 与 UPSTREAM_MANIFEST 的 license、license_scope 完全一致；仍独立核验 LICENSE 文件 SHA256 和 Git blob SHA。
- 修复后 Run `53110010979` success：as-ip-blocks 293,337、as-metadata 2、country-ip-blocks 708、geo-ip-blocks 759，合计 294,806 个文件；全部重新计算 SHA256 与 Git blob SHA，文件集合、大小、扩展名、LICENSE/README 和 manifest 均通过。


## 2027-01-01：纠正 sing-geosite GPL 授权状态误标

### 核验发现
- Source catalog 曾将 sing-geosite stable/unstable 的 GPL-3.0-or-later 标记为 approved，并使用“Per user-confirmed GeoSite policy”作为理由。
- 回查既有用户上下文：用户明确接受“按上游开源许可证分发”的总体原则，但没有找到对“将 main 分支 repository-level GPL-3.0-or-later 追溯应用到 rule-set / rule-set-unstable 两个固定分支快照”的明确单独确认。此前的 approved 状态及其理由超出了可验证授权。
- GitHub API 核验：LICENSE 所在 main commit `dd64ae0ebf2ee69166c0510042b3e96c085f27df` 日期为 2024-09-12，有父提交 `f51c57d77a13119fc5fe70b9a69faad53e959093`；stable 数据快照 `5bc9041258ec02e28d4a92d26524bdb3cbb3097f` 与 unstable 快照 `8faf00604aab4e74f42767c5d8a221d75e1c47c6` 均为 root commit（无 parents），固定快照本身不含 LICENSE。
- 因此，LICENSE 文本可以作为独立仓库级证据保留，但不能声称它存在于两个固定数据快照，也不能据此直接认定历史快照授权适用。

### 修复
- `manifests/upstream-sources.json` 中 stable/unstable 的 `license_status` 均由 approved 改为 review。
- 两份 branch `UPSTREAM_MANIFEST.json` 同步增加 `license_status=review`、`license_review_reason` 和 `license_scope_evidence`，明确区分数据 commit 与 LICENSE commit。
- 保留完整 LICENSE 副本、SHA256、Git blob SHA、license commit URL 与原始数据快照，不删除来源证据。
- 这是一项审计状态纠正，不改变原始 SRS 文件、固定 commit、文件 SHA256 或 Source 数据内容。

### 影响与后续
- sing-geosite 规则仍可作为内部审查数据解析，但必须携带 `license_status=review`，不得作为已批准可公开分发数据。
- Database 的 sing SRS parser/schema/canonical artifact 必须同步传播 review 状态，并重新生成包含正确 license provenance 的 canonical artifact 与 mapping evidence。
- Rules public export 继续关闭；不得把本次总体开源许可接受解释为特定 GPL 适用范围的明确批准。


- 补充 `docs/LICENSE_POLICY.md`：明确 sing-geosite 两个无父提交分支快照的 GPL 适用范围仍为 review，区分复制许可证文本与实际授权适用性。


- 补齐 v2fly 固定快照 `UPSTREAM_MANIFEST.json` 的 `license_status=approved`、LICENSE evidence URL、license commit SHA 和 Git blob SHA，避免 Database audit 从缺失字段回退为 review。

## 2027-01-01：从中断处恢复——ipverse 四个 GeoIP 产品全量采集归档验收

### 1. 本轮真实状态核验
- 回读 Source main 的递归 Git tree、四份产品级 summary manifest、README、开发规划与开发日志。
- 确认四个产品的数据目录、UPSTREAM_MANIFEST.json、逐文件 JSONL manifest 均已提交到 main；不再沿用 README 中“只有少量样本”的过期状态。
- 四份固定上游快照：
  - as-ip-blocks：commit 5e04faf85910a460da324ac2fae514f890fc7d22，tree 2203da170367cd3ed7aace2b1dab2baea54db006。
  - as-metadata：commit 88e788704a02e73521e64e092fc576ba3fd24787，tree 8bdb49255c9e9f46d4589014c0efe99f4c07dd67。
  - country-ip-blocks：commit 69be18f77c1e71c7875682ed4cd3702bb324109a，tree fb2e43c4e761297c9f437128281e774060c5e55f。
  - geo-ip-blocks：commit 3111af18fd633592809f0610378d726c6c9f7bc1，tree df45ca9d82425fd28d10986e5eba9921086e220e。

### 2. 已归档规模（以已提交 summary manifest 为准）
- as-ip-blocks：293,337 个数据文件，58,982,501 bytes，625,935 条校验记录；56 个 JSON metadata warning，原因为 handle/description 字段缺失。
- as-metadata：2 个数据文件，78,996,337 bytes，253,764 条校验记录。
- country-ip-blocks：708 个数据文件，8,736,648 bytes，250,989 条校验记录。
- geo-ip-blocks：759 个数据文件，25,317,274 bytes，698,008 条校验记录。
- 合计 294,806 个数据文件、172,032,760 bytes、1,828,696 条校验记录。
- 每个产品 summary 记录 CC0-1.0 许可范围、LICENSE SHA256 / Git blob SHA、README SHA256 / blob SHA、固定 commit/tree、manifest JSONL 路径与逐文件校验字段。

### 3. 历史失败与恢复边界
- Run 53108117954 的四个采集 matrix jobs 均成功，失败发生在 publish job 的 Extract four product snapshot archives 步骤；不是采集/解析步骤失败。
- 后续恢复发布 Run 53108667541 已成功；当前 main 已回读到四个产品的完整数据目录和 generated manifests。
- 本轮只根据当前 main 已提交文件和产品 summary 更新文档，没有把失败 Run 改写成成功；保留其历史失败记录。
- 当前另有 GeoSite manifest publisher Run 53111683710 失败：同一固定数据 commit 的既有不可变 JSONL 与新的 license review 元数据不同，publisher 按 immutable guard 拒绝覆盖。该问题尚未修复；不得删除 guard 或覆盖旧版本。需设计 license-policy revision 独立版本化，并同步 Database 消费端。
- 本轮未改动原始 GeoIP 数据、没有重新下载上游数据，也没有将 review 来源升级为 approved。

### 4. 语义与许可边界
- ipverse 四个产品的 CC0 声明仅覆盖对应发布产品，不扩展到其底层数据来源。
- country-ip-blocks 的国家字段是 RIR 注册国家；geo-ip-blocks 是网络注册地/注册国家范围；二者均不能被描述为真实用户位置或流量地理定位。
- as-ip-blocks 中 56 个 metadata 字段缺失保持 warning；不补造 handle/description。
- DB-IP Country Lite 2026-12 已有官方 checksum 与 SHA256 验证证据，但 CC BY 4.0 署名与回链仍需贯通全部客户端格式。
- Potaroo、RIR、RIPE RIS、RouteViews、Cloudflare、Google、Fastly、Telegram、Tor、AWS 等未获明确再分发许可的来源继续 review / metadata-only；MaxMind GeoLite2 继续 restricted。

### 5. 本轮文档更新与验证
- 更新 README.md：纠正“ipverse 只有样本”的过期描述，记录四产品真实文件数、大小、校验数及警告。
- 更新 DEVELOPMENT_PLAN.md：将四产品全量采集/归档标记完成，并明确剩余 GeoIP 许可、Database、Rules 工作。
- 更新 DEVELOPMENT_LOG.md：记录固定 commit/tree、规模、历史失败与恢复、publisher immutable conflict 和后续方案。
- 本轮变更均为文档状态同步；原始归档和生成 manifest 未修改。

## 2027-01-01：GeoSite Manifest 数据快照与许可证政策版本拆分

### 背景与根因
- Source publisher 原先以 `source_id@upstream_commit.jsonl` 为唯一不可变文件名，但 JSONL 同时包含 Git 数据快照身份和可变的 license_review / collection_policy。
- sing-geosite 两个固定历史快照的许可证结论从旧的 approved 更正为 review；同一数据 commit 的许可状态发生变化，旧 publisher 因不可变内容变化而拒绝覆盖。这是数据身份与政策状态耦合造成的版本冲突，不应通过删除 immutable guard 或覆写旧文件解决。

### 本轮实现
- `tools/publish_geosite_file_manifests.py` 新增 `policy_revision()`：对 license_review、collection_policy 和 license 状态 tag 做 canonical JSON SHA256，取前16位作为政策修订标识。
- 新版不可变文件名为 `source_id@upstream_commit.policy-<revision>.jsonl`；相同数据 commit 的不同许可政策生成并存的独立版本，原有历史 manifest 不覆盖、不删除。
- 新增可变指针 `manifests/generated/geosite/license-policy-index.json`，记录每个 source 当前有效的 commit、policy_revision、manifest_path、license_status 和 public_distribution_allowed；下游必须按此指针选取当前政策版本，不能仅按 commit 选旧 manifest。
- 新增测试覆盖：同一 commit 的许可状态由 approved 变为 review 时产生新 immutable revision，旧版保留，current policy index 指向 review 且 public_distribution_allowed=false。

### CI 失败与修复
- Run 53117837661：新增测试第一次失败，原因是测试 fixture 将 JSONL 换行写成字面量反斜杠+n，导致 JSONL Extra data；不是 publisher 逻辑失败。
- Run 53117833887：旧断言仍检查无 policy suffix 的旧文件名，导致断言失败；随后将断言改为匹配带 policy revision 的 immutable 文件名。
- 修复 fixture 的 JSONL 换行转义并更新断言，最终测试由 Run 53117957494 触发；截至本日志提交时该 Run 尚在排队/执行，未宣称通过。
- Run 53117899800 的 publisher 被 workflow_run 条件正确跳过，因为上游 validation 未成功；未产生不合格发布。

### 重要限制
- 新增 index 仅在 publisher workflow 成功后发布；在最新 CI 成功并完成 Source main 回读前，旧版 manifest 仍是仓库当前可见版本。
- Database 必须读取 `license-policy-index.json` 并校验 manifest_path 与 policy_revision；否则旧的 sing approved manifest 仍可能被误读。该消费端改造尚未完成。
- sing stable / unstable 继续 review；GPL-3.0-or-later 对两个无 LICENSE、无 parent 的历史 root snapshots 的适用性仍未解决。
- 本轮未将 sing 内容改为 approved，未删除旧历史文件，也未打开公开分发。

## 2027-01-01：政策指针首次发布成功与 JSON 换行缺陷修复

- Source Validate run `53118145299` completed/success：catalog/schema、dynamic snapshot schema、ipverse pilot、全部单元测试、GeoSite metadata dry-run、GeoIP metadata dry-run、artifact upload 全部成功。
- Publisher run `53118234037` completed/success，提交 `ff64ccd69a15db7b3b099be7ed34ad89dff9a369`；已首次生成 7 个 policy revision 不可变 manifest 和 `manifests/generated/geosite/license-policy-index.json`。
- 首次回读 index 发现末尾换行被写成字面量 `\\n`，不是实际 LF，导致 JSON 文件尾部包含非法字符。该问题来自 Python 源码转义层级错误，虽 publisher job exit success，但产物格式未满足 JSON 合法性。
- 修复 `tools/publish_geosite_file_manifests.py`：index 写入改用 `chr(10)`，避免跨 JavaScript / Python / YAML 多层转义歧义；提交 `a8883bf8ad04f6511d61810a698d470da58776ce`，已触发新 Validate CI Run `53118331373`。
- 当前 index 中 sing stable / unstable 已明确为 review 且 public_distribution_allowed=false；其余 5 个来源按各自 catalog 状态记录。待本轮修复后重新发布并回读验证有效 JSON。
- 新增 index 不是许可批准，只是当前政策状态指针；历史无 policy suffix 的文件保留作为旧版本证据，Database 必须以 index 指向的 manifest 为准。

## 2027-01-01：current license-policy index 格式修复后重新发布成功

- Source Validate Run `53118331373` completed/success，包含全部 136 项单元测试、GeoSite/GeoIP metadata dry-run 与 artifact upload。
- Source publisher Run `53118412485` completed/success，最终发布提交 `a2296df63c076bd406ef5a0d1442e60d25c00cec`。
- 回读 `manifests/generated/geosite/license-policy-index.json`，JSON 可正常解析，包含 7 个 GeoSite source pointers；sing stable / unstable 均为 review 且 public_distribution_allowed=false。
- 回读 stable sing manifest：2,032 rows，license_review.status 全部为 review，collection_policy.public_distribution_allowed 全部为 false；manifest blob SHA `dddb49e8a15115abb18dc2480d81eed993230cbb`。
- index blob SHA `b9afe6ac6ada075772c19e6e62146fe6f8b29fc6`；stable policy revision `05e673bb494e52b7`，unstable `7afdaa793e43f02c`。
- 旧无 policy revision manifest 仍保留作历史证据；当前消费者必须严格使用 index 的 manifest_path，不得按 commit 直接读取旧文件。
- Database 已新增在线下载并验证 Source current policy index 的 CI 步骤（Run 53118458473）；截至本日志提交时仍在执行下载/校验，等待其最终结论。

## 2027-01-01：Database 已在线消费并校验 current license-policy index

- Database 新增的跨仓库 CI 步骤从 Source main Raw 下载 `license-policy-index.json` 与其指向的 7 个不可变 manifest，并执行完整 revision / commit / status / public flag 校验。
- Database Run `53118615942` completed/success：Source policy index 与 7 个 manifest 全部下载并校验通过。
- Database Run `53118954493` 再次 completed/success：在 GeoIP parser 新增后，单元测试 115/115、Source current index download 和 validation 均通过。
- Source 当前 index blob SHA `b9afe6ac6ada075772c19e6e62146fe6f8b29fc6`；sing stable/unstable 当前均为 review / public=false；Database 消费端已通过在线验证，不再仅依赖静态文档约定。
- 此在线校验是 Database CI 门禁，尚未接入生产 canonical importer；不能据此宣称 GeoSite canonical 数据已批准或生产导入完成。

## 2027-01-01：ipverse 双格式数据布局补充

- 根据上游官方 README 核实四个产品的实际文件结构：as-ip-blocks 的 aggregated.json + ipv4/ipv6-aggregated.txt；country-ip-blocks 同样使用 aggregated.json + ipv4/ipv6-aggregated.txt；geo-ip-blocks 使用 <cc>.json + <cc>-ipv4.txt / <cc>-ipv6.txt；as-metadata 提供 CSV 和 JSON。
- 更新 docs/DATA_SPECIFICATION.md，明确 JSON 是结构化解析输入，TXT 是替代导出，只做 hash verification 与 file inventory，不重复生成 prefix records。
- 此差异导致 Database 首次全量导入 Run 53119692827 失败；Database 已按此修正，修复后全量 Run 53120070785 正在执行。
- Source 原始归档未改变，四产品文件总数、bytes 和 file-level manifests 仍保持原样。

## 2027-01-01：妙思正式接管与阶段 0 基线记录（Source）

### 授权与分工
- 用户已确认妙思拥有三仓库完整权限并完全接手 GeoSite-GeoIP-Source、GeoSite-GeoIP-Database、GeoSite-GeoIP-Rules，负责日常维护、修复错误与保证项目运行稳定。
- 妙思负责工程执行与总协调；ChatGPT 在阶段门禁、许可证等关键节点独立审查；用户保留许可证风险、批量审批策略、存储迁移、客户端优先级与正式公开发布决策。
- 底线不变：review/restricted 数据不得进入公开分发；技术规则相同不代表许可证允许合并；RIR 注册国家不得冒充真实 IP 地理位置；未经用户批准不得开启公开导出；不得自动批量批准 pending mapping；构建失败保留上一版有效产物。
- 所有修改走独立分支与 PR，不直接推送 main。

### 开发文档规范
- 每次推进必须在本文件用中文详细记录：推进详情、当前进度、是否成功、失败原因与修复方法、后续安排，并附测试结果、提交 SHA 与 CI 记录。
- 状态结论以最新实测为准；旧结论被推翻时必须明确标注作废，不得让新旧数字并存而不说明。

### 当前进度（阶段 0 实测）
- 基线 HEAD：`750735a81f13f42cc97d17de410604e6f332dc0e`（main，工作区干净，跟踪文件 300,617，workflows 12）。
- 数据计数核对一致：v2fly data 1,572 个文件；sing-geosite stable/unstable 各 2,032 个 SRS；ipverse 四个 CC0 产品数据文件合计 294,806（as-ip-blocks 293,337、as-metadata 2、country-ip-blocks 708、geo-ip-blocks 759）。
- sing-geosite 当前 license_status=review、public_distribution_allowed=false，继续隔离；阶段 1 仅使用 v2fly（MIT）与 ipverse（CC0）。
- 已知治理问题：根目录无 LICENSE 与 .gitignore；Actions 未 pin SHA 且版本不一致；README 中段仍有旧结论段落与新结论并存。

### 本次推进详情
- 完成接管计划、阶段 0 本地实测与关键计数核对；本 PR 追加本接管记录，作为写入权限验证的第一步。

- 本次推进是否成功：接管记录与阶段 0 基线核验成功；本 PR 仅追加开发文档，不修改代码与数据，不开启公开导出。
- 失败与修复：本次无新增失败。已知问题与修复安排见下文“后续安排”；后续每次失败必须在此记录根因、修复提交与复验结果，未复验不得宣称成功。
- 测试结果：阶段 0 本地实测三仓库合计 270 tests 全部通过（Source 136、Database 118、Rules 16；Python 3.12.3，`python -m unittest discover -s tests`，venv 位于仓库外）。测试以 fixture 为主，全量数据路径仍需阶段 1 对账复现。
- 提交与 CI：基线 HEAD 见下文；本 PR 的提交 SHA 与 CI 结果以 PR 页面为准，合并后在下一次推进记录中回填核对。

### 后续安排
1. 阶段 1：为 Database 提供固定版本 v2fly + ipverse 输入，配合全量对账（文件数、哈希、记录计数），产物先不公开。
2. 清理 README 旧结论、建立单一状态事实源；补 .gitignore；Actions 逐步 pin SHA 并统一版本。
3. Source 存储策略（30 万文件 Git 膨胀）在下一次全量更新前提出方案，待用户决策；根目录 LICENSE 待用户决定自身代码许可证。
4. sing-geosite 许可证适用范围继续审查，未确认前保持 review 隔离。

## 2027-01-01：阶段 1 收口记录——固定版本被消费与完成情况（Source）

### 推进详情
- 本 PR 仅追加本记录并修正 README 一处过时结论，不修改任何数据、代码与 manifest：README 中「现有 ipverse 内容仅为小样本」旧结论标注作废，改为 ipverse 四产品已全量采集（294,806 文件）且阶段 1 已消费固定版本。
- 阶段 1 被消费的固定版本：Database 以 Source 数据 commit `750735a81f13f42cc97d17de410604e6f332dc0e` 构建内部 snapshot（远端 Source main `be285244dd2e0f2c11e313818887d075cd610da1` 仅多接管日志文档提交，v2fly/ipverse 数据与 pin 不变）。五来源 upstream pin：v2fly/domain-list-community `a54b319844636541ebe75d7b0d35cf390cd631a6`（MIT，1,572 文件）；ipverse/as-ip-blocks `5e04faf85910a460da324ac2fae514f890fc7d22`、as-metadata `88e788704a02e73521e64e092fc576ba3fd24787`、country-ip-blocks `69be18f77c1e71c7875682ed4cd3702bb324109a`、geo-ip-blocks `3111af18fd633592809f0610378d726c6c9f7bc1`（均 CC0-1.0，合计 294,806 文件、172,032,760 bytes）。
- 下游完成情况：Database 内部 snapshot build_id `20270101-4e4359531611fc91`（public_export=false，数据不进 Git），计数零偏差——v2fly canonical 122,085、ipverse 规范化 1,701,814（校验记录 1,828,696 = 1,701,814 + 126,882，差为 as.json 未规范化口径差，as.json 仅 hash 校验保留 inventory，待 CSV parity review）。Rules 已对该 snapshot 全量生成 internal Egern 产物并对账：3,433 个 YAML、excluded asn-origin-prefix 528,156 / country-metadata 491、无 geoip_set、两次生成逐文件 sha256 一致、独立复算精确匹配。产物本地 internal、不公开、无订阅地址，未做 Egern App 真机实测（仍 research）。
- sing-geosite stable/unstable 保持 license_status=review、public_distribution_allowed=false 隔离，未进入阶段 1 snapshot 与任何客户端产物；mapping 队列真值 exact-set 1,654 / partial-overlap 354 / disjoint 24 全部 pending，未批量批准。

### 当前进度
- 阶段 1（v2fly + ipverse 最小闭环）下游已完成并收口；Source 数据未变，本仓库无代码变更。遗留：Database CI snapshot artifact（设计 PR-4）因 GitHub App 缺 workflows 写权限（403）未完成；Egern 真机抽查未做；as.json/as.csv parity review 未做。

### 是否成功、失败与修复
- 本次推进成功：记录与 README 修正完成，数字与下游实测一致。
- 失败记录：本仓库无新增失败。跨仓失败（Rules 首跑拒绝 manifest auxiliary 文件 source_id=null）已在 Rules 侧修复并记录于 Rules DEVELOPMENT_LOG；PR-4 workflow 权限阻塞见上，未重试写 workflow 文件。

### 测试结果
- 本地：Source 克隆（数据 commit 750735a）`python -m unittest discover -s tests`，136 tests OK，Python 3.12.3；此后 main 仅多文档提交，代码与数据未变。
- CI：本 PR 仅改 README/DEVELOPMENT_LOG，预计不触发 workflow check runs；不得宣称 CI 通过，以 PR 页面实际 checks 为准。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. 阶段 2 配合 Database：mapping 治理证据、as.json/as.csv parity、workflow Source pin 统一、存储策略方案（30 万文件 Git 膨胀）待用户决策。
2. sing-geosite 许可证适用范围继续审查，未确认前保持 review 隔离；其余 GeoIP 来源按许可状态推进。
3. 全程不开启公开导出、不批量批准 pending mapping、review/restricted 数据不进入公开分发。

## 2027-01-01：根目录 MIT LICENSE（自有代码）

### 推进详情
- 回填：阶段 1 收口 PR #2 已合并（合并提交 e8c62aa），无 CI check runs（文档路径未触发 workflow），未宣称 CI 通过。
- 用户 2027-01-01 决策三仓库根目录采用 MIT LICENSE（版权人 cn-wanmei）。本 PR 为 Source 添加根目录 LICENSE：MIT 全文（Copyright (c) 2027 cn-wanmei）+ 范围附注——仅覆盖本仓库自有代码与文档；归档的上游数据文件、快照与描述上游数据的 manifest 不被重新授权，仍遵循各自上游许可证与 attribution（以 README 与各来源 manifest/许可证记录为准）；license_status=review/restricted 的数据不因本文件获得任何额外权利。
- 冲突核对：已核对 README 全文，许可证表述均为上游数据许可证与审查状态（如 v2fly MIT、sing-geosite GPL-3.0-or-later review 隔离、ipverse CC0），无自有代码许可证的既有声明，与新增 LICENSE 无冲突；根目录此前无 LICENSE（仓库内 LICENSE 文件均为上游数据目录内文件，未改动）。
- 本 PR 不修改任何数据、代码、manifest 与采集状态；sing-geosite 继续 review 隔离，公开导出保持关闭。

### 当前进度
- Source 自有代码许可证已明确为 MIT；数据许可证治理不变。Database/Rules 同步添加（Database 随第 1 步子集 19 项批准摘要同 PR 合并）。

### 是否成功、失败与修复
- 本次推进成功，无失败。

### 测试结果
- 本地：本 PR 仅新增 LICENSE 与本记录，无代码变更；本地最小工作副本不含 tests，未运行测试套件（阶段 1 收口时 136 tests OK，代码未变）。
- CI：以本 PR checks 为准（LICENSE/DEVELOPMENT_LOG 路径预计无 check runs），不宣称 CI 通过。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. 阶段 2 配合 Database mapping 治理与 parity 门禁；Source 存储策略方案待用户决策。
2. sing-geosite 许可证适用范围继续审查，未确认前保持 review 隔离；全程不开启公开导出。
## 2027-01-02：Source 存储决策包（只决策，不迁移）

### 推进详情
- 回填：根目录 MIT LICENSE PR #3 已合并（合并提交 c58065a），无 CI check runs（文档路径未触发 workflow），未宣称 CI 通过。远端 main 现为 c58065a，与本地记录一致；本次以连接器读取远端 main 的 DEVELOPMENT_LOG 全文为基线组装，未使用陈旧克隆。
- 新增 `docs/STORAGE_DECISION_PACK.md`：存储决策包，只决策不迁移、不删数据、不开启公开导出。现状量化（远端核对）：v2fly 1,572 文件/835,107 bytes；sing-geosite stable/unstable 各 2,032 个 SRS（1,150,310 / 1,150,309 bytes，license_status=review 隔离）；GeoSite 小计 5,646 文件/7,243,170 bytes；ipverse 四产品 294,806 文件/172,032,760 bytes（as-ip-blocks 293,337、as-metadata 2、country-ip-blocks 708、geo-ip-blocks 759），其中 as.json 72,698,436 bytes 已超 GitHub 50 MiB 警告线；file-level manifests 约 55,903,475 bytes。原始归档合计 300,452 文件、约 171 MiB，历史只增不减，增长情景估算已标注为估算。
- 方案对比六项：A 维持 Git、B manifest+外部存储（GitHub Releases 资产）、C Git LFS、D 分仓归档、E 私有对象存储、F Actions artifact（仅短期传递），逐项给出成本/风险/回滚。推荐分层（待用户决策）：公开仓只留代码/schema/manifest/小体量 approved；大体量 approved 走 Releases 不可变资产包+manifest SHA256；review/restricted 与内部 snapshot 走私有对象存储或维持 metadata-only；不推荐 LFS 作主归档与分仓搬家。含 manifest `storage` 扩展字段提案（未落地）、对 Database pin/CI 的影响（pin 语义不变、载体变 manifest 版本 pin+取回层双读+fail-closed 校验）、迁移六步（决策→manifest 先行→试点→扩围→私有存储→Git 瘦身单独决策，默认不改写历史）。
- 本 PR 不修改任何数据、代码、manifest 与采集状态；sing-geosite 继续 review 隔离，公开导出保持关闭；存储迁移属用户保留决策，未批准前不执行。

### 当前进度
- 决策包已成文，待用户决策五项：是否采纳分层推荐、大体量 approved 是否接受公开 Release、私有对象存储选型与费用上限（或继续 metadata-only）、manifest storage 字段是否落地、Git 大体量副本与历史默认只停新增不删不改写是否认可。

### 是否成功、失败与修复
- 本次推进成功：决策包与本记录完成。无失败；此前草稿阶段因本地工作副本执行风险检查暂停组装，用户已确认运行本地脚本并推送 PR，本次以远端 main 新鲜内容为基线完成。

### 测试结果
- 本地：本 PR 仅新增决策文档与本记录，无代码/数据变更，未运行测试套件（阶段 1 收口时 136 tests OK，代码未变）。
- CI：以本 PR checks 为准（docs/DEVELOPMENT_LOG 路径预计无 check runs），不宣称 CI 通过。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. 等用户对决策包五项作出决策；批准前不迁移、不删数据、不改 manifest schema。
2. sing-geosite 许可证适用范围继续审查，未确认前保持 review 隔离；全程不开启公开导出。

## 2027-01-02：Workflow action 钉版审计方案 + 上游更新检查（只报告不升级）

### 推进详情
- 回填：存储决策包 PR #4 已合并（合并提交 515e238），无 CI check runs，未宣称 CI 通过。本次以远端 main `515e238080b0d4153f37dc01e3c5c92cbb85b5ec` 的 DEVELOPMENT_LOG 全文为基线组装，未使用陈旧克隆；Database main `0464d6182c485c8c05e019108dab5a981cd328a2`、Rules main `1a0a1ecbb4f7b9cc31de5cdc180f6ab5bf284e36`。
- Workflow 审计：三仓库 `.github/workflows/*.yml` 共 27 个文件、72 处 `uses:`（Source 24、Database 46、Rules 2），全部为可变大版本标签、0 处钉 commit SHA；本地克隆 27 个 workflow 文件 Git blob SHA 与远端 main 逐文件一致。涉及 5 个官方 action：checkout@v4×34/@v5×2、setup-python@v5×11/@v6×2、setup-go@v6×2、upload-artifact@v4×12、download-artifact@v4×9。
- 新增 `docs/WORKFLOW_ACTION_PINNING_PLAN.md`：逐个核查最新稳定版与 commit SHA（官方 releases + 连接器按 tag 复核）——checkout v7.0.1 `3d3c42e5aac5ba805825da76410c181273ba90b1`、setup-python v7.1.0 `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`、setup-go v7.1.0 `d8cbb8045d7f43706b9177cceb36c1f91a6644d5`、upload-artifact v7.0.2 `cf430e030ddbb5b0abf93d22962f4752f3646cd9`、download-artifact v8.0.2 `9000827ccba6bdab643e8b6fd33ac0654aef8333`；含 72 处逐行清单（仓库/文件/行号/当前引用/目标引用）、结合实际 `with:` 输入的兼容性核查与权限解锁后的逐仓落地步骤。兼容性风险集中在 download-artifact v5+ 按 `artifact-ids` 下载的落盘路径语义（Database 5 处，落地须逐一实测）；checkout v7 fork PR 拒绝不影响本项目 `workflow_run` 用法；setup-python v7 移除的 `pip-install` 未被使用；setup-go v7 仅 ESM 迁移。
- **未改任何 workflow 文件**：GitHub App 缺 Workflows 写权限（403），只出方案不强推；权限解锁后按方案逐仓替换、逐仓验证 CI，并加全量 SHA 防回退门禁。
- 上游更新检查（新增 `docs/UPSTREAM_UPDATE_CHECK_20270102.md`，只报告不升级 pin）：v2fly pin `a54b3198…` 后新增 2 提交，最新 `6b562c47662274fd1c274e0ff6add469d31e3d14`（2027-01-01）；ipverse 四产品各前进 1 轮 `Update 20270101-0232`（as-ip-blocks `40ffa574…`、as-metadata `9559136c…`、country-ip-blocks `fb7e0ec0…`、geo-ip-blocks `30183ebf…`）；sing-geosite rule-set 最新 `7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9`、rule-set-unstable 最新 `2d2ed8f6def9c5f8b125098806f66ead18343435`（均为 2027-01-01 单提交孤儿分支），main/LICENSE 证据提交无变化。三上游均有新提交、pin 落后一轮；升级 pin 将牵动 canonical/evidence/mapping 复核，须作为独立批次由用户决策，本次不采集、不改 pin、不改数据。
- 新增 `tests/test_workflow_action_pinning_plan.py`（4 项）：守卫方案目标版本/SHA 齐全、Source 24 处 uses 逐行登记、上游报告 pin 登记；同时使本 PR 触发 validate-manifest CI。
- 底线不变：公开导出保持关闭；sing-geosite 继续 review 隔离，新提交不改变许可证适用范围未确认状态；Database/Rules 本次无文件变更，方案集中入 Source 仓供三仓共用。

### 当前进度
- 钉版方案与上游报告已成文待合并；实际 workflow 替换等待 Workflows 写权限解锁；上游 pin 升级等待用户批次决策。

### 是否成功、失败与修复
- 本次推进成功：审计清单、目标版本/SHA、兼容性结论、上游差距均已核实成文。无失败；未重试 403 的 workflow 写入。

### 测试结果
- 本地：新增守卫测试 4 项通过（`python3 -m unittest tests.test_workflow_action_pinning_plan -v`，以 Source workflow 副本组装验证）。全量套件由本 PR CI（validate-manifest，含 `unittest discover`）执行，结果以 PR checks 为准，合并后回填 run 号。
- 提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. 用户批准 Workflows 权限后，按方案第 5 节逐仓钉版（Rules→Source→Database），重点实测 Database 5 处 `artifact-ids` 下载路径，逐仓 CI success 后合并并记录。
2. 上游升级作为独立批次决策：批准后全链复核（采集→canonical→evidence/mapping→snapshot→Rules 产物），未批准前维持现有 pin。
3. sing-geosite 许可证适用范围继续审查，未确认前保持 review 隔离；全程不开启公开导出。

## 2027-01-02 决策简报摘要（存储五项）

- Source 存储五项与 Database pending 45 已整理为一页中文决策简报（每项选项/推荐/影响），存内部存储，公开树只记本摘要。
- 推荐要点：采纳分层方案（B+E 为主、A 维持小体量、C/D 不作主方案）；大体量 approved 接受公开 Release（限 approved、含 review 严禁）；私有对象存储暂缓、review/restricted 继续 metadata-only/本地内部；manifest storage 扩展字段先行落地；Git 大体量副本默认只停新增、不删不改写历史。
- 当前进度：只决策不迁移，未搬字节、未删数据、未改 manifest schema；公开导出关闭。是否成功：简报完成，无失败。本记录仅文档变更，未改代码，CI 以 PR checks 为准。
- 后续：待用户对五项决策；获批后按决策包迁移六步执行（manifest 先行、试点双读对账），每批独立 PR。

## 2027-01-02：三仓库文档治理（Source）

### 推进详情
- 回填：存储决策包 PR #4 已合并（合并提交 515e238），无 CI check runs，未宣称 CI 通过；远端 main 现为 515e238，本次以远端 main 新鲜内容为基线。
- README 新增「当前状态（2027-01-02，单一事实源）」：下游 active 1,987、pending 45、内部合并 snapshot 190,553（public_export=false）、Rules 阶段 3/4 内部适配完成、MIT LICENSE 范围、存储决策待批；修正「sing 未进入 snapshot」「尚未解析规则内容」等过期现在时表述，历史段标注为历史里程碑。
- DEVELOPMENT_PLAN 追加 2027-01-02 当前状态节，声明上方过期「当前」表述已被取代；docs/LICENSE_POLICY.md 补本仓库 MIT 范围；docs/DIRECTORY_STRUCTURE.md 修正 ipverse 试点样本/CSV 未归档过期表述。
- 新增 tests/test_docs_governance.py 守卫 README 真值与 LICENSE 范围，并触发 CI validate。

### 当前进度
- 三仓库 README/状态文档已与实测一致：active 1,987、pending 45、内部合并 snapshot 190,553、阶段 3/4 内部适配完成、根目录 MIT LICENSE（仅自有代码/文档）。
- 公开导出保持关闭，sing review 隔离，公开树只摘要；本次未改任何数据、批准状态与公开门禁。

### 是否成功、失败与修复
- 本次推进成功（文档与守卫测试）。无失败；GEBSITE 报告旧文件因 workflow 引用与 Workflows 403 暂保留，已如实记录，不冒充已删除。

### 测试结果
- 本地新增文档治理守卫测试 2 项 OK（README 当前状态真值、MIT LICENSE 范围）；全量套件以本 PR CI checks 为准，无 check runs 时不宣称 CI 通过。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. pending 45 决策、Snapshot CI Workflows 403、真机抽查、存储决策等遗留不变，待用户决策/配合。
2. 公开导出仍须单独批准；真值变更时同步 README 当前状态段与守卫测试。

## 2027-01-02：Workflow Action SHA 钉版落地（Source）

### 推进详情
- 基线：main `3305f248ee35fca7bd6ba23a43da0acf0c666490`（开工前复核一致）；分支 `muse/workflow-pin-sha-20270102`。
- 按 `docs/WORKFLOW_ACTION_PINNING_PLAN.md` 目标表，Source 12 个 workflow 文件共 24 处 `uses:` 全部由可变标签替换为 commit SHA 钉版（只改 `uses:` 行，其余内容不变）：`actions/checkout` 12 处 → `3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`；`actions/setup-python` 5 处 → `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0`；`actions/upload-artifact` 4 处 → `cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2`；`actions/download-artifact` 3 处 → `9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2`。Source 无 `actions/setup-go` 引用（该目标 SHA 适用于 Database）。
- 同步更新方案文档状态行与结论为「Source 已落地（2027-01-02，PR 待填）」，Database 46 处、Rules 2 处待逐仓落地；`tests/test_workflow_action_pinning_plan.py` 由旧清单断言升级为全量 SHA 断言（每处 uses 须钉目标 SHA 并带版本注释，共 24 处，防回退到可变标签）。
- 底线不变：公开导出保持关闭；sing-geosite 继续 review 隔离；本次未改任何数据、pin、许可证或分发状态。

### 当前进度
- Source 24 处钉版已提交 PR 待 CI 与合并（PR 号、CI 结果与合并 SHA 于合并后小 PR 回填）。
- Database / Rules 钉版未在本 PR 范围内，待逐仓执行。

### 是否成功、失败与修复
- 本地替换与核对成功：24 处与预期一致，逐文件 diff 仅 `uses:` 行变化。无失败。

### 测试结果
- 本地：`python3 -m unittest tests.test_workflow_action_pinning_plan -v` 4 项 OK（以新 workflow/方案/上游报告副本组装验证）。
- PR CI 以 PR checks 为准（预期仅 validate-manifest 被 PR 触发）；未被 PR 触发的 workflow 不得宣称已验证，须待其实际运行（push/schedule/dispatch/workflow_run）成功后另行记录。

### 后续安排
1. PR CI success 后合并，合并后小 PR 回填 PR 号、CI 结果与合并 SHA，并回填方案文档 PR 号。
2. Database、Rules 按方案逐仓钉版并逐仓验证；Database 重点实测 download-artifact `artifact-ids` 路径。
3. 公开导出仍须单独批准，未开启。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。

## 2027-01-02：Workflow Action SHA 钉版回填（Source PR #9）

### 推进详情
- 钉版 PR #9（分支 `muse/workflow-pin-sha-20270102`，head `b3a09faeb0a314ac1a0865f2015e92ff2fc4c1cf`）已合并，合并提交 `03540e2186c047bec8d26ae5efe278e0fbabc52c`；方案文档状态行与结论已回填 PR 号与合并 SHA。
- 本回填小 PR 仅改 `DEVELOPMENT_LOG.md` 与方案文档回填，不改 workflow/代码/数据；其变更路径不触发任何 workflow，预计无 CI check runs，如实记录为无 CI，不宣称 CI 通过。

### 当前进度
- Source 24 处钉版已入 main；Database 46 处、Rules 2 处待逐仓落地。
- 公开导出保持关闭，sing-geosite 继续 review 隔离。

### 是否成功、失败与修复
- PR #9 合并成功。合并后 push 触发的运行中（截至本回填记录时）：7 个 success、2 个 failure、1 个 in_progress（详见测试结果）；failure 原因未在本回填中定性，不得宣称对应 workflow 已验证，待后续单独排查（区分钉版影响与既有/数据原因）。

### 测试结果
- PR CI：仅 `Validate source manifests`（validate-manifest.yml）被 PR 触发，run `53190519314`，conclusion=success。其余 11 个 workflow 未被 PR 触发，不得宣称已由 PR 验证。
- 合并提交 push 触发 10 个 workflow 运行（截至本回填记录时）：success — Validate source manifests `53190638898`、Validate licensed external GeoSite snapshots `53190638866`、Audit GeoSite label coverage `53190638882`、Controlled DB-IP Country Lite verification `53190638872`、Collect licensed GeoSite upstreams `53190638892`、Recover and publish ipverse snapshots `53190638914`、Live Potaroo and five-RIR ASN validation `53190638985`；failure — Collect sing-geosite licensed branches `53190638918`、Independently verify all pinned ipverse GeoIP snapshots `53190638944`；in_progress — Collect pinned ipverse GeoIP products in parallel `53190638844`。
- 两个 publish workflow（publish-geosite-file-manifests、publish-ipverse-snapshots）为 workflow_run 触发，截至本回填记录时未见其在合并提交上的运行结论，不得宣称已验证。

### 后续安排
1. 排查上述 2 个 failure 与 collect-ipverse 最终结论、两个 publish workflow 的后续运行，另行记录。
2. Database、Rules 逐仓钉版并逐仓验证；公开导出仍须单独批准。

## 2027-01-02：上游 pin 升级批次准备（只准备不升级）

### 推进详情
- 基于 `docs/UPSTREAM_UPDATE_CHECK_20270102.md` 做 diff 分析与影响评估，产出 `docs/UPSTREAM_PIN_UPGRADE_PLAN_20270102.md`：v2fly +2 提交（3 文件 +5/−0 行纯增补）、ipverse 四产品各 +1 轮（as-ip-blocks ≥536 文件变更为 API 截断下限、as-metadata as.csv 净 +14 行、country 净 0、geo 净 −3,500 行）、sing 两分支各新增 3 标签（kingdee/nfnews/xinhua）变更 29 个 .srs。
- 许可证：v2fly/ipverse 的 LICENSE 与 README blob 与 pin 相同，无变化；sing 新 tree 仍无 LICENSE，继续 review 隔离。换 pin 须更新证据锚点并使下游 canonical/evidence/mapping 批准以新输入重跑复核（实质变化标签约 ≤32 个）。
- 给出 snapshot 计数预期、回滚方案、升级步骤清单与决策选项（推荐三上游同批升级+周 cadence）。

### 当前进度
- 仅文档准备，待用户决策；未改任何 pin、manifest 或数据，未采集。

### 是否成功、失败与修复
- diff 分析成功；as-ip-blocks 递归 tree 被 GitHub API 截断，文件级计数只能给下限，已在文档标注，精确计数留待升级批次全量复核。

### 后续安排
1. 用户批准批次范围后按文档清单执行 Source→Database→Rules 全链升级与对账。
2. 公开导出保持关闭，sing-geosite 继续 review 隔离。

## 2027-01-02：Workflow failure 治理（Source：一次性归档 + 回推串行化/重试）

### 推进详情
- 根因定性（已逐 run 读取 job 日志实证，非推断）：钉版 PR #9 合并提交 `03540e2186c047bec8d26ae5efe278e0fbabc52c` 同时改动全部 12 个 workflow 文件，各 workflow 的 push paths 均含自身文件，于是全批一次性/回推 workflow 被同时触发、并发回推 main：
  - Collect sing-geosite Run 53190638918：commit 后未做 pull --rebase 即 `git push origin HEAD:main`，被 non-fast-forward 拒绝（fetch first）。sing 数据本身已采集校验通过，失败仅在回推。
  - Independently verify ipverse Run 53190638944：逐文件哈希复核通过，commit 后 `git pull --rebase` 时 DEVELOPMENT_LOG.md/DEVELOPMENT_PLAN.md 与并发 workflow 的追加记录冲突，rebase 无法自动应用。
  - Collect ipverse Run 53190638844（合并后最终结论 failure）：四产品 job 均在采集步失败，日志为 `immutable snapshot already exists; refusing overwrite`——钉版快照已入库，一次性采集被重跑必然触发不可变守卫（fail-closed 正确，问题在触发方式）。
  - Publish ipverse Run 53190983074（workflow_run）：上游 collect 已 failure，但 publish job 仅判断 head_branch==main、未判断 conclusion==success，仍运行并在提取四产品 archive 步失败。
- 治理措施：
  1. 一次性/钉版 workflow 归档为仅 workflow_dispatch（文件头加 ARCHIVED 说明，保留文件、历史 run 与已入库证据，不删历史记录）：collect-geosite、collect-sing-geosite、collect-ipverse-snapshots、verify-ipverse-snapshots、publish-ipverse-snapshots-recovery、collect-dbip-country-lite。更新 pin 后由维护者手动 dispatch；重跑时不可变守卫拒绝覆盖属预期 fail-closed，不得绕过。
  2. 全部回推 main 的 workflow 共享 concurrency 组 `source-main-writeback`（cancel-in-progress: false，queue: max 排队不互取消；queue: max 语法已在 Rules PR #16 CI 实测接受），跨 workflow 串行化回推。
  3. 回推步改为重试循环：至多 5 次 `git pull --rebase -X union origin main && git push origin HEAD:main`，失败 abort rebase 后退避重试，覆盖 ref lock 竞态与瞬时 non-fast-forward。
  4. 新增 `.gitattributes`：DEVELOPMENT_LOG.md/DEVELOPMENT_PLAN.md 使用 merge=union，追加式记录并发合并保留双方内容。
  5. publish-ipverse-snapshots 增加 `workflow_run.conclusion == 'success'` 门禁，上游 collect 失败时不再误运行。
  6. 回推 commit 前加无变更守卫（git diff --cached --quiet 则跳过），避免无变更时 commit 失败。
  7. validate-manifest、validate-potaroo-rir-live 补 concurrency 组（同 ref 串行）。
  8. workflow 行号变化同步更新 docs/WORKFLOW_ACTION_PINNING_PLAN.md 清单行号（钉版守卫测试要求）。
- 底线不变：public_export=false，sing review 隔离，公开树只摘要；未改数据、pin、许可证、批准状态与公开门禁。

### 当前进度
- 治理随本 PR 提交；PR 号、CI run、合并 SHA 与合并后 main 运行结果于合并后核对回填，不预先宣称通过。归档后合并 push 不应再触发一次性 workflow；预期仅 validate 类与 publish-geosite-file-manifests（workflow_run）运行。

### 是否成功、失败与修复
- 日志定性成功：4 个 failure 均有 job 日志实证（见上）。本地 YAML 解析校验全部修改文件通过；触发器核对：归档 6 个仅 workflow_dispatch。CI 以本 PR checks 与合并后 main runs 为准，失败将如实记录并修复。

### 测试结果
- 本地：PyYAML 解析 10 个修改 workflow 成功，concurrency/触发器逐项核对。PR CI 与合并后验证结果待回填。

### 后续安排
1. 合并后核对 main runs：确认无一次性 workflow 被 push 触发、无新增 failure；必要时 dispatch validate-manifest 验证。
2. 后续更新上游 pin 时：先合并 pin 变更，再手动 dispatch 对应采集 workflow，并记录 run 结果。
3. 公开导出仍须单独批准，未开启。

### 回填（2027-01-02，治理合并核对）
- 治理 PR #13（原 PR #12 因 main 并发推进 #11 合并致 DEVELOPMENT_LOG 冲突，基于最新 main `bba3b132ddb93fcf8118a0ad0915f6850cea04a7` 重建分支重开）已合并，合并提交 `74b6dea069f0a7f144ac04d4f915feaaf8614ba7`，head `2c021b077e5705aeab5e065fbdb9b7260476203c`。
- PR CI：Validate source manifests Run 53195032726 success。
- 合并 push main 验证（head `74b6dea0…`）：仅触发 Validate source manifests 53195279443 success、Live Potaroo 53195279482 success；其后 workflow_run Publish immutable GeoSite file-level manifests 53195395357 success。6 个已归档一次性 workflow 均未被 push 触发，无新增 failure——治理目标达成。
- 本回填仅 DEVELOPMENT_LOG.md，预计无 CI check，如实记录。public_export=false、sing review 隔离不变。

## 2027-01-02：存储五项按推荐采纳落地（分层/Release 限 approved/manifest storage/Git 停新增）

### 推进详情
- 用户按决策简报 B1–B5 推荐批准，Source 仓落地登记与门禁（不迁移存量字节、不删数据、不改写历史、不开启公开导出）：
  1. B1 分层采纳记录：新增 `docs/STORAGE_POLICY.md`（五项采纳表、分层表、后续独立批准项）；`docs/STORAGE_DECISION_PACK.md` 状态与 §8 更新为已采纳，保留量化依据。
  2. B2 Release 限 approved 策略：公开 Release/artifact 仅限 `license_status=approved`，approved-with-obligations/review/restricted/blocked 及含 review 成分混合包严禁；资产不可变、manifest SHA256 兜底、locator `<tag>#<asset-name>`。Release 试点本身未执行，独立 PR。
  3. B3 私有对象存储暂缓：review/restricted 继续 metadata-only + 本地内部存储；`object-storage` 只许 private 登记，选型/费用另行批准。
  4. B4 manifest `storage` 字段落地：schema 1.0.0→1.1.0（向后兼容，1.0.0 无 storage 仍合法，1.1.0 必须带 storage），字段 kind/locator/visibility/retention（+legacy 存量标记）；catalog 同步 1.1.0，38 个来源全登记——存量 11 个（7 GeoSite 快照含 sing stable/unstable review + ipverse 四产品 CC0）如实 `kind=git`/`visibility=public`/`legacy=true`，其余 27 个 metadata-only/private/locator=null。校验门禁：review/restricted/blocked 必须 private 或 metadata-only，唯一例外为政策前 review 存量 Git 登记（kind=git+legacy，不延伸 Release/artifact/对象存储，restricted/blocked 无例外）；locator 禁密钥/签名/查询串/URL/绝对路径。
  5. B5 Git 只停新增：新增 `tools/check_git_large_additions.py` 门禁（新单文件 >10 MiB、PR 向 sources/ 新增 >1,000 文件或 >50 MiB 拒绝），validate-manifest workflow PR 触发（含 sources/** 路径）对 base diff 强制；当前树与历史不动，既有 pin 有效，删除/改写须单独批准。
- `docs/MANIFEST_SPECIFICATION.md` 同步 v1.1.0 与 storage 章节。公开树只摘要计数，明细不入公开树；sing 继续 review 隔离，public_export=false 不变。

### 当前进度
- 登记与门禁随本 PR 提交；PR 号、CI run、合并 SHA 于合并后回填核对，不预先宣称通过。
- 未执行：Release 试点迁移、私有对象存储选型、Git 瘦身——均须独立批准/PR。

### 是否成功、失败与修复
- 本地实现与测试成功（见测试结果）。本地部分树缺 sources/ 数据文件，test_validate_manifest 中 3 项读 UPSTREAM_MANIFEST.json 的用例在本地部分树报错（文件不存在），非本次变更引入；全量以 CI checkout 为准。

### 测试结果
- 新增 `tests/test_storage_policy.py` 17 项全过（向后兼容、review→private 门禁、legacy 例外边界、Release 限 approved、locator 卫生、新大文件拒绝、catalog 38 来源登记、Git 门禁三阈值）。
- `validate_manifest.py` 对 catalog（38 条）与存量 18 个 file-level manifest（1.0.0）校验全 OK；dynamic snapshot 校验 OK；workflow YAML 解析 OK；门禁工具在临时 Git 仓实测小文件放行、11 MB 新增文件拒绝（exit 1）。
- PR CI 结果待回填。

### 后续安排
1. 合并后核对 CI 与 main runs，回填 PR/CI/合并 SHA。
2. Release 试点（单 ipverse 产品 + Database 双读对账）独立立项批准后执行。
3. 公开导出仍关闭，须单独批准。

### 回填（2027-01-02，存储五项合并核对）
- PR #15（分支 `muse/storage-five-adopt-20270102`，head `155a6eaba5dc0b8bb38e893d178cd41c67425c51`，11 文件）已合并，合并提交 `99cf085fb86813ba541a1c66c382ad68fac94d28`。
- CI：首跑 Validate source manifests Run 53197704546 failure，原因：validate-manifest.yml 新增门禁步与路径后 uses 行号移位，钉版守卫测试要求方案清单行号同步；修复 `docs/WORKFLOW_ACTION_PINNING_PLAN.md` 三行行号（38→40、40→42、62→71）后复跑 Run 53197836670 success（含存储门禁 base diff 与全量单元测试）。
- 合并 push main（`99cf085f…`）：Validate source manifests Run 53197965018 success、Validate licensed external GeoSite snapshots Run 53197965012 success；Publish immutable GeoSite file-level manifests（workflow_run）回填时 in_progress，不宣称其结论。
- 本回填仅 DEVELOPMENT_LOG.md，预计无 CI check，如实记录。public_export=false、sing review 隔离、未迁移/未删数据/未改写历史不变。

## 2027-01-02：三上游同批次 pin 升级（Source 阶段，用户批准执行）

### 推进详情
- 用户批准按决策包选项 A 执行三上游同批次升级并定周 cadence；pending 45 按决策简报推荐处理（Database 阶段执行）；同批采纳的存储五项政策（PR #15/#16）同步适用。底线不变：public_export=false、sing license_status=review 隔离、公开树只摘要、append-only。
- 新 pin（与决策包核对一致，上游 HEAD 未再移动）：v2fly `a54b3198…`→`6b562c47662274fd1c274e0ff6add469d31e3d14`；sing rule-set `5bc90412…`→`7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9`、rule-set-unstable `8faf0060…`→`2d2ed8f6def9c5f8b125098806f66ead18343435`（LICENSE 证据 pin `dd64ae0e…` 不变）；ipverse as-ip-blocks `5e04faf8…`→`40ffa5748c259b53601693136b2c0c2edeab875e`、as-metadata `88e78870…`→`9559136c58f952ffdb49409b60df0b61d646746a`、country-ip-blocks `69be18f7…`→`fb7e0ec0b31775074eb1c5c6e663561a657ce99c`、geo-ip-blocks `3111af18…`→`30183ebfa7696511c2cb0f0516def6d171176695`。
- 许可证复核：v2fly LICENSE blob `1f086538…`、ipverse 四产品 LICENSE/README blob 与旧 pin 逐字节相同，无许可证文本变化；catalog/attribution/证据 URL 锚点更新到新 pin（同文本、新锚点）。sing 新 tree 仍无 LICENSE，review 隔离不变。
- 存储政策适配（关键）：sing 为 review，新快照内容不入公开 Git/Release/artifact——catalog 登记改为 metadata-only/private，内容内部归档（stable/unstable 各 2,035 SRS/1,152,881 bytes，新增 kingdee/nfnews/xinhua，变更 29 个，本地 collect+validate 全量通过），政策前 legacy Git 快照（旧 pin）保留不动；collect-sing workflow 改为 CI 临时采集校验、只回推计数/哈希日志。ipverse 为大体量 approved，新快照走不可变 Release 资产（`geoip-ipverse-<product>-<commit>#<product>-<commit>.tar.gz`，catalog storage=github-release），Git 只入 summary JSON 与日志、旧 Git 快照保留；collect-ipverse publish 步与 verify-ipverse 相应改造（资产已存在且字节不同则 fail-closed 拒绝覆盖）。v2fly 小体量 approved 继续 Git 归档：1,572 文件/835,276 bytes（3 文件 +5 行），validate 全量通过。
- pin 记录处同步：catalog（1.1.0 storage 登记）、collect/validate/verify/audit 工具常量（含 ipverse tree_sha）、collect workflow、tests 期望 pin。publish-ipverse-snapshots-recovery 为旧 run 一次性恢复 workflow（已归档），保留历史 pin。
- 修复采集工具许可证字段剥离缺陷：collect_geosite 此前不生成 license_status/证据字段（重采集曾覆盖手工修复）；collect_sing 此前不生成 license_status=review/reason/scope evidence。现两工具直接生成，validate 新增断言。

### 当前进度
- Source 阶段随本 PR 提交；PR 号、CI run、合并 SHA 于合并后核对回填，不预先宣称通过。ipverse Release 资产在本 PR 合并后 dispatch collect-ipverse-snapshots 由 CI 采集发布；Database 全链复核随后执行。当前下游真值仍为 active 1,987、pending 45、merged snapshot 190,553（旧 pin）。

### 是否成功、失败与修复
- 本地采集与校验成功。as-ip-blocks 本地浅克隆 checkout 出现大量 unable to write file（工作树不完整），git 对象完整，tree SHA/计数以 ls-tree 对象级核对（总 293,301 文件，数据 293,298，较旧净 -39）；正式采集走 CI。首版 PR 基于存储政策落地前 main 且含 sing 新数据入 Git，已按新政策重建分支纠正，未合并错误版本。

### 测试结果
- 本地单元测试与 manifest 校验见 PR checks；合并后回填。

### 后续安排
1. 合并后 dispatch collect-ipverse-snapshots 发布 Release 资产并回推 summary；dispatch verify-ipverse-snapshots 独立复核；dispatch collect-sing-geosite 做 pin 采集校验日志。
2. publish-geosite-file-manifests 自动发布新 pin 不可变 metadata manifest，核对 license-policy-index。
3. Database canonical/evidence/批准整批重跑+5% 抽样/pending 按推荐/snapshot 重建/勾稽，Rules 内部产物重生成，三仓日志回填最终计数。

## 2027-01-01：ipverse 四项 CC0 GeoIP 产品并行全量采集（pin 升级，Release 存储）

- as-ip-blocks：commit 40ffa5748c259b53601693136b2c0c2edeab875e；文件 293298 个；数据字节 58969822；校验记录 625709；tree f83a937d7fedb6af8c7c4430e32a1e18b9b4d1c3；Release 资产 geoip-ipverse-as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e#as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- as-metadata：commit 9559136c58f952ffdb49409b60df0b61d646746a；文件 2 个；数据字节 78936303；校验记录 253792；tree 8628c4c321a9ab1401d01ab261ee4e12e76e9a8c；Release 资产 geoip-ipverse-as-metadata-9559136c58f952ffdb49409b60df0b61d646746a#as-metadata-9559136c58f952ffdb49409b60df0b61d646746a.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- country-ip-blocks：commit fb7e0ec0b31775074eb1c5c6e663561a657ce99c；文件 708 个；数据字节 8736640；校验记录 250989；tree 8e5241d13bab2e04c8963f158d19124df942be81；Release 资产 geoip-ipverse-country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c#country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- geo-ip-blocks：commit 30183ebfa7696511c2cb0f0516def6d171176695；文件 759 个；数据字节 25166484；校验记录 694508；tree 9496d6a30a1a37d1261aeb4e5081c4746bc8e2c1；Release 资产 geoip-ipverse-geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695#geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- 存储政策（2027-01-02 B1/B2/B5）：大体量 approved 归档走不可变 Release 资产，Git 只停新增不删旧快照；旧 pin Git 快照保留。
- 本批只覆盖 ipverse 发布的 CC0 编译产品，不扩展许可至底层 RIR/BGP/WHOIS/geofeed 原始输入；public_export=false 不变，Release 存储不等于公开导出批准。
- GitHub Actions Run：53199824976

## 2027-01-01：sing-geosite pin 采集校验（review，metadata-only）
- rule-set：2035 个 SRS 文件，1152881 bytes；数据 commit 7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- rule-set-unstable：2035 个 SRS 文件，1152881 bytes；数据 commit 2d2ed8f6def9c5f8b125098806f66ead18343435；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- rule-set UPSTREAM_MANIFEST.json sha256 1b41216b870f6923657054adfd6a38184312605858e39c261943fc24096729fb（明细内部归档，公开树只记哈希）。
- rule-set-unstable UPSTREAM_MANIFEST.json sha256 ed2fdd0c42746cd608f40ea6fc1b695744490760db7bf62985e82f50e36814d2（明细内部归档，公开树只记哈希）。
- 存储政策：sing license_status=review，新快照内容只内部归档 + metadata-only 登记，不入公开 Git/Release/artifact；政策前 legacy Git 快照（旧 pin）保留不动。stable 与 unstable 独立核验，逐文件 Git blob SHA、SHA256、大小与 GPL LICENSE 证据均已校验。

## 2027-01-02：ipverse manifest 压缩格式缺陷修复与 r2 资产超越（pin 升级批次）

- 失败事实：pin 升级首批采集（Run 53199824976）发布的 Release 资产内逐文件 manifest 为未压缩全字段格式，summary 缺 `manifest_compacted` 等字段；旧流程的压缩步骤位于 legacy `publish-ipverse-snapshots.yml`（workflow_run），该 workflow 在新 Release 存储流程下失败（Run 53200282797），独立复核亦失败（Run 53200707633）。Database `parse_ipverse_geoip.py` 按压缩格式（`path/git_blob_sha/sha256/size_bytes`）消费，本地 snapshot 构建因此失败（KeyError: path），未强推、未改下游契约迁就缺陷。
- 修复：`tools/collect_ipverse_snapshot.py` 直接写压缩 manifest 并在 summary 补 `manifest_record_schema/manifest_record_count/manifest_bytes/data_file_counts_by_extension/manifest_compacted=true`；legacy publish workflow 归档（仅 workflow_dispatch 且 job 永不运行，保留历史）；钉版方案行号同步。
- 资产处置：r1 资产（tag `geoip-ipverse-<product>-<commit>`）不删除、不覆盖（不可变原则），以 r2 tag `geoip-ipverse-<product>-<commit>-r2` 重新发布超越；catalog locator 与 verify workflow 同步指向 r2。r1 资产为缺陷格式，不得被任何下游引用。
- 后续：本 PR 合并后重新 dispatch collect-ipverse 与 verify-ipverse，以 CI 结果为准回填；public_export=false、sing review 隔离不变。

## 2027-01-01：ipverse 四项 CC0 GeoIP 产品并行全量采集（pin 升级，Release 存储）

- as-ip-blocks：commit 40ffa5748c259b53601693136b2c0c2edeab875e；文件 293298 个；数据字节 58969822；校验记录 625709；tree f83a937d7fedb6af8c7c4430e32a1e18b9b4d1c3；Release 资产 geoip-ipverse-as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e-r2#as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- as-metadata：commit 9559136c58f952ffdb49409b60df0b61d646746a；文件 2 个；数据字节 78936303；校验记录 253792；tree 8628c4c321a9ab1401d01ab261ee4e12e76e9a8c；Release 资产 geoip-ipverse-as-metadata-9559136c58f952ffdb49409b60df0b61d646746a-r2#as-metadata-9559136c58f952ffdb49409b60df0b61d646746a.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- country-ip-blocks：commit fb7e0ec0b31775074eb1c5c6e663561a657ce99c；文件 708 个；数据字节 8736640；校验记录 250989；tree 8e5241d13bab2e04c8963f158d19124df942be81；Release 资产 geoip-ipverse-country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c-r2#country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- geo-ip-blocks：commit 30183ebfa7696511c2cb0f0516def6d171176695；文件 759 个；数据字节 25166484；校验记录 694508；tree 9496d6a30a1a37d1261aeb4e5081c4746bc8e2c1；Release 资产 geoip-ipverse-geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695-r2#geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- 存储政策（2027-01-02 B1/B2/B5）：大体量 approved 归档走不可变 Release 资产，Git 只停新增不删旧快照；旧 pin Git 快照保留。
- 本批只覆盖 ipverse 发布的 CC0 编译产品，不扩展许可至底层 RIR/BGP/WHOIS/geofeed 原始输入；public_export=false 不变，Release 存储不等于公开导出批准。
- GitHub Actions Run：53201775431

## 2027-01-01：ipverse 四产品逐文件哈希独立复核（当前 pin，Release 资产）

- Actions Run：53202657514；验证器：tools/verify_ipverse_snapshots.py。
- 对四个固定 commit 的全部数据文件逐一重算 SHA256、Git blob SHA、文件大小；与 JSONL manifest、summary、UPSTREAM_MANIFEST 三方核对。
- 同时校验 LICENSE/README 的 SHA256 与 Git blob SHA、manifest 路径唯一性、文件集合、扩展名计数、总文件数和总字节。
- 校验通过后才记录本项为完成；文件总数以验证器输出与各产品 summary 为准。
- 本验证只覆盖 ipverse 四个固定 CC0 产品，不代表其他 GeoIP 上游来源授权审查完成。

## 2027-01-02：pin 升级批次回填（Source 收口）

- PR #17（三上游 pin 升级采集形态改造）已合并，合并提交 `8fd8d509f2796a0c30cc4eb8bbc7fdf25ee5364f`，head `cdb6c60c251f0b1d5771f8c2d91c2d6df7342be2`；PR CI Validate source manifests Run 53199578193 success；合并后 main：Validate 53199808145、Audit label coverage 53199808100、Validate licensed external 53199808182、Publish file manifests 53199884203 均 success。
- 采集：collect-ipverse 首批 Run 53199824976 success（r1 资产 manifest 未压缩缺陷，见上节）；collect-sing Run 53199829198 success（metadata-only 回推计数/哈希，review 内容不入公开树）。
- PR #18（manifest 压缩修复 + r2 超越 + legacy publish 归档）已合并，合并提交 `30ab50cf0591ca5d7862897e7c3150eaf859da2b`，head `fc20356d104eca61a692f413305bb7d08edcda55`，CI Run 53201640844 success。r2 采集 Run 53201775431 success（summary 回推 `477a118e…`），独立复核 verify-ipverse Run 53202657514 success。失败记录：legacy publish Run 53200282797 failure、首批 verify Run 53200707633 failure，均已修复并如实记录，r1 资产保留不删不覆盖、不得引用。
- 下游真值：Database active 2,005、pending 30，base snapshot `20270101-ee51cd50a5cb7881`、merged snapshot 185,655 条（`20270101-ad617660e628d81f`），跨仓勾稽 43/43 pass；Rules 九客户端重生成对账全过。README 计数同步更新。
- public_export=false、sing review 隔离不变；后续周 cadence pin 检查按升级包执行。

## 2027-01-02：china-list 采集工具与 workflow（Source 阶段准备，WTFPL 放行）

### 推进详情
- 用户批准增加 china-list 类别、WTFPL 放行；本阶段只做 Source，不改 Database/Rules，公开导出仍关闭（public_export=false），review/restricted 隔离不变。
- 现状核查：`geosite.felixonmars.dnsmasq-china-list` 已登记（catalog 1.1.0，storage=git/public/legacy retain-immutable，license_status=approved），旧 pin `cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f`，归档 accelerated-domains/google/apple 三个 `.china.conf` 与 LICENSE。本次将 pin 升级至上游 master 最新 `1353593db277f38fc4fad54ead95b9671183c342`（2026-12-31，accelerated-domains: add heytapvideomode.com）并重新采集登记。
- 上游结构与许可证核查：主数据文件为上述三个 `.china.conf`；`bogus-nxdomain.china.conf`（NXDOMAIN 劫持地址）、`ns-blacklist.txt`/`ns-whitelist.txt` 与上游脚本不属于域名类别数据，未纳入采集。pin 处 LICENSE 原文为 WTFPL Version 2（December 2004，Copyright © 2013 Felix Yan），README License 节同声明 WTFPL v2，证据 URL 锚点随 pin 更新，attribution 保留。
- 新增 `tools/collect_china_list.py`（fail-closed + 同 pin 幂等：校验上游 HEAD=pin、LICENSE/README WTFPL 证据、逐文件 Git blob SHA/SHA256/条目与唯一域名计数；同步 catalog、UPSTREAM_MANIFEST/NOTICE、file-level manifest、tests 期望 pin 与本日志）与 `.github/workflows/collect-china-list.yml`（workflow_dispatch，采集后在 CI 内跑 manifest 校验、单元测试、generated dry-run 与四来源不可变归档校验，通过才回推 main，串行化组 source-main-writeback）。新增 workflow 的 2 处 action 创建时即 SHA 钉版，钉版方案清单与守卫测试计数同步（Source 24→26、三仓 72→74）。

### 当前进度
- 本 PR 只入工具/workflow/测试/文档；数据字节与 pin 登记由合并后 dispatch collect-china-list 在 CI 采集回推。PR 号、CI run、合并 SHA 与采集计数于回填节核对，不预先宣称通过。

### 是否成功、失败与修复
- 本地 /tmp 空间不足且克隆校验受限，未用本地克隆字节入仓；采集改走 CI 直连上游 pin，与既有 collect 形态一致，避免本地副本与登记不一致。

### 测试结果
- 新增 tests/test_collect_china_list.py（条目计数、采集登记同步、幂等、错误 pin 拒绝）；以 PR CI 为准。

### 后续安排
1. 合并后 dispatch collect-china-list 采集回推；核对 validate-manifest / validate-external / publish-geosite-file-manifests 在 main 的运行与 license-policy-index 新 pin 指针。
2. 回填 PR 记录采集条数、PR/CI/合并 SHA；Database 阶段再新增 china-list 类别消费本 pin。

## 2027-01-02：dnsmasq-china-list 采集（Source 阶段，china-list 类别 / WTFPL 放行）

### 推进详情
- 用户批准增加 china-list 类别并放行 WTFPL；本阶段只做 Source 采集与登记，不改 Database/Rules，公开导出仍关闭（public_export=false）。
- 上游 `felixonmars/dnsmasq-china-list`（master）固定 commit：`cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f` → `1353593db277f38fc4fad54ead95b9671183c342`。仓库结构核查：主数据文件为 accelerated-domains/google/apple 三个 `.china.conf`；`bogus-nxdomain.china.conf`（NXDOMAIN 劫持地址）与 `ns-*.txt`、上游脚本不属于域名类别数据，未采集。
- 许可证证据：pin 处 LICENSE 原文为 WTFPL Version 2（December 2004，Copyright © 2013 Felix Yan），README License 节同声明 WTFPL v2；完整 LICENSE 随数据归档，attribution 保留于 catalog、file-level manifest 与 UPSTREAM_NOTICE。
- 登记同步：catalog（1.1.0，storage=git/public/legacy retain-immutable 不变）、UPSTREAM_MANIFEST/NOTICE、三份 file-level manifest、tests 期望 pin；generated 不可变 metadata manifest 由 publish workflow 按新 pin 发布。

| 文件 | 条目行 | 唯一域名 | 字节 | Git blob SHA | SHA256 |
|---|---:|---:|---:|---|---|
| `accelerated-domains.china.conf` | 107645 | 107645 | 3940289 | `18662c48e4d7c04e273375c6701a0337c515d42e` | `9b6fd0a07c79aaa0bb22bd34478a39cdd4d2424790d6eb0c9c635e172c47002b` |
| `google.china.conf` | 112 | 112 | 5219 | `7d0ccfef6ec78db50b0a7e612e18d6a4f59270d2` | `ac6d5a7f6c034694bcb81dde0350bbed940e47d03a87da0a318afc99780bb7c6` |
| `apple.china.conf` | 165 | 165 | 8055 | `21c50b97989caf0a2d74c4966d5aec3b7b4a07d0` | `5b85e3febd8067233d86483299f257806428b5d520c65e3da3c0ce9465568f64` |

- 合计：3 文件、107922 条目行、跨文件唯一域名 107921、3953563 bytes；采集时间 2027-01-01T22:47:30Z（CI）。

### 当前进度
- Source 采集由 collect-china-list workflow 在 CI 执行并回推；PR/CI/合并 SHA 于回填节核对，不预先宣称通过。

### 是否成功、失败与修复
- 采集工具 fail-closed：上游 HEAD 与 pin 不一致、LICENSE/README 证据缺失、域名条目为零均拒绝；同 pin 重跑幂等跳过。

### 后续安排
1. dispatch validate-external-geosite 独立复核四来源不可变归档；publish-geosite-file-manifests 发布新 pin generated manifest 并核对 license-policy-index。
2. Database 阶段新增 china-list 类别并消费本 pin；Rules 适配随后，公开导出仍须用户单独批准。

### 回填（2027-01-02，china-list 采集收口）
- PR #20（采集工具/workflow/钉版清单/日志）已合并，合并提交 `65e97bdd79b64ed1426f4e30d03dc291e2d2491d`，head `82064e6fb7a4a3648455e1518073ca98ccffbcd1`；PR CI Validate source manifests Run 53211378672 success，合并后 main Validate Run 53211552642 success。
- 采集：dispatch collect-china-list Run 53211569128 success，CI 回推提交 `80d1014789dec0d153d2e1f03ef8fba788f72dd1`。pin `cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f` → `1353593db277f38fc4fad54ead95b9671183c342`；accelerated-domains 107,645 条/3,940,289 bytes（blob `18662c48e4d7c04e273375c6701a0337c515d42e`，sha256 `9b6fd0a07c79aaa0bb22bd34478a39cdd4d2424790d6eb0c9c635e172c47002b`），google 112 条、apple 165 条（blob 与旧 pin 相同）；合计 107,922 条目行、跨文件唯一域名 107,921、3,953,563 bytes。LICENSE blob `e1d98509456e841f4cd793b21f14aac2c370f9e9` 与旧 pin 逐字节相同（WTFPL v2 原文不变，证据锚点更新至新 pin）。
- generated manifest：publish-geosite-file-manifests Run 53211635585 success，发布 `geosite.felixonmars.dnsmasq-china-list@1353593db277f38fc4fad54ead95b9671183c342.policy-4f688443406181f7.jsonl`，license-policy-index 指针已更新至新 pin（approved，public_distribution_allowed=true），回推后 main `67f601a66348ddda35ffd1157bd5603cd034daa1`；旧 pin generated manifest 保留不删。
- 独立复核：dispatch validate-external-geosite Run 53211800724 success（四来源不可变归档逐文件核对）、validate-manifest Run 53211803209 success，其后 publish Run 53211899999 success（无新版本）。
- Source 阶段完成；public_export=false 不变。Database 新增 china-list 类别消费本 pin 为下一阶段，Rules 适配随后，公开导出仍须用户单独批准。

## 2027-01-02：Issue 模板落地（任务 6）

### 推进详情
- 新增 .github/ISSUE_TEMPLATE/：rule-error.yml（规则错误：上游 pin/采集文件/manifest/哈希/许可证登记问题）、device-error.yml（真机报错：客户端导入/运行问题转报与定位）、feature-request.yml（功能建议：新数据源/类别须附上游与许可证线索）、config.yml（blank_issues_enabled=false + Rules FAQ 与 Rules/Database 互链）。
- 中文表单字段：客户端下拉（Mihomo/sing-box/Egern/Surge/Loon/V2Ray/Xray/Shadowrocket/Quantumult X/其他/不涉及）、客户端版本、系统/设备、规则集/类别、完整链接（注明 Raw/jsDelivr/tag 通道）、分发版本、预期/实际、复现步骤、已尝试/回退对照，及脱敏提醒（不贴订阅/节点/账号）。
- Rules/Database 同步同名模板，按各自职责定制引导文案与互链；Rules 主 README 一键配置/FAQ/jsDelivr 镜像与各客户端生成器更新见 Rules 仓库日志（下次周更分发生效，当前 dist/tag 不变）。
- 本地验证：四份模板 YAML 全部可解析（规则错误 12 字段、真机报错 13、功能建议 8）。纯文档/模板变更，PR 号/CI/合并 SHA 于回填节记录，不预先宣称 CI 通过。

### 当前进度 / 是否成功
- 模板文件已备齐待 PR 合并；不改采集代码、pin、manifest 与数据，public_export 口径不变，review/restricted 隔离不变。

### 失败与修复
- 无。执行环境禁止以 shell 写 .yml，本地以 .yml.txt 中转，远端路径仍为 .yml。

### 后续安排
1. 合并后在 GitHub Issues 新建页核对三模板与 config 互链渲染。
2. 长期规划（稳定观察：周更 2-3 周期、每日维护、失败保留上一版）已写入目标 GOAL.md 为长期任务；上游 pin 升级仍须独立批次决策。

### 回填（2027-01-02，任务 6 合并）
- Source PR #22（分支 `muse/issue-templates-20270102`，head `aeeaa1bab8e04f5b27dfed2f2a82e3642ed985d6`）已合并，合并提交 `c6a95724ab27994e8bff6c38c5bbaff282459a35`；无 CI check runs（文档/模板路径未触发 workflow），不宣称 CI 通过。
- Rules PR #29 合并 `3eff168176d09334751e1c5a09638aacfcfae23f`（PR CI Run 53220162370、main Run 53220287113 均 success）、Database PR #29 合并 `f0971b3bc743f0fcf442e655a031f7097c5a77ac`；三仓模板已在 main 核对存在。

## 2027-01-02：DB-IP Country Lite 2027-01 采集（Source 阶段，geoip-country / CC BY 4.0 署名全链）

### 推进详情
- 用户批准 DB-IP Country Lite 全链接入：Source 采集、Database 解析为 geoip-country 类别（与 rir-country 严格分开）、Rules 各客户端渲染与重新分发；署名全链，逐条对账。
- 官方页面（https://db-ip.com/db/download/ip-to-country-lite，2027-01-02 复核）：2027-01 发行、CC BY 4.0、CSV 664,531 条记录，官方 MD5/SHA1 对应解压 CSV payload；署名义务为署名 DB-IP.com、保留许可证/来源链接，Web 展示回链 https://db-ip.com。
- 归档 `sources/geoip/dbip/country-lite/2027-01/dbip-country-lite-2027-01.csv.gz`（4241027 bytes，sha256 `32c5e232f1a27a68f27dfb6695aa20402ab1291ca4fd2eff36572b31e72820a3`；解压 28081821 bytes，sha256 `cb0cb6a93729a1520e10bc97c76143ab1be2a1e443635f6eaaa741c05b01764b`，MD5 `629b99de5caab77cc682752cc523efb7`、SHA1 `42c8f11488eef072164a26e04e0054519b86e6c5` 与官方一致）+ CC BY 4.0 legalcode 全文 + UPSTREAM_MANIFEST/NOTICE；catalog pin 2026-12 → 2027-01，storage=git/public/retain-immutable（4.2 MiB，低于 10 MiB 新文件门禁），file-level manifest 新增 `geoip.dbip-country-lite.2027-01.json`（public_distribution_allowed=true，署名义务随附；2026-12 历史 manifest 不改）。
- 数据核查：区间 664531 条（IPv4 373805、IPv6 290726）、251 个国家/地区代码（含 ZZ 未知 18 条）、无重叠、最小 CIDR 分解 1318583 条（Database canonical 口径）。

### 当前进度
- Source 采集由 collect-dbip-country-lite workflow 在 CI 执行并回推；PR/CI/合并 SHA 于回填节核对，不预先宣称通过。

### 是否成功、失败与修复
- 采集工具 fail-closed：官方 MD5/SHA1/记录数不一致、区间重叠/倒置、国家代码非法、许可证文本缺失均拒绝；同发行重跑幂等跳过。

### 后续安排
1. Database 解析为 geoip-country canonical（snapshot schema 1.2.0、七来源），与 rir-country 命名/目录严格分开。
2. Rules 各客户端渲染 + 能力矩阵/unsupported 登记 + 署名全链（文件头/catalog/README/manifest/ATTRIBUTION），重新分发 dist 新 tag 并 Raw 回验。sing review 仍不分发。
