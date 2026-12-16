import copy,tempfile,unittest
from pathlib import Path
from matchup_scope import packet_scope,validate_affiliation,isolated_context,publish
G={"game_id":"0022600064","home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":"2026-11-28T00:00:00Z"}
AT="2026-11-27T23:00:00Z"
def source(t,tid):
    return {"source_id":t,"url":"https://www.nba.com/team/"+tid+"/roster","grade":"official","covers":["matchup_scope"],"retrieved_at_utc":AT,"applies_to":t}
def player(t,n,pid):
    return {"team":t,"player":n,"player_id":pid,"source_id":t,"source_kind":"team_roster","locator":t+" "+n+" "+pid}
def prediction():
    return {**G,"data_cutoff_utc":AT,"source_references":[source("NYK","1610612752"),source("MIA","1610612748")],"matchup_scope":{**G,"roster_status":{"NYK":"partial","MIA":"partial"},"players":[player("NYK","A Player","1"),player("MIA","B Player","2")],"limitations":"Partial roster"},"player_projections":[{"team":"NYK","player":"A Player"}],"research":{"audit":{"checks":{"player_affiliation":{"status":"partial","source_ids":["NYK","MIA"]}}}}}
def packet():
    return {**G,"generated_at_utc":AT,"home":{"team":"NYK","player_season_advanced":[{"team_id":1610612752}]},"away":{"team":"MIA"},"injury_timeline":{"teams":{}},"fixture_context":{"NYK":{},"MIA":{}},"recent_verified_results":[],"four_factor_matchup":{"NYK_offense":[],"MIA_offense":[]}}
