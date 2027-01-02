# 开发规划

最后更新：2026-12-31

## 总目标

建立可审计、可复现、可增量更新的 GeoSite / GeoIP 上游原始数据档案，为 Database 提供固定版本输入。

## 阶段安排

### P0：上游与许可证审查（进行中）
- 建立 GeoSite、GeoIP 候选上游登记表。
- 核对仓库、默认分支、commit SHA、目录结构、文件格式和更新活跃度。
- 区分代码许可证、数据集许可证、第三方内容授权。
- 标记 approved / restricted / review / blocked。
- 对无法确认再分发权限的数据实施隔离。

### P1：采集规范与来源注册表
- [x] 实现动态输入快照 JSON Schema、source catalog 许可门禁和确定性 snapshot_id 校验器（metadata-only 阶段；Run 52943968414，29/29 tests）。
- 定义 source manifest、snapshot manifest 和统一元数据字段。
- 明确原始文件路径与来源映射规则。
- 设计增量检测、失败重试和快照保留策略。

### P2：采集器与完整性验证
- [x] 实现 RIR delegated ASN allocation 离线解析、范围匹配和 country provenance（Run 52948332537，71/71 tests；仅离线解析，不执行网络采集）。
- [x] 实现 Potaroo ASN HTML 离线解析器及结构化 metadata（Run 52948166099，62/62 tests；仅离线解析，不执行实时下载）。
- [x] 实现 BGPKIT Broker 保存响应 JSON 的离线解析器、per-collector RIB metadata 输出和错误门禁（Run 52945841761，51/51 tests；不执行网络请求）。
- [x] 实现本地 RIR delegated 文件 version/header 行解析器；校验 registry、serial、records、日期顺序及 UTCoffset 合法范围；Run 52945555928，41/41 tests。
- [x] 完成 Potaroo ASN 与五大 RIR ASN 真实数据关联验证（Run 52953219870 success；Potaroo 123,827 unique ASN；五大 RIR 118,112 ASN allocation records；matched 123,813 / not-found 14 / conflict 0；原始文件与逐 ASN 明细未保留；聚合报告见 `docs/POTAROO_RIR_LIVE_VALIDATION_2026-12-31.md`。许可证仍为 review / metadata-only，不代表允许公开分发）。
- 按固定 commit 或可解析版本采集。
- 计算 SHA256，记录文件大小、时间和来源。
- 校验标签数量、文件清单和异常变化。
- 采集失败时保留最后有效快照。

### P3：下游交接
- [x] 输出不可变的采集 manifest。
- [x] 为 Database 提供确定性输入版本。
- [x] 生成来源、许可证和采集质量报告。
- [x] Source 已发布 7 份 GeoSite file-level JSONL；Database 已消费其中 3 份并生成 5,636 条 metadata-only 标签索引。


## 验收标准

- 每个文件均可追溯到明确上游和固定版本。
- 同名异源文件不会覆盖。
- 许可证状态与采集状态分离。
- 失败不会破坏最后有效数据。
- manifest 可供下游重复构建。

## 暂不实施

P0 审查未完成前，不将未经审查的数据自动公开分发；不把上游仓库 LICENSE 直接推定为所有数据文件的许可。


## CI 质量审计（2026-12-31）
- [x] 审计最近 100 次 GitHub Actions runs：51 次历史失败均已逐项读取日志、按根因分类并登记至 `DEVELOPMENT_LOG.md`；相关修复由最终 Source CI 92/92 tests、GeoSite 5,636 / GeoIP 33 metadata dry-run 和 Live Potaroo/RIR 7/7 tests 验证。
- [x] 真实 Potaroo 与五大 RIR 关联工作流 Run `52953219870` success；普通 Source CI Run `52953219899` success。
- [ ] 非阻断 warning：评估 GitHub Actions Node runtime 与 `url.parse()` deprecation warning 的 action 依赖升级；不影响本轮功能验收。


## P2：DB-IP Country Lite 2026-12 完整性核验（2026-12-31）
- [x] 修复官方 MD5/SHA1 校验对象错误：对 gzip 解压后的 MMDB payload 执行官方 MD5/SHA1 比对。
- [x] GitHub Actions Run `52939845840` / Job `163903057267` 成功；gzip integrity passed，解压 MMDB 的 MD5/SHA1 均与官方值完全一致。
- [x] 记录 gzip SHA-256 `377db6bea7629904eace4bfc84291d1bf9008bc05c71a1b24af2ffa37b10c521`（4,166,653 bytes）及解压 MMDB SHA-256 `83d74f5ddede7aa8a842e4025318f5428e06db969593a9210b92c80b17c09c1d`（8,412,283 bytes）；临时二进制已删除，artifact 仅保存验证证据。
- [x] 修复 Step Summary 中 Shell 反引号命令替换问题，当前 workflow 使用 `printf` 输出反引号格式（修复提交 `8834b5e8caf288db5ea9a2b666388b86cee949a6`）。
- [x] Step Summary 反引号命令替换已修复为 printf（提交 8834b5e8caf288db5ea9a2b666388b86cee949a6）；通过仅监听 workflow 文件自身变更的 push 触发器执行复验，Run 52959641752 / Job 163969069116 success，logs 无 command not found。
- 说明：本次校验成功不改变 DB-IP CC BY 4.0 署名义务；公开分发仍关闭，须等全部输出格式接入 attribution。

## P0：Potaroo 与五大 RIR 数据许可审查（2026-12-31）
- [x] 完成六个来源官方数据说明、格式文档、公开访问方式与许可证据缺口的首轮专项审查；详见 `docs/POTAROO_RIR_DATA_LICENSE_AUDIT.md`。
- [x] 更新 source catalog 六项证据 URL 和 review notes；全部继续保持 `review` / `metadata-only`，未批准长期 retain 或 public distribution。
- [x] 已向 Potaroo 维护者及五个 RIR 分别发送首轮许可询证（2026-12-31）；发送回执和收件渠道见 `docs/LICENSE_INQUIRY_REGISTER.md`。RIPE NCC 已回执并创建工单 #1167775；其余五家尚未检索到回信。当前没有任何实质许可答复，六项仍保持 review / metadata-only。
- [ ] 按来源分别更新许可证结论；不得用 RIR format standard 或公开下载可用性代替再分发许可。
- [ ] 许可证证据批准前，禁止将这些来源的原始数据和逐 ASN 关联明细进入公开 Database / Rules。

