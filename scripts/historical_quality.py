"""Quality acceptance for isolated authorized basketball research.
No advanced data download. No market joins, no real-money use.
"""
import hashlib,json,re,random
from collections import Counter,defaultdict
from datetime import date
from statistics import fmean
from records import PROJECT,read,require,now,encode,utc
from quantitative import save
from pace_efficiency import target,chronological
from evaluation import paired_delta

TEAMS=set("ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split())
def canonical_digest(x):return hashlib.sha256(encode(x)).hexdigest()
def identity(g):
    require(type(g["season"]) is int and str(g["id"])[:5]=="002"+str(g["season"])[-2:] and re.fullmatch(r"\d{10}",g["id"]),"Invalid NBA regular-season identity")
    require(g["home"] in TEAMS and g["away"] in TEAMS and g["home"]!=g["away"],"Invalid team identity")
    d=date.fromisoformat(g["day"])
    require(date(g["season"],9,1)<=d<=date(g["season"]+1,5,31),"Date outside season")
# Explicit convention for the box-based estimator, not exact official possessions.
BOX_SCOPE={"fga":"player_box_sum","rebounds":"player_box_sum","tov":"team_total_including_nonplayer","duration":"verified_game_clock_minutes"}
def validate_box_scope(g):
    require(g.get("stat_scope")==BOX_SCOPE,"Missing or incompatible statistical definitions")

def full_quality(games,c):
    errors=Counter();seen=set();daily=set();counts=Counter();team_counts=Counter();ots=Counter();valid=[]
    for g in games:
        try:
            identity(g);validate_box_scope(g);y=g["season"]
            require(y in c["expected_seasons"],"Unexpected season")
            require(g["id"] not in seen,"Duplicate game ID");seen.add(g["id"])
            for t in (g["home"],g["away"]):
                k=(g["day"],t);require(k not in daily,"Duplicate team/date");daily.add(k)
            require(type(g["duration_minutes"]) is int and 48<=g["duration_minutes"]<=78 and (g["duration_minutes"]-48)%5==0,"Missing/invalid duration")
            for side in ("home","away"):
                b=g[side+"_box"]
                require(all(type(b[k]) is int and b[k]>=0 for k in c["required_fields"]),"Missing/noninteger box value")
                require(b["fg3m"]<=b["fg3a"]<=b["fga"] and b["fgm"]-b["fg3m"]<=b["fga"]-b["fg3a"],"Three/two-point shooting mismatch")
            require(g["home_box"]["pts"]!=g["away_box"]["pts"],"Tied final score")
            t=target(g)
            require(all(v is not None for k in ("home_four_factors","away_four_factors") for v in t[k].values()),"Undefined four factors")
            valid.append(g);counts[y]+=1
            for t in (g["home"],g["away"]):team_counts[(y,t)]+=1
            if g["duration_minutes"]>48:ots[y]+=1
        except (KeyError,TypeError,ValueError,OverflowError) as e:errors[str(e)[:100]]+=1
    coverage={}
    for y in c["expected_seasons"]:
        d={t:team_counts[y,t] for t in sorted(TEAMS)}
        coverage[str(y)]={"valid_games":counts[y],"overtime_games":ots[y],"teams":sum(n>0 for n in d.values()),"min_team_games":min(d.values()),"max_team_games":max(d.values()),"complete":counts[y]==c["games_per_season"] and len(d)==c["teams_per_season"] and all(n==c["games_per_team"] for n in d.values())}
    return {"input_games":len(games),"valid_games":len(valid),"errors":dict(errors),"coverage":coverage,"passed":not errors and all(x["complete"] for x in coverage.values())}

def sample_plan(games,c,seed):
    rng=random.Random(seed);out=[];used=set()
    for y in c["expected_seasons"]:
        pop=sorted((g for g in games if g["season"]==y),key=lambda x:x["id"])
        require(len(pop)>=c["random_per_season"],"Insufficient season population")
        for g in rng.sample(pop,c["random_per_season"]):
            out.append({"id":g["id"],"stratum":str(y)});used.add(g["id"])
    ot=sorted((g for g in games if g["duration_minutes"]>48 and g["id"] not in used),key=lambda x:x["id"])
    require(len(ot)>=c["extra_overtime"],"Insufficient independent overtime sample")
    for g in rng.sample(ot,c["extra_overtime"]):out.append({"id":g["id"],"stratum":"extra_overtime"})
    return out

def official_reference(g,ref,fields):
    """Check provenance structure; PDF contents and digest require independent human verification."""
    validate_box_scope(g);validate_box_scope(ref)
    require(ref["id"]==g["id"],"Reference identity mismatch")
    require(ref.get("reference_kind")=="official_final_box_pdf","Official FINAL BOX PDF required for total turnovers")
    from urllib.parse import urlsplit
    pdf=urlsplit(ref["source_url"]);identity_url=urlsplit(ref["identity_url"])
    stamp=date.fromisoformat(ref["day"]).strftime("%Y%m%d")
    require(pdf.scheme=="https" and pdf.netloc=="statsdmz.nba.com"
            and re.fullmatch(r"/pdfs/"+stamp+r"/"+stamp+r"_[A-Za-z0-9_-]+\.pdf",pdf.path)
            and not pdf.query and not pdf.fragment,"Invalid official FINAL BOX PDF URL/date")
    require(identity_url.scheme=="https" and identity_url.netloc=="www.nba.com"
            and re.match(r"^/(game|stats/game)/",identity_url.path)
            and re.search(r"(?<!\d)"+re.escape(g["id"])+r"(?!\d)",identity_url.path),
            "Official game identity URL required")
    require(re.fullmatch(r"[0-9a-f]{64}",ref["pdf_sha256"]),"Verified PDF digest required")
    require(isinstance(ref["evidence_location"],str) and ref["evidence_location"].strip(),"FINAL BOX evidence locator required")
    require(utc(ref["retrieved_at_utc"])<=utc(now()),"Future reference time")
    require(utc(ref["retrieved_at_utc"]).date()>=date.fromisoformat(ref["day"]),"Reference predates game")
    require(ref["verification_status"]=="verified_official_final_box_pdf","Reference verification missing")
    ot=ref["overtime_periods"];mins=ref["team_minutes"]
    require(type(ot) is int and 0<=ot<=6 and type(mins["home"]) is int and type(mins["away"]) is int
            and mins["home"]==mins["away"]==240+25*ot and ref["duration_minutes"]==48+5*ot,
            "Official team minutes/overtime/duration inconsistent")
    require(g.get("venue_type") in ("home_court","neutral") and ref.get("venue_type") in ("home_court","neutral"),"Verified venue type required")
    keys=("season","day","home","away","duration_minutes","venue_type")
    diff=[k for k in keys if g.get(k)!=ref.get(k)]
    for side in ("home","away"):
        for k in fields:
            if g[side+"_box"].get(k)!=ref[side+"_box"].get(k) or ref[side+"_box"].get(k) is None:diff.append(side+"_box."+k)
    return diff

def reconcile(games,plan,references,c):
    by={g["id"]:g for g in games}
    require(len({x["id"] for x in plan})==len(plan),"Duplicate sample selection")
    require(len({x["id"] for x in references})==len(references),"Duplicate official reference")
    ref={g["id"]:g for g in references};results=[];mismatch=Counter()
    require(set(ref)<=set(x["id"] for x in plan),"Reference outside preregistered sample")
    for x in plan:
        k=x["id"]
        if k not in ref:results.append(dict(x,status="missing_reference"));continue
        try:
            diff=official_reference(by[k],ref[k],c["required_fields"])
            mismatch.update(diff);results.append(dict(x,status="mismatch" if diff else "matched",mismatched_fields=diff))
        except (ValueError,KeyError,TypeError) as e:results.append(dict(x,status="invalid_reference",reason=str(e)[:120]))
    counts=Counter(x["status"] for x in results)
    return {"requested":len(plan),"counts":dict(counts),"mismatch_fields":dict(mismatch),"sample_receipts":results,"passed":len(plan)>0 and counts["matched"]==len(plan)}

def advanced_accept(games,references,c,seed,approval,asset_sha256,reference_sha256):
    # approval must come from checked-in exact registry, not from data content.
    require(approval.get("status")=="approved_private_noncommercial_ml" and approval.get("asset_sha256")==asset_sha256 and approval.get("reference_sha256")==reference_sha256 and approval.get("license_evidence_url") and approval.get("upstream_scope_evidence_url"),"No exact research scope")
    require(canonical_digest(games)==asset_sha256 and canonical_digest(references)==reference_sha256,"Input digest mismatch")
    qa=full_quality(games,c)
    if not qa["passed"]:return {"status":"full_quality_failed","quality":qa,"training_allowed":False}
    plan=sample_plan(games,c,seed);a=reconcile(games,plan,references,c)
    return {"status":"quality_passed" if a["passed"] else "sample_reconciliation_failed","quality":qa,"sample":a,"training_allowed":a["passed"],"note":"Reference evidence must be separately verified; URL validation does not prove page contents."}

def model_evaluation(games,protocol,minimum):
    # Called only after separately verified scope and quality. Last season is held out
    # from protocol selection, rolling prior dates update the fixed model.
    last=max(g["season"] for g in games);ids={g["id"] for g in games if g["season"]==last}
    rows=[x for x in chronological(games,protocol) if x["id"] in ids]
    require(len(rows)>=minimum,"Insufficient last-season evaluation")
    fields=("pace","home_ppp","away_ppp","regulation_equivalent_total");names=tuple(rows[0]["errors"])
    return {"evaluation_season":last,"n":len(rows),"metrics":{m:{k+"_mae":fmean(x["errors"][m][k] for x in rows) for k in fields} for m in names},
            "adjusted_minus_raw":{k:paired_delta([(x["day"],x["errors"]["opponent_adjusted_team_effects"][k]-x["errors"]["raw_team_average"][k]) for x in rows]) for k in fields},
            "note":"Rolling historical evaluation; previously inspected seasons not independent proof; no actual regulation score for overtime games."}

def readiness(root=PROJECT):
    c=read(root/"config/historical_quality_v1862.json");reg=read(root/c["advanced"]["registry"])
    out={"version":c["version"],"checked_at_utc":now(),"mode":c["mode"],"advanced_status":"blocked_no_approved_assets" if not reg["approved_assets"] else "approved_scope_requires_separate_input_and_official_reconciliation","candidate_assets":len(reg["assets"]),"approved_assets":len(reg["approved_assets"]),"advanced_payloads_downloaded":0,"advanced_sample_matches":0,"advanced_training_games":0,"production_active":False,"sample_protocol":{"seed":c["seed"],"random_per_season":c["advanced"]["random_per_season"],"extra_overtime":c["advanced"]["extra_overtime"],"target":len(c["advanced"]["expected_seasons"])*c["advanced"]["random_per_season"]+c["advanced"]["extra_overtime"]}}
    save(root/"reports/quantitative/historical_quality_v1862.json",out);return out

def score_sample(root=PROJECT):
    # One-time existing scope only; save no scores or source rows. Plan generated from exact pinned data.
    from no_key_historical import load_asset
    c=read(root/"config/historical_quality_v1862.json");sd=read(root/"config/no_key_historical.json");p=read(root/"config/historical_training.json")
    require(sd["source_review"]["decision"]=="bounded_static_research_only" and c["score_audit"]["mode"]=="one_time_existing_pinned_score_facts_only","Existing score scope missing")
    path=root/"reports/historical/score_quality_sample_v1862.json"
    if path.exists():return read(path)
    rng=random.Random(c["seed"]);out={"version":c["version"],"created_at_utc":now(),"status":"sample_keys_selected_only","scope":c["score_audit"]["scope"],"seed":c["seed"],"seasons":{},"sample":[],"raw_score_rows_persisted":0}
    for a in sd["team_assets"]:
        g,v=load_asset(a,sd["limits"],p);require(v["complete"],"Incomplete score season")
        population=sorted(g,key=lambda x:x["source_id"])
        out["seasons"][str(a["season"])]={"complete":v["complete"],"games":len(g),"sha256":a["sha256"],"unknown_venue":sum(not x.get("venue_known",True) for x in g)}
        for x in rng.sample(population,c["score_audit"]["random_per_season"]):
            out["sample"].append({"game_id":x["source_id"].split(":")[-1],"season":a["season"],"day":x["date"],"home":x["home"] if x.get("venue_known",True) else None,"away":x["away"] if x.get("venue_known",True) else None})
    # Save only audit identifiers; no source score values. Freeze sample before reference review.
    save(path,out);return out

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--score-sample",action="store_true");a=p.parse_args()
    print(json.dumps(score_sample() if a.score_sample else readiness()))
