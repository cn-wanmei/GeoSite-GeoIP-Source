import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from parse_bgpkit_broker_response import parse_broker_response

RAW = (ROOT / "tests" / "fixtures" / "bgpkit_broker_search_sample.json").read_bytes()
BASE = {
    "raw": RAW,
    "collector_ids": ["rrc00", "rrc21"],
    "collector_operator": "RIPE NCC RIS",
    "broker_query_at": "2026-12-31T10:00:00Z",
    "broker_version": "0.14.0",
    "source_id": "geoip.china-operator-ip.bgp.ripe-ris",
}

class BgpkitBrokerResponseTests(unittest.TestCase):
    def test_parses_rib_metadata_and_filters_updates(self):
        result = parse_broker_response(**BASE)
        metadata = result["metadata"]
        self.assertEqual(metadata["collector_ids"], ["rrc00", "rrc21"])
        self.assertEqual(len(metadata["rib_items"]), 2)
        self.assertEqual([x["collector_id"] for x in metadata["rib_items"]], ["rrc00", "rrc21"])
        self.assertEqual(metadata["rib_type"], "RIB")
        self.assertEqual(metadata["broker_query_at"], "2026-12-31T10:00:00Z")
        self.assertEqual(result["source_id"], BASE["source_id"])
        self.assertEqual(len(result["broker_response_sha256"]), 64)

    def test_rejects_missing_requested_collector(self):
        with self.assertRaisesRegex(ValueError, "no RIB item found"):
            parse_broker_response(**{**BASE, "collector_ids": ["rrc00", "rrc99"]})

    def test_rejects_duplicate_collector_ids(self):
        with self.assertRaisesRegex(ValueError, "must be unique"):
            parse_broker_response(**{**BASE, "collector_ids": ["rrc00", "rrc00"]})

    def test_rejects_count_mismatch(self):
        payload = json.loads(RAW)
        payload["count"] = 99
        with self.assertRaisesRegex(ValueError, "count does not match"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_api_error(self):
        payload = json.loads(RAW)
        payload["error"] = "temporarily unavailable"
        with self.assertRaisesRegex(ValueError, "API returned an error"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_updates_as_rib(self):
        payload = json.loads(RAW)
        payload["data"] = [payload["data"][1]]
        payload["count"] = 1
        with self.assertRaisesRegex(ValueError, "no RIB item found"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_unknown_data_type(self):
        payload = json.loads(RAW)
        payload["data"][0]["data_type"] = "bview"
        with self.assertRaisesRegex(ValueError, "data_type"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_timezone_free_timestamp(self):
        payload = json.loads(RAW)
        payload["data"][0]["ts_start"] = "2026-12-31T00:00:00"
        with self.assertRaisesRegex(ValueError, "must include a timezone"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_non_http_url(self):
        payload = json.loads(RAW)
        payload["data"][0]["url"] = "file:///tmp/rib.gz"
        with self.assertRaisesRegex(ValueError, "absolute HTTP"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

    def test_rejects_negative_file_size(self):
        payload = json.loads(RAW)
        payload["data"][0]["exact_size"] = -1
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            parse_broker_response(**{**BASE, "raw": json.dumps(payload).encode()})

if __name__ == "__main__":
    unittest.main()
