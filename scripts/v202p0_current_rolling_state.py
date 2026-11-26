"""Restore exact admitted historical inputs and the already corrected current snapshot.
Current injury archive uses original *nominal* clock semantics only.
Compute rolling fit-state receipts before target input; no target player/score prediction.
The original V1924 forward file is unchanged. Prepare-only functions are its exact
chronological loops with an early return before target-game input, not another model.
"""
import io,json
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date,datetime,timedelta
from statistics import fmean
from records import PROJECT,read,require,now,utc
from historical_quality import canonical_digest
from historical_training import team
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get,eastern,namekey,norm,STATUS,ET
from sdv_advanced_audit_v1868 import parse_rows
from sdv_venue_archive_v187 import game_rows,day_of
from v202p0_current_repair import corrected_rows
from player_admission_v1901 import parse
from player_quality_v190 import reconcile
from v202p0_current_overlay import restore,LAST
from v202p0_current_player_adjudication import disputed
from v202p0_forward_parity import rehydrate
from player_participation_v1922 import build_reports,choose
from player_minutes_v1923 import keyed_examples
from pace_efficiency import target
from v202p0_forward import *
REPORT=PROJECT/"reports/quantitative/v202p0_current_rolling_state.json"

def restore_current_snapshot():
    import pyarrow.parquet as pq
    c=read(PROJECT/"config/v202p0_current_overlay.json")
    require(all(blob_sha(PROJECT/k)==v for k,v in c["pins"].items()),"pin changed")
    p=read(PROJECT/"config/v202p0_inference_scope.json")
    require(not any(p[k] for k in ("production_active","training_active","market_linkage","raw_rows_persisted")),"isolation")
    assets={a["kind"]:a for a in p["assets"]}
    def load(k,cols):
        a=assets[k];raw=get(a["url"],a["bytes"],sha=a["sha256"])
        return pq.ParquetFile(io.BytesIO(raw)).read(columns=cols).to_pylist()
    fixed,_=corrected_rows(load("team",read(PROJECT/"config/sdv_advanced_scope_v1868.json")["allowed_columns"]),read(PROJECT/"config/v202p0_current_repairs.json"))
    games,_=parse_rows(fixed,2026);idx={g["id"]:g for g in games};require(len(idx)==261,"snapshot size")
    sc=p["schedule"];schedule={str(g["gameId"]).zfill(10):g for g in game_rows(json.loads(get(sc["url"],sc["bytes"],blob=sc["blob"])))}
    for g in games:
        z=schedule[g["id"]];require((team(z["homeTeam"]["teamTricode"]),team(z["awayTeam"]["teamTricode"]),day_of(z["gameDateEst"]))==(g["home"],g["away"],g["day"]),"schedule")
        g["venue_type"]="neutral" if z["isNeutral"] else "home_court"
    pc=read(PROJECT/"config/player_scope_v190.json");ic=read(PROJECT/"config/player_admission_v1901.json")["additional_identity_columns"]
    rows={};gr={};nm={}
    for k in ("player_game_logs","player_boxscores"):
        rows[k],gr[k],q,nm[k],_=parse(load(k,pc["columns"][k]+ic[k]),k,2026,idx)
        require(not q["errors"],"snapshot parse")
    logs=rows["player_game_logs"];boxes=rows["player_boxscores"];bg=gr["player_boxscores"]
    cases=disputed(idx,logs,boxes,bg)
    require(0<len(cases)<=c["max_disputed_games"],"disputed fixture cap: "+str(len(cases)))
    receipt=read(PROJECT/"reports/quantitative/v202p0_current_player_adjudication_retry2.json")
    require(receipt["official_adjudicated_games"]==30 and receipt["unresolved_games"]==1 and set(cases)=={x["game_id"] for x in receipt["items"]},"fixed affected set")
    byid={x["game_id"]:x for x in receipt["items"]}
    require(byid[LAST]["status"]=="unresolved","last-game precondition")
    raw_team_digest=canonical_digest(games);raw_player_digest=canonical_digest(sorted(boxes.values(),key=lambda x:x["key"]))
    # Last unresolved game first; replay 30 exact already verified evidence receipts,
    # not a new historical audit or re-selection of data sources.
    first=restore(idx[LAST],byid[LAST],logs,boxes,bg,nm["player_boxscores"],nm["player_game_logs"])
    def work(gid):return restore(idx[gid],byid[gid],logs,boxes,bg,nm["player_boxscores"],nm["player_game_logs"])
    with ThreadPoolExecutor(max_workers=2) as pool:others=list(pool.map(work,sorted(set(cases)-{LAST})))
    results=[first]+others
    old_applied=sum(x.get("applied_player_overlays",0) for x in others)
    ok=sum(x["status"]=="applied_evidence_overlay" for x in results)
    r=reconcile(idx,gr["player_game_logs"],bg)
    remaining=disputed(idx,logs,boxes,bg)
    # A corrected official count can differ from the secondary extract.
    # Every residual model discrepancy must belong to a successfully evidenced game;
    # the official exact seconds, not rounded log minutes, remain authoritative.
    verified={x["game_id"] for x in results if x["status"]=="applied_evidence_overlay"}
    unexplained=sorted(set(remaining)-verified)
    all_team_sums=not any(k.startswith("box_team_") or k in ("box_player_tov_gt_team","missing_team","active_player_id_set_diff") for k in r["mismatches"])
    valid=0;errors=[]
    for g in games:
        try:target(g);valid+=1
        except Exception as e:errors.append({"id":g["id"],"reason":str(e)})
    gate=ok==31 and old_applied==91 and not unexplained and all_team_sums and valid==261
    report={"status":"corrected_fixed_snapshot_ready" if gate else "fixed_snapshot_overlay_blocked","checked_at_utc":now(),"last_fixture":first,"prior_30_receipts_applied":sum(x["status"]=="applied_evidence_overlay" for x in others),"prior_player_overlays_applied":old_applied,"total_player_overlays_applied":sum(x.get("applied_player_overlays",0) for x in results),"total_team_fields_applied":sum(x.get("applied_team_fields",0) for x in results),"games":len(games),"valid_estimator_games":valid,"estimator_errors":errors,"player_rows":len(boxes),"active_player_rows":sum(x["active"] for x in boxes.values()),"post_overlay_reconciliation":r,"residual_disputed_games":len(remaining),"unexplained_model_disputed_games":unexplained,"all_corrected_box_team_sums_pass":all_team_sums,"raw_team_digest":raw_team_digest,"raw_player_digest":raw_player_digest,"corrected_team_digest":canonical_digest(games),"corrected_player_digest":canonical_digest(sorted(boxes.values(),key=lambda x:x["key"])),"all_31_applied":ok==31,"snapshot_statistical_gate":gate,"items":[{k:v for k,v in x.items() if k!="pdf_diagnostics"} for x in others],"full_target_cutoff_history_complete":False,"current_inference_ready":False,"forecast_created":False,"training":False,"production":False,"raw_rows_persisted":0}
    previous_report=read(PROJECT/"reports/quantitative/v202p0_current_overlay.json")
    require(gate and previous_report["snapshot_statistical_gate"] and all(report[k]==previous_report[k] for k in ("corrected_team_digest","corrected_player_digest","raw_team_digest","raw_player_digest")),"accepted current snapshot reconstruction changed")
    return games,bg,nm["player_game_logs"],schedule,report

