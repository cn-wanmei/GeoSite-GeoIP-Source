#!/usr/bin/env python3
import argparse,hashlib,json,subprocess
from pathlib import Path
BRANCHES={'rule-set':('7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9','geosite.sagernet.sing-geosite-stable'),'rule-set-unstable':('2d2ed8f6def9c5f8b125098806f66ead18343435','geosite.sagernet.sing-geosite-unstable')}
LICENSE_COMMIT='dd64ae0ebf2ee69166c0510042b3e96c085f27df'
def out(root,*args):return subprocess.check_output(['git','-C',str(root),*args])
def main():
 p=argparse.ArgumentParser();p.add_argument('--upstream-dir',type=Path,required=True);p.add_argument('--target-dir',type=Path,required=True);a=p.parse_args();root=a.upstream_dir.resolve();base=a.target_dir.resolve()
 for branch,(commit,sid) in BRANCHES.items():
  raw=out(root,'ls-tree','-r','-z',commit);expected={}
  for rec in raw.split(b'\0'):
   if not rec:continue
   meta,path=rec.split(b'\t',1);mode,kind,blob=meta.decode().split();rel=path.decode()
   if kind=='blob' and rel.endswith('.srs') and '/' not in rel:expected[rel]=blob
  dest=base/branch;m=json.loads((dest/'UPSTREAM_MANIFEST.json').read_text(encoding='utf-8'));got={x['path']:x for x in m['files']}
  if set(got)!=set(expected):raise SystemExit(branch+' file-set mismatch')
  for name,blob in expected.items():
   data=(dest/name).read_bytes();sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();sha256=hashlib.sha256(data).hexdigest();row=got[name]
   if blob!=sha1 or row['git_blob_sha']!=blob:raise SystemExit(branch+' Git blob mismatch '+name)
   if row['sha256']!=sha256 or row['size_bytes']!=len(data):raise SystemExit(branch+' checksum/size mismatch '+name)
  license_data=out(root,'show',LICENSE_COMMIT+':LICENSE')
  if (dest/'LICENSE').read_bytes()!=license_data:raise SystemExit(branch+' LICENSE mismatch')
  notice=(dest/'UPSTREAM_NOTICE.md').read_text(encoding='utf-8')
  if 'GPL-3.0-or-later' not in notice or 'SagerNet/sing-geosite' not in notice:raise SystemExit(branch+' attribution incomplete')
  if m['file_count']!=len(expected) or m['commit_sha']!=commit or m['license_commit_sha']!=LICENSE_COMMIT or m.get('license_status')!='review':raise SystemExit(branch+' manifest header mismatch')
  print(f'VALIDATED {branch}: {len(expected)} files; {sum(x["size_bytes"] for x in got.values())} bytes')
if __name__=='__main__':main()
