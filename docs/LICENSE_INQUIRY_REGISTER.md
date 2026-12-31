# 六个上游数据产品许可询证登记

- 登记日期：2026-12-31
- 项目：cn-wanmei/GeoSite-GeoIP-Source
- 询证方式：通过项目维护者授权的 Gmail 账户逐封发送
- 发件身份：`admin@cnli.top`（已从发送邮件头回读核验）
- 发送状态：六封邮件均已从 Gmail 回读核验，均带 `SENT` 标签
- 许可结论：尚未收到任何实质许可答复；RIPE NCC 已自动创建支持工单 #1167775，其余五家尚无可见回信。六项仍为 `license_status=review`、`collection_mode=metadata-only`
- 重要边界：发送询证不构成权利方授权；不得据此开启长期采集、永久留存、公开镜像或分发。

## 1. 发送记录

| 数据产品 | 收件地址 | 官方联系渠道依据 | Gmail message ID | Gmail UTC 时间 | 状态 |
|---|---|---|---|---|
| Potaroo autnums.html | gih@apnic.net | APNIC 官方公开资料中列出的 Geoff Huston 联系地址；Potaroo 页面维护者/作者关系需由收件方确认 | `1a2cbd9c7777860c` | 2026-12-31 11:26:16Z | sent |
| AFRINIC delegated-extended | membership@afrinic.net | AFRINIC 官方 Contact Us 页面列为 Registry Queries | `1a2cbd9cd7350cee` | 2026-12-31 11:26:18Z | sent |
| APNIC delegated-extended | info@apnic.net | APNIC 官方公开资料中的通用联系地址 | `1a2cbd9d4422f76e` | 2026-12-31 11:26:20Z | sent |
| ARIN delegated-extended | info@arin.net | ARIN 官方 Contact Us 页面列为 general questions | `1a2cbd9da97b38fe` | 2026-12-31 11:26:22Z | sent |
| LACNIC delegated-extended | sugerencias@lacnic.net | LACNIC 官方页面列为 suggestions and concerns 联系地址 | `1a2cbd9e2370049c` | 2026-12-31 11:26:24Z | sent |
| RIPE NCC delegated-extended | ncc@ripe.net | RIPE NCC 官方法律/隐私联系页面公布的联系地址；请其转交负责 delegated statistics 的团队 | `1a2cbd9ebc35574d` | 2026-12-31 11:26:26Z | sent |

邮件服务返回的 Gmail message/thread ID 如上。由于发送工具没有返回 RFC3339 date 字段，本登记只记录发送日期，不伪造精确发送时间。邮件详情链接由 Gmail 账户生成，见本次项目推进对话中的发送回执。

## 2. 各封邮件询证范围

六封邮件均分别针对单一数据产品，询问：
1. 自动化批量下载；
2. 临时缓存、镜像与历史快照留存；
3. SHA-256、文件大小、版本、serial/date 和来源元数据记录；
4. 解析为结构化数据库；
5. 跨来源合并并保留 provenance；
6. 原始文件、选定字段和衍生数据的公开再分发；
7. 商业使用及是否需要单独协议或费用；
8. 署名、来源链接、许可证声明、share-alike 和下游条件；
9. 保留/删除、更新和撤销授权义务；
10. 是否需转交其他团队、注册账号或申请批量访问权限。

邮件明确说明：公开可访问不等于再分发许可；项目在获得澄清前维持 metadata-only / review；本次询证不代表同意付费服务或额外合同义务。

## 3. 官方联系渠道证据

- AFRINIC Contact Us：<https://www.afrinic.net/contact>
- APNIC Helpdesk / 联系入口：<https://help.apnic.net/s/contactsupport>
- ARIN Contact Us：<https://www.arin.net/contact/>
- LACNIC Contact Us：<https://www2.labs.lacnic.net/630/2/lacnic/contact-us>
- RIPE NCC Contact Form：<https://www.ripe.net/about-us/support/contact/contact-us/>
- RIPE NCC 联系及法律/隐私联系信息：<https://www.ripe.net/about-us/legal/contact-form-privacy-and-confidentiality-terms/>
- Potaroo 数据产品：<https://bgp.potaroo.net/cidr/autnums.html>
- APNIC 官方公开资料（Potaroo 维护者相关联系地址依据）：<https://www.apnic.net/>

## 4. 后续跟踪规则

- 收到自动退信、转介或人工答复时，逐封记录原始 message ID、收件/答复时间、答复人、机构和数据产品。
- 仅将明确适用于具体数据产品的官方条款或书面答复作为许可证据。
- 分别判定 fetch、temporary process、retain、derive、public distribution、commercial use；不得以一个维度的许可推导其他维度。
- 模糊答复、仅确认公开可访问、仅允许个人研究或仅允许非商业使用，不得自动升级为 unrestricted approved。
- 如对方要求签署协议、注册、付费或接受额外义务，先向项目负责人报告，不擅自接受。
- 如地址退信或被告知不负责，改用该机构官方联系表单/法律或数据团队渠道，并记录失败和替代路径。


## 5. 首轮自动回执跟踪（2026-12-31）

### RIPE NCC
- 原询证 message ID：`1a2cbd9ebc35574d`。
- 自动回执 message/thread ID：`1a2cbda0e035885f`。
- 发件方：`ncc@ripe.net`。
- 收件时间：`2026-12-31T11:26:32Z`。
- 主题：`#1167775 - Permission clarification request: RIPE NCC delegated-extended statistics`。
- 工单号：`1167775`。
- 回执原文要点：RIPE NCC Support 确认 ticket has been created，并提示直接回复该邮件可追加评论。
- 分类：`acknowledgement / ticket-created`，不是数据许可答复，不代表任何 fetch、temporary processing、retention、derivation、public redistribution 或 commercial use 获批。
- 下一步：等待工单人工答复；如需补充信息，应在原线程中回复以保留工单关联。

### 其他五家
- 截至本次复核，Gmail 收件箱中没有找到 AFRINIC、APNIC、ARIN、LACNIC 或 Potaroo 维护者对本轮询证的答复/自动回执。
- 该结论仅表示本次查询条件下未检索到邮件，不代表收件服务器已确认投递或机构拒绝。

## 6. 当前统一状态
- 6 封询证邮件已发送；RIPE NCC 产生 1 个支持工单自动回执。
- 实质许可答复：0。
- 所有 6 个 source 继续 `review` / `metadata-only`。


## 7. 收件箱复查（2026-12-31 后续核验）

- Gmail 查询条件覆盖 RIPE 工单号 1167775、Permission clarification request、delegated-extended statistics。
- 返回 7 个线程：六封已发送询证邮件，以及 RIPE NCC 自动回执线程。
- RIPE NCC 自动回执线程仍为 1 封消息，未发现人工回复。
- AFRINIC、APNIC、ARIN、LACNIC、Potaroo 线程仍未检索到回复或自动回执。
- 仅代表本次 Gmail 搜索结果；不推断邮件送达、被阅读或机构拒绝。
- 实质许可答复仍为 0；六项 source 均继续 review / metadata-only。
