"""Owner-authorized bounded research-only shadow. Never call the formal admission
gate with fabricated booleans; reuse the already verified numerical components.
Retrospective injury clocks remain nominal, live observations must be timely.
One fixed fixture, no league-wide renewal, no market or formal score promotion.
"""
import argparse,hashlib,json,math
from collections import Counter,defaultdict
from datetime import timedelta
from records import PROJECT,read,require,now,utc,encode
from providers import instant
from v201_injury_and_metadata import blob_sha
from historical_quality import canonical_digest
from v202p0_gap_merge_retry3 import build_nominal_bundle
from v202p0_pretip_execution import capture
from v202p0_forward import validate_prior,team_baselines,rotations,final_forward
from player_impact_v1901 import actual_minutes
from player_participation_v1922 import STATES
C=PROJECT/"config/v202p0_shadow_mainline.json"
ROOT=PROJECT/"reports/quantitative/shadow/0022600064"

def scores(x):
    require(all(k in x and math.isfinite(float(x[k])) for k in ("pace","home_ppp","away_ppp","margin","total")),"nonfinite output")
    require(x["pace"]>0 and x["home_ppp"]>0 and x["away_ppp"]>0 and x["total"]>abs(x["margin"]),"nonphysical output")
    return {**{k:float(v) for k,v in x.items()},"home_points":float((x["total"]+x["margin"])/2),"away_points":float((x["total"]-x["margin"])/2)}

def pool(games,bg,f):
    h=defaultdict(list);latest={}
    for g in sorted(games,key=lambda g:(g["day"],g["id"])):
        for t in (g["home"],g["away"]):
            m=actual_minutes(bg[g["id"],t],g["duration_minutes"])
            h[g["season"],t].append(m)
            for p,v in m.items():
                if v>0:latest[p]=t
    out={}
    for t in (f["home"],f["away"]):
        a=h[f["season"],t][-10:]
        require(len(a)>=5,"rotation history insufficient")
        out[t]=sorted({p for m in a for p,v in m.items() if v>0 and latest.get(p)==t})
        require(len(out[t])>=5,"rotation candidates insufficient")
    return out

def observed_states(capture_data,cut,pools):
    """Original explicit states and team-level Unlinked fallback; unknown stays
    unknown. Roster IDs are actual current identities, not target outcomes.
    Do not invent a prior report or equate absence of report with health."""
    versions=[];raw=capture_data.get("trajectory_versions",[])
    if not raw and capture_data.get("injury"):raw=[capture_data["injury"]]
    for v in raw:
        printed=instant(v["printed_report_time_et"]);at=instant(v["retrieved_at_utc"])
        if cut-timedelta(hours=24)<=printed<=at<=cut:
            versions.append((printed,v))
    versions.sort(key=lambda a:a[0],reverse=True)
    require(len({a[0] for a in versions})==len(versions),"duplicated live report clock")
    versions=versions[:2]
    age=(cut-versions[0][0]).total_seconds()/86400 if versions else 1.
    out={};counts=defaultdict(Counter)
    for t,pids in pools.items():
        roster={p["person_id"] for p in capture_data.get("rosters",{}).get(t,[])}
        def state_at(i):
            if i>=len(versions):return {},"UnknownReport"
            v=versions[i][1]
            # Malformed table rows cannot certify the missing candidates.
            if v.get("unknown_cells"):return {},"UnknownReport"
            rows=[q for q in v["statuses"] if q["team"]==t]
            if not rows:return {},"UnknownReport"
            if any(q["status"]=="NOT YET SUBMITTED" for q in rows):return {},"NotSubmitted"
            linked={};unlinked=False
            for q in rows:
                pid=q.get("person_id");s=q["status"]
                if pid not in roster or s not in STATES[:5] or q.get("count")!=1 or pid in linked:
                    unlinked=True;continue
                linked[pid]=s
            return linked,"Unlinked" if unlinked or not roster else "NotListed"
        current,default=state_at(0);previous,prevdefault=state_at(1)
        for p in pids:
            def value(linked,d):return linked.get(p,"Unlinked" if d=="NotListed" and p not in roster else d)
            s,pr=value(current,default),value(previous,prevdefault)
            out[t,p]=(s,pr,age);counts[t]["current_"+s]+=1;counts[t]["previous_"+pr]+=1
    return out,{t:dict(v) for t,v in counts.items()},len(versions)

def load_fixed():
    c=read(C);require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"frozen research input changed")
    z=build_nominal_bundle();prior=read(PROJECT/c["history_receipt"]);g=z["games"];bg=z["bg"];info=z["report_info"]
    require(prior["status"]=="merged_nominal_rolling_state_restored" and prior["current_games"]==270 and len(g)==6420,"fixed history not restored")
    validate_prior(g,z["fixture"])
    d={"games":canonical_digest(g),"player_groups":canonical_digest(sorted((list(k),v) for k,v in bg.items())),"historical_report_info":canonical_digest(sorted((list(k),v) for k,v in info.items()))}
    require(d==prior["digests"],"fixed semantic data digests changed")
    require(set(bg)=={(x["id"],t) for x in g for t in (x["home"],x["away"])},"complete player coverage")
    p=pool(g,bg,z["fixture"])
    require({t:len(v) for t,v in p.items()}==prior["state"]["T120"]["target_candidate_pool_sizes"],"original candidate pool mismatch")
    return c,z,p,d