def current_reports(games,schedule,asset):
    import pyarrow.parquet as pq
    require(asset["url"]=="https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_injury_report/injury_report_2027.parquet","exact injury URL scope")
    raw=get(asset["url"],asset["bytes"],sha=asset["sha256"]);acquired=now()
    pf=pq.ParquetFile(io.BytesIO(raw));cols0=read(PROJECT/"config/player_availability_scope_v1921.json")["columns"]
    require(0<pf.metadata.num_rows<=600000 and set(cols0)<=set(pf.schema_arrow.names),"archive schema/row cap")
    idx={};versions=defaultdict(dict);selected={};need=defaultdict(set);counts=Counter()
    for g in games:
        x=schedule[g["id"]];h=x["homeTeam"];a=x["awayTeam"]
        require(x["gameStatus"] in (3,"3"),"not final in pinned schedule")
        tip=utc(x["gameDateTimeUTC"]);require(tip.astimezone(ET).date().isoformat()==g["day"],"fixture time mismatch")
        idx[g["id"]]={**{k:g[k] for k in ("day","season","home","away")},"tip":tip,"team_ids":{int(h["teamId"]):g["home"],int(a["teamId"]):g["away"]}}
    clocks=sorted({eastern(r["report_datetime"]) for b in pf.iter_batches(columns=["report_datetime"],batch_size=20000) for r in b.to_pylist()})
    require(all(t<=utc(acquired) for t in clocks),"archive contains future report clocks")
    # Only use historical games in snapshot; never pass target game outcome or reports.
    for gid,g in idx.items():
        for c in (120,30):
            for d in (0,15,30,60):
                z=choose(clocks,g["tip"],c,d);selected[gid,c,d]=z;need[gid].update(t for t in z if t is not None)
    for b in pf.iter_batches(columns=cols0,batch_size=20000):
        for row in b.to_pylist():
            gid=str(row["game_id"] or "").zfill(10)
            if gid not in need:continue
            ts=eastern(row["report_datetime"])
            if ts not in need[gid]:continue
            g=idx[gid];require(int(row["season"])==2027 and str(row["game_date"])[:10]==g["day"],"Date/season")
            require(team(row["away_team_abbr"])==g["away"] and team(row["home_team_abbr"])==g["home"],"Matchup")
            t=g["team_ids"][int(row["team_id"])];n=namekey(row["report_player_name"] or "");s=row["current_status"]
            if not n and str(row["reason"]).strip().upper()=="NOT YET SUBMITTED":s="NotSubmitted"
            else:require(n and s in STATUS,"Invalid status")
            p=row["person_id"];p=int(p) if p is not None else None
            q=versions[gid,ts].setdefault(t,{})
            require(n not in q,"Duplicate report row");q[n]=(s,p);counts["selected_version_rows"]+=1
    cover={}
    for c in (120,30):
        cc=Counter()
        for gid,g in idx.items():
            latest,previous=selected[gid,c,0]
            cc["games"]+=1
            if latest is not None:cc["latest_clock_present"]+=1
            if previous is not None:cc["previous_clock_present"]+=1
            for label,z in (("latest",latest),("previous",previous)):
                if z is not None and (gid,z) in versions:
                    cc[label+"_game_present"]+=1
                    if set(versions[gid,z])=={g["home"],g["away"]}:cc[label+"_both_teams"]+=1
        cover[f"T{c}"]=dict(cc)
    return idx,selected,versions,{"asset_sha256":asset["sha256"],"retrieved_at_utc":acquired,"source_rows":pf.metadata.num_rows,"league_report_clocks":len(clocks),"selected_version_rows":counts["selected_version_rows"],"coverage":cover,"nominal_printed_times_only":True,"historical_actual_publication_verified":False,"historical_actual_acquisition_verified":False}

