# Source 存储决策包（只决策，不迁移）

> 状态：决策包（2027-01-02）；**五项已按推荐采纳并落地登记与
> 门禁（2027-01-02），见 `docs/STORAGE_POLICY.md`。** 采纳只落
> 地分层记录、Release 限 approved 策略、manifest `storage`
> 字段与 Git 停新增门禁；**不迁移存量字节、不删除数据、不改写
> 历史、不开启公开导出**，Release 试点与私有存储选型仍须独立
> 批准/PR。本文件保留为决策依据与量化记录。
>
> 底线重申：review/restricted 数据不得进入公开分发；
> `public_export=false` 不是访问控制，公开仓库中的任何内容
> 都应视为已公开；技术上可存不等于许可证允许存/分发；
> RIR 注册国家不得冒充真实 IP 地理位置。

## 1. 现状量化（远端 main `c58065a` 核对，2027-01-02）

### 1.1 已入 Git 的原始归档

| 来源 | 文件数 | 字节数 | 许可证状态 |
|---|---:|---:|---|
| v2fly/domain-list-community `data/` | 1,572 | 835,107 | MIT，approved |
| sing-geosite stable SRS | 2,032 | 1,150,310 | GPL-3.0-or-later，**review 隔离** |
| sing-geosite unstable SRS | 2,032 | 1,150,309 | GPL-3.0-or-later，**review 隔离** |
| dnsmasq-china-list / gfwlist / WindowsSpyBlocker / MetaCubeX 配置等 | 10 | 约 4,107,444 | 各自许可证，approved |
| GeoSite 小计 | 5,646 | 7,243,170 | — |
| ipverse/as-ip-blocks | 293,337 | 58,982,501 | CC0-1.0，approved |
| ipverse/as-metadata（`as.json` 72,698,436 + `as.csv` 6,297,901） | 2 | 78,996,337 | CC0-1.0，approved |
| ipverse/country-ip-blocks | 708 | 8,736,648 | CC0-1.0，approved |
| ipverse/geo-ip-blocks | 759 | 25,317,274 | CC0-1.0，approved |
| ipverse 小计 | 294,806 | 172,032,760 | — |
| **原始归档合计** | **300,452** | **约 179,275,930（约 171 MiB）** | — |

另有 file-level manifests 合计 55,903,475 bytes（约 53 MiB，
其中 as-ip-blocks manifest 55,626,688 bytes），与
`manifests/upstream-sources.json`（source-level 登记）、
`schemas/source-manifest.schema.json` 构成现有 manifest 体系。
内部 snapshot（Database 侧，约 1.35 GB）不入 Git。

### 1.2 压力点

1. **文件数而非单文件体积是主压力**：ipverse 占文件数
   98%、字节数 96%。293,337 个 as-ip-blocks 小文件使
   clone/checkout、tree 遍历、CI 稀疏检出、连接器批量写入
   （push_files 单次文件数/体积上限）都变慢或不可行。
2. **单文件逼近上限**：`as.json` 72,698,436 bytes 已超过
   GitHub 普通 Git 50 MiB 警告线（100 MiB 阻止）；上游
   若继续增长，某次刷新可能直接被拒推。
3. **仓库体积建议**：GitHub 官方文档建议仓库理想小于
   1 GB、强烈建议小于 5 GB；单次 push 上限 2 GiB。
   当前约 171 MiB 原始数据 + 53 MiB manifest 尚在建议
   范围内，但**历史只增不减**：每次全量刷新新增的 blob
   永久留在历史中，删除当前树文件不回收历史体积。
4. **增长情景估算**（标注为估算，非实测；Git 对文本
   JSON 有 delta 压缩，实际增量小于原始字节，但 tree/
   index 开销随文件数增长）：若 ipverse 每月全量刷新
   一次、每轮字节变更率分别为 10% / 50% / 100%，
   一年新增原始字节量级约 206 MB / 1.03 GB / 2.06 GB，
   2–5 年内将触及 1–5 GB 建议区间；且每轮 29 万文件
   的采集校验（SHA256 + Git blob SHA）与推送本身已是
   运维负担（已有采集器在 Actions 内完成、连接器无法
   逐文件入仓的先例）。
