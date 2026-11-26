import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v202p1_role_features import eligible_history,role_summary,split_change
class RoleFeaturesTest(unittest.TestCase):
    def test_observation_gate(self):
        base={"team":"MIA","game_id":"a","final_at_utc":"2026-11-25T00:00Z","observed_at_utc":"2026-11-25T01:00Z"}
        late={**base,"game_id":"b","observed_at_utc":"2026-11-28T00:00Z"}
        unknown={**base,"game_id":"c","observed_at_utc":None}
        self.assertEqual(eligible_history([base,late,unknown],"2026-11-27T00:00Z","MIA"),[base])
        with self.assertRaises(ValueError):eligible_history([base,base],"2026-11-27T00:00Z","MIA")
    def test_exact_decomposition(self):
        a=role_summary([{"person_id":1,"minutes":20,"touches":40}],"touches")
        b=role_summary([{"person_id":1,"minutes":30,"touches":75}],"touches")
        z=split_change(a,b)
        self.assertAlmostEqual(z["minute_component"]+z["intensity_component"],35)
        self.assertAlmostEqual(z["minute_component"],22.5)
        self.assertAlmostEqual(z["intensity_component"],12.5)
    def test_no_minutes_unknown(self):
        self.assertIsNone(role_summary([{"person_id":1,"minutes":0,"touches":0}],"touches"))
