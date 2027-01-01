# CI 历史失败审计报告

审计日期：2026-12-31  
审计范围：GitHub Actions API 返回的本仓库全部 238 次 workflow runs（分页 1–3）；同时复核 Database、Rules 两个关联仓库的全部当前 workflow runs。  
审计原则：历史失败记录保持原样；只以修复提交后的新运行判断是否闭环，不重写历史结论。

## 一、Source 全量统计

| Workflow | 总运行 | 成功 | 失败 | 当前最新运行 |
|---|---:|---:|---:|---|
| Validate source manifests | 168 | 125 | 43 | Run 52975816195，success |
| Live Potaroo and five-RIR ASN validation | 51 | 7 | 44 | Run 52964488352，success |
| Controlled DB-IP Country Lite verification | 5 | 3 | 2 | Run 52964488289，success |
| Collect sing-geosite licensed branches | 1 | 1 | 0 | success |
| Collect licensed GeoSite upstreams | 2 | 2 | 0 | success |
| Validate licensed external GeoSite snapshots | 4 | 1 | 3 | Run 52971563866，success |
| Audit GeoSite label coverage | 5 | 1 | 4 | Run 52973165702，success |
| Publish immutable GeoSite file-level manifests | 2 | 2 | 0 | Run 52975867069，success |
| **合计** | **238** | **142** | **96** | **各工作流最新运行均成功** |

失败数按 workflow run 的 conclusion 统计，不把同一根因的连续提交/重试折算成一个事件。历史失败保留是正常的 GitHub 审计记录，不代表当前 main 仍然失败。

## 二、失败类别与修复闭环

### A. Source manifest 校验：43 次历史失败

主要根因类别：
1. Source manifest / file-level manifest 与 JSON Schema 不一致，包括不支持的 dataset_kind、枚举值、完整 commit SHA 长度及字段约束。
2. 新来源接入时 catalog、file-level manifests、builder TARGETS 和测试未在同一提交序列同步，触发 KeyError、缺少 dry-run 目标或来源路径无法解析。
3. Git blob SHA 回归测试误用非 NUL 分隔符；WindowsSpyBlocker 文件 SHA256 初始登记值不准确。
4. attribution 测试要求上游项目 URL，但部分 required_attribution 只写项目名；MetaCubeX commit SHA 曾出现 39/41 字符错误。
5. 外部输入加入后，精确路径目标、来源级与文件级 manifest 必须同步维护。

修复证据（代表性失败及后续闭环）：
- Run 52966588270：dataset_kind 不符合 schema；改为允许值并由后续 CI 验证。
- Run 52966936953：Git blob SHA 测试 NUL 分隔符错误；修正测试实现。
- Run 52967037941、52967144825、52967584189：WindowsSpyBlocker SHA256 不一致；用 CI 对仓库真实文件执行 hashlib 重算，并同步修正 file-level 与 source-level manifest。
- Run 52967463895：required_attribution 缺少上游项目链接；补齐项目 URL。
- Run 52967901085、52967907328、52967911813、52967997062：外部 GeoSite 来源的 TARGETS / exact_paths 注册与测试不同步；补齐三个来源的精确路径目标，Run 52967997062 成功。
- Run 52968318179、52968387523、52968501723：MetaCubeX 配置文件 commit SHA 长度错误；逐项规范 catalog 与 manifests 为同一个完整 40 位 SHA，避免全局替换造成 41 位错误。

最终验收：
- Run 52968627510 / Job 163998845848：completed / success。
- 113/113 tests passed。
- catalog 38 entries。
- GeoSite dry-run 5,646 metadata entries；GeoIP dry-run 33 metadata entries。
- Artifact 18331251832，360,892 bytes。
- 对应 CI 日志未见 ERROR、Traceback 或测试失败。

### B. Potaroo + 五大 RIR ASN live validation：44 次历史失败

主要根因类别：
1. 真实 RIR 文件与早期假设不同：空 country code、空日期、空 header 日期、未知日期哨兵 00000000、format version 2.3、AFRINIC UTC offset 表达。
2. AFRINIC 官方端点 TLS 握手超时，需要按策略回退到 APNIC mirror，并准确记录 canonical URL、实际 URL 和 fallback attempt provenance。
3. Potaroo HTML 页面记录边界、重复 ASN anchor/文本、组织描述中嵌入 ASN token 等解析边界问题。
4. ASN 关联逻辑需要识别 assigned-anycast，并且不能把未知国家代码错误推断成冲突或地理归属。

