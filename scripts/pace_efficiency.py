"""Isolated basketball science research primitives. No external data acquisition or market integration."""
import math,json
from collections import defaultdict,Counter
from datetime import date
from statistics import fmean
from records import PROJECT,read,require,now
from quantitative import fit_ridge,predict_ridge,save

def number(x):
    require(type(x) in (int,float) and math.isfinite(x) and x>=0,"Invalid box value")
    return float(x)

def box(b):
    x={k:number(b[k]) for k in ("pts","fga","fgm","fg3m","fta","ftm","orb","drb","tov")}
    require(x["fg3m"]<=x["fgm"]<=x["fga"] and x["ftm"]<=x["fta"],"Shooting counts inconsistent")
    require(x["pts"]==2*x["fgm"]+x["fg3m"]+x["ftm"],"Points not reconciled")
    p=x["fga"]+.44*x["fta"]-x["orb"]+x["tov"]
    require(p>0 and x["fga"]>0,"Invalid possession denominator")
    return x,p

def target(g):
    h,hp=box(g["home_box"]);a,ap=box(g["away_box"])
    require(g["home"]!=g["away"] and isinstance(g["id"],str) and g["id"],"Fixture identity")
    date.fromisoformat(g["day"])
    length=number(g["duration_minutes"])
    require(length>=48 and (length-48)%5==0,"Regulation/OT length unknown")
    # Both sides use a shared approximate denominator; never claim exact possession counts.
    p=(hp+ap)/2
    require(abs(hp-ap)<=12,"Unreconciled possession estimates")
    pace=p*48/length;eh=h["pts"]/p;ea=a["pts"]/p
    require(60<=pace<=150 and .5<=eh<=2 and .5<=ea<=2,"Implausible game rate")
    def factors(x,opp):
        den=x["fga"]+.44*x["fta"]+x["tov"]
        return {"efg":(x["fgm"]+.5*x["fg3m"])/x["fga"],"tov_rate":x["tov"]/den,
                "orb_rate":x["orb"]/(x["orb"]+opp["drb"]) if x["orb"]+opp["drb"] else None,
                "fta_rate":x["fta"]/x["fga"]}
    return {"id":g["id"],"day":g["day"],"home":g["home"],"away":g["away"],"pace":pace,"home_ppp":eh,"away_ppp":ea,
            "regulation_equivalent_total":pace*(eh+ea),"final_total":h["pts"]+a["pts"],"overtime_minutes":length-48,
            "home_four_factors":factors(h,a),"away_four_factors":factors(a,h)}

def decompose(pred,actual):
    # Symmetric exact product decomposition: splits pace-efficiency interaction equally.
    p,q=pred["pace"],actual["pace"];h,a=pred["home_ppp"],pred["away_ppp"];u,v=actual["home_ppp"],actual["away_ppp"]
    terms={"pace":(p-q)*(h+a+u+v)/2,"home_efficiency":(h-u)*(p+q)/2,"away_efficiency":(a-v)*(p+q)/2}
    total=p*(h+a)-q*(u+v)
    require(abs(sum(terms.values())-total)<1e-8,"Decomposition mismatch")
    return dict(terms,total_error=total,definition="prediction minus observed regulation-equivalent total; descriptive not causal")

