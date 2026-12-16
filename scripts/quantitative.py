"""Point-in-time statistical research baselines. No production rule or frozen AI record changes."""
import argparse, hashlib, math, subprocess
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import NormalDist, fmean
from records import PROJECT, Ledger, read, encode, now, utc, require
from evaluation import loss, paired_delta
from rotation_absence import KEY as ROTATION, preview as rotation_preview

def digest(raw):return hashlib.sha256(raw).hexdigest()

def save(path,d,immutable=False):
    raw=encode(d);path.parent.mkdir(parents=True,exist_ok=True)
    if immutable and path.exists():
        require(path.read_bytes()==raw,"Conflicting quant archive")
        return
    tmp=path.with_suffix(".tmp")
    tmp.write_bytes(raw);tmp.replace(path)

def past_results(ledger,cutoff,exclude=None):
    at=utc(cutoff)
    return sorted([(r,s) for r,s in ledger.rows["result"].values()
        if not r.get("synthetic") and r["game_id"]!=exclude and utc(s)<=at and utc(r["final_at_utc"])<=at],
        key=lambda x:(utc(x[0]["actual_tipoff_utc"]),x[0]["game_id"]))

def game_mart(ledger,at):
    games=[];team=[];players=[];periods=[]
    for r,stamp in past_results(ledger,at):
        gid=r["game_id"]
        b={"game_id":gid,"available_at_utc":stamp,"actual_tipoff_utc":r["actual_tipoff_utc"],
           "final_at_upper_utc":r["final_at_utc"],"final_time_bounds":r.get("final_time_bounds"),
           "home_team":r["home_team"],"away_team":r["away_team"],"home_score":r["final_score"]["home"],
           "away_score":r["final_score"]["away"],"overtime_periods":r["overtime_periods"],
           "source":"results/"+gid+"/data.json"}
        games.append(b)
        for side,other in (("home","away"),("away","home")):
            team.append({"game_id":gid,"available_at_utc":stamp,"team":r[side+"_team"],"opponent":r[other+"_team"],
                         "is_home":side=="home","points":r["final_score"][side],"opponent_points":r["final_score"][other],
                         "stats":r["team_stats"][side]})
        players.extend(dict(x,game_id=gid,available_at_utc=stamp) for x in r["player_actuals"] or [])
        periods.extend(dict(x,game_id=gid,period=i+1,available_at_utc=stamp) for i,x in enumerate(r["period_scores"] or []))
    return {"as_of_utc":at,"games":games,"team_games":team,"player_games":players,"periods":periods,
            "counts":{"games":len(games),"team_games":len(team),"player_games":len(players),"periods":len(periods)},
            "limitations":["Official admitted results only. Bounded snapshot aggregates are not individual training rows.",
                           "Missing lineups, rotations and tracking are not imputed. No third-party payload ingestion."]}

def elo(past,home,away,cfg):
    c=cfg["elo"];ratings=defaultdict(lambda:c["initial"]);n=Counter()
    for r,_ in past:
        h,a=r["home_team"],r["away_team"]
        p=1/(1+10**((ratings[a]-ratings[h]-c["home_advantage"])/400))
        d=c["k"]*(int(r["final_score"]["home"]>r["final_score"]["away"])-p)
        ratings[h]+=d;ratings[a]-=d;n[h]+=1;n[a]+=1
    if min(n[home],n[away])<c["min_team_games"]:return None
    p=1/(1+10**((ratings[away]-ratings[home]-c["home_advantage"])/400))
    return {"home_probability":p,"home_games":n[home],"away_games":n[away],"ratings":[ratings[home],ratings[away]],"margin":None,"total":None}

def features(past,home,away,cfg):
    e=elo(past,home,away,cfg)
    if e is None:return None
    def form(t):
        rows=[]
        for r,_ in past:
            if t not in (r["home_team"],r["away_team"]):continue
            h,a=r["final_score"]["home"],r["final_score"]["away"]
            rows.append((h-a if r["home_team"]==t else a-h,h+a))
        return rows[-10:]
    h,a=form(home),form(away)
    if min(len(h),len(a))<3:return None
    p=e["home_probability"]
    return [math.log(p/(1-p)),(fmean(x[0] for x in h)-fmean(x[0] for x in a))/10,
            (fmean(x[1] for x in h+a)-220)/20]