修复原则：
- 对真实数据差异进行显式兼容，不伪造国家代码、不补写未知日期。
- 保留 null / unknown 语义；只有非 null 的登记国家代码参与冲突比较。
- Potaroo 按 HTML 行/记录边界解析，只从记录起始位置提取 ASN；相同记录去重，真正冲突重复仍拒绝。
- 镜像回退必须保留原始请求 URL、实际使用 URL 和尝试结果。

最终验收：
- Run 52964488352 / Job 163985121808：completed / success。
- 离线回归测试 7/7。
- Potaroo 123,827 unique ASN；五大 RIR 118,112 ASN allocation records。
- matched 123,813；not-found 14；country conflict 0。
- AFRINIC、APNIC、ARIN、LACNIC、RIPE NCC 均完成解析；AFRINIC 主端点 TLS timeout 后使用 APNIC mirror，日志保留该事实。
- 只做临时下载、解析和关联；原始 RIR 文件、逐 ASN 明细未上传或长期保留。
- **该技术验证不代表 Potaroo 或五大 RIR 的数据再分发许可获批**；六项来源继续 review / metadata-only。

### C. DB-IP Country Lite 受控校验：2 次历史失败

主要根因已在既有日志中完整记录：
- 早期将 DB-IP 官方 MD5/SHA1 用于 gzip 传输文件比较；官方摘要实际对应解压后的 MMDB payload。
- Manifest checksum scope、Schema 字段和 sha256_status 状态曾在分步提交时出现短暂不一致。
- Step Summary 的 shell 引号/反引号曾产生 command-not-found 诊断噪声，后续修正。

最终验收：
- Run 52964488289 / Job 163985121941：completed / success。
- gzip 完整性校验通过；官方 MD5/SHA1 针对解压后的 MMDB payload 比较；计算并记录 gzip 与 payload 摘要。
- Artifact 18329532016，613 bytes，为验证证据，不是数据库文件。
- 原始数据库在 runner 临时目录使用后清理；公开分发仍关闭，CC BY 4.0 attribution obligations 仍须在所有目标渠道落实。

## 三、关联仓库 CI 核验（2027-01-01 复核）

- Database：共 67 次 Actions runs：49 success / 18 historical failure / 0 in_progress。Build canonical GeoSite candidate snapshot 11（7/4）；Validate Database manifest 33（26/7）；Audit MetaCubeX GeoSite generator config dependencies 4（3/1）；Parse pinned v2fly GeoSite rules 8（4/4）；Parse pinned sing-geosite SRS snapshots 4（3/1）；Validate GeoSite label index 7（6/1）。最新全量候选构建 Run 53088664433 / Job 164394881169 completed / success，99/99 tests；最新 manifest Run 53088664322 success。Database main HEAD（文档同步前）为 49f3f17f462483793ebfa51f5c8e6069ee46c920。Run 53088664433 生成 2,032 条 mapping review queue，exact-set 1,401 / partial 521 / disjoint 110，全部 pending，approved=0。18 次历史失败均已记录根因和修复闭环。
- Rules：共 2 次运行，1 次失败、1 次成功。失败 Run 52959052498 的合成 fixture 漏登记 web/geoip-lookup-page target；生成器正确失败关闭。修复后 Run 52959293437 / Job 163967912994 success，7/7 tests，sidecar 生成成功。当前 Rules main HEAD 383e9fb2443684f62b0005c80c51d804f397e0b2。
- Rules 的通过仅覆盖合成 fixture 和 attribution sidecar，不代表真实 DB-IP 署名已注入客户端产物，也不代表 Egern 适配器或 Raw 分发已实现。

## 四、当前状态与剩余风险

