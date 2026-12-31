import unittest, json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from tools.build_file_manifest import compare_file_sets, select_files, build_entry, GEOsite_IDS, TARGETS
class Tests(unittest.TestCase):
 def test_truncated_rejected(self):
  with self.assertRaises(RuntimeError): select_files({"truncated":True,"tree":[]},{"prefix":"data/","suffix":None})
 def test_filter_and_sort(self):
  tree={"truncated":False,"tree":[{"path":"data/z","type":"blob","sha":"b"},{"path":"data/a","type":"blob","sha":"a"},{"path":"README","type":"blob","sha":"c"},{"path":"data/x","type":"tree","sha":"d"}]}
  self.assertEqual([x["path"] for x in select_files(tree,{"prefix":"data/","suffix":None})],["data/a","data/z"])
 def test_exact_path_selection(self):
  tree={"truncated":False,"tree":[{"path":"config.json","type":"blob","sha":"a"},{"path":"README.md","type":"blob","sha":"b"},{"path":"nested/config.json","type":"blob","sha":"c"}]}
  self.assertEqual([x["path"] for x in select_files(tree,{"exact_paths":["config.json"]})],["config.json"])
 def test_root_txt_selection_keeps_hidden_files(self):
  tree={"truncated":False,"tree":[{"path":"china.txt","type":"blob","sha":"a"},{"path":".china-rir.registered.txt","type":"blob","sha":"b"},{"path":"nested/other.txt","type":"blob","sha":"c"},{"path":"LICENSE","type":"blob","sha":"d"}]}
  self.assertEqual([x["path"] for x in select_files(tree,{"prefix":"","suffix":".txt","root_only":True})],[".china-rir.registered.txt","china.txt"])
 def test_compare(self):
  r=compare_file_sets([{"path":"a.srs","sha":"1"},{"path":"b.srs","sha":"2"}],[{"path":"a.srs","sha":"x"},{"path":"c.srs","sha":"3"}])
  self.assertEqual(r["common_path_count"],1); self.assertEqual(r["stable_only_paths"],["b.srs"]); self.assertEqual(r["unstable_only_paths"],["c.srs"]); self.assertEqual(r["same_path_different_blob_count"],1)
 def test_build_entry_backward_compatible_three_argument_call(self):
  s={"source_id":"geosite.test.source","repository":"example/data","commit_sha":"a"*40,"dataset_kind":"geosite","license_status":"review","license":"UNKNOWN","reason":"pending"}
  e=build_entry(s,{"path":"data/a","sha":"b"*40,"size":1},"2026-12-31T00:00:00Z")
  self.assertEqual(e["tags"][2],"geosite")
  self.assertFalse(e["collection_policy"]["fetch_allowed"])
 def test_license_gate_closed(self):
  s={"source_id":"geosite.test.source","repository":"example/data","commit_sha":"a"*40,"dataset_kind":"geosite","license_status":"review","license":"UNKNOWN","reason":"pending"}
  e=build_entry(s,{"path":"data/a","sha":"b"*40,"size":1},"2026-12-31T00:00:00Z",{"scope":"geosite"})
  self.assertIsNone(e["artifact"]["sha256"]); self.assertFalse(e["collection_policy"]["fetch_allowed"]); self.assertFalse(e["collection_policy"]["retain_allowed"]); self.assertFalse(e["collection_policy"]["public_distribution_allowed"])
 def test_generated_entry_matches_manifest_schema(self):
  s={"source_id":"geosite.test.source","repository":"example/data","commit_sha":"a"*40,"dataset_kind":"geosite","license_status":"review","license":"UNKNOWN","reason":"pending"}
  e=build_entry(s,{"path":"data/example","sha":"b"*40,"size":10},"2026-12-31T00:00:00Z",{"scope":"geosite"})
  schema=json.loads((Path(__file__).resolve().parents[1]/"schemas/source-manifest.schema.json").read_text(encoding="utf-8"))
  self.assertEqual(list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(e)),[])

 def test_geosite_scope_includes_approved_external_meta_inputs(self):
  expected={"geosite.felixonmars.dnsmasq-china-list","geosite.gfwlist.gfwlist","geosite.crazy-max.windows-spy-blocker","geosite.metacubex.meta-rules-dat-config-files"}
  self.assertTrue(expected.issubset(set(GEOsite_IDS)))
  for source_id in expected:
   self.assertIn("exact_paths",TARGETS[source_id])
 def test_metacubex_generator_config_is_separate_from_generated_data(self):
  self.assertIn("geosite.metacubex.meta-rules-dat-config-files", GEOsite_IDS)
  self.assertEqual(TARGETS["geosite.metacubex.meta-rules-dat-config-files"]["artifact_type"], "generator-config")
 def test_approved_source_entry_reflects_license_and_attribution(self):
  s={"source_id":"geosite.test.approved","repository":"example/data","commit_sha":"a"*40,"dataset_kind":"geosite","license_status":"approved","license":"MIT","license_scope":"repository","license_file":"LICENSE","evidence_urls":["https://github.com/example/data/blob/main/LICENSE"],"required_attribution":"Example Data (https://github.com/example/data), MIT"}
  e=build_entry(s,{"path":"rules.txt","sha":"b"*40,"size":5},"2026-12-31T00:00:00Z",{"scope":"geosite"})
  self.assertEqual(e["license_review"]["status"],"approved")
  self.assertTrue(e["collection_policy"]["fetch_allowed"])
  self.assertTrue(e["collection_policy"]["retain_allowed"])
  self.assertTrue(e["collection_policy"]["public_distribution_allowed"])
  self.assertEqual(e["collection_policy"]["required_attribution"],s["required_attribution"])

if __name__=="__main__": unittest.main()
