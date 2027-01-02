# 上游来源与署名（CC-BY-SA-4.0 / GPL-3.0 + MaxMind GeoLite2）

- 项目：Loyalsoldier/geoip 服务类前缀集（cloudflare / cloudfront / facebook / fastly / google / netflix / private / telegram / tor / twitter）
- 上游：https://github.com/Loyalsoldier/geoip
- 固定发行：202612310016（release 分支 commit `5f9d62ce7792bc54d7ce7597baed6194d9519b3a`；master commit `18316e94e87170d4888258b87d1920e05ff2b721`）
- 许可证：CC-BY-SA-4.0（LICENSE-CC-BY-SA-4.0.txt）与 GPL-3.0（LICENSE-GPL-3.0.txt）双文件，上游未划分代码/数据各自适用范围，两份全文随附、不得只取其一标注。
- 署名：GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.
- 来源构成：cloudflare/fastly/google/telegram = 官方 feed ∪ MaxMind GeoLite2 ASN 筛选；facebook/netflix/twitter = 纯 MaxMind GeoLite2 ASN 筛选（无官方 feed）；cloudfront = AWS ip-ranges 过滤 CLOUDFRONT/CLOUDFRONT_ORIGIN_FACING；tor = Tor bulk exit list；private = 上游配置私有/保留地址集；逐条 provenance 上游未标注。
- 义务：署名、share-alike、下游承担相同或实质相似义务；**仅分发最新版，旧版在新版发布后 30 天内停止使用并销毁**（GeoLite EULA）；不得用于识别特定家庭/个人/街道地址，FCRA 用途限制适用。
- 语义：服务前缀集，类别 `geoip-service`；不是 IP 地理位置国家（`geoip-country`），也不是 RIR 注册国家（`rir-country`），三者严格分开、不得互相冒充。

本目录保存指定固定发行的上游原始文件，原始内容不作修改；不代表 Loyalsoldier 或 MaxMind 对本项目或其用途背书。
