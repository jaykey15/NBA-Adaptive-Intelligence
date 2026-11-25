"""V1.8.9.2: decompose the score model advantage and jointly predict PPP.
No new source, no production predictions, no market linkage."""
import math
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require
from pace_efficiency import target
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS
from pace_diagnostics_v1871 import score_predictions,score
from dynamic_ppp_v188 import weights,fit,make,pd,score_metrics,metrics
from four_factors_v189 import profiles,feature_block,cols
from historical_training import feature_rows
from quantitative import fit_ridge,predict_ridge
from evaluation import paired_delta
ADV=MODELS[2]
FIELDS=("home_ppp","away_ppp","total","margin")

def orient(s,j):
    return [s[0]*(-1 if j else 1),s[1]*(-1 if j else 1),s[2],s[3]*(-1 if j else 1)]

def split_gap(h,a,gap):
    mid=(h+a)/2
    return mid+gap/2,mid-gap/2

def strength_features(basic,cfg):
    # Exactly reproduce original score features when the original is eligible.
    c=cfg["model"];minimum=cfg["minimum_prior_team_games"]
    rating=defaultdict(lambda:c["elo_initial"]);history=defaultdict(list);last={};by=defaultdict(list);out={};previous=None
    for g in basic:by[g["season"],g["date"]].append(g)
    for (y,d),gs in sorted(by.items()):
        if previous is not None and y!=previous:
            rating=defaultdict(lambda:c["elo_initial"],{t:c["elo_initial"]+(v-c["elo_initial"])*(1-c["season_regression"]) for t,v in rating.items()})
            history=defaultdict(list);last={}
        previous=y;updates=[];day=date.fromisoformat(d)
        for g in sorted(gs,key=lambda x:x["source_id"]):
            h,a=g["home"],g["away"];hp,ap=g["home_score"],g["away_score"]
            logit=(rating[h]-rating[a]+c["elo_home"])*math.log(10)/400
            p=1/(1+math.exp(-logit));mh,ma=history[h][-10:],history[a][-10:]
            strength=min(1,min(len(mh),len(ma))/minimum)
            net=(fmean(v[0] for v in mh)-fmean(v[0] for v in ma))/10*strength if mh and ma else 0.
            tot=(fmean(v[1] for v in mh+ma)-220)/20*strength if mh and ma else 0.
            rest=lambda t:min(7,(day-date.fromisoformat(last[t])).days-1)
            restgap=(rest(h)-rest(a))/3 if h in last and a in last else 0.
            out[g["source_id"]]=[logit,net,tot,restgap]
            updates.append((h,a,c["elo_k"]*(int(hp>ap)-p),hp,ap))
        for h,a,delta,hp,ap in updates:
            rating[h]+=delta;rating[a]-=delta
            history[h].append((hp-ap,hp+ap));history[a].append((ap-hp,hp+ap));last[h]=d;last[a]=d
    return out

def score_features(games,cfg):
    basic=[dict(source_id=g["id"],season=g["season"],date=g["day"],home=g["home"],away=g["away"],
                home_score=g["home_box"]["pts"],away_score=g["away_box"]["pts"])
           for g in games if g["venue_type"]=="home_court" and g["id"] not in EXCEPTIONS]
    s=strength_features(basic,cfg);b=feature_rows(basic,cfg)
    for row in b:
        require(all(abs(a-v)<1e-12 for a,v in zip(s[row["game_id"]],row["x"])),"Original score features not reproduced")
    return s,b,{}

def score_ablation_predictions(b,cfg,experiment):
    tr=[g for g in b if g["season"] in cfg["splits"]["train"]]
    out={g["game_id"]:{} for g in b if g["season"]>=2024}
    for v in experiment["score_ablation"]:
        f=v["features"]
        if f:
            co=fit_ridge([dict(x=[g["x"][i] for i in f],margin=g["margin"]) for g in tr],"margin",cfg["model"]["ridge_lambda"])
            predict=lambda g:predict_ridge(co,[g["x"][i] for i in f])
        else:
            mean=fmean(g["margin"] for g in tr)
            predict=lambda g:mean
        for g in b:
            if g["game_id"] in out:out[g["game_id"]][v["id"]]=float(predict(g))
    return out

