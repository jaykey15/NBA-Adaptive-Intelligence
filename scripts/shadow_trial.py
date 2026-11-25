"""Deterministic arithmetic for the preregistered functional-replacement trial.
Does not choose affected evidence, invent mapping parameters, freeze or change production.
"""
import argparse,json,math
from records import read,require

RULE="functional-replacement-margin-v1"
BASE="NBA-AI-production-v1.6"
SHADOW="NBA-AI-functional-replacement-shadow-v1"

def win_probability(m,kind,scale):
    require(isinstance(scale,(int,float)) and not isinstance(scale,bool) and math.isfinite(scale) and scale>0,"Invalid original mapping scale")
    if kind=="normal":return .5*(1+math.erf(m/(scale*math.sqrt(2))))
    if kind=="logistic":return 1/(1+math.exp(-max(-700,min(700,m/scale))))
    raise ValueError("Unsupported original mapping; no shadow")

def compute(base,removed,mapping):
    require(base.get("model_name")==BASE and base.get("research",{}).get("variant","production")=="production","Expected trial production baseline")
    require(removed and len(removed)==len(set(removed)),"Need distinct preselected trace IDs")
    items={x["id"]:x for x in base["evidence_trace"]["items"]}
    require(set(removed)<=items.keys(),"Unknown removed adjustment")
    margin,total,prob=(base[k] for k in ("projected_margin","projected_total","home_win_probability"))
    require(all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in (margin,total,prob)) and margin!=0,"Missing baseline or favorite")
    deltas=[items[x].get("margin_delta") for x in removed]
    require(all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x*margin>0 for x in deltas),"Only actual favorable signed adjustments can be removed")
    require(set(mapping)=={"kind","scale"},"Mapping must be explicit")
    require(abs(win_probability(margin,mapping["kind"],mapping["scale"])-prob)<=.0005,"Mapping does not reproduce original frozen probability")
    new=margin-sum(deltas)
    require(abs(new)<=total,"Negative projected score")
    newp=win_probability(new,mapping["kind"],mapping["scale"])
    return {"projected_margin":new,"projected_total":total,"projected_home_score":(total+new)/2,"projected_away_score":(total-new)/2,"home_win_probability":newp,"away_win_probability":1-newp,"removed_trace_ids":removed}

def gate(ledger,d,stamp):
    if d.get("research",{}).get("candidate_rule_id")!=RULE:return
    trial=d.get("shadow_trial")
    require(trial is not None,"Functional trial needs explicit frozen shadow trial metadata")
    pair=ledger.rows["prediction"].get(trial["baseline_prediction_id"])
    require(pair is not None,"Functional trial needs earlier frozen baseline")
    b,bt=pair
    from records import utc
    require(utc(bt)<utc(stamp) and d["model_name"]==SHADOW and all(d[k]==b[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc","data_cutoff_utc")),"Shadow baseline or cutoff mismatch")
    for k in ("injury_status","data_utilization","media_intelligence","player_projections","role_transition"):
        require(d.get(k)==b.get(k),"Shadow changed frozen input: "+k)
    require(d["source_references"]==b["source_references"],"Shadow must use same source references")
    flags=trial["coverage"]
    require(not all(flags.values()) and trial["selection_reason"].strip(),"Trigger not established or no selection rationale")
    expect=compute(b,trial["removed_trace_ids"],trial["mapping"])
    # The original baseline must state the mapping in advance; do not reverse engineer it from its probability.
    marker="trial_mapping="+trial["mapping"]["kind"]+";scale="+str(trial["mapping"]["scale"])
    require(marker in b["probability_method"],"Original mapping was not explicitly declared at freeze")
    for k in ("projected_margin","projected_total","projected_home_score","projected_away_score","home_win_probability","away_win_probability"):
        require(d[k] is not None and abs(d[k]-expect[k])<=1e-6,"Shadow arithmetic mismatch: "+k)
    a={x["id"]:x.get("margin_delta") for x in b["evidence_trace"]["items"]}
    c={x["id"]:x.get("margin_delta") for x in d["evidence_trace"]["items"]}
    require(a.keys()==c.keys() and all(c[k]==(None if k in trial["removed_trace_ids"] else a[k]) for k in a),"Shadow modified nonselected adjustments")
    require(d["evidence_trace"]["margin_accounting"]["baseline_margin"]==b["evidence_trace"]["margin_accounting"]["baseline_margin"],"Shadow changed base margin")

def main():
    p=argparse.ArgumentParser();p.add_argument("baseline");p.add_argument("selection");a=p.parse_args()
    s=read(a.selection);print(json.dumps(compute(read(a.baseline),s["removed_trace_ids"],s["mapping"]),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
