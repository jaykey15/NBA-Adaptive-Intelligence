import sys, unittest
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v201_event_quality_r3 import rebound_reason,clockkey,resolved
def row(event,seconds=10,team=1,sub="",score=""):
    return dict(event_type=event,period=1,seconds_remaining=seconds,team_id=team,sub_type=sub,score_home=score,score_away="",location="h")
def run(rows,i):
    co=defaultdict(list)
    for k,r in enumerate(rows):co[clockkey(r)].append(k)
    return rebound_reason(rows,i,co)
class R3Definitions(unittest.TestCase):
    def test_ft_placeholders(self):
        self.assertEqual(run([row("free_throw",sub="Free Throw 1 of 2"),row("rebound",team=0)],1),"non_live_ft_placeholder")
        self.assertEqual(run([row("free_throw",sub="Free Throw 2 of 2"),row("rebound",team=0)],1),"real")
    def test_team_clock_placeholder(self):
        self.assertEqual(run([row("missed_shot",seconds=0),row("rebound",seconds=0,team=0),row("period",seconds=0)],1),"period_end_placeholder")
        self.assertEqual(run([row("missed_shot",seconds=0),row("rebound",seconds=0,team=1),row("period",seconds=0)],1),"real")
    def test_team_location_mapping(self):
        self.assertEqual(resolved(row("rebound",team=0),{"teams":{1:"AAA",2:"BBB"},"home":"AAA","away":"BBB"}),1)
