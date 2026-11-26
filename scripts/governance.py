"""Prospective, same-cutoff rule trials. Decisions are evidence records, never automatic activations."""
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from records import POLICY, encode, require, utc
from evaluation import paired_delta


def compare(ledger,study,asof):
    from analytics import scorecard
    registered = ledger.rows["study"][study["study_id"]][1]
    slots = defaultdict(lambda:defaultdict(list))
    for p,t in ledger.rows["prediction"].values():
        game = p["game_id"]
        if game in study["development_games"] or game not in ledger.rows["result"]:
            continue
        r,known = ledger.rows["result"][game]
        start = utc(r["actual_tipoff_utc"])
        if not (utc(study["test_start_utc"])<=start<utc(study["test_end_utc"]) and utc(known)<=utc(asof)
                and utc(registered)<=utc(p["data_cutoff_utc"]) and utc(t)<start):
            continue
        shadow = p.get("research",{}).get("variant")=="challenger"
        if p["model_name"] == study["challenger_model"] and shadow and p["research"].get("candidate_rule_id")==study["rule_id"]:
            lane = "challenger"
        elif p["model_name"] == study["baseline_model"] and not shadow:
            lane = "baseline"
        else:
            continue
        slots[game,utc(p["data_cutoff_utc"])][lane].append((utc(t),p))
    seen = {g for g,_ in slots}
    matched = {}
    for (game,cut),lanes in sorted(slots.items()):
        if all(lanes[key] for key in ("baseline","challenger")):
            matched[game] = tuple(max(lanes[key],key=lambda row:row[0])[1] for key in ("baseline","challenger"))
    diffs = defaultdict(list)
    used = []
    for g,(a,b) in matched.items():
        r,_ = ledger.rows["result"][g]
        ca,cb = scorecard(a,r),scorecard(b,r)
        if any(c[k] is None for c in (ca,cb) for k in ("brier","margin_error","total_error")):
            continue
        used.append({"game":g,"baseline":a["prediction_id"],"challenger":b["prediction_id"],"cutoff":a["data_cutoff_utc"]})
        for name,k in (("brier","brier"),("margin_mae","margin_error"),("total_mae","total_error")):
            diffs[name].append((r["actual_tipoff_utc"][:10],abs(cb[k])-abs(ca[k])))
    deltas = {k:paired_delta(diffs[k]) for k in ("brier","margin_mae","total_mae")}
    limits = {"brier":study["maximum_brier_harm"],"margin_mae":study["maximum_margin_harm"],"total_mae":study["maximum_total_harm"]}
    passed = (utc(asof)>=utc(study["test_end_utc"]) and len(used)>=study["minimum_pairs"] and
              all(deltas[k]["ci95"] and deltas[k]["ci95"][1]<=v for k,v in limits.items()) and
              deltas[study["primary"]]["ci95"][1]<0)
    return {"study":study["study_id"],"pairs":used,"observed_eligible_games":len(seen),
            "unpaired_or_missing_metrics":sorted(seen-{row["game"] for row in used}),"delta_loss":deltas,"eligible":bool(passed)}


def validate_entry(ledger,kind,d,stamp):
    if kind=="study":
        candidate = ledger.rows["candidate"].get(d["rule_id"])
        require(candidate and utc(candidate[1])<=utc(stamp),"Unknown candidate")
        require(utc(d["registered_at_utc"])<=utc(stamp)<utc(d["test_start_utc"])<utc(d["test_end_utc"]),
                "Study must be frozen before its prospective test period")
        require(d["synthetic"] or d["minimum_pairs"]>=30,"Real study must preregister at least 30 pairs")
        require(d["baseline_model"]!=d["challenger_model"],"Specify distinct model variants")
        require(candidate[0]["game_id"] in d["development_games"] and all(
            g in ledger.rows["result"] and utc(ledger.rows["result"][g][1])<=utc(stamp) for g in d["development_games"]),
            "All development games must be disclosed and settled")
        return
    study = ledger.rows["study"].get(d["study_id"])
    require(study and utc(study[1])<=utc(stamp),"Unknown study")
    prior = sorted(((utc(t),v) for v,t in ledger.rows["decision"].values()
                    if ledger.rows["study"][v["study_id"]][0]["rule_id"]==study[0]["rule_id"]),key=lambda row:row[0])
    last = prior[-1][1] if prior else None
    require(d["previous_decision"]==(last["decision_id"] if last else None),"Stale decision chain")
    if d["action"] in ("rollback","deprecate"):
        require(last and last["action"]=="validate","Only a validated rule can be withdrawn")
    if d["action"]=="validate":
        require((not last or last["action"]!="validate") and compare(ledger,study[0],stamp)["eligible"],
                "Independent evidence or transition insufficient")
    if d["action"]=="reject":
        require(not last or last["action"]!="validate","Withdraw an active validation first")
    owner = POLICY["approval_repository"].split("/")[0]
    require(d["approved_by"]==owner,"Repository owner approval required")


def verify_approval(d):
    repo = POLICY["approval_repository"]
    pattern = r"https://github\.com/"+re.escape(repo)+r"/pull/(\d+)#pullrequestreview-(\d+)"
    match = re.fullmatch(pattern,d["approval_url"])
    require(match,"Approval must belong to this repository")
    payload = {k:v for k,v in d.items() if k!="approval_url"}
    digest = hashlib.sha256(encode(payload)).hexdigest()
    args = ["gh","api",f"repos/{repo}/pulls/{match[1]}/reviews/{match[2]}"]
    result = subprocess.run(args,capture_output=True,text=True)
    require(result.returncode==0,"Cannot verify owner review via authenticated GitHub API")
    review = json.loads(result.stdout)
    require(review["user"]["login"]==d["approved_by"] and review["state"]=="APPROVED" and
            "NBA-APPROVE "+digest in review["body"].splitlines(),"Approval does not cover this decision")
