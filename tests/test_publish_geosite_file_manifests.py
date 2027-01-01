import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from publish_geosite_file_manifests import publish_snapshots

class PublishGeoSiteManifestTests(unittest.TestCase):
 def fixture(self,root,captured="2026-12-31T00:00:00Z",blob="a"*40):
  inp=root/"input"; out=root/"output"; inp.mkdir(exist_ok=True)
  commit="b"*40
  source_id="geosite.v2fly.domain-list-community"
  catalog={"sources":[{"source_id":source_id,"commit_sha":commit}]}
  row={"source_id":source_id,"upstream":{"commit_sha":commit,"source_path":"data/google"},"snapshot":{"tree_or_blob_sha":blob,"captured_at":captured},"artifact":{"sha256":None}}
  (inp/f"{source_id}.jsonl").write_text(json.dumps(row)+"\n",encoding="utf-8")
  return catalog,inp,out,source_id,commit
 def test_publishes_versioned_immutable_file(self):
  with tempfile.TemporaryDirectory() as tmp:
   c,i,o,sid,commit=self.fixture(Path(tmp))
   result=publish_snapshots(c,i,o,[sid])
   self.assertEqual(result["created_files"],1)
   self.assertEqual(result["unchanged_files"],0)
   self.assertEqual(result["record_count"],1)
   self.assertEqual(result["policy_index_sources"],1)
   self.assertEqual(len(list(o.glob(f"{sid}@{commit}.policy-*.jsonl"))),1)
 def test_same_version_is_not_rewritten_when_capture_time_changes(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); c,i,o,sid,commit=self.fixture(root)
   publish_snapshots(c,i,o,[sid])
   c,i,o,sid,commit=self.fixture(root,captured="2027-01-01T00:00:00Z")
   result=publish_snapshots(c,i,o,[sid])
   self.assertEqual(result["created_files"],0)
   self.assertEqual(result["unchanged_files"],1)
   self.assertEqual(result["record_count"],1)
   self.assertEqual(result["policy_index_sources"],1)
 def test_immutable_version_rejects_changed_blob(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); c,i,o,sid,commit=self.fixture(root)
   publish_snapshots(c,i,o,[sid])
   c,i,o,sid,commit=self.fixture(root,blob="c"*40)
   with self.assertRaisesRegex(ValueError,"immutable manifest already exists"):
    publish_snapshots(c,i,o,[sid])
 def test_commit_must_match_catalog_pin(self):
  with tempfile.TemporaryDirectory() as tmp:
   c,i,o,sid,commit=self.fixture(Path(tmp))
   row=json.loads((i/f"{sid}.jsonl").read_text())
   row["upstream"]["commit_sha"]="d"*40
   (i/f"{sid}.jsonl").write_text(json.dumps(row)+"\n")
   with self.assertRaisesRegex(ValueError,"commit differs from catalog pin"):
    publish_snapshots(c,i,o,[sid])
 def test_missing_source_file_fails_closed(self):
  with tempfile.TemporaryDirectory() as tmp:
   c,i,o,sid,commit=self.fixture(Path(tmp))
   (i/f"{sid}.jsonl").unlink()
   with self.assertRaisesRegex(ValueError,"missing generated file-level JSONL"):
    publish_snapshots(c,i,o,[sid])

 def test_policy_revision_creates_new_immutable_version_without_overwriting_old(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); c,i,o,sid,commit=self.fixture(root)
   row=json.loads((i/f"{sid}.jsonl").read_text())
   row["license_review"]={"status":"approved"}
   row["collection_policy"]={"public_distribution_allowed":True}
   (i/f"{sid}.jsonl").write_text(json.dumps(row)+"\n",encoding="utf-8")
   publish_snapshots(c,i,o,[sid])
   first=list(o.glob(f"{sid}@{commit}.policy-*.jsonl"))[0]
   row["license_review"]={"status":"review"}
   row["collection_policy"]={"public_distribution_allowed":False}
   (i/f"{sid}.jsonl").write_text(json.dumps(row)+"\n",encoding="utf-8")
   result=publish_snapshots(c,i,o,[sid])
   versions=list(o.glob(f"{sid}@{commit}.policy-*.jsonl"))
   self.assertEqual(result["created_files"],1)
   self.assertEqual(len(versions),2)
   self.assertEqual(json.loads(first.read_text())["license_review"]["status"],"approved")
   self.assertTrue(any(json.loads(x.read_text())["license_review"]["status"]=="review" for x in versions))

if __name__=="__main__": unittest.main()