1. 截至本次审计，Source 八个 workflow 的最新运行均为 success；Database 与 Rules 的最新运行也为 success。
2. 外部快照专用 CI Run 52971563866 验证的 Source 代码提交为 68e6f0cbb3d6e1cb505ced1cd011ffb8cab516a2；随后仅追加审计报告、开发日志与开发计划文档。Source 最新 manifest CI Run 52975816195 的 head SHA 为 21f8dcd37411fce215503002560c2ec1c7ce83a8；最新 GeoSite coverage CI Run 52973165702 的 head SHA 为 f28fe53f077b5faa25892785e85f4aee0c5c786a；最新 immutable manifest publisher Run 52975867069 的 workflow head SHA 为 0e9b12a2b2f4abbfbeacb7c519039f4dbbcdd607。文档报告与日志随后继续提交，因此 workflow head SHA 不等于当前 main HEAD。
3. 仍有非阻断依赖弃用警告：actions/checkout@v4、actions/setup-python@v5、actions/upload-artifact@v4 的 Node.js 20 runtime 警告，以及 Node punycode、url.parse deprecation。它们不是本轮 87 次失败的根因，但应在后续单独升级并验证。
4. 外部 RIR/Potaroo 数据许可仍未批准；live validation 不等于允许归档、长期留存、衍生数据库或公开分发。
5. DB-IP Lite 的真实文件完整性验证已成功，但 attribution obligation 未贯通所有客户端/网页输出前仍不得公开分发。
6. 所有历史失败 run 均保留，不删除、不伪装成功；后续以修复后的新 run 和当前分支状态作为验收依据。

## 五、后续动作

- [x] 读取 Source 全部 238 次 Actions runs 并按 workflow 统计。
- [x] 读取关联 Database、Rules 的全部 Actions runs。
- [x] 读取代表性失败 job logs，核对根因、修复提交和后续成功 run。
- [x] 重新核验三个仓库 main HEAD 与各工作流最新结果。
- [ ] 单独规划并升级 Node.js 24 兼容的 GitHub Actions 依赖，消除弃用警告。
- [x] 完成 GeoSite 全标签名称覆盖审计，新增每周工作流、4 项离线测试和可下载 JSON/Markdown 报告；Run 52973165702 success。
- [ ] 继续 Source 上游许可审查与新增来源的可复现采集自动化；未批准来源继续保持 review / metadata-only。
- [ ] Database 真实 Source manifest ingestion 尚未实现；Rules 客户端适配器、Egern 语法测试和 Raw 分发尚未实现。

### D. 新增外部 GeoSite 快照完整性与更新检测：3 次历史失败、1 次成功

新增 workflow：Validate licensed external GeoSite snapshots，按周运行，并支持手动触发及相关文件变更触发。它不自动改写或升级固定快照，而是从 catalog 读取已批准 source 的固定 commit，重新取回上游文件，逐字节核验归档文件、Git blob SHA、SHA256、size、LICENSE 原文、许可证摘要、file-level manifests 与 notice；另检查上游分支 HEAD 是否出现新 commit。发现更新时只输出 UPDATE REVIEW REQUIRED，不自动采集或批准新版本。

覆盖四个已批准来源，共 10 个原始文件：dnsmasq-china-list 3、GFWList 1、WindowsSpyBlocker 3、MetaCubeX 自有 GPL-3.0 配置/补丁 3。

失败与修复：
- Run 52971265579（run 1）、52971294269（run 2）、52971401927（run 3）均失败于 WindowsSpyBlocker LICENSE 的 SHA256 元数据不匹配。前两次尝试的摘要从文本渲染结果计算，未保留文件原始字节的精确换行/编码；第三次仍沿用不正确的文本摘要。上游 LICENSE 与仓库归档字节一致，Git blob SHA 和 size 正常，问题仅在 source-level UPSTREAM_MANIFEST.license_sha256。
- 使用 GitHub Contents API 的 base64 原始字节读取文件，解码后独立计算 SHA256，得到精确值 2f39b073aeaa8761f239f5b598d8b08acb3188153b2a8c7aa8b10f03a4d74bc3；更新 WindowsSpyBlocker UPSTREAM_MANIFEST。另将 MetaCubeX UPSTREAM_MANIFEST 的文件行字段从历史别名 blob/sha/size 统一为 git_blob_sha/sha256/size_bytes，便于统一校验。
- Run 52971563866 / Job 164008555417：completed / success；3/3 contract tests；4 个来源全部通过；10 个文件、四份 LICENSE、file-level manifests 和 attribution notice 均通过逐字节/摘要校验。四个上游 master 分支 HEAD 均仍等于当前固定 commit，没有发现待人工审查的新版本。

