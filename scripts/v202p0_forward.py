"""Target-free forward implementation of selected V1924 recipe.
The source admission and final freeze are separate gates. No downloads or persistence here.
"""
from collections import defaultdict
from datetime import date
from statistics import fmean
import math
from records import require
from pace_efficiency import target
from pace_efficiency_v187 import EXCEPTIONS,ridge
from dynamic_ppp_v188 import weights,fit
from four_factors_v189 import profiles,feature_block,cols
from elo_ppp_v1892 import orient
from player_parent_replay_v1901 import pair_design,gap_fit
from player_impact_v1901 import actual_minutes,prior_feature,form,rotation_features
from player_value_v191 import reference_minutes,responsibility_shares,dependency
from player_rotation_v190 import allocate
from player_participation_v1922 import STATES,encode
from player_score_v1924 import pair,residual,fit_map,apply,reconstruct
from v202p0_inference_bridge import probability

LEADS=(120,30)
def ordinal(d):return date.fromisoformat(d).toordinal()

def validate_prior(games,fixture):
    require(set(fixture)=={"id","day","season","home","away"},"target must contain fixture identity only")
    require(fixture["home"]!=fixture["away"],"target identity")
    require(len({g["id"] for g in games})==len(games),"duplicate prior games")
    require(all(g["id"]!=fixture["id"] and g["day"]<fixture["day"] for g in games),"target or same/future day labels supplied")

class Strength:
    def __init__(self,cfg):
        self.c=cfg["model"];self.minimum=cfg["minimum_prior_team_games"]
        self.r=defaultdict(lambda:self.c["elo_initial"]);self.history=defaultdict(list);self.last={};self.season=None
    def begin(self,y):
        if self.season is not None and y!=self.season:
            self.r=defaultdict(lambda:self.c["elo_initial"],{t:self.c["elo_initial"]+(v-self.c["elo_initial"])*(1-self.c["season_regression"]) for t,v in self.r.items()})
            self.history=defaultdict(list);self.last={}
        self.season=y
    def feature(self,g):
        h,a=g["home"],g["away"];c=self.c;d=date.fromisoformat(g["day"])
        logit=(self.r[h]-self.r[a]+c["elo_home"])*math.log(10)/400
        mh,ma=self.history[h][-10:],self.history[a][-10:]
        s=min(1,min(len(mh),len(ma))/self.minimum)
        net=(fmean(v[0] for v in mh)-fmean(v[0] for v in ma))/10*s if mh and ma else 0.
        total=(fmean(v[1] for v in mh+ma)-220)/20*s if mh and ma else 0.
        rest=lambda t:min(7,(d-date.fromisoformat(self.last[t])).days-1)
        gap=(rest(h)-rest(a))/3 if h in self.last and a in self.last else 0.
        return [logit,net,total,gap]
    def update(self,gs):
        # Same-day scores are consumed only after every feature is constructed.
        u=[]
        for g in sorted(gs,key=lambda x:x["id"]):
            h,a=g["home"],g["away"];hp,ap=g["home_box"]["pts"],g["away_box"]["pts"]
            z=self.feature(g)[0];p=1/(1+math.exp(-z))
            u.append((h,a,self.c["elo_k"]*(int(hp>ap)-p),hp,ap,g["day"]))
        for h,a,v,hp,ap,d in u:
            self.r[h]+=v;self.r[a]-=v;self.history[h].append((hp-ap,hp+ap));self.history[a].append((ap-hp,hp+ap));self.last[h]=d;self.last[a]=d