def learn(past,home,away,lam,min_team,min_games,window):
    # Independent of fixture result; regularized additive offense and defense terms.
    # Retain recent window by each team's prior appearances, intersection avoids stale mismatch.
    histories=defaultdict(list)
    for g in sorted(past,key=lambda r:(r["day"],r["id"])):
        for t in (g["home"],g["away"]):histories[t].append(g)
    if min(len(histories[home]),len(histories[away]))<min_team:return None
    keep={g["id"] for seq in histories.values() for g in seq[-window:]}
    seq=[g for g in past if g["id"] in keep]
    if len(seq)<min_games:return None
    teams=sorted({g[k] for g in seq for k in ("home","away")})
    if home not in teams or away not in teams:return None
    def pace_x(h,a):return [float(t==h or t==a) for t in teams]
    def eff_x(t,o,ishome):return [float(i==t) for i in teams]+[float(i==o) for i in teams]+[float(ishome)]
    pfit=fit_ridge([{"x":pace_x(g["home"],g["away"]),"y":g["pace"]} for g in seq],"y",lam)
    ef=[]
    for g in seq:
        for side,other in (("home","away"),("away","home")):ef.append({"x":eff_x(g[side],g[other],side=="home"),"y":g[side+"_ppp"]})
    efit=fit_ridge(ef,"y",lam)
    def output(p,h,a):return {"pace":p,"home_ppp":h,"away_ppp":a,"regulation_equivalent_total":p*(h+a)}
    lg=fmean(g["pace"] for g in seq);le=fmean(x["y"] for x in ef)
    def raw(t):
        seq=histories[t][-window:]
        off=fmean(g["home_ppp"] if g["home"]==t else g["away_ppp"] for g in seq)
        conceded=fmean(g["away_ppp"] if g["home"]==t else g["home_ppp"] for g in seq)
        return fmean(g["pace"] for g in seq),off,conceded
    h,a=raw(home),raw(away)
    return {"league_mean":output(lg,le,le),"raw_team_average":output((h[0]+a[0])/2,(h[1]+a[2])/2,(a[1]+h[2])/2),
            "opponent_adjusted_team_effects":output(predict_ridge(pfit,pace_x(home,away)),predict_ridge(efit,eff_x(home,away,True)),predict_ridge(efit,eff_x(away,home,False)))}

def chronological(games,cfg):
    """Pure function for separately authorized inputs. No loader or source approval bypass."""
    targets=[target(g) for g in games]
    require(len({g["id"] for g in targets})==len(targets),"Duplicate fixture")
    grouped=defaultdict(list)
    for g in targets:grouped[g["day"]].append(g)
    past=[];out=[]
    for d,day in sorted(grouped.items()):
        ids=[g[k] for g in day for k in ("home","away")]
        require(len(ids)==len(set(ids)),"Multiple games per team/date")
        for g in day:
            require(all(x["day"]<d for x in past),"Future label leakage")
            p=learn(past,g["home"],g["away"],cfg["ridge_lambda"],cfg["minimum_prior_team_games"],cfg["minimum_fit_games"],cfg["rolling_window_games"])
            if p:
                out.append({"day":d,"id":g["id"],"errors":{k:{"pace":abs(x["pace"]-g["pace"]),"home_ppp":abs(x["home_ppp"]-g["home_ppp"]),"away_ppp":abs(x["away_ppp"]-g["away_ppp"]),"regulation_equivalent_total":abs(x["regulation_equivalent_total"]-g["regulation_equivalent_total"]),"decomposition":decompose(x,g)} for k,x in p.items()}})
        past.extend(day)
    return out

def audit(root=PROJECT):
    cfg=read(root/"config/pace_efficiency_v186.json");hist=read(root/"config/no_key_historical.json");wh=read(root/"reports/warehouse/free_source_engine.json");state=read(root/"SYSTEM_STATE.json")
    out={"version":cfg["version"],"checked_at_utc":now(),"status":"blocked_no_authorized_advanced_history","production_active":False,"historical_training_games":0,"new_payloads_downloaded":0,
         "score_only_pinned_seasons":len(hist["team_assets"]),"advanced_asset_scope_status":wh["summary"],"formal_results_count":state["counts"]["result"],"source_gate":cfg["source_gate"],
         "components":{"box_possession_and_ppp":"implemented_synthetic_unit_tests_only","opponent_adjusted_offense_defense_pace":"implemented_pure_functions_no_real_fit","four_factor_measurement":"implemented_target_diagnostics_not_predictive","player_role_minutes":"protocol_only_scope_pending","tactical_interactions":"protocol_only_scope_pending"},
         "notes":["No real coefficients or improvement claimed.","No current box or closing market variables as predictors.","No new statistical downloads; existing permission gates unchanged.","No execution, market price or funds outputs."]}
    require(cfg["source_gate"]["status"]=="blocked_pending_explicit_scope" and not cfg["source_gate"]["approved_assets"],"Re-review scope before any real research")
    save(root/"reports/quantitative/pace_efficiency_v186.json",out);print(json.dumps(out));return out
if __name__=="__main__":audit()
