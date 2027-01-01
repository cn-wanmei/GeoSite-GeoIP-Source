#!/usr/bin/env python3
"""Collect one pinned ipverse CC0 product into an immutable Source snapshot."""
from __future__ import annotations
import argparse,pathlib, hashlib, ipaddress, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

PRODUCTS = {
 "as-ip-blocks": {"repo":"ipverse/as-ip-blocks","commit":"40ffa5748c259b53601693136b2c0c2edeab875e","prefix":"as/","kind":"asn-prefix","license_scope":"dataset","semantic":"BGP announced AS prefixes observed within the upstream 90-day window","tree_sha":"f83a937d7fedb6af8c7c4430e32a1e18b9b4d1c3","readme_blob":"1e81501f1d7b8f43030d4eb17e3685ada0ba0cbe","license_blob":"0e259d42c996742e9e3cba14c677129b2c1b6311"},
 "as-metadata": {"repo":"ipverse/as-metadata","commit":"9559136c58f952ffdb49409b60df0b61d646746a","prefix":None,"kind":"asn-metadata","license_scope":"dataset","semantic":"ASN handle, organization and registration metadata; derived connectivity fields remain source-labelled","tree_sha":"8628c4c321a9ab1401d01ab261ee4e12e76e9a8c","readme_blob":"9c9c866c75f0e51fb440e5d8274b3c000b6f5783","license_blob":"0e259d42c996742e9e3cba14c677129b2c1b6311"},
 "country-ip-blocks": {"repo":"ipverse/country-ip-blocks","commit":"fb7e0ec0b31775074eb1c5c6e663561a657ce99c","prefix":"country/","kind":"rir-registration-country-prefix","license_scope":"dataset","semantic":"RIR delegation country; not physical geolocation","tree_sha":"8e5241d13bab2e04c8963f158d19124df942be81","readme_blob":"2380abded22eeb69b46147ffc4cff1d25538b411","license_blob":"0e259d42c996742e9e3cba14c677129b2c1b6311"},
 "geo-ip-blocks": {"repo":"ipverse/geo-ip-blocks","commit":"30183ebfa7696511c2cb0f0516def6d171176695","prefix":"country/","kind":"network-registration-country-prefix","license_scope":"repository","semantic":"Network registration country; not actual traffic geolocation","tree_sha":"9496d6a30a1a37d1261aeb4e5081c4746bc8e2c1","readme_blob":"c4e96e0ffbd2dcda3bab78b7b1b023294922995d","license_blob":"0e259d42c996742e9e3cba14c677129b2c1b6311"},
}
def run(args,cwd=None): return subprocess.check_output(args,cwd=cwd,text=True).strip()
def sha256(data): return hashlib.sha256(data).hexdigest()
def git_blob_sha(data): return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+bytes([0])+data).hexdigest()
def parse_git_tree(tree_raw):
 result={}
 for entry in tree_raw.split(bytes([0])):
  if not entry: continue
  meta,path=entry.split(bytes([9]),1)
  mode,obj_type,oid=meta.decode("ascii").split()
  if obj_type=="blob": result[path.decode("utf-8")]=oid
 return result
def validate_text_prefixes(data,path):
 text=data.decode("utf-8"); expected=4 if "ipv4" in path else 6 if "ipv6" in path else None
 if expected is None: raise ValueError("cannot infer IP family: "+path)
 count=0
 for line_no,line in enumerate(text.splitlines(),1):
  line=line.strip()
  if not line or line.startswith("#"): continue
  net=ipaddress.ip_network(line,strict=True)
  if net.version!=expected: raise ValueError(f"{path}:{line_no}: wrong IP family")
  count+=1
 return count
