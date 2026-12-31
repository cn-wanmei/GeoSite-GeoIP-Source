# Potaroo ASN 名称数据格式审计

## 上游身份与版本

- 来源：Potaroo CIDR Report / AS Names。
- 数据入口：`https://bgp.potaroo.net/cidr/autnums.html`。
- 上游仓库实现参照：`gaoyifan/china-operator-ip` 的 `justfile`。
- 本轮核验上游 commit：`0b3040f232618790058cfe2df3094768cd8d2dbe`（2026-12-30）。
- 上游采集逻辑：下载 autnums.html，再以 `awk -F'[<>]' '{print $3,$5}'` 提取 ASN 与对应名称文本，过滤以 AS 开头的行，写入 asnames.txt。

## 字段解释与限制

- ASN：ASplain 十进制编号，输出规范化为 `AS<number>`。
- description：Potaroo 页面提供的名称/组织描述原文，完整保留，不拆分组织名称。
- 页面文本行可能带有尾部地区/国家缩写，但该字段不是单独、稳定、经 schema 约束的注册国家字段；本解析器不从描述中推断或生成 country_code。
- ASN 名称/组织描述不能单独证明 ASN 当前注册地、运营实体所在地或路由实际覆盖国家。
- 中国 ASN 分类必须与五大 RIR delegated 数据、BGP 可见性证据和现有人工规则交叉验证，不可仅按名称字符串自动认定。

## 本仓库离线解析器

新增 `tools/parse_potaroo_asnames.py`：
- 仅读取本地保存的 HTML，不联网、不下载。
- 提取可见文本，忽略 script/style/noscript。
- 兼容锚点形式与无链接纯文本形式的 AS 编号记录。
- 校验 UTF-8、ASN 范围（1 至 4294967295）、非空描述。
- 相同 ASN 相同描述去重；相同 ASN 不同描述直接失败。
- 输出稳定排序的 ASN 记录、原始输入 SHA256、解析器版本、来源 URL 和记录数。
- country_code_source 明确标记为该解析器不单独提供国家代码。

## 许可门禁

- 当前 source catalog 中 `geoip.china-operator-ip.asn.potaroo` 状态仍为 `review`，collection_mode 仍为 `metadata-only`。
- 本轮仅以公开页面的可见文本和上游项目脚本核对结构，没有将 Potaroo 页面内容纳入可公开分发的数据产物。
- 本仓库测试 fixture 为少量格式样例，不是完整上游快照，也不是生产数据。

## 后续

1. 对真实保存的页面响应执行离线解析，核对实际记录数、重复项和异常行；不得把本地测试 fixture 冒充真实响应。
2. 单独审查 Potaroo 页面/数据的再分发条款，未批准前保持 metadata-only。
3. 与 RIR ASN delegated records 建立独立关联键和 provenance，country code 只取自明确来源。


## 真实页面解析验证补充（2026-12-31）

- 经 GitHub Actions 临时获取真实 Potaroo 页面，响应大小 13,220,814 bytes；离线解析器 1.2.0 成功解析 123,827 个唯一 ASN。该次任务后续在 AFRINIC header 校验阶段失败，因此这不是完整五大 RIR 关联成功报告。
- 真实页面暴露出三类 HTML/文本边界：ASN 同时作为 anchor label 和可见文本前缀重复、组织描述内包含形如 AS<number> 的字符串、同一 HTML table row 内出现多个 ASN token。解析器已改为按 HTML 行边界解析，每行只取第一个 ASN token，并处理紧邻重复 token。
- 解析器仍只保留 ASN 与原始 description；description 内的其他 ASN 字符串不作为独立记录。相同 ASN 的跨行冲突仍严格失败。
- 当前 Potaroo 许可仍为 review / metadata-only；真实页面仅在 GitHub runner 临时环境解析，未上传原始 HTML 或 ASN 明细。


## 五大 RIR 真实关联验证完成（2026-12-31）

- GitHub Actions Run `52953219870` success；真实 Potaroo 页面解析 123,827 unique ASN，解析器 1.2.0。
- 五大 RIR 全部真实解析成功；总计 118,112 ASN allocation records。
- 聚合关联：matched 123,813、not-found 14（均命中非归属状态）、conflict 0。
- 本次只保留聚合统计与来源 SHA256；不保留原始 HTML/RIR 文件、不输出逐 ASN 关联明细。
- 详细来源 URL、快照 header、文件大小、SHA256、统计结果和限制见 `docs/POTAROO_RIR_LIVE_VALIDATION_2026-12-31.md`。
- Potaroo license_review 仍为 review / metadata-only；本次验证不授予公开分发权。


## Potaroo 与五大 RIR 数据许可复核（2026-12-31）

- 新增专项审查文档：`docs/POTAROO_RIR_DATA_LICENSE_AUDIT.md`。
- Potaroo autnums 与 AFRINIC/APNIC/ARIN/LACNIC/RIPE NCC 五个 delegated-extended 来源均未取得足以批准本项目历史归档和公开再分发的明确许可依据。
- RIR 格式标准和公开可下载只证明发布/格式事实，不自动构成第三方再分发许可。
- RIPE Database Terms 与 RIPE delegated-extended statistics 必须分开判断；当前尚未取得 RIPE NCC 对 delegated-extended 文件的产品级许可解释。
- 六个来源在 source catalog 中均继续保持 `license_status=review`、`collection_mode=metadata-only`。
