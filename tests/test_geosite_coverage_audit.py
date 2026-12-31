import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from audit_geosite_coverage import metacubex_keys,sing_rule_sets,v2fly_labels,compare_sets

class GeoSiteCoverageAuditTests(unittest.TestCase):
 def test_v2fly_only_direct_data_files_are_labels(self):
  tree={"tree":[{"type":"blob","path":"data/google"},{"type":"blob","path":"data/apple"},{"type":"blob","path":"data/nested/ignored"},{"type":"tree","path":"data/folder"},{"type":"blob","path":"README.md"}]}
  self.assertEqual(v2fly_labels(tree),{"google","apple"})
 def test_sing_base_labels_and_attribute_variants(self):
  tree={"tree":[{"type":"blob","path":"geosite-google.srs","sha":"a"},{"type":"blob","path":"geosite-google@ads.srs","sha":"b"},{"type":"blob","path":"geosite-google@cn.srs","sha":"c"},{"type":"blob","path":"geosite-apple.srs","sha":"d"},{"type":"blob","path":"README.md","sha":"e"}]}
  r=sing_rule_sets(tree)
  self.assertEqual(r["base_labels"],{"google","apple"})
  self.assertEqual(len(r["attribute_variants"]),2)
  self.assertEqual(r["attribute_counts"],{"ads":1,"cn":1})
 def test_metacubex_extracts_only_indented_rule_keys(self):
  sample="rules:\n  apple:\n    from: []\n  google-cn:\n    from: []\nother:\n  ignored: true\n"
  self.assertEqual(metacubex_keys(sample),["apple","google-cn"])
 def test_compare_preserves_one_sided_labels(self):
  r=compare_sets({"a","b"},{"b","c"})
  self.assertEqual(r["common_count"],1)
  self.assertEqual(r["left_only"],["a"])
  self.assertEqual(r["right_only"],["c"])

if __name__=="__main__": unittest.main()