def validate_as_json(data):
 value=json.loads(data)
 if not isinstance(value,list): raise ValueError("as.json must be an array")
 seen=set()
 for i,row in enumerate(value):
  if not isinstance(row,dict): raise ValueError(f"as.json[{i}] must be an object")
  asn=row.get("asn")
  if not isinstance(asn,int) or isinstance(asn,bool) or not 0<=asn<=4294967295: raise ValueError(f"as.json[{i}] invalid ASN")
  if asn in seen: raise ValueError(f"as.json duplicate ASN {asn}")
  seen.add(asn); md=row.get("metadata")
  if md is not None and not isinstance(md,dict): raise ValueError(f"as.json[{i}].metadata invalid")
  if isinstance(md,dict) and (not str(md.get("handle") or "").strip() or not str(md.get("description") or "").strip()):
   raise ValueError(f"as.json[{i}] missing handle/description")
 return len(value)
def validate_json_product(product,data):
 from tools.validate_ipverse_prefixes import validate_asn_dataset,validate_country_dataset,validate_registration_country_dataset
 value=json.loads(data)
 warnings=[]
 if product=="as-ip-blocks":
  errors=validate_asn_dataset(value)
  structural=[e for e in errors if not e.startswith("metadata.")]
  if structural: raise ValueError("; ".join(structural[:10]))
  metadata=value.get("metadata") if isinstance(value,dict) else None
  if metadata is None: warnings.append("metadata unavailable; prefix record retained")
  elif not isinstance(metadata,dict): raise ValueError("metadata must be an object or null")
  else:
   missing=[k for k in ("handle","description") if not isinstance(metadata.get(k),str) or not metadata[k].strip()]
   if missing: warnings.append("metadata fields unavailable: "+",".join(missing))
 elif product=="country-ip-blocks": errors=validate_country_dataset(value)
 else: errors=validate_registration_country_dataset(value)
 if product!="as-ip-blocks" and errors: raise ValueError("; ".join(errors[:10]))
 return 1,warnings
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--product",choices=sorted(PRODUCTS),required=True)
 p.add_argument("--upstream-dir",type=Path,required=True)
 p.add_argument("--repo-root",type=Path,default=Path("."))
 p.add_argument("--captured-at",default=datetime.now(timezone.utc).isoformat())
 a=p.parse_args(); spec=PRODUCTS[a.product]; repo=a.upstream_dir
 commit=run(["git","rev-parse","HEAD"],repo)
 if commit!=spec["commit"]: raise SystemExit(f"wrong upstream commit {commit}, expected {spec['commit']}")
 tree=run(["git","rev-parse",commit+"^{tree}"],repo)
 if tree!=spec["tree_sha"]: raise SystemExit("upstream tree SHA mismatch")
 tree_raw=subprocess.check_output(["git","ls-tree","-r","-z",commit],cwd=repo)
 blob_map=parse_git_tree(tree_raw)
 names=list(blob_map)
 if not names: raise SystemExit("empty upstream tree")
 if a.product=="as-metadata": data_names=[x for x in names if x in ("as.csv","as.json")]
 else: data_names=[x for x in names if x.startswith(spec["prefix"]) and x.endswith((".json",".txt"))]
 if not data_names: raise SystemExit("no data files matched product scope")
 for required in ("README.md","LICENSE"):
  if required not in names: raise SystemExit("missing "+required)
 if blob_map["README.md"]!=spec["readme_blob"] or blob_map["LICENSE"]!=spec["license_blob"]: raise SystemExit("README/LICENSE blob SHA mismatch")
 license_text=(repo/"LICENSE").read_text(encoding="utf-8",errors="replace")
 if "CC0" not in license_text: raise SystemExit("pinned LICENSE does not contain CC0")
 readme=(repo/"README.md").read_text(encoding="utf-8",errors="replace")
 if a.product!="geo-ip-blocks" and "CC0" not in readme: raise SystemExit("dataset-level CC0 notice missing from README")
 commit_root=f"sources/geoip/ipverse/{a.product}/{commit}"; target=a.repo_root/commit_root
 if target.exists(): raise SystemExit("immutable snapshot already exists; refusing overwrite")
 target.mkdir(parents=True)
 for name in ("README.md","LICENSE"): shutil.copyfile(repo/name,target/name)
 manifest_dir=a.repo_root/"manifests/generated/geoip/ipverse"/a.product
 manifest_dir.mkdir(parents=True,exist_ok=True)
 jsonl_path=manifest_dir/(commit+".jsonl"); summary_path=manifest_dir/(commit+".json")
 records=[]; total=0; validation=0; metadata_warnings=[]
 for rel in sorted(data_names):
  source=repo/rel; raw=source.read_bytes()
  expected_blob=blob_map[rel]
  actual_blob=git_blob_sha(raw)
  if expected_blob!=actual_blob: raise SystemExit("Git blob SHA mismatch: "+rel)
  if rel.endswith(".json"):
   if a.product=="as-metadata" and rel=="as.json": validation+=validate_as_json(raw)
   else:
    n,warnings=validate_json_product(a.product,raw); validation+=n
    if warnings: metadata_warnings.append({"path":rel,"warnings":warnings})
  elif rel.endswith(".csv"):
   from tools.validate_ipverse_as_metadata import validate_as_metadata_csv
   errors,count=validate_as_metadata_csv(source)
   if errors: raise SystemExit("CSV validation failed: "+str(errors[:10]))
   validation+=count
  elif rel.endswith(".txt"): validation+=validate_text_prefixes(raw,rel)
  out=target/rel; out.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source,out)
  records.append({"schema_version":"1.0.0","source_id":"geoip.ipverse."+a.product,"dataset_kind":spec["kind"],"upstream_repository":spec["repo"],"upstream_commit":commit,"upstream_tree_sha":tree,"source_path":rel,"git_blob_sha":expected_blob,"sha256":sha256(raw),"size_bytes":len(raw),"captured_at":a.captured_at,"license":"CC0-1.0","license_scope":spec["license_scope"],"license_status":"approved","fetch_allowed":True,"retain_allowed":True,"public_distribution_allowed":True,"semantic_scope":spec["semantic"]})
  total+=len(raw)
 # Compact per-file manifest (path/git_blob_sha/sha256/size_bytes), the
 # format Database parse + verify consume; previously a separate publish
 # workflow compacted it, which the Release-asset flow replaced (2027-01-02).
 extensions={}
 with jsonl_path.open("w",encoding="utf-8",newline="\n") as f:
  for rec in records:
   compact={"path":rec["source_path"],"git_blob_sha":rec["git_blob_sha"],"sha256":rec["sha256"],"size_bytes":rec["size_bytes"]}
   f.write(json.dumps(compact,separators=(",",":"))+"\n")
   suffix=pathlib.Path(rec["source_path"]).suffix
   extensions[suffix]=extensions.get(suffix,0)+1
 manifest_bytes=jsonl_path.stat().st_size
 if manifest_bytes>=90*1024*1024: raise SystemExit("compacted manifest approaches GitHub single-file limit")
 license_raw=(repo/"LICENSE").read_bytes(); readme_raw=(repo/"README.md").read_bytes()
 summary={"schema_version":"1.0.0","source_id":"geoip.ipverse."+a.product,"product":a.product,"upstream_repository":spec["repo"],"commit_sha":commit,"tree_sha":tree,"captured_at":a.captured_at,"data_file_count":len(records),"data_total_bytes":total,"validation_record_count":validation,"metadata_warning_file_count":len(metadata_warnings),"metadata_warning_count":sum(len(x["warnings"]) for x in metadata_warnings),"metadata_warning_samples":metadata_warnings[:20],"manifest_jsonl":str(jsonl_path),"manifest_record_schema":["path","git_blob_sha","sha256","size_bytes"],"manifest_record_count":len(records),"manifest_bytes":manifest_bytes,"data_file_counts_by_extension":extensions,"manifest_compacted":True,"license":"CC0-1.0","license_scope":spec["license_scope"],"license_file_sha256":sha256(license_raw),"license_file_blob_sha":blob_map["LICENSE"],"readme_sha256":sha256(readme_raw),"readme_blob_sha":blob_map["README.md"],"semantic_scope":spec["semantic"],"public_distribution_allowed":True}
 summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (target/"UPSTREAM_MANIFEST.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__": main()
