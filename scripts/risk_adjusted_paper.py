"""Offline audit of already-computed hypothetical results, no allocation or live action.
Historical amounts are rescaled, not independently rerun. Daily metrics accept
completed, externally verified research paths only; no forecast or price input.
"""
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]

def git_blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def normalize_reference(root=ROOT):
    cfg=json.loads((root/"config/risk_adjusted_paper.json").read_text())
    raw=(root/cfg["historical_reference"]["path"]).read_bytes()
    if git_blob(raw)!=cfg["historical_reference"]["git_blob"]:
        raise ValueError("Historical reference changed; explicit re-audit required")
    ref=json.loads(raw)
    if ref["status"]!="exploratory_complete" or ref["paper"]["status"]!="hypothetical_only":
        raise ValueError("Reference not admitted for this descriptive audit")
    initial=cfg["initial_virtual_units"]
    factor=initial/ref["paper"]["config"]["initial_virtual_units"]
    scenarios={}
    for cost,s in ref["paper"]["scenarios"].items():
        protocols={}
        for name,row in s["protocols"].items():
            protocols[name]={
                "games":row["games"],"days":row["days"],
                "ending_units":row["final_units"]*factor,
                "net_units":row["net_virtual_units"]*factor,
                "total_exposure_units":row["total_exposure_units"]*factor,
                "max_daily_close_drawdown_units":row["max_daily_close_drawdown_units"]*factor,
                "max_consecutive_negative_days":row["max_consecutive_loss_days"],
                "historical_day_resample_terminal_loss_fraction":row["bootstrap_terminal_loss_fraction"],
                "historical_day_resample_net_interval":[v*factor for v in row["bootstrap_terminal_net_interval"]],
                "daily_expected_shortfall_95":None,
            }
        protocols["zero_exposure_no_participation"]={"games":next(iter(protocols.values()))["games"],"days":next(iter(protocols.values()))["days"],"ending_units":initial,"net_units":0,"total_exposure_units":0,"max_daily_close_drawdown_units":0,"max_consecutive_negative_days":0,"historical_day_resample_terminal_loss_fraction":0,"historical_day_resample_net_interval":[0,0],"daily_expected_shortfall_95":0}
        scenarios[cost]=protocols
    return {"study_id":cfg["study_id"],"mode":cfg["mode"],"status":"historical_rescaling_only","initial_virtual_units":initial,"source_git_blob":git_blob(raw),"scenarios":scenarios,"limitations":["Same old inspected historical cohort; not a new independent test.","Synthetic payout discounts are not observed transaction prices or fees.","Reference has no daily paths; cannot recover empirical expected shortfall or percentage drawdown from these aggregates.","No future-return or real-money inference."]}

def daily_metrics(rows, expected_dates, initial=100):
    """Rows: (ISO date, net virtual units) with explicit zero-exposure dates.
    Caller must independently verify frozen records and settlements. This
    helper neither verifies evidence nor issues an activation receipt.
    """
    if not math.isfinite(initial) or initial<=0:
        raise ValueError("Invalid starting balance")
    dates=list(expected_dates)
    if not dates or dates!=sorted(set(dates)):
        raise ValueError("Expected dates must be unique and sorted")
    seen={}
    for day,net in rows:
        if day in seen or day not in dates:
            raise ValueError("Duplicate or out-of-window day")
        if net is not None and (isinstance(net,bool) or not isinstance(net,(int,float)) or not math.isfinite(net)):
            raise ValueError("Invalid net")
        seen[day]=net
    missing=[day for day in dates if seen.get(day) is None]
    if missing:
        return {"status":"incomplete","coverage":(len(dates)-len(missing))/len(dates),"missing_days":missing,"metrics":None}
    balance=peak=initial
    max_dd=max_pct=0.0
    streak=longest=0
    nets=[]
    for day in dates:
        net=seen[day]
        nets.append(net)
        balance+=net
        if balance < -1e-8:
            raise ValueError("Negative balance: invalid unlevered research path")
        peak=max(peak,balance)
        max_dd=max(max_dd,peak-balance)
        max_pct=max(max_pct,(peak-balance)/peak)
        streak=streak+1 if net<0 else 0
        longest=max(longest,streak)
    # Finite-sample fractional tail mass, losses as positive values.
    losses=sorted((-v for v in nets),reverse=True)
    tail_mass=.05*len(losses)
    whole=int(tail_mass)
    partial=tail_mass-whole
    es=(sum(losses[:whole])+(partial*losses[whole] if partial else 0))/tail_mass
    return {"status":"descriptive_complete","coverage":1.0,"missing_days":[],"metrics":{"days":len(nets),"ending_units":balance,"net_units":balance-initial,"return_on_initial":(balance-initial)/initial,"mean_daily_net":fmean(nets),"worst_daily_net":min(nets),"daily_expected_shortfall_95_units":es,"max_daily_close_drawdown_units":max_dd,"max_daily_close_drawdown_fraction":max_pct,"max_consecutive_negative_days":longest,"tail_sample_mass":tail_mass}}

if __name__=="__main__":
    print(json.dumps(normalize_reference(),indent=2,ensure_ascii=False,allow_nan=False))