5. **公开性**：本仓库为公开仓库，入仓即公开。sing SRS
   虽标 review 隔离、不入任何产物，但字节已在公开树中；
   历史无法抹除，后续方案只能阻止新增暴露，不能追溯
   消除。review/restricted 的**新**数据不得再以任何
   公开形态（Git / 公开 Release / 公开 LFS / 公开
   artifact）存放。

## 2. 决策原则（不可谈判项）

1. **许可证隔离优先于便利**：review/restricted/blocked
   数据不得进入公开仓库、公开 Release、公开 artifact
   或任何公开可达的外部存储。
2. **manifest 是契约，存储是实现**：无论字节存在哪里，
   file-level manifest 必须绑定 source_id、上游
   commit/blob SHA、SHA256、大小、许可证状态、留存/
   删除义务；存储位置只是 manifest 中的定位字段，
   可替换而不改数据身份。
3. **不可变与可验证**：已采集快照不覆盖；新版本新
   snapshot；取回时逐文件校验 SHA256，校验失败
   fail-closed。受合同删除义务约束的数据（如
   GeoLite2 类，当前 restricted、仅登记元数据）服从
   其专项删除机制，不受通用不可变策略覆盖。
4. **公开导出与存储解耦**：选定外部存储不等于允许
   公开分发；公开导出继续关闭，须用户单独批准。
5. **可退出**：方案须支持完整导出与校验后迁移到另一
   存储，不被单一厂商格式锁定；manifest 与哈希链在
   仓库内保留。

## 3. 方案对比

### A. 维持 Git 仓库内归档（现状）

- 适用：小体量 approved 来源（v2fly、sing SRS 等，
  合计约 7 MB）。
- 成本：零新增费用；运维最简单、可审计、Raw 可达。
- 风险：仓库历史单调膨胀；29 万文件级数据每轮刷新
  成本高；`as.json` 类大文件逼近 100 MiB 阻止线；
  公开仓即公开，review 数据无隔离空间。
- 回滚：不适用（无变更）。但拖延越久，未来迁移时
  历史体积越大、回滚窗口越窄。

### B. manifest + 外部存储（GitHub Releases 资产为主）

- 适用：大体量 **approved** 归档包（如 ipverse 四产品
  按产品打包为不可变归档，单资产上限 2 GiB、每
  Release 至多 1,000 资产、总大小/带宽无官方上限）。
- 成本：零存储费用；需打包/校验工具与 manifest
  locator 字段落地（见 §5）。
- 风险：公开仓 Release 即公开分发——**review/
  restricted 严禁**；资产可被有写权限者替换/删除，
  必须靠 manifest SHA256 校验兜底（校验失败
  fail-closed）；Release 不在工作树内，Database 需
  新增取回层（见 §6）。注意 ipverse（CC0）字节
  现已在公开 Git 树中，移至公开 Release 不新增
  暴露面，但仍属用户决策。
- 回滚：迁移期双写/双读，Git 内副本在验证完成前
  不删除；回滚 = manifest locator 指回 Git 路径，
  无数据损失。删除 Git 副本与历史改写是另一步，
  须单独批准（见 §7 步骤 5）。

### C. Git LFS

- 适用：确需随仓分发的大文件 approved 数据（个案）。
- 成本：免费档 10 GiB 存储 + 10 GiB/月带宽（Free/
  Pro），超额计量计费；每次 clone/CI 拉取计入仓库
  所有者带宽；每版本全量新副本。
