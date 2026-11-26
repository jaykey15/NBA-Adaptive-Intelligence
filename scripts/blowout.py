"""Distribution research; new forecasts only, no change to approved prediction rules."""
from statistics import fmean
from math import floor
from records import utc, require
METHOD="blowout-residual-v1"
EVENTS={"home_ge10":(1,10),"home_ge20":(1,20),"away_ge10":(-1,10),"away_ge20":(-1,20)}
QUARTERS=("Q1","Q2","Q3","Q4")
MIN=(60,20,40)

def quantile(xs,p):
    xs=sorted(xs); i=(len(xs)-1)*p; j=floor(i)
    return xs[j]+(xs[min(j+1,len(xs)-1)]-xs[j])*(i-j)

def interval(xs):
    return [quantile(xs,p) for p in (.1,.5,.9)]

def probs(xs):
    return {k:sum(s*x>=t for x in xs)/len(xs) for k,(s,t) in EVENTS.items()}

def final_draws(train,center):
    return [center+r["actual"]-r["center"] for r in train]

def quarter_draws(train,center,q,cumulative):
    i=QUARTERS.index(q)
    return [(sum(r["quarters"][:i+1]) if cumulative else r["quarters"][i])+(center-r["center"])*((i+1)/4 if cumulative else .25)
            for r in train if r["quarters"] is not None]

def split(rows):
    rows=sorted(rows,key=lambda r:(utc(r["tip"]),r["game_id"]))
    days=sorted({r["tip"][:10] for r in rows})
    if len(days)<3:return [],[],[]
    a=days[max(1,min(len(days)-2,int(.6*len(days))))]
    b=days[max(2,min(len(days)-1,int(.8*len(days))))]
    train=[r for r in rows if r["tip"][:10]<a and utc(r["known"])<utc(a+"T00:00:00Z")]
    val=[r for r in rows if a<=r["tip"][:10]<b and utc(r["known"])<utc(b+"T00:00:00Z")]
    test=[r for r in rows if r["tip"][:10]>=b]
    return train,val,test

def tail_scores(train,rows):
    base=probs([r["actual"] for r in train]); out={}
    for k,(s,t) in EVENTS.items():
        ys=[int(s*r["actual"]>=t) for r in rows]
        ps=[probs(final_draws(train,r["center"]))[k] for r in rows]
        out[k]={"n":len(rows),"positives":sum(ys),"brier":fmean((p-y)**2 for p,y in zip(ps,ys)),
                "unconditional_brier":fmean((base[k]-y)**2 for y in ys),
                "mean_probability":fmean(ps),"observed_rate":fmean(ys)}
    return out

def quarter_scores(train,rows):
    out={}
    for q in QUARTERS:
        for cumulative in (False,True):
            i=QUARTERS.index(q); samples=[]
            for r in rows:
                if r["quarters"] is None:continue
                xs=quarter_draws(train,r["center"],q,cumulative)
                if not xs:continue
                lo,mid,hi=interval(xs)
                y=sum(r["quarters"][:i+1]) if cumulative else r["quarters"][i]
                samples.append((lo<=y<=hi,abs(mid-y),hi-lo))
            out[q+("_cumulative" if cumulative else "_single")]={"n":len(samples),
                "coverage_80":fmean(x[0] for x in samples) if samples else None,
                "median_mae":fmean(x[1] for x in samples) if samples else None,
                "mean_width":fmean(x[2] for x in samples) if samples else None}
    return out

def assess(rows):
    train,val,test=split(rows)
    out={"method":METHOD,"sample_games":len(rows),"split_counts":[len(train),len(val),len(test)],
        "minimum_counts":list(MIN),"status":"insufficient_history","tail_status":"insufficient_history",
        "quarter_status":"insufficient_history","active":False}
    if any(len(x)<n for x,n in zip((train,val,test),MIN)):return out,train
    v,t=tail_scores(train,val),tail_scores(train,test)
    out.update(validation=v,test=t)
    ok=all(x["positives"]>=5 and x["n"]-x["positives"]>=5 and x["brier"]<x["unconditional_brier"] for grp in (v,t) for x in grp.values())
    out["tail_status"]="heldout_gate_passed_research_only" if ok else "heldout_gate_not_passed"
    qv,qt=quarter_scores(train,val),quarter_scores(train,test)
    out.update(quarter_validation=qv,quarter_test=qt)
    qok=sum(r["quarters"] is not None for r in train)>=MIN[0] and all(x["n"]>=n and .65<=x["coverage_80"]<=.95 for grp,n in ((qv,MIN[1]),(qt,MIN[2])) for x in grp.values())
    out["quarter_status"]="heldout_gate_passed_research_only" if qok else "heldout_gate_not_passed"
    out["status"]="research_only_evaluated"
    return out,train

