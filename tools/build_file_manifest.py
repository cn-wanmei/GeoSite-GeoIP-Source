#!/usr/bin/env python3
"""Build metadata-only file manifests from immutable Git tree snapshots; never downloads file contents."""
from __future__ import annotations
import argparse, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API = "https://api.github.com"
GEOsite_IDS = [
 "geosite.v2fly.domain-list-community",
 "geosite.sagernet.sing-geosite-stable",
 "geosite.sagernet.sing-geosite-unstable",
 "geosite.felixonmars.dnsmasq-china-list",
 "geosite.gfwlist.gfwlist",
 "geosite.crazy-max.windows-spy-blocker",
 "geosite.metacubex.meta-rules-dat-config-files",
]
GEOIP_IDS = [
 "geoip.v2fly.geoip",
 "geoip.loyalsoldier.geoip",
 "geoip.china-operator-ip",
]
TARGETS = {
 "geosite.v2fly.domain-list-community": {"repo":"v2fly/domain-list-community","prefix":"data/","suffix":None,"scope":"geosite","artifact_type":"source-metadata-only"},
 "geosite.sagernet.sing-geosite-stable": {"repo":"SagerNet/sing-geosite","prefix":"","suffix":".srs","scope":"geosite","artifact_type":"source-metadata-only"},
 "geosite.sagernet.sing-geosite-unstable": {"repo":"SagerNet/sing-geosite","prefix":"","suffix":".srs","scope":"geosite","artifact_type":"source-metadata-only"},
 "geosite.felixonmars.dnsmasq-china-list": {"repo":"felixonmars/dnsmasq-china-list","exact_paths":["accelerated-domains.china.conf","google.china.conf","apple.china.conf"],"scope":"geosite","artifact_type":"raw-source-file"},
 "geosite.gfwlist.gfwlist": {"repo":"gfwlist/gfwlist","exact_paths":["gfwlist.txt"],"scope":"geosite","artifact_type":"raw-source-file"},
 "geosite.crazy-max.windows-spy-blocker": {"repo":"crazy-max/WindowsSpyBlocker","exact_paths":["data/hosts/spy.txt","data/hosts/update.txt","data/hosts/extra.txt"],"scope":"geosite","artifact_type":"raw-source-file"},
 "geosite.metacubex.meta-rules-dat-config-files": {"repo":"MetaCubeX/meta-rules-dat","exact_paths":["configs/geosite.yaml","configs/geosite-lite.yaml","patches/cn-remove.txt"],"scope":"geosite","artifact_type":"generator-config"},
 "geoip.v2fly.geoip": {"repo":"v2fly/geoip","exact_paths":["config.json"],"scope":"geoip","artifact_type":"generator-config"},
 "geoip.loyalsoldier.geoip": {"repo":"Loyalsoldier/geoip","exact_paths":["text/cloudflare.txt","text/cloudfront.txt","text/facebook.txt","text/fastly.txt","text/google.txt","text/netflix.txt","text/private.txt","text/telegram.txt","text/tor.txt","text/twitter.txt"],"scope":"geoip","artifact_type":"raw-source-file"},
 "geoip.china-operator-ip": {"repo":"gaoyifan/china-operator-ip","prefix":"","suffix":".txt","root_only":True,"scope":"geoip","artifact_type":"raw-source-file"},
}

