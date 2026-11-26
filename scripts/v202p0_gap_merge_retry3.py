"""Fixed nine-game merge and exact rolling-state diagnostic.
No historical publication time inferred. Supplemental games are official final
stats only; their injury history must use the same original nominal clock parser.
"""
import json
from collections import Counter,defaultdict
from records import PROJECT,read,require,now,utc
from historical_quality import canonical_digest
from v201_injury_and_metadata import blob_sha
from v202p0_gap_official_supplement import daily,ESPN,fetch,page_json,one
from v202p0_last_identity_profile import one_last
from v202p0_current_rolling_state import restore_current_snapshot,current_reports,prepare_rotations,prepare_residual_state
from v202p0_forward_parity import rehydrate
from player_participation_v1922 import build_reports
from player_minutes_v1923 import keyed_examples
from v202p0_forward import validate_prior,team_baselines,LEADS
from providers import instant
REPORT=PROJECT/"reports/quantitative/v202p0_gap_merge_retry3.json"
STAGE={}

def rehydrate_gap():
    c=read(PROJECT/"config/v202p0_gap_merge_retry3.json");require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"pin changed")
    day=c["day_et"];sources=[];espn_scores={}
    class Feed:
        def get(self,url,ttl=0):
            require(url in ("https://www.nba.com/games?date="+day,ESPN+day.replace("-","")),"dated scope")
            raw,rec=fetch(url,4000000,{"www.nba.com","nba.com","site.api.espn.com"});sources.append(rec)
            data=page_json(raw) if url.startswith("https://www.nba.com/") else json.loads(raw)
            if url.startswith(ESPN):
                from dayfeed import ALIASES
                for ev in data["events"]:
                    comp=ev["competitions"][0]
                    if comp.get("status",ev.get("status",{})).get("type",{}).get("state")=="post":
                        espn_scores[str(comp["id"]) ]={ALIASES.get(q["team"]["abbreviation"],q["team"]["abbreviation"]):int(q["score"]) for q in comp["competitors"]}
            return {**rec,"payload":data}
    rr=daily(Feed(),day,"America/New_York")["payload"]["gameDates"][0]["games"]
    games=[g for g in rr if g["gameId"].startswith("00226")]
    require(0<len(games)<=c["max_games"] and len({g["gameId"] for g in games})==len(games),"bounded fixture set")
    old=read(PROJECT/"reports/quantitative/v202p0_identity_and_gap.json")["data_gap"]["missing_final_game_ids"]
    require(set(old)<={g["gameId"] for g in games},"prior missing IDs changed")
    final=[g for g in games if g["gameStatus"]==3]
    STAGE["schedule_final_count"]=len(final)
    STAGE["last_fixture_schedule"]=[{k:g[k] for k in ("gameId","homeTeam","awayTeam","gameStatus","gameDateTimeUTC")} for g in games if g["gameId"]=="0022600063"]
    require(len(final)==9,"final game 0022600063 not yet verified final")
    items=[];verified=[];bg={}
    previous=read(PROJECT/"reports/quantitative/v202p0_gap_official_supplement.json")
    old_items={z["game_id"]:z for z in previous["items"]}
    require(len(old_items)==8 and set(old_items)=={g["gameId"] for g in games}-{"0022600063"},"prior fixture set")
    STAGE["supplement_items"]=items
    for g in sorted(final,key=lambda z:z["gameId"]!="0022600063"):
        out,x,gr=(one_last if g["gameId"]=="0022600063" else one)(g,espn_scores.get(str(g["espn_event_id"]),{}));items.append(out)
        if x is not None:
            if g["gameId"] in old_items:
                p=old_items[g["gameId"]]
                require(all(out[k]==p[k] for k in ("team_digest","player_digest","active_player_rows")),"prior accepted supplement digest changed")
                before=[q["sha256"] for q in p["pdf_diagnostics"]];after=[q["sha256"] for q in out["pdf_diagnostics"]]
                # New file revision is allowed only after the full original dual-copy verification
                # and exact previously accepted canonical team AND player hashes match above.
                # Preserve both versions, never overwrite an earlier receipt.
                out["pdf_revision"]={"changed":before!=after,"prior_sha256":before,"current_sha256":after,"prior_canonical_statistics_unchanged":True}
            verified.append(x);bg.update(gr)
    verified.sort(key=lambda g:g["id"])
    report={"status":"bounded_official_supplement_diagnostic_complete","checked_at_utc":now(),"scheduled_games":len(games),"final_games":len(final),"nonfinal_ids":[g["gameId"] for g in games if g["gameStatus"]!=3],"verified_team_and_player_games":len(verified),"verified_team_only_games":sum(x.get("team_stats_passed",False) and x["status"]!="official_supplement_fields_verified" for x in items),"items":items,"schedule_sources":sources,"all_final_fields_verified":len(verified)==len(final)==len(games),"supplement_team_digest":canonical_digest(verified),"supplement_player_digest":canonical_digest(sorted((list(k),v) for k,v in bg.items())),"admission_complete":False,"historical_injury_publication_verified":False,"forecast_created":False,"raw_rows_persisted":0,"production":False}
    require(report["all_final_fields_verified"],"not all nine finals admitted to statistical diagnostic: "+str([(i["game_id"],i.get("reason")) for i in items if i["status"]!="official_supplement_fields_verified"]))
    STAGE["supplement_complete"]=True
    return verified,bg,games,report