- [x] 六个 source catalog 许可说明更新通过 CI：Run `52955444407` success，92/92 tests、GeoSite 5,636 / GeoIP 33 metadata dry-run 成功；六项仍为 review / metadata-only。
- [x] 建立逐源许可询证模板 `docs/POTAROO_RIR_PERMISSION_REQUEST_TEMPLATE.md`。
- [x] 首轮六封独立询证邮件发送成功；更新询证登记、审查文档和开发日志。邮件送达/收件方确认及书面许可答复仍待核验；六个 source 继续保持 review / metadata-only。


## P0：动态网络前缀 Feed 审查（2026-12-31）
- [x] 核对 Cloudflare、Google、Fastly、Telegram、Tor 官方文档与当前 feed 格式/语义，形成 `docs/LIVE_NETWORK_PREFIX_FEEDS_AUDIT.md`。
- [x] 将 Google goog.json / cloud.json 拆为独立 source entries，并保留原 composite descriptor 的依赖关系。
- [x] 将 Fastly Agent Relay geofeed 作为独立 source entry，避免与 CDN Public IP List 混淆。
- [x] 收紧 Cloudflare、Telegram、Tor、Fastly 的 source catalog 语义说明。
- [ ] 六类动态 feed 的具体批量下载、历史保留、衍生数据库和公开分发授权仍待确认；所有相关 source 继续 review / metadata-only。
- [ ] 后续逐源询证或寻找适用的明确官方再分发许可；不得以文档提供下载/API 即视为授权。


## 动态网络前缀 Feed 回归保护
- [x] 新增 `tests/test_validate_manifest.py` 回归用例，锁定 Google goog/cloud 独立 feed、Fastly CDN/Agent Relay 独立 feed、Cloudflare/Telegram/Tor 来源 URL，以及所有相关条目 review / metadata-only 的安全门禁。
- [x] 回归测试提交 `f9a2a5e4d8ed9e33d51ba94eb9f6a5b1c82ce889` 对应 CI Run `52957405734` success；93/93 tests、27-entry catalog、GeoSite 5,636 / GeoIP 33 metadata dry-run 全部通过。Artifact ID `18327081064`。

## P0：优先采用明确 CC0 的 GeoIP / ASN 替代源（2026-12-31）
- [x] 审查 ipverse 四个数据产品的固定 commit、tree SHA、README、LICENSE blob 和 CC0 许可声明；其中 geo-ip-blocks 以 repository-level CC0 记录，README 未重复许可说明。
- [x] 将 country-ip-blocks、geo-ip-blocks、as-ip-blocks、as-metadata 四个 CC0 编译数据产品登记到 source catalog，状态 approved；许可范围仅限 ipverse 发布产品。
- [x] 明确语义隔离：RIR countryCode 作为 rir_registered_country_code；BGP prefix 是路由公告，不是分配所有权；注册国家不等于流量实际地理位置。
- [x] 新增 docs/IPVERSE_CC0_DATASET_AUDIT.md 与 catalog 回归测试；Run 52960779349 / Job 163972822487 success，94/94 tests；catalog 31 entries，GeoSite 5,636 / GeoIP 33 metadata dry-run。
- [x] 已按固定 commit 采集 country-ip-blocks Andorra 单国家 JSON 与 as-ip-blocks AS1234 JSON 样本，生成 immutable file-level manifests 并计算 SHA256。
- [x] 新增 tools/validate_ipverse_prefixes.py 与 5 项 parser / manifest integrity tests；CI Run 52961193051 success，101/101 tests；后续 geo-ip-blocks license_scope 收紧后，旧测试曾在 Run 52961342702 失败，已修正测试预期；Run 52961361675 success，101/101 tests。
- [ ] 尚未下载四个产品的全量数据；下一步继续 as-metadata 小样本及 country/as 全量采集策略评估。
- [ ] ipverse/bot-ip-blocks 虽声明 CC0，但多供应商 feed 的逐服务条款未审查；不纳入本轮 catalog 放行或采集，待逐服务审查。
- [ ] 不直接采集/镜像 Potaroo、五大 RIR、RouteViews、RIPE RIS、WHOIS 或未审查 geofeed 原始文件；优先使用已发布 CC0 编译产品。

## P2：ipverse geo-ip-blocks / as-metadata 文件级试点（2026-12-31）
- [x] 核验 geo-ip-blocks 固定 commit 的完整 Git tree、国家 JSON 路径与字段结构；归档 Andorra `country/ad/ad.json`，生成 SHA256 和 file-level manifest。
- [x] 为 geo-ip-blocks 新增独立 `registration-country` parser，避免错误要求 `delegationStatus`；Run `52962795071` 已通过。
- [x] 固定 as-metadata commit 并核验 README、CC0、CSV/JSON 文件大小、字段结构；完整 CSV 读取扫描 126,882 行，0 重复 ASN、0 格式错误。
- [x] 新增 30 行真实 CSV 测试 fixture、CSV parser 和 metadata-only file manifest。
- [ ] 完整 as.csv 未成功写入仓库：6.3 MB GitHub contents / blob 写入返回 h2 protocol error；回读 404 确认未落盘。完整上游文件 SHA256 已验证并记录在 metadata-only manifest；后续仍需分块上传或本地 git push / CI 下载原文，成功回读文件后才可标记归档。
- [ ] as.json 72.7 MB 仍未读取，需采用流式下载/处理，禁止通过当前连接器一次性读入。
- [x] 完整 as.csv 上游 SHA256 已核实并写入 metadata-only manifest（`sha256_status=verified`），但完整原文仍未归档；Run `52963227412` 验证 manifest 与回归测试通过。
- [x] 新增代码、样本解析器、manifest 与测试经 GitHub Actions Run `52962795071` 验证成功：Job `163979506779`，107/107 tests；GeoSite 5,636 / GeoIP 33 metadata dry-run 通过，artifact `18328343050`。


