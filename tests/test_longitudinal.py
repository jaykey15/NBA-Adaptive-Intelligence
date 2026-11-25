import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from longitudinal import catalog,source_attempt,refresh_packets,write
from records import read
class LongitudinalTests(unittest.TestCase):
    def test_empty_catalog(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
            report=catalog(root,led,{},"2026-11-25T03:00:00Z")
            self.assertEqual(report["metrics"]["verified_results"],0)
            self.assertEqual(report["snapshot"]["freshness_status"],"unavailable")
    def test_observed_final_not_verified(self):
        from livegame import batch
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            o={"game_id":"g","observation_id":"o","retrieved_at_utc":"2026-11-25T02:00:00Z","period":4,"game_status":3,"data_quality":[],"sides":{"home":{"score":100},"away":{"score":90}}}
            batch(root/"live/observations",[o],o["retrieved_at_utc"])
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
            report=catalog(root,led,{},"2026-11-25T03:00:00Z")
            self.assertEqual(report["games"]["g"]["status"],"unverified_final_observed")
            self.assertEqual(report["metrics"]["verified_results"],0)
            self.assertEqual(report["metrics"]["unverified_final_observations"],1)
    def test_permission_attempt_not_fresh(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            reg={"sources":{"x":{"status":"permission_pending"}},"assets":{"a":{"source":"x"}}}
            source_attempt(root,reg,{},{"a":"permission_pending"},"2026-11-25T03:00:00Z","retained")
            d=read(root/"reports/warehouse/source_attempt.json")
            self.assertIsNone(d["sources"]["a"]["retrieved_at_utc"])
            self.assertEqual(d["sources"]["a"]["outcome"],"permission_pending")
