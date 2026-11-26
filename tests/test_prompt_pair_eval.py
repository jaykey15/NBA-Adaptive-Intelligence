import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from prompt_pair_eval import evaluate,CONFIG

class PromptPairTests(unittest.TestCase):
    def packet(self):
        z="a"*64
        def arm(k,p,hs,aws):
            return dict(status="complete",prompt_commit=CONFIG[k+"_commit"],common_runtime_commit=CONFIG["A_commit"],model="synthetic",budget_sha256=z,evidence_sha256=z,run_id=k,isolated=True,receipt_verified=True,start_utc="2026-12-01T00:05:00Z",finish_utc="2026-12-01T00:06:00Z",readback_utc="2026-12-01T00:07:00Z",forecast=dict(projected_home_score=hs,projected_away_score=aws,projected_margin=hs-aws,projected_total=hs+aws,home_win_probability=p,away_win_probability=1-p))
        g=dict(game_id="synthetic-1",scheduled_tipoff_utc="2026-12-01T01:00:00Z",actual_tipoff_utc="2026-12-01T01:01:00Z",cutoff_utc="2026-12-01T00:00:00Z",evidence_latest_retrieved_utc="2026-12-01T00:00:00Z",evidence_frozen_utc="2026-12-01T00:01:00Z",evidence_sha256=z,provenance_verified=True,final_verified=True,final_score=dict(home=115,away=105),arms={"A":arm("A",.6,112,108),"B":arm("B",.8,115,105)})
        return dict(phase="warmup",activation_receipt="synthetic-only",model="synthetic",budget_sha256=z,common_runtime_commit=CONFIG["A_commit"],games=[g])
    def test_pair(self):
        out=evaluate(self.packet())
        self.assertEqual(out["valid_pairs"],1)
        self.assertAlmostEqual(out["metrics"]["brier"]["delta_B_minus_A"]["value"],-.12)
        self.assertEqual(out["metrics"]["margin_mae"]["B"],0)
        self.assertEqual(out["metrics"]["total_mae"]["A"],0)
        self.assertEqual(out["metrics"]["wall_seconds"]["A"],60)
        self.assertIsNone(out["metrics"]["total_tokens"]["A"])
        self.assertIsNone(out["metrics"]["tactical_omission_rate"]["A"])
    def test_missing_arm_and_late(self):
        p=self.packet();p["games"][0]["arms"]["B"]["readback_utc"]="2026-12-01T01:01:00Z"
        out=evaluate(p);self.assertEqual(out["coverage"],{"A":1.0,"B":0.0,"pair":0.0})
        self.assertEqual(out["metrics"]["brier"]["n"],0)
        p["games"][0]["arms"]["B"]=None
        self.assertEqual(evaluate(p)["valid_pairs"],0)
    def test_wrong_source_and_shared_context(self):
        p=self.packet();p["games"][0]["arms"]["B"]["evidence_sha256"]="b"*64
        self.assertEqual(evaluate(p)["valid_pairs"],0)
        p=self.packet();p["games"][0]["arms"]["B"]["run_id"]="A"
        self.assertEqual(evaluate(p)["valid_pairs"],0)
    def test_review_denominator(self):
        p=self.packet();a,b=p["games"][0]["arms"].values()
        for x,c,items in ((a,2,{"k":"omitted","j":"unknown"}),(b,1,{"k":"adequate","j":"omitted"})):
            x["review"]=dict(blind_review_verified=True,reference_sha256="a"*64,unsupported_adjustments=c,items=items)
        o=evaluate(p)
        self.assertEqual(o["reference_items"],2);self.assertEqual(o["common_assessable_items"],1)
        self.assertEqual(o["metrics"]["tactical_omission_rate"]["A"],1)
        self.assertEqual(o["metrics"]["tactical_omission_rate"]["B"],0)
        self.assertEqual(o["metrics"]["unsupported_adjustments_per_game"]["B"],1)
    def test_duplicate(self):
        p=self.packet();p["games"].append(copy.deepcopy(p["games"][0]))
        with self.assertRaises(ValueError): evaluate(p)
    def test_unverified_result_and_token(self):
        p=self.packet();g=p["games"][0];g["final_verified"]=False;g["arms"]["A"]["total_tokens"]=123;g["arms"]["B"]["total_tokens"]=100
        o=evaluate(p);self.assertEqual(o["valid_pairs"],1);self.assertEqual(o["scored_pairs"],0);self.assertEqual(o["metrics"]["total_tokens"]["B"],100)
if __name__=="__main__": unittest.main()
