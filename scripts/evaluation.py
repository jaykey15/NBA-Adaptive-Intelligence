"""Point-in-time evaluation, paired comparisons and held-out calibration. Standard library only."""
from collections import defaultdict
from datetime import timedelta
from math import exp, log, sqrt
from pathlib import Path
from random import Random
from statistics import NormalDist, fmean
from records import utc, require


def stat(values):
    values = [x for x in values if x is not None]
    return {"n":len(values),"value":fmean(values) if values else None}


def loss(p,y):
    p = min(1-1e-15,max(1e-15,p))
    return -log(p if y else 1-p)


def metrics(rows):
    ps = [(r["probability"],r["home_win"]) for r in rows if r["probability"] is not None]
    bins = defaultdict(list)
    for p,y in ps:
        bins[min(9,int(10*p))].append(p-y)
    out = {"log_loss":stat([loss(p,y) for p,y in ps]),"brier":stat([(p-y)**2 for p,y in ps]),
           "ece_10_equal_width":{"n":len(ps),"value":sum(abs(sum(v)) for v in bins.values())/len(ps) if ps else None},
           "score_interval_coverage":stat([float(hit) for row in rows for hit in row["score_interval_hits"].values()]),
           "player_interval_coverage":stat([float(s["covered"]) for row in rows for s in row["player_scores"]])}
    out["accuracy"] = stat([int((p>.5)==bool(y)) for p,y in ps if p!=.5])
    for k in ("margin","total"):
        errs = [r[k+"_error"] for r in rows if r[k+"_error"] is not None]
        m = stat([v*v for v in errs])
        out[k+"_mae"] = stat([abs(v) for v in errs])
        out[k+"_rmse"] = {"n":m["n"],"value":sqrt(m["value"]) if errs else None}
    return out


def paired_delta(differences):
    """Percentile bootstrap over dates. Negative means lower loss for the proposed model."""
    by_day = defaultdict(list)
    for day,x in differences:
        by_day[day].append(x)
    groups = list(by_day.values())
    vals = [x for group in groups for x in group]
    out = dict(stat(vals),days=len(groups),ci95=None)
    if len(groups)>=2:
        rng = Random(419)
        samples = []
        for _ in range(1000):
            draw = rng.choices(groups,k=len(groups))
            samples.append(sum(map(sum,draw))/sum(map(len,draw)))
        samples.sort()
        out["ci95"] = [samples[24],samples[974]]
    return out


