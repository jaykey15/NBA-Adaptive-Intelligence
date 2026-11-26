"""Read-only paired prompt evaluation; metadata checks, not receipt authentication."""
import argparse
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean
from evaluation import loss, paired_delta
from forecast_coherence import check_forecast

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config/prompt_refactor_pair.json").read_text(encoding="utf-8"))
METRICS = ("brier", "log_loss", "margin_mae", "total_mae",
           "unsupported_adjustments_per_game", "tactical_omission_rate", "wall_seconds", "total_tokens")

def stamp(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        raise ValueError("UTC timestamp required")
    return datetime.fromisoformat(s[:-1] + "+00:00")

def number(x, low=0, high=math.inf):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and low <= x <= high

def digest(x):
    return isinstance(x,str) and len(x)==64 and all(c in "0123456789abcdef" for c in x)

def integer(x):
    return isinstance(x,int) and not isinstance(x,bool) and x>=0

def arm_errors(g, a, label, packet):
    if not isinstance(a, dict) or a.get("status")!="complete":
        return ["missing_or_failed"]
    errors=[]
    if a.get("prompt_commit")!=CONFIG[label+"_commit"]: errors.append("prompt_pin")
    for key in ("model","budget_sha256","common_runtime_commit"):
        if not packet.get(key) or a.get(key)!=packet[key]: errors.append(key)
    if not digest(g.get("evidence_sha256")) or a.get("evidence_sha256")!=g.get("evidence_sha256"): errors.append("evidence_pin")
    if not a.get("run_id") or a.get("isolated") is not True or a.get("receipt_verified") is not True or g.get("provenance_verified") is not True: errors.append("attestation")
    try:
        tip=stamp(g["actual_tipoff_utc"]); scheduled=stamp(g["scheduled_tipoff_utc"]); cutoff=stamp(g["cutoff_utc"])
        retrieved=stamp(g["evidence_latest_retrieved_utc"]); frozen=stamp(g["evidence_frozen_utc"])
        start=stamp(a["start_utc"]); finish=stamp(a["finish_utc"]); readback=stamp(a["readback_utc"])
        if not (scheduled-timedelta(minutes=120)<=cutoff<scheduled and retrieved<=cutoff<=frozen<=start<=finish<=readback<tip):
            errors.append("time_order")
    except (KeyError,TypeError,ValueError):
        errors.append("time_missing_or_invalid")
    f=a.get("forecast")
    if not isinstance(f,dict) or not all(number(f.get(k),-math.inf if k=="projected_margin" else 0,1 if "probability" in k else math.inf) for k in ("projected_home_score","projected_away_score","projected_margin","projected_total","home_win_probability","away_win_probability")):
        errors.append("forecast_missing_or_invalid")
    else:
        c=check_forecast(f)
        if c["errors"]: errors.append("forecast_inconsistent")
    return errors

def reviewed_pair(a,b):
    ra,rb=a.get("review"),b.get("review")
    if not all(isinstance(r,dict) and r.get("blind_review_verified") is True and digest(r.get("reference_sha256")) and integer(r.get("unsupported_adjustments")) and isinstance(r.get("items"),dict) for r in (ra,rb)):
        return {}
    if ra["reference_sha256"]!=rb["reference_sha256"] or set(ra["items"])!=set(rb["items"]): return {}
    vals=("adequate","omitted","unknown")
    if any(v not in vals for r in (ra,rb) for v in r["items"].values()): return {}
    common=[k for k in ra["items"] if ra["items"][k]!="unknown" and rb["items"][k]!="unknown"]
    out={"unsupported_adjustments_per_game":(ra["unsupported_adjustments"],rb["unsupported_adjustments"]),
         "reference_items":len(ra["items"]),"common_assessable_items":len(common)}
    if common: out["tactical_omission_rate"]=tuple(sum(r["items"][k]=="omitted" for k in common)/len(common) for r in (ra,rb))
    return out

def evaluate(packet):
    if packet.get("phase") not in ("warmup","main"): raise ValueError("phase")
    if not packet.get("activation_receipt") or not packet.get("model") or not digest(packet.get("budget_sha256")) or packet.get("common_runtime_commit")!=CONFIG["A_commit"]: raise ValueError("activation metadata missing")
    rows=packet.get("games")
    if not isinstance(rows,list): raise ValueError("games array")
    ids=[g.get("game_id") for g in rows]
    if not all(isinstance(x,str) and x for x in ids) or len(set(ids))!=len(ids): raise ValueError("duplicate or missing game_id")
    collected={m:[] for m in METRICS}
    valid={"A":0,"B":0}; pairs=0; scored=0; details=[]; refs=assessable=0
    for g in rows:
        arms=g.get("arms") or {}; a,b=arms.get("A"),arms.get("B")
        errors={k:arm_errors(g,arms.get(k),k,packet) for k in ("A","B")}
        if isinstance(a,dict) and isinstance(b,dict) and a.get("run_id") and a.get("run_id")==b.get("run_id"):
            errors["A"].append("shared_run");errors["B"].append("shared_run")
        for k in valid: valid[k]+=int(not errors[k])
        details.append({"game_id":g["game_id"],"errors":errors})
        if any(errors.values()): continue
        pairs+=1; day=g["actual_tipoff_utc"][:10]
        def add(k,x,y): collected[k].append((day,x,y))
        add("wall_seconds",*((stamp(x["finish_utc"])-stamp(x["start_utc"])).total_seconds() for x in (a,b)))
        if all(integer(x.get("total_tokens")) for x in (a,b)): add("total_tokens",a["total_tokens"],b["total_tokens"])
        review=reviewed_pair(a,b)
        if review:
            refs+=review["reference_items"];assessable+=review["common_assessable_items"]
            for k in ("unsupported_adjustments_per_game","tactical_omission_rate"):
                if k in review: add(k,*review[k])
        f=g.get("final_score")
        if g.get("final_verified") is not True or not isinstance(f,dict) or not all(integer(f.get(k)) for k in ("home","away")) or f["home"]==f["away"]: continue
        scored+=1; margin=f["home"]-f["away"];total=f["home"]+f["away"];y=int(margin>0)
        fa,fb=a["forecast"],b["forecast"]
        add("brier",*((x["home_win_probability"]-y)**2 for x in (fa,fb)))
        add("log_loss",*(loss(x["home_win_probability"],y) for x in (fa,fb)))
        add("margin_mae",*(abs(x["projected_margin"]-margin) for x in (fa,fb)))
        add("total_mae",*(abs(x["projected_total"]-total) for x in (fa,fb)))
    n=len(rows); coverage={k:v/n if n else None for k,v in {**valid,"pair":pairs}.items()}
    metrics={}
    for k,v in collected.items():
        metrics[k]={"n":len(v),"A":fmean(x[1] for x in v) if v else None,"B":fmean(x[2] for x in v) if v else None,"delta_B_minus_A":paired_delta([(d,b-a) for d,a,b in v])}
    return {"phase":packet["phase"],"enrolled_started_games":n,"valid_arms":valid,"valid_pairs":pairs,"scored_pairs":scored,"coverage":coverage,"coverage_gate":bool(n and all(v>=.95 for v in coverage.values())),"metrics":metrics,"reference_items":refs,"common_assessable_items":assessable,"details":details,"scope":"metadata/arithmetic only; activation, receipts, schedule, reviews, model and usage require external verification; no promotion decision"}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet")
    args=parser.parse_args()
    print(json.dumps(evaluate(json.loads(Path(args.packet).read_text(encoding="utf-8"))),ensure_ascii=False,indent=2,allow_nan=False))