class ScopeTests(unittest.TestCase):
    def test_good_and_bad_game_identity(self):
        p=packet();packet_scope(p,G)
        for path,value in (("game_id","0022600065"),("home_team","MIA")):
            q=copy.deepcopy(p);q[path]=value
            with self.assertRaises(ValueError):packet_scope(q,G)
        q=copy.deepcopy(p);q["home"]["team"]="MIA"
        with self.assertRaises(ValueError):packet_scope(q,G)
    def test_foreign_team_rows_and_historical_result(self):
        p=packet();p["home"]["player_season_advanced"][0]["team_id"]=1610612747
        with self.assertRaises(ValueError):packet_scope(p,G)
        p=packet();p["injury_timeline"]["teams"]["LAL"]=[]
        with self.assertRaises(ValueError):packet_scope(p,G)
        p=packet();p["recent_verified_results"]=[{"game_id":"old","home_team":"BOS","away_team":"LAL"}]
        with self.assertRaises(ValueError):packet_scope(p,G)
    def test_current_players_and_swaps(self):
        d=prediction();self.assertTrue(validate_affiliation(d))
        q=copy.deepcopy(d);q["player_projections"][0]["team"]="MIA"
        with self.assertRaisesRegex(ValueError,"unverified current player"):validate_affiliation(q)
        q=copy.deepcopy(d);q["matchup_scope"]["players"][1]["player_id"]="1";q["matchup_scope"]["players"][1]["locator"]="MIA B Player 1"
        with self.assertRaisesRegex(ValueError,"player ID"):validate_affiliation(q)
        q=copy.deepcopy(d);q["source_references"][0]["url"]="https://www.nba.com/team/1610612747/roster"
        with self.assertRaisesRegex(ValueError,"wrong official team roster"):validate_affiliation(q)
        q=copy.deepcopy(d);q["projected_lineups"]={"home":{"starters":["Unknown"],"rotation":[]},"away":None}
        with self.assertRaisesRegex(ValueError,"unverified current player"):validate_affiliation(q)
    def test_missing_roster_can_still_predict_team(self):
        d=prediction();d["matchup_scope"]["players"]=[];d["matchup_scope"]["roster_status"]={"NYK":"unavailable","MIA":"unavailable"};d["player_projections"]=None
        self.assertTrue(validate_affiliation(d))
    def test_other_packet_and_future_source_rejected(self):
        d=prediction();d["source_references"].append({"source_id":"X","url":"https://github.com/o/r/blob/main/match_packets/0022600065/a.json"})
        with self.assertRaisesRegex(ValueError,"other game's packet"):validate_affiliation(d)
        d=prediction();d["source_references"][0]["retrieved_at_utc"]="2026-11-28T00:01:00Z"
        with self.assertRaisesRegex(ValueError,"stale/future"):validate_affiliation(d)
    def test_per_game_context_and_opponent_label(self):
        c={"game_lock":G,"teams":["NYK","MIA"],"as_of_utc":AT,"match_packet":None,"research_brief":None,"knowledge":[{"team":"NYK","claim":"NYK only"},{"team":"MIA","claim":"MIA only"},{"team":"LAL","claim":"foreign"}],"prior_role_transitions":[],"prior_media_intelligence":[],"review_learning_cases":[],"recent_verified_games":[{"game_id":"old","home_team":"BOS","away_team":"NYK","final_at_utc":"2026-11-26T00:00:00Z","final_score":{"home":101,"away":103},"team_stats":{"home":{"pts":101},"away":{"pts":103}}}]}
        x=isolated_context(G["game_id"],c)
        self.assertEqual(set(x["team_contexts"]),{"NYK","MIA"})
        self.assertEqual(x["team_contexts"]["NYK"]["knowledge"],[{"team":"NYK","claim":"NYK only"}])
        self.assertEqual(x["team_contexts"]["NYK"]["recent_results"][0]["historical_opponent"],"BOS")
        self.assertEqual(x["team_contexts"]["NYK"]["recent_results"][0]["team_stats"],{"pts":103})
        self.assertFalse(x["team_contexts"]["MIA"]["recent_results"])
        q=copy.deepcopy(c);q["match_packet"]={"path":"match_packets/0022600065/other.json"}
        with self.assertRaisesRegex(ValueError,"other game pointer"):isolated_context(G["game_id"],q)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);report={"pregame_contexts":{G["game_id"]:c}}
            c["ai_research"]={"game_id":G["game_id"],"latest_ai":"hidden","model_review":"hidden"}
            c["quantitative_shadow_current"]=[{"game_id":G["game_id"],"model":"hidden"}]
            publish(root,report);p=root/c["isolated_context_path"];self.assertTrue(p.exists())
            initial=root/c["first_look_path"]
            self.assertNotIn("hidden",initial.read_text(encoding="utf8"))
            self.assertIn("hidden",p.read_text(encoding="utf8"))
            self.assertIn("review_checks",initial.read_text(encoding="utf8"))
            publish(root,{"pregame_contexts":{}});self.assertFalse(p.exists())

            self.assertFalse(initial.exists())

    def test_review_checks_only_distinct_known_games(self):
        from matchup_scope import review_checks
        def case(g,v="missed",**kwargs):
            row=dict(game_id=g,final_at_utc="2026-11-26T00:00:00Z",result_receipt_utc="2026-11-26T01:00:00Z",
                     review_receipt_utc=AT,error_codes=["E02","E02"],dimension_verdicts={"total":v})
            return dict(row,**kwargs)
        rows=[case("a"),case("a"),case("current"),case("b",review_receipt_utc=G["scheduled_tipoff_utc"]),
              case("c",final_at_utc="2026-09-01T00:00:00Z"),case("d",result_receipt_utc=None)]
        self.assertFalse(review_checks(rows,"current",AT)["repeated_codes"])
        checks=review_checks(rows+[case("e"),case("f","supported"),case("g","unknown")],"current",AT)
        self.assertEqual(checks["repeated_codes"]["E02"],["a","e","f","g"])
        self.assertEqual(checks["repeated_misses"]["total"],{"missed":["a","e"],"supported":["f"],"unknown":["g"]})