def prepare_rotations(games,fixture,bg,report_info,probability_coefs,lead):
    """Original current/previous status encoding and ratio allocation, no oracle branches.
    report_info is separately admitted map (game_id,team,person_id,lead)->(state,previous,age).
    """
    import numpy as np
    validate_prior(games,fixture);require(lead in LEADS,"lead")
    by=defaultdict(list);th=defaultdict(list);tc=defaultdict(list);ph=defaultdict(list);latest={};last={};samples=[];out={}
    for g in games:by[g["day"]].append(g)
    by[fixture["day"]]=[fixture]
    for d,group in sorted(by.items()):
        day=ordinal(d);train=[z for z in samples if day-z[0]<=180]
        co=fit([z[1] for z in train],[z[2]/30 for z in train],np.ones(len(train)),10) if len(train)>=200 else None
        # Stop before any target-day trajectory or feature computation.
        if d==fixture["day"]:
            require(co is not None and len(train)>=200,"minute state insufficient")
            pools={}
            for t in (fixture["home"],fixture["away"]):
                h=th[fixture["season"],t][-10:]
                pools[t]=sorted({p for _,mm in h for p,m in mm.items() if m>0 and latest.get(p)==t}) if len(h)>=5 else []
                require(len(pools[t])>=5,"target pool not ready")
            return out,{"minute_fit_n":len(train),"minute_coefficient_digest":canonical_digest(list(map(float,co))),"target_candidate_pool_sizes":{t:len(v) for t,v in pools.items()}}
        pending=[]
        for g in group:
            y=g["season"];gid=g["id"]
            for t in (g["home"],g["away"]):
                h=th[y,t][-10:]
                pool=sorted({p for _,mm in h for p,m in mm.items() if m>0 and latest.get(p)==t}) if len(h)>=5 else []
                if len(pool)>=5:
                    X={p:prior_feature(p,t,h,ph,day) for p in pool}
                    if co is not None and y>=2024:
                        raw={p:max(0.,30*(co[0]+np.dot(co[1:],x))) for p,x in X.items()}
                        ref=reference_minutes(h);shares=responsibility_shares(tc[y,t][-10:])
                        forms={p:form(p,ph,day) for p in set(pool)|set(ref)}
                        base={}
                        for p in pool:
                            mins=[mm.get(p,0.) for _,mm in h];n=len(h)
                            require(last[p]<day,"participant history leakage")
                            base[p]=[(sum(m>0 for m in mins)+1)/(n+2),float(mins[-1]>0),fmean(mins)/30,min(30,day-last[p])/30,n/10,len(pool)/20]
                        hist={p:probability(base[p],probability_coefs["history_logistic"]) for p in pool}
                        feat={}
                        # At T120 the target T30 report does not yet exist; evaluate only the requested lead.
                        for c in (lead,):
                            w={}
                            for p in pool:
                                key=(gid,t,p,c)
                                require(key in report_info,"missing admitted trajectory: "+str(key))
                                s,previous,age=report_info[key]
                                require(s in STATES and previous in STATES and 0<=age<=1,"invalid trajectory")
                                z=base[p]+encode(s)+encode(previous)+[age,float(s!=previous)]
                                pr=probability(z,probability_coefs[f"T{c}_trajectory"])
                                w[p]=raw[p]*pr/max(.05,hist[p])
                            w=allocate(w);label=f"T{c}"
                            feat[label+"_rate"]=rotation_features(w,forms,h[-1][1])
                            feat[label+"_dep"]=dependency(w,ref,shares,forms)
                        out[gid,t]=feat
                    if d!=fixture["day"]:
                        actual=actual_minutes(bg[gid,t],g["duration_minutes"])
                        pending.extend((day,x,actual.get(p,0.)) for p,x in X.items())
        if d==fixture["day"]:
            require(all((fixture["id"],t) in out for t in (fixture["home"],fixture["away"])),"target rotation not ready")
            return out
        samples.extend(pending)
        for g in group:
            y=g["season"];gid=g["id"]
            for t in (g["home"],g["away"]):
                q=bg[gid,t];am=actual_minutes(q,g["duration_minutes"]);th[y,t].append((day,am))
                tc[y,t].append((day,{row["key"][2]:(row["counts"][1],row["counts"][8]) for row in q if row["active"]}))
                for row in q:
                    p=row["key"][2];m=row["seconds"]/60
                    if row["active"] and m>0:
                        latest[p]=t;last[p]=day;c=row["counts"];ph[p].append((day,m,np.array([c[i] for i in (13,1,5,8,7,11,9,10)])))
    raise ValueError("target not reached")