def study(games,protocol,cfg,prior,experiment,ffconfig):
    import numpy as np
    require(experiment["production_active"] is False and prior["training"]["selected"]==experiment["baseline"],"Baseline changed")
    variants=experiment["variants"];b,days=replay(games,protocol);require(len(b)==5975 and days==793,"Prior coverage changed")
    base={r["id"]:r for r in b};fixed,_=score_predictions(games,cfg,protocol)
    strength,original,_=score_features(games,cfg)
    score_ablation=score_ablation_predictions(original,cfg,experiment)
    require(len(strength)==6132,"Strength history coverage changed")
    targets=[]
    for g in games:
        if g["venue_type"]!="home_court" or g["id"] in EXCEPTIONS:continue
        t=target(g);t["season"]=g["season"];targets.append(t)
    targets.sort(key=lambda g:(g["day"],g["id"]))
    teams=sorted({g[k] for g in targets for k in ("home","away")});ix={t:i for i,t in enumerate(teams)};n=len(teams)
    def identity(t,o,h):
        a=np.zeros(2*n+1);a[ix[t]]=1;a[n+ix[o]]=1;a[-1]=h;return a
    ff=next(z for z in ffconfig["variants"] if z["id"]==experiment["baseline"])
    fc=cols(ff,2*n+1)
    centers=np.array(ffconfig["centers"]);scales=np.array(ffconfig["scales"])
    ords=np.array([date.fromisoformat(g["day"]).toordinal() for g in targets]);seasons=np.array([g["season"] for g in targets])
    ypace=np.array([g["pace"] for g in targets])
    yppp=np.array([g[s+"_ppp"] for g in targets for s in ("home","away")])
    fs=np.array([[g[s+"_four_factors"][k] for k in ffconfig["factors"]] for g in targets for s in ("home","away")])
    require(np.isfinite(fs).all(),"Invalid factors")
    by=defaultdict(list)
    for i,g in enumerate(targets):by[g["day"]].append(i)
    em=np.zeros((2*len(targets),len(fc)))
    sx=np.array([strength[g["id"]] for g in targets]); oriented=np.array([orient(s,j) for s in sx for j in (0,1)])
    margin_target=yppp[::2]-yppp[1::2]
    points_target=margin_target*ypace/100
    hist=defaultdict(list);phist=defaultdict(list);rows=[]
    v={"half_life_days":60,"season_weight":1}
    for d,indices in sorted(by.items()):
        day=date.fromisoformat(d).toordinal();y=targets[indices[0]]["season"]
        for i in indices:
            g=targets[i]
            for j,(s,o) in enumerate((("home","away"),("away","home"))):
                off,_=profiles(phist[g[s]],day,centers,60,ffconfig["profile_prior_games"])
                _,allowed=profiles(phist[g[o]],day,centers,60,ffconfig["profile_prior_games"])
                em[2*i+j]=np.r_[identity(g[s],g[o],j==0),feature_block(off,allowed,centers,scales)][fc]
        sample=[i for i in indices if targets[i]["id"] in base and y>=2022]
        if sample:
            seq=np.array(sorted({i for h in hist.values() for i in h[-30:]}),dtype=int)
            require(len(seq)>=100 and max(ords[seq])<day,"Future training data or inadequate fit")
            ids=np.column_stack((2*seq,2*seq+1)).ravel()
            w=np.repeat(weights(day-ords[seq],seasons[seq],y,v),2)
            fitters={}
            for z in variants:
                k=z["id"];features=z["features"];mode=z["mode"]
                if mode=="ppp":
                    x=np.c_[em[ids],oriented[ids][:,features]]
                    fitters[k]=fit(x,yppp[ids],w,20)
                else:
                    x=np.c_[em[2*seq]-em[2*seq+1],sx[seq][:,features]]
                    fitters[k]=fit(x,margin_target[seq] if mode=="contrast" else points_target[seq],w[::2],20)
            for i in sample:
                g=targets[i];r=base[g["id"]];a=r["actual"];pace=r["pred"][ADV]["pace"]
                out=dict(id=g["id"],day=d,season=y,ot=r["ot"],actual=make(a["pace"],a["home_ppp"],a["away_ppp"]),pred={})
                current=em[2*i:2*i+2]
                for z in variants:
                    k=z["id"];mode=z["mode"];features=z["features"];co=fitters[k]
                    if mode=="ppp":
                        hp,ap=co[0]+np.c_[current,oriented[2*i:2*i+2][:,features]]@co[1:]
                    else:
                        gap=float(co[0]+np.r_[current[0]-current[1],sx[i,features]]@co[1:])
                        if mode=="points":gap=gap*100/pace
                        b=out["pred"]["baseline"];hp,ap=split_gap(b["home_ppp"],b["away_ppp"],gap)
                    out["pred"][k]=make(pace,float(hp),float(ap))
                out["strength"]=float(sx[i,0])
                if g["id"] in fixed and r["ot"]==0:
                    out["pred"]["score_fixed"]=fixed[g["id"]]
                    out["score_ablation"]=score_ablation[g["id"]]
                    out["pred"]["prior_blend"]={"total":.3*fixed[g["id"]]["total"]+.7*r["pred"][ADV]["regulation_equivalent_total"],"margin":fixed[g["id"]]["margin"]}
                rows.append(out)
        for i in indices:
            g=targets[i]
            for j,s in enumerate(("home","away")):
                hist[g[s]].append(i);phist[g[s]].append((day,fs[2*i+j],fs[2*i+1-j]))
    dev=[r for r in rows if r["season"] in (2022,2023)];val=[r for r in rows if r["season"]==2024];test=[r for r in rows if r["season"]==2025]
    require((len(dev),len(val),len(test))==(2454,1224,1225),"Common cohort changed")
    models=[z["id"] for z in variants]
    def comp(s):return {m:metrics(s,m) for m in models}
    dm,vm,tm=comp(dev),comp(val),comp(test)
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for k in FIELDS:
            require(abs(data["baseline"][k]["mae"]-prior["training"][period][experiment["baseline"]][k]["mae"])<1e-9,"V1.8.9 baseline mismatch")
    def obj(m):
        return .5*(.5*(vm[m]["home_ppp"]["mae"]/vm["baseline"]["home_ppp"]["mae"]+vm[m]["away_ppp"]["mae"]/vm["baseline"]["away_ppp"]["mae"])+vm[m]["margin"]["mae"]/vm["baseline"]["margin"]["mae"])
    ranks=sorted([{"id":m,"joint_objective":obj(m)} for m in models],key=lambda z:z["joint_objective"]);chosen=ranks[0]["id"]
    pair=[r for r in test if "score_fixed" in r["pred"]];vp=[r for r in val if "score_fixed" in r["pred"]]
    require(len(pair)==1098 and len(vp)==1090,"Score cohort changed")
    for r in pair+vp:
        require(abs(r["score_ablation"]["full"]-r["pred"]["score_fixed"]["margin"])<1e-9,"Score fixed prediction mismatch")
    def ablation(seq):
        return {v["id"]:score([r["score_ablation"][v["id"]] for r in seq],[r["actual"]["margin"] for r in seq]) for v in experiment["score_ablation"]}
    abl={v["id"]:paired_delta([(r["day"],abs(r["score_ablation"][v["id"]]-r["actual"]["margin"])-abs(r["score_ablation"]["full"]-r["actual"]["margin"])) for r in pair]) for v in experiment["score_ablation"]}
    subs=defaultdict(list)
    for r in pair:
        m=abs(r["pred"]["score_fixed"]["margin"]);subs["close_lt4" if m<4 else "large_ge10" if m>=10 else "middle"].append(r)
    return {"status":"historical_elo_ppp_complete","baseline_reproduced":True,"score_features_reproduced":len(original),"replay_games":len(base),"candidate_count":len(models),
            "development_n":len(dev),"validation_n":len(val),"historical_test_n":len(test),"selected":chosen,"validation_ranking":ranks,
            "development_metrics":dm,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_baseline":{k:pd(test,chosen,"baseline",k) for k in FIELDS},
            "component_ablation":{m:{k:pd(test,m,"baseline",k) for k in FIELDS} for m in models},
            "score_ablation":{"validation":ablation(vp),"historical_test":ablation(pair),"minus_full":abl},
            "same_non_ot":{"n":len(pair),"metrics":{m:score_metrics(pair,m) for m in dict.fromkeys((*models,"score_fixed","prior_blend"))},
               "selected_minus_score_fixed":{k:pd(pair,chosen,"score_fixed",k) for k in ("total","margin")},
               "selected_minus_prior_blend":{k:pd(pair,chosen,"prior_blend",k) for k in ("total","margin")}},
            "strength_subgroups":{k:{"n":len(s),"metrics":{m:score_metrics(s,m) for m in dict.fromkeys(("baseline",chosen,"score_fixed"))}} for k,s in subs.items()},
            "notes":experiment["notes"]+["Direct points and contrast candidates preserve baseline total exactly, by construction. Their loss/design changes are not evidence of causal mechanisms. Prior score features use only regular season history with original exclusion scope. Fixed first-three-season score ablation and rolling PPP fits differ in fit timing; direct ablation comparisons within family are more diagnostic. No independent prospective test."]}
