import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v202p0_pretip_inference import attempt,validate_capture
class P0PretipTests(unittest.TestCase):
    def test_missing_admission_blocks(self):
        with self.assertRaisesRegex(ValueError,"no independently admitted"):
            attempt({"admission_path":"config/nonexistent_p0_test_admission.json"},120)
    def test_wrong_fixture_blocks(self):
        c={"fixture":{"scheduled_tipoff_utc":"2026-11-28T00:00Z"},"cutoffs":[{"lead":120,"cutoff_utc":"2026-11-27T22:00Z"}]}
        with self.assertRaisesRegex(ValueError,"capture fixture"):
            validate_capture(c,120,{"fixture":{}}, {})