## 本轮 CI 验收补记（2026-12-31）
- [x] Run `52962795071` / Job `163979506779` completed/success，head commit `1571746b408424031192f530d1d350267ad45b3e`。
- [x] 3 种前缀 JSON parser（country、registration-country、asn）与 as-metadata CSV fixture parser 全部通过；单元测试 107/107。
- [x] GeoSite metadata dry-run 5,636 条；GeoIP metadata dry-run 33 条；artifact `source-file-manifest-dry-run` ID `18328343050`，320,341 bytes，保留 30 天。
- [ ] 完整 as.csv 与 as.json 仍未归档；本轮成功仅覆盖 30 行 fixture，不得把全量数据采集标记完成。


## P0/P2：GeoSite 上游许可证直接采集（2026-12-31）
- [x] 用户确认：上游仓库开源许可允许分发时，直接按其许可采集，并注明项目名、链接、许可证与鸣谢。
- [x] v2fly/domain-list-community 固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6 的 MIT 许可范围已在 catalog 放行；新增自动采集脚本与 GitHub Actions 工作流。
- [x] GitHub Actions Run 52964302868 success；固定版本 data/ 1,572 个文件（835,107 bytes）已归档，逐文件 Git blob SHA/SHA256/大小、完整 LICENSE、README、来源 notice 均已生成并提交。
- [ ] 增加独立 CI 回归：核对上游 tree 与 manifest 文件集合、逐文件 SHA256 重算、LICENSE/NOTICE 完整性。
- [ ] 按相同规则采集 sing-geosite stable/unstable，附 GPL-3.0-or-later 完整许可文本。
- [ ] MetaCubeX 配置引用外部规则源，需拆分 provenance 后再采集。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。


## GeoSite 采集质量门禁补强（2026-12-31）
- [x] 新增逐文件 Git blob SHA-1、SHA256、size 与上游 Git tree / manifest 文件集合核验器。
- [x] Run 52964619539 / Job 163985563915 成功，输出 VALIDATED 1572 files，835107 bytes，SHA256 与 Git blob SHA 全量复核通过。
- [x] 修复 Git tree 合并时误覆盖 sources/geoip 子树的问题；当前递归 tree 已回读确认原 GeoIP 样本和工具链恢复。
- [x] Run 52964771592 / Job 163986076183 success：108/108 tests；31-entry catalog；GeoSite 5,636 / GeoIP 33 dry-run；artifact 18329462339。
- [x] Run 52965052437 / Job 163986983557 success：108/108 tests；v2fly MIT / sing GPL catalog 回归通过；artifact 18330021218。


## 2026-12-31：sing-geosite GPL-3.0-or-later 数据直接采集
- rule-set：2032 个 SRS 文件，1150310 bytes；数据 commit 5bc9041258ec02e28d4a92d26524bdb3cbb3097f；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- rule-set-unstable：2032 个 SRS 文件，1150309 bytes；数据 commit 8faf00604aab4e74f42767c5d8a221d75e1c47c6；GPL LICENSE commit dd64ae0ebf2ee69166c0510042b3e96c085f27df。
- stable 与 unstable 独立归档；逐文件 Git blob SHA、SHA256、大小、完整 GPL LICENSE、项目来源和鸣谢均已核验。


## P2：GeoSite 原始数据直接采集（2026-12-31）
- [x] v2fly/domain-list-community：MIT，固定 commit a54b319844636541ebe75d7b0d35cf390cd631a6，data/ 1,572 文件，835,107 bytes；Run 52964302868 success，Run 52964619539 加入全量独立复核，验证器输出 VALIDATED 1572 files。
- [x] SagerNet/sing-geosite stable：GPL-3.0-or-later，rule-set commit 5bc9041258ec02e28d4a92d26524bdb3cbb3097f，2,032 个 SRS，1,150,310 bytes。
- [x] SagerNet/sing-geosite unstable：GPL-3.0-or-later，rule-set-unstable commit 8faf00604aab4e74f42767c5d8a221d75e1c47c6，2,032 个 SRS，1,150,309 bytes。
- [x] sing stable/unstable 全量文件集合、Git blob SHA、SHA256、大小、GPL LICENSE 和鸣谢验证通过；Run 52965091138 / Job 163987112445 success。
- [ ] MetaCubeX/meta-rules-dat：GPL-3.0 仓库，但 geosite.yaml 依赖外部输入；先拆分依赖来源，再采集其许可允许的原始规则。
- [ ] 继续发现其他 MIT/Apache/GPL/CC 系列许可允许分发的 GeoSite 上游，逐个固定版本采集并保留 attribution。


## GeoSite 当前归档汇总（2026-12-31）
- v2fly/domain-list-community：1,572 文件，835,107 bytes，MIT。
- sing-geosite stable：2,032 SRS，1,150,310 bytes，GPL-3.0-or-later。
- sing-geosite unstable：2,032 SRS，1,150,309 bytes，GPL-3.0-or-later。
- 合计 5,636 文件，3,135,726 bytes；每份来源独立目录，包含许可证、来源 notice 和 file-level manifest。
- MetaCubeX 生成配置与外部规则依赖仍需拆分，不计入上述原始数据归档。


## 2026-12-31：MetaCubeX 外部 GeoSite 输入拆分
- [x] 按 configs/geosite.yaml / geosite-lite.yaml 拆分外部输入与转换工具。
- [x] 直接采集 dnsmasq-china-list WTFPL v2：3 文件，3,952,294 bytes。
- [x] 直接采集 GFWList LGPL-2.1 原始 gfwlist.txt：1 文件，102,339 bytes；转换工具 GPL-3.0 独立登记，不混淆数据许可证。
- [x] 直接采集 WindowsSpyBlocker MIT hosts：3 文件，49,359 bytes。
- [x] 为 7 个原始文件建立 SHA256、Git blob SHA、大小和 file-level manifests。
- [x] xishang0128/rules 无 LICENSE，保持 review；XIU2 TrackerListCollection 的 GPL-3.0 聚合数据包含外部第三方来源，保持 review。
- [ ] 通过 Source CI 完成 schema、catalog、逐文件 manifest 与 SHA 完整验收（当前摘要修复均已进入 main，等待完整 HEAD 回归）。


