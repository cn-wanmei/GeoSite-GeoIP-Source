# 上游更新检查（2027-01-02，只报告不升级）

> 结论：v2fly、ipverse 四产品、sing-geosite 两分支**均有新提交**，本项目 pin 全部落后一轮更新。按任务边界**只报告、不升级 pin、不采集、不改数据**；是否升级及升级节奏待用户决策。底线不变：公开导出保持关闭，sing-geosite 保持 review 隔离（新提交不改变其许可证适用范围未确认状态）。

## 检查方法

- 时间：2027-01-02（CST）以 GitHub 连接器 `list_commits` 只读查询各上游默认分支/目标分支最新提交，与本仓库固定 pin（workflow 与 UPSTREAM_MANIFEST/manifest 记录）对比。
- 未下载数据、未运行采集器、未修改任何 pin 或 manifest。

## 结果

### v2fly/domain-list-community（MIT，approved）

| 项 | 值 |
|---|---|
| 本项目 pin | `a54b319844636541ebe75d7b0d35cf390cd631a6`（2026-12-31T06:32:24Z，Add more cn domains (#4594)） |
| 上游最新 | `6b562c47662274fd1c274e0ff6add469d31e3d14`（2027-01-01T04:33:55Z，category-public-tracker: add opentor.org (#4597)） |
| 差距 | pin 之后新增 2 个提交（`0630bc5add4855e5565b08ecc986ff6903164420` add f6 company (#4596)、`6b562c47…` (#4597)），均为数据增补 |

### ipverse 四产品（CC0 编译产品，approved）

四仓库均于 2027-01-01T02:32–02:33Z 发布新一轮 `Update 20270101-0232`，各比 pin 前进 1 个提交：

| 产品 | 本项目 pin | 上游最新 |
|---|---|---|
| as-ip-blocks | `5e04faf85910a460da324ac2fae514f890fc7d22`（2026-12-31） | `40ffa5748c259b53601693136b2c0c2edeab875e`（2027-01-01） |
| as-metadata | `88e788704a02e73521e64e092fc576ba3fd24787`（2026-12-31） | `9559136c58f952ffdb49409b60df0b61d646746a`（2027-01-01） |
| country-ip-blocks | `69be18f77c1e71c7875682ed4cd3702bb324109a`（2026-12-31） | `fb7e0ec0b31775074eb1c5c6e663561a657ce99c`（2027-01-01） |
| geo-ip-blocks | `3111af18fd633592809f0610378d726c6c9f7bc1`（2026-12-31） | `30183ebfa7696511c2cb0f0516def6d171176695`（2027-01-01） |

### SagerNet/sing-geosite（GPL-3.0-or-later，license_status=review 隔离）

| 分支 | 本项目 pin | 上游最新 |
|---|---|---|
| rule-set（stable） | `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`（2026-12-31 采集） | `7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9`（2027-01-01T05:58:36Z，Update rule-set） |
| rule-set-unstable | `8faf00604aab4e74f42767c5d8a221d75e1c47c6`（2026-12-31 采集） | `2d2ed8f6def9c5f8b125098806f66ead18343435`（2027-01-01T05:58:38Z，Update rule-set） |
| main（LICENSE 证据） | `dd64ae0ebf2ee69166c0510042b3e96c085f27df`（2024-09-12） | 同 pin，无新提交 |

两数据分支仍为单提交孤儿分支形态（每轮 force-push 新根提交），新提交不含 LICENSE，许可证适用范围仍未确认，继续 review 隔离，不得进入公开分发。

## 影响与建议（待用户决策）

1. 三上游均为高频数据更新（v2fly 每日多次、ipverse/sing 每日一轮），pin 落后一轮属常态；当前 snapshot 与 mapping 批准链绑定现有 pin，**升级 pin 将使 canonical/evidence/mapping 批准需重新验证**，不得只换 pin 不复核。
2. 建议把上游升级作为独立批次决策：批准后按 Source 采集 → Database canonical 重建 → evidence/mapping 复核（分类可能变化）→ snapshot 重建 → Rules 产物重生成的全链执行，并记录新旧计数差异；sing 升级不改变 review 隔离与公开导出关闭。
3. 在用户决策前维持现有 pin，项目内部产物与已批准 mapping 不受本次检查影响。
