import ast,re,unittest
from pathlib import Path
from html.parser import HTMLParser
source=Path(__file__).resolve().parents[1]/"scripts"/"v202p0_pretip_capture.py"
tree=ast.parse(source.read_text(encoding="utf-8"))
nodes=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ("RosterTables","roster")]
def require(q,message):
    if not q:raise ValueError(message)
ns={"HTMLParser":HTMLParser,"re":re,"require":require}
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),"exec"),ns)
roster=ns["roster"]
def table(headers,offset=0):
    return "<table><tr>"+"".join("<th>"+x+"</th>" for x in headers)+"</tr>"+"".join(f'<tr><td><a href="/player/{p+offset}/example">Player {p+offset}</a></td></tr>' for p in range(100,110))+"</table>"
class OfficialRosterHeaders(unittest.TestCase):
    def test_height_weight(self):
        self.assertEqual(len(roster(table(["Player","Pos","Height","Weight"]).encode())),10)
    def test_ht_wt(self):
        self.assertEqual(len(roster(table(["Player","POS","HT","WT"]).encode())),10)
    def test_identical_responsive_duplicate(self):
        t=table(["Player","Pos","HT","WT"])
        self.assertEqual(len(roster((t+t).encode())),10)
    def test_conflicting_roster(self):
        with self.assertRaises(ValueError):roster((table(["Player","Pos","HT","WT"])+table(["Player","Pos","HT","WT"],1000)).encode())
    def test_not_roster(self):
        with self.assertRaises(ValueError):roster(table(["Player","PTS","REB","AST"]).encode())
