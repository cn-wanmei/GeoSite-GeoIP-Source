# Potaroo ASN 与五大 RIR ASN 真实数据关联验证报告

- 验证日期：2026-12-31
- GitHub Actions Run：`52953219870`
- Job：`163947706946`
- 结果：**success**
- 数据采集时间：2026-12-31T11:06:16.246506+00:00
- 执行模式：用户授权的临时下载、解析、关联；不保留原始输入，不输出逐 ASN 关联明细。
- 许可证状态：Potaroo 与各 RIR 数据仍为 review / metadata-only；本报告不授予再分发权。

## 1. Potaroo ASN 名称输入

| 字段 | 结果 |
|---|---|
| Canonical URL | https://bgp.potaroo.net/cidr/autnums.html |
| Last-Modified | Thu, 31 Dec 2026 10:07:27 GMT |
| 文件大小 | 13,220,814 bytes |
| SHA256 | `4c0764c18a81b441a7389a1d35b3ea67c4fc0fee955f50d131a2e06b48063d08` |
| Parser | 1.2.0 |
| 唯一 ASN 数量 | 123,827 |

Potaroo description 中的国家/地区后缀未被用作 country_code；只使用 ASN 和原始组织描述。

## 2. 五大 RIR 真实输入

以下 SHA256 均针对实际下载文件本身。AFRINIC 使用 APNIC mirror 作为实际下载端点，canonical URL 仍记录为 AFRINIC 官方端点。

| RIR | 实际下载 URL | Format | Serial | End date | 文件大小 | ASN allocation records | SHA256 |
|---|---|---:|---:|---|---:|---:|---|
| AFRINIC | https://ftp.apnic.net/stats/afrinic/delegated-afrinic-extended-latest | 2 | 20261230 | 20261230 | 1,016,808 | 4,350 | `eef5242d974ab9741ea2594b815e71356056a77db89849859113705428b94c02` |
| APNIC | https://ftp.apnic.net/stats/apnic/delegated-apnic-extended-latest | 2.3 | 20261231 | 20261230 | 9,348,928 | 14,978 | `9a7fabc7ee871a46f78f2e2505cf0fc7d4e24596dc1328f8315ea63799901f06` |
| ARIN | https://ftp.arin.net/pub/stats/arin/delegated-arin-extended-latest | 2.3 | 1798639222641 | 20261230 | 13,018,174 | 33,368 | `53e315bdbda45c5f768365a1fbd09ca6f09cb3a1ff252351be17128d4e717c37` |
| LACNIC | https://ftp.lacnic.net/pub/stats/lacnic/delegated-lacnic-extended-latest | 2.3 | 20261231 | 20261230 | 4,625,485 | 16,729 | `51fa970f69fff2869f164aafebe0a6af3c0e3ec2ff983cbb3a4d68b9ad695343` |
| RIPE NCC | https://ftp.ripe.net/pub/stats/ripencc/delegated-ripencc-extended-latest | 2 | 1798671599 | 20261230 | 18,173,772 | 48,687 | `5fcf5ffed7e4de62e87e83b730cf112696f82848526c08e7c174cb65866ed5d1` |

### 2.1 下载来源与异常处理

- AFRINIC 官方 canonical URL：`https://ftp.afrinic.net/stats/afrinic/delegated-afrinic-extended-latest`。
- GitHub runner 连接 AFRINIC 官方主机时 TLS handshake timeout；自动回退至 APNIC mirror。
- 实际下载 URL、canonical URL、fallback_used、fallback_failures 均保留在本次 Actions 日志。
- AFRINIC header 原始 UTCoffset 为 `00000`，解析 metadata 规范化为 `0`，并保留 `utc_offset_raw=00000`。
- APNIC 使用 RIR format 2.3，startdate 为空，规范化为 null。
- APNIC 有 1 条 allocated/assigned ASN 记录 country_code 为空；保留为 null，不推断国家。

## 3. ASN 关联结果

| 指标 | 数值 |
|---|---:|
| Potaroo 唯一 ASN | 123,827 |
| 五大 RIR ASN allocation records | 118,112 |
| 五大 RIR 非 ASN 资源记录 | 661,367 |
| matched | **123,813** |
| not-found（仅命中非归属状态） | 14 |
| conflict | 0 |
| 多 RIR 命中 | 0 |
| 国家代码冲突 | 0 |
| 命中但无国家归属信息 | 1 |
| RIR 已指派记录但 country_code 缺失 | 1 |
| 命中 reserved/available 等非归属状态 | 14 |

### 3.1 结果解释

- `matched=123,813`：Potaroo 中的 ASN 能在五大 RIR 的有效 allocated / assigned / assigned-anycast 区间中找到对应记录。
- `not-found=14` 且 `status_excluded_match_count=14`：这 14 个 ASN 对应的 RIR 记录只有 reserved、available 等非归属状态，因此不作为有效组织归属匹配；不能解释为 RIR 文件缺失。
- `conflict=0`、`multi_registry_match_count=0`：本次快照未发现跨 RIR 同 ASN 多注册局命中或国家代码冲突。
- `country_attribution_unavailable_match_count=1`：有 1 个 ASN 的有效 RIR 匹配记录缺少 country_code；保留 ASN 匹配，但国家归属保持未知。
- RIR country_code 表示注册局分配/指派记录中的国家代码，不代表当前路由实际覆盖地；Potaroo 描述后缀也不用于推断国家。

## 4. 数据保留与许可证

- `raw_inputs_retained=false`
- `per_asn_join_details_emitted=false`
- 原始 Potaroo HTML 与五大 RIR 文件只保存在 GitHub Actions runner 的 TemporaryDirectory；流程结束后清理。
- 未上传原始文件或逐 ASN 关联明细 artifact。
- 仅本报告中的来源 URL、header 元数据、SHA256、文件大小、记录计数和聚合结果作为项目验证证据。
- 本次真实验证不改变 Potaroo 或 RIR 来源的 license_review 状态；未经逐源许可审核，不得公开原始数据或逐 ASN 关联明细。

## 5. 验证范围与未覆盖事项

本次成功证明：指定快照下，Potaroo 123,827 个唯一 ASN 与五大 RIR delegated-extended ASN allocation 数据可以完成真实解析和聚合关联。

本次不证明：
- Potaroo 或 RIR 数据已获得再分发许可；
- RIR country_code 等于 ASN 实际路由国家；
- 该次快照可代表历史任意日期；
- 所有未匹配 ASN 都不存在，只能说明本次规则下未找到有效 allocated/assigned 状态匹配；
- 可以公开发布逐 ASN 名称与注册国家关联表。

下一阶段应在许可证允许后，设计可重复的定期快照、历史差异和数据质量监控；在许可批准前保持 metadata-only。
