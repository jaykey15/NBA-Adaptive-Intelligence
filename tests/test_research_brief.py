import unittest,sys,subprocess,os,tempfile,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research_brief import anchors,freshness,make_brief,validate,MODULES,brief_matches,build_index
from records import encode,read
from warehouse import digest
AT="2026-11-25T03:00:00Z"
def fixture():
    side=lambda t:{"team":t,"windows":{"season":{"games":4,"net_rating_est":2,"last_date":"2026-11-23"}},"official_season_advanced":{"off_rating":110,"def_rating":108,"net_rating":2,"pace":99,"gp":4}}
    return {"game_id":"g","home_team":"BOS","away_team":"WAS","home":side("BOS"),"away":side("WAS"),"generated_at_utc":AT,"coverage_status":"partial","sources":{"x":{"retrieved_at_utc":AT}}}
class BriefTest(unittest.TestCase):
    def test_real_anchors_and_mismatch(self):
        p=fixture();b=make_brief(p,"x")
        a={"packet_sha256":"x","modules":[{"module":k,"values":v.copy(),"status":"used" if v else "unavailable"} for k,v in b["required_anchors"].items()],"source_freshness":"within_age_limit","current_injury_check":{"status":"unavailable","source_ids":[]}}
        d={"data_utilization":a,"data_cutoff_utc":AT,"source_references":[],"media_intelligence":{}}
        validate(d,p,b)
        a["modules"][0]["values"]["/home/official_season_advanced/off_rating"]=999
        with self.assertRaises(ValueError):validate(d,p,b)
    def test_missing_anchor_rejected(self):
        p=fixture();b=make_brief(p,"x");a={"packet_sha256":"x","modules":[{"module":k,"values":{},"status":"unavailable"} for k in MODULES]}
        with self.assertRaises(ValueError):validate({"data_utilization":a},p,b)
    def test_freshness_old_source_not_new_packet(self):
        p=fixture();p["sources"]["x"]["retrieved_at_utc"]="2026-11-23T01:00:00Z"
        self.assertEqual(freshness(p,AT)["status"],"blocked_stale_sources")
    def test_gaps_and_unknown(self):
        p=fixture();b=make_brief(p,"x")
        self.assertEqual(b["key_differences"]["net_rating_windows"][0]["home_minus_away"],0)
        self.assertEqual(b["required_anchors"]["injury_history"],{})

    def test_equal_fga_order_stable_and_legacy_bytes_preserved(self):
        p=fixture()
        p["scheduled_tipoff_utc"]="2026-11-26T03:00:00Z"
        def zone(n):
            return {"fga":n,"fg_pct":0.5,"frequency":0.3}
        for side in ("home","away"):
            p[side]["shot_zone_profile"]={"data":{d:{"zones":{"two_0_to_lt4ft":zone(416),"two_4_to_lt14ft":zone(416),"noncorner_three":zone(414)}} for d in ("offense","defense")}}
        raw=encode(p);sha=digest(raw);expected=make_brief(p,sha)
        self.assertEqual([r["zone"] for r in expected["key_differences"]["shot_zone_matchups"]["BOS"]],["two_4_to_lt14ft","two_0_to_lt4ft","noncorner_three"])
        code="import sys,json; sys.path.insert(0, 'scripts'); from research_brief import make_brief; from records import encode; sys.stdout.buffer.write(encode(make_brief(json.load(sys.stdin),sys.argv[1])))"
        for seed in ("1","2","3","42"):
            result=subprocess.run([sys.executable,"-c",code,sha],input=raw,stdout=subprocess.PIPE,check=True,env=dict(os.environ,PYTHONHASHSEED=seed),cwd=Path(__file__).resolve().parents[1])
            self.assertEqual(result.stdout,encode(expected))
        legacy=copy.deepcopy(expected)
        rows=legacy["key_differences"]["shot_zone_matchups"]["BOS"]
        rows[0],rows[1]=rows[1],rows[0]
        self.assertTrue(brief_matches(legacy,expected))
        bad=copy.deepcopy(legacy);bad["key_differences"]["shot_zone_matchups"]["BOS"][0]["attack_fg_pct"]=0.9
        self.assertFalse(brief_matches(bad,expected))
        bad=copy.deepcopy(legacy);bad["key_differences"]["shot_zone_matchups"]["BOS"].reverse()
        self.assertFalse(brief_matches(bad,expected))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            packet=root/"match_packets/g"/(sha+".json")
            packet.parent.mkdir(parents=True);packet.write_bytes(raw)
            b=root/"research_briefs/g"/(sha+".json")
            b.parent.mkdir(parents=True);b.write_bytes(encode(legacy))
            idx=root/"warehouse/index.json";idx.parent.mkdir()
            idx.write_bytes(encode({"generated_at_utc":AT,"packets":{"g":{"path":packet.relative_to(root).as_posix(),"sha256":sha}}}))
            result=build_index(root,AT)
            self.assertEqual(b.read_bytes(),encode(legacy))
            self.assertEqual(result["games"]["g"]["sha256"],digest(encode(legacy)))
            b.write_bytes(encode(bad))
            with self.assertRaises(ValueError):build_index(root,AT)

    def test_limited_shot_coverage_quarantine_and_hard_gates(self):
        from research_brief import CORE_SOURCES,full_packet_status,audit_anchors
        p=fixture();p['sources']={s:{'retrieved_at_utc':AT} for s in CORE_SOURCES}
        p['dual_source_quality']={'team_issues':{'BOS':['offense shot coverage','defense shot coverage']},'blockers':[]}
        p['home']['shot_zone_profile']={'data':{'offense':{'coverage_ratio':0.8,'zones':{}}}}
        b=make_brief(p,'x');self.assertTrue(b['required_anchors']['shot_zones'])
        self.assertEqual(full_packet_status(p,AT),'within_age_limit')
        self.assertEqual(audit_anchors(p,b)['shot_zones'],{})
        a={'packet_sha256':'x','modules':[{'module':k,'values':v.copy(),'status':'used' if v else 'unavailable','limitations':'limited_shot_coverage' if k=='shot_zones' else 'none'} for k,v in audit_anchors(p,b).items()],'source_freshness':'within_age_limit','current_injury_check':{'status':'unavailable','source_ids':[]}}
        d={'data_utilization':a,'data_cutoff_utc':AT,'source_references':[],'media_intelligence':{}}
        validate(d,p,b)
        shot=next(x for x in a['modules'] if x['module']=='shot_zones');shot['values']=b['required_anchors']['shot_zones'];shot['status']='used'
        with self.assertRaises(ValueError):validate(d,p,b)
        shot['values']={};shot['status']='unavailable';shot['limitations']='not disclosed'
        with self.assertRaises(ValueError):validate(d,p,b)
        p['sources']['team_log']['retrieved_at_utc']='2026-11-23T01:00:00Z'
        self.assertEqual(full_packet_status(p,AT),'blocked_stale_sources')
        p['sources']['team_log']['retrieved_at_utc']=AT
        p['dual_source_quality']['team_issues']['BOS'].append('missing lineup information')
        self.assertEqual(full_packet_status(p,AT),'blocked_dual_source_team_quality')