def capture_timing(cc,cap,lead,early=False):
    f=cc["fixture"];tip=utc(f["scheduled_tipoff_utc"])
    require(cap.get("fixture")==f and cap.get("sources",{}).get("schedule") and len(cap["sources"]["schedule"])==2,"actual fixture not corroborated pregame")
    require(cap.get("source_capture_finished_utc"),"capture did not finish")
    cut=instant(cap["source_capture_finished_utc"]) if early else utc(next(q["cutoff_utc"] for q in cc["cutoffs"] if q["lead"]==lead))
    require(instant(cap["started_at_utc"])<=instant(cap["source_capture_finished_utc"])<=cut<=utc(now())<tip,"capture or prediction time invalid")
    require(early or (cap.get("lead_minutes")==lead and cap.get("acquisition_by_cutoff") is True and instant(cap["cutoff_utc"])==cut),"registered cutoff missed")
    for k,rec in cap["sources"].items():
        for s in rec if isinstance(rec,list) else [rec]:
            require(instant(s["retrieved_at_utc"])<=cut and len(s["sha256"])==64,"source retrieval after cutoff")
    return cut,tip

def run(lead,early=False):
    c=read(C);cc=read(PROJECT/c["capture_config"])
    f=cc["fixture"];tip=utc(f["scheduled_tipoff_utc"]);require(utc(now())<tip,"target already started by scheduled clock")
    if early:
        # One true early observation; not a fabricated T120/T30 cutoff.
        require(utc(now())<utc(cc["cutoffs"][0]["earliest_capture_utc"]),"early window elapsed")
        cap=capture(cc,None);capture_ref=None
    else:
        path=PROJECT/f"reports/quantitative/v202p0_T{lead}.json"
        cap=read(path);capture_ref=str(path.relative_to(PROJECT))
        receipt=read(path.with_name(path.stem+"_readback.json"))
        require(receipt["source_path"]==capture_ref and hashlib.sha256(path.read_bytes()).hexdigest()==receipt["manifest_sha256"] and instant(receipt["remote_readback_at_utc"])<tip,"source freeze not verified")
    cut,tip=capture_timing(cc,cap,lead,early)
    c,z,pools,d=load_fixed();games=z["games"];fixture=z["fixture"];bg=z["bg"]
    require(fixture["id"]==f["game_id"] and max(g["day"] for g in games if g["season"]==2026)=="2026-11-25","fixed target history")
    require(instant(read(PROJECT/c["history_receipt"])["checked_at_utc"])<=cut,"prior results were not verified before cutoff")
    state,counts,n=observed_states(cap,cut,pools)
    info=dict(z["report_info"])
    for (t,p),v in state.items():info[fixture["id"],t,p,lead]=v
    cfg=read(PROJECT/"config/historical_training.json");ff=read(PROJECT/"config/four_factors_v189.json")
    coefs=read(PROJECT/"reports/quantitative/v202p0_inference_bridge.json")["parity"]["derived_frozen_probability_coefficients"]
    base=team_baselines(games,fixture,z["protocol"],cfg,ff)
    rot=rotations(games,fixture,bg,info,coefs,lead)
    final=final_forward(games,fixture,base,rot,lead)
    require(final["target_game_labels_used"] is False and utc(now())<tip,"target label or late computation")
    base_score=scores(base[fixture["id"]]);shadow_score=scores(final["scores"])
    return {"status":"shadow_forecast_created","forecast_created":True,"fixture":f,"stage":"early_exploratory" if early else f"T{lead}","lead_minutes":None if early else lead,"recipe":final["model"],"early_recipe_is_not_registered_T120":early,"data_cutoff_utc":cut.isoformat().replace("+00:00","Z"),"created_at_utc":now(),"team_only":base_score,"player_adjusted":shadow_score,"delta":{k:shadow_score[k]-base_score[k] for k in ("pace","home_ppp","away_ppp","margin","total")},"target_game_labels_used":False,"historical_games":len(games),"prior_data_digests":d,"history_receipt":c["history_receipt"],"current_game_data_through_et":"2026-11-25","residual_fit_n":final["residual_fit_n"],"candidate_pool_sizes":{t:len(p) for t,p in pools.items()},"observed_report_versions":n,"candidate_states":counts,"current_injury_data_incomplete":not cap.get("trajectory_capture_complete",False),"capture_errors":cap.get("errors",{}),"capture_path":capture_ref,"capture_sources":cap["sources"],"historical_time_evidence":"nominal report clock only; never certified retrospective point-in-time","actual_tip_verified":False,"eligible_for_scoring":False,"shadow_only":True,"independent_trial_enrolled":False,"probability":None,"probability_reason":"No frozen calibrated full-game probability mapping; do not infer probability from margin","score_definition":"regulation-equivalent (48 min), margin home minus away","production":False,"raw_rows_persisted":0,"new_model":False}

def main():
    a=argparse.ArgumentParser();g=a.add_mutually_exclusive_group(required=True);g.add_argument("--early",action="store_true");g.add_argument("--lead",type=int,choices=(120,30));q=a.parse_args()
    stage="early" if q.early else f"T{q.lead}";ROOT.mkdir(parents=True,exist_ok=True);path=ROOT/(stage+".json")
    if path.exists():return
    try:r=run(q.lead or 120,q.early)
    except Exception as e:r={"status":"blocked_no_shadow","reason":str(e)[:600],"forecast_created":False,"stage":stage,"fixture":read(PROJECT/read(C)["capture_config"])["fixture"],"created_at_utc":now(),"eligible_for_scoring":False,"shadow_only":True}
    path.write_bytes(encode(r))
if __name__=="__main__":main()
