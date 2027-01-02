# 开发日志

> 本文件保留近期（2027-01-02 起）记录与归档索引；更早记录已按节日期拆分归档到
> [`docs/archive/development-log/`](docs/archive/development-log/)，只移动不改写。
> 后续新记录继续写在本文件，定期（季度）归档一次，避免再次膨胀。
> 拆分前原文件（297,445 bytes，103 节）SHA256：`585a66d2caf5f78a0e9716d355353f05883c735aea9ee6f00578ef1c9717bf9e`。

## 归档索引

| 归档文件 | 日期 | 节数 | 节正文字节数 | 节正文 SHA256 |
|---|---|---:|---:|---|
| [2026-12-31.md](docs/archive/development-log/2026-12-31.md) | 2026-12-31 | 65 | 202,688 | `88a5af90f060fe42ef53529afed6882a336da48e019de57c7f7e3e7b4e350506` |
| [2027-01-01.md](docs/archive/development-log/2027-01-01.md) | 2027-01-01 | 22 | 49,035 | `5d111ded1205f003b30ded49353c0dd6123b4ccc2cd668705f85cf95a4b1c753` |
| 本文件（近期） | 2027-01-02 | 16（归档时） | 45,706 | `065f45eb1bb5e65ef73976fa6974d50ac607242d515795e3fe4c343683ef2e7a` |

哈希核对方法：拆分前后逐节计算 SHA256，103 节哈希多重集完全一致；归档文件除新增说明头外与原节正文逐字相同。CI 历史失败审计报告已移至 [`docs/archive/CI_FAILURE_AUDIT.md`](docs/archive/CI_FAILURE_AUDIT.md)（内容逐字不变）；归档节内提及的旧根目录路径为历史原文，不回改。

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

## 2027-01-02：ipverse manifest 压缩格式缺陷修复与 r2 资产超越（pin 升级批次）

- 失败事实：pin 升级首批采集（Run 53199824976）发布的 Release 资产内逐文件 manifest 为未压缩全字段格式，summary 缺 `manifest_compacted` 等字段；旧流程的压缩步骤位于 legacy `publish-ipverse-snapshots.yml`（workflow_run），该 workflow 在新 Release 存储流程下失败（Run 53200282797），独立复核亦失败（Run 53200707633）。Database `parse_ipverse_geoip.py` 按压缩格式（`path/git_blob_sha/sha256/size_bytes`）消费，本地 snapshot 构建因此失败（KeyError: path），未强推、未改下游契约迁就缺陷。
- 修复：`tools/collect_ipverse_snapshot.py` 直接写压缩 manifest 并在 summary 补 `manifest_record_schema/manifest_record_count/manifest_bytes/data_file_counts_by_extension/manifest_compacted=true`；legacy publish workflow 归档（仅 workflow_dispatch 且 job 永不运行，保留历史）；钉版方案行号同步。
- 资产处置：r1 资产（tag `geoip-ipverse-<product>-<commit>`）不删除、不覆盖（不可变原则），以 r2 tag `geoip-ipverse-<product>-<commit>-r2` 重新发布超越；catalog locator 与 verify workflow 同步指向 r2。r1 资产为缺陷格式，不得被任何下游引用。
- 后续：本 PR 合并后重新 dispatch collect-ipverse 与 verify-ipverse，以 CI 结果为准回填；public_export=false、sing review 隔离不变。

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

## 2027-01-02：仓库杂项清理（Source：分支清理 + 日志归档 + README 现代化）

