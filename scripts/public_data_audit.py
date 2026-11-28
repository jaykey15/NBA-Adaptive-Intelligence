"""Isolated dual-source qualification. Limited public file reading for private quality checks.
No source rows, production packets, forecasts or training are written.
"""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
import hashlib, json, math
from records import PROJECT, read, require, now
from source_inventory import inventory
from warehouse import FIELDS, pair_games, aggregate, counts, team
from warehouse_features import shot_zones
from free_source_engine import normalize, summaries
from source_sample import bounded_public_payload, public_audit_asset

CORE=("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")

def blob(path):
    raw=path.read_bytes()
    return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()

def fixed_reference(root,cfg):
    for p,sha in cfg["reference_pins"].items():
        require(blob(root/p)==sha,"Reference pin changed: "+p)
    cohort=read(root/"config/v201_data_admission.json")["reference_cohort"]["sample"]
    events=read(root/"reports/quantitative/v201_event_quality_r3.json")["games"]
    boxes=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")["reference_receipts"]
    ids={g["id"] for g in cohort}
    require(len(cohort)==len(ids)==len(events)==len(boxes)==60,"Fixed denominator")
    require(ids=={g["id"] for g in events}=={g["id"] for g in boxes},"Reference cohort mismatch")
    return {"fixed_games":60,"extra_overtime":sum(g["stratum"]=="extra_overtime" for g in cohort),
            "official_event_reference_verified":sum(g["reference"]["reference_status"]=="verified" for g in events),
            "official_box_receipt_status":dict(Counter(g["status"] for g in boxes)),
            "box_exception_game_ids":[g["id"] for g in boxes if g["status"]!="dual_extraction_match"],
            "new_candidate_games_compared":0,"note":"Existing official receipts are fixed references, not new candidate results."}

def normalize_team(row,abbreviations):
    tid=str(row["team_id"]);opp=str(row["opp_team_id"])
    require(tid in abbreviations and opp in abbreviations and tid!=opp,"Team key mismatch")
    require(type(row["home"]) is bool and type(row["win"]) is bool,"Unknown venue or win flag")
    return {"game_id":str(row["game_id"]).zfill(10),"team_id":tid,"team_abbreviation":team(abbreviations[tid]),
            "game_date":str(row["game_date"])[:10],"matchup":abbreviations[tid]+(" vs. " if row["home"] else " @ ")+abbreviations[opp],
            "wl":"W" if row["win"] else "L","min":row["min"],**counts(row,FIELDS)}

def derived_team_rows(rows,abbreviations,cutoff):
    paired=pair_games([normalize_team(r,abbreviations) for r in rows],cutoff)
    # Existing estimate retains the existing explicit definition. It is NOT the
    # publisher's official counted possession statistic.
    return {t:aggregate([r for r in paired if r["team"]==t]) for t in sorted({r["team"] for r in paired})}

def normalize_shot(row):
    require(row["is_field_goal"] is True,"Not a field attempt")
    require(row["team_id"] is not None and row["action_id"] is not None,"Unknown shot identity")
    require(row["shot_result"] in ("Made","Missed") and row["shot_value"] in (2,3),"Invalid shot")
    return {"game_id":str(row["game_id"]).zfill(10),"team_id":str(row["team_id"]),"game_event_id":row["action_id"],
            "shot_result":row["shot_result"],"shot_value":row["shot_value"],"shot_distance":row["shot_distance"],
            "x_legacy":row["x"],"y_legacy":row["y"]}

def check_rotations(rows):
    spec={"kind":"rotation","mapping":{"game":"game_id","team":"team_id","player":"player_id","start":"in_time","end":"out_time","verified":"matches_box_score"}}
    groups,errors=normalize(rows,spec,"NBA","2026-11-28")
    return summaries("rotation",groups,errors)


def groups(rows):
    out=defaultdict(list)
    for r in rows:
        gid=str(r["game_id"]).zfill(10)
        if gid.startswith("002"):out[gid].append(r)
    return out

