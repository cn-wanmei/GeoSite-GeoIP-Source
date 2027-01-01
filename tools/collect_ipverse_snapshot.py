#!/usr/bin/env python3
"""Collect one pinned ipverse CC0 product into an immutable Source snapshot."""
from __future__ import annotations
import argparse, hashlib, ipaddress, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path

PRODUCTS = {
 "as-ip-blocks": {"repo":"ipverse/as-ip-blocks","commit":"5e04faf85910a460da324ac2fae514f890fc7d22","prefix":"as/","kind":"asn-prefix","license_scope":"dataset","semantic":"BGP announced AS prefixes observed within the upstream 90-day window"},
 "as-metadata": {"repo":"ipverse/as-metadata","commit":"88e788704a02e73521e64e092fc576ba3fd24787","prefix":None,"kind":"asn-metadata","license_scope":"dataset","semantic":"ASN handle, organization and registration metadata; derived connectivity fields remain source-labelled"},
 "country-ip-blocks": {"repo":"ipverse/country-ip-blocks","commit":"69be18f77c1e71c7875682ed4cd3702bb324109a","prefix":"country/","kind":"rir-registration-country-prefix","license_scope":"dataset","semantic":"RIR delegation country; not physical geolocation"},
 "geo-ip-blocks": {"repo":"ipverse/geo-ip-blocks","commit":"3111af18fd633592809f0610378d726c6c9f7bc1","prefix":"country/","kind":"network-registration-country-prefix","license_scope":"repository","semantic":"Network registration country; not actual traffic geolocation"},
}
def run(args,cwd=None): return subprocess.check_output(args,cwd=cwd,text=True).strip()
def sha256(data): return hashlib.sha256(data).hexdigest()
def git_blob_sha(data): return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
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
 if product=="as-ip-blocks": errors=validate_asn_dataset(value)
 elif product=="country-ip-blocks": errors=validate_country_dataset(value)
 else: errors=validate_registration_country_dataset(value)
 if errors: raise ValueError("; ".join(errors[:10]))
 return 1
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
 tree_raw=subprocess.check_output(["git","ls-tree","-r","-z",commit],cwd=repo)
 blob_map={}
 for entry in tree_raw.split(bytes([0])):
  if not entry: continue
  meta,path=entry.split(bytes([9]),1)
  mode,obj_type,oid=meta.decode("ascii").split()
  if obj_type=="blob": blob_map[path.decode("utf-8")]=oid
 names=list(blob_map)
 if not names: raise SystemExit("empty upstream tree")
 if a.product=="as-metadata": data_names=[x for x in names if x in ("as.csv","as.json")]
 else: data_names=[x for x in names if x.startswith(spec["prefix"]) and x.endswith((".json",".txt"))]
 if not data_names: raise SystemExit("no data files matched product scope")
 for required in ("README.md","LICENSE"):
  if required not in names: raise SystemExit("missing "+required)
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
 records=[]; total=0; validation=0
 for rel in sorted(data_names):
  source=repo/rel; raw=source.read_bytes()
  expected_blob=blob_map[rel]
  actual_blob=git_blob_sha(raw)
  if expected_blob!=actual_blob: raise SystemExit("Git blob SHA mismatch: "+rel)
  if rel.endswith(".json"):
   if a.product=="as-metadata" and rel=="as.json": validation+=validate_as_json(raw)
   else: validation+=validate_json_product(a.product,raw)
  elif rel.endswith(".csv"):
   from tools.validate_ipverse_as_metadata import validate_as_metadata_csv
   errors,count=validate_as_metadata_csv(source)
   if errors: raise SystemExit("CSV validation failed: "+str(errors[:10]))
   validation+=count
  elif rel.endswith(".txt"): validation+=validate_text_prefixes(raw,rel)
  out=target/rel; out.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source,out)
  records.append({"schema_version":"1.0.0","source_id":"geoip.ipverse."+a.product,"dataset_kind":spec["kind"],"upstream_repository":spec["repo"],"upstream_commit":commit,"upstream_tree_sha":tree,"source_path":rel,"git_blob_sha":expected_blob,"sha256":sha256(raw),"size_bytes":len(raw),"captured_at":a.captured_at,"license":"CC0-1.0","license_scope":spec["license_scope"],"license_status":"approved","fetch_allowed":True,"retain_allowed":True,"public_distribution_allowed":True,"semantic_scope":spec["semantic"]})
  total+=len(raw)
 with jsonl_path.open("w",encoding="utf-8",newline="\n") as f:
  for rec in records: f.write(json.dumps(rec,ensure_ascii=False,sort_keys=True)+"\n")
 license_raw=(repo/"LICENSE").read_bytes(); readme_raw=(repo/"README.md").read_bytes()
 summary={"schema_version":"1.0.0","source_id":"geoip.ipverse."+a.product,"product":a.product,"upstream_repository":spec["repo"],"commit_sha":commit,"tree_sha":tree,"captured_at":a.captured_at,"data_file_count":len(records),"data_total_bytes":total,"validation_record_count":validation,"manifest_jsonl":str(jsonl_path),"license":"CC0-1.0","license_scope":spec["license_scope"],"license_file_sha256":sha256(license_raw),"readme_sha256":sha256(readme_raw),"semantic_scope":spec["semantic"],"public_distribution_allowed":True}
 summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (target/"UPSTREAM_MANIFEST.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__": main()
