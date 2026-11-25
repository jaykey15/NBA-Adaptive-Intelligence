"""Fixed historical total-score distribution research, never live recommendations."""
import hashlib,json,math
from collections import Counter
from statistics import NormalDist,fmean
from records import PROJECT,read,encode,require,now
from quantitative import save,predict_ridge,fit_ridge
from historical_training import feature_rows
from no_key_historical import load_asset
from market_benchmark import historical_parse,download
from evaluation import paired_delta

def probabilities(mean,sd,line):
    require(all(math.isfinite(x) for x in (mean,sd,line)) and sd>0 and line>0,"Invalid distribution")
    d=NormalDist(mean,sd)
    # Rounded integer final points; integer lines have a separate push mass.
    under=d.cdf(math.ceil(line)-.5)
    over=1-d.cdf(math.floor(line)+.5)
    return {"under":under,"push":max(0.,1-under-over),"over":over}

def outcome(actual,line):
    return "over" if actual>line else "under" if actual<line else "push"

def score(row,mean,sd):
    p=probabilities(mean,sd,row["line"]);y=outcome(row["total"],row["line"])
    return {"brier":sum((v-int(k==y))**2 for k,v in p.items()),"log_loss":-math.log(max(1e-15,p[y])),
            "mae":abs(mean-row["total"]),"rmse2":(mean-row["total"])**2,
            "correct":None if y=="push" or p["over"]==p["under"] else int((p["over"]>p["under"])==(y=="over")),
            "coverage80":int(abs(row["total"]-mean)<=NormalDist().inv_cdf(.9)*sd),"p":p,"y":y}

def summarize(rows,cards):
    out={k:fmean(x[k] for x in cards if x[k] is not None) if any(x[k] is not None for x in cards) else None for k in ("brier","log_loss","mae","rmse2","correct","coverage80")}
    out["rmse"]=math.sqrt(out.pop("rmse2"));out["n"]=len(cards);out["directional_n"]=sum(x["correct"] is not None for x in cards)
    out["push_n"]=sum(x["y"]=="push" for x in cards)
    bins=[]
    for i in range(10):
        selected=[x for x in cards if min(9,int(x["p"]["over"]*10))==i]
        bins.append({"lo":i/10,"hi":(i+1)/10,"n":len(selected),"p_over":fmean(x["p"]["over"] for x in selected) if selected else None,"actual_over":fmean(x["y"]=="over" for x in selected) if selected else None})
    out["over_calibration_bins"]=bins
    return out

def study(root=PROJECT):
    cfg=read(root/"config/totals_live_v185.json");c=cfg["static"];market=read(root/"config/market_benchmark.json")["static"];sd=read(root/"config/no_key_historical.json");proto=read(root/"config/historical_training.json")
    out={"version":cfg["version"],"status":"blocked","active":False,"created_at_utc":now(),"notes":["Historical opening labels only; no exact cutoff or actual totals-side odds; centered line is a modeled distribution, not observed market over/under probability.","2025-26 previously inspected; exploratory temporal evaluation, not untouched test.","Three-category Brier is unnormalized sum of squared errors; push separate; no payout or transaction simulation.","No raw source rows persisted."]}
    fingerprint=hashlib.sha256(encode({"c":c,"market":market,"sd":sd,"proto":proto,"code":hashlib.sha256((root/"scripts/totals_research.py").read_bytes()).hexdigest()})).hexdigest();out["protocol_sha256"]=fingerprint
    path=root/"reports/market/totals_v185.json"
    if path.exists():
        old=read(path)
        if old.get("protocol_sha256")==fingerprint and old.get("status")=="exploratory_complete":return old
    try:
        require(cfg["production_active"] is False and market["status"]=="bounded_derived_consensus_research_only","Scope gate")
        previous=read(root/"reports/market/historical.json");games=[]
        for a in sd["team_assets"]:
            g,v=load_asset(a,sd["limits"],proto);require(v["complete"],"Incomplete season");games+=g
        features=feature_rows(games,proto);by={g["source_id"]:g for g in games};co=fit_ridge([x for x in features if x["season"] in proto["splits"]["train"]],"total",proto["model"]["ridge_lambda"])
        require(co==read(root/"reports/historical/no_key_static.json")["training"]["coefficients"]["total"],"Original fit mismatch")
        paired={};out["coverage"]={}
        for a in market["assets"]:
            raw,url=download(a,market);year=str(a["season"]);sha=hashlib.sha256(raw).hexdigest()
            require(sha==c["market_hashes"][year]==previous["seasons"][year]["sha256"],"Market hash mismatch")
            m,_=historical_parse(raw,a,market["max_rows"]);part=[]
            for x in features:
                if x["season"]!=a["season"]:continue
                g=by[x["game_id"]];q=m.get((g["date"],g["home"],g["away"]))
                if not q:continue
                require((q["hp"],q["ap"])==(g["home_score"],g["away_score"]),"Final score conflict")
                line=q["open"]["total"];math_total=predict_ridge(co,x["x"])
                part.append({"day":x["date"],"line":line,"total":x["total"],"math":math_total,"close":q["close"]["total"],"x":[(math_total-line)/10,*x["x"][1:]],"residual":x["total"]-line})
            require(len(part)==previous["seasons"][year]["matched"],"Paired coverage changed")
            paired[a["season"]]=part;out["coverage"][year]={"n":len(part),"sha256":sha}
        dev=paired[c["fit_season"]];test=paired[c["evaluation_season"]];days=sorted({x["day"] for x in dev});cut=days[int(len(days)*c["fit_date_fraction"])]
        fit=[x for x in dev if x["day"]<cut];cal=[x for x in dev if x["day"]>=cut]
        require(len(fit)>=c["minimum_fit"] and len(cal)>=c["minimum_calibration"] and len(test)>=c["minimum_test"] and max(x["day"] for x in cal)<min(x["day"] for x in test),"Insufficient temporal samples")
        b=fit_ridge(fit,"residual",c["ridge_lambda"])
        def mean(x,key):return x["line"]+predict_ridge(b,x["x"]) if key=="residual" else x["line"] if key=="market_center" else x["math"] if key=="math" else x["close"]
        # Fit distribution scale on later calibration dates only, no evaluation fitting.
        names=("market_center","math","residual","close_reference")
        scales={k:max(c["minimum_sd"],math.sqrt(fmean((x["total"]-mean(x,k))**2 for x in cal))) for k in names}
        cards={k:[score(x,mean(x,k),scales[k]) for x in test] for k in names}
        out.update(status="exploratory_complete",fit_n=len(fit),calibration_n=len(cal),evaluation_n=len(test),calibration_start=cut,coefficients=b,scales=scales,
                   metrics={k:summarize(test,v) for k,v in cards.items()},paired_residual_minus_market={k:paired_delta([(x["day"],a[k]-b[k]) for x,a,b in zip(test,cards["residual"],cards["market_center"])]) for k in ("brier","log_loss","mae")})
    except Exception as e:out["reason"]=str(e)[:250]
    save(path,out);print(json.dumps({"status":out["status"],"reason":out.get("reason"),"coverage":out.get("coverage"),"metrics":{k:{i:v[i] for i in ("n","brier","mae","correct")} for k,v in out.get("metrics",{}).items()}}));return out
if __name__=="__main__":study()