- 风险：不解决文件数问题（29 万指针文件仍在树中）；
  公开仓 LFS 对象同样公开，不解决隔离；带宽配额
  耗尽时 LFS 被阻断，CI 会 fail；Pages 不可用。
- 回滚：LFS 对象迁回普通 Git 需历史改写，成本高。
- 结论：**不推荐作主归档**；仅个案评估。

### D. 分仓归档（独立 archive 仓库）

- 适用：把大体量数据移入单独仓库（公开或私有），
  Source 主仓只留代码/manifest/小体量数据。
- 成本：零费用（GitHub 内）；需跨仓 pin 与权限治理。
- 风险：只是把膨胀搬家，archive 仓仍受 1–5 GB 建议
  与文件数性能约束；私有 archive 仓可隔离 review
  数据，但连接器/App 安装范围、CI 跨仓凭证需另行
  配置；跨仓一致性靠 manifest 哈希链维系。
- 回滚：数据仍在 Git 内，回滚 = pin 指回原仓；
  但两仓历史分叉后合并成本上升。

### E. 私有对象存储（S3/R2 等，私有桶 + 签名 URL）

- 适用：review/restricted 隔离归档、内部 snapshot、
  受删除义务约束的数据。
- 成本：按量付费（当前体量下月费量级低，但须用户
  批准选型与费用上限）；需账号/密钥治理、备份与
  退出演练；密钥不得入仓，走安全存储。
- 风险：厂商锁定与费用失控（靠生命周期策略+预算
  告警缓解）；访问控制配置错误即暴露（须实测未授权
  拒绝证据）；CI 取回需短时效签名 URL 或 OIDC，
  增加流水线复杂度。
- 回滚：对象存储为标准 S3 API 时可整桶导出校验后
  迁出；manifest locator 可指回 Git/Release。

### F. Actions artifact（仅短期传递，非归档）

- 公开仓库 artifact 最长保留 90 天且可公开下载
  （需登录）；只适合 CI 内部传递（如 snapshot），
  manifest 副本可延长保留，内容本体不依赖其归档。

## 4. 推荐方案（已采纳，见 STORAGE_POLICY.md）

**分层存储，manifest 统一登记（B + E 为主，A 维持
小体量，D 不采用，C 不作主归档，F 仅传递）：**

1. **公开 Source 仓库**：保留代码、schema、manifest
   （哈希/计数/许可证状态）、小体量 approved 原始
   文件（v2fly 等）与文档。review/restricted 只登记
   元数据，不存新内容；存量 sing SRS 如实登记历史，
   不擅自删除。
2. **大体量 approved 归档**（ipverse 四产品及后续
   同类）：GitHub Releases 不可变资产包（方案 B），
   按 source_id + 上游 commit 命名版本标签，manifest
   绑定 SHA256；含 review 成分的包严禁上公开
   Release。
3. **review/restricted 与内部 snapshot**：私有对象
   存储（方案 E，私有桶、最小权限、短时效签名 URL、
   生命周期删除策略对应合同义务）；在用户批准选型
   与费用前，维持现状（metadata-only / 本地内部
   存储），不先行迁入任何公开形态。
4. **不推荐** Git LFS 主归档（C）与分仓归档（D）：
   前者不解决文件数与隔离、带宽计费对 CI 不友好；
   后者只是搬家且增加跨仓治理。

## 5. manifest 扩展字段（已落地：schema/catalog 1.1.0）

在现有 source-manifest schema 上以 minor 版本增加
可选 `storage` 对象（向后兼容，旧 manifest 不失效）：

- `storage.kind`：`git` / `github-release` /
  `actions-artifact` / `object-storage` / `metadata-only`
- `storage.locator`：仓库相对路径、Release 标签+资产
  名、或对象键（不得含密钥、签名参数或内部绝对路径）
