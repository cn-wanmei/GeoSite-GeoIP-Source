#!/usr/bin/env python3
import argparse, hashlib, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path
SOURCES={
 'rule-set':{'source_id':'geosite.sagernet.sing-geosite-stable','commit':'5bc9041258ec02e28d4a92d26524bdb3cbb3097f','target':'rule-set'},
 'rule-set-unstable':{'source_id':'geosite.sagernet.sing-geosite-unstable','commit':'8faf00604aab4e74f42767c5d8a221d75e1c47c6','target':'rule-set-unstable'}
}
LICENSE_COMMIT='dd64ae0ebf2ee69166c0510042b3e96c085f27df'
REPO='SagerNet/sing-geosite'
def run(root,*args,stdout=None): return subprocess.run(['git','-C',str(root),*args],check=True,stdout=stdout)
def out(root,*args): return subprocess.check_output(['git','-C',str(root),*args])
def main():
 p=argparse.ArgumentParser();p.add_argument('--upstream-dir',type=Path,required=True);p.add_argument('--target-dir',type=Path,required=True);a=p.parse_args();root=a.upstream_dir.resolve();base=a.target_dir.resolve()
 for branch,cfg in SOURCES.items():
  commit=cfg['commit'];run(root,'checkout','--detach',commit)
  raw=out(root,'ls-tree','-r','-z',commit);entries=[]
  for rec in raw.split(b'\0'):
   if not rec:continue
   meta,path=rec.split(b'\t',1);mode,kind,blob=meta.decode().split();rel=path.decode()
   if kind!='blob' or not rel.endswith('.srs') or '/' in rel:continue
   dst=base/cfg['target']/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/rel,dst);data=dst.read_bytes()
   entries.append({'path':rel,'git_blob_sha':blob,'sha256':hashlib.sha256(data).hexdigest(),'size_bytes':len(data)})
  if not entries:raise SystemExit('no SRS files found for '+branch)
  dest=base/cfg['target'];dest.mkdir(parents=True,exist_ok=True)
  license_data=out(root,'show',LICENSE_COMMIT+':LICENSE');(dest/'LICENSE').write_bytes(license_data)
  entries.sort(key=lambda x:x['path'])
  m={'schema_version':'1.0.0','source_id':cfg['source_id'],'project_name':'sing-geosite','upstream_repository':REPO,'upstream_url':'https://github.com/'+REPO,'source_branch':branch,'source_path':'*.srs','commit_sha':commit,'license':'GPL-3.0-or-later','license_scope':'repository','license_file':'LICENSE','license_commit_sha':LICENSE_COMMIT,'license_url':'https://github.com/'+REPO+'/blob/'+LICENSE_COMMIT+'/LICENSE','captured_at':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),'file_count':len(entries),'files':entries,'acknowledgement':'感谢 SagerNet/sing-geosite 项目维护者及所有贡献者。','notice':'原始 SRS 规则集；stable 与 unstable 独立归档，不相互覆盖。GPL-3.0-or-later 许可文本随附。'}
  (dest/'UPSTREAM_MANIFEST.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  (dest/'UPSTREAM_NOTICE.md').write_text('# 上游来源与鸣谢\n\n项目：sing-geosite\n\n仓库：https://github.com/SagerNet/sing-geosite\n\n来源分支：'+branch+'\n\n固定数据 commit：'+commit+'\n\n许可证：GPL-3.0-or-later（许可证文件固定于 '+LICENSE_COMMIT+'，见 LICENSE）\n\n鸣谢：感谢 SagerNet/sing-geosite 项目维护者及所有贡献者。\n\nstable 与 unstable 是不同上游分支快照，分别保存。\n',encoding='utf-8')
  print(f"COLLECTED {branch}: {len(entries)} files; {sum(x['size_bytes'] for x in entries)} bytes")
if __name__=='__main__':main()
