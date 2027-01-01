# 上游许可证与再分发政策

## 状态定义

- `approved`：已取得足够证据，允许按记录的条件使用和再分发。
- `restricted`：允许范围受限，必须执行明确限制。
- `review`：授权证据不足或存在第三方来源疑点，隔离待审。
- `blocked`：明确禁止拟议的再分发方式。

## 审查原则

1. 仓库代码许可证不自动覆盖其中所有数据。
2. 必须核对 LICENSE、README、数据来源说明、生成脚本和第三方数据声明。
3. 保留署名、版权声明、许可证副本及来源链接。
4. 无法确认授权时默认 review，不以“公开可下载”推定可再分发。
5. 对商业数据库和带使用限制的 GeoIP 数据进行单独审查。

## 发布门禁

只有状态满足项目策略且署名材料齐全的数据，才能进入公开发布链路。状态变化必须记录证据、审查人/流程、时间和理由。


## sing-geosite 固定分支快照特别说明（2027-01-01）

- stable 数据快照：rule-set commit `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`。
- unstable 数据快照：rule-set-unstable commit `8faf00604aab4e74f42767c5d8a221d75e1c47c6`。
- 两个数据 commit 均为无父提交的 root commit，快照本身不含 LICENSE。
- GPL-3.0-or-later LICENSE 来自 main commit `dd64ae0ebf2ee69166c0510042b3e96c085f27df`，单独保留其文本、SHA256、Git blob SHA 和 URL。
- 用户接受按上游开源许可证分发的一般原则，但未找到对该 repository-level GPL 明确适用于两个独立分支快照的单独确认。因此 stable/unstable 当前 `license_status=review`，不得标为 approved，不得进入公开分发。
- 复制 LICENSE 是许可证证据保全，不等于证明其对无共同历史的分支快照具有追溯适用性。需要后续通过上游明确说明、历史文档或权利人确认解决。

## 本仓库代码许可证（2027-01-02）

根目录 `LICENSE` 为 MIT（Copyright cn-wanmei），仅覆盖本仓库自有代码与文档，不重新许可任何归档上游数据；review/restricted 数据不因该文件获得额外权利。下游状态：Database mapping active 1,987、pending 45，内部合并 snapshot 190,553 条（public_export=false），公开导出保持关闭。