当前工作流只负责固定快照的可复现性验证与上游变更提示，不代表自动更新已启用。新 commit 必须先重新审查许可和数据路径，再人工更新 catalog、source snapshot 和 file-level manifests。


### E. GeoSite 标签覆盖审计：4 次失败、1 次成功

新增工具 `tools/audit_geosite_coverage.py`、测试 `tests/test_geosite_coverage_audit.py` 和每周工作流 `.github/workflows/audit-geosite-coverage.yml`。工作流读取固定 commit 的 Git Trees 和 MetaCubeX 两份 YAML 配置，只做标签名、路径和 Git blob identity 比较；不下载或合并所有域名规则。

审计结果：v2fly 1,572 个基础标签；sing-geosite stable / unstable 各 2,032 个 SRS 文件、1,569 个基础标签和 463 个属性变体。v2fly 与 sing stable 同名 1,569 个，v2fly 独有 kingdee、nfnews、xinhua 三个，sing 独有零个。sing 属性分布为 @cn 157、@ads 135、@telemetry 109、@!cn 62。stable / unstable 具有 2,032 个共同路径，但 2,032 个 Git blob 全部不同。

MetaCubeX geosite.yaml 有 12 个键、geosite-lite.yaml 有 24 个键，去重后 34 个；与 v2fly 标签同名 21 个，未同名 13 个。配置键是生成规则名称，不等于上游标签语义。xishang0128/rules、XIU2/TrackersListCollection 及 MetaCubeX 编译产物继续 review，不得因 MetaCubeX 仓库 GPL-3.0 而扩大数据授权范围。

真实 CI 失败及修复：
- Run 52972871574（audit）与 52972865119（manifest）：初版 YAML 键名正则只按缩进匹配，错误捕获其他根级区块下的键；测试发现解析器没有限定 `rules:` 区块。
- Run 52972952538（audit）与 52972952449（manifest）：只调整缩进正则仍未解决区块上下文问题；改为显式跟踪顶层 `rules:` 区块，只提取其下两空格缩进的规则键。
- Run 52973064731 与 52973093255（audit）：离线测试通过，但外部 GitHub API 请求返回 401。根因是工作流把错误转义的 GITHUB_TOKEN 表达式传入公开上游请求；删除该环境变量，改为匿名只读访问公开 GitHub API，避免无效凭证覆盖匿名访问。
- Run 52973165702 / Job 164013861323：completed / success；4/4 离线测试通过；固定上游读取成功；报告生成并上传 artifact 18332782259（16,313 bytes，保留 90 天）。
- 随后 Run 52973093205 的完整 manifest workflow success，120/120 测试通过，确认新增测试没有破坏 Source 原有测试。

报告文件：`reports/GEOSITE_LABEL_COVERAGE.md` 和 `reports/geosite-label-coverage-summary.json`；完整标签列表及细节 JSON 在 Actions artifact。报告明确标注名称比较不等于语义等价，也不改变任何来源的许可证状态。



### F. 不可变 GeoSite file-level Manifest 发布：2 次运行、全部成功

新增 `.github/workflows/publish-geosite-file-manifests.yml`，在 Validate source manifests 成功后读取当前 main 的固定 Source catalog，重新构建 file-level JSONL，并按 `source_id@commit_sha.jsonl` 发布到 `manifests/generated/geosite/`。发布器对已有版本检查稳定字段（忽略仅表示生成时间的 captured_at）；若同一固定版本内容身份发生变化则失败关闭，不覆盖旧清单。

- Run 52975864361 / Job 164022824089 success：首次发布 7 个不可变 JSONL，合计 5,646 条记录；v2fly 1,572、sing stable 2,032、sing unstable 2,032，其他四个已批准外部输入 10 条。
- Run 52975867069 / Job 164023035128 success：第二次运行确认 7 个版本均 unchanged，0 个覆盖写入；验证重复运行不会因 captured_at 改变而改写固定版本。
- 这些 JSONL 是文件级元数据，含上游 commit、source path、Git blob SHA、许可证状态和 collection policy；不包含规则文件原文，不伪造内容 SHA256。
- Database 已通过 Raw URL 消费其中三份主干标签清单，完成 5,636 条 metadata-only 标签索引导入，详见 Database DEVELOPMENT_LOG.md 与 Run 52976238093。