## GeoSite 外部来源校验修复跟踪
- [x] 修复 file-level manifest 的 dataset_kind 枚举错误（geosite-domain-rules 改为 schema 允许的 geosite）。
- [x] 修复 Git blob SHA 测试中的 NUL 分隔符字面量，按 Git blob 规范计算。
- [x] 使用 CI 对仓库实际文件重新计算的 SHA256 修正 WindowsSpyBlocker spy.txt 的两个 manifest。
- [ ] 等待 Run 52967144825 最终通过后关闭本批验收。

- [x] 修正 WindowsSpyBlocker extra.txt 的 file-level 与 source-level SHA256，依据 CI Python hashlib 独立复核值。


## MetaCubeX 外部输入采集里程碑验收
- [x] 3 个可许可上游源完成直接归档：dnsmasq-china-list 3 文件、GFWList 1 文件、WindowsSpyBlocker 3 文件。
- [x] 7 个 file-level manifests、许可证原文、项目链接和鸣谢通过 schema 校验。
- [x] dry-run 工具纳入 3 个新来源的精确路径；Run 52967997062 / Job 163996745834 success，112/112 tests，GeoSite 5,643 / GeoIP 33 metadata entries，artifact 18331237018。
- [x] xishang0128/rules 与 XIU2 TrackerListCollection 明确保持 review，不下载、不公开分发。
- [ ] 下一步：归档 MetaCubeX 自身 GPL-3.0 配置文件作为独立 generator-config 来源，并继续审查其他上游。


## MetaCubeX 自有 GPL 配置归档
- [x] 独立登记 `geosite.metacubex.meta-rules-dat-config-files`，与外部输入依赖审核记录分离。
- [x] 归档 geosite.yaml、geosite-lite.yaml、cn-remove.txt 三个配置/补丁文件及完整 GPL-3.0 LICENSE、provenance、鸣谢。
- [x] 修正完整 commit SHA（40 字符）及 catalog evidence URLs；等待 CI 最终验收。

- [x] MetaCubeX GPL-3.0 generator-config 三文件独立归档；Run 52968627510 / Job 163998845848 success，113/113 tests，catalog 38 entries，GeoSite dry-run 5,646 / GeoIP 33。
- [x] GeoSite 当前固定版本原始归档合计 5,646 文件，7,243,170 bytes。


## CI 历史失败审计（2026-12-31）

- [x] 审计 Source 全部 218 次 Actions runs：131 success、87 historical failure；按 manifest / live ASN / DB-IP 工作流归类。
- [x] 审计 Database 全部 1 次运行：1 success、0 failure。
- [x] 审计 Rules 全部 2 次运行：1 failure 已由修复后 1 success 闭环。
- [x] 读取代表性失败 Job logs，确认 schema、manifest、parser、fixture、checksum 等根因与修复提交。
- [x] 复核 Source manifest 113/113、live ASN 7/7、DB-IP checksum、Database 10/10、Rules 7/7 的最新成功验收。
- [x] 生成 CI_FAILURE_AUDIT.md（2027-01-02 已移至 docs/archive/CI_FAILURE_AUDIT.md），保留所有历史失败，不篡改 GitHub 记录。
- [ ] 后续单独升级 GitHub Actions 至 Node.js 24 兼容版本，消除弃用警告。
- [ ] 继续新增 GeoSite 上游的固定版本采集自动化；先核对许可和来源，不把 review 来源纳入自动归档。
- [ ] 继续 GeoSite 标签覆盖审计，并将已批准输入交给 Database 设计只读导入映射。

审计后当前边界：最新 workflow 全部成功不等于生产数据流水线已完成。Source 的部分新增来源尚无自动更新采集器；Database 尚无真实 Source manifest ingestion / parser / normalizer / snapshot builder；Rules 尚无 Egern 等客户端适配器、格式测试和 GitHub Raw 发布产物。


## 已许可外部 GeoSite 快照核验与更新检测（2026-12-31）
- [x] 新增固定版本外部 GeoSite 快照验证器，核对上游 commit、原始文件字节、Git blob SHA、SHA256、size、LICENSE、来源级 manifest、file-level manifests 和 attribution notice。
- [x] 覆盖 dnsmasq-china-list、GFWList、WindowsSpyBlocker、MetaCubeX 自有配置/补丁，共 4 个已批准来源、10 个文件。
- [x] 新增 3 项离线 contract tests 和每周/手动 GitHub Actions workflow。
- [x] 新增上游分支 HEAD 检测；新 commit 只产生人工审查提示，不自动升级或覆盖归档。
- [x] 修复 WindowsSpyBlocker LICENSE SHA256 元数据错误，并将 MetaCubeX source-level manifest 文件字段统一为 git_blob_sha/sha256/size_bytes。
- [x] Run 52971563866 / Job 164008555417 success；3/3 tests；4 个来源、10 个文件及许可证原文全部核验通过。
- [ ] 后续根据 UPDATE REVIEW REQUIRED 提示人工开展版本更新许可审查；只有确认新版本仍可分发后才更新快照。
- [ ] 将相同的快照核验模式扩展到其他明确获准的上游来源；review / metadata-only 来源不得进入此工作流。

本阶段不启用自动覆盖式更新。Source 原始归档保持不可变，版本变更须通过明确的新 commit 和完整 provenance 记录推进。



