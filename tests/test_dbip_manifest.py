import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from tools.validate_manifest import validate_manifest_entry

ROOT=Path(__file__).resolve().parents[1]
class DBIPManifestTests(unittest.TestCase):
 def test_dbip_december_release_manifest_is_schema_valid(self):
  schema=json.loads((ROOT/"schemas/source-manifest.schema.json").read_text(encoding="utf-8"))
  entry=json.loads((ROOT/"manifests/file-level/geoip.dbip-country-lite.2026-12.json").read_text(encoding="utf-8"))
  self.assertEqual(list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(entry)),[])
  self.assertEqual(validate_manifest_entry(entry,schema),[])
 def test_dbip_public_distribution_waits_for_attribution_pipeline(self):
  entry=json.loads((ROOT/"manifests/file-level/geoip.dbip-country-lite.2026-12.json").read_text(encoding="utf-8"))
  self.assertTrue(entry["collection_policy"]["fetch_allowed"])
  self.assertTrue(entry["collection_policy"]["retain_allowed"])
  self.assertFalse(entry["collection_policy"]["public_distribution_allowed"])
  self.assertIn("DB-IP",entry["collection_policy"]["required_attribution"])
  self.assertEqual(entry["artifact"]["sha256_status"],"verified")
  self.assertRegex(entry["artifact"]["sha256"],r"^[0-9a-f]{64}$")
  self.assertEqual(entry["artifact"]["size_bytes"],4166653)
  self.assertEqual(entry["artifact"]["decompressed_payload"]["size_bytes"],8412283)
  self.assertRegex(entry["artifact"]["decompressed_payload"]["sha256"],r"^[0-9a-f]{64}$")
  self.assertIn("md5",entry["artifact"]["checksums"])
  self.assertIn("sha1",entry["artifact"]["checksums"])
if __name__=="__main__": unittest.main()
