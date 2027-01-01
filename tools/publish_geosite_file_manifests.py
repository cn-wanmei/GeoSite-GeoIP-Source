#!/usr/bin/env python3
"""Publish immutable, versioned GeoSite file-level JSONL manifests for Database handoff."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from build_file_manifest import GEOsite_IDS

def read_jsonl(path:Path)->list[dict[str,Any]]:
 rows=[]
 for number,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
  if not line.strip(): continue
  try: rows.append(json.loads(line))
  except json.JSONDecodeError as exc: raise ValueError(f"{path}:{number}: invalid JSON: {exc}") from exc
 return rows

def stable_rows(rows:list[dict[str,Any]])->list[dict[str,Any]]:
 result=[]
 for row in rows:
  item=json.loads(json.dumps(row))
  item.get("snapshot",{}).pop("captured_at",None)
  result.append(item)
 return result

def policy_revision(rows:list[dict[str,Any]])->str:
 policies=[]
 for row in rows:
  policies.append({
   "license_review":row.get("license_review",{}),
   "collection_policy":row.get("collection_policy",{}),
   "policy_tags":[tag for tag in row.get("tags",[]) if str(tag).startswith("license-")],
  })
 canonical=json.dumps(policies,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
 return hashlib.sha256(canonical).hexdigest()[:16]

def publish_snapshots(catalog:dict[str,Any],input_dir:Path,output_dir:Path,source_ids:list[str]|None=None)->dict[str,int]:
 selected=source_ids or GEOsite_IDS
 sources={x["source_id"]:x for x in catalog.get("sources",[])}
 created=0; unchanged=0; total=0; policy_index=[]
 output_dir.mkdir(parents=True,exist_ok=True)
 for source_id in selected:
  source=sources.get(source_id)
  if source is None: raise ValueError(f"catalog missing source_id: {source_id}")
  commit=source.get("commit_sha")
  if not isinstance(commit,str) or len(commit)!=40: raise ValueError(f"{source_id}: missing pinned 40-character commit SHA")
  source_file=input_dir/f"{source_id}.jsonl"
  if not source_file.is_file(): raise ValueError(f"missing generated file-level JSONL: {source_file}")
  rows=read_jsonl(source_file)
  if not rows: raise ValueError(f"{source_id}: generated JSONL is empty")
  seen=set()
  for row in rows:
   if row.get("source_id")!=source_id: raise ValueError(f"{source_id}: JSONL contains another source_id")
   upstream=row.get("upstream",{})
   if upstream.get("commit_sha")!=commit: raise ValueError(f"{source_id}: JSONL commit differs from catalog pin")
   path=upstream.get("source_path")
   blob=row.get("snapshot",{}).get("tree_or_blob_sha")
   if not path or not isinstance(blob,str) or len(blob)!=40: raise ValueError(f"{source_id}: missing source path or Git blob SHA")
   if path in seen: raise ValueError(f"{source_id}: duplicate source path {path}")
   seen.add(path)
  total+=len(rows)
  revision=policy_revision(rows)
  statuses=sorted({row.get("license_review",{}).get("status","review") for row in rows})
  public_values=sorted({bool(row.get("collection_policy",{}).get("public_distribution_allowed",False)) for row in rows})
  if len(statuses)!=1 or len(public_values)!=1:
   raise ValueError(f"{source_id}: mixed license policy within one source snapshot")
  filename=f"{source_id}@{commit}.policy-{revision}.jsonl"
  target=output_dir/filename
  policy_index.append({
   "source_id":source_id,
   "upstream_commit":commit,
   "policy_revision":revision,
   "manifest_path":filename,
   "license_status":statuses[0],
   "public_distribution_allowed":public_values[0],
  })
  if target.exists():
   old_rows=read_jsonl(target)
   if stable_rows(old_rows)!=stable_rows(rows):
    raise ValueError(f"immutable manifest already exists but content changed: {target}; create a new source commit/version")
   unchanged+=1
   print(f"UNCHANGED {target}: {len(rows)} rows; immutable data+policy revision already published")
  else:
   target.write_text(source_file.read_text(encoding="utf-8"),encoding="utf-8",newline="\n")
   created+=1
   print(f"PUBLISHED {target}: {len(rows)} rows; commit={commit}; policy_revision={revision}")
 index={"schema_version":"1.0.0","index_type":"mutable-current-license-policy-pointer","sources":sorted(policy_index,key=lambda x:x["source_id"])}
 index_path=output_dir/"license-policy-index.json"
 index_path.write_text(json.dumps(index,ensure_ascii=False,indent=2)+chr(10),encoding="utf-8")
 print(f"UPDATED {index_path}: {len(policy_index)} current source policy pointers")
 return {"created_files":created,"unchanged_files":unchanged,"record_count":total,"policy_index_sources":len(policy_index)}

def main()->int:
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--catalog",type=Path,default=Path("manifests/upstream-sources.json"))
 parser.add_argument("--input-dir",type=Path,default=Path("reports/file-manifests"))
 parser.add_argument("--output-dir",type=Path,default=Path("manifests/generated/geosite"))
 args=parser.parse_args()
 try:
  catalog=json.loads(args.catalog.read_text(encoding="utf-8"))
  result=publish_snapshots(catalog,args.input_dir,args.output_dir)
 except (OSError,json.JSONDecodeError,ValueError) as exc:
  parser.exit(2,f"ERROR: {exc}\n")
 print(f"GEOSITE MANIFEST PUBLISH OK: {result['created_files']} created, {result['unchanged_files']} immutable versions unchanged, {result['record_count']} rows")
 return 0

if __name__=="__main__": raise SystemExit(main())