## GeoSite 全标签覆盖审计（2026-12-31）
- [x] 固定并核验 v2fly、sing-geosite stable/unstable、MetaCubeX 四个上游 commit。
- [x] 审计 v2fly 1,572 个基础标签；sing stable/unstable 各 2,032 个 SRS 文件、1,569 个基础标签和 463 个属性变体。
- [x] 计算 v2fly 与 sing stable 标签名称差异：共同 1,569，v2fly 独有 kingdee、nfnews、xinhua，sing 独有 0。
- [x] 统计 sing 属性变体：@cn 157、@ads 135、@telemetry 109、@!cn 62。
- [x] 对 stable/unstable 路径与 blob identity 比较：2,032 路径完全相同，但 2,032 个 blob 全部不同，不允许互相覆盖。
- [x] 审计 MetaCubeX 两份配置：12 + 24 个键，去重 34 个；21 个与 v2fly 同名，13 个未同名。
- [x] 新增工具、4 项离线测试、每周/手动 GitHub Actions workflow 和报告。
- [x] Run 52973165702 success，4/4 专项测试；Artifact 18332782259（16,313 bytes，90 天保留）。
- [x] Source 全量 Actions 统计更新为 234 次：138 success、96 historical failure；本轮 6 次新增失败已由最终成功运行闭环。
- [ ] 为 sing-geosite 属性建立经上游文档验证的语义字典；保留属性原值和来源证据。
- [ ] 补齐 MetaCubeX 34 个配置键的逐键依赖矩阵，确认 community/data 与 temp-gfwlist 构建输入。
- [ ] 设计 Database label entity 与 source mapping，保留原始标签、规范标签、属性、来源、commit、blob、内容 SHA256 和许可证状态。
- [ ] 不把本次名称覆盖审计误判为域名规则内容语义对齐；SRS 解析、规则级去重和 Database ingestion 仍未完成。

报告位置：`reports/GEOSITE_LABEL_COVERAGE.md` 与 `reports/geosite-label-coverage-summary.json`。完整机器报告及全标签数组见 Actions artifact。所有 MetaCubeX 外部输入仍按逐项许可证状态管理；xishang、XIU2 混合列表及编译产物保持 review。



## Database GeoSite 标签索引交接状态（2026-12-31）
- [x] Source 完成 v2fly / sing-geosite / MetaCubeX 标签名称覆盖审计并输出固定版本报告。
- [x] 将标签记录建模要求交接至 Database：保留原始标签、基础标签、属性、source_id、commit、路径、Git blob SHA、内容 SHA256 状态和许可状态。
- [x] Database 已建立 metadata-only label index Schema / validator / fixtures / CI；Run 52974349884 与 Run 52974349791 均 success，18/18 tests。
- [ ] Source 与 Database 实现真实 file-level manifest 到 label index 的只读映射器；导入前逐条验证 source_id、commit、path、blob SHA 和 license_status。
- [ ] 完成 v2fly 1,572 标签及 sing stable/unstable 共 4,064 文件的完整 metadata-only 索引导入。
- [ ] MetaCubeX 34 个配置键逐键依赖图仍需补齐；review 来源不得进入自动归档。

交接仅完成 Schema 契约，不代表 Source 数据已进入 Database；Database 的规则内容解析、语义去重与生产快照仍未完成。



## Database Source GeoSite importer 状态（2026-12-31）
- [x] Database 已建立 v2fly / sing-geosite file-level JSONL 标签导入器初版。
- [x] Database 专项 Run 52975217829 success，26/26 tests；2 条合成标签记录导入成功，review-only xishang 输入明确跳过。
- [ ] Source 建立稳定的全量 file-level JSONL 交接方式，Database 验证 artifact/run/commit provenance 后再执行真实批量导入。
- [ ] 全量导入完成前，不得宣称 Database 已接收全部 1,572 个 v2fly 标签或 4,064 个 sing-geosite 文件。



## Source 不可变 Manifest 发布与 Database 全量标签索引交接（2026-12-31）
- [x] 新增 Source commit-scoped file-level JSONL publisher，发布 7 个不可变版本文件，5,646 条元数据。
- [x] 新增 publisher 幂等测试与 workflow；Run 52975864361 / 52975867069 均 success，第二次运行 7/7 unchanged、0 覆盖写入。
- [x] Database 从 Raw 导入 v2fly 1,572、sing stable 2,032、sing unstable 2,032，共 5,636 条 metadata-only 标签记录。
- [x] Database Run 52976238093 success，26/26 tests，artifact 18333947250；base-label 4,710、attribute-variant 926。
- [ ] 继续 MetaCubeX generator-config-key 34 项及逐键输入依赖/许可映射。
- [ ] 开始规则内容采集与解析前，先完成内容 SHA256、原始文件保留策略和许可义务验证。
- [ ] 规则级语义映射、内容去重、冲突队列、生产 Database snapshot 与 Rules handoff 尚未完成。

当前已完成文件级元数据的稳定交接和全量标签索引，不代表域名规则内容已经导入或允许公开发布。



## P2 / P3 GeoSite 当前验收状态（2026-12-31）
- [x] GeoSite 原始数据归档：v2fly 1,572、sing stable 2,032、sing unstable 2,032、已批准外部源 10，共 5,646 个原始文件。
- [x] GeoSite 标签名称审计：v2fly 1,572 基础标签；sing stable/unstable 各 1,569 基础标签、463 属性变体；差异报告已归档。
- [x] 7 份固定 commit 的 file-level JSONL 不可变发布，5,646 条元数据；publisher 重复执行 7/7 unchanged。
- [x] Database 从 Raw 导入 5,636 条 v2fly/sing 标签元数据，26/26 tests；规则内容仍未解析。
- [ ] GeoIP 全量采集与完整性核验仍未完成；ipverse 当前有小样本，Potaroo/RIR 等仍 review / metadata-only。
- [ ] MetaCubeX generator config 依赖矩阵和规则内容许可审查仍需继续。
- [ ] 规则内容 parser、跨源语义归一化、冲突审查和 Rules 分发仍未完成。

Source Actions 最新总量：238 次，142 success、96 historical failure；Source 八个 workflow 的最新运行均成功。详情见 docs/archive/CI_FAILURE_AUDIT.md。