def merged_current():
    # Final verification before expensive historical reconstruction.
    added,abg,slate,report=rehydrate_gap()
    games,bg,ln,schedule,old=restore_current_snapshot()
    oldids={g["id"] for g in games};newids={g["id"] for g in added}
    require(not oldids&newids and len(oldids)==261 and len(newids)==9,"duplicate or incomplete supplement")
    # Map IDs using original canonical schedule entries where available. The NBA
    # team IDs are extracted from previously admitted schedule, never guessed.
    teamids={}
    for g in games:
        z=schedule[g["id"]]
        for side in ("home","away"):
            t=g[side];pid=int(z[side+"Team"]["teamId"])
            require(t not in teamids or teamids[t]==pid,"team ID changed")
            teamids[t]=pid
    require(len(teamids)==30,"canonical team ID coverage")
    for z in slate:
        gid=z["gameId"];h=z["homeTeam"]["teamTricode"];a=z["awayTeam"]["teamTricode"]
        require(gid in newids and z["gameStatus"]==3,"new fixture not final")
        schedule[gid]={**z,"gameDateTimeUTC":instant(z["gameDateTimeUTC"]).isoformat().replace("+00:00","Z"),"homeTeam":{**z["homeTeam"],"teamId":teamids[h]},"awayTeam":{**z["awayTeam"],"teamId":teamids[a]}}
    games+=added;bg.update(abg)
    STAGE["merged_current_games"]=len(games)
    STAGE["merged_player_groups"]=len(bg)
    # No supplemental names are used as historical pregame features for these
    # games: every appended game is on the same day, and the target live roster
    # is a separate source. For later days the original identity map needs the
    # supplemental source names; target candidate pool derives from exact IDs.
    require(len(games)==270 and len(bg)==540,"merged coverage")
    return games,bg,ln,schedule,report,old

def build_nominal_bundle():
    current,cbg,cln,sched,supplement,old=merged_current()
    orig,bg,ln,protocol=rehydrate()
    pc=read(PROJECT/"config/player_participation_v1922.json")
    old_idx,old_sel,old_ver,_=build_reports(PROJECT,orig,pc)
    asset=read(PROJECT/"config/v202p0_current_rolling_state.json")["injury_asset"]
    idx,sel,ver,availability=current_reports(current,sched,asset)
    games=orig+current;bg.update(cbg);ln.update(cln);old_idx.update(idx);old_sel.update(sel);old_ver.update(ver)
    fixture={"id":"0022600064","day":"2026-11-27","season":2026,"home":"NYK","away":"MIA"}
    validate_prior(games,fixture)
    rows,keys,cov=keyed_examples(games,bg,ln,old_idx,old_sel,old_ver)
    info={};state_counts=defaultdict(Counter)
    for x,k in zip(rows,keys):
        if x[0]<2024:continue
        for lead in LEADS:
            info[(*k,lead)]=x[4][lead,0]
            if x[0]==2026:
                a,b,age=x[4][lead,0];state_counts[str(lead)]["current_"+a]+=1;state_counts[str(lead)]["previous_"+b]+=1
    return {"games":games,"bg":bg,"report_info":info,"fixture":fixture,"protocol":protocol,"current":current,"supplement":supplement,"old":old,"availability":availability,"state_counts":state_counts,"selected_new_game_clocks":{f"T{c}":{"games":9,"with_latest":sum(sel[g["id"],c,0][0] is not None for g in current if g["day"]=="2026-11-25"),"with_game_in_latest":sum((g["id"],sel[g["id"],c,0][0]) in ver for g in current if g["day"]=="2026-11-25")} for c in LEADS}}

def run():
    z=build_nominal_bundle();games=z["games"];bg=z["bg"];fixture=z["fixture"];info=z["report_info"]
    cfg=read(PROJECT/"config/historical_training.json");ff=read(PROJECT/"config/four_factors_v189.json")
    coefs=read(PROJECT/"reports/quantitative/v202p0_inference_bridge.json")["parity"]["derived_frozen_probability_coefficients"]
    STAGE["nominal_loader_ready"]=True
    STAGE["loader_games"]=len(games)
    STAGE["loader_player_groups"]=len(bg)
    STAGE["loader_report_info_keys"]=len(info)
    base=team_baselines(games,fixture,z["protocol"],cfg,ff)
    result={}
    for lead in LEADS:
        rot,minute=prepare_rotations(games,fixture,bg,info,coefs,lead)
        residual=prepare_residual_state(games,fixture,base,rot,lead)
        result[f"T{lead}"]={**minute,**residual,"prior_rotation_team_games":len(rot),"target_rotation_or_score_computed":False}
    return {"status":"merged_nominal_rolling_state_restored","checked_at_utc":now(),"current_games":len(z["current"]),"total_games":len(games),"latest_game_day_et":max(g["day"] for g in z["current"]),"supplement":z["supplement"],"current_injury_archive":z["availability"],"supplement_injury_nominal_coverage":z["selected_new_game_clocks"],"state":result,"team_baseline_history_count":len(base)-1,"digests":{"games":canonical_digest(games),"player_groups":canonical_digest(sorted((list(k),v) for k,v in bg.items())),"historical_report_info":canonical_digest(sorted((list(k),v) for k,v in info.items()))},"current_candidate_state_counts":{k:dict(v) for k,v in z["state_counts"].items()},"historical_actual_publication_verified":False,"historical_actual_acquisition_verified":False,"formal_admission_complete":False,"current_inference_ready":False,"forecast_created":False,"new_model":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:600],"completed_stages":STAGE,"checked_at_utc":now(),"current_inference_ready":False,"forecast_created":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