def baselines(ledger,p,snapshot_cache=None):
    cutoff = utc(p["data_cutoff_utc"])
    past = sorted((utc(r["actual_tipoff_utc"]),r["game_id"],r) for r,stamp in ledger.rows["result"].values()
                  if utc(stamp)<=cutoff and utc(r["final_at_utc"])<=cutoff and r["game_id"]!=p["game_id"])
    wins = sum(int(r["final_score"]["home"]>r["final_score"]["away"]) for _,__,r in past)
    h,a = p["home_team"],p["away_team"]
    def legacy_ledger_elo():
        ratings = defaultdict(lambda:1500.)
        for _,__,r in past:
            rh,ra = r["home_team"],r["away_team"]
            y = int(r["final_score"]["home"]>r["final_score"]["away"])
            expected = 1/(1+10**((ratings[ra]-ratings[rh]-60)/400))
            update = 20*(y-expected)
            ratings[rh] += update
            ratings[ra] -= update
        return 1/(1+10**((ratings[a]-ratings[h]-60)/400)) if h in ratings and a in ratings else None
    root = getattr(ledger,"root",None)
    use_quant = bool(root is not None and not getattr(ledger,"synthetic",False) and not p.get("synthetic")
                     and (Path(root)/"config/quantitative.json").is_file())
    packet_ref = None
    cfg = None
    g = None
    elo = None
    has_season_elo = False
    if use_quant:
        from records import read
        from warehouse import ROOT_URL
        from quantitative import season_elo_baseline, efficiency as packet_efficiency
        root_path = Path(root)
        cfg = snapshot_cache.get("_quant_cfg") if snapshot_cache is not None else None
        if cfg is None:
            cfg = read(root_path/"config/quantitative.json")
            if snapshot_cache is not None:
                snapshot_cache["_quant_cfg"] = cfg
        prefix = f"{ROOT_URL}match_packets/{p['game_id']}/"
        for ref in p.get("source_references",[]):
            url = str(ref.get("url",""))
            if ref.get("source_id")=="PACKET" and url.startswith(prefix) and url.endswith(".json"):
                sha = url[len(prefix):-5]
                rel = f"match_packets/{p['game_id']}/{sha}.json"
                if (root_path/rel).is_file():
                    packet_ref = {"path":rel,"sha256":sha}
                break
        g = {k:p[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc")}
        if packet_ref is not None:
            past_pairs = [(r,ledger.rows["result"][gid][1]) for _,gid,r in past if not r.get("synthetic")]
            try:
                el_obj,el_status = season_elo_baseline(root_path,packet_ref,g,past_pairs,p["data_cutoff_utc"],cfg,snapshot_cache)
                if el_status=="available_season_elo" and el_obj is not None:
                    elo = el_obj["home_probability"]
                    has_season_elo = True
            except (ValueError,TypeError,KeyError,OSError):
                elo = None
    if elo is None:
        # Preserve non-retroactive historical ledger Elo for pre-PR#44 snapshots lacking derived_season_elo.
        elo = legacy_ledger_elo()
    form = p["team_form"]
    home,away = form["home"]["season"],form["away"]["season"]
    efficiency = None
    if home and away and all(row[k] is not None for row in (home,away) for k in ("off_rating","def_rating","pace")):
        pace = (home["pace"]+away["pace"])/2
        margin = (home["off_rating"]+away["def_rating"]-away["off_rating"]-home["def_rating"])*pace/200
        efficiency = NormalDist().cdf(margin/13)
    elif has_season_elo and packet_ref is not None:
        try:
            eff_obj,_ = packet_efficiency(Path(root),packet_ref,g,p["data_cutoff_utc"],cfg)
            efficiency = eff_obj["home_probability"] if eff_obj is not None else None
        except (ValueError,TypeError,KeyError,OSError):
            efficiency = None
    quote = p.get("research",{}).get("two_way_odds")
    market = None
    if quote and utc(quote["observed_at_utc"])<=cutoff:
        h_imp,a_imp = 1/quote["home_decimal"],1/quote["away_decimal"]
        market = h_imp/(h_imp+a_imp)
    return {"historical_home_rate":wins/len(past) if past else None,"elo":elo,"efficiency":efficiency,"market_devig":market}


def calibrate(rows,minimum=(60,20,20)):
    """Fit temperature on training data only. Hold out two successive periods and purge delayed outcomes."""
    rows = sorted((r for r in rows if r["probability"] is not None),key=lambda r:(r["tip"],r["game_id"]))
    groups = sorted({r["tip"][:10] for r in rows})
    if len(groups)<3:
        return {"status":"insufficient","n":len(rows),"active":False}
    a = max(1,min(len(groups)-2,int(.60*len(groups))))
    b = max(a+1,min(len(groups)-1,int(.80*len(groups))))
    first,second = groups[a],groups[b]
    val = [r for r in rows if first<=r["tip"][:10]<second]
    test = [r for r in rows if r["tip"][:10]>=second]
    train = [r for r in rows if r["tip"][:10]<first and utc(r["result_known"])<min(utc(x["cutoff"]) for x in val+test)]
    val = [r for r in val if utc(r["result_known"])<min(utc(x["cutoff"]) for x in test)]
    counts = [len(v) for v in (train,val,test)]
    info = {"active":False,"n":len(rows),"split_n":counts,"validation_start":first,"test_start":second}
    if any(n<m for n,m in zip(counts,minimum)) or any(len({r["home_win"] for r in part})<2 for part in (train,val,test)):
        return dict(info,status="insufficient")
    def transform(p,t):
        p = min(1-1e-12,max(1e-12,p))
        return 1/(1+exp(-log(p/(1-p))/t))
    def avg(part,t):
        return fmean(loss(transform(r["probability"],t),r["home_win"]) for r in part)
    t = min((1,.6,.8,1.25,1.5,2),key=lambda x:avg(train,x))
    delta = paired_delta([(r["tip"][:10],loss(transform(r["probability"],t),r["home_win"])-loss(r["probability"],r["home_win"])) for r in test])
    passes = avg(val,t)<avg(val,1) and delta["ci95"] and delta["ci95"][1]<0
    return dict(info,status="eligible_for_review" if passes else "no_validated_gain",temperature=t,
                validation_raw=avg(val,1),validation_adjusted=avg(val,t),test_delta_logloss=delta)


def evaluate(ledger,asof):
    from analytics import scorecard
    versions = defaultdict(list)
    for p,t in ledger.rows["prediction"].values():
        if utc(t)<=utc(asof) and p.get("research",{}).get("variant","production")=="production":
            versions[p["game_id"]].append((p,t))
    cohorts = {"first":[],"fixed_60m":[],"latest":[],"revised_only":[]}
    pairs = defaultdict(list)
    strata = defaultdict(list)
    conditions = defaultdict(list)
    snapshot_cache = {}
    for r,known in sorted(ledger.rows["result"].values(),key=lambda rt:(rt[0]["actual_tipoff_utc"],rt[0]["game_id"])):
        if utc(known)>utc(asof):
            continue
        valid = sorted((v for v in versions[r["game_id"]] if utc(v[1])<utc(r["actual_tipoff_utc"])),key=lambda v:utc(v[1]))
        if not valid:
            continue
        selected = {"first":valid[0],"latest":valid[-1]}
        fixed = [v for v in valid if utc(v[1])<=utc(v[0]["scheduled_tipoff_utc"])-timedelta(minutes=60)]
        if fixed:
            selected["fixed_60m"] = fixed[-1]
        if len(valid)>1:
            selected["revised_only"] = valid[-1]
        for lane,(p,_) in selected.items():
            c = scorecard(p,r)
            c.update(tip=r["actual_tipoff_utc"],result_known=known,cutoff=p["data_cutoff_utc"])
            cohorts[lane].append(c)
            for name,base in baselines(ledger,p,snapshot_cache).items():
                if base is not None and c["probability"] is not None:
                    pairs[lane,name].append((c,base))
            if lane=="latest":
                flags = p.get("research",{}).get("context_flags",{})
                prob = c["probability"]
                dimensions = dict(flags,system_version=p["system_version"],home=p["home_team"],away=p["away_team"],
                    favorite_side="unknown" if prob is None or prob==.5 else ("home" if prob>.5 else "away"),
                    probability_bin="unknown" if prob is None else min(9,int(prob*10)))
                for k,v in dimensions.items():
                    strata[f"{k}={v}"].append(c)
                review = ledger.rows["review"].get(p["prediction_id"])
                if review and utc(review[1])<=utc(asof):
                    codes = sorted({e["code"] for e in review[0]["errors"]})
                    for k in ("key_absence","home_b2b","away_b2b","pace_band"):
                        conditions[f"{k}={flags.get(k)}"].append((r["game_id"],codes))
    baseline_report = {}
    for lane in cohorts:
        for name in ("historical_home_rate","elo","efficiency","market_devig"):
            samples = pairs[lane,name]
            diffs = [(r["tip"][:10],r["brier"]-(base-r["home_win"])**2) for r,base in samples]
            baseline_report[lane+"/"+name] = {"game_ids":[r["game_id"] for r,_ in samples],"ai_brier":stat([r["brier"] for r,_ in samples]),
                "baseline_brier":stat([(b-r["home_win"])**2 for r,b in samples]),"delta":paired_delta(diffs)}
    by_condition = {}
    for key,group in conditions.items():
        by_condition[key] = {"reviewed":len(group),"errors":{}}
        for code in sorted({e for _,codes in group for e in codes}):
            by_condition[key]["errors"][code] = {"with_error":[g for g,c in group if code in c],
                "reviewed_without_code":[g for g,c in group if code not in c]}
    return {"cohorts":{k:{"games":[r["prediction_id"] for r in rows],"metrics":metrics(rows)} for k,rows in cohorts.items()},
            "paired_baselines":baseline_report,"strata":{k:metrics(rows) for k,rows in strata.items()},
            "error_conditions":by_condition,"calibration_trial":calibrate(cohorts["latest"])}