## 2027-01-01：当前三仓库状态对账
- [x] 复核 Source main HEAD 与全部 238 次 Actions runs：142 success / 96 historical failure；八个 workflow 最新运行均成功。
- [x] 复核 Database 全部 63 次 Actions runs：45 success / 18 historical failure；最新 canonical build Run 52990324520 success。
- [x] 复核 Rules 全部 2 次 Actions runs：1 success / 1 historical failure；最新 Run 52959293437 success。
- [x] 修正本仓库 CI_FAILURE_AUDIT.md（现位于 docs/archive/） 中关联 Database 旧统计（原误留 1 次运行，现改为 63 次完整统计）。
- [ ] GeoIP 全量采集、许可审查和长期归档策略仍待完成；不得将临时 RIR/Potaroo 技术验证视为许可批准。
- [ ] 后续升级 Node.js 24 兼容 GitHub Actions，消除非阻断弃用警告。


## 2027-01-01 追加：Database mapping review queue CI
- [x] Database mapping review queue 首版代码、Schema、测试和 workflow 已提交。
- [x] Database manifest Run 53088664322 success。
- [ ] Database 全量 Build Run 53088664433 当前 in_progress；已完成测试、v2fly 解析和 sing SRS 解码，等待 canonicalization、mapping review queue 和 artifact 步骤完成。


## 2027-01-01 最终复核：Database review queue CI
- [x] Database Actions 65 次全部完成：47 success / 18 historical failure / 0 in_progress。
- [x] Run 53088664433 success，99/99 tests；2,032 条 mapping review queue 全量生成。
- [x] exact-set 1,401 / partial-overlap 521 / disjoint 110；全部待审，批准数 0。
- [x] Artifact 18380389283 上传成功；公开导出门禁关闭。


## 2027-01-01 最终计数校正
- [x] 重新读取 Database Actions 全部 67 次 runs：49 success / 18 historical failure / 0 in_progress。
- [x] Build canonical workflow 11 次（7 success / 4 failure）；Validate Database manifest 33 次（26 success / 7 failure）。
- [x] 最新全量构建 Run 53088664433 success，99/99 tests；2,032 mapping review queue 已验收。


## 2027-01-01：GeoIP 全量采集完整性审计（真实状态）
- [x] 从 `manifests/upstream-sources.json` 筛选 GeoIP 来源：共 26 项，状态为 approved 4、approved-with-obligations 1、review 20、restricted 1。
- [x] 核对 GitHub 实际目录：`sources/geoip` 目前仅含 ipverse；实际仅有 ASN 1234、AD country 的三个样本 JSON，未发现 as-metadata 完整归档、五大 RIR/BGP/服务商全量快照或 GeoIP generated manifest。
- [x] 核对 `reports/geoip-dry-run-summary.json`：content_downloaded=false、content_sha256_computed=false、raw_files_retained=false；dry-run 不构成采集完成。
- [x] 新增 `reports/GEOIP_COLLECTION_COMPLETENESS_AUDIT.md`，列明覆盖缺口、许可证状态、语义边界和 P0-P3 后续执行顺序。
- [ ] 完成四个 ipverse CC0 产品的固定版本全量递归采集与逐文件 SHA256 manifest（当前只有样本，不能标记完成）。
- [ ] 完成 DB-IP 2026-12 受控下载、完整性验证和 CC BY 4.0 署名贯通。
- [ ] 对 20 项 review 来源逐源取得数据产品级授权证据；MaxMind restricted 数据继续排除永久归档。
- [ ] 建立 GeoIP 独立采集 workflow、全量质量门禁和 `manifests/generated/geoip/` 不可变发布。

**当前结论：GeoIP 全量采集未完成。** 来源登记、样本、dry-run、Git tree/blob SHA 均不等于完整原始文件归档。不得向 Database 交接未完成或未获许可的数据。


## 2027-01-01：ipverse 四项 CC0 GeoIP 产品并行采集
- [x] 固定四项上游 commit、CC0 scope 与数据语义；明确 as-ip-blocks tree API truncated 的限制。
- [x] 新增固定 commit collector、逐文件 SHA256/Git blob SHA/大小校验、JSON/CSV/TXT parser 门禁。
- [x] 新增四产品并行 matrix workflow 与 artifact 汇总提交步骤。
- [ ] 尚未执行 workflow；当前本地归档仍为 3 个样本 JSON，不得标记全量采集完成。
- [ ] 执行后逐项验收四产品文件数、总字节、manifest、解析结果、许可证文件与最终提交回读。
- [ ] as-metadata 大文件若无法纳入 Git，须保留不可变外部 artifact 与 manifest，并明确记录未归档，不得降格为“完成”。


## ipverse 全量采集 CI 进度校准（2027-01-01）
- [x] 四产品并行 matrix 工作流和 8 项 collector helper tests 已部署；当前 Run 53107657607 中 tests 全部通过。
- [x] as-metadata：2 文件、78,996,337 bytes、253,764 条校验记录，Artifact 已上传。
- [x] country-ip-blocks：708 文件、8,736,648 bytes、250,989 条校验记录，Artifact 已上传。
- [x] geo-ip-blocks：759 文件、25,317,274 bytes、698,008 条校验记录，Artifact 已上传。
- [ ] as-ip-blocks：修复 metadata 可选字段门禁后仍在 checkout/fetch 阶段，尚未完成 21,652 JSON / 43,302 TXT 全量校验。
- [ ] 四个产品全部成功前，不执行最终 publish；不把三个 Artifact 计作四产品全量入库。


## as-ip-blocks 全量规模纠正（2027-01-01）
- [x] 完整本地 Git tree 枚举确认 as-ip-blocks 有 293,337 个数据文件、58,982,501 bytes、625,935 条校验记录。
- [x] 56 个 ASN metadata 缺失/空字段作为 warning 保留，不阻断有效前缀归档。
- [ ] Run 53107657607 的 artifact upload 被 supersede；需等待 tar 传输 Run 53108117954 的 artifact 与最终 publish commit。
- 旧的 GitHub recursive tree 可见 64,957 blobs 是 truncated 子集，不能再作为完整总数引用。

