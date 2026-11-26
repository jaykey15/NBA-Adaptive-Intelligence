"""Read-only shadow check for same-basis forecast fields. No calibration or writes."""
import argparse
import json
import math

def check_forecast(record):
    errors, warnings = [], []
    def val(key, minimum=None, maximum=None):
        x = record.get(key)
        if x is None:
            return None
        if isinstance(x, bool) or not isinstance(x, (int,float)) or not math.isfinite(x):
            errors.append(key + ": invalid numeric value")
            return None
        if (minimum is not None and x < minimum) or (maximum is not None and x > maximum):
            errors.append(key + ": out of range")
            return None
        return x
    h = val("projected_home_score", 0)
    a = val("projected_away_score", 0)
    total = val("projected_total", 0)
    margin = val("projected_margin")
    ph = val("home_win_probability", 0, 1)
    pa = val("away_win_probability", 0, 1)
    # 0.01 arithmetic tolerance; larger rounding discrepancy requires review,
    # never silently recompute or change the frozen estimate.
    if h is not None and a is not None:
        if total is not None and not math.isclose(h+a,total,abs_tol=0.01,rel_tol=0):
            errors.append("projected_total != home + away")
        if margin is not None and not math.isclose(h-a,margin,abs_tol=0.01,rel_tol=0):
            errors.append("projected_margin != home - away")
    if any(x is None for x in (h,a,total,margin)):
        warnings.append("incomplete score accounting")
    if ph is not None and pa is not None:
        if not math.isclose(ph+pa,1,abs_tol=0.001,rel_tol=0):
            errors.append("win probabilities do not sum to one")
    else:
        warnings.append("incomplete win probability pair")
    if margin is not None and ph is not None and margin*(ph-0.5) < 0:
        warnings.append("mean margin and win probability disagree in direction; explain distribution and outcome basis")
    return {"errors":errors,"warnings":warnings,"status":"error" if errors else "review" if warnings else "consistent","scope":"same-basis accounting only; not predictive validation"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("prediction_json")
    args=p.parse_args()
    with open(args.prediction_json,encoding="utf-8") as f:
        data=json.load(f)
    report=check_forecast(data)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(bool(report["errors"]))

if __name__ == "__main__":
    raise SystemExit(main())
