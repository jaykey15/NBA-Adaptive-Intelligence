import ast,re,unittest
from pathlib import Path
# Exercise the actual pure classifier without importing the optional research stack
# into the standard-library CI lane.
source=Path(__file__).resolve().parents[1]/"scripts"/"v202c1_shot_increment.py"
tree=ast.parse(source.read_text(encoding="utf-8"))
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="zone")
ns={"re":re}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),"exec"),ns)
zone=ns["zone"]
class ShotZoneEvidence(unittest.TestCase):
    def z(self,sub,v=2,d=0,x=0,y=0):
        return zone(dict(shot_value=v,shot_distance=d,x_legacy=x,y_legacy=y,sub_type=sub))
    def test_zero_tip_layup(self):
        self.assertEqual(self.z("Tip Layup Shot"),0)
    def test_unknown_jump_shot(self):
        self.assertIsNone(self.z("Jump Shot"))
    def test_unknown_three(self):
        self.assertIsNone(self.z("Jump Shot",v=3))
    def test_missing_coordinates_not_inferred(self):
        self.assertIsNone(self.z("Layup Shot",x=None))
    def test_corner_unchanged(self):
        self.assertEqual(self.z("Jump Shot",v=3,d=22,x=225,y=15),3)
