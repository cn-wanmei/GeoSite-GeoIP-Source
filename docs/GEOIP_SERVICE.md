# GEOIP 服务类（geoip-service）：Loyalsoldier/geoip 十类别

> 用户决策（2027-01-02）：确认 Claude 审查修复，并批准 GEOIP
> google / netflix / telegram / twitter 按上游许可全链纳入
> （Source 采集 → Database `geoip-service` 标准化 → Rules 全客户端
> 渲染与重新分发）；同日扩至十类别，新增 cloudflare / cloudfront /
> facebook / fastly / tor / private（同一固定发行）。本文是三仓
> 共同的许可证/保留口径事实源。

## 固定版本与条数

- 上游：Loyalsoldier/geoip，最新发行 `202612310016`
  （release 分支 commit `5f9d62ce7792bc54d7ce7597baed6194d9519b3a`；
  master commit `18316e94e87170d4888258b87d1920e05ff2b721`）。
- 归档：`sources/geoip/loyalsoldier/service/202612310016/text/`
  十个纯文本 CIDR 文件，逐文件 SHA-256/条数 pin 于
  `tools/collect_loyalsoldier_geoip_service.py` 与
  `UPSTREAM_MANIFEST.json`，采集 fail-closed。

| 类别 | 条数 | IPv4 | IPv6 | 来源构成 |
|---|---:|---:|---:|---|
| cloudflare | 917 | 837 | 80 | 官方 feed（ips-v4/ips-v6）∪ MaxMind GeoLite2 ASN 筛选 |
| cloudfront | 249 | 184 | 65 | AWS ip-ranges 过滤 CLOUDFRONT/CLOUDFRONT_ORIGIN_FACING（非完整 AWS 范围） |
| facebook | 124 | 80 | 44 | 纯 MaxMind GeoLite2 ASN 筛选（无官方 feed） |
| fastly | 95 | 57 | 38 | 官方 feed（public-ip-list）∪ MaxMind GeoLite2 ASN 筛选 |
| google | 6,733 | 3,036 | 3,697 | 官方 feed（goog.json/cloud.json）∪ MaxMind GeoLite2 ASN 筛选（45 ASN） |
| netflix | 122 | 36 | 86 | 纯 MaxMind GeoLite2 ASN 筛选（4 ASN，无官方 feed） |
| private | 28 | 16 | 12 | 上游配置私有/保留地址集 |
| telegram | 12 | 8 | 4 | 官方 feed（cidr.txt）∪ MaxMind GeoLite2 ASN 筛选（5 ASN） |
| tor | 739 | 739 | 0 | Tor bulk exit list（仅 IPv4） |
| twitter | 20 | 17 | 3 | 纯 MaxMind GeoLite2 ASN 筛选（4 ASN，无官方 feed） |
| 合计 | 9,039 | 5,010 | 4,029 | 逐条 provenance 上游未标注，不可切分 |

## 许可证与署名（不得只取其一）

- 上游根目录同时有 `LICENSE`（CC-BY-SA-4.0 全文）与
  `LICENSE-GPL`（GPL-3.0 全文），README License 一节并列
  「CC-BY-SA-4.0 and GPL-3.0」并附 MaxMind 署名句，未划分
  代码/数据各自适用范围。因此本项目按
  `CC-BY-SA-4.0 AND GPL-3.0-only` 登记，两份许可证全文随
  Source 归档、Database snapshot 与 Rules dist
  （`licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE`、
  `licenses/loyalsoldier-GPL-3.0-LICENSE`）一同分发。
- MaxMind GeoLite2 层：含 ASN 筛选的类别含 GeoLite2 派生前缀，
  整个服务类集合按同一口径须保留
  署名句「This product includes GeoLite2 data created by
  MaxMind, available from https://www.maxmind.com.」；share-alike
  与下游同等义务适用；不得用于识别特定家庭/个人/街道地址，
  FCRA 用途限制适用。完整署名文本（全链逐字一致）：
  `GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.`
- 署名位置：Source catalog/file-level manifest/UPSTREAM_NOTICE、
  Database snapshot manifest/summary、Rules dist 的
  `ATTRIBUTION.md`/`attribution.json`/`catalog/geoip-service.json`/
  各客户端 README 与 RULESETS、文本文件头（格式允许注释处）。
  任一环节缺失，Database/Rules 门禁 fail-closed 拒绝分发。
- catalog 中 `geoip.maxmind.geolite2`（镜像源）仍为 restricted，
  不因本次纳入而放行；本次放行范围仅限 Loyalsoldier/geoip
  十个服务类别的固定发行（其余类别如 cn 仍未放行）。

## 保留口径：最新版分发，旧版 30 天销毁

GeoLite EULA 要求新版发布后旧版在 30 天内停止使用并销毁。
本项目口径：

1. **分发只含最新版**：Rules `dist` 分支与 Release 只承载当前
   pin 的 GEOIP 数据；pin 升级后旧数据立即停止分发。
2. **Source 只归档最新版**：`sources/geoip/loyalsoldier/service/`
   下只保留一个发行目录（storage.retention =
   `delete-per-obligations`）；pin 升级 PR 必须在同一提交移除
   旧版目录，采集工具在旧版目录未移除时拒绝采集新版。
3. **dist 旧 tag/Release**：含 GEOIP 数据的旧 tag 在新版发布后
   30 天内删除（覆盖一般「保留最近 3 个 tag」策略中更旧者；
   删除动作记入 Rules DEVELOPMENT_LOG）。
4. **诚实边界**：Git 历史与已被他人 clone/fork 的副本无法靠删
   当前树/tag 抹除；本口径保证的是本项目公开树与分发通道不再
   提供旧版，不声称历史已清除、不改写历史。

## 语义边界（严格区分，不得冒充）

- `geoip-service`：服务前缀集（本文件），类别
  cloudflare/cloudfront/facebook/fastly/google/netflix/private/
  telegram/tor/twitter。
- `geoip-country`：DB-IP IP 地理位置国家（CC BY 4.0）。
- `rir-country`：ipverse RIR 注册国家（CC0），不是地理位置。
- 三者命名空间、目录、catalog 严格分开；不生成 `geoip.dat`，
  V2Ray/Xray 以显式 `ip` 路由片段分发 geoip-service。