def admitted_packet(root,packet_ref,g,cutoff,cfg):
    if not packet_ref:return None,"packet_missing"
    at=utc(cutoff);path=root/packet_ref["path"];raw=path.read_bytes()
    require(digest(raw)==packet_ref["sha256"],"Packet hash mismatch")
    d=read(path);require(all(d[k]==g[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc")),"Fixture mismatch")
    if utc(d["generated_at_utc"])>at:return None,"packet_after_cutoff"
    if d.get("candidate_validation_only") or d.get("coverage_status")=="candidate_validation_only_not_production":return None,"candidate_packet_not_admitted"
    quality=d.get("dual_source_quality",{})
    from research_brief import limited_shot_coverage,matchup_quality_issues
    if quality.get("blockers") or (matchup_quality_issues(d) and not limited_shot_coverage(d)):return None,"dual_source_quality_blocked"
    if not d["sources"]:return None,"no_statistics"
    maxage=timedelta(hours=cfg.get("efficiency",{}).get("max_source_age_hours",36))
    if any(not utc(s["retrieved_at_utc"])<=at or at-utc(s["retrieved_at_utc"])>maxage for s in d["sources"].values()):return None,"source_stale_or_future"
    if at-utc(d["generated_at_utc"])>maxage:return None,"packet_stale"
    return d,"ok"

def efficiency(root,packet_ref,g,cutoff,cfg):
    d,status=admitted_packet(root,packet_ref,g,cutoff,cfg)
    if d is None:return None,status
    at=utc(cutoff)
    h,a=[d[k]["windows"].get("season") for k in ("home","away")]
    fields=("off_rating_est","def_rating_est","pace_est")
    if any(not x or x["games"]<cfg["efficiency"]["min_team_games"] or any(not isinstance(x.get(k),(int,float)) or not math.isfinite(x[k]) or x[k]<=0 for k in fields) for x in (h,a)):return None,"insufficient_efficiency"
    # A date-only window must exclude the entire current US calendar day; never reconstruct earlier snapshots.
    from zoneinfo import ZoneInfo
    day=at.astimezone(ZoneInfo("America/New_York")).date().isoformat()
    if any(not x.get("last_date") or x["last_date"]>=day for x in (h,a)):return None,"date_only_leakage"
    pace=(h["pace_est"]+a["pace_est"])/2
    hp=pace*(h["off_rating_est"]+a["def_rating_est"])/200
    ap=pace*(a["off_rating_est"]+h["def_rating_est"])/200
    m=hp-ap;sd=cfg["efficiency"]["margin_sd"]
    return {"home_probability":NormalDist().cdf(m/sd),"margin":m,"total":hp+ap,"home_score":hp,"away_score":ap,
            "pace":pace,"home_games":h["games"],"away_games":a["games"],"packet_sha256":packet_ref["sha256"],
            "packet_path":packet_ref["path"],"oldest_retrieval_utc":min(s["retrieved_at_utc"] for s in d["sources"].values()),
            "assumptions":"fixed SD=13 (unfitted); no injury or home bonus; descriptive contemporaneous packet baseline"},"available_unvalidated"

def efficiency_hca(base_eff,g,cfg):
    """Prospective HCA-adjusted efficiency shadow comparator; keeps raw `efficiency` unchanged for 30-game trial continuity."""
    if base_eff is None:return None
    ec=cfg.get("efficiency",{})
    is_neutral=bool(g.get("neutral_site"))
    hca=0.0 if is_neutral else float(ec.get("home_court_points",2.2))
    sd=float(ec.get("hca_margin_sd",13.5))
    shrink=float(ec.get("hca_probability_shrinkage",0.9))
    hp=base_eff["home_score"]+hca/2.0
    ap=base_eff["away_score"]-hca/2.0
    m=hp-ap
    raw_p=NormalDist().cdf(m/sd)
    lo,hi=(0.12,0.88) if abs(m)>=15 else (0.18,0.82)
    cal_p=min(hi,max(lo,0.5+shrink*(raw_p-0.5)))
    return {"home_probability":cal_p,"raw_home_probability":raw_p,"margin":m,"neutral_margin":base_eff["margin"],
            "home_court_points":hca,"total":hp+ap,"home_score":hp,"away_score":ap,"pace":base_eff["pace"],
            "home_games":base_eff["home_games"],"away_games":base_eff["away_games"],
            "packet_sha256":base_eff["packet_sha256"],"packet_path":base_eff["packet_path"],
            "oldest_retrieval_utc":base_eff["oldest_retrieval_utc"],
            "assumptions":f"non-neutral HCA=+{hca} pts, SD={sd}, shrinkage={shrink} toward 0.50; descriptive contemporaneous packet baseline"}

def load_snapshot(root,snap_sha,cache=None):
    if not snap_sha:return None
    if cache is not None and snap_sha in cache:return cache[snap_sha]
    path=root/"warehouse/snapshots"/(snap_sha+".json")
    if not path.is_file():return None
    raw=path.read_bytes()
    require(digest(raw)==snap_sha,"Snapshot hash mismatch")
    snap=read(path)
    if cache is not None:cache[snap_sha]=snap
    return snap

def season_elo_baseline(root,packet_ref,g,past,cutoff,cfg,snapshot_cache=None):
    """Use full pre-cutoff warehouse season Elo plus post-cutoff admitted results; fall back to admitted results when unavailable."""
    d,status=admitted_packet(root,packet_ref,g,cutoff,cfg)
    if d is None:
        fallback=elo(past,g["home_team"],g["away_team"],cfg)
        return fallback,("admitted_results_fallback" if fallback is not None else status)
    snap=load_snapshot(root,d.get("warehouse_snapshot_sha256"),snapshot_cache)
    profiles=snap.get("profiles",{}) if snap else {d["home_team"]:d["home"],d["away_team"]:d["away"]}
    h_elo=(profiles.get(g["home_team"]) or {}).get("derived_season_elo")
    a_elo=(profiles.get(g["away_team"]) or {}).get("derived_season_elo")
    if not h_elo or not a_elo:
        fallback=elo(past,g["home_team"],g["away_team"],cfg)
        return fallback,("admitted_results_fallback" if fallback is not None else "season_elo_unavailable")
    from zoneinfo import ZoneInfo
    ny=ZoneInfo("America/New_York")
    at=utc(cutoff);day=at.astimezone(ny).date().isoformat()
    cutoff_day=d.get("date_only_log_cutoff_exclusive") or (snap.get("date_only_log_cutoff_exclusive") if snap else None)
    if cutoff_day and cutoff_day>day:return None,"date_only_leakage"
    c=cfg["elo"]
    ratings={};counts=Counter();covered_ids=set()
    for t,prof in profiles.items():
        se=(prof or {}).get("derived_season_elo")
        if not se:continue
        ld=se.get("last_date")
        if not ld or ld>=day or (cutoff_day and ld>=cutoff_day):return None,"date_only_leakage"
        if any(not math.isclose(float(se.get(k,0.0)),float(c[k]),rel_tol=0,abs_tol=1e-9) for k in ("initial","k","home_advantage")):
            return None,"elo_parameter_mismatch"
        ratings[t]=float(se["rating"]);counts[t]=int(se["games"])
        for gid in ((prof.get("windows",{}).get("season") or {}).get("game_ids") or []):
            s=str(gid);covered_ids.add(s)
            if s.isdigit():covered_ids.add(s.zfill(10))
    post_ids=[]
    for r,_ in past:
        s=str(r["game_id"]);norm=s.zfill(10) if s.isdigit() else s
        if s in covered_ids or norm in covered_ids:continue
        r_day=utc(r["actual_tipoff_utc"]).astimezone(ny).date().isoformat()
        if cutoff_day and r_day<cutoff_day:continue
        rh,ra=r["home_team"],r["away_team"]
        if rh not in ratings or ra not in ratings:return None,"incomplete_league_elo_snapshot"
        p_exp=1.0/(1.0+10.0**((ratings[ra]-ratings[rh]-c["home_advantage"])/400.0))
        delta=c["k"]*(int(r["final_score"]["home"]>r["final_score"]["away"])-p_exp)
        ratings[rh]+=delta;ratings[ra]-=delta
        counts[rh]+=1;counts[ra]+=1
        covered_ids.add(s);covered_ids.add(norm);post_ids.append(s)
    home,away=g["home_team"],g["away_team"]
    if min(counts[home],counts[away])<c["min_team_games"]:return None,"insufficient_elo_games"
    p_home=1.0/(1.0+10.0**((ratings[away]-ratings[home]-c["home_advantage"])/400.0))
    return {"home_probability":p_home,"home_games":counts[home],"away_games":counts[away],
            "ratings":[ratings[home],ratings[away]],"margin":None,"total":None,
            "source":"warehouse_season_log_plus_post_cutoff_results","packet_sha256":packet_ref["sha256"],
            "cutoff_day_exclusive":cutoff_day,"post_cutoff_result_ids":post_ids,
            "oldest_retrieval_utc":min(x["retrieved_at_utc"] for x in d["sources"].values())},"available_season_elo"

def historical_features(ledger,at,cfg):
    out=[]
    for r,s in past_results(ledger,at):
        cutoff=r["actual_tipoff_utc"]
        prior=past_results(ledger,cutoff,r["game_id"])
        x=features(prior,r["home_team"],r["away_team"],cfg)
        if x is None:continue
        h,a=r["final_score"]["home"],r["final_score"]["away"]
        out.append({"game_id":r["game_id"],"cutoff_utc":cutoff,"label_available_utc":s,"x":x,"margin":h-a,"total":h+a})
    return out

def fit_ridge(rows,target,lam):
    # Small fixed feature set; intercept unpenalized; Gaussian elimination with pivoting.
    xs=[[1.]+r["x"] for r in rows];n=len(xs[0])
    a=[[sum(x[i]*x[j] for x in xs)+(lam if i==j and i else 0) for j in range(n)]
       +[sum(x[i]*r[target] for x,r in zip(xs,rows))] for i in range(n)]
    for i in range(n):
        k=max(range(i,n),key=lambda j:abs(a[j][i]));a[i],a[k]=a[k],a[i]
        require(abs(a[i][i])>1e-10,"Singular fit")
        z=a[i][i];a[i]=[v/z for v in a[i]]
        for j in range(n):
            if i!=j:
                z=a[j][i];a[j]=[v-z*w for v,w in zip(a[j],a[i])]
    return [r[-1] for r in a]

def predict_ridge(coeff,x):return sum(a*b for a,b in zip(coeff,[1.]+x))

def train_report(rows,cfg):
    c=cfg["training"];days=sorted({r["cutoff_utc"][:10] for r in rows})
    if len(days)<3:return {"status":"insufficient","n":len(rows),"split_n":[0,0,0],"active":False}
    a=max(1,min(len(days)-2,int(len(days)*.6)));b=max(a+1,min(len(days)-1,int(len(days)*.8)))
    val=[r for r in rows if days[a]<=r["cutoff_utc"][:10]<days[b]]
    test=[r for r in rows if r["cutoff_utc"][:10]>=days[b]]
    first_val=min(utc(r["cutoff_utc"]) for r in val);first_test=min(utc(r["cutoff_utc"]) for r in test)
    train=[r for r in rows if r["cutoff_utc"][:10]<days[a] and utc(r["label_available_utc"])<first_val]
    val=[r for r in val if utc(r["label_available_utc"])<first_test]
    ns=list(map(len,(train,val,test)));out={"status":"insufficient","n":len(rows),"split_n":ns,"active":False}
    if any(n<c[k] for n,k in zip(ns,("minimum_train_games","minimum_validation_games","minimum_test_games"))):return out
    coeff={k:fit_ridge(train,k,c["ridge_lambda"]) for k in ("margin","total")}
    def evaluate(part):
        return {k+"_mae":fmean(abs(predict_ridge(coeff[k],r["x"])-r[k]) for r in part) for k in coeff}
    return dict(out,status="heldout_exploratory_fixed_ridge",coefficients=coeff,validation=evaluate(val),test=evaluate(test),
                note="Fixed ridge, chronological test, not activated or independently validated.")

def coverage(root,ledger,at,cfg):
    from zoneinfo import ZoneInfo
    today=utc(at).astimezone(ZoneInfo("Asia/Shanghai")).date()
    start=today-timedelta(days=cfg["operational_targets"]["coverage_days"]-1)
    days={};p=ledger.rows["prediction"].values()
    for path in sorted((root/"schedules").glob("????-??-??.json")):
        if not start.isoformat()<=path.stem<=today.isoformat():continue
        b=read(path)
        if not b.get("source_url") or b.get("coverage_stale"):days[path.stem]={"status":"unknown"};continue
        ids=set();covered=set();verified=set();reviewed=set()
        for g in b["games"].values():
            if g.get("disposition") or any(x in g.get("status_text","").lower() for x in ("postpon","cancel","suspend")):continue
            gid=g["game_id"];r=ledger.rows["result"].get(gid)
            tip=utc(r[0]["actual_tipoff_utc"] if r else g["scheduled_tipoff_utc"])
            if tip>utc(at):continue
            ids.add(gid)
            versions=[d["prediction_id"] for d,s in p if d["game_id"]==gid and d.get("research",{}).get("variant","production")=="production" and utc(s)<tip]
            if versions:covered.add(gid)
            if versions and r:
                verified.add(gid)
                if all(v in ledger.rows["review"] and utc(ledger.rows["review"][v][1])-utc(r[1])<=timedelta(hours=24) for v in versions):reviewed.add(gid)
        days[path.stem]={"status":"indexed","started":len(ids),"covered":len(covered),"verified_predicted":len(verified),"reviewed_within24h":len(reviewed)}
    totals={k:sum(d.get(k,0) for d in days.values()) for k in ("started","covered","verified_predicted","reviewed_within24h")}
    return {"window_start":start.isoformat(),"window_end":today.isoformat(),"days":days,"totals":totals,
            "prediction_coverage":totals["covered"]/totals["started"] if totals["started"] else None,
            "review_coverage_of_verified":totals["reviewed_within24h"]/totals["verified_predicted"] if totals["verified_predicted"] else None,
            "note":"For games without admitted result uses scheduled tip, provisional; absent/stale days not silently counted as zero."}

def remote_seen(root,path):
    # FETCH_HEAD is fetched by cloud workflows before rebuild. Exact remote bytes must already exist.
    try:
        raw=subprocess.check_output(["git","show","FETCH_HEAD:"+path.relative_to(root).as_posix()],cwd=root,stderr=subprocess.DEVNULL,timeout=5)
        return raw==path.read_bytes()
    except (OSError,subprocess.SubprocessError):return False

def prospective(root,ledger,books,at,cfg,previews):
    # Only official, fresh schedule windows; archive independent baselines, never AI predictions.
    base=root/"warehouse/quant_forecasts"; receipts=root/"warehouse/quant_receipts"
    for path in sorted(base.glob("*/*.json")):
        d=read(path);rp=receipts/path.parent.name/path.name
        if not rp.exists() and utc(at)<utc(d["scheduled_tipoff_utc"]) and remote_seen(root,path):
            save(rp,{"forecast_sha256":digest(path.read_bytes()),"remote_readback_at_utc":at,"source_path":path.relative_to(root).as_posix()},True)
    for gid,v in previews.items():
        g=v["fixture"];tip=utc(g["scheduled_tipoff_utc"])
        if not 0<(tip-utc(at)).total_seconds()<=cfg["prospective"]["window_minutes"]*60:continue
        if not any(b.get("source_url") and not b.get("coverage_stale") and gid in b["games"] and b.get("retrieved_at_utc") and timedelta(0)<=utc(at)-utc(b["retrieved_at_utc"])<=timedelta(hours=1) for b in books.values()):continue
        if not any(v["models"].values()):continue
        # One initial independent forecast per game; no retrospective replacement.
        if list((base/gid).glob("*.json")):continue
        d={"version":cfg["version"],"game_id":gid,"home_team":g["home_team"],"away_team":g["away_team"],
           "scheduled_tipoff_utc":g["scheduled_tipoff_utc"],"created_at_utc":at,"data_cutoff_utc":at,"models":v["models"],
           "packet":v.get("packet"),"history_result_ids":v["history_result_ids"],"mode":"research_only"}
        if v.get(ROTATION):
            d[ROTATION] = v[ROTATION]
        save(base/gid/(digest(encode(d))+".json"),d,True)
    cards=defaultdict(list);counts=Counter()
    for path in sorted(base.glob("*/*.json")):
        d=read(path);counts["archived"]+=1;rp=receipts/path.parent.name/path.name
        if not rp.exists():counts["unconfirmed"]+=1;continue
        receipt=read(rp)
        require(digest(path.read_bytes())==path.stem==receipt["forecast_sha256"],"Quant archive digest mismatch")
        r=ledger.rows["result"].get(d["game_id"])
        if not r:counts["awaiting_result"]+=1;continue
        result,known=r
        if not (utc(d["created_at_utc"])<=utc(receipt["remote_readback_at_utc"])<utc(result["actual_tipoff_utc"]) and utc(known)<=utc(at)
                and (d["home_team"],d["away_team"])==(result["home_team"],result["away_team"])):
            counts["ineligible"]+=1;continue
        counts["scored_games"]+=1
        h,a=result["final_score"]["home"],result["final_score"]["away"];y=int(h>a)
        for name,v in d["models"].items():
            if v is None:continue
            cards[name].append({"game_id":d["game_id"],"brier":(v["home_probability"]-y)**2,"log_loss":loss(v["home_probability"],y),
                                "margin_error":None if v["margin"] is None else abs(v["margin"]-h+a),
                                "total_error":None if v["total"] is None else abs(v["total"]-h-a)})
    return {"counts":dict(counts),"models":{k:{"n":len(v),"games":v,**{m:fmean(x[m] for x in v if x[m] is not None) if any(x[m] is not None for x in v) else None for m in ("brier","log_loss","margin_error","total_error")}} for k,v in cards.items()},
            "note":"Remote readback before actual opening jump required. No preview or retroactive result scores."}

def build(root,ledger,books,at,archive=False):
    cfg=read(root/"config/quantitative.json")
    mart=game_mart(ledger,at);save(root/"reports/quantitative/game_mart.json",mart)
    rows=historical_features(ledger,at,cfg);training=train_report(rows,cfg)
    index=read(root/"warehouse/index.json") if (root/"warehouse/index.json").exists() else {}
    from opponent_strength import preview, NAME
    from form_signal import KEY, preview as form_preview
    previews={};snapshot_cache={}
    ext_path=root/"reports/quantitative/external_benchmark.json"
    ext_cfg_path=root/"config/external_benchmark.json"
    ext=read(ext_path) if ext_path.exists() and ext_cfg_path.exists() else None
    ext_cfg=read(ext_cfg_path) if ext is not None else None
    from external_benchmark import match as match_external
    for b in books.values():
        if not b.get("source_url") or b.get("coverage_stale"):continue
        for g in b["games"].values():
            gid=g["game_id"]
            if utc(g["scheduled_tipoff_utc"])<=utc(at) or g.get("status_code") in (2,3) or g.get("disposition") or gid in ledger.rows["result"]:continue
            past=past_results(ledger,at,gid);pr=index.get("packets",{}).get(gid)
            try:e,reason=efficiency(root,pr,g,at,cfg)
            except (ValueError,TypeError,KeyError,OSError) as exc:e,reason=None,"packet_rejected:"+str(exc)[:120]
            eh=efficiency_hca(e,g,cfg)
            ridge, ridge_status = None, reason
            if e is not None:
                try:
                    ridge,ridge_status = preview(root,pr,g,at,cfg,snapshot_cache)
                except (ArithmeticError,ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
                    ridge_status = "rejected:"+str(exc)[:120]
            form, form_status = {}, reason
            if e is not None:
                try:
                    form,form_status = form_preview(root,pr,g,at,cfg,snapshot_cache)
                except (ArithmeticError,ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
                    form_status = "rejected:"+str(exc)[:120]
            rotations, rotation_status = None,reason
            if e is not None:
                try:
                    rotations,rotation_status = rotation_preview(root,pr,g,at,cfg,snapshot_cache)
                except (ArithmeticError,ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
                    rotation_status = "rejected:"+str(exc)[:120]
            try:el,elo_reason=season_elo_baseline(root,pr,g,past,at,cfg,snapshot_cache)
            except (ValueError,TypeError,KeyError,OSError) as exc:el,elo_reason=None,"elo_rejected:"+str(exc)[:120]
            external=match_external(ext,g,at,ext_cfg) if ext is not None else None
            previews[gid]={"fixture":{k:g[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc")},
                           "opponent_ridge_status":ridge_status,
                           "form_status":form_status,
                           ROTATION:rotations,"rotation_status":rotation_status,
                           "models":{**form,NAME:ridge,"elo":el,"efficiency":e,"efficiency_hca":eh,"clutch_publisher_benchmark":external},
                           "efficiency_status":reason,"elo_status":elo_reason,
                           "packet":pr,"history_result_ids":[r["game_id"] for r,_ in past],
                           "status":"unvalidated_preview"}
    inventory=root/"reports/warehouse/free_source_engine.json"
    source=read(inventory)["summary"] if inventory.exists() else {}
    pro=prospective(root,ledger,books,at,cfg,previews) if archive else {"note":"Preview only; no admission."}
    report={"version":cfg["version"],"as_of_utc":at,"mode":"research_only","mart_counts":mart["counts"],"historical_summary_games":index.get("paired_games",0),
            "training":training,"upcoming_previews":previews,"prospective":pro,"operations":coverage(root,ledger,at,cfg),"free_source_status":source,
            "limitations":["No production AI rule changes or automatic model selection.","Aggregate snapshot not used for historical training. Fixed baseline parameters uncalibrated.",
                           "Elo uses full pre-cutoff warehouse season game logs plus post-cutoff admitted official results when a fresh packet is available; falls back to admitted results otherwise.","Third-party approval required before recurring payload access."]}
    # Only expose a replay belonging to the active warehouse snapshot.
    current = Path(index.get("snapshot") or "").stem
    if current in snapshot_cache and NAME in snapshot_cache[current]:
        obj = snapshot_cache[current][NAME]
        report["opponent_ridge_replay"] = {"snapshot_sha256":current,
            "status":obj.get("status"),"cutoff_exclusive":obj.get("cutoff_exclusive"),
            "venue_exclusions":obj.get("unresolved_venue"),"replay":obj.get("replay")}
    if current in snapshot_cache and KEY in snapshot_cache[current]:
        obj = snapshot_cache[current][KEY]
        report[KEY] = {"snapshot_sha256":current,**{k:v for k,v in obj.items() if k!="profiles"}}
    if current in snapshot_cache and ROTATION in snapshot_cache[current]:
        obj = snapshot_cache[current][ROTATION]
        report[ROTATION] = {"snapshot_sha256":current,**{k:v for k,v in obj.items() if k!="teams"}}
    hist=root/"reports/historical/latest.json"
    if hist.exists():
        v=read(hist);report["historical_training_lane"]={"report":"reports/historical/latest.json","checked_at_utc":v["checked_at_utc"],"admitted_games":v["admitted_history_games"],"training_status":v["training"]["status"],"active":False}
    save(root/"reports/quantitative/latest.json",report);return report

def main():
    p=argparse.ArgumentParser();p.add_argument("--team");p.add_argument("--opponent");p.add_argument("--as-of");a=p.parse_args()
    ledger=Ledger().load();at=a.as_of or now()
    if a.team:
        rows=[r for r in game_mart(ledger,at)["team_games"] if r["team"]==a.team and (not a.opponent or r["opponent"]==a.opponent)]
        print(encode({"rows":rows,"n":len(rows),"as_of":at}).decode());return
    from reindex_courtside import rebuild
    rebuild()
    print(encode(read(PROJECT/"reports/quantitative/latest.json")).decode())
if __name__=="__main__":main()
