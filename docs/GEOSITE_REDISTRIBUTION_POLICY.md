# GeoSite 上游许可证与直接采集政策

更新日期：2026-12-31

## 用户确认的执行规则

GeoSite 上游仓库的开源许可证明确允许复制、修改或再分发时，按该上游仓库许可证直接采集，不再额外要求逐条规则单独取得许可。每个来源必须随数据保留项目名称、仓库链接、许可证名称/SPDX、许可证原文、固定版本、原始路径、校验信息和鸣谢。

## 边界

- 许可证范围按上游仓库声明执行，但不扩大到仓库外部第三方输入、另行授权数据、私有数据或上游明确排除的内容。
- 原始文件保持原样；不同来源同名文件不得覆盖。
- MIT：随副本保留完整版权声明与许可文本。
- GPL-3.0 / GPL-3.0-or-later：保留完整许可证、版权声明、对应源文件和修改标记；分发修改版本时遵守相应 copyleft 条款。
- 每个快照使用不可变 commit，计算 Git blob SHA、SHA256、文件大小，并生成逐文件 manifest。

## 首批来源：v2fly/domain-list-community

- 项目名：Domain List Community
- 仓库：https://github.com/v2fly/domain-list-community
- 数据目录：https://github.com/v2fly/domain-list-community/tree/a54b319844636541ebe75d7b0d35cf390cd631a6/data
- 固定 commit：a54b319844636541ebe75d7b0d35cf390cd631a6
- 许可证：MIT
- 许可证文件：https://github.com/v2fly/domain-list-community/blob/a54b319844636541ebe75d7b0d35cf390cd631a6/LICENSE
- 采集范围：data/**
- 采集后附带完整 LICENSE、README、UPSTREAM_MANIFEST.json、UPSTREAM_NOTICE.md。
- 鸣谢：感谢 v2fly 项目维护者及所有贡献者维护 Domain List Community。
- 声明：本项目仅归档并标注上游来源，不代表 v2fly 对本项目或其规则用途作出背书。

## 后续来源

- SagerNet/sing-geosite：仓库主分支 LICENSE 声明 GPL-3.0-or-later；稳定与不稳定规则分别来自 rule-set、rule-set-unstable。需将固定版本许可证文本、来源分支与二进制文件版本对应关系纳入 manifest 后采集。
- MetaCubeX/meta-rules-dat：仓库 LICENSE 为 GPL-3.0，但 configs/geosite.yaml 是生成配置，构建依赖包含外部规则源；先拆分外部来源，不把第三方输入误归为 MetaCubeX 自有数据。


## 第二批来源：SagerNet/sing-geosite

- 项目名：sing-geosite
- 仓库：https://github.com/SagerNet/sing-geosite
- 许可证：GPL-3.0-or-later；固定许可证来源 commit：dd64ae0ebf2ee69166c0510042b3e96c085f27df，LICENSE blob SHA：3e3e29e359d205307555aa41f19fb2a8415de885。
- stable 数据分支：rule-set，commit：5bc9041258ec02e28d4a92d26524bdb3cbb3097f，2,032 个 SRS 文件。
- unstable 数据分支：rule-set-unstable，commit：8faf00604aab4e74f42767c5d8a221d75e1c47c6，2,032 个 SRS 文件。
- 两个数据分支均不含 LICENSE 文件；归档时从固定 main commit 复制完整 GPL-3.0-or-later LICENSE，并在各自 manifest 中单独记录 license_commit_sha。
- stable 与 unstable 必须分开保存，不能按标签名覆盖。鸣谢 SagerNet/sing-geosite 项目维护者及所有贡献者。


## MetaCubeX 外部输入拆分与直接采集（2026-12-31）

MetaCubeX/meta-rules-dat 的仓库许可证为 GPL-3.0，但其 configs/geosite.yaml 引用多个外部输入。以下三项已按各自上游仓库许可单独归档，不以 MetaCubeX GPL 许可证覆盖其原始数据：

| 项目 | 上游链接 | 固定 commit | 许可证 | 本次采集范围 | 鸣谢 |
|---|---|---|---|---|---|
| dnsmasq-china-list | https://github.com/felixonmars/dnsmasq-china-list | cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f | WTFPL v2 | accelerated-domains.china.conf、google.china.conf、apple.china.conf | Felix Yan 与项目贡献者 |
| GFWList | https://github.com/gfwlist/gfwlist | 5655e711d6ee48678d03e12865d22b0d8c908e2f | LGPL-2.1 | gfwlist.txt | GFWList 维护者与规则贡献者 |
| WindowsSpyBlocker | https://github.com/crazy-max/WindowsSpyBlocker | 87266541e57a5f4332d8fd939f2a03675566e17c | MIT | data/hosts/spy.txt、update.txt、extra.txt | CrazyMax 与项目贡献者 |

每个来源均保留完整 LICENSE/COPYING、固定 commit、逐文件 Git blob SHA、SHA256、大小、file-level manifest、UPSTREAM_NOTICE.md 和鸣谢。数据目录分别位于 sources/geosite/felixonmars/dnsmasq-china-list、sources/geosite/gfwlist/gfwlist、sources/geosite/crazy-max/WindowsSpyBlocker。

转换工具 cokebar/gfwlist2dnsmasq 单独登记为 GPL-3.0 实现引用，不改变 GFWList 原始输入的 LGPL-2.1 许可；本轮仅归档原始 GFWList，不保存其转换结果。

暂不采集：
- xishang0128/rules：未发现仓库 LICENSE 文件或 license metadata。
- XIU2/TrackersListCollection：仓库为 GPL-3.0，但 README 明确汇集多个外部 tracker 列表；逐个上游来源许可未核实。


## MetaCubeX 自有配置文件归档（2026-12-31）

- 项目：MetaCubeX/meta-rules-dat（https://github.com/MetaCubeX/meta-rules-dat）
- 固定 commit：1c2632157e3aa3e80c66d0ac74a9bc620a61e18d
- 许可证：GPL-3.0，完整 LICENSE 随目录保存。
- 采集文件：configs/geosite.yaml、configs/geosite-lite.yaml、patches/cn-remove.txt。
- 目录：sources/geosite/metacubex/meta-rules-dat/。
- 鸣谢：感谢 MetaCubeX 项目维护者及所有贡献者。
- 限定：此批准仅覆盖 MetaCubeX 仓库自身的配置/补丁文件，不覆盖其引用的第三方数据输入，也不代表 geosite.dat、geosite.db、MRS/SRS release artifacts 已获批准。生成产物继续保持 review。
