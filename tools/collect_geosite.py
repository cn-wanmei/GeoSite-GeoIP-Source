#!/usr/bin/env python3
import argparse, hashlib, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path
REPO='v2fly/domain-list-community'
COMMIT='6b562c47662274fd1c274e0ff6add469d31e3d14'
def git(root,*args): return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
def main():
 p=argparse.ArgumentParser(); p.add_argument('--upstream-dir',type=Path,required=True); p.add_argument('--target-dir',type=Path,required=True); a=p.parse_args()
 root=a.upstream_dir.resolve(); target=a.target_dir.resolve()
 actual=git(root,'rev-parse','HEAD')
 if actual!=COMMIT: raise SystemExit(f'commit mismatch: {actual}')
 raw=subprocess.check_output(['git','-C',str(root),'ls-tree','-r','-z',COMMIT,'--','data'])
 entries=[]
 for rec in raw.split(b'\0'):
  if not rec: continue
  meta,path=rec.split(b'\t',1); mode,kind,blob=meta.decode().split(); rel=path.decode()
  if kind!='blob' or not rel.startswith('data/'): continue
  dst=target/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(root/rel,dst); payload=dst.read_bytes()
  entries.append({'path':rel,'git_blob_sha':blob,'sha256':hashlib.sha256(payload).hexdigest(),'size_bytes':len(payload)})
 if not entries: raise SystemExit('no data files found')
 target.mkdir(parents=True,exist_ok=True)
 for name in ('LICENSE','README.md'):
  if not (root/name).is_file(): raise SystemExit('missing '+name)
  shutil.copyfile(root/name,target/name)
 entries.sort(key=lambda x:x['path'])
 m={'schema_version':'1.0.0','source_id':'geosite.v2fly.domain-list-community','project_name':'Domain List Community','upstream_repository':REPO,'upstream_url':'https://github.com/'+REPO,'source_path':'data/','commit_sha':COMMIT,'license':'MIT','license_scope':'repository','license_file':'LICENSE','license_url':f'https://github.com/{REPO}/blob/{COMMIT}/LICENSE','readme_url':f'https://github.com/{REPO}/blob/{COMMIT}/README.md','captured_at':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),'file_count':len(entries),'files':entries,'acknowledgement':'感谢 v2fly 项目维护者及所有贡献者维护 Domain List Community。','notice':'原始上游快照；MIT 完整许可文本随附；本项目不代表上游背书。','license_status':'approved','license_evidence_url':f'https://github.com/{REPO}/blob/{COMMIT}/LICENSE','license_commit_sha':COMMIT,'license_file_blob_sha':'1f086538ba3a1d26f46ec44cfda12c2a0c4753a6','license_review_reason':'MIT LICENSE is present in the same pinned v2fly/domain-list-community snapshot commit (LICENSE blob unchanged across the 2027-01-02 pin upgrade); the Source P0 review approved this repository-scoped license for the captured dataset.'}
 (target/'UPSTREAM_MANIFEST.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (target/'UPSTREAM_NOTICE.md').write_text('# 上游来源与鸣谢\n\n项目：Domain List Community\n\n仓库：https://github.com/v2fly/domain-list-community\n\n固定 commit：'+COMMIT+'\n\n数据目录：data/\n\n许可证：MIT（完整文本见 LICENSE）\n\n鸣谢：感谢 v2fly 项目维护者及所有贡献者。\n\n声明：仅归档上游规则，不代表上游对本项目或其用途背书。\n',encoding='utf-8')
 print(f"COLLECTED {len(entries)} files; total_bytes={sum(x['size_bytes'] for x in entries)}; commit={actual}")
if __name__=='__main__': main()