def prepare_residual_state(games,fixture,base,rot,lead):
    """Exact first-fit-per-ISO-week matched refit over strictly prior 180 days."""
    validate_prior(games,fixture);require(lead in LEADS,"lead")
    by=defaultdict(list)
    for g in games:
        if g["id"] in base:by[g["day"]].append(g)
    by[fixture["day"]]=[fixture];seq=[];co=None;week_fit=None;fit_n=0
    label=f"T{lead}"
    for d,group in sorted(by.items()):
        day=ordinal(d);week=tuple(date.fromisoformat(d).isocalendar()[:2]);train=[z for z in seq if day-z[0]<=180]
        if len(train)>=100 and week!=week_fit:
            require(max(z[0] for z in train)<day,"score residual leakage")
            co=fit_map(train);week_fit=week;fit_n=len(train)
        if d==fixture["day"]:
            require(len(train)>=100 and co is not None,"weekly matched residual fit not ready")
            return {"model":"T30_direct_refit" if lead==30 else "T120_struct_refit","residual_fit_n":fit_n,"eligible_residual_rows_last180":len(train),"fit_iso_week":list(week_fit),"residual_coefficients_digest":canonical_digest({k:list(map(float,v)) for k,v in co.items()}),"target_game_labels_used":False}
        for g in group:
            gid=g["id"];h,a=(rot.get((gid,g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            t=target(g);actual=reconstruct(t["pace"],t["home_ppp"],t["away_ppp"])
            seq.append((day,pair(h,a,label),residual(actual,base[gid])))
    raise ValueError("target not reached")


def run():
    c=read(PROJECT/"config/v202p0_current_rolling_state.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"pin changed")
    require(c["scope"]=="fixed_snapshot_nominal_trajectory_state_diagnostic_only" and not any(c[k] for k in ("training_new_model","production","raw_rows_persisted","prospective_admission")),"scope")
    orig,bg,ln,protocol=rehydrate()
    pc=read(PROJECT/"config/player_participation_v1922.json")
    old_idx,old_sel,old_ver,_=build_reports(PROJECT,orig,pc)
    current,cbg,cln,sched,receipt=restore_current_snapshot()
    idx,sel,ver,availability=current_reports(current,sched,c["injury_asset"])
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
                s,p,age=x[4][lead,0]
                state_counts[str(lead)]["current_"+s]+=1;state_counts[str(lead)]["previous_"+p]+=1
    del rows,keys,old_idx,old_sel,old_ver,ln
    cfg=read(PROJECT/"config/historical_training.json");ff=read(PROJECT/"config/four_factors_v189.json")
    coefs=read(PROJECT/"reports/quantitative/v202p0_inference_bridge.json")["parity"]["derived_frozen_probability_coefficients"]
    # Team baseline internally constructs target identity features only, no target labels.
    # Do not publish target scores from a stale, diagnostic snapshot.
    base=team_baselines(games,fixture,protocol,cfg,ff)
    result={}
    for lead in LEADS:
        rot,minute=prepare_rotations(games,fixture,bg,info,coefs,lead)
        final=prepare_residual_state(games,fixture,base,rot,lead)
        result[f"T{lead}"]={**minute,**final,"prior_rotation_team_games":len(rot),"target_rotation_or_score_computed":False}
    return {"status":"nominal_snapshot_rolling_state_restored","checked_at_utc":now(),"historical_games":len(orig),"current_snapshot_games":len(current),"latest_current_game_day":max(g["day"] for g in current),"snapshot_team_digest":receipt["corrected_team_digest"],"snapshot_player_digest":receipt["corrected_player_digest"],"current_injury_archive":availability,"current_candidate_state_counts":{k:dict(v) for k,v in state_counts.items()},"team_baseline_history_count":len(base)-1,"state":result,"nominal_snapshot_only":True,"full_target_cutoff_history_complete":False,"source_actual_historical_availability_verified":False,"current_inference_ready":False,"forecast_created":False,"production":False,"new_model":False,"raw_rows_persisted":0}

if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:400],"checked_at_utc":now(),"current_inference_ready":False,"forecast_created":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
