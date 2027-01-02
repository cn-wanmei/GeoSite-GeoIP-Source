# 公开仓库 review/restricted 存量登记（2027-01-02，Claude 审查修复 A 线）

本文件登记本仓库公开树中**实际存在**的 review/restricted 数据存量：计数、位置与
许可证状态。登记不等于放行：下列 review 存量一律不得进入公开分发
（Rules dist / Raw / Release），`license_status=review` 与
`public_distribution_allowed=false` 不变。本轮按用户底线**不删除** sing SRS
存量、不改写 Git 历史；如需处置（迁移私有存储/删除当前树存量）须用户单独决策。

核对基准：远端 main `1ba91ede2674a31660bcb3726b60d8afecf4e988`，经 GitHub API
逐目录树核对（2027-01-02）。

## 1. sing-geosite SRS 存量（review，公开树实际存在）

| 来源 | 位置 | SRS 文件数 | 目录总字节 | 存量 pin | 当前 catalog pin | license_status |
|---|---|---:|---:|---|---|---|
| geosite.sagernet.sing-geosite-stable | `sources/geosite/sagernet/sing-geosite/rule-set/` | 2,032 | 1,613,087 | `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`（旧 pin，legacy） | `7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9` | review |
| geosite.sagernet.sing-geosite-unstable | `sources/geosite/sagernet/sing-geosite/rule-set-unstable/` | 2,032 | 1,613,106 | `8faf00604aab4e74f42767c5d8a221d75e1c47c6`（旧 pin，legacy） | `2d2ed8f6def9c5f8b125098806f66ead18343435` | review |

- 合计 **4,064 个 `.srs`**；每目录另含 `LICENSE`（674 B）、
  `UPSTREAM_MANIFEST.json`（stable 461,658 B / unstable 461,669 B）、
  `UPSTREAM_NOTICE.md`（445 B / 454 B），目录 blob 总数各 2,035。
- 清单指纹（`path + git_blob_sha + size` 逐行排序后 SHA256）：
  stable `f78004a0adc48a177ce8ac8f551d64b25814fb78b868c3de857421a03c9f6c98`；
  unstable `c5916982927beab1c8d33b0acdf07da630d5874fd9dff0186b4ef3a2f4563b21`。
- 许可证：仓库级 GPL-3.0-or-later（LICENSE 固定于 main
  `dd64ae0ebf2ee69166c0510042b3e96c085f27df`）；两个数据快照为无父 root commit
  且不含 LICENSE，GPL 对孤儿分支快照的适用性未获单独确认，故保持
  `license_status=review`（见 `docs/LICENSE_POLICY.md` 特别说明）。
- **登记口径澄清**：`manifests/upstream-sources.json` 中两来源
  `storage.kind=metadata-only / visibility=private` 指**当前 pin 的新快照内容**
  只做元数据登记、内部归档；公开树中的 SRS 是存储政策（2027-01-02）之前的
  **旧 pin legacy 快照**，按「Git 只停新增、不改写历史」保留未动。它仍是公开
  可读的 review 数据，不得因 catalog 的 metadata-only 字样误读为「公开树无
  sing 数据」。

## 2. sing 相关 manifest 存量（元数据，非规则值）

`manifests/generated/geosite/` 下 6 个 sing 文件级 manifest（路径/哈希/大小/
许可证状态等元数据，不含规则 matcher 值）：

| 文件 | 字节 |
|---|---:|
| `geosite.sagernet.sing-geosite-stable@5bc90412….jsonl` | 4,831,885 |
| `geosite.sagernet.sing-geosite-stable@5bc90412….policy-05e673bb….jsonl` | 5,541,053 |
| `geosite.sagernet.sing-geosite-stable@7eae2783….policy-56a0c7ce….jsonl` | 6,043,701 |
| `geosite.sagernet.sing-geosite-unstable@8faf0060….jsonl` | 4,872,525 |
| `geosite.sagernet.sing-geosite-unstable@8faf0060….policy-7afdaa79….jsonl` | 5,581,693 |
| `geosite.sagernet.sing-geosite-unstable@2d2ed8f6….policy-8ad502d5….jsonl` | 6,084,401 |

`manifests/generated/geosite/license-policy-index.json` 中两 sing 来源均为
`license_status=review`、`public_distribution_allowed=false`。

## 3. catalog 全量状态与公开树实际存量对照

`manifests/upstream-sources.json` 共 38 个来源：approved 10、
approved-with-obligations 2（DB-IP CC BY；Loyalsoldier/geoip GEOIP
服务类 CC-BY-SA/GPL+MaxMind，2027-01-02 用户批准纳入，见
docs/GEOIP_SERVICE.md）、review 25、restricted 1（MaxMind GeoLite2）。

- review/restricted 共 26 个来源在 catalog 中均为
  `storage.kind=metadata-only / visibility=private`；经公开树核对，除上文
  sing legacy SRS 与 sing manifest 元数据外，**其余 24 个 review/restricted
  来源无数据文件存量进入公开树**（`sources/` 下仅有 approved 的
  v2fly/felixonmars/gfwlist/crazy-max/metacubex 配置文件、DB-IP
  与 approved-with-obligations 的 Loyalsoldier GEOIP 服务类最新版；
  ipverse 旧 pin Git 树副本 294,818 文件与旧 manifest JSONL 已于
  2027-01-02 经用户批准从当前树移除，当前 pin 只存 Release r2
  资产，Git 只留 summary/试点样本/恢复 manifest，见
  `manifests/ipverse-recovery-manifest.json`；sing legacy SRS 未动）。
- Actions 产物：本仓库未过期产物 186 个，名称均为
  source-file-manifest-dry-run / ipverse / dbip / label-coverage 类，
  无 sing 规则明细产物（Database 侧含 sing 明细的 39 个产物已于本轮删除，
  见 Database DEVELOPMENT_LOG 2027-01-02 条目）。

## 4. 处置与后续

1. 本登记为存量事实源；SRS 计数由 `tests/test_docs_governance.py` 守卫，
   存量变化（新增/删除/迁移）必须同步更新本文件与测试，不得静默漂移。
2. 新 pin 快照继续 metadata-only + 内部归档，公开树只停新增。
3. legacy SRS 是否迁移私有存储或从当前树删除，待用户单独决策；决策前
   保持 review 隔离、不进任何公开分发。Git 历史中的存量无法靠删当前树抹除，
   如实记录、不改写历史。
