import sys,unittest,importlib.util
from pathlib import Path
from datetime import datetime,timedelta,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_participation_v1922 import choose,team_report,encode,STATES,logistic,pred,metrics
class TestParticipation(unittest.TestCase):
    def test_delays_and_no_future(self):
        tip=datetime(2024,1,1,20,tzinfo=timezone.utc)
        times=[tip-timedelta(minutes=m) for m in (180,150,120,90,30)]
        self.assertEqual(choose(times,tip,120,0),(times[2],times[1]))
        self.assertEqual(choose(times,tip,120,15),(times[1],times[0]))
        self.assertEqual(choose(times,tip,30,60),(times[3],times[2]))
        self.assertEqual(choose([tip-timedelta(days=2)],tip,120,0),(None,None))
    def test_status_unknown_not_available(self):
        self.assertEqual(team_report(None,{}),({},"UnknownReport",0))
        self.assertEqual(team_report({"":("NotSubmitted",None)},{}),({},"NotSubmitted",0))
        self.assertEqual(team_report({"a":("Out",123),"b":("Available",999)},{"a":{123},"b":{1}}),({123:"Out"},"Unlinked",1))
        self.assertEqual(team_report({"a":("Out",None)},{"a":{123}}),({123:"Out"},"NotListed",0))
        self.assertEqual(sum(encode("Out")),1);self.assertEqual(len(encode("Out")),len(STATES))
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_probabilities(self):
        import numpy as np
        x=np.array([[-1.],[-1.],[1.],[1.]]);y=np.array([0,0,1,1])
        p=pred(x,logistic(x,y,1))
        self.assertLess(p[0],.5);self.assertGreater(p[-1],.5)
        self.assertLess(metrics(y,p)["brier"],.25)
        self.assertEqual(metrics(y,p)["n"],4)
if __name__=="__main__":unittest.main()
