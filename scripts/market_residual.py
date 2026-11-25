"""Static research on market residual probability and hypothetical allocation.
Only aggregate reports. No real transactions, no live decision or stake output.
"""
import hashlib,math,json
from collections import Counter,defaultdict
from statistics import fmean,NormalDist
from random import Random
from records import PROJECT,read,encode,require,now
from quantitative import save,predict_ridge
from historical_training import feature_rows,fit_ridge
from no_key_historical import load_asset
from market_benchmark import download,historical_parse,report_pair
from evaluation import loss,paired_delta

def logit(p):
    require(0<p<1,"Invalid probability")
    return math.log(p/(1-p))
def logistic(x):
    return 1/(1+math.exp(-max(-35,min(35,x))))
def inputs(row,kind):
    m=logit(row["open"]["p"])
    if kind=="calibration":return [1.,m]
    return [1.,m,logit(row["math"]["p"])-m,*row["features"][1:]]
def predict(row,b,kind):
    return logistic(logit(row["open"]["p"])+sum(a*x for a,x in zip(b,inputs(row,kind))))
def solve(a,b):
    a=[list(row)+[v] for row,v in zip(a,b)];n=len(a)
    for i in range(n):
        k=max(range(i,n),key=lambda j:abs(a[j][i]));a[i],a[k]=a[k],a[i]
        require(abs(a[i][i])>1e-10,"Singular Hessian")
        d=a[i][i];a[i]=[v/d for v in a[i]]
        for j in range(n):
            if i!=j:
                d=a[j][i];a[j]=[v-d*w for v,w in zip(a[j],a[i])]
    return [row[-1] for row in a]
def fit(rows,kind,lam,max_iter=200):
    require(rows and len({r["y"] for r in rows})==2 and lam>0,"Invalid fit")
    xs=[inputs(r,kind) for r in rows];b=[0.]*len(xs[0]);n=len(b)
    def objective(b):
        return sum(loss(predict(r,b,kind),r["y"]) for r in rows)+lam/2*sum(x*x for x in b[1:])
    for _ in range(max_iter):
        ps=[predict(r,b,kind) for r in rows]
        g=[sum(x[i]*(p-r["y"]) for x,p,r in zip(xs,ps,rows))+(lam*b[i] if i else 0) for i in range(n)]
        if max(map(abs,g))<1e-6:return b
        H=[[sum(x[i]*x[j]*p*(1-p) for x,p in zip(xs,ps))+(lam if i==j and i else 0) for j in range(n)] for i in range(n)]
        step=solve(H,g);old=objective(b)
        for k in range(24):
            cand=[v-d*2**(-k) for v,d in zip(b,step)]
            if objective(cand)<old:b=cand;break
        else:
            if max(map(abs,g))<1e-4:return b
            raise ValueError("No convergent descent")
    raise ValueError("Fit did not converge")

def calibration(rows,key):
    bins=[]
    for i in range(10):
        pp=[r for r in rows if min(9,int(r[key]["p"]*10))==i]
        bins.append({"lo":i/10,"hi":(i+1)/10,"n":len(pp),"predicted":fmean(r[key]["p"] for r in pp) if pp else None,"actual":fmean(r["y"] for r in pp) if pp else None})
    return {"bins":bins,"ece":sum(b["n"]*abs(b["predicted"]-b["actual"]) for b in bins if b["n"])/len(rows)}
def allocate(weights,budget,cap):
    require(weights and all(math.isfinite(w) and w>0 for w in weights) and 0<=budget<=len(weights)*cap and cap>0,"Bad allocation")
    a=[0.]*len(weights);active=set(range(len(weights)));remaining=budget
    while active and remaining>1e-10:
        den=sum(weights[i] for i in active)
        over=[i for i in active if remaining*weights[i]/den>cap+1e-12]
        if not over:
            for i in active:a[i]=remaining*weights[i]/den
            break
        for i in over:a[i]=cap;remaining-=cap;active.remove(i)
    require(abs(sum(a)-budget)<1e-8 and all(0<=x<=cap+1e-8 for x in a),"Allocation not reconciled")
    return a

