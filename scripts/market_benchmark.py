"""Research-only market probability comparisons. Never place trades, no odds feed scraping.
Strict prospective cohort distinct from retrospective labeled opening/closing and legacy quotes.
"""
import argparse,csv,io,json,math,hashlib,urllib.request,subprocess
from collections import defaultdict,Counter
from datetime import timedelta
from statistics import fmean,NormalDist
from records import PROJECT,Ledger,read,encode,require,now,utc
from evaluation import loss,paired_delta
from quantitative import save,predict_ridge
from historical_training import feature_rows,fit_ridge
from no_key_historical import load_asset
TEAMS=dict(zip("Atlanta Hawks|Boston Celtics|Brooklyn Nets|Charlotte Hornets|Chicago Bulls|Cleveland Cavaliers|Dallas Mavericks|Denver Nuggets|Detroit Pistons|Golden State Warriors|Houston Rockets|Indiana Pacers|LA Clippers|Los Angeles Lakers|Memphis Grizzlies|Miami Heat|Milwaukee Bucks|Minnesota Timberwolves|New Orleans Pelicans|New York Knicks|Oklahoma City Thunder|Orlando Magic|Philadelphia 76ers|Phoenix Suns|Portland Trail Blazers|Sacramento Kings|San Antonio Spurs|Toronto Raptors|Utah Jazz|Washington Wizards".split("|"),"ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split()))
TEAMS["Los Angeles Clippers"]="LAC"
def finite(x):
    return type(x) in (int,float) and math.isfinite(x)
def prob(x):
    require(finite(x) and 0<x<1,"Invalid probability");return x
def devig(h,a):
    require(finite(h) and finite(a) and h>1 and a>1,"Invalid decimal pair")
    return (1/h)/(1/h+1/a)
def avg(v):return fmean(v) if v else None
def report_pair(rows,model,base):
    # identical sample for every compared metric; ties are abstentions, reported explicitly.
    out={"n":len(rows),"probability":{},"paired_delta":{}}
    pp=[r for r in rows if r[model].get("p") is not None and r[base].get("p") is not None]
    for name in (model,base):
        ps=[(r[name]["p"],r["y"]) for r in pp]
        picks=[(p,y) for p,y in ps if p!=.5]
        out["probability"][name]={"n":len(ps),"picks":len(picks),"accuracy":avg([int((p>.5)==bool(y)) for p,y in picks]),"brier":avg([(p-y)**2 for p,y in ps]),"log_loss":avg([loss(p,y) for p,y in ps])}
    for m,fn in [("brier",lambda p,y:(p-y)**2),("log_loss",loss)]:
        out["paired_delta"][m]=paired_delta([(r["day"],fn(r[model]["p"],r["y"])-fn(r[base]["p"],r["y"])) for r in pp])
    both=[r for r in pp if r[model]["p"]!=.5 and r[base]["p"]!=.5]
    out["paired_delta"]["accuracy"]=paired_delta([(r["day"],int((r[model]["p"]>.5)==bool(r["y"]))-int((r[base]["p"]>.5)==bool(r["y"]))) for r in both])
    out["paired_accuracy"]={"n":len(both),model:avg([int((r[model]["p"]>.5)==bool(r["y"])) for r in both]),base:avg([int((r[base]["p"]>.5)==bool(r["y"])) for r in both])}
    for field in ("margin","total"):
        rr=[r for r in rows if r[model].get(field) is not None and r[base].get(field) is not None]
        out[field]={"n":len(rr),model:avg([abs(r[model][field]-r[field]) for r in rr]),base:avg([abs(r[base][field]-r[field]) for r in rr]),
                    "delta":paired_delta([(r["day"],abs(r[model][field]-r[field])-abs(r[base][field]-r[field])) for r in rr])}
    return out

def historical_parse(raw,asset,cap):
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    required={"game_id","date_et","season","season_type","home_team","away_team","home_score","away_score","open_home_win_prob","close_home_win_prob","open_spread_home","close_spread_home","open_total","close_total"}
    require(required<=set(reader.fieldnames or []),"Unknown market CSV columns")
    out={};counts=Counter();ids=set()
    for i,x in enumerate(reader):
        require(i<cap,"Row cap")
        counts["source_rows"]+=1
        if x["season_type"]!="regular":counts["non_regular"]+=1;continue
        require(x["season"]==str(asset["season"])+"-"+str(asset["season"]+1)[-2:],"Wrong season")
        try:
            k=(x["date_et"],TEAMS[x["home_team"]],TEAMS[x["away_team"]]);hp,ap=int(x["home_score"]),int(x["away_score"])
            require(hp>0 and ap>0 and hp!=ap and k[1]!=k[2],"Invalid fixture")
            vals={}
            for lane in ("open","close"):
                p=prob(float(x[lane+"_home_win_prob"]));m=-float(x[lane+"_spread_home"]);t=float(x[lane+"_total"])
                require(finite(m) and abs(m)<=40 and finite(t) and 100<=t<=350,"Bad line")
                vals[lane]={"p":p,"margin":m,"total":t}
        except (KeyError,ValueError,TypeError):
            counts["invalid"]+=1;continue
        require(k not in out and x["game_id"] not in ids,"Duplicate market identity")
        ids.add(x["game_id"]);out[k]={"hp":hp,"ap":ap,**vals}
    counts["valid_regular"]=len(out)
    return out,dict(counts)
def download(asset,cfg):
    url="https://huggingface.co/datasets/"+asset["repo"]+"/resolve/"+asset["revision"]+"/"+asset["filename"]
    require(asset["repo"].startswith("minmaxxxer/nba-closing-lines-ats-") and len(asset["revision"])==40,"Unexpected static market asset")
    req=urllib.request.Request(url,headers={"User-Agent":"Private-Static-Basketball-Research/1.8.3"})
    with urllib.request.urlopen(req,timeout=30) as res:raw=res.read(cfg["max_bytes"]+1)
    require(len(raw)<=cfg["max_bytes"],"File cap")
    return raw,url

def replay(root=PROJECT):
    c=read(root/"config/market_benchmark.json");cfg=c["static"];p=read(root/"config/historical_training.json");sd=read(root/"config/no_key_historical.json")
    out={"version":c["version"],"created_at_utc":now(),"status":"blocked","scope":cfg["scope"],"rights_basis":cfg["rights_basis"],"notes":cfg["notes"],"seasons":{},"raw_rows_persisted":0,"production_imports":0}
    protocol=hashlib.sha256(encode({"cfg":cfg,"static":sd,"history":p,"code":[hashlib.sha256((root/"scripts"/x).read_bytes()).hexdigest() for x in ("market_benchmark.py","historical_training.py","no_key_historical.py","quantitative.py")]})).hexdigest()
    out["protocol_sha256"]=protocol;path=root/"reports/market/historical.json"
    if path.exists():
        old=read(path)
        if old.get("protocol_sha256")==protocol and old.get("status")=="retrospective_comparison_complete":return old
    try:
        require(cfg["status"]=="bounded_derived_consensus_research_only","Scope not approved")
        static=read(root/"reports/historical/no_key_static.json")
        require(static["status"]=="retrospective_research_complete","Missing fixed historical experiment")
        games=[]
        for a in sd["team_assets"]:
            g,summary=load_asset(a,sd["limits"],p);require(summary["complete"],"Historical score file incomplete");games+=g
        rows=feature_rows(games,p);train=[x for x in rows if x["season"] in p["splits"]["train"]]
        co={k:fit_ridge(train,k,p["model"]["ridge_lambda"]) for k in ("margin","total")}
        require(co==static["training"]["coefficients"],"Historical model reconstruction differs")
        by_id={g["source_id"]:g for g in games};expected=Counter(x["season"] for x in rows)
        for asset in cfg["assets"]:
            raw,url=download(asset,cfg);market,counts=historical_parse(raw,asset,cfg["max_rows"]);pairs=[];reject=Counter()
            for x in rows:
                if x["season"]!=asset["season"]:continue
                g=by_id[x["game_id"]];key=(g["date"],g["home"],g["away"]);m=market.get(key)
                if not m:reject["unmatched"]+=1;continue
                if (m["hp"],m["ap"])!=(g["home_score"],g["away_score"]):reject["score_conflict"]+=1;continue
                margin=predict_ridge(co["margin"],x["x"]);total=predict_ridge(co["total"],x["x"]);mathp=NormalDist().cdf(margin/p["model"]["probability_sd"])
                row={"day":x["date"],"y":x["home_win"],"margin":x["margin"],"total":x["total"],"math":{"p":mathp,"margin":margin,"total":total},"elo":{"p":x["elo_probability"]},"open":m["open"],"close":m["close"]}
                w=cfg["fixed_blend_weight_math"];row["blend_open"]={k:w*row["math"][k]+(1-w)*m["open"][k] for k in ("p","margin","total")}
                pairs.append(row)
            coverage=len(pairs)/expected[asset["season"]]
            v={"source":url,"sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,"matched":len(pairs),"eligible_math_games":expected[asset["season"]],"coverage":coverage,"unmatched":dict(reject),"time_status":"opening_closing_labels_only_not_same_cutoff"}
            if coverage>=cfg["minimum_match_fraction"] and not reject["score_conflict"]:
                v["comparisons"]={"math_vs_open":report_pair(pairs,"math","open"),"math_vs_close":report_pair(pairs,"math","close"),"elo_vs_close":report_pair(pairs,"elo","close"),"fixed_blend_vs_open":report_pair(pairs,"blend_open","open")}
            else:v["blocked"]="insufficient matched coverage or score conflict"
            out["seasons"][str(asset["season"])]=v
        if len(out["seasons"])==len(cfg["assets"]) and all("comparisons" in v for v in out["seasons"].values()):out["status"]="retrospective_comparison_complete"
    except Exception as e:out["reason"]=str(e)[:250]
    save(path,out);print(json.dumps({"status":out["status"],"seasons":{k:{"matched":v["matched"],"coverage":v["coverage"],"unmatched":v["unmatched"],"blocked":v.get("blocked")} for k,v in out["seasons"].items()},"reason":out.get("reason")}))
    return out

def embedded(p,stamp,result,cfg):
    q=p.get("research",{}).get("two_way_odds")
    if not q:return None,"missing_two_sided_quote"
    try:
        cutoff=utc(p["data_cutoff_utc"]);obs=utc(q["observed_at_utc"]);tip=utc(result["actual_tipoff_utc"])
        require(obs<=cutoff<=utc(stamp)<tip,"Quote or freeze outside cutoff")
        src=[s for s in p["source_references"] if s["source_id"]==q["source_id"]]
        require(len(src)==1 and "market_snapshot" in src[0]["covers"] and utc(src[0]["retrieved_at_utc"])<=cutoff,"Missing source link")
        mp=devig(q["home_decimal"],q["away_decimal"])
        # Existing embedded schema records observed time, NOT a separately evidenced quote-effective timestamp.
        # Never reinterpret article publication time as a quote timestamp.
        return {"p":mp,"source":src[0]["url"],"observed_at_utc":q["observed_at_utc"],"age_minutes":(cutoff-obs).total_seconds()/60},"legacy_effective_time_unverified"
    except (ValueError,TypeError,KeyError):return None,"invalid_quote_or_time"

def strict_observation(root,p,stamp,result,cfg):
    # Immutable research-only quote file and receipt, each recorded before cutoff.
    # No automatic acquisition from restricted sites. Source must be scoped in config.
    approved=cfg.get("approved_prospective_sources",{})
    found=[]
    for path in sorted((root/"market/benchmark_observations"/p["game_id"]).glob("*.json")):
        try:
            d=read(path);raw=path.read_bytes();require(hashlib.sha256(raw).hexdigest()==path.stem,"Digest mismatch")
            source=approved.get(d["source_id"]);require(source and source["url"]==d["source_url"] and source["scope"]=="prospective_private_benchmark","Unapproved source")
            require(d["game_id"]==p["game_id"] and (d["home_team"],d["away_team"])==(p["home_team"],p["away_team"]),"Fixture conflict")
            require(d["scheduled_tipoff_utc"]==p["scheduled_tipoff_utc"],"Schedule revision conflict")
            receipt=root/"market/benchmark_receipts"/p["game_id"]/path.name;rec=read(receipt)
            require(rec["sha256"]==path.stem,"Receipt digest mismatch")
            # Receipt's observed Git commit/path checked directly, not a claimed time alone.
            remote=subprocess.check_output(["git","show",rec["commit"]+":"+path.relative_to(root).as_posix()],cwd=root,stderr=subprocess.DEVNULL,timeout=5)
            require(remote==raw,"Git readback bytes mismatch")
            tip=utc(result["actual_tipoff_utc"]);cut=utc(p["data_cutoff_utc"])
            require(utc(source["approved_at_utc"])<=utc(d["quote_effective_at_utc"])<=utc(d["retrieved_at_utc"])<=utc(rec["readback_at_utc"])<=cut<=utc(stamp)<tip,"Point-in-time violation")
            require(cut-utc(d["quote_effective_at_utc"])<=timedelta(minutes=cfg["strict"]["max_quote_age_minutes"]),"Stale quote")
            require(d["period"]==0 and d["market_type"]=="full_game_two_way" and d["includes_overtime"] is True and d["quote_time_evidence"],"Missing quote semantics")
            v={"p":devig(d["home_decimal"],d["away_decimal"]),"source":d["source_url"],"effective_at":d["quote_effective_at_utc"],"observation":path.relative_to(root).as_posix()}
            for k in ("margin","total"):
                if d.get(k) is not None:require(finite(d[k]),"Bad line");v[k]=d[k]
            found.append((utc(d["quote_effective_at_utc"]),path.stem,v))
        except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError):continue
    if not found:return None
    best=max(x[0] for x in found);top=[x for x in found if x[0]==best]
    return top[0][2] if len(top)==1 else None

def prospective(root=PROJECT,ledger=None,at=None):
    ledger=ledger or Ledger(root).load();at=at or now();cfg=read(root/"config/market_benchmark.json")
    versions=defaultdict(list);cohorts=defaultdict(list);legacy=defaultdict(list);reasons=defaultdict(Counter);counts=Counter()
    for p,t in ledger.rows["prediction"].values():
        if not p.get("synthetic") and p.get("research",{}).get("variant","production")=="production":versions[p["game_id"]].append((p,t))
    for r,known in ledger.rows["result"].values():
        if r.get("synthetic") or utc(known)>utc(at):continue
        tip=utc(r["actual_tipoff_utc"]);vs=sorted([(p,t) for p,t in versions[r["game_id"]] if utc(t)<tip and (p["home_team"],p["away_team"])==(r["home_team"],r["away_team"])],key=lambda x:utc(x[1]))
        if not vs:continue
        selected={"first":vs[0],"latest":vs[-1]}
        for n in (120,60):
            elig=[(p,t) for p,t in vs if utc(t)<=utc(p["scheduled_tipoff_utc"])-timedelta(minutes=n)]
            if elig:selected["fixed_"+str(n)+"m"]=elig[-1]
        h,a=r["final_score"]["home"],r["final_score"]["away"]
        for lane,(p,t) in selected.items():
            counts[lane]+=1
            if p["home_win_probability"] is None:reasons[lane]["missing_model_probability"]+=1;continue
            item={"day":r["actual_tipoff_utc"][:10],"game_id":r["game_id"],"prediction_id":p["prediction_id"],"y":int(h>a),"margin":h-a,"total":h+a,"ai":{"p":p["home_win_probability"],"margin":p["projected_margin"],"total":p["projected_total"]}}
            q,reason=embedded(p,t,r,cfg)
            if q:legacy[lane].append(dict(item,market=q))
            m=strict_observation(root,p,t,r,cfg)
            if m:cohorts[lane].append(dict(item,market=m))
            else:reasons[lane][reason if not q else "no_independent_timestamped_quote_receipt"]+=1
    out={"version":cfg["version"],"checked_at_utc":at,"mode":cfg["mode"],"strict":{},"legacy":{},"source_status":"no_approved_prospective_source" if not cfg.get("approved_prospective_sources") else "configured","production_changed":False}
    for lane in cfg["strict"]["cohorts"]:
        rr=cohorts[lane];x=report_pair(rr,"ai","market");delta=x["paired_delta"]["brier"];ll=x["paired_delta"]["log_loss"];acc=x["paired_delta"]["accuracy"]
        passed=delta["n"]>=cfg["strict"]["minimum_pairs"] and delta["days"]>=cfg["strict"]["minimum_days"] and delta["ci95"] and delta["ci95"][1]<0 and ll["ci95"] and ll["ci95"][1]<=cfg["strict"]["log_loss_max_harm"] and acc["ci95"] and acc["ci95"][0]>=-cfg["strict"]["accuracy_max_harm"]
        out["strict"][lane]={"eligible_ai_games":counts[lane],"matched":len(rr),"missing":dict(reasons[lane]),"comparison":x,"status":"eligible_for_owner_review" if passed else "insufficient_or_no_validated_gain"}
        old=legacy[lane];out["legacy"][lane]={"status":"descriptive_only_quote_effective_time_unknown","matched":len(old),"comparison":report_pair(old,"ai","market"),"prediction_ids":[v["prediction_id"] for v in old]}
    out["notes"]=["Strict comparison uses only scoped separately archived point-in-time quote records; historical articles cannot qualify.","Legacy embedded odds are reported separately, never promoted. Fixed cohorts mean latest freeze no later than threshold, not exact T-120 quote.","No historical label backfill. No fusion with production. No ROI or betting recommendation."]
    save(root/"reports/market/prospective.json",out)
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--historical",action="store_true");a=p.parse_args()
    if a.historical:replay()
    else:prospective()