- 背景：按三仓库杂项治理计划执行 Source 部分。执行基线 main 为 `4fb47f3f393bc2fccea5e230401e6191475eb4a8`（含 PR #24 DB-IP 采集合并）。
- 分支清理：全量导出 17 个分支（main + 16 个 muse/*），逐个核对 PR 合并状态与 compare ahead 计数。删除已合并 muse/* 分支 15 个（PR #1、#2、#3、#4、#5、#7、#8、#9、#10、#15、#16、#17、#18、#19 及执行期间合并的 #24，tip 均与 PR head 一致；其中 takeover-log 为 squash 合并、merge commit 已在 main 内）。保留 main 与 muse/docs-governance-20270102（PR #6 关闭未合并、ahead 2）。删前清单与各分支 tip SHA 已存档于维护侧 hidden_files（source-branch-cleanup-20270102.json），可按 tip SHA 恢复任一分支。
- 日志归档：DEVELOPMENT_LOG.md（297,445 bytes、103 节）按节日期拆分：2026-12-31（65 节）与 2027-01-01（22 节）移入 docs/archive/development-log/，根目录保留索引 + 2027-01-02 近期 16 节。全部记录集中在 3 天内，故以日期而非「最近 30 天」为界。逐节 SHA256 多重集拆分前后一致，归档正文逐字未改（哈希见本文件顶部索引表）。
- CI_FAILURE_AUDIT.md 由根目录移至 docs/archive/CI_FAILURE_AUDIT.md，内容逐字不变（复用同一 blob）；DEVELOPMENT_PLAN.md 中 3 处现行指针同步更新，归档日志内的历史提及不回改。
- README 现代化：新增 CI/License 徽章、特性、快速开始、目录结构、数据来源与许可证、更新与回滚、参与贡献等段落；文末「当前状态（2027-01-02，单一事实源）」段逐字保留（含 PR #24 的 DB-IP 2027-01 状态更新），docs 守卫测试同步扩展（归档索引、审计报告新路径、README 骨架断言）。
- 底线不变：公开导出保持关闭；review/restricted 数据不进入公开分发；本轮未触碰 sources/、manifests/ 数据与任何 workflow。
- 结果：清理 PR #25（分支 muse/cleanup-source-20270102，head `6b546730ab3db9d9245852ba9876295b338ab203`）CI Validate source manifests Run 53221060897 success，已合并，合并提交 `000d0a264997838cc273c7c9cf85b9d6f24c8246`；合并后清理分支已删除。分支清理共删 15 个已合并 muse/* 分支，远端保留 main 与未合并的 muse/docs-governance-20270102。

## 2027-01-02：google-cn / apple-cn 全链补齐（Source 侧记录，无数据变更）

### 推进详情
- 背景：用户现用 MetaCubeX/meta-rules-dat 的 google-cn/apple-cn 来自 felixonmars dnsmasq-china-list 的 google.china.conf（117 行）/apple.china.conf（165 行），Meta 按 `full:` 精确匹配编译。此前两厂商表在 Database 侧列为范围外、另设类别；2027-01-02 用户要求补齐即批准另设。
- Source 侧无新采集：两文件已随 china-list 批次归档于 `sources/geosite/felixonmars/dnsmasq-china-list/`（pin `1353593db277f38fc4fad54ead95b9671183c342`，WTFPL 用户已放行该来源），manifest 登记 google 112 条/5,219 bytes（blob `7d0ccfef6ec78db50b0a7e612e18d6a4f59270d2`，sha256 `ac6d5a7f6c034694bcb81dde0350bbed940e47d03a87da0a318afc99780bb7c6`）、apple 165 条/8,055 bytes（blob `21c50b97989caf0a2d74c4966d5aec3b7b4a07d0`，sha256 `5b85e3febd8067233d86483299f257806428b5d520c65e3da3c0ce9465568f64`），entry/unique 与 Database 逐条对账一致（google 117 行 = 3 空 + 2 注释 + 112 条）。
- 消费方：Database 解析为独立类别 google-cn/apple-cn（matcher=`domain` full/精确，与 Meta 等量，刻意窄于 dnsmasq 后缀原义），snapshot schema 1.3.0 counts.google_cn=112/apple_cn=165；Rules 全客户端渲染 + 逐条对账门禁 + publish-dist 新 tag Raw 回验。china-list（accelerated，domain_suffix 107,645）不变，三类别互不合并。

### 当前进度 / 是否成功
- Source 数据、pin、manifest、许可证登记均未变更；本节仅记录消费关系，避免后续误以为两厂商表仍未接入。PR/CI/合并 SHA 于回填核对。
- `public_export=false` 口径不变，review/restricted 隔离不变。

### 后续安排
1. 上游 pin 升级时三表一并重跑逐条对账（行数/条目/唯一/哈希），不得只更新 accelerated 表。

## 2027-01-02：Claude 审查修复 A 线（Source：公开 review 存量登记）

### 核实结论
- 以远端 main `1ba91ede2674a31660bcb3726b60d8afecf4e988` 为准经 GitHub API 逐目录树核对：公开树 sing SRS 存量 **4,064 个**（stable `sources/geosite/sagernet/sing-geosite/rule-set/` 2,032 个、unstable `rule-set-unstable/` 2,032 个，均为存储政策前旧 pin legacy 快照 `5bc90412…`/`8faf0060…`），`license_status=review`、`public_distribution_allowed=false`。catalog 中 metadata-only/private 指当前 pin（`7eae2783…`/`2d2ed8f6…`）新快照只登记元数据、内部归档，不代表公开树无 sing 数据——此前无单一登记文档把这层口径与实际存量对齐，属登记缺口。
- catalog 38 来源（approved 10、approved-with-obligations 1、review 26、restricted 1）中，除 sing legacy SRS 与 6 个 sing 文件级 manifest 元数据外，其余 25 个 review/restricted 来源无数据文件存量进入公开树。本仓库未过期 Actions 产物 186 个无 sing 规则明细产物（Database 侧 39 个含 sing 明细产物已删除，见 Database 日志同日条目）。

### 推进详情
- 新增 `docs/PUBLIC_REVIEW_STOCK_REGISTER.md`：sing SRS 计数/位置/字节/清单指纹 SHA256/存量 pin 与当前 pin/许可证状态、6 个 sing manifest 元数据清单、catalog 全量状态与公开树实际存量对照、处置口径。
- `tests/test_docs_governance.py` 新增守卫：登记文档关键口径存在，且两目录 `.srs` 实数各 2,032，存量变化必须同步更新登记，不得静默漂移。
- 按底线**不删除** sing SRS、不改写 Git 历史；legacy 存量是否迁移私有存储或删当前树待用户单独决策。review 隔离与公开分发范围不变。

### 当前进度 / 是否成功
- 变更已备齐待 PR/CI；本地未运行仓库测试（执行环境限制），以 PR CI 为准，不预先宣称通过。PR 号/CI/合并 SHA 见回填节。

### 失败与修复
- 无。

### 后续安排
1. PR 合并后回读 main 确认登记文档与守卫生效。
2. legacy SRS 处置（迁移/删除/保留）待用户决策；决策前保持 review、不进公开分发。

### 回填（2027-01-02，PR/CI 结果）
- Source PR #28（分支 `muse/claude-fix-a-review-stock-register-20270102`，提交 `e77a34ba852c776f9635d56b2af986cc834d14ab`，3 文件）；PR CI Validate source manifests Run 53230565269 success（含新增存量登记守卫）。本地未运行仓库测试（执行风险检查限制，改走 API 核实 + CI 全量验证），如实记录。
- Database 侧：PR #35 reports/ 明细摘要化+门禁扩围，39 个含 sing 明细产物已删除；详见 Database DEVELOPMENT_LOG 同日条目。

## 2027-01-02：Loyalsoldier/geoip GEOIP 服务类 202612310016 采集（Source 阶段，geoip-service / CC-BY-SA+GPL+MaxMind 署名全链）

### 推进详情
- 用户确认 Claude 审查修复并批准 GEOIP google/netflix/telegram/twitter 按上游许可全链纳入：Source 采集、Database 标准化为 geoip-service 命名空间（与 rir-country/geoip-country 严格区分）、Rules 全客户端渲染与重新分发；署名全链，逐条对账。
- 固定上游最新版 202612310016（release 分支 commit `5f9d62ce7792bc54d7ce7597baed6194d9519b3a`，master `18316e94e87170d4888258b87d1920e05ff2b721`）：google 6,733（IPv4 3,036/IPv6 3,697）、netflix 122（36/86）、telegram 12（8/4）、twitter 20（17/3），合计 6,887 条 CIDR，逐文件 SHA-256/条数/规范形 pin 校验。
- 许可证证据：上游 LICENSE（CC-BY-SA-4.0）与 LICENSE-GPL（GPL-3.0）双文件未划分代码/数据范围，README 并列两者并附 MaxMind 署名句；两份全文随归档，catalog 由 review 改为 approved-with-obligations，storage=git/public/delete-per-obligations。
- 保留口径：仅最新版分发，旧版只归档不分发且在新版发布后 30 天内销毁（GeoLite EULA）；Source 只保留最新版目录，pin 升级同提交移除旧版目录，dist 旧 tag 按 docs/GEOIP_SERVICE.md 在 30 天内删除；Git 历史无法抹除如实记录。

### 当前进度
- Source 采集工具 collect_loyalsoldier_geoip_service.py + workflow collect-loyalsoldier-geoip-service.yml 落地；PR/CI/合并 SHA 于回填节核对，不预先宣称通过。

### 是否成功、失败与修复
- 采集 fail-closed：pin 哈希/条数/家族拆分/许可证文本/catalog 决策不一致均拒绝；同发行重跑幂等跳过；旧版目录未移除时拒绝采集新版。

### 后续安排
1. Database 解析为 geoip-service canonical（snapshot schema 1.4.0、八来源），与 geoip-country/rir-country 命名/目录严格分开。
2. Rules 全客户端渲染 + 署名全链（文件头/catalog/README/manifest/ATTRIBUTION），新门禁全量验证后重新分发 dist 新 tag 并 Raw 回验；失败保留上一版。sing review 仍不分发。

### 回填（2027-01-02，GEOIP 全链收口）
- Source PR #29 已合并 `5d3643bc28021cb61406f6f9ba4d239c7c8c44db`（CI Validate source manifests Run 53232478954 success）；合并后 dispatch 采集 workflow Run 53232579884 success（幂等 ALREADY-COLLECTED 验证）。CI 修复记录：file-level `decompressed_payload: null` 省略、storage git 来源计数 7、workflow pinning 29 处、file-manifest 目标改 release 分支 text 四文件。
- Database PR #36 合并 `fc09f6a1`、Rules PR #42 合并 `3814beca`，dist 新 tag `rules-20270102-r7` 发布成功（dist `6db49450`，24,548 文件），GEOIP 四类别八客户端条数 Raw 回验一致。Source description/topics 已设置（此前为空）。
- 遗留：上游新版时升级 pin 并同提交移除旧归档目录；旧 dist tag 按 30 天口径 2027-02-01 前删除。

## 2027-01-02：Source 瘦身（ipverse 旧 pin Git 树副本移除，用户批准）

### 背景与核实结论

- 背景：Source 跟踪约 300,667 文件，其中 ipverse 旧 pin 副本占绝大多数；Claude 审查建议经用户批准移除当前树重复副本。执行基线 main `5e033a3dd153cbbaf99a73dee98a09e492c6a186`。
- **重要口径纠正**：当前树副本是上一 pin（as-ip-blocks `5e04faf8…`、as-metadata `88e78870…`、country-ip-blocks `69be18f7…`、geo-ip-blocks `3111af18…`，294,806 数据文件 / 172,032,760 bytes），Release r2 是当前 pin（`40ffa574…`/`9559136c…`/`fb7e0ec0…`/`30183ebf…`，294,767 文件 / 171,809,249 bytes），两者**不是逐字节重复**。逐项 manifest 对比：同路径同哈希 291,772、同路径异哈希 2,959、仅旧 75、仅新 36。
- Release r2 四资产逐项核实：资产 SHA256 与 GitHub Release digest 及 Rules publish-dist 固定值一致（as-ip-blocks `8fdf7843…`、as-metadata `ec2af0f2…`、country-ip-blocks `acd0f52a…`、geo-ip-blocks `ee3182c0…`）；资产内 294,767 数据文件逐文件 SHA256/Git blob SHA/大小与资产内 manifest JSONL 全部一致、无多无缺，资产内 summary 与 Git summary 逐字节一致。
- 旧副本可恢复性：旧快照 `as`/`country` 子树 SHA 与 `as.json`/`as.csv`/LICENSE/README Blob SHA 与上游旧 pin 逐项相等；恢复路径双路登记于 `manifests/ipverse-recovery-manifest.json`（本仓库历史移除前 commit `5e033a3d…` / 上游旧 commit + 历史 manifest JSONL 哈希）。
- 消费依赖已断：Database build-internal-snapshot / import-ipverse 与 Rules publish-dist 均稀疏检出（仅 `manifests/generated/geoip/ipverse` summary + v2fly/china-list/DB-IP/Loyalsoldier）+ 下载 r2 资产解压，Rules 另固定资产 SHA256 并断言解压不改已跟踪文件；三仓代码搜索无旧 pin 引用，Source validate CI 只用 3 个试点样本（保留）。

### 推进详情

- 从当前树移除：`sources/geoip/ipverse/<product>/<旧pin>/` 四目录（294,818 文件 = 294,806 数据 + 12 LICENSE/README/UPSTREAM_MANIFEST，172,090,780 bytes）与旧 manifest JSONL 4 文件（55,903,475 bytes），合计 **294,822 文件 / 227,994,255 bytes**。不改写 Git 历史、不删任何 Release、不动 sing SRS legacy（4,064）与 v2fly/china-list 等小体量。
- 保留：当前/旧 pin summary JSON（旧 summary 兼作归档 recovery workflow 的 skip 标记，删之会触发其重跑回填，故保留）、3 个试点样本、新增 `manifests/ipverse-recovery-manifest.json`（来源/pin/tree/Release tag/资产名/SHA256/文件数/字节/manifest 哈希/恢复步骤 + 旧 pin 登记）。
- catalog 修正：四 ipverse 来源 `tree_sha` 此前仍为旧 pin 上游根树，现改为当前 pin summary 的 tree_sha；storage 登记不变（github-release r2）。
- 守卫：新增 `tests/test_ipverse_slim_guard.py`（恢复 manifest 与 catalog/summary 一致、当前树无 ipverse 快照目录/JSONL、样本保留、门禁拒绝回流）；`tools/check_git_large_additions.py` 拒绝新增 `sources/geoip/ipverse/<product>/<40hex>/` 与 ipverse manifest JSONL。
- 文档同步：README（GeoIP 表改当前 pin/Release 口径、当前状态存储段）、docs/STORAGE_POLICY.md（瘦身更新/B5/防回流）、docs/PUBLIC_REVIEW_STOCK_REGISTER.md（ipverse 存量口径，sing 登记不变）。

### 当前进度 / 是否成功

- 变更经 Git Data API 构造单提交（本地克隆触发执行风险检查，未运行本地仓库测试，以 PR CI 全量验证为准，如实记录）；PR 号/CI/合并 SHA 见回填节，不预先宣称通过。

### 失败与修复

- 核实发现「当前树副本与 Release 资产逐项一致」前提不成立（新旧 pin 不同），已按真实口径记录并以可恢复路径（历史 + 上游旧 commit）替代，不冒充重复副本删除。

### 后续安排

1. PR 合并后回读 main：跟踪文件数、ipverse 目录仅样本、summary/恢复 manifest 在位；Database/Rules 下次构建继续走 r2 资产（pin 未变，无需改下游）。
2. sing legacy SRS 处置仍待用户单独决策；Git 历史体积不回收（改写历史默认不做），clone 历史仍含旧副本，如实记录。

### 回填（2027-01-02，PR/CI/合并结果）

- Source PR #31（分支 `muse/source-slim-ipverse-20270102`，提交 `f1e2531c33534315e0c850a739640574a64e8a73`，单提交删 294,822 文件 + 改 7 文件 + 新增 2 文件）；PR CI Validate source manifests Run 53244887010 success（含新增瘦身守卫与存储门禁，checkout 已为瘦身后树）。已合并，合并提交 `b3dc6953620f988ada12004f51cdbe0414a61d1a`；main push CI Validate source manifests Run 53245014336 与 Validate licensed external GeoSite snapshots Run 53245014347 均 success。
- 合并后回读：跟踪文件 5,847（移除前 300,667），`sources/geoip/ipverse/` 仅 3 个试点样本，ipverse manifest JSONL 为 0，summary 与恢复 manifest 在位，sing SRS 仍 4,064 未动。本地未运行仓库测试（执行风险检查限制，改走 API 核实 + CI 全量验证），如实记录。

## 2027-01-02：Loyalsoldier/geoip GEOIP 服务类扩至十类别（同一发行 202612310016 补齐采集，geoip-service / CC-BY-SA+GPL+MaxMind 署名全链）

### 推进详情
- geoip-service 由原四类别（google/netflix/telegram/twitter，6,887 条）扩至十类别，新增 cloudflare 917（IPv4 837/IPv6 80）、cloudfront 249（184/65）、facebook 124（80/44）、fastly 95（57/38）、tor 739（739/0）、private 28（16/12），合计新增 2,152 条、总计 9,039 条 CIDR（IPv4 5,010/IPv6 4,029）。新增六类与原四类同一固定发行 202612310016（release 分支 commit `5f9d62ce7792bc54d7ce7597baed6194d9519b3a`，master `18316e94e87170d4888258b87d1920e05ff2b721`），逐文件 SHA-256/条数/家族拆分/规范形 pin 于采集工具 CATEGORIES 并 fail-closed 校验。
- 来源构成：cloudflare/fastly/google/telegram = 官方 feed ∪ MaxMind GeoLite2 ASN 筛选；facebook/netflix/twitter = 纯 ASN 筛选；cloudfront = AWS ip-ranges 过滤 CLOUDFRONT/CLOUDFRONT_ORIGIN_FACING；tor = Tor bulk exit list；private = 上游配置私有/保留地址集；逐条 provenance 上游未标注。许可证与署名口径不变：CC-BY-SA-4.0 与 GPL-3.0 双全文随附、MaxMind GeoLite2 署名、share-alike、下游同等义务、仅最新版分发、旧版 30 天销毁（docs/GEOIP_SERVICE.md）。
- 幂等短路修正口径：仅当归档已含全部十类别且逐文件哈希与 pin 一致时才 ALREADY-COLLECTED 跳过；已采集旧四类的归档同发行重跑自动补齐六类并重写 manifest/catalog/file-level 登记，不重复追加本节于已补齐后。
- 同步更新：采集工具 CATEGORIES 与全部文案/计数、workflow 下载类别清单、tests 期望条数与补齐回归、docs/GEOIP_SERVICE.md 十类别表、README、docs/LICENSE_REVIEW_MATRIX.md、tools/build_file_manifest.py exact_paths；catalog/manifests 由采集工具运行生成（captured_at 为运行时刻 UTC）。

### 当前进度
- Source 阶段十类别采集与登记完成（本地运行，未 push）；Database geoip-service canonical 与 Rules 全客户端渲染须同步扩至十类别后重新分发，PR/CI/合并 SHA 于回填节核对，不预先宣称通过。

### 是否成功、失败与修复
- 采集 fail-closed：pin 哈希/条数/家族拆分/许可证文本/catalog 决策不一致均拒绝；旧四类归档补齐路径与补齐后幂等跳过均有回归测试覆盖。

### 后续安排
1. Database 解析扩至十类别 geoip-service canonical，与 geoip-country/rir-country 命名/目录严格分开。
2. Rules 全客户端渲染十类别 + 署名全链，逐条对账（合计 9,039）后重新分发 dist 新 tag 并 Raw 回验；失败保留上一版。sing review 仍不分发。