def paper_plan(predictions,policy,cfg):
    # Inputs only probabilities; labels not accepted by this function. No per-game actions persisted.
    side=[];weights=[]
    for p,m in predictions:
        z=m if policy=="market_flat" else p
        home=z>=.5;side.append(home)
        confidence=abs(p-.5)*2
        discrepancy=max(0,(p-m) if home else (m-p))
        signal=confidence if policy=="residual_confidence_weighted" else discrepancy if policy=="residual_disagreement_weighted" else 0.
        weights.append(cfg["weight_floor"]+cfg["weight_multiplier"]*signal)
    budget=min(cfg["daily_exposure_cap_units"],len(predictions)*cfg["per_game_cap_units"],float(len(predictions)))
    return side,allocate(weights,budget,cfg["per_game_cap_units"])

def paper_run(rows,policy,discount,cfg):
    by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    balance=peak=cfg["initial_virtual_units"];maxdd=0.;daypnl=[];wins=[];losses=[];exposure=0.;hit=0;maxloss_run=0;run=0
    for d,rs in sorted(by.items()):
        sides,alloc=paper_plan([(r["residual"]["p"],r["open"]["p"]) for r in rs],policy,cfg)
        pnl=0.
        for r,home,s in zip(rs,sides,alloc):
            q=r["open"]["p"] if home else 1-r["open"]["p"]
            won=int(home==bool(r["y"]));hit+=won;exposure+=s
            (wins if won else losses).append(s)
            pnl+=s*((1-discount)/q*won-1)
        require(pnl>=-cfg["daily_exposure_cap_units"]-1e-8,"Daily exposure exceeded")
        balance+=pnl;peak=max(peak,balance);maxdd=max(maxdd,peak-balance);daypnl.append((d,pnl))
        run=run+1 if pnl<0 else 0;maxloss_run=max(run,maxloss_run)
    rng=Random(cfg["seed"]);v=[x for _,x in daypnl];samples=[sum(rng.choices(v,k=len(v))) for _ in range(cfg["bootstrap_replicates"])]
    samples.sort();n=len(samples);initial=cfg["initial_virtual_units"]
    return {"games":len(rows),"days":len(v),"total_exposure_units":exposure,"final_units":balance,"net_virtual_units":balance-initial,
            "max_daily_close_drawdown_units":maxdd,"max_consecutive_loss_days":maxloss_run,"correct":hit,
            "mean_exposure_correct":fmean(wins) if wins else None,"mean_exposure_incorrect":fmean(losses) if losses else None,
            "bootstrap_terminal_loss_fraction":sum(x<0 for x in samples)/n,"bootstrap_terminal_net_interval":[samples[int(.025*n)],samples[min(n-1,int(.975*n))]],
            "bootstrap_note":"Empirical day resampling conditional on historical sample; not a forecast of future profit."},daypnl