def team_baselines(games,fixture,protocol,cfg,ff):
    """Selected split_specialized_points; prior-day rolling pace and specialized PPP.
    Return earlier forecasts for matched residual fit plus the fixture-only forecast.
    """
    import numpy as np
    validate_prior(games,fixture)
    gs=[g for g in games if g["venue_type"]=="home_court" and g["id"] not in EXCEPTIONS]
    teams=sorted({g[k] for g in gs for k in ("home","away")});ix={t:i for i,t in enumerate(teams)};n=len(ix)
    require(n==30 and fixture["home"] in ix and fixture["away"] in ix,"league team universe incomplete")
    variant=next(v for v in ff["variants"] if v["id"]=="interaction_without_efg")
    fc=cols(variant,2*n+1);cent=np.array(ff["centers"]);sc=np.array(ff["scales"])
    hist=defaultdict(list);phist=defaultdict(list);past=[];out={};by=defaultdict(list)
    st=Strength(cfg)
    for g in gs:by[g["day"]].append(g)
    by[fixture["day"]]=[fixture]
    def identity(t,o,h):
        v=np.zeros(2*n+1);v[ix[t]]=1;v[n+ix[o]]=1;v[-1]=h;return v
    def px(g):
        v=np.zeros(n);v[ix[g["home"]]]=v[ix[g["away"]]]=1;return v
    def inputs(g,day):
        sx=st.feature(g);em=[]
        for j,(s,o) in enumerate((("home","away"),("away","home"))):
            off,_=profiles(phist[g[s]],day,cent,60,ff["profile_prior_games"])
            _,allowed=profiles(phist[g[o]],day,cent,60,ff["profile_prior_games"])
            em.append(np.r_[identity(g[s],g[o],j==0),feature_block(off,allowed,cent,sc)][fc])
        oriented=np.asarray([orient(sx,j) for j in (0,1)])
        m,_=pair_design(np.c_[em,oriented[:,[2]]])
        _,d=pair_design(np.c_[em,oriented[:,[0,1,3]]])
        return m[0],d[0]
    for d,group in sorted(by.items()):
        group=sorted(group,key=lambda x:x["id"]);day=ordinal(d);y=group[0]["season"]
        st.begin(y)
        keep={i for h in hist.values() for i in h[-protocol["rolling_window_games"]:]}
        seq=[z for i,z in enumerate(past) if i in keep]
        eligible=[g for g in group if min(len(hist[g["home"]]),len(hist[g["away"]]))>=protocol["minimum_prior_team_games"] and y>=2022]
        fitters=None
        if eligible and len(seq)>=protocol["minimum_fit_games"]:
            require(all(z["day"]<day for z in seq),"team fit leakage")
            pace_co=ridge([z["pace_x"] for z in seq],[z["actual"]["pace"] for z in seq],protocol["ridge_lambda"])
            w=weights(np.array([day-z["day"] for z in seq]),np.array([z["season"] for z in seq]),y,{"half_life_days":60,"season_weight":1})
            mean_co=fit([z["mean_x"] for z in seq],[(z["actual"]["home_ppp"]+z["actual"]["away_ppp"])*z["actual"]["pace"]/200 for z in seq],w,10)
            gap_co=gap_fit(np.array([z["gap_x"] for z in seq]),np.array([(z["actual"]["home_ppp"]-z["actual"]["away_ppp"])*z["actual"]["pace"]/200 for z in seq]),w,10)
            fitters=(pace_co,mean_co,gap_co)
            for g in eligible:
                m,z=inputs(g,day);p=float(pace_co[0]+px(g)@pace_co[1:])
                mean=float(mean_co[0]+m@mean_co[1:])*100/p
                gap=float(z@gap_co)*100/p
                out[g["id"]]=reconstruct(p,mean+gap,mean-gap)
        if d==fixture["day"]:
            require(fixture["id"] in out,"team predictor not ready")
            return out
        for g in group:
            a=target(g);m,z=inputs(g,day);i=len(past)
            past.append({"day":day,"season":y,"actual":a,"mean_x":m,"gap_x":z,"pace_x":px(g)})
            for s,o in (("home","away"),("away","home")):
                hist[g[s]].append(i)
                phist[g[s]].append((day,np.array([a[s+"_four_factors"][k] for k in ff["factors"]]),np.array([a[o+"_four_factors"][k] for k in ff["factors"]])))
        st.update(group)
    raise ValueError("target not reached")

def rotations(games,fixture,bg,report_info,probability_coefs,lead):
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

def final_forward(games,fixture,base,rot,lead):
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
            gid=fixture["id"];x=pair(rot[gid,fixture["home"]],rot[gid,fixture["away"]],label)
            return {"model":"T30_direct_refit" if lead==30 else "T120_struct_refit","scores":apply(base[gid],x,co,"direct" if lead==30 else "struct"),"residual_fit_n":fit_n,"fit_iso_week":list(week_fit),"target_game_labels_used":False}
        for g in group:
            gid=g["id"];h,a=(rot.get((gid,g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            t=target(g);actual=reconstruct(t["pace"],t["home_ppp"],t["away_ppp"])
            seq.append((day,pair(h,a,label),residual(actual,base[gid])))
    raise ValueError("target not reached")

def forward(games,fixture,bg,report_info,coefs,protocol,cfg,ff,lead,admission):
    """Fail closed unless an independently audited input bundle has all required gates."""
    required=("complete_prior_games","player_fields_admitted","prior_result_times_admitted","trajectory_inputs_admitted","source_scope_admitted","fixture_roster_cutoff_verified")
    require(all(admission.get(k) is True for k in required),"admitted source/chronology bundle incomplete")
    validate_prior(games,fixture)
    base=team_baselines(games,fixture,protocol,cfg,ff)
    rot=rotations(games,fixture,bg,report_info,coefs,lead)
    return final_forward(games,fixture,base,rot,lead)