def historical_rows(ledger,cutoff,rule):
    cut=utc(cutoff); rows=[]
    for gid,(r,known) in ledger.rows["result"].items():
        tip=utc(r["actual_tipoff_utc"])
        if utc(known)>cut or utc(r["final_at_utc"])>cut:continue
        ps=[(p,s) for p,s in ledger.rows["prediction"].values()
            if p["game_id"]==gid and utc(s)<tip and utc(s)<=cut and p["rule_version"]==rule
            and p.get("research",{}).get("variant","production")=="production"
            and p.get("blowout_analysis",{}).get("distribution",{}).get("method")==METHOD and p["projected_margin"] is not None]
        if not ps:continue
        p,s=min(ps,key=lambda x:utc(x[1]))
        scores=r["period_scores"]
        quarters=[x["home"]-x["away"] for x in scores[:4]] if scores and len(scores)>=4 else None
        rows.append({"game_id":gid,"tip":r["actual_tipoff_utc"],"known":known,"center":p["projected_margin"],
                     "actual":r["final_score"]["home"]-r["final_score"]["away"],"quarters":quarters})
    return rows

def distribution(ledger,p):
    a,train=assess(historical_rows(ledger,p["data_cutoff_utc"],p["rule_version"]))
    center=p["projected_margin"]
    tail=a["tail_status"]=="heldout_gate_passed_research_only" and center is not None
    q=a["quarter_status"]=="heldout_gate_passed_research_only" and center is not None
    return {"method":METHOD,"status":a["status"],"sample_games":a["sample_games"],"tail_status":a["tail_status"],
        "quarter_status":a["quarter_status"],"margin_probabilities":probs(final_draws(train,center)) if tail else {k:None for k in EVENTS},
        "quarter_margin_distributions":{n:{k:interval(quarter_draws(train,center,n,k=="cumulative")) if q else None
                                           for k in ("single","cumulative")} for n in QUARTERS},
        "basis":"home minus away; final includes OT; quarters regulation only; p10/p50/p90; first eligible production freeze; research only"}

def validate_structure(d):
    b=d.get("blowout_analysis")
    if b is None:return
    margin=d["projected_margin"]
    expected=d["home_team"] if margin is not None and margin>0 else d["away_team"] if margin is not None and margin<0 else "even_or_unknown"
    require(b["favorite"]==expected,"Blowout favorite must agree with projected margin")
    refs={s["source_id"] for s in d["source_references"]}
    for row in b["scenarios"].values():
        require(set(row["source_ids"])<=refs,"Unknown blowout evidence")
    for row in b["distribution"]["quarter_margin_distributions"].values():
        for v in row.values():require(v is None or v==sorted(v),"Unordered quantiles")
    x=b["distribution"]["margin_probabilities"]
    if all(v is not None for v in x.values()):
        require(x["home_ge20"]<=x["home_ge10"] and x["away_ge20"]<=x["away_ge10"] and x["home_ge10"]+x["away_ge10"]<=1+1e-9,"Incoherent margin tails")

def gate(ledger,d):
    if not (ledger.root/"config/blowout.json").is_file():return
    require("blowout_analysis" in d,"New forecasts require three-direction blowout analysis")
    validate_structure(d)
    require(d["blowout_analysis"]["distribution"]==distribution(ledger,d),"Distribution must match time-safe validated calculation")

def audit(ledger,cutoff,rule):
    a,_=assess(historical_rows(ledger,cutoff,rule))
    frozen=[(p,s) for p,s in ledger.rows["prediction"].values() if "blowout_analysis" in p and utc(s)<=utc(cutoff)]
    a["frozen_module_versions"]=len(frozen)
    a["numeric_tail_versions"]=sum(all(v is not None for v in p["blowout_analysis"]["distribution"]["margin_probabilities"].values()) for p,s in frozen)
    scores=[]
    for p,s in frozen:
        pair=ledger.rows["result"].get(p["game_id"])
        if not pair:continue
        r,known=pair
        if utc(known)>utc(cutoff) or utc(s)>=utc(r["actual_tipoff_utc"]):continue
        m=r["final_score"]["home"]-r["final_score"]["away"]
        dist=p["blowout_analysis"]["distribution"]; ps=r["period_scores"]
        q=[x["home"]-x["away"] for x in ps[:4]] if ps and len(ps)>=4 else None
        qscore={}
        if q:
            for i,n in enumerate(QUARTERS):
                for k,y in (("single",q[i]),("cumulative",sum(q[:i+1]))):
                    band=dist["quarter_margin_distributions"][n][k]
                    qscore[n+"_"+k]={"actual":y,"interval_hit":band[0]<=y<=band[2] if band else None}
        scores.append({"prediction_id":p["prediction_id"],"actual_home_margin":m,"quarters":qscore,
            "tail_brier":{k:(dist["margin_probabilities"][k]-int(direction*m>=threshold))**2 if dist["margin_probabilities"][k] is not None else None
                          for k,(direction,threshold) in EVENTS.items()}})
    a["formal_scores"]=scores
    return a

if __name__=="__main__":
    import sys
    from records import Ledger,read,encode,now,POLICY
    l=Ledger().load()
    print(encode(distribution(l,read(sys.argv[1])) if len(sys.argv)>1 else audit(l,now(),POLICY["rule_version"])).decode(),end="")
