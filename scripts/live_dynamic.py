"""Separate, research-only dynamic forecasts. No backfilled prospective predictions."""
import math
from collections import Counter,defaultdict
from statistics import NormalDist,fmean
from records import PROJECT,read,now,require
from providers import instant
from livegame import seconds,ident,rows
from quantitative import save
from evaluation import paired_delta
from totals_research import probabilities

def build(pred,obs,generated,cfg):
    if obs.get("game_status")!=2 or obs.get("data_quality") or obs.get("period") not in (1,2,3,4):return None
    p=obs["period"];clock=seconds(obs.get("game_clock"))
    if clock is None or not 0<=clock<=720 or (p==4 and clock==0):return None
    if not obs.get("source_event_time_utc") or not instant(obs["source_event_time_utc"])<=instant(obs["retrieved_at_utc"])<=instant(generated):return None
    if (instant(generated)-instant(obs["source_event_time_utc"])).total_seconds()>cfg["max_lag_seconds"]:return None
    elapsed=(p-1)*12+12-clock/60;remaining=48-elapsed
    if elapsed<cfg["minimum_elapsed_minutes"] or remaining<=0:return None
    ss=[obs["sides"][k] for k in ("home","away")]
    pts=[s.get("score") for s in ss];poss=[s.get("estimated_possessions") for s in ss]
    prior=[pred.get("projected_"+k+"_score") for k in ("home","away")]
    if any(type(x) not in (float,int) or not math.isfinite(x) or x<0 for x in pts+poss+prior) or min(poss)<cfg["minimum_possessions"] or min(prior)<=0:return None
    forms=[((pred.get("team_form",{}).get(k) or {}).get("season") or {}).get("pace") for k in ("home","away")]
    pp=fmean(forms) if all(type(v) in (float,int) and 75<=v<=125 for v in forms) else cfg["prior_possessions"]
    actual_rate=fmean(poss)/elapsed
    rate=(actual_rate*elapsed+pp/48*cfg["pace_prior_minutes"])/(elapsed+cfg["pace_prior_minutes"])
    left=rate*remaining
    ep=[(x+cfg["efficiency_prior_possessions"]*base/pp)/(n+cfg["efficiency_prior_possessions"]) for x,n,base in zip(pts,poss,prior)]
    scores=[x+left*v for x,v in zip(pts,ep)];margin=scores[0]-scores[1];total=sum(scores)
    ms=max(cfg["min_remaining_sd"],cfg["margin_sd"]*math.sqrt(remaining/48));ts=max(cfg["min_remaining_sd"],cfg["total_sd"]*math.sqrt(remaining/48))
    # No verified totals line in existing pregame schema. Distribution only; do not invent one.
    flags=[]
    for side,s in zip(("home","away"),ss):
        for pl in s.get("players") or []:
            if pl.get("status") in ("INJURED","EJECTED"):flags.append({"side":side,"player":pl.get("name"),"status":pl["status"]})
            fouls=(pl.get("statistics") or {}).get("foulsPersonal")
            if type(fouls) in (int,float) and fouls>=(3 if p<=2 else 5):flags.append({"side":side,"player":pl.get("name"),"fouls":fouls})
    return {"id":ident([pred["prediction_id"],obs["observation_id"],cfg["version"]]),"version":cfg["version"],"game_id":obs["game_id"],"prediction_id":pred["prediction_id"],"observation_id":obs["observation_id"],
            "generated_at_utc":generated,"data_cutoff_utc":obs["retrieved_at_utc"],"period":p,"checkpoint":"Q"+str(p)+("_end" if clock==0 else "_first_observed"),"remaining_minutes":remaining,"estimated_remaining_possessions":left,
            "observed_possessions":poss,"estimated_points_per_possession":ep,"prior_pace":pp,"projected_home":scores[0],"projected_away":scores[1],"margin":margin,"total":total,
            "home_probability":NormalDist(margin,ms).cdf(0)*-1+1,"total_sd":ts,"margin_sd":ms,"total_interval80":[total-1.2815515655*ts,total+1.2815515655*ts],"player_risk_flags":flags,"status":"uncalibrated_shadow_regulation_remainder_overtime_not_modeled"}

def evaluate(root,ledger,at,cfg):
    obs={o["observation_id"]:o for o in rows(root/"live/observations")};old=list(rows(root/"live/forecasts"));new=list(rows(root/"live/dynamic_v185"))
    by={};replay={};counts=Counter()
    for x in old:
        p=ledger.rows["prediction"].get(x["pregame_prediction_id"]);r=ledger.rows["result"].get(x["game_id"]);o=obs.get(x["current_observation_id"])
        if not p or not r or not o:continue
        rr=r[0]
        if not instant(p[1])<instant(rr["actual_tipoff_utc"])<=instant(o["retrieved_at_utc"])<=instant(x["generated_at_utc"])<instant(rr.get("final_time_bounds",{}).get("lower_utc",rr["final_at_utc"])):continue
        # Reconstruct with original generation timestamp only for a labeled diagnostic, NEVER archive as a forecast.
        z=build(p[0],o,x["generated_at_utc"],cfg)
        if z:replay[(z["game_id"],z["checkpoint"])]=(z,x,rr)
    oldidx={(x["pregame_prediction_id"],x["current_observation_id"]):x for x in old}
    for z in new:
        p=ledger.rows["prediction"].get(z["prediction_id"]);r=ledger.rows["result"].get(z["game_id"]);o=obs.get(z["observation_id"]);x=oldidx.get((z["prediction_id"],z["observation_id"]))
        if not p or not o or not x:counts["unlinked"]+=1;continue
        if not r:counts["awaiting_result"]+=1;continue
        rr=r[0]
        if not instant(p[1])<instant(rr["actual_tipoff_utc"])<=instant(o["retrieved_at_utc"])<=instant(z["generated_at_utc"])<instant(rr.get("final_time_bounds",{}).get("lower_utc",rr["final_at_utc"])) or instant(r[1])>instant(at):counts["ineligible"]+=1;continue
        by[(z["game_id"],z["checkpoint"])]=(z,x,rr)
    def metrics(entries):
        games=defaultdict(list)
        for (gid,cp),(z,x,r) in entries.items():
            h,a=r["final_score"]["home"],r["final_score"]["away"];y=int(h>a)
            games[gid].append({"shadow_brier":(z["home_probability"]-y)**2,"old_brier":(x["current_home_probability"]-y)**2,"shadow_total_mae":abs(z["total"]-h-a),"old_total_mae":abs(x["projected_final_total"]-h-a),"shadow_margin_mae":abs(z["margin"]-h+a),"old_margin_mae":abs(x["projected_final_margin"]-h+a)})
        return {"games":len(games),"checkpoints":sum(map(len,games.values())),"metrics":{k:fmean(fmean(x[k] for x in v) for v in games.values()) for k in next(iter(games.values()))[0]} if games else {}}
    out={"version":cfg["version"],"as_of_utc":at,"production_active":False,"archived_shadow_forecasts":len(new),"prospective":metrics(by),"retrospective_diagnostic_not_prospective":metrics(replay),"counts":dict(counts),"notes":["Equal game weighting; replay uses old observation, not a historical freeze.","Only regulation remainder modeled; no calibrated overtime tail.","Player flags are observations, not numerical adjustments; lineup and tactical inference unavailable.","No market total line invented; no real-time execution or risk recommendations."]}
    save(root/"reports/market/live_dynamic_v185.json",out);return out
