#!/usr/bin/env python3
"""Audit pinned GeoSite label coverage across v2fly, sing-geosite and MetaCubeX configs."""
from __future__ import annotations
import argparse, json, os, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

UPSTREAMS = {
 "v2fly": {"repository":"v2fly/domain-list-community","commit":"a54b319844636541ebe75d7b0d35cf390cd631a6","branch":"master"},
 "sing_stable": {"repository":"SagerNet/sing-geosite","commit":"5bc9041258ec02e28d4a92d26524bdb3cbb3097f","branch":"rule-set"},
 "sing_unstable": {"repository":"SagerNet/sing-geosite","commit":"8faf00604aab4e74f42767c5d8a221d75e1c47c6","branch":"rule-set-unstable"},
 "metacubex": {"repository":"MetaCubeX/meta-rules-dat","commit":"1c2632157e3aa3e80c66d0ac74a9bc620a61e18d","branch":"master"},
}
YAML_FILES=("configs/geosite.yaml","configs/geosite-lite.yaml")

def request(url, raw=False):
 headers={"User-Agent":"GeoSite-GeoIP-Source"}
 if not raw:
  headers["Accept"]="application/vnd.github+json"
  if os.getenv("GITHUB_TOKEN"): headers["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
 try:
  with urlopen(Request(url,headers=headers),timeout=60) as response:
   data=response.read()
   return data.decode("utf-8") if raw else json.loads(data.decode("utf-8"))
 except (HTTPError,URLError,TimeoutError) as exc:
  raise RuntimeError(f"GitHub request failed: {url}: {exc}") from exc

def pinned_tree(repository,commit):
 obj=request(f"https://api.github.com/repos/{repository}/git/commits/{commit}")
 if obj.get("sha")!=commit: raise RuntimeError(f"{repository}: commit pin mismatch")
 tree_sha=obj.get("tree",{}).get("sha")
 if not tree_sha: raise RuntimeError(f"{repository}@{commit}: missing tree SHA")
 tree=request(f"https://api.github.com/repos/{repository}/git/trees/{tree_sha}?recursive=1")
 if tree.get("sha")!=tree_sha: raise RuntimeError(f"{repository}@{commit}: tree identity mismatch")
 if tree.get("truncated"): raise RuntimeError(f"{repository}@{commit}: truncated tree; refusing incomplete audit")
 return tree

def v2fly_labels(tree):
 return {x["path"][5:] for x in tree.get("tree",[]) if x.get("type")=="blob" and x.get("path","").startswith("data/") and "/" not in x["path"][5:]}

def sing_rule_sets(tree):
 names=sorted(x["path"][8:-4] for x in tree.get("tree",[]) if x.get("type")=="blob" and x.get("path","").startswith("geosite-") and x["path"].endswith(".srs"))
 variants=[x for x in names if "@" in x]
 attrs=Counter(x.split("@",1)[1] for x in variants)
 return {"filenames":names,"base_labels":{x.split("@",1)[0] for x in names},"attribute_variants":variants,"attribute_counts":dict(sorted(attrs.items()))}

def metacubex_keys(content):
 keys=[]; in_rules=False
 for line in content.splitlines():
  if line and not line.startswith(" "):
   in_rules=(line.strip()=="rules:")
   continue
  if in_rules:
   match=re.match(r"^  ([A-Za-z0-9_!.-]+):(?:\\s|$)",line)
   if match: keys.append(match.group(1))
 return sorted(set(keys))

def compare_sets(left,right):
 return {"common_count":len(left&right),"left_only":sorted(left-right),"right_only":sorted(right-left)}

def build_report():
 vtree=pinned_tree(UPSTREAMS["v2fly"]["repository"],UPSTREAMS["v2fly"]["commit"])
 stree=pinned_tree(UPSTREAMS["sing_stable"]["repository"],UPSTREAMS["sing_stable"]["commit"])
 utree=pinned_tree(UPSTREAMS["sing_unstable"]["repository"],UPSTREAMS["sing_unstable"]["commit"])
 meta=UPSTREAMS["metacubex"]; configs={}
 for path in YAML_FILES:
  url=f"https://raw.githubusercontent.com/{meta['repository']}/{meta['commit']}/{path}"
  configs[path]=metacubex_keys(request(url,raw=True))
 v=v2fly_labels(vtree); stable=sing_rule_sets(stree); unstable=sing_rule_sets(utree)
 sp=set(stable["filenames"]); up=set(unstable["filenames"])
 sb={x["path"][8:-4]:x["sha"] for x in stree["tree"] if x.get("type")=="blob" and x.get("path","").startswith("geosite-") and x["path"].endswith(".srs")}
 ub={x["path"][8:-4]:x["sha"] for x in utree["tree"] if x.get("type")=="blob" and x.get("path","").startswith("geosite-") and x["path"].endswith(".srs")}
 mk=set().union(*(set(x) for x in configs.values()))
 return {
  "report_version":"1.0.0","generated_at":datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z"),
  "audit_mode":"pinned-upstream-label-name-audit",
  "limitations":[
   "Label-name equality is not semantic equivalence; no domain/rule content is merged or compared.",
   "sing-geosite .srs files are binary artifacts; this audit compares names, paths and Git blob identities only.",
   "MetaCubeX YAML keys are generated output names/configuration labels, not proof that all referenced inputs are licensed or archived.",
   "MetaCubeX GPL-3.0 approval applies only to archived configuration/patch files, not generated geosite.dat/geosite.db/MRS/SRS or third-party inputs.",
   "Unlicensed or mixed-provenance dependencies remain review-only and must not be promoted by this name audit."
  ],
  "upstreams":{k:{**x,"commit_verified":True} for k,x in UPSTREAMS.items()},
  "v2fly":{"label_count":len(v),"labels":sorted(v),"tree_truncated":False},
  "sing_geosite":{
   "stable":{"rule_set_file_count":len(sp),"base_label_count":len(stable["base_labels"]),"attribute_variant_count":len(stable["attribute_variants"]),"attribute_counts":stable["attribute_counts"],"base_labels":sorted(stable["base_labels"])},
   "unstable":{"rule_set_file_count":len(up),"base_label_count":len(unstable["base_labels"]),"attribute_variant_count":len(unstable["attribute_variants"]),"attribute_counts":unstable["attribute_counts"],"base_labels":sorted(unstable["base_labels"])},
   "stable_vs_unstable":{"same_path_count":len(sp&up),"stable_only":sorted(sp-up),"unstable_only":sorted(up-sp),"same_path_same_blob_count":sum(sb[n]==ub[n] for n in sp&up),"same_path_different_blob_count":sum(sb[n]!=ub[n] for n in sp&up)}
  },
  "v2fly_vs_sing_stable":compare_sets(v,stable["base_labels"]),
  "metacubex":{
   "config_keys":configs,"unique_config_key_count":len(mk),
   "keys_matching_v2fly_label_name":sorted(mk&v),"keys_not_matching_v2fly_label_name":sorted(mk-v),
   "key_overlap_between_configs":sorted(set(configs[YAML_FILES[0]])&set(configs[YAML_FILES[1]])),
   "input_license_review":{
    "approved_inputs":["felixonmars/dnsmasq-china-list (WTFPL v2; only pinned archived files)","crazy-max/WindowsSpyBlocker (MIT; only pinned archived files)","gfwlist/gfwlist (LGPL-2.1; raw source separately archived)","cokebar/gfwlist2dnsmasq (GPL-3.0 tool; tool license is not the GFWList data license)"],
    "review_only_inputs":["xishang0128/rules (no confirmed license; biliintl.list and sharepoint.list)","XIU2/TrackersListCollection (GPL-3.0 repository; mixed third-party list inputs not individually cleared)","MetaCubeX generated artifacts (geosite.dat/geosite.db/MRS/SRS): third-party input provenance and redistribution scope unresolved"],
    "unresolved_build_paths":["configs/geosite-lite.yaml references ./community/data/* paths not present in the pinned repository tree","configs/geosite.yaml references ./gfwlist2dnsmasq/temp-gfwlist.txt, generated by a separate toolchain and not archived as an immutable input here"]
   }
  }
 }

def render_markdown(r):
 v=r["v2fly"]; s=r["sing_geosite"]; c=r["v2fly_vs_sing_stable"]; m=r["metacubex"]
 lines=[
 "# GeoSite 标签覆盖审计报告","",f"- 生成时间：{r['generated_at']}","- 方法：固定 commit 的 Git Tree 文件名集合比较；MetaCubeX 配置按 YAML 顶层规则键名提取。","- 本报告不判断标签语义等价，不解析二进制 SRS 内容，也不授予新增数据分发许可。","",
 "## 1. 标签数量","","| 来源 | 文件/标签数量 | 基础标签 | 属性变体 |","|---|---:|---:|---:|",
 f"| v2fly/domain-list-community | {v['label_count']} | {v['label_count']} | 0 |",
 f"| sing-geosite stable | {s['stable']['rule_set_file_count']} | {s['stable']['base_label_count']} | {s['stable']['attribute_variant_count']} |",
 f"| sing-geosite unstable | {s['unstable']['rule_set_file_count']} | {s['unstable']['base_label_count']} | {s['unstable']['attribute_variant_count']} |","",
 "## 2. v2fly 与 sing-geosite stable 名称覆盖","",
 f"- 同名基础标签：{c['common_count']}",f"- 仅 v2fly 存在：{len(c['left_only'])}",f"- 仅 sing-geosite 存在：{len(c['right_only'])}",
 f"- v2fly 独有标签：{', '.join(c['left_only']) or '无'}",f"- sing-geosite 独有标签：{', '.join(c['right_only']) or '无'}","",
 "## 3. sing-geosite 属性变体","","| 属性 | 文件数 |","|---|---:|"
 ]
 for attr,count in s["stable"]["attribute_counts"].items(): lines.append(f"| @{attr} | {count} |")
 lines += ["",f"stable 与 unstable 同路径：{s['stable_vs_unstable']['same_path_count']}；同路径同 Git blob：{s['stable_vs_unstable']['same_path_same_blob_count']}；同路径不同 Git blob：{s['stable_vs_unstable']['same_path_different_blob_count']}。","",
 "## 4. MetaCubeX 配置键名","",f"- geosite.yaml：{len(m['config_keys']['configs/geosite.yaml'])} 个键",f"- geosite-lite.yaml：{len(m['config_keys']['configs/geosite-lite.yaml'])} 个键",f"- 去重后：{m['unique_config_key_count']} 个键",f"- 与 v2fly 标签同名：{len(m['keys_matching_v2fly_label_name'])}",f"- 未与 v2fly 标签同名：{len(m['keys_not_matching_v2fly_label_name'])}","",
 "未与 v2fly 同名的配置键：",", ".join(m["keys_not_matching_v2fly_label_name"]),"",
 "## 5. 许可证与输入边界","","MetaCubeX 配置文件自身 GPL-3.0 许可不自动覆盖第三方输入，也不自动批准生成的 geosite.dat/geosite.db/MRS/SRS。","",
 "仍需保持 review 的输入："]
 lines += ["- "+x for x in m["input_license_review"]["review_only_inputs"]]
 lines += ["","未解决的构建输入路径："]
 lines += ["- "+x for x in m["input_license_review"]["unresolved_build_paths"]]
 lines += ["","## 6. 后续工作","",
 "1. 将 v2fly 独有的 kingdee、nfnews、xinhua 保留为独立来源差异，不静默丢弃。",
 "2. 对 sing-geosite 属性变体建立属性字典和语义映射；本次识别 ads、cn、telemetry、!cn 四类。",
 "3. 对 MetaCubeX 配置键建立逐键依赖图，逐条确认输入路径、固定版本和许可证。",
 "4. Database 分别保留 source_label、normalized_label、attribute、source_id 和 content_hash；禁止只按标签名合并。",
 "5. 许可审查完成前，xishang、XIU2 混合列表及 MetaCubeX 编译产物不得进入公开分发。",""]
 return "\n".join(lines)

def main():
 p=argparse.ArgumentParser(); p.add_argument("--json",type=Path,default=Path("reports/geosite-label-coverage.json")); p.add_argument("--markdown",type=Path,default=Path("reports/GEOSITE_LABEL_COVERAGE.md")); a=p.parse_args()
 report=build_report(); a.json.parent.mkdir(parents=True,exist_ok=True); a.markdown.parent.mkdir(parents=True,exist_ok=True)
 a.json.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 a.markdown.write_text(render_markdown(report),encoding="utf-8")
 print(f"GEOSITE LABEL AUDIT OK: v2fly={report['v2fly']['label_count']}, sing stable={report['sing_geosite']['stable']['rule_set_file_count']}, sing unstable={report['sing_geosite']['unstable']['rule_set_file_count']}, MetaCubeX keys={report['metacubex']['unique_config_key_count']}")

if __name__=="__main__": main()
