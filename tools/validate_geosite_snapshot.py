#!/usr/bin/env python3
import argparse, hashlib, json, subprocess
from pathlib import Path
COMMIT='6b562c47662274fd1c274e0ff6add469d31e3d14'
def main():
 p=argparse.ArgumentParser(); p.add_argument('--upstream-dir',type=Path,required=True); p.add_argument('--target-dir',type=Path,required=True); a=p.parse_args()
 root=a.upstream_dir.resolve(); target=a.target_dir.resolve()
 actual=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
 if actual!=COMMIT: raise SystemExit('upstream commit mismatch')
 raw=subprocess.check_output(['git','-C',str(root),'ls-tree','-r','-z',COMMIT,'--','data'])
 expected={}
 for rec in raw.split(b'\0'):
  if not rec: continue
  meta,path=rec.split(b'\t',1); mode,kind,blob=meta.decode().split()
  if kind=='blob': expected[path.decode()]=blob
 m=json.loads((target/'UPSTREAM_MANIFEST.json').read_text(encoding='utf-8'))
 got={x['path']:x for x in m['files']}
 if set(got)!=set(expected): raise SystemExit(f'file-set mismatch: upstream={len(expected)} manifest={len(got)}')
 for rel,blob in expected.items():
  pth=target/rel
  if not pth.is_file(): raise SystemExit('missing '+rel)
  data=pth.read_bytes(); sha256=hashlib.sha256(data).hexdigest(); gitsha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
  row=got[rel]
  if row['git_blob_sha']!=blob or gitsha!=blob: raise SystemExit('Git blob mismatch: '+rel)
  if row['sha256']!=sha256: raise SystemExit('SHA256 mismatch: '+rel)
  if row['size_bytes']!=len(data): raise SystemExit('size mismatch: '+rel)
 for name in ('LICENSE','README.md'):
  if (target/name).read_bytes()!=(root/name).read_bytes(): raise SystemExit('upstream copy mismatch: '+name)
 notice=(target/'UPSTREAM_NOTICE.md').read_text(encoding='utf-8')
 if 'Domain List Community' not in notice or 'MIT' not in notice or 'v2fly/domain-list-community' not in notice: raise SystemExit('attribution notice incomplete')
 if m['file_count']!=len(expected) or m['commit_sha']!=COMMIT or m['license']!='MIT' or m.get('license_status')!='approved': raise SystemExit('manifest header mismatch')
 print(f'VALIDATED {len(expected)} files; total_bytes={sum(x["size_bytes"] for x in got.values())}; SHA256 and Git blob SHA verified')
if __name__=='__main__': main()
