# GeoSite 固定版本逐文件清单与只读审计
## 目的
将 source-level 登记扩展为 file-level provenance。每条记录对应一个文件，记录固定 commit、路径、Git blob SHA、大小和继承的许可证状态。
## 纳入范围
- v2fly/domain-list-community：固定 commit 下的 `data/*`。
- SagerNet/sing-geosite stable：固定 commit 下根目录 `*.srs`。
- SagerNet/sing-geosite unstable：独立固定版本，不覆盖 stable。
## 边界
1. 仅请求 Git Trees API，不下载文件内容。
2. Git blob SHA 不是内容 SHA-256；`artifact.sha256` 保持 null。
3. 三个来源当前均为 review，fetch、retain、public distribution 全部 false。
4. tree truncated 或 commit/tree 不一致时立即失败。
5. stable/unstable 路径与 blob 比较不代表语义等价。
## 执行
```bash
python tools/build_file_manifest.py
```
输出 `reports/file-manifests/*.jsonl` 和 `reports/geosite-dry-run.json`。
## 后续
逐文件许可与贡献来源审查通过后，另行实现授权下载器；下载器须计算真实 SHA-256，并受许可门禁约束。
