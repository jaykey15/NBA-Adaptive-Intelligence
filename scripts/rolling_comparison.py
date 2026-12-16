"""Rolling first-freeze comparisons, independent of the fixed acceptance cohort."""
from collections import defaultdict
from statistics import NormalDist, fmean
from execution_quality import compare_existing_baselines
from records import utc
from opponent_strength import NAME
from form_signal import MODELS


def reference(margin):
    # Mirror the existing efficiency SD for a descriptive probability comparison.
    return NormalDist(0, 13).cdf(margin)


def build(root, ledger, at):
    t = utc(at)
    games = defaultdict(list)
    for pid, (p, frozen) in ledger.rows["prediction"].items():
        if p.get("synthetic") or p.get("research", {}).get("variant", "production") != "production":
            continue
        gid = p["game_id"]
        if gid not in ledger.rows["result"]:
            continue
        result, known = ledger.rows["result"][gid]
        if result.get("synthetic") or utc(known) > t or utc(frozen) > t:
            continue
        if utc(frozen) >= utc(result["actual_tipoff_utc"]):
            continue
        games[gid].append((utc(frozen),pid))

    rows, versions = [], defaultdict(list)
    for gid, candidates in sorted(games.items()):
        _, pid = min(candidates)
        p = ledger.rows["prediction"][pid][0]
        score = ledger.rows["result"][gid][0]["final_score"]
        y = int(score["home"] > score["away"])
        raw = p["home_win_probability"]
        ref = reference(p["projected_margin"])
        versions[p["system_version"]].append(((raw-y)**2,(ref-y)**2))
        rows.append({"game_id":gid,"verified_result":True,"pregame":[{"prediction_id":pid}]})

    summary = {}
    for version, scores in versions.items():
        summary[version] = {
            "n":len(scores), "ai_brier":fmean(a for a,b in scores),
            "margin_reference_brier":fmean(b for a,b in scores),
            "delta_ai_minus_reference":fmean(a-b for a,b in scores),
            "equal_probability_brier":0.25,
        }
    return {"as_of_utc":at, "first_freeze_by_version":summary,
            **{m:compare_existing_baselines(root,ledger,rows,at,model=m) for m in MODELS},
            NAME:compare_existing_baselines(root,ledger,rows,at,model=NAME),
            "efficiency":compare_existing_baselines(root,ledger,rows,at),
            "note":"Descriptive only. Normal CDF(margin/13) is a derived reference, not a separate freeze or fitted calibration. Negative deltas favor AI. No automatic rule changes."}
