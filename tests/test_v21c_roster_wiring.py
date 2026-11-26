import ast,json,unittest,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def blob(p):
    raw=(ROOT/p).read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
class CanonicalRosterWiring(unittest.TestCase):
    def test_execution_imports_tested_parser(self):
        nodes=ast.parse((ROOT/"scripts/v202p0_pretip_execution.py").read_text()).body
        imports=[n.module for n in nodes if isinstance(n,ast.ImportFrom) and any(x.name=="roster" for x in n.names)]
        self.assertEqual(imports,["v202p0_pretip_capture"])
    def test_pin_chain_matches(self):
        p="scripts/v202p0_pretip_capture.py";c="config/v202p0_pretip_execution.json";s="scripts/v202p0_pretip_execution.py"
        cfg=json.loads((ROOT/c).read_text());sh=json.loads((ROOT/"config/v202p0_shadow_mainline.json").read_text())
        self.assertEqual(cfg["pins"][p],blob(p))
        for path in (p,c,s):self.assertEqual(sh["pins"][path],blob(path))
    def test_registration_not_changed(self):
        cfg=json.loads((ROOT/"config/v202p0_pretip_execution.json").read_text());self.assertEqual(cfg["fixture"]["game_id"],"0022600064")
        self.assertEqual([x["cutoff_utc"] for x in cfg["cutoffs"]],["2026-11-27T22:00:00Z","2026-11-27T23:30:00Z"])
