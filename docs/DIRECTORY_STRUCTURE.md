# 目录结构规划

以下是目标结构，随 P0 审查和采集器实现逐步建立；当前不代表全部目录和数据已存在。

```text
sources/
  geosite/
    v2fly/
    sing-geosite/
    metacubex/
    other/
  geoip/
    country/
    asn/
    providers/
    ipverse/
      country-ip-blocks/
      geo-ip-blocks/
      as-ip-blocks/
      as-metadata/
    other/
  registry/
    sources.yaml
    licenses.yaml
geosite/
  _index/
  _categories/
  services/
  _unclassified/
geoip/
  country/
  region/
  asn/
  providers/
metadata/
  manifests/
  snapshots/
  checksums/
reports/
  source-audit/
  license-audit/
scripts/
tests/
.github/workflows/
docs/
```

## 组织约定

- `sources/` 保存按来源隔离的原始输入；`sources/geoip/ipverse/` 四产品已完成固定 commit 全量采集（294,806 文件，试点样本表述已作废），GeoSite 三主干与外部来源目录见下文已采集目录。
- `geosite/` 与 `geoip/` 提供可检索的采集结果视图或索引，不得破坏原始来源路径。
- `_categories/` 管理分类标签；`services/` 按服务或品牌动态组织；无法可靠归类的进入 `_unclassified/`。
- 属性变体保留原始标签和属性，不为每个属性变体创建品牌目录。
- `metadata/` 保存来源、版本、校验和与快照清单。
- `reports/` 保存审查与采集报告。

- `sources/geoip/ipverse/geo-ip-blocks/country/{countryCode}/{countryCode}.json`：网络注册数据口径的国家 IP 前缀，和 RIR delegation 口径分开。
- `sources/geoip/ipverse/as-metadata/`：ASN 注册机构元数据；完整 CSV/JSON 已随 ipverse 全量采集归档（2 文件，见 README GeoIP 状态表）。
- `tests/fixtures/ipverse-as-metadata-sample.csv`：来自固定上游 commit 的 30 行 CSV 验证 fixture，不是全量源文件。


## GeoSite 原始来源归档（新增）

- sources/geosite/v2fly/domain-list-community/：原样保存 v2fly data/、完整 LICENSE、上游 README、UPSTREAM_MANIFEST.json（逐文件 Git blob SHA/SHA256/大小）及 UPSTREAM_NOTICE.md（项目名、来源链接、许可证和鸣谢）。


## GeoSite 已采集目录

- sources/geosite/v2fly/domain-list-community/data/：v2fly MIT 固定版本 1,572 个原始规则文件；同目录附 LICENSE、README、UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md。
- sources/geosite/sagernet/sing-geosite/rule-set/：sing-geosite stable 2,032 个 SRS；附 GPL-3.0-or-later LICENSE、manifest 与 notice。
- sources/geosite/sagernet/sing-geosite/rule-set-unstable/：sing-geosite unstable 2,032 个 SRS；与 stable 独立保存，附同样的许可证和 provenance 文件。


## GeoSite 第三批外部来源目录
- sources/geosite/felixonmars/dnsmasq-china-list/：WTFPL v2，3 个 dnsmasq 配置原始文件，附 LICENSE、manifest、notice。
- sources/geosite/gfwlist/gfwlist/：LGPL-2.1，原始 gfwlist.txt，附 COPYING.txt、manifest、notice。
- sources/geosite/crazy-max/WindowsSpyBlocker/：MIT，3 个 hosts 原始文件，附 LICENSE、manifest、notice。


- sources/geosite/metacubex/meta-rules-dat/：MetaCubeX 仓库自有 GPL-3.0 配置和补丁文件；附 LICENSE、UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md。仅为 generator-config，不是最终 GeoSite 数据库。
