"""Research mainline: attach a genuine frozen shadow to existing result recovery
and AI handoff, never to formal scoring. No network access or additional polling.
Fixed authorized fixture; immutable prediction/receipt files remain untouched.
"""
import hashlib
from collections import Counter
from records import read,require
from providers import instant

FIXTURE="0022600064"
STAGES=("early","T120","T30")

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def frozen(root,asof):
    out=[]
    for stage in STAGES:
        p=root/"reports/quantitative/shadow"/FIXTURE/(stage+".json")
        q=p.with_name(stage+"_readback.json")
        if not (p.is_file() and q.is_file()):continue
        try:
            a,b=read(p),read(q);f=a["fixture"]
            require(f["game_id"]==FIXTURE and f["home_team"]=="NYK" and f["away_team"]=="MIA","fixture")
            require(a["forecast_created"] and b["forecast_created"] and a["shadow_only"] and not a["eligible_for_scoring"],"not a shadow freeze")
            require(b["source_path"]==str(p.relative_to(root)) and b["sha256"]==sha(p) and b["predicted_and_readback_before_scheduled_tip"],"remote receipt")
            require(instant(a["data_cutoff_utc"])<=instant(a["created_at_utc"])<=instant(b["remote_readback_at_utc"])<instant(f["scheduled_tipoff_utc"]) and instant(b["remote_readback_at_utc"])<=instant(asof),"time")
            out.append((stage,a,b,str(p.relative_to(root))))
        except (ValueError,KeyError,TypeError,OSError):continue
    return out

def shadow_targets(root,asof):
    return {a["fixture"]["game_id"]:(a["fixture"]["home_team"],a["fixture"]["away_team"]) for _,a,_,_ in frozen(root,asof)}

def observed_rates(result,observations,asof):
    from pace_efficiency import target
    # Only the archived official final box tied to this verified result.
    bound=result.get("final_time_bounds") or {}
    oid=bound.get("observation_id")
    if oid:
        candidates=[observations[oid]] if oid in observations else []
    else:
        refs={(x["url"],x["retrieved_at_utc"]) for x in result["source_references"] if x["grade"]=="official" and x["url"].endswith("/box-score")}
        candidates=[o for o in observations.values() if o.get("game_id")==result["game_id"] and o.get("game_status")==3 and any((s["source_url"],s["retrieved_at_utc"]) in refs for s in o.get("sources",[]))]
    fields=dict(pts="points",fga="fieldGoalsAttempted",fgm="fieldGoalsMade",fg3m="threePointersMade",fta="freeThrowsAttempted",ftm="freeThrowsMade",orb="reboundsOffensive",drb="reboundsDefensive")
    for o in candidates:
        try:
            require(o["game_id"]==result["game_id"] and not o.get("synthetic") and o["game_status"]==3 and instant(o["retrieved_at_utc"])<=instant(asof),"not eligible observation")
            require(set(o.get("data_quality",[]))<={"unknown_or_stale_event_time"},"final data conflict")
            g={"id":result["game_id"],"day":instant(result["actual_tipoff_utc"]).date().isoformat(),"home":result["home_team"],"away":result["away_team"],"duration_minutes":48+5*result["overtime_periods"]}
            for side in ("home","away"):
                d=o["sides"][side];s=d["shooting_statistics"]
                require(d["score"]==result["final_score"][side],"final score conflict")
                bb={k:s[v] for k,v in fields.items()}
                # Do not infer team-total turnovers from an ambiguous player-only total.
                tv=s.get("turnoversTotal")
                if tv is None and type(s.get("turnovers")) is int and type(s.get("turnoversTeam")) is int:
                    tv=s["turnovers"]+s["turnoversTeam"]
                require(type(tv) is int and tv>=0,"team-total turnover field unavailable")
                bb["tov"]=tv;g[side+"_box"]=bb
            x=target(g);return {"status":"same_estimator_verified","observation_id":o["observation_id"],"retrieved_at_utc":o["retrieved_at_utc"],"pace":x["pace"],"home_ppp":x["home_ppp"],"away_ppp":x["away_ppp"],"home_four_factors":x["home_four_factors"],"away_four_factors":x["away_four_factors"]}
        except (ValueError,KeyError,TypeError):continue
    return {"status":"unavailable","reason":"No matched archived Final box with complete same-definition team counts; score-only errors remain valid."}

def error_components(pred,actual):
    from pace_efficiency import decompose
    t=decompose(pred,actual);p=pred["pace"];q=actual["pace"];h=pred["home_ppp"];a=pred["away_ppp"];u=actual["home_ppp"];v=actual["away_ppp"]
    m={"pace":(p-q)*(h-a+u-v)/2,"home_efficiency":(h-u)*(p+q)/2,"away_efficiency":-(a-v)*(p+q)/2}
    e=p*(h-a)-q*(u-v);require(abs(sum(m.values())-e)<1e-8,"margin decomposition mismatch")
    return {"total":t,"margin":{**m,"margin_error":e},"interpretation":"Arithmetic decomposition; no causal attribution."}

def build(root,ledger,observations,asof):
    from v202p0_shadow_review import evaluate
    items=[];targets=frozen(root,asof)
    for stage,p,receipt,path in targets:
        f=p["fixture"];gid=f["game_id"];row={"game_id":gid,"stage":stage,"teams":[f["home_team"],f["away_team"]],"forecast_path":path,"receipt_path":path[:-5]+"_readback.json","cutoff_utc":p["data_cutoff_utc"],"remote_readback_at_utc":receipt["remote_readback_at_utc"],"team_only":p["team_only"],"player_adjusted":p["player_adjusted"],"candidate_states":p["candidate_states"],"current_injury_data_incomplete":p["current_injury_data_incomplete"],"formal_scoring":False,"status":"await_result","review":None}
        pair=ledger.rows["result"].get(gid)
        if pair and instant(pair[1])<=instant(asof):
            result,stamp=pair
            try:
                rev=evaluate(p,receipt,result);rates=observed_rates(result,observations,asof)
                # evaluate() has wallclock timestamp; derived handoff must use its own as-of clock.
                rev["created_at_utc"]=asof
                row.update(status="numeric_review_ready",result_receipt_utc=stamp,review=rev,actual_rates=rates)
                if rates["status"]=="same_estimator_verified":
                    row["decomposition"]={k:error_components(p[k],rates) for k in ("team_only","player_adjusted")}
                else:row["decomposition"]=None
                row["next_ai_review"]={"state":"evidence_review_needed","questions":["Which forecast error changed after accounting for player availability?","Was the largest signed error pace or efficiency, if comparable data exist?","What directly observed rotation, role or matchup evidence supports an explanation?","What alternative explanation and falsifiable future-game check should be retained?"],"requirement":"Reuse official result and original forecast; no invented causality; retain a single game observation, not a model change."}
            except (ValueError,KeyError,TypeError) as e:row.update(status="not_eligible_for_shadow_review",reason=str(e)[:240])
        items.append(row)
    return {"as_of_utc":asof,"fixture_scope":[FIXTURE],"frozen_stages":len(items),"unique_games_with_shadow":len({q["game_id"] for q in items}),"numeric_reviews_ready":sum(x["status"]=="numeric_review_ready" for x in items),"formal_scoring":False,"items":items,"note":"Shadow stages are repeated observations of one game, not independent samples. Do not pool into the formal leaderboard."}

def feedback_for_teams(report,teams):
    return [x for x in report["items"] if x["status"]=="numeric_review_ready" and set(x["teams"])&set(teams)]

