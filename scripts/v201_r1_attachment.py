"""R1 supplemental source-consistency audit; same sample and pins, no training."""
import json
from collections import Counter, defaultdict
from records import PROJECT, read, require, now
from v201_injury_and_metadata import blob_sha, fixtures
import v201_event_quality_r1 as base

def valid_five(x):
    return len(x)==5 and all(type(p) is int and p>0 for p in x) and len(set(x))==5
def snapshot(r,a,b):
    return tuple(tuple(sorted(r[f"{side}_player_{i}"] for i in range(1,6))) for side in (a,b)) if all(valid_five([r[f"{side}_player_{i}"] for i in range(1,6)]) for side in (a,b)) else None

def compare(pbp,poss,lineups,g):
    profile=base.order_profile(pbp)
    require(profile["order_index_contiguous_zero_based"] and profile["producer_sort_order_matches"],"PBP order invalid")
    ordered=sorted(pbp,key=base.event_key)
    mp,alignment=base.align_lineups(lineups,ordered)
    last={}
    counts=Counter()
    for r in lineups:
        key=base.intv(r["action_number"])
        last[key]=r;counts[key]+=1
    c=Counter();byorder={base.event_key(r):r for r in ordered};seen=set()
    for r in poss:
        c["possession_rows"]+=1
        n=base.intv(r["possession_number"]);require(n not in seen,"duplicate possession number");seen.add(n)
        i=base.intv(r["start_order_index"])
        require(i in byorder and byorder[i]["period"]==r["period"],"start event invalid")
        e=byorder[i]
        off=g["teams"].get(base.intv(r["offense_team_id"]))
        de=g["teams"].get(base.intv(r["defense_team_id"]))
        require({off,de}=={g["home"],g["away"]},"offense or defense team invalid")
        a,b=("home","away") if off==g["home"] else ("away","home")
        expected=snapshot(mp[i],a,b)
        observed=snapshot(r,"off","def")
        key=base.intv(e["action_number"])
        legacy=snapshot(last[key],a,b)
        c["starts_at_repeated_action_number"]+=int(counts[key]>1)
        if expected is None or observed is None or legacy is None:
            c["unresolved_invalid_five"]+=1;continue
        if set(expected[0])&set(expected[1]) or set(observed[0])&set(observed[1]) or set(legacy[0])&set(legacy[1]):
            c["unresolved_cross_team_overlap"]+=1;continue
        c["valid_comparisons"]+=1
        c["published_matches_order_aligned"]+=int(observed==expected)
        c["published_matches_legacy_last_write"]+=int(observed==legacy)
        c["order_vs_legacy_different"]+=int(expected!=legacy)
        c["disagrees_with_order_matches_legacy"]+=int(observed!=expected and observed==legacy)
        c["disagrees_with_both"]+=int(observed!=expected and observed!=legacy)
    require(c["possession_rows"]>0,"no possession rows")
    return {"status":"compared","alignment":alignment,"counts":dict(c),"independent_stint_truth_verified":False}

def run():
    cfg=read(PROJECT/"config/v201_r1_attachment.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in cfg["pins"].items()),"pin changed")
    old=read(PROJECT/"config/v201_event_asset_scope.json");lim=old["limits"]
    require(not any(lim[k] for k in ("raw_rows_persisted","production_active","recurring_refresh","market_linkage","wagering_use","training")),"scope")
    plan=read(PROJECT/"config/v201_data_admission.json")
    require(all(blob_sha(PROJECT/p["path"])==p["expected"] for p in plan["baseline_pins"]),"baseline changed")
    sample=plan["reference_cohort"]["sample"];idx=fixtures(sample)
    require(len(idx)==60,"sample coverage")
    assets=old["assets"];require(len(assets)==15 and sum(a["bytes"] for a in assets)==lim["max_total_bytes"],"scope bytes")
    base.FIELDS["possession"]=base.POS+[f"{side}_player_{i}" for side in ("off","def") for i in range(1,6)]
    games=[];receipts=[]
    for y in range(2022,2027):
        ids={k for k,g in idx.items() if g["season"]==y-1};layer={}
        for a in [a for a in assets if a["season_end"]==y]:
            try:layer[a["kind"]],receipt=base.acquire(a,ids,lim)
            except Exception as e:layer[a["kind"]]={};receipt={"kind":a["kind"],"season_end":y,"status":"unavailable","reason":str(e)[:200]}
            receipts.append(receipt)
        for gid in sorted(ids):
            try:z=compare(layer["pbp"].get(gid,[]),layer["possession"].get(gid,[]),layer["lineup"].get(gid,[]),idx[gid])
            except Exception as e:z={"status":"unresolved","reason":str(e)[:200]}
            games.append({"id":gid,**z})
    require(len(games)==len({g["id"] for g in games})==60,"sample count")
    totals=Counter()
    for g in games:totals.update(g.get("counts",{}))
    return {"version":"2.0.1-R1-attachment","status":"audit_complete","checked_at_utc":now(),"games":games,"asset_receipts":receipts,"game_status":dict(Counter(g["status"] for g in games)),"totals":dict(totals),"independent_truth_verified":False,"admission_passed":False,"training":False,"raw_rows_persisted":0,"production_active":False}
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v201_r1_attachment.json"
    require(not p.exists(),"immutable receipt exists")
    try:r=run()
    except Exception as e:r={"version":"2.0.1-R1-attachment","status":"blocked","reason":str(e)[:240],"checked_at_utc":now(),"admission_passed":False,"training":False,"raw_rows_persisted":0,"production_active":False}
    p.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n",encoding="utf-8")
