"""One preselected historical fixture, exact forward-versus-original numerical parity.
Rehydrate admitted inputs by hashes; no repeated PDF sample audit or new model selection.
Historical nominal injury clocks are for technical parity only, not certified pretip.
"""
import io,json,copy
from collections import defaultdict
from datetime import date
from records import PROJECT,read,require,now
from historical_quality import canonical_digest
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from sdv_advanced_audit_v1868 import parse_rows
from sdv_venue_archive_v187 import scope,parse_archive
from player_admission_v1901 import parse
from player_quality_v190 import load_asset
from system_audit_admission_v193 import official
from player_participation_v1922 import build_reports,matrix,pred
from player_minutes_v1923 import keyed_examples,CUTOFFS,DELAYS
from player_score_v1924 import make_score_rotation,pair,residual,fit_map,apply,reconstruct
from player_parent_replay_v1901 import replay_parent
from pace_efficiency import target
from v202p0_forward import team_baselines,rotations,final_forward
REPORT=PROJECT/"reports/quantitative/v202p0_forward_parity_retry1.json"
FIXTURE_ID="0022500408"

def rehydrate():
    import pyarrow.parquet as pq
    cfg=read(PROJECT/"config/sdv_advanced_scope_v1868.json")
    prior=read(PROJECT/"reports/quantitative/sdv_advanced_final_v187_reconciled_retry1.json")
    require(prior["status"]=="historical_research_complete" and prior["venue_gate_passed"],"admission receipt")
    games=[]
    for a in cfg["input_assets"]:
        raw=get(a["url"],a["bytes"],sha=a["sha256"])
        games.extend(parse_rows(pq.ParquetFile(io.BytesIO(raw)).read(columns=cfg["allowed_columns"]).to_pylist(),a["season"])[0])
    require(canonical_digest(games)==prior["raw_digest"],"raw digest")
    idx={g["id"]:g for g in games}
    g=idx["0022200323"];side="home" if g["home"]=="IND" else "away"
    require(g[side]=="IND" and g[side+"_box"]["tov"]==15,"known overlay precondition")
    g[side+"_box"]["tov"]=16
    # Restore exact accepted venue labels, no fresh PDF venue audit.
    # The accepted receipt has six explicit neutral overlays, not present in the raw schedule.
    overlays={z["id"]:z for z in prior["venue_label_reconciliation"]["label_overrides"]}
    require(len(overlays)==6 and prior["venue_label_reconciliation"]["passed"],"accepted neutral overlays")
    restored=set()
    for a in scope(PROJECT)["assets"]:
        raw=get(a["url"],a["bytes"],blob=a["git_blob_sha1"])
        season=[g for g in games if g["season"]==a["season"]]
        v,q=parse_archive(json.loads(raw),a["season"],season)
        require(q["status"]=="matched","pinned venue reconstruction")
        for g in season:
            z=v[g["id"]]
            if g["id"] in overlays:
                o=overlays[g["id"]]
                require(z["neutral"] is False and o["original_flag"] is False and o["research_flag"] is True and z["city"]==o["city"],"accepted neutral overlay precondition")
                z["neutral"]=True;restored.add(g["id"])
            if g["home"]!=z["home"]:
                g["home"],g["away"]=g["away"],g["home"]
                g["home_box"],g["away_box"]=g["away_box"],g["home_box"]
            g["venue_type"]="neutral" if z["neutral"] else "home_court"
    require(restored==set(overlays),"neutral overlays restored")
    require(canonical_digest(games)==prior["admission"]["canonical_corrected_games_sha256"],"accepted team digest")
    cfg=copy.deepcopy(read(PROJECT/"config/player_scope_v190.json"))
    policy=read(PROJECT/"config/player_admission_v1901.json")
    for k,v in policy["additional_identity_columns"].items():cfg["columns"][k]+=v
    require(not any(cfg["limits"][k] for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"scope")
    tables={k:{} for k in cfg["columns"]};groups={k:{} for k in tables};names={k:{} for k in tables}
    for a in cfg["assets"]:
        raw,_=load_asset(a,cfg)
        z,g,q,n,_=parse(raw,a["kind"],a["season"],idx)
        require(not q["errors"],"pinned parser regression")
        k=a["kind"];tables[k].update(z);groups[k].update(g);names[k].update(n)
    prev=read(PROJECT/"reports/quantitative/player_admission_v1901.json")["player_audit"]
    require({k:canonical_digest(sorted(v.values(),key=lambda x:x["key"])) for k,v in tables.items()}==prev["canonical_player_digest"],"raw player digest")
    accepted=read(PROJECT/"reports/quantitative/player_final_admit_v1901_retry2.json")["player_audit"]
    require(all(accepted["gate"].values()),"player admission")
    bg=groups["player_boxscores"];logs=tables["player_game_logs"]
    ln=names["player_game_logs"]
    refs=[x for x in accepted["resolved_13"] if x.get("seconds_overlays",0)>0]
    require(len(refs)==3,"known seconds overlays")
    for x in refs:
        y=official(x,idx,bg,names["player_boxscores"],ln,logs)
        require(y["status"]=="match_training_fields_after_evidenced_reconciliation" and y["seconds_overlays"]==1 and all(y[k]==x[k] for k in ("pdf_sha256","second_pdf_sha256")),"known seconds overlay restoration")
    require(canonical_digest(sorted(tables["player_boxscores"].values(),key=lambda x:x["key"]))==accepted["canonical_corrected_box_sha256"],"accepted player digest")
    return games,bg,ln,prior["admission"]["protocol"]

def run():
    import numpy as np
    c=read(PROJECT/"config/v202p0_forward_parity.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"pin changed")
    foundation=read(PROJECT/"config/v20_research_foundation.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in foundation["baseline"]["git_blob_pins"].items()),"baseline pins")
    games,bg,ln,protocol=rehydrate()
    cfg=read(PROJECT/"config/historical_training.json");ff=read(PROJECT/"config/four_factors_v189.json")
    coefs=read(PROJECT/"reports/quantitative/v202p0_inference_bridge.json")["parity"]["derived_frozen_probability_coefficients"]
    gmap={g["id"]:g for g in games};g=gmap[FIXTURE_ID]
    require(g["season"]==2025 and g["day"]=="2025-12-22" and g["venue_type"]=="home_court","fixed fixture")
    fixture={k:g[k] for k in ("id","day","season","home","away")}
    prior=[x for x in games if x["day"]<g["day"]]
    allowed={x["id"] for x in prior}
    prior_bg={k:v for k,v in bg.items() if k[0] in allowed}
    # The original extractor builds pregame info before each target-day update.
    # Use only status/age tuples in the target-free path; labels and target player rows removed.
    pc=read(PROJECT/"config/player_participation_v1922.json")
    idx,sel,versions,_=build_reports(PROJECT,games,pc)
    rows,keys,_=keyed_examples(games,bg,ln,idx,sel,versions)
    rr=[x for x in rows if x[0]>=2024];kk=[k for x,k in zip(rows,keys) if x[0]>=2024]
    probs={k:{} for k in kk};info={}
    for k,v in zip(kk,pred(matrix(rr,120,0,"history_logistic"),np.asarray(coefs["history_logistic"]))):probs[k]["history"]=float(v)
    for lead in CUTOFFS:
        for delay in DELAYS:
            for k,v in zip(kk,pred(matrix(rr,lead,delay,"trajectory"),np.asarray(coefs[f"T{lead}_trajectory"]))):probs[k][lead,delay]=float(v)
        for k,x in zip(kk,rr):
            if k[0] in allowed or k[0]==FIXTURE_ID:info[(*k,lead)]=x[4][lead,0]
    del rows,keys,rr,kk,sel,versions,ln
    oldrot,_=make_score_rotation(games,bg,probs)
    oldrows=replay_parent(games,protocol,cfg,read(PROJECT/"reports/quantitative/elo_ppp_v1892.json"),read(PROJECT/"config/decoupled_score_v1893.json"),ff)
    model=read(PROJECT/"reports/quantitative/decoupled_score_v1893.json")["training"]["selected"]
    require(model=="split_specialized_points","parent selection changed")
    oldbase={r["id"]:reconstruct(r["pace"],r["pred"][model]["home_ppp"],r["pred"][model]["away_ppp"]) for r in oldrows}
    newbase=team_baselines(prior,fixture,protocol,cfg,ff)
    require(set(newbase)=={k for k in oldbase if k in allowed or k==FIXTURE_ID},"team forecast coverage mismatch")
    base_error=max(abs(v[z]-oldbase[k][z]) for k,v in newbase.items() for z in v)
    require(base_error<1e-8,"team baseline numerical mismatch: "+str(base_error))
    results={}
    by=defaultdict(list)
    for r in oldrows:
        if r["day"]<=g["day"]:by[r["day"]].append(r)
    for lead in CUTOFFS:
        label=f"T{lead}";newrot=rotations(prior,fixture,prior_bg,info,coefs,lead)
        exp={k:v for k,v in oldrot.items() if label+"_rate" in v and (k[0] in allowed or k[0]==FIXTURE_ID)}
        require(set(newrot)==set(exp),"rotation coverage mismatch")
        err=max(float(np.max(np.abs(v[z]-exp[k][z]))) for k,v in newrot.items() for z in v)
        require(err<1e-8,"rotation numerical mismatch: "+str(err))
        seq=[];co=None;week_fit=None;expected=None;n=0
        for d,rs in sorted(by.items()):
            dt=date.fromisoformat(d);day=dt.toordinal();week=tuple(dt.isocalendar()[:2])
            prev=[z for z in seq if day-z[0]<=180]
            if len(prev)>=100 and week!=week_fit:
                co=fit_map(prev);week_fit=week;n=len(prev)
            for r in rs:
                k=r["id"];x=gmap[k];h,a=(oldrot.get((k,x[s])) for s in ("home","away"))
                if not h or not a or label+"_rate" not in h or label+"_rate" not in a:continue
                xx=pair(h,a,label)
                if k==FIXTURE_ID:
                    require(co is not None and len(prev)>=100,"reference weekly state")
                    expected=apply(oldbase[k],xx,co,"direct" if lead==30 else "struct")
                    break
            if d==g["day"]:break
            for r in rs:
                k=r["id"];x=gmap[k];h,a=(oldrot.get((k,x[s])) for s in ("home","away"))
                if not h or not a or label+"_rate" not in h or label+"_rate" not in a:continue
                t=target(x);actual=reconstruct(t["pace"],t["home_ppp"],t["away_ppp"])
                seq.append((day,pair(h,a,label),residual(actual,oldbase[k])))
        require(expected is not None,"fixed reference fixture not eligible")
        actual=final_forward(prior,fixture,newbase,newrot,lead)
        delta=max(abs(actual["scores"][k]-v) for k,v in expected.items())
        require(delta<1e-8 and actual["residual_fit_n"]==n and actual["fit_iso_week"]==list(week_fit),"final score/weekly-state mismatch: "+str(delta))
        results[label]={"rotation_max_absolute_error":err,"rotation_team_games_compared":len(newrot),"score_max_absolute_error":delta,"weekly_fit_n":n,"fit_iso_week":list(week_fit)}
    return {"status":"target_free_forward_parity_passed","checked_at_utc":now(),"fixture":fixture,"prior_games":len(prior),"team_base_predictions_compared":len(newbase),"team_base_max_absolute_error":base_error,"cutoffs":results,"target_labels_used_by_forward":False,"historical_nominal_inputs_only":True,"new_model_selection":False,"repeated_historical_quality_audit":False,"current_inference_ready":False,"forecast_created":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:400],"checked_at_utc":now(),"current_inference_ready":False,"forecast_created":False,"production":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