- `storage.visibility`：`public` / `private`
- `storage.retention`：保留期限与删除义务引用
- 校验规则：`license_review.status` 为
  review/restricted/blocked 时，`visibility` 必须为
  `private` 或 `metadata-only`，否则校验失败；
  `public_export_allowed=false` 时禁止新增
  `visibility=public` 登记（存量如实登记并标注历史）。

## 6. 对 Database pin / CI 的影响

- 现状 pin：Database 内部 snapshot 绑定 Source 数据
  commit `750735a`；备好的 snapshot CI workflow 固定
  pin Source `c58065a`、稀疏 checkout 不含 sing、
  dispatch 不可改 pin、上传前硬断言
  `public_export=false`（workflow 落地仍受 403
  权限阻塞，与本决策包无关、不在此解决）。
- 迁移后 pin 语义不变、载体变化：Database 的输入
  身份仍由 manifest 哈希链（source_id + 上游 commit
  + 逐文件 SHA256）定义；Source commit pin 退化为
  「manifest 版本 pin」，数据字节经取回层按 locator
  拉取并逐文件校验，校验失败 fail-closed、保留
  上一版 snapshot。
- CI 影响：稀疏 checkout 可进一步缩小（不再拉
  29 万文件）；新增 Release/对象存储取回步骤需
  缓存（以归档包 SHA256 为缓存键）、重试与离线
  兜底（上一版 artifact/manifest）；私有存储取回
  需 OIDC/短时效签名，密钥不入仓；CI 时长与带宽
  预计下降，但须以迁移演练实测为准，不预先宣称。
- 兼容期：取回层须双读（Git 路径与外部 locator
  并存），Database pin 更新走独立 PR 并附计数/
  哈希对账（与阶段 1 对账口径一致：294,806 文件、
  1,828,696 校验记录等），对账不过不切换。

## 7. 迁移步骤（全部待用户决策后执行，本包不执行）

0. **决策**：用户批准 §4 分层方案、§5 manifest
   扩展、私有存储选型与费用上限（见 §8）。
1. **manifest 先行**：落地 `storage` 字段与校验规则
   （含 review→private/metadata-only 门禁与测试），
   存量数据如实登记 `kind=git`，不搬字节。
2. **试点**：选一个 ipverse 产品（如 country-ip-blocks，
   708 文件）打包上 Release，Database 取回层双读
   试点，逐文件 SHA256 对账 + 计数对账，演练报告
   入 DEVELOPMENT_LOG；回滚路径（locator 指回 Git）
   实测。
3. **扩围**：其余 ipverse 产品与后续大体量 approved
   来源按同一流程迁移；每批独立 PR、独立对账。
4. **私有存储**（如批准）：访问控制实测（未授权
   拒绝证据）、删除义务生命周期先行配置、密钥进
   安全存储，再迁 review/restricted 与内部 snapshot。
5. **Git 瘦身（单独决策）**：是否删除当前树大体量
   副本、是否改写历史回收体积——历史改写会使所有
   既有 pin（`750735a`、`c58065a` 等）失效并影响
   fork/克隆，**默认不改写历史**，仅停止新增膨胀；
   如需改写，须用户单独批准并制定 pin 迁移表。
6. **门禁复核**：全程 `public_export=false` 不变；
   公开树反向扫描（未授权/pending/review 明细）
   通过；公开导出仍须另行批准。

## 8. 决策结果（2027-01-02 按推荐采纳）

1. 采纳分层（B+E 为主，A 维持小体量，F 仅传递；
   C/D 不作主方案）。
2. 接受大体量 approved 公开 Release 形态，限
   `license_status=approved`；含 review 成分者严禁。
3. 私有对象存储暂缓：review/restricted 继续
   metadata-only + 本地内部存储。
4. manifest `storage` 字段按 §5 落地（schema/catalog
   1.1.0，存量登记 kind=git、legacy=true）。
5. Git 只停新增、不删当前树、不改写历史；删除/改写
   须单独批准。

落地细则与门禁见 `docs/STORAGE_POLICY.md`。
