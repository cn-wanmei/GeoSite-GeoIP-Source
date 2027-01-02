# DB-IP Country Lite 接入（geoip-country，CC BY 4.0）

## 来源与 pin

- 官方页面：https://db-ip.com/db/download/ip-to-country-lite（2027-01-02 复核）
- 固定发行：2027-01 CSV，`https://download.db-ip.com/free/dbip-country-lite-2027-01.csv.gz`
- 记录：664,531 条 IP 区间（IPv4 373,805、IPv6 290,726），251 个国家/地区代码（含 ZZ 未知 18 条），无重叠；最小 CIDR 分解 1,318,583 条（Database canonical 口径）。
- 官方校验和对应**解压 CSV payload**：MD5 `629b99de5caab77cc682752cc523efb7`、SHA1 `42c8f11488eef072164a26e04e0054519b86e6c5`，实测一致。下载 `.csv.gz` 4,241,027 bytes，SHA-256 `32c5e232f1a27a68f27dfb6695aa20402ab1291ca4fd2eff36572b31e72820a3`；解压 28,081,821 bytes，SHA-256 `cb0cb6a93729a1520e10bc97c76143ab1be2a1e443635f6eaaa741c05b01764b`。
- 归档：`sources/geoip/dbip/country-lite/2027-01/`（csv.gz 原始字节、CC BY 4.0 legalcode 全文、UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md），storage=git/public/retain-immutable（4.2 MiB，低于 10 MiB 新文件门禁）。
- 采集工具：`tools/collect_dbip_country_lite.py`（fail-closed、幂等）；刷新 workflow：`.github/workflows/collect-dbip-country-lite.yml`（workflow_dispatch；换 pin 须 PR 同步官方校验和/记录数与 Database 钉版计数）。

## 许可证与署名义务

CC BY 4.0（https://creativecommons.org/licenses/by/4.0/），license_status=approved-with-obligations。官方要求：使用/再分发须署名 DB-IP.com；Web 应用在展示或使用数据库结果的页面须回链 https://db-ip.com。统一署名文本：`IP Geolocation by DB-IP — https://db-ip.com`。

署名全链位置：Source catalog `required_attribution`、file-level manifest、UPSTREAM_MANIFEST/NOTICE；Database snapshot manifest sources.attribution_text + licenses/dbip-CC-BY-4.0-LICENSE；Rules dist 文件头（geoip-country 文本文件）、catalog/geoip-country.json、ATTRIBUTION.md、attribution.json、README/RULESETS、manifest.json upstream。任一环缺失，下游门禁拒绝分发。

## 语义底线

- `geoip-country` = DB-IP 估计的 IP 地理位置国家；`rir-country` = RIR 注册国家。两者命名、目录、catalog 严格分开，不得合并、不得互相冒充。
- ZZ 表示未知/保留，原样保留为 `geoip-country/zz`，不静默删除。
- sing review 数据不因本接入进入任何产物。
