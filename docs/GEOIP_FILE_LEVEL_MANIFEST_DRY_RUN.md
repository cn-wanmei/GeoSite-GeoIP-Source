# GeoIP 固定版本逐文件 Manifest 与只读审计

## 范围
本轮只登记 Git 仓库中可固定 commit 的三类输入，不下载文件内容：
- `v2fly/geoip`：只登记 `config.json`。它是构建配置，引用 DB-IP Country Lite MMDB、private 和 test 输入，不是 GeoIP 数据库本体。
- `Loyalsoldier/geoip`：只登记 `config.json`。它是构建配方，混合 MaxMind GeoLite2、China Operator IP、Tor、Cloudflare、Google、Fastly、AWS 等输入，不代表这些输入的许可被聚合仓库许可证覆盖。
- `gaoyifan/china-operator-ip`：登记固定 `ip-lists` commit 下根目录所有 `*.txt`，包含隐藏的中间/输入列表；不把 BGP 派生 `china*.txt` 与 RIR 派生 `china-rir*.txt` 混为同一语义。

## 当前固定版本
- v2fly/geoip master：`bd11b354751ae8b63d3d1b4f9a5d9b8a64da997f`。
- Loyalsoldier/geoip master：`18316e94e87170d4888258b87d1920e05ff2b721`。
- gaoyifan/china-operator-ip ip-lists：`84ecef74760e3fb28e4a55a54847b0469c161b68`。

## 许可与采集边界
以上三个 source-level 项目目前均为 `review`。本轮只取 Git tree 元数据，所有 file-level 记录均保持 fetch/retain/public distribution 为 false。Git blob SHA 不等于下载内容 SHA-256。
- v2fly/geoip 的 CC-BY-SA-4.0 仓库声明不能代替 DB-IP Lite 输入自身 CC-BY-4.0 的署名义务。
- Loyalsoldier 配置中引用的 GeoLite2 当前为 restricted；Tor、Cloudflare、Google、Fastly、AWS 等官方 feed 仍为 review。
- China Operator IP 仓库 MIT 声明不消除 BGP/RIR 上游输入 provenance 审查要求。

## 执行
```bash
python tools/build_file_manifest.py --scope geoip --report reports/geoip-dry-run.json
```
GeoSite 与 GeoIP 的清单分开输出，不合并标签空间。
