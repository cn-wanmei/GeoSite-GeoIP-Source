# Potaroo 与五大 RIR 数据再利用许可询证模板

- 创建日期：2026-12-31
- 用途：向各数据权利方/维护方分别确认具体数据产品的使用边界。
- 状态：已于 2026-12-31 用于六个数据产品的首轮独立询证；尚未收到许可答复。
- 发送凭证与逐源收件渠道：见 `docs/LICENSE_INQUIRY_REGISTER.md`。
- 重要：六个来源必须分别询证。一个 RIR 的答复不能代表其他 RIR；RIPE Database Terms 不能替代对 RIPE delegated-extended 文件的产品级确认。

## 1. 询证必须覆盖的行为

请对以下行为逐项答复，而不要只回答“数据是否公开”：

1. 自动化批量下载公开文件。
2. 为了可靠更新而缓存、镜像或保存历史版本（例如每日/每月 immutable snapshots）。
3. 计算 SHA-256、记录文件大小、发布时间、版本、serial、来源和完整性校验值。
4. 解析数据并建立结构化数据库，例如 ASN 到 allocation range、注册机构、登记国家代码和状态的关联。
5. 发布由多个来源组合形成的衍生数据集，是否需要逐项署名、保留原始声明或附带许可证。
6. 将衍生数据以 GitHub Raw、公开仓库、订阅 URL 或其他公共下载服务提供。
7. 非商业使用与商业使用是否适用不同条件。
8. 是否允许下游用户再次复制、修改和再分发。
9. 是否有保留期限、更新后删除旧版本、撤销授权、地域或用途限制。
10. 是否需要签署协议、注册账号、申请 API/批量下载权限或支付费用。

## 2. Potaroo autnums 专用询证内容

数据产品：
- URL：`https://bgp.potaroo.net/cidr/autnums.html`
- 内容：ASN number、AS name/description、文本后缀等。

需要确认：
- autnums.html 的数据编制者、权利方和底层数据来源。
- 页面中 ASN、名称/描述、国家后缀各字段的版权/数据库权利归属。
- 是否允许批量抓取、解析、长期保存每日历史快照。
- 是否允许只提取 ASN + name/description，建立独立的结构化索引。
- 是否允许将完整数据或经筛选/转换后的衍生表公开再分发。
- 是否存在必须保留的版权声明、链接、署名或其他条件。
- 是否有单独的数据许可文本或适用的 APNIC/其他组织条款。

## 3. RIR delegated-extended 专用询证内容

以下五个数据产品分别发送：

| RIR | 官方数据产品 |
|---|---|
| AFRINIC | `delegated-afrinic-extended-latest` |
| APNIC | `delegated-apnic-extended-latest` |
| ARIN | `delegated-arin-extended-latest` |
| LACNIC | `delegated-lacnic-extended-latest` |
| RIPE NCC | `delegated-ripencc-extended-latest` |

询证范围仅针对 delegated-extended statistics，不默认等同于 Whois、RDAP、Routing Registry、RIS/RIB 或其他数据库产品。

需要确认：
- delegated-extended 文件是否允许第三方自动化下载和批量处理。
- 是否允许每日下载并保存历史快照，即使发布方没有义务保留旧文件。
- 是否允许将 ASN allocation ranges、IPv4/IPv6 ranges、status、serial、date、country code 等字段转换成独立结构化数据库。
- 是否允许将多 RIR 数据合并，生成跨注册局 ASN/前缀关联索引。
- 是否允许公开发布原始记录、部分字段、哈希/统计信息和衍生聚合结果。
- 是否有 attribution、source link、license notice、share-alike、downstream terms 等义务。
- country code 的定义、特殊值、空值及其允许的下游语义。
- 对非商业/商业用途、再分发、缓存和长期归档是否有不同限制。

## 4. 英文询证邮件模板

**Subject:** Request for clarification on permitted reuse of [DATASET NAME]

Hello [DATA OWNER / DATA TEAM],

We are maintaining an open-source project that collects provenance information for public Internet number resource datasets.

We would like to clarify the permitted reuse conditions for the following dataset:

- Dataset: [DATASET NAME]
- Official URL: [OFFICIAL URL]
- Intended use: automated retrieval, parsing, validation, and creation of a provenance-preserving structured index.

Could you please clarify whether the following activities are permitted:

1. Automated bulk download of the publicly available files.
2. Temporary caching and retention of historical daily snapshots for reproducibility and audit purposes.
3. Parsing the records and creating a structured database containing fields such as resource range, ASN, registry, status, serial/date, and the published country-code field.
4. Combining records from multiple registries into a derived index, while preserving source-level provenance.
5. Public redistribution of the original files, selected fields, or derived datasets through a public Git repository and direct download URLs.
6. Commercial use, and whether it requires a separate agreement or fee.

Please also let us know any required attribution, source links, license notices, retention/deletion limits, downstream redistribution conditions, or other restrictions.

We understand that public accessibility does not necessarily imply permission for redistribution. We will keep the dataset restricted to metadata-only until we receive clarification.

If there is an applicable license, data policy, or written terms document, a link to the authoritative version would be very helpful.

Thank you for your time and guidance.

Best regards,

[PROJECT / MAINTAINER CONTACT]

## 5. 答复归档与审批规则

收到答复后，必须在 source catalog 和审查文档中记录：
- 答复人及所属组织/职务（如公开可记录）。
- 收件/答复日期。
- 原始邮件或官方条款 URL（按隐私要求保存）。
- 精确数据产品名称与 URL。
- 明确允许的行为：fetch / temporary process / retain / derive / public distribution / commercial use。
- 必须履行的 attribution、链接、license notice、share-alike、删除或更新义务。
- 是否允许将答复用于该数据产品的历史快照和衍生数据。
- 审查结论与批准人。

只有权利方的明确条款或书面答复覆盖了拟执行行为，才可调整对应 source 的 license status。模糊答复、仅确认“公开可访问”或只允许个人研究，不得自动升级为 approved。