## 2027-01-01：ipverse 四项 GeoIP 快照归档验收
- Collection Run：53108117954
- Recovery Publisher Run：53108667541
- as-ip-blocks：293337 files；58982501 bytes；validation records 625935；manifest 55626688 bytes；metadata warning files 56。
- as-metadata：2 files；78996337 bytes；validation records 253764；manifest 348 bytes；metadata warning files 0。
- country-ip-blocks：708 files；8736648 bytes；validation records 250989；manifest 136217 bytes；metadata warning files 0。
- geo-ip-blocks：759 files；25317274 bytes；validation records 698008；manifest 140222 bytes；metadata warning files 0。
- 已保留固定 commit、tree SHA、README/LICENSE、逐文件 Git blob SHA、SHA256、size 和压缩后的 JSONL manifest。
- CC0 许可只覆盖 ipverse 发布产品，不扩展至底层数据提供方。


## 2027-01-01：ipverse 四产品归档状态最终校准

- [x] 四产品固定 commit 并行采集、数据解析/校验和 Artifact 上传全部完成。
- [x] 四产品快照已写入 Source main，Recovery Publisher Run 53108667541 success。
- [x] 四个产品 summary JSON 和 JSONL manifest 已从 GitHub API 回读。
- [x] 合计 294,806 个数据文件、172,032,760 bytes、1,828,696 条校验记录；manifest 合计 294,806 条记录、55,903,475 bytes。
- [x] as-ip-blocks 56 个 metadata warning 已保留并记录，不影响前缀数据归档。
- [x] 独立全量复算 manifest SHA256/Git blob 与文件存在性，补充仓库级验证 workflow（Run 53110010979 success，294,806 个文件全部通过）。
- [ ] 建立定期更新、差异检测和 immutable snapshot retention。
- [ ] 继续 GeoIP 其余上游来源（历史审计 26 项中仍有待审/受限项）的逐来源许可证审查。
- **范围声明：** 当前只完成 ipverse 四个 CC0 产品快照；不得宣称全部 GeoIP 上游来源审查或整个 GeoSite-GeoIP 项目完成。

## ipverse 四产品独立哈希复核（2027-01-01）
- [x] 对四产品全部 294,806 个数据文件重算 SHA256 与 Git blob SHA。
- [x] 校验 LICENSE/README、JSONL manifest、summary 与 UPSTREAM_MANIFEST 一致。
- [x] 校验 manifest 路径无重复/越界、实际文件集合完整、总文件数/总字节/扩展名统计一致。
- Actions Run：53110010979；失败则保留失败状态并修复，不得标记完成。


## sing-geosite 许可证适用范围纠正（2027-01-01）

- [x] 核对固定 stable/unstable 数据 commit 与 main LICENSE commit 的日期、父提交和 LICENSE 文件存在性。
- [x] 将 stable/unstable 的 license_status 从 approved 更正为 review，保留独立 LICENSE 文件及完整 provenance。
- [ ] 完成 repository-level GPL-3.0-or-later 对两个 orphan branch snapshot 的适用范围审查。
- [ ] Database parser/schema/canonical pipeline 同步传递 review 状态并重建 artifact。
- 许可证未通过前，sing 派生规则仅限内部审查，不进入公开分发。


- [x] 在 `docs/LICENSE_POLICY.md` 固化 sing-geosite stable/unstable GPL 适用范围 review 规则。


- [x] v2fly MIT 固定快照 manifest 已补齐 approved 状态与许可证 provenance。

## 2027-01-01：ipverse 四个 GeoIP 产品全量采集验收

- [x] 四个产品按固定 commit 完成并行采集、校验、打包、归档与不可变 file-level manifest 发布。
- [x] as-ip-blocks：293,337 个数据文件、58,982,501 bytes、625,935 条校验记录；56 个 JSON metadata 文件存在 handle/description 缺失 warning，均已记录，不静默补值。
- [x] as-metadata：2 个原始数据文件、78,996,337 bytes、253,764 条校验记录；CSV/JSON 全量归档。
- [x] country-ip-blocks：708 个数据文件、8,736,648 bytes、250,989 条校验记录。
- [x] geo-ip-blocks：759 个数据文件、25,317,274 bytes、698,008 条校验记录。
- [x] 合计 294,806 个数据文件、172,032,760 bytes、1,828,696 条校验记录；每个产品有固定 commit、tree SHA、JSONL file manifest、逐文件 Git blob SHA / SHA256 / size、LICENSE 与 README 证据。
- [x] Source tree 已回读确认四个产品的固定版本目录及生成 manifest JSON/JSONL 均存在。
- [ ] as-ip-blocks 56 个上游 metadata 缺失 warning 需要持续保留；后续可补充外部元数据，但不得覆盖原始值或伪造字段。
- [ ] DB-IP Country Lite 署名贯通；其余 GeoIP review 来源的许可审查与独立采集仍未完成。
- [ ] Database 尚需建立 GeoIP 专属 importer、语义模型、冲突/覆盖报告与 snapshot；Rules 尚需客户端适配和 Raw 发布。
- **边界：** 本里程碑只完成 ipverse 四个 CC0 发布产品的采集与 Source 归档，不代表 GeoIP 全来源审查、Database 处理或 Rules 分发完成。

## 2027-01-01：不可变 GeoSite manifest 引入许可证政策修订版本

- [x] 分离数据 commit 与 license-policy revision：manifest 文件名包含 commit 与 policy revision SHA256 前缀。
- [x] 增加 `license-policy-index.json` 作为当前有效政策指针，记录状态、分发许可与对应不可变 manifest 路径。
- [x] 增加 policy revision 回归测试，确保 approved -> review 生成新版本且旧版本不被覆盖。
- [ ] 修复后的 Source CI 尚待完成；只有 CI 成功并回读 main 后才能验收此项。
- [ ] Database 消费端必须读取并校验 current policy index，禁止使用旧的 sing approved manifest；此项未完成前，相关公开导出继续关闭。