def github_json(url):
 headers={"Accept":"application/vnd.github+json","User-Agent":"GeoSite-GeoIP-Source"}
 if os.getenv("GITHUB_TOKEN"): headers["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
 try:
  with urlopen(Request(url,headers=headers),timeout=60) as r: return json.loads(r.read().decode())
 except (HTTPError,URLError,TimeoutError) as e: raise RuntimeError(f"GitHub API request failed: {url}: {e}") from e

def select_files(tree,target):
 if tree.get("truncated"): raise RuntimeError("Git tree is truncated; refusing incomplete manifest")
 selected=[]
 for item in tree.get("tree",[]):
  if item.get("type")!="blob": continue
  path=item["path"]
  if "exact_paths" in target:
   if path not in target["exact_paths"]: continue
  else:
   if not path.startswith(target.get("prefix","")): continue
   if target.get("suffix") and not path.endswith(target["suffix"]): continue
   if target.get("root_only") and "/" in path: continue
  selected.append(item)
 return sorted(selected,key=lambda x:x["path"])

def build_entry(source,item,captured_at,target=None):
 # Backward-compatible default for callers using the original three-argument API.
 if target is None:
  target={"scope":source.get("dataset_kind","unknown"),"artifact_type":"source-metadata-only"}
 repo,commit,path=source["repository"],source["commit_sha"],item["path"]
 status=source.get("license_status","review")
 fetch_allowed=source.get("fetch_allowed",status in {"approved","approved-with-obligations"})
 retain_allowed=source.get("retain_allowed",status in {"approved","approved-with-obligations"})
 public_allowed=source.get("public_distribution_allowed",status=="approved")
 license_file=source.get("license_file","LICENSE")
 evidence=source.get("evidence_urls") or [f"https://github.com/{repo}/blob/{commit}/{license_file}"]
 return {"schema_version":"1.0.0","source_id":source["source_id"],"dataset_kind":source["dataset_kind"],"service_or_category":Path(path).stem,
 "upstream":{"repository":repo,"web_url":f"https://github.com/{repo}","web_file_url":f"https://github.com/{repo}/blob/{commit}/{path}","ref_type":"commit","ref_name":commit,"commit_sha":commit,"source_path":path,"upstream_default_branch":source.get("ref"),"content_format":Path(path).suffix.lstrip(".") or "text","upstream_license_file":license_file},
 "snapshot":{"immutable":True,"captured_at":captured_at,"tree_or_blob_sha":item["sha"],"etag":None,"last_modified":None},
 "artifact":{"artifact_type":target.get("artifact_type","source-metadata-only"),"file_name":Path(path).name,"sha256":None,"sha256_status":"not-yet-collected","size_bytes":item.get("size",0),"content_retention":"metadata-only"},
 "provenance":[],"license_review":{"status":status,"declared_license":source.get("license"),"license_scope":source.get("license_scope","repository"),"evidence_urls":evidence,"obligations":source.get("license_obligations",[]),"review_notes":source.get("reason","逐文件许可审查尚未完成。"),"reviewed_at":None},
 "collection_policy":{"fetch_allowed":fetch_allowed,"retain_allowed":retain_allowed,"public_distribution_allowed":public_allowed,"retention_days":None,"required_attribution":source.get("required_attribution"),"policy_notes":"仅生成 Git tree 元数据 dry-run，不下载或保留内容；权限字段反映 catalog 的许可决策。"},
 "tags":["metadata-only","dry-run",target["scope"],f"license-{status}"]}

def compare_file_sets(stable,unstable):
 a={x["path"]:x["sha"] for x in stable}; b={x["path"]:x["sha"] for x in unstable}; common=set(a)&set(b)
 return {"stable_count":len(a),"unstable_count":len(b),"common_path_count":len(common),"stable_only_paths":sorted(set(a)-set(b)),"unstable_only_paths":sorted(set(b)-set(a)),"same_path_different_blob_count":sum(a[p]!=b[p] for p in common),"same_path_same_blob_count":sum(a[p]==b[p] for p in common)}

def run_scope(scope,catalog,args,validator,captured):
 ids=GEOsite_IDS if scope=="geosite" else GEOIP_IDS if scope=="geoip" else GEOsite_IDS+GEOIP_IDS
 sources={x["source_id"]:x for x in catalog["sources"]}; trees={}; selected={}
 for sid in ids:
  target=TARGETS[sid]; source=sources[sid]; commit=source["commit_sha"]
  tree=github_json(f"{API}/repos/{target['repo']}/git/trees/{commit}?recursive=1")
  if tree.get("sha")!=commit: raise RuntimeError(f"{sid}: commit/tree identity mismatch")
  files=select_files(tree,target)
  if not files: raise RuntimeError(f"{sid}: no matching files")
  trees[sid]=tree; selected[sid]=files; args.out_dir.mkdir(parents=True,exist_ok=True)
  out=args.out_dir/f"{sid}.jsonl"
  with out.open("w",encoding="utf-8",newline="\n") as stream:
   for item in files:
    entry=build_entry(source,item,captured,target); errors=list(validator.iter_errors(entry))
    if errors: raise RuntimeError(f"{sid} {item['path']}: schema validation failed: {errors[0].message}")
    stream.write(json.dumps(entry,ensure_ascii=False,sort_keys=True)+"\n")
  print(f"{sid}: {len(files)} metadata entries -> {out}")
 report={"report_version":"1.0.0","source_scope":scope,"captured_at":captured,"mode":"read-only-dry-run","content_downloaded":False,"content_sha256_computed":False,"raw_files_retained":False,
 "license_gate":"Per-source catalog license states are reflected; this execution remains metadata-only and downloads no content",
 "sources":{sid:{"repository":TARGETS[sid]["repo"],"commit_sha":sources[sid]["commit_sha"],"tree_sha":trees[sid]["sha"],"tree_truncated":trees[sid].get("truncated",False),"selected_file_count":len(selected[sid]),"first_path":selected[sid][0]["path"],"last_path":selected[sid][-1]["path"]} for sid in ids},
 "limitations":["Git blob SHA is not downloaded-content SHA-256.","Repository license approval is limited to the exact paths and immutable commits recorded in the source catalog.","Generator configs describe build inputs; they are not themselves the generated GeoIP database.","China Operator IP BGP-derived and RIR-derived lists retain distinct semantics."]}
 if scope=="geosite":
  report["sing_stable_vs_unstable"]=compare_file_sets(selected["geosite.sagernet.sing-geosite-stable"],selected["geosite.sagernet.sing-geosite-unstable"])
 args.report.parent.mkdir(parents=True,exist_ok=True)
 args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(f"{scope.upper()} DRY-RUN OK: {sum(map(len,selected.values()))} file metadata entries")

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--catalog",type=Path,default=Path("manifests/upstream-sources.json"))
 p.add_argument("--schema",type=Path,default=Path("schemas/source-manifest.schema.json"))
 p.add_argument("--out-dir",type=Path,default=Path("reports/file-manifests"))
 p.add_argument("--report",type=Path,default=Path("reports/geosite-dry-run.json"))
 p.add_argument("--scope",choices=["geosite","geoip","all"],default="geosite")
 a=p.parse_args()
 from jsonschema import Draft202012Validator,FormatChecker
 catalog=json.loads(a.catalog.read_text(encoding="utf-8")); schema=json.loads(a.schema.read_text(encoding="utf-8"))
 validator=Draft202012Validator(schema,format_checker=FormatChecker())
 captured=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
 if a.scope=="all":
  run_scope("geosite",catalog,a,validator,captured)
  geoip_args=argparse.Namespace(**vars(a)); geoip_args.report=Path("reports/geoip-dry-run.json")
  run_scope("geoip",catalog,geoip_args,validator,captured)
 else: run_scope(a.scope,catalog,a,validator,captured)

if __name__=="__main__":
 try: main()
 except Exception as e: print(f"ERROR: {e}",file=sys.stderr); raise SystemExit(2)
