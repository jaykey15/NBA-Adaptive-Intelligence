"""Bounded follow-up: original 22 public files, 60 exact official final-box PDFs.
No production input, data persistence, recurring acquisition, wagering or training.
"""
import argparse,hashlib,json,math,re
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from records import PROJECT,read,require,now
from source_sample import bounded_public_payload
from public_data_audit import fixed_reference,blob,groups,derived_team_rows,normalize_shot,check_rotations
from official_final_box_v1869 import get_pdf,dual
from warehouse import FIELDS,team
from warehouse_features import shot_zones
from datetime import datetime
from zoneinfo import ZoneInfo

def gid(v):return str(v).zfill(10)
def valid(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def close(v,w,tol):return valid(v) and valid(w) and abs(v-w)<=tol+1e-8
def rate(a,b):return a/b if b else None
def keygroups(rows):
    out=defaultdict(list)
    for r in rows:out[gid(r["game_id"])].append(r)
    return out

def box_compare(rows,labels,ref,g):
    require(len(rows)==2,"Missing or duplicate team pair")
    require({team(labels[str(x["team_id"])]) for x in rows}==set(ref["teams"]),"Team identity mismatch")
    diffs=[];n=0
    for r in rows:
        t=team(labels[str(r["team_id"])]);b=ref["teams"][t]
        require(str(r["game_date"])[:10]==g["day"],"Date mismatch")
        for k in FIELDS:
            want=b[{"oreb":"orb","dreb":"drb"}.get(k,k)]
            n+=1
            if r[k]!=want:diffs.append({"field":t+"."+k,"candidate_minus_official":r[k]-want if valid(r[k]) else None})
        m=r["min"];m=m*5 if valid(m) and m<240 else m
        n+=1
        if m!=b["min"]:diffs.append({"field":t+".min","candidate_minus_official":m-b["min"] if valid(m) else None})
    return {"fields_compared":n,"mismatches":diffs,"status":"match" if not diffs else "mismatch"}

def official_audit(root,data):
    cohort=read(root/"config/v201_data_admission.json")["reference_cohort"]["sample"]
    refs={x["id"]:x for x in read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")["reference_receipts"]}
    require(len(cohort)==len(refs)==60,"Reference cohort")
    def one(g):
        id=g["id"];r=refs[id];out={"id":id,"status":"unresolved","url":r["source_url"]}
        try:
            url=r["source_url"]
            require(re.fullmatch(r"https://statsdmz\.nba\.com/pdfs/\d{8}/\d{8}_[A-Z]{6}(?:_book)?\.pdf",url),"Unapproved reference URL")
            raw=get_pdf(url,cap=4000000)
            digest=hashlib.sha256(raw).hexdigest()
            require(digest==r["pdf_sha256"],"Official reference bytes changed; do not replace fixed reference")
            ref,page=dual(raw,g["day"],{g["home"],g["away"]})
            year=int(id[3:5])+2001
            labels={str(x["team_id"]):x["nba_abbrev"] for x in data["billmill_team_seasons_"+str(year)]}
            rr=[x for x in data["billmill_team_game_logs_"+str(year)] if gid(x["game_id"])==id]
            out.update(box_compare(rr,labels,ref,g),reference_hash=digest,page=page,reference_verified=True)
        except Exception as e:out["reason"]=str(e)[:180]
        return out
    with ThreadPoolExecutor(max_workers=3) as ex:checks=list(ex.map(one,cohort))
    return {"n":60,"counts":dict(Counter(x["status"] for x in checks)),"fields_compared":sum(x.get("fields_compared",0) for x in checks),"field_mismatches":sum(len(x.get("mismatches",[])) for x in checks),"games":checks,"scope":"11 team box fields per side, official dual PDF extraction; not player, tracking, possession boundary or lineup efficiency truth"}

def advanced_checks(teams):
    stats=defaultdict(lambda:{"tested":0,"within_tolerance":0,"missing":0,"max_abs_error":0})
    for rr in teams.values():
        if len(rr)!=2:continue
        for r,o in ((rr[0],rr[1]),(rr[1],rr[0])):
            dur=r["min"]/5 if r["min"]>=240 else r["min"]
            checks={"efg_pct":(rate(r["fgm"]+.5*r["fg3m"],r["fga"]),.0011),
                    "ts_pct":(rate(r["pts"],2*(r["fga"]+.44*r["fta"])),.0011),
                    "net_rating":(r["off_rating"]-r["def_rating"] if valid(r["off_rating"]) and valid(r["def_rating"]) else None,.21),
                    "off_rating_using_counted_poss":(rate(100*r["pts"],r["poss"]) if valid(r["poss"]) else None,.21),
                    "def_rating_using_opponent_counted_poss":(rate(100*o["pts"],o["poss"]) if valid(o["poss"]) else None,.21),
                    "pace_using_both_counted_poss":(rate(48*(r["poss"]+o["poss"])/2,dur) if valid(r["poss"]) and valid(o["poss"]) else None,.21)}
            for k,(expected,tol) in checks.items():
                name={"off_rating_using_counted_poss":"off_rating","def_rating_using_opponent_counted_poss":"def_rating","pace_using_both_counted_poss":"pace"}.get(k,k)
                got=r.get(name);s=stats[k]
                if not valid(got) or not valid(expected):s["missing"]+=1;continue
                s["tested"]+=1;s["within_tolerance"]+=close(got,expected,tol);s["max_abs_error"]=max(s["max_abs_error"],abs(got-expected))
    return {"checks":dict(stats),"scope":"Formula diagnostics on publisher reported values, not independent validation of proprietary exact rating denominators"}

def player_checks(players,season):
    pr=defaultdict(list)
    for g,rr in players.items():
        for r in rr:pr[str(r["player_id"])].append(r)
    ids=set();dups=0;bad=Counter();tested=0
    for r in season:
        if r["season_type"]!="regular_season":continue
        pid=str(r["player_id"])
        if pid in ids:dups+=1;continue
        ids.add(pid);rr=pr.get(pid,[])
        tested+=1
        for k in ("pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov"):
            if not rr or r[k]!=sum(x[k] for x in rr):bad[k]+=1
        if not valid(r["usg_pct"]) or not 0<=r["usg_pct"]<=1:bad["usg_pct_missing_or_outside_fraction"]+=1
        if not close(r["ts_pct"],rate(r["pts"],2*(r["fga"]+.44*r["fta"])),.0011):bad["ts_pct_formula_or_zero_denominator"]+=1
    return {"regular_season_player_rows":tested,"duplicate_player_ids":dups,"mismatch_counts_by_field":dict(bad),"log_player_ids_missing_season":len(set(pr)-ids),"note":"Season totals include traded-player combined history; last-team assignment is not a current roster verification. Scope diagnostic, not official player-level audit."}

def ramiro_checks(data,teams,labels):
    pos=keygroups(data["ramiro_possessions"]);st=keygroups(data["ramiro_lineup_stats"]);pb=keygroups(data["ramiro_pbp"]);out=[];common=set(teams)&set(pos)&set(st)&set(pb)
    for g in sorted(common):
        rr=teams[g]
        if len(rr)!=2:continue
        expected={team(labels[str(r["team_id"])]):r["pts"] for r in rr}
        counts=defaultdict(float);points=defaultdict(float)
        for r in pos[g]:
            t=team(r["team_poss"]);counts[t]+=1
            if valid(r["pts_poss"]):points[t]+=r["pts_poss"]
        lp=defaultdict(float);duration=defaultdict(float);lc=defaultdict(float)
        for r in st[g]:
            t=team(r["team"]);lp[t]+=r["pts_team"] if valid(r["pts_team"]) else 0;duration[t]+=r["secs_played"] if valid(r["secs_played"]) else 0;lc[t]+=r["poss_team"] if valid(r["poss_team"]) else 0
        target={team(labels[str(r["team_id"])]):r["poss"] for r in rr}
        m=rr[0]["min"];dur=60*(m/5 if m>=240 else m)
        out.append({"id":g,"possession_points_match":dict(points)==expected,"lineup_points_match":dict(lp)==expected,"lineup_duration_match":set(duration)==set(expected) and all(close(x,dur,.2) for x in duration.values()),"possession_count_identity_match":set(counts)==set(target),"count_abs_diffs":{t:abs(counts[t]-v) for t,v in target.items() if t in counts and valid(v)},"lineup_vs_possession_count_match":dict(lc)==dict(counts)})
    return {"common_games":len(common),"billmill_games":len(teams),"ramiro_pos_games":len(pos),"ramiro_lineup_games":len(st),"compared":len(out),"checks":{k:sum(r[k] for r in out) for k in ("possession_points_match","lineup_points_match","lineup_duration_match","possession_count_identity_match","lineup_vs_possession_count_match")},"count_abs_diff_max":max((v for r in out for v in r["count_abs_diffs"].values()),default=None),"exceptions":[r for r in out if not all(r[k] for k in ("possession_points_match","lineup_points_match","lineup_duration_match","lineup_vs_possession_count_match"))][:12],"note":"Same NBA upstream; provider possession/stint boundaries can differ, no forced equivalence or silent substitution."}

def current(data):
    labels={str(r["team_id"]):r["nba_abbrev"] for r in data["billmill_team_seasons"]}
    cutoff=datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    teams={g:r for g,r in groups(data["billmill_team_game_logs"]).items() if all(str(x["game_date"])[:10]<cutoff for x in r)}
    schedule=keygroups(data["billmill_schedule"]);events=groups(data["billmill_game_events"]);rot=groups(data["billmill_game_rotations"]);players=groups(data["billmill_player_game_logs"])
    neutral=[];anomalies=[];good={}
    for g,rr in teams.items():
        try:
            require(len(rr)==2,"Not two teams")
            if any(r["home"] is None for r in rr):
                sc=schedule.get(g,[])
                require(len(sc)==1 and sc[0]["neutral_site"] is True and {str(r["team_id"]) for r in rr}=={str(sc[0]["home_team_id"]),str(sc[0]["away_team_id"])},"Venue unresolved")
                # Designated sides from schedule for transformation only; do not use as actual home-court feature.
                neutral.append(g);rs=[dict(r,home=str(r["team_id"])==str(sc[0]["home_team_id"])) for r in rr]
            else:rs=rr
            require(len(derived_team_rows(rs,labels,cutoff))==2,"Pair missing")
            good[g]=rr
        except Exception as e:anomalies.append({"id":g,"kind":"team","reason":str(e)[:150]})
    rotation_good=0;shot_good=0
    for g,rr in good.items():
        a,b=check_rotations(rot.get(g,[]))
        if g in a and not b:rotation_good+=1
        else:
            raw=rot.get(g,[]);mins=defaultdict(float)
            for r in raw:
                if valid(r["in_time"]) and valid(r["out_time"]):mins[str(r["player_id"])]+=r["out_time"]-r["in_time"]
            diffs=[abs(mins[str(r["player_id"])]-60*r["min"]) for r in players.get(g,[]) if valid(r["min"])]
            anomalies.append({"id":g,"kind":"rotation","publisher_false_rows":sum(r["matches_box_score"] is False for r in raw),"max_player_seconds_delta":max(diffs,default=None),"quarantined":True})
        try:
            shots=[normalize_shot(r) for r in events.get(g,[]) if r["is_field_goal"] is True]
            require(len({r["game_event_id"] for r in shots})==len(shots),"Duplicate shot id")
            deltas=[]
            for r in rr:
                t=str(r["team_id"]);z=shot_zones(shots,t,[g],{g:str(r["opp_team_id"])},{"offense":int(r["fga"])})["data"]["offense"]
                da=z["attempts"]-r["fga"];dm=sum(x["fgm"] for x in z["zones"].values())-r["fgm"]
                if da or dm:deltas.append({"team":labels[t],"fga_delta":da,"fgm_delta":dm,"field_goal_flag_count":sum(x["team_id"]==t for x in shots)})
            if not deltas:shot_good+=1
            else:anomalies.append({"id":g,"kind":"shots","deltas":deltas,"quarantined":True})
        except Exception as e:anomalies.append({"id":g,"kind":"shots","reason":str(e)[:150],"quarantined":True})
    final=set(g for g,rr in schedule.items() if g.startswith("002") and len(rr)==1 and str(rr[0]["game_date"])[:10]<cutoff and str(rr[0]["status"])=="3")
    return {"cutoff_date_exclusive":cutoff,"regular_games":len(teams),"valid_team_games":len(good),"neutral_site_verified":neutral,"rotation_valid":rotation_good,"shot_valid":shot_good,"schedule_status_values":dict(Counter(str(r["status"]) for rr in schedule.values() for r in rr)),"schedule_status3_prior_games":len(final),"missing_from_team_logs":sorted(final-set(teams)),"last_game_date":max((str(r["game_date"])[:10] for rr in good.values() for r in rr),default=None),"anomalies":anomalies,"advanced":advanced_checks(good),"players":player_checks(players,data["billmill_player_season_stats"]),"ramiro":ramiro_checks(data,good,labels)}

def run(root=PROJECT):
    cfg=read(root/"config/public_data_audit_20261128.json")
    fixed_reference(root,cfg)
    data={};receipts=[];remaining=cfg["limits"]["max_total_bytes"]
    for a in cfg["assets"]:
        if a["layer"] in ("injury_report","player_seasons"):continue # not needed for this focused follow-up
        try:
            pf,r=bounded_public_payload(cfg,a["id"],remaining);remaining-=r["bytes"];receipts.append(r)
            # Exact documented public files only, project needed columns.
            if a["provider"]=="billmill":
                keep={"team_game_logs":["game_id","team_id","opp_team_id","game_date","home","win","min",*FIELDS,"off_rating","def_rating","net_rating","pace","poss","efg_pct","ts_pct"],"team_seasons":["team_id","nba_abbrev"],"player_game_logs":["game_id","team_id","player_id","min",*FIELDS],"player_season_stats":["season_type","player_id","usg_pct","ts_pct",*FIELDS],"game_rotations":["game_id","team_id","player_id","in_time","out_time","matches_box_score"],"game_events":["game_id","team_id","action_id","is_field_goal","shot_result","shot_value","shot_distance","x","y"],"schedule":["game_id","game_date","home_team_id","away_team_id","neutral_site","status"]}[a["layer"]]
            else:keep={"pbp":["game_id"],"possessions":["game_id","team_poss","pts_poss"],"lineup_stats":["game_id","team","pts_team","poss_team","secs_played"]}[a["layer"]]
            data[a["id"]]=pf.read(columns=keep).to_pylist()
        except Exception as e:receipts.append({"id":a["id"],"status":"error","reason":str(e)[:180]})
    result={"checked_at_utc":now(),"assets_read":sum(x["status"]=="read_for_one_time_quality_audit" for x in receipts),"asset_errors":[x for x in receipts if x["status"]=="error"],"bytes_read":cfg["limits"]["max_total_bytes"]-remaining,"official_60":official_audit(root,data),"production_imports":0,"full_seven_core_admission":False}
    try:result["current"]=current(data)
    except Exception as e:result["current_error"]=str(e)[:220]
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print("DUAL_R2_RESULT "+json.dumps(r,separators=(",",":"),allow_nan=False))