## 2027-01-01：Source current license-policy index 首次生成

- [x] Source Validate Run 53118145299 成功；Source publisher Run 53118234037 成功，首次生成 7 个带 policy revision 的不可变 manifest 与 current index。
- [x] 回读确认 sing stable / unstable policy status=review，public_distribution_allowed=false。
- [ ] 首次 index 回读发现文件末尾换行转义错误，已改用 chr(10) 修复；等待 Run 53118331373 和后续 publisher 重跑后验收。
- [ ] Database 必须下载并校验 current index；未接入生产 importer 前，不得把 index 仅当文档参考。

## 2027-01-01：current license-policy index 正式发布

- [x] 修复 index JSON 换行格式；Run 53118331373 Validate success。
- [x] Publisher Run 53118412485 success，提交 a2296df63c076bd406ef5a0d1442e60d25c00cec。
- [x] 回读 JSON index 7 sources；sing stable/unstable 均 review、public=false；stable manifest 2,032 rows 均 review/public=false。
- [ ] Database live policy-index validation Run 53118458473 尚在运行，待完成后验收跨仓库消费链。

## 2027-01-01：Database 跨仓库 current policy index 验收

- [x] Database Run 53118615942 与 53118954493 均成功下载 Source current policy index 及 7 个当前 manifest，并通过 revision、commit、许可证状态和公开分发标记验证。
- [ ] 将该校验门禁接入生产 canonical importer；当前仍为 CI 验证步骤。
- sing stable/unstable 继续 review，public=false；旧 approved manifests 仅保留历史证据。

## 2027-01-01：Source ipverse 双格式布局文档

- [x] 记录四个 ipverse 产品 JSON 与 plaintext 文件路径差异，防止下游重复解析。
- [x] 明确 Database 只从 JSON/CSV 生成规范化记录，TXT 与 as.json 仍逐文件校验并留存。
- [ ] Database 全量导入需验证 file counts、bytes、JSON prefix counts 和 56 metadata warnings。

## 2027-01-02：文档治理与当前状态（取代上方过期「当前」表述）

上方各节为按日期追加的历史计划与当时状态，其中「Database/Rules 尚未完成、LICENSE 待决策」等下游表述已被后续推进取代；当前真值以 README「当前状态（2027-01-02，单一事实源）」为准，要点：

- 下游 Database mapping active 1,987、pending 45，内部合并 snapshot 190,553 条（public_export=false）；Rules 阶段 3/4 九客户端内部适配已完成，产物不公开。
- 根目录 MIT LICENSE 已落地（仅自有代码/文档，不重新许可上游数据）；sing-geosite 继续 review 隔离，公开导出关闭。
- 存储决策包已成文待用户决策（docs/STORAGE_DECISION_PACK.md），批准前不迁移、不删数据。


## 2026-12-31：v2fly GeoSite MIT 数据直接采集
- 上游：v2fly/domain-list-community；项目名 Domain List Community。
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6；许可证 MIT，完整 LICENSE 随数据归档。
- 采集文件：1572 个；总字节数：835107。
- 每个文件均记录 Git blob SHA、SHA256 和大小；manifest、README、LICENSE、来源链接及鸣谢已入库。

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

## 2027-01-01：ipverse 四项 CC0 GeoIP 产品并行全量采集（pin 升级，Release 存储）

- as-ip-blocks：commit 40ffa5748c259b53601693136b2c0c2edeab875e；文件 293298 个；数据字节 58969822；校验记录 625709；tree f83a937d7fedb6af8c7c4430e32a1e18b9b4d1c3；Release 资产 geoip-ipverse-as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e-r2#as-ip-blocks-40ffa5748c259b53601693136b2c0c2edeab875e.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- as-metadata：commit 9559136c58f952ffdb49409b60df0b61d646746a；文件 2 个；数据字节 78936303；校验记录 253792；tree 8628c4c321a9ab1401d01ab261ee4e12e76e9a8c；Release 资产 geoip-ipverse-as-metadata-9559136c58f952ffdb49409b60df0b61d646746a-r2#as-metadata-9559136c58f952ffdb49409b60df0b61d646746a.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- country-ip-blocks：commit fb7e0ec0b31775074eb1c5c6e663561a657ce99c；文件 708 个；数据字节 8736640；校验记录 250989；tree 8e5241d13bab2e04c8963f158d19124df942be81；Release 资产 geoip-ipverse-country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c-r2#country-ip-blocks-fb7e0ec0b31775074eb1c5c6e663561a657ce99c.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- geo-ip-blocks：commit 30183ebfa7696511c2cb0f0516def6d171176695；文件 759 个；数据字节 25166484；校验记录 694508；tree 9496d6a30a1a37d1261aeb4e5081c4746bc8e2c1；Release 资产 geoip-ipverse-geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695-r2#geo-ip-blocks-30183ebfa7696511c2cb0f0516def6d171176695.tar.gz；summary 入 Git，数据与逐文件 manifest 在资产内。
- 存储政策（2027-01-02 B1/B2/B5）：大体量 approved 归档走不可变 Release 资产，Git 只停新增不删旧快照；旧 pin Git 快照保留。
- 本批只覆盖 ipverse 发布的 CC0 编译产品，不扩展许可至底层 RIR/BGP/WHOIS/geofeed 原始输入；public_export=false 不变，Release 存储不等于公开导出批准。
- GitHub Actions Run：53201775431

## ipverse 四产品独立哈希复核（2027-01-01）
- [x] 对四产品全部数据文件重算 SHA256 与 Git blob SHA（计数见验证器输出）。
- [x] 校验 LICENSE/README、JSONL manifest、summary 与 UPSTREAM_MANIFEST 一致。
- [x] 校验 manifest 路径无重复/越界、实际文件集合完整、总文件数/总字节/扩展名统计一致。
- Actions Run：53202657514；失败则保留失败状态并修复，不得标记完成。
