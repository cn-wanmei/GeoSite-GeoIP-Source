#!/usr/bin/env python3
"""独立复算 ipverse 四产品文件 manifest 的 SHA256、Git blob SHA 和大小。"""
import argparse, hashlib, json, sys
from collections import Counter
from pathlib import Path, PurePosixPath

PRODUCTS={
 "as-ip-blocks":"5e04faf85910a460da324ac2fae514f890fc7d22",
 "as-metadata":"88e788704a02e73521e64e092fc576ba3fd24787",
 "country-ip-blocks":"69be18f77c1e71c7875682ed4cd3702bb324109a",
 "geo-ip-blocks":"3111af18fd633592809f0610378d726c6c9f7bc1",
}
EXCLUDED={"LICENSE","README.md","UPSTREAM_MANIFEST.json"}

def sha256(data):
 return hashlib.sha256(data).hexdigest()

def git_blob_sha(data):
 return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def safe_relative(value):
 p=PurePosixPath(value)
 if p.is_absolute() or not p.parts or ".." in p.parts or "." in p.parts:
  raise ValueError(f"unsafe manifest path: {value!r}")
 return p

def verify_product(root,product,commit):
 summary_path=root/"manifests/generated/geoip/ipverse"/product/(commit+".json")
 manifest_path=root/"manifests/generated/geoip/ipverse"/product/(commit+".jsonl")
 snapshot=root/"sources/geoip/ipverse"/product/commit
 summary=json.loads(summary_path.read_text(encoding="utf-8"))
 if summary.get("product")!=product or summary.get("commit_sha")!=commit:
  raise ValueError(f"{product}: summary identity mismatch")
 if summary.get("license")!="CC0-1.0" or summary.get("license_scope") not in {"dataset","repository"}:
  raise ValueError(f"{product}: unexpected license gate")
 if summary.get("manifest_compacted") is not True:
  raise ValueError(f"{product}: manifest is not compacted")
 up=json.loads((snapshot/"UPSTREAM_MANIFEST.json").read_text(encoding="utf-8"))
 for key in ("product","commit_sha","tree_sha","data_file_count","data_total_bytes","manifest_record_count","manifest_bytes","license","license_scope"):
  if up.get(key)!=summary.get(key):
   raise ValueError(f"{product}: UPSTREAM_MANIFEST mismatch for {key}")
 lic=(snapshot/"LICENSE").read_bytes()
 readme=(snapshot/"README.md").read_bytes()
 if sha256(lic)!=summary["license_file_sha256"] or git_blob_sha(lic)!=summary["license_file_blob_sha"]:
  raise ValueError(f"{product}: LICENSE integrity mismatch")
 if sha256(readme)!=summary["readme_sha256"] or git_blob_sha(readme)!=summary["readme_blob_sha"]:
  raise ValueError(f"{product}: README integrity mismatch")
 seen=set();ext=Counter();count=total=0
 with manifest_path.open(encoding="utf-8") as stream:
  for no,line in enumerate(stream,1):
   if not line.strip(): continue
   rec=json.loads(line); rel=safe_relative(rec["path"])
   if str(rel) in seen: raise ValueError(f"{product}: duplicate manifest path {rel}")
   seen.add(str(rel))
   path=snapshot.joinpath(*rel.parts)
   if not path.is_file(): raise ValueError(f"{product}: missing data file {rel}")
   data=path.read_bytes()
   if len(data)!=rec["size_bytes"]: raise ValueError(f"{product}:{rel}: size mismatch")
   if sha256(data)!=rec["sha256"]: raise ValueError(f"{product}:{rel}: SHA256 mismatch")
   if git_blob_sha(data)!=rec["git_blob_sha"]: raise ValueError(f"{product}:{rel}: Git blob SHA mismatch")
   count+=1;total+=len(data);ext[path.suffix]+=1
 if count!=summary["data_file_count"] or count!=summary["manifest_record_count"]:
  raise ValueError(f"{product}: record count mismatch {count}")
 if total!=summary["data_total_bytes"]:
  raise ValueError(f"{product}: total bytes mismatch {total}")
 actual={str(p.relative_to(snapshot)) for p in snapshot.rglob("*") if p.is_file() and p.name not in EXCLUDED}
 if actual!=seen:
  raise ValueError(f"{product}: actual file set mismatch missing={len(seen-actual)} extra={len(actual-seen)}")
 if dict(ext)!=summary["data_file_counts_by_extension"]:
  raise ValueError(f"{product}: extension count mismatch")
 return {"product":product,"commit_sha":commit,"files":count,"bytes":total,"manifest_bytes":manifest_path.stat().st_size,"sha256_checked":count,"git_blob_checked":count,"extensions":dict(ext)}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--repo-root",type=Path,default=Path("."));a=p.parse_args()
 results=[]
 try:
  for product,commit in PRODUCTS.items():
   r=verify_product(a.repo_root,product,commit);results.append(r);print(json.dumps(r,ensure_ascii=False))
 except (OSError,KeyError,TypeError,ValueError,json.JSONDecodeError) as exc:
  print(f"ERROR: {exc}",file=sys.stderr);return 2
 print(json.dumps({"status":"success","products":len(results),"files":sum(x["files"] for x in results),"bytes":sum(x["bytes"] for x in results),"checks":sum(x["sha256_checked"] for x in results)},ensure_ascii=False))
 return 0
if __name__=="__main__":raise SystemExit(main())