def current_checks(data):
    out={}
    if "billmill_team_game_logs" not in data or "billmill_team_seasons" not in data:return out
    labels={str(r["team_id"]):r["nba_abbrev"] for r in data["billmill_team_seasons"]}
    teams=groups(data["billmill_team_game_logs"])
    good={};bad={}
    for gid,rows in teams.items():
        try:
            result=derived_team_rows(rows,labels,"2026-11-28")
            require(len(result)==2,"Not two eligible teams")
            good[gid]=rows
        except Exception as e:bad[gid]=str(e)[:120]
    out["team_log_and_derived_four_factors"]={"regular_games":len(teams),"passed":len(good),"failed":len(bad),"exceptions":bad,"teams_in_passed_games":len({str(r["team_id"]) for rr in good.values() for r in rr}),"latest_game_date":max((str(r["game_date"])[:10] for rr in good.values() for r in rr),default=None),"definition":"Existing estimated possessions/four factors; not official exact pace."}
    if "billmill_player_game_logs" in data:
        pp=groups(data["billmill_player_game_logs"]);ok=0;err={}
        for gid,rr in good.items():
            try:
                rows=pp.get(gid,[])
                require(rows and len({(str(r["team_id"]),str(r["player_id"])) for r in rows})==len(rows),"Missing or duplicate player rows")
                totals=defaultdict(float)
                for r in rows:totals[str(r["team_id"])]+=float(r["pts"])
                require(dict(totals)=={str(r["team_id"]):float(r["pts"]) for r in rr},"Player points vs team mismatch")
                ok+=1
            except Exception as e:err[gid]=str(e)[:120]
        out["player_log_points_reconciliation"]={"eligible_games":len(good),"passed":ok,"failed":len(err),"exceptions":err,"not_official_independent":True}
    if "billmill_game_rotations" in data:
        gr=groups(data["billmill_game_rotations"]);ok=0;err={}
        for gid in good:
            try:
                v,b=check_rotations(gr.get(gid,[]))
                require(gid in v and not b,"Missing, unverified or inconsistent five-player intervals")
                ok+=1
            except Exception as e:err[gid]=str(e)[:120]
        out["rotation_structural"]={"eligible_games":len(good),"passed":ok,"failed":len(err),"exceptions":err,"not_lineup_ppp_verified":True}
    if "billmill_game_events" in data:
        ev=groups(data["billmill_game_events"]);ok=0;err={}
        for gid,rr in good.items():
            try:
                rows=ev.get(gid,[]);require(rows,"Missing events")
                shots=[normalize_shot(r) for r in rows if r["is_field_goal"] is True]
                require(len({r["game_event_id"] for r in shots})==len(shots),"Duplicate shot id")
                for r in rr:
                    side=str(r["team_id"]);opp=str(r["opp_team_id"])
                    q=shot_zones(shots,side,[gid],{gid:opp},{"offense":int(r["fga"])})
                    z=q["data"]["offense"]
                    require(z["attempts"]==r["fga"] and sum(x["fgm"] for x in z["zones"].values())==r["fgm"],"Shot FGA/FGM mismatch")
                ok+=1
            except Exception as e:err[gid]=str(e)[:120]
        out["shot_denominators"]={"eligible_games":len(good),"passed":ok,"failed":len(err),"exceptions":err,"custom_zones_not_official_zone_labels":True}
    return out

def historical_partial(root,data):
    cohort=read(root/"config/v201_data_admission.json")["reference_cohort"]["sample"]
    refs={g["id"]:g for g in read(root/"reports/quantitative/v201_event_quality_r3.json")["games"]}
    checks=[]
    for g in cohort:
        gid=g["id"];year=int(gid[3:5])+2001
        item={"id":gid,"status":"unresolved"}
        try:
            teams=data["billmill_team_game_logs_"+str(year)]
            labels={str(r["team_id"]):r["nba_abbrev"] for r in data["billmill_team_seasons_"+str(year)]}
            rr=[r for r in teams if str(r["game_id"]).zfill(10)==gid]
            require(len(rr)==2,"Missing team game pair")
            ref=refs[gid];official=ref["stat_definitions"]["teams"]
            diffs=[];n=0
            for r in rr:
                t=team(labels[str(r["team_id"])])
                require(t in official and str(r["game_date"])[:10]==g["day"],"Team/date mismatch")
                v=official[t]
                for k,b in (("oreb",v["orb"]["official"]),("dreb",v["drb"]["official"]),("tov",v["tov"]["official"])):
                    if r[k]!=b:diffs.append(t+"."+k)
                    n+=1
            item.update(status="match" if not diffs else "mismatch",fields_compared=n,mismatched_fields=diffs)
        except Exception as e:item["reason"]=str(e)[:120]
        checks.append(item)
    return {"fixed_denominator":60,"partial_official_counts":dict(Counter(x["status"] for x in checks)),"fields":"team ORB, DRB, total turnovers only; existing official PDF extraction receipts, not a new full official box audit","games":checks,"full_official_audit_passed":False}

def audit(root=PROJECT):
    cfg=read(root/"config/public_data_audit_20261128.json")
    reference=fixed_reference(root,cfg)
    data={};receipts=[];remaining=cfg["limits"]["max_total_bytes"]
    for a in cfg["assets"]:
        try:
            public_audit_asset(cfg,a["id"])
            pf,r=bounded_public_payload(cfg,a["id"],remaining)
            remaining-=r["bytes"]
            # Restrict row materialization to necessary projections and do not save any source rows.
            cols=pf.schema_arrow.names
            if a["provider"]=="billmill" and a["layer"] in ("team_game_logs","team_seasons","player_game_logs","game_rotations","game_events"):
                keep={"team_game_logs":["game_id","team_id","opp_team_id","game_date","home","win","min",*FIELDS],"team_seasons":["team_id","nba_abbrev"],"player_game_logs":["game_id","team_id","player_id","pts"],"game_rotations":["game_id","team_id","player_id","in_time","out_time","matches_box_score"],"game_events":["game_id","team_id","action_id","is_field_goal","shot_result","shot_value","shot_distance","x","y"]}[a["layer"]]
                require(set(keep)<=set(cols),"Expected projection missing: "+str(sorted(set(keep)-set(cols))))
                data[a["id"]]=pf.read(columns=keep).to_pylist()
            receipts.append(r)
        except Exception as e:
            receipts.append({"id":a["id"],"status":"unavailable","reason":str(e)[:200]})
    result={"checked_at_utc":now(),"reference":reference,"assets":receipts,"actual_payloads_read":sum(r["status"]=="read_for_one_time_quality_audit" for r in receipts),"bytes_read_successful_payloads":cfg["limits"]["max_total_bytes"]-remaining,"current_checks":current_checks(data),"historical_partial":historical_partial(root,data),"production_imports":0,"raw_rows_persisted":0,"full_seven_core_admission":False,"decision":"research_only_no_production_promotion","limitations":["One-time public reading, no recurring source authorization asserted.","Historical comparison covers only three official count fields; other seven-core numeric/coverage requirements remain separate.","No training, gambling use, new schedule or source registry promotion."]}
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    result=audit();a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("PUBLIC_AUDIT_RESULT "+json.dumps(result,separators=(",",":")))