def run(root=PROJECT):
    cfg=read(root/"config/market_residual.json");market=read(root/"config/market_benchmark.json")["static"];proto=read(root/"config/historical_training.json");sd=read(root/"config/no_key_historical.json")
    out={"version":cfg["version"],"mode":cfg["mode"],"created_at_utc":now(),"status":"blocked","production_active":False,"raw_rows_persisted":0,
         "source_scope":cfg["source_scope"],"notes":["Historical opening label only, exact effective time unavailable; no fixed-cutoff or executable-price claim.","Both seasons inspected previously; evaluation is temporal exploratory, not fresh untouched independent evidence.","No live use, no capital guarantee. Synthetic payouts from consensus probabilities and arbitrary discounts are not actual odds or returns."]}
    digest=hashlib.sha256(encode({"cfg":cfg,"market":market,"proto":proto,"sd":sd,"code":{k:hashlib.sha256((root/"scripts"/k).read_bytes()).hexdigest() for k in ("market_residual.py","market_benchmark.py","historical_training.py","no_key_historical.py","quantitative.py","evaluation.py")}})).hexdigest()
    out["protocol_sha256"]=digest;path=root/"reports/market/residual_v184.json"
    if path.exists():
        prev=read(path)
        if prev.get("protocol_sha256")==digest and prev.get("status")=="exploratory_complete":return prev
    try:
        require(cfg["mode"]=="static_exploratory_paper_research_only" and cfg["production_active"] is False and market["status"]=="bounded_derived_consensus_research_only","Scope gate")
        prior=read(root/"reports/market/historical.json");require(prior["status"]=="retrospective_comparison_complete","Missing audited historical benchmark")
        games=[]
        for a in sd["team_assets"]:
            g,v=load_asset(a,sd["limits"],proto);require(v["complete"],"Incomplete score season");games+=g
        rows=feature_rows(games,proto);by_id={g["source_id"]:g for g in games}
        training=[r for r in rows if r["season"] in proto["splits"]["train"]]
        co=fit_ridge(training,"margin",proto["model"]["ridge_lambda"])
        require(co==read(root/"reports/historical/no_key_static.json")["training"]["coefficients"]["margin"],"Math coefficient mismatch")
        paired={};out["coverage"]={}
        for a in market["assets"]:
            raw,url=download(a,market);y=str(a["season"]);sha=hashlib.sha256(raw).hexdigest()
            require(sha==cfg["market_hashes"][y]==prior["seasons"][y]["sha256"],"Pinned market digest mismatch")
            m,_=historical_parse(raw,a,market["max_rows"]);part=[];miss=Counter()
            for r in rows:
                if r["season"]!=a["season"]:continue
                g=by_id[r["game_id"]];x=m.get((g["date"],g["home"],g["away"]))
                if x is None:miss["unmatched"]+=1;continue
                require((x["hp"],x["ap"])==(g["home_score"],g["away_score"]),"Score conflict")
                p=NormalDist().cdf(predict_ridge(co,r["x"])/proto["model"]["probability_sd"])
                # Only opening inputs used; closing never used for training or exposure.
                part.append({"day":r["date"],"y":r["home_win"],"margin":r["margin"],"total":r["total"],"features":r["x"],"math":{"p":p},"open":{"p":x["open"]["p"]},"close":{"p":x["close"]["p"]}})
            require(len(part)==prior["seasons"][y]["matched"],"Paired sample changed")
            paired[a["season"]]=part;out["coverage"][y]={"matched":len(part),"missing":dict(miss),"sha256":sha}
        tr=paired[cfg["fit_season"]];te=paired[cfg["evaluation_season"]]
        require(len(tr)>=cfg["minimum_train"] and len(te)>=cfg["minimum_evaluation"] and max(r["day"] for r in tr)<min(r["day"] for r in te),"Insufficient chronology")
        c=cfg["model"];coefs={k:fit(tr,k,c["ridge_lambda"],c["max_iter"]) for k in ("calibration","residual")}
        for row in te:
            for k,b in coefs.items():row[k]={"p":predict(row,b,k)}
        out["model"]={"fit_n":len(tr),"evaluation_n":len(te),"coefficients":coefs,"comparisons":{k:report_pair(te,"residual",k) for k in ("open","calibration","math","close")},
                      "calibration":{k:calibration(te,k) for k in ("open","calibration","residual","math")}}
        out["paper"]={"status":"hypothetical_only","config":cfg["paper"],"scenarios":{}}
        for discount in cfg["paper"]["synthetic_payout_discount"]:
            runs={};daily={}
            for policy in cfg["paper"]["protocols"]:
                runs[policy],daily[policy]=paper_run(te,policy,discount,cfg["paper"])
            base=dict(daily["residual_flat"])
            diff={k:paired_delta([(d,v-base[d]) for d,v in day]) for k,day in daily.items() if k.startswith("residual_") and k!="residual_flat"}
            out["paper"]["scenarios"][str(discount)]={"protocols":runs,"weighted_minus_flat_daily_net":diff}
        out["status"]="exploratory_complete"
    except Exception as e:out["reason"]=str(e)[:250]
    save(path,out);print(json.dumps({"status":out["status"],"coverage":out.get("coverage"),"reason":out.get("reason"),"model":out.get("model",{}).get("comparisons",{}).get("open",{}).get("paired_delta")},ensure_ascii=False))
    return out
if __name__=="__main__":run()
