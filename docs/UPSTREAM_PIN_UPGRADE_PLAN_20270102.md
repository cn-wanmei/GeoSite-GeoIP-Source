# 上游 pin 升级批次（2027-01-02，用户已批准选项 A 并执行）

> 状态：用户已批准三上游同批次升级（选项 A）+ pending 按推荐处理，并与同批采纳的存储政策协调（sing 新内容 metadata-only+内部归档、ipverse 新快照走 Release 资产）；执行记录见 DEVELOPMENT_LOG 2027-01-02 节。本文件原为
> `docs/UPSTREAM_UPDATE_CHECK_20270102.md` 的后续 diff
> 分析与影响评估摘要；未改任何 pin、未采集、未改数据。
> 底线不变：公开导出保持关闭，sing-geosite 保持
> review 隔离。

## Diff 摘要（pin → 上游最新，只读 compare/tree 对比）

### v2fly/domain-list-community（MIT，approved）

- `a54b3198…` → `6b562c47…`，ahead 2。
- blob 1,585 → 1,585，新增/删除文件 0，变更 3 个
  data 文件，行数 +5/−0 纯增补（category-ru +2、
  category-bank-ru +2、category-public-tracker +1），
  无新标签。LICENSE/README blob 与 pin 相同。

### ipverse 四产品（CC0，approved）

各前进 1 个提交（Update 20270101-0232）：

| 产品 | 文件变更 | 行增/删 | 净 |
|---|---|---|---|
| as-ip-blocks | ≥536（tree API 截断，下限） | +3,167/−3,657 | −490 |
| as-metadata | 2（as.csv/as.json） | +106,836/−106,752 | +84（as.csv 净 +14 行） |
| country-ip-blocks | 66 | +75/−75 | 0 |
| geo-ip-blocks | 550 | +1,379/−4,879 | −3,500（IPv6 聚合收紧为主） |

四产品 LICENSE/README blob 与 pin 相同，无许可证变化；
但 approved 范围限定于 pinned commit，换 pin 须更新
证据 URL 与 attribution 锚点并重新留痕。

### SagerNet/sing-geosite（review 隔离）

- rule-set `5bc90412…` → `7eae2783…`、
  rule-set-unstable `8faf0060…` → `2d2ed8f6…`；
  两分支 blob 均 2,032 → 2,035，新增 3 个标签
  （kingdee、nfnews、xinhua），变更 29 个 .srs，
  删除 0。
- 新 tree 仍不含 LICENSE，main 许可证证据 pin 无变化；
  许可证适用范围仍未确认，继续 review 隔离，
  不得进入公开分发。

## 影响评估

- 换 pin 使下游 canonical/evidence/mapping 批准的输入
  hash 变化，批准须以新输入重跑机器证据并重新留痕；
  实质内容变化的标签约 ≤32 个，逐项复核分类，
  其余按既有批量策略整批重新批准并重新抽样审计。
- 新增 3 个 sing 标签预计进入 pending 队列，
  不自动合并；既有 pending 处置不因升级自动改变。
- snapshot 计数预期：v2fly +5 行、sing 标签 +3、
  as-metadata 净 +14 行、country 前缀净 0、
  geo 前缀净 −3,500、as-ip-blocks 前缀净 −490；
  精确值以升级批次重建对账为准，超预期跳变须归因。
- as-ip-blocks 文件级计数为 API 截断下的下限，
  升级批次内须以全量 tree 复核。

## 回滚方案

- 旧 pin 为不可变 SHA，旧数据/manifest/snapshot 保留，
  升级不删除旧版；snapshot 沿用 staging/原子切换/
  失败保留上一版。
- 回滚逆序：Rules 产物回退 → Database snapshot 切回
  上一版并对 mapping 新批次追加 revoke 记录 →
  Source pin 回退旧 SHA。各仓独立 PR，可单独 revert。
- sing 孤儿分支旧根可能被上游 force-push 覆盖，
  回滚依赖本项目已归档旧快照，升级前须确认归档完整。

## 升级步骤清单（批准后执行）

1. 用户批准批次范围与 cadence（建议周批）。
2. Source 更新 pin 记录（upstream-sources.json、
   UPSTREAM_MANIFEST/NOTICE、collect workflow 与工具
   常量）及许可证证据锚点；sing 保持 review。
3. Source 按新 pin 采集、生成 file-level manifest、
   全量复核 as-ip-blocks 计数，CI 全绿后合并。
4. Database canonical 重建并给出新旧计数对账。
5. evidence/mapping 分类重跑与复核、整批重新批准。
6. snapshot 重建、staging 校验、原子切换。
7. Rules 内部产物重生成与格式校验；公开导出仍关闭。
8. 三仓 DEVELOPMENT_LOG 中文记录新旧 pin、计数差异、
   CI 结果与回滚点。

## 决策选项

- A（推荐）：三上游同一批次升级，之后周 cadence；
  mapping 证据重跑只做一次，v2fly/sing 同步移动。
- B：只升 v2fly+ipverse、sing 暂缓；两侧分叉可能使
  分类翻转，复核成本不降反升。
- C：全部暂缓维持现 pin；差距随每日更新累积。
