# P0 上游数据源首轮审查记录

> 审查日期：2026-12-31  
> 状态：首轮核验完成；P0 总审查未完成  
> 原则：本文件记录仓库与分支快照，不代表所有数据已获公开再分发许可。

## 1. GeoSite 上游

### 1.1 v2fly/domain-list-community

- 仓库：https://github.com/v2fly/domain-list-community
- 默认分支：`master`
- 本次核验提交：`a54b319844636541ebe75d7b0d35cf390cd631a6`
- 提交时间：2026-12-31 06:32:24 UTC
- 数据目录：`data/`
- Git tree：1,592 项；其中 `data/` 下一级标签文件 1,572 个；tree 未截断。
- 仓库元数据许可证：MIT；根目录 `LICENSE` 原文为 MIT License。
- 初步判断：作为 GeoSite 基础标签主干来源；保留原始标签名、文件原文、commit、blob SHA 和计算所得 SHA256。
- 授权状态：`review`。仓库 MIT 声明已核验，但仍需确认数据贡献内容及第三方来源是否均由贡献者授权，不能仅以仓库级许可证替代逐来源 provenance。

### 1.2 SagerNet/sing-geosite

- 仓库：https://github.com/SagerNet/sing-geosite
- 默认分支：`main`；本次 main 提交 `dd64ae0ebf2ee69166c0510042b3e96c085f27df`（2024-09-12），该分支 tree 只有 15 项，未包含规则集。
- 数据分支：`rule-set`，提交 `5bc9041258ec02e28d4a92d26524bdb3cbb3097f`（2026-12-31 05:40:02 UTC），包含 2,032 个 `.srs` 文件。
- 不稳定分支：`rule-set-unstable`，提交 `8faf00604aab4e74f42767c5d8a221d75e1c47c6`（2026-12-31 05:40:04 UTC），包含 2,032 个 `.srs` 文件。
- 根目录 `LICENSE` 原文为 GNU GPL version 3 or later。
- 与 v2fly 的标签名归一化比较：v2fly 1,572 个基础标签；sing `rule-set` 2,032 个规则集；1,569 个同名；v2fly 独有 3 个（`kingdee`、`nfnews`、`xinhua`）；sing 侧额外 463 个名称，其中包含大量 `@cn`、`@ads`、`@telemetry`、`@!cn` 等属性变体。
- 上述比较仅按文件名归一化，尚未比较每个规则集内部的规则语义和内容差异。
- 初步判断：`rule-set` 是当前数据采集重点；`rule-set-unstable` 作为独立分支快照保存，不与稳定分支覆盖。
- 授权状态：`review`。GPL-3.0 是仓库许可证证据，但生成的 SRS 数据是否全部受同一许可覆盖、各标签数据的来源及其权利链仍需逐项判断。

## 2. MetaCubeX 上游

### 2.1 MetaCubeX/meta-rules-dat

- 仓库：https://github.com/MetaCubeX/meta-rules-dat
- 默认分支：`master`；提交 `1c2632157e3aa3e80c66d0ac74a9bc620a61e18d`（2026-12-24）。
- `master` 根目录的 `configs/` 仅有 `example.yaml`、`geosite-lite.yaml`、`geosite.yaml` 三份配置，不是完整标签数据目录。
- `configs/geosite.yaml` 明确引用 community/data、dnsmasq-china-list、gfwlist2dnsmasq、WindowsSpyBlocker、XIU2 等外部输入；因此必须将这些上游依赖单独登记，不得把最终产物的全部内容简单归属为 MetaCubeX 自有数据。
- `release` 分支提交：`b6397c21ee7b05fe430dc7263278fba7b6bf5440`（2026-12-31 02:55:09 UTC），tree 含 28 个文件，包括 GeoSite、GeoIP、MMDB、DB 等生成产物及 SHA256 校验文件。
- 仓库根目录 `LICENSE` 为 GPL-3.0；该许可证不能自动证明所有第三方输入数据均可按相同条件再分发。
- 初步判断：master 作为构建配置/来源线索，release 作为生成产物快照来源，二者分开登记。
- 授权状态：`review`，必须追查配置引用的各个外部源和 GeoIP 数据源。

### 2.2 MetaCubeX/geo

