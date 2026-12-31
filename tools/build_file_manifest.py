#!/usr/bin/env python3
"""Build metadata-only file manifests from immutable Git tree snapshots; never downloads file contents."""
from __future__ import annotations
import argparse, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
API = "https://api.github.com"
TARGETS = {
 "geosite.v2fly.domain-list-community":{"repo":"v2fly/domain-list-community","prefix":"data/","suffix":None},
 "geosite.sagernet.sing-geosite-stable":{"repo":"SagerNet/sing-geosite","prefix":"","suffix":".srs"},
 "geosite.sagernet.sing-geosite-unstable":{"repo":"SagerNet/sing-geosite","prefix":"","suffix":".srs"}}
def github_json(url):
 headers={"Accept":"application/vnd.github+json","User-Agent":"GeoSite-GeoIP-Source"}
 if os.getenv("GITHUB_TOKEN"): headers["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
 try:
  with urlopen(Request(url,headers=headers),timeout=60) as r: return json.loads(r.read().decode())
 except (HTTPError,URLError,TimeoutError) as e: raise RuntimeError(f"GitHub API request failed: {url}: {e}") from e
def select_files(tree,target):
 if tree.get("truncated"): raise RuntimeError("Git tree is truncated; refusing incomplete manifest")
 return sorted([x for x in tree.get("tree",[]) if x.get("type")=="blob" and x["path"].startswith(target["prefix"]) and (not target["suffix"] or x["path"].endswith(target["suffix"]))],key=lambda x:x["path"])
def build_entry(source,item,captured_at):
 repo,commit,path=source["repository"],source["commit_sha"],item["path"]
 return {"schema_version":"1.0.0","source_id":source["source_id"],"dataset_kind":source["dataset_kind"],"service_or_category":Path(path).stem,
 "upstream":{"repository":repo,"web_url":f"https://github.com/{repo}","web_file_url":f"https://github.com/{repo}/blob/{commit}/{path}","ref_type":"commit","ref_name":commit,"commit_sha":commit,"source_path":path,"upstream_default_branch":source.get("upstream_default_branch"),"content_format":Path(path).suffix.lstrip(".") or "text","upstream_license_file":"LICENSE"},
 "snapshot":{"immutable":True,"captured_at":captured_at,"tree_or_blob_sha":item["sha"],"etag":None,"last_modified":None},
 "artifact":{"artifact_type":"source-metadata-only","file_name":Path(path).name,"sha256":None,"sha256_status":"not-yet-collected","size_bytes":item.get("size",0),"content_retention":"metadata-only"},
 "provenance":[],"license_review":{"status":source["license_status"],"declared_license":source.get("license"),"license_scope":"repository","evidence_urls":[f"https://github.com/{repo}/blob/{commit}/LICENSE"],"obligations":[],"review_notes":source.get("reason","逐文件许可审查尚未完成。"),"reviewed_at":None},
 "collection_policy":{"fetch_allowed":False,"retain_allowed":False,"public_distribution_allowed":False,"retention_days":None,"required_attribution":None,"policy_notes":"仅登记 Git tree 元数据；许可证未放行，禁止下载内容、长期保留和公开分发。"},
 "tags":["metadata-only","dry-run","license-review-pending"]}
def compare_file_sets(stable,unstable):
 a={x["path"]:x["sha"] for x in stable}; b={x["path"]:x["sha"] for x in unstable}; common=set(a)&set(b)
 return {"stable_count":len(a),"unstable_count":len(b),"common_path_count":len(common),"stable_only_paths":sorted(set(a)-set(b)),"unstable_only_paths":sorted(set(b)-set(a)),"same_path_different_blob_count":sum(a[p]!=b[p] for p in common),"same_path_same_blob_count":sum(a[p]==b[p] for p in common)}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--catalog",type=Path,default=Path("manifests/upstream-sources.json")); p.add_argument("--out-dir",type=Path,default=Path("reports/file-manifests")); p.add_argument("--report",type=Path,default=Path("reports/geosite-dry-run.json")); a=p.parse_args()
 catalog=json.loads(a.catalog.read_text(encoding="utf-8")); sources={x["source_id"]:x for x in catalog["sources"]}; captured=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z"); trees={}; selected={}
 for sid,target in TARGETS.items():
  source=sources[sid]; commit=source["commit_sha"]; tree=github_json(f"{API}/repos/{target['repo']}/git/trees/{commit}?recursive=1")
  if tree.get("sha")!=commit: raise RuntimeError(f"{sid}: commit/tree identity mismatch")
  files=select_files(tree,target)
  if not files: raise RuntimeError(f"{sid}: no matching files")
  trees[sid]=tree; selected[sid]=files; a.out_dir.mkdir(parents=True,exist_ok=True)
  out=a.out_dir/f"{sid}.jsonl"
  with out.open("w",encoding="utf-8",newline="\n") as f:
   for item in files: f.write(json.dumps(build_entry(source,item,captured),ensure_ascii=False,sort_keys=True)+"\n")
  print(f"{sid}: {len(files)} metadata entries -> {out}")
 report={"report_version":"1.0.0","captured_at":captured,"mode":"read-only-dry-run","content_downloaded":False,"content_sha256_computed":False,"raw_files_retained":False,"license_gate":"all three sources remain review; fetch/retain/publication disabled",
 "sources":{sid:{"repository":TARGETS[sid]["repo"],"commit_sha":sources[sid]["commit_sha"],"tree_sha":trees[sid]["sha"],"tree_truncated":trees[sid].get("truncated",False),"selected_file_count":len(selected[sid]),"first_path":selected[sid][0]["path"],"last_path":selected[sid][-1]["path"]} for sid in TARGETS},
 "sing_stable_vs_unstable":compare_file_sets(selected["geosite.sagernet.sing-geosite-stable"],selected["geosite.sagernet.sing-geosite-unstable"]),
 "limitations":["Git blob SHA is not downloaded-content SHA-256.","Repository license does not prove rights for every contributed dataset.","SRS comparison is path/blob identity only, not semantic equivalence."]}
 a.report.parent.mkdir(parents=True,exist_ok=True); a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); print(f"DRY-RUN OK: {sum(map(len,selected.values()))} file metadata entries")
if __name__=="__main__":
 try: main()
 except Exception as e: print(f"ERROR: {e}",file=sys.stderr); raise SystemExit(2)