本轮 Source 新增 4 次 Actions runs（2 次 Validate source manifests、2 次 publisher），全部 success；Source 总量更新为 238 次，142 success、96 historical failure。当前 Source main HEAD 在文档同步前为 c6ea9d6c10ac55e71b1a3b2e2e0dbab33131f80b；后续文档提交会继续推进 HEAD，CI head SHA 与 main HEAD 不应混淆。


## 2027-01-01 三仓库复核补充
- Source main HEAD：\`01ee1ce13b483a5b9c0458e11b367379bab6fc39\`；238 total / 142 success / 96 historical failure。八个 workflow 各自最新 run 均 success。
- Database main HEAD（本轮同步前）：\`8f3a0a132c576eb30fbf457e4ae584344d6aa65c\`；63 total / 45 success / 18 historical failure。最新 Build canonical GeoSite candidate Run 52990324520 success，latest manifest Run 52990324486 success。
- Rules main HEAD：\`383e9fb2443684f62b0005c80c51d804f397e0b2\`；2 total / 1 success / 1 historical failure。最新 attribution workflow Run 52959293437 success。
- Database 最新 pipeline：383,330 inputs -> 251,107 canonical candidates；102,193 cross-source exact candidate groups；2,032 mapping candidates，全部待审，approved=0、public export=false。
- 本报告此前“Database 仅 1 次运行”的旧统计已由后续 67 次完整统计替代；早期数字不再代表当前总量。


### 2027-01-01 追加：mapping review queue CI 当前状态
- Database main HEAD：\`49f3f17f462483793ebfa51f5c8e6069ee46c920\`。
- Database Actions 当前 67 次：49 success / 18 historical failure / 0 in_progress。
- Validate Database manifest Run 53088664322 success。
- Build canonical GeoSite candidate Run 53088664433 / Job 164394881169 completed / success；99/99 tests，完整 v2fly / sing / canonicalization / mapping / review queue pipeline 全部成功；Artifact 18380389283，22,730,087 bytes。
- 所有 67 次 run 均已完成；历史 18 次失败保留，最新两个 run 均 success。


### 2027-01-01 最终计数复核修正
- Database 在本轮 mapping review queue CI 后的总 Actions 数为 67，而非中间运行快照中的 65：新增 53087818447 / 53087818452 和 53088664322 / 53088664433 共 4 次 success。
- 最终 Database 计数：67 total / 49 success / 18 historical failure / 0 in_progress。
- Build canonical workflow：11 total / 7 success / 4 failure；Validate Database manifest：33 total / 26 success / 7 failure；其他四个 workflow 的历史计数不变。
- 最新 Build Run 53088664433 success，99/99 tests；最新 manifest Run 53088664322 success。

## 2027-01-02：钉版合并 push failure 定性与治理（Source）

- Collect sing-geosite Run 53190638918：回推 non-fast-forward 拒绝（未 pull --rebase 即 push）。
- Verify ipverse Run 53190638944：rebase 时 DEVELOPMENT_LOG.md/DEVELOPMENT_PLAN.md 追加冲突。
- Collect ipverse Run 53190638844：`immutable snapshot already exists; refusing overwrite`，一次性钉版采集被重跑触发不可变守卫。
- Publish ipverse Run 53190983074：上游 collect failure 后 publish 未判 conclusion 仍运行，提取 archive 失败。
- 共同根因：钉版合并改动全部 workflow 文件，paths 含自身文件导致全批一次性/回推 workflow 并发回推 main；既有 concurrency 组为每 workflow 独立组，跨 workflow 不串行。
- 治理：一次性/钉版 workflow 归档为仅 workflow_dispatch（保留证据不删历史）；回推共享 `source-main-writeback` concurrency 组（queue: max）；回推 rebase/push 5 次重试；文档 merge=union；publish 增加 conclusion==success 门禁。详见 DEVELOPMENT_LOG.md 2027-01-02 条目。public_export=false、sing review 隔离不变。
