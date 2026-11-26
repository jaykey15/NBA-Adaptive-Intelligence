"""Portable forward scorer plus exact closed-season replay parity. No current prediction."""
import json,math
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha

def direct_score(base,total_x,margin_x,total_co,margin_co):
    """Independent inference-only implementation of frozen V1924 direct mode."""
    require(len(total_x)==len(margin_x)==16 and len(total_co)==len(margin_co)==17,"feature or coefficient dimensions changed")
    require(all(math.isfinite(float(x)) for x in [*total_x,*margin_x,*total_co,*margin_co,base["pace"],base["total"],base["margin"]]),"nonfinite inputs")
    pace=float(base["pace"]);require(pace>0,"invalid pace")
    total=float(base["total"])+10*(float(total_co[0])+math.fsum(float(a)*float(b) for a,b in zip(total_x,total_co[1:])))
    margin=float(base["margin"])+10*(float(margin_co[0])+math.fsum(float(a)*float(b) for a,b in zip(margin_x,margin_co[1:])))
    h=(total+margin)/(2*pace);a=(total-margin)/(2*pace)
    require(h>0 and a>0,"invalid implied PPP")
    return {"pace":pace,"home_ppp":h,"away_ppp":a,"total":pace*(h+a),"margin":pace*(h-a)}

def probability(x,co):
    require(len(x)+1==len(co),"probability feature dimensions changed")
    require(all(math.isfinite(float(v)) for v in [*x,*co]),"nonfinite probability input")
    z=float(co[0])+math.fsum(float(a)*float(b) for a,b in zip(x,co[1:]))
    return min(.999,max(.001,1/(1+math.exp(-max(-30,min(30,z))))))

def run():
    cfg=read(PROJECT/"config/v202p0_inference_bridge.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in cfg["pins"].items()),"scope pin changed")
    foundation=read(PROJECT/"config/v20_research_foundation.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in foundation["baseline"]["git_blob_pins"].items()),"frozen baseline changed")
    require(not any(cfg[k] for k in ("production_active","market_linkage","raw_rows_persisted")),"isolation")
    import sdv_system_audit_v193 as runner
    import player_score_replay_v193 as replay
    import player_minutes_v1923 as minutes
    import numpy as np
    from system_screen_v193 import summarize
    from player_participation_v1922 import matrix
    counts=Counter();max_error={k:0. for k in ("pace","home_ppp","away_ppp","total","margin")};coefs={};prob_error=0.
    original_apply=replay.apply;original_logistic=minutes.logistic;original_pred=minutes.pred
    def checked_apply(b,x,co,mode):
        out=original_apply(b,x,co,mode)
        if mode=="direct":
            z=direct_score(b,x["total"],x["margin"],co["total"],co["margin"])
            for k in max_error:max_error[k]=max(max_error[k],abs(z[k]-out[k]))
            require(max(max_error.values())<1e-8,"direct inference parity failure")
            counts["direct_calls"]+=1
        return out
    def capture_logistic(x,y,*args,**kw):
        z=original_logistic(x,y,*args,**kw)
        labels=("history_logistic","T120_trajectory","T30_trajectory")
        require(len(coefs)<3,"unexpected probability fit")
        coefs[labels[len(coefs)]]=z.tolist()
        counts["frozen_probability_fits"]+=1
        return z
    def checked_pred(x,co):
        nonlocal prob_error
        y=original_pred(x,co)
        # Compare vectorized original against portable scalar implementation for each row.
        z=np.array([probability(v,co) for v in x])
        prob_error=max(prob_error,float(np.max(np.abs(z-y))))
        require(prob_error<1e-10,"probability inference parity failure")
        counts["probability_rows"]+=len(x)
        return y
    def screen(common,pool,start,config):
        val=[r for r in common if r["season"]==2024 and r["day"]>=start]
        test=[r for r in common if r["season"]==2025]
        require(len(val)==cfg["expected_validation_n"] and len(test)==cfg["expected_test_n"],"cohort changed")
        m=cfg["frozen_model"];metrics=summarize(test,m)
        require(abs(metrics["margin"]["mae"]-foundation["baseline"]["margin_mae"])<1e-8 and abs(metrics["total"]["mae"]-foundation["baseline"]["total_mae"])<1e-8,"baseline mismatch")
        require(len(coefs)==3 and counts["direct_calls"]>0 and counts["probability_rows"]>0,"parity not exercised")
        return {"status":"frozen_inference_kernel_parity_complete","validation_n":len(val),"historical_test_n":len(test),"historical_test_metrics":metrics,"kernel_max_absolute_error":max_error,"probability_max_absolute_error":prob_error,"parity_counts":dict(counts),"derived_frozen_probability_coefficients":coefs,"new_model_family_screen":False,"current_season_rolling_state_ready":False,"current_season_forecast_created":False}
    replay.apply=checked_apply;minutes.logistic=capture_logistic;minutes.pred=checked_pred;replay.screen=screen
    try:
        with TemporaryDirectory() as tmp:
            runner.REPORT=str(Path(tmp)/"isolated.json")
            r=runner.run(PROJECT)
    finally:
        replay.apply=original_apply;minutes.logistic=original_logistic;minutes.pred=original_pred
    result=r.get("player_audit",{}).get("training")
    return {"version":cfg["version"],"status":r.get("status"),"checked_at_utc":now(),"parity":result,"current_inference_ready":False,"current_forecast_created":False,"production_active":False,"raw_rows_persisted":0,"remaining":["current season team and player history eligibility","current rolling minute/score and team predictor state rebuilt using original recipe","actual T120/T30 input and identity match","independent actual tip verification"]}
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v202p0_inference_bridge.json";require(not p.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:250],"current_inference_ready":False,"current_forecast_created":False}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
