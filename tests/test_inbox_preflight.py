import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from preflight_inbox import check

class InboxPreflightTests(unittest.TestCase):
    def test_actual_review_mapping_regression(self):
        base=ROOT/"inbox"
        original=json.loads((base/"0022600305-v202-initial-review-247085d6.json").read_text())
        repaired=json.loads((base/"0022600305-v202-initial-review-247085d6-mapping-repair.json").read_text())
        stamp="2026-11-30T04:02:25Z"
        with self.assertRaisesRegex(ValueError,"Missing source mapping for assessment"):
            check(original,stamp)
        check(repaired,stamp)
        for source in repaired["data"]["source_references"]:
            if source["source_id"] in ("FROZEN","RESULT"):
                source["covers"].remove("assessment")
        self.assertEqual(original,repaired)