- 仓库：https://github.com/MetaCubeX/geo
- 默认分支：`master`；提交 `a4db326ccfd7e21276d5d05f4f7e512d14415553`（2024-07-18）。
- 根目录许可证为 GPL-3.0。
- `geosite/`、`geoip/` 目录包含 Go 代码文件（如 database、v2ray、sing、maxmind 等实现），本次未发现可直接作为完整 GeoSite/GeoIP 原始数据集的目录。
- 初步判断：定位为格式/数据库实现参考，不与实际规则数据源混为一谈。
- 授权状态：代码参考 `review`；不登记为当前原始规则数据主源。

## 3. GeoIP 上游

### 3.1 v2fly/geoip

- 仓库：https://github.com/v2fly/geoip
- 默认分支：`master`；提交 `bd11b354751ae8b63d3d1b4f9a5d9b8a64da997f`（2026-12-30）。
- 仓库许可证：CC-BY-SA-4.0。
- README 声明免费 DB-IP 地理位置数据采用 CC-BY-4.0；当前 `config.json` 输入包含 DB-IP Country MMDB、private 和 test 数据。
- 另有 `release` 分支用于发布生成文件，不能把生成文件与源仓库代码目录混为一谈。
- 初步判断：重要 GeoIP 候选来源；应将 DB-IP 数据、项目自有私有网段/测试数据、转换代码分别登记。
- 授权状态：`review`。按各数据源自己的许可执行归属、署名与相同方式共享要求。

### 3.2 Loyalsoldier/geoip

- 仓库：https://github.com/Loyalsoldier/geoip
- 默认分支：`master`；提交 `18316e94e87170d4888258b87d1920e05ff2b721`（2026-12-30）。
- 仓库元数据与 `LICENSE` 标注 CC-BY-SA-4.0；仓库另含 `LICENSE-GPL`，需继续确认各文件/组件适用范围。
- 当前 `config.json` 使用 MaxMind GeoLite2 Country CSV、GeoLite2 ASN CSV，并引入 gaoyifan/china-operator-ip、Tor Project、Cloudflare、Telegram、Google、Fastly、AWS 等独立 IP 段来源。
- 初步判断：高价值聚合/转换来源，但不能只记录 Loyalsoldier 仓库许可证；所有输入源必须拆分登记。
- 授权状态：`review`，逐项核验各 IP 段官方发布条款和 GeoLite EULA 约束。

### 3.3 P3TERX/GeoLite.mmdb

- 仓库：https://github.com/P3TERX/GeoLite.mmdb
- 默认分支：`main`；仓库元数据未声明 SPDX license。
- README 明确指出数据库版权归 MaxMind，并链接 GeoLite2 EULA 与 CC BY-SA 4.0。
- 初步判断：这是 MaxMind GeoLite2 数据的镜像/分发仓库，不是数据权利人；不能把该仓库的公开下载地址视为再分发授权。
- 授权状态：`review`；在确认 MaxMind EULA、下游用户义务、署名、更新与旧版本销毁要求之前，不纳入自动公开镜像。

## 4. 当前结论与边界

1. Source 必须保存上游分支和 commit 快照。尤其 sing-geosite 的默认分支 `main` 不包含当前 SRS 数据，采集不能只跟踪默认分支。
2. GeoSite 两个主要来源不能相互覆盖：v2fly 原始标签与 sing SRS 属性变体必须并存；属性变体不能误建为品牌服务目录。
3. MetaCubeX 的配置、构建代码、release 生成物是三种不同类型的证据，必须分别登记。
4. GeoIP 聚合项目中存在多种外部数据输入；许可必须下沉到具体数据集/文件来源，不能只继承聚合仓库许可证。
5. 当前没有任何上述来源被整体标记为 `approved`。全部先保持 `review`，直到数据权利链和下游分发义务核验完成。
6. 本次未下载、复制或发布任何上游规则内容；没有创建采集器、数据库或客户端分发产物。

## 5. 下一步

- 获取并解析所有候选上游的完整 Git tree，生成机器可读 source manifest。
- 对 v2fly、sing、MetaCubeX 的每个 GeoSite 标签建立规范化名称映射，同时保留原始名称、分支、文件路径、blob SHA。
- 继续核验 MetaCubeX release 产物的真实构建输入与版本固定方式。
- 对 GeoIP 的 DB-IP、MaxMind GeoLite2、China Operator IP、Tor、Cloudflare、Google、AWS、Fastly、Telegram 等来源逐项登记许可、署名和更新义务。
- 审查完成前，禁止将状态为 `review` 的数据自动进入公开 Rules 产物。
