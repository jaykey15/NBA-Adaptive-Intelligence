#!/usr/bin/env python3
"""Evaluate frozen NBA predictions. Stdlib only.

CSV columns (required): game_id,date,home,away,model_prob_home,outcome_home_win
Optional: market_prob_home, score, and any factor_* columns (numeric).
Rows with empty outcome are reported as pending and excluded from scoring
(never silently dropped). Probabilities must be in (0,1).
"""
import argparse, csv, json, math, random, sys
from collections import defaultdict

def brier(rows, key):
    vals = [(r[key] - r["y"]) ** 2 for r in rows if r.get(key) is not None]
    return sum(vals) / len(vals) if vals else None

def logloss(rows, key):
    vals = []
    for r in rows:
        p = r.get(key)
        if p is None: continue
        p = min(max(p, 1e-9), 1 - 1e-9)
        vals.append(-(r["y"] * math.log(p) + (1 - r["y"]) * math.log(1 - p)))
    return sum(vals) / len(vals) if vals else None

def hit_rate(rows, key):
    vals = [1 if (r[key] > 0.5) == (r["y"] == 1) else 0
            for r in rows if r.get(key) is not None and r[key] != 0.5]
    return (sum(vals), len(vals), sum(vals) / len(vals)) if vals else (0, 0, None)

def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def calibration_bins(rows, key="model", width=0.1):
    bins = defaultdict(list)
    for r in rows:
        if r.get(key) is None: continue
        bins[min(int(r[key] / width), int(1 / width) - 1)].append(r)
    out = []
    for b in sorted(bins):
        rs = bins[b]
        out.append({"bin": f"{b*width:.1f}-{(b+1)*width:.1f}", "n": len(rs),
                    "mean_pred": round(sum(r[key] for r in rs) / len(rs), 4),
                    "actual_rate": round(sum(r["y"] for r in rs) / len(rs), 4)})
    return out

def paired_bootstrap(rows, a="model", b="market", iters=2000, seed=42):
    """95% CI for mean Brier(a)-Brier(b) on same games. Negative = a better."""
    diffs = [(r[a] - r["y"]) ** 2 - (r[b] - r["y"]) ** 2
             for r in rows if r.get(a) is not None and r.get(b) is not None]
    if len(diffs) < 5: return None
    rng = random.Random(seed); n = len(diffs); means = []
    for _ in range(iters):
        means.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return {"n": n, "mean_diff": round(sum(diffs) / n, 4),
            "ci95": [round(means[int(0.025 * iters)], 4),
                     round(means[int(0.975 * iters) - 1], 4)]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rows, pending = [], []
    with open(args.csv, newline="", encoding="utf-8") as f:
        for i, raw in enumerate(csv.DictReader(f), start=2):
            if not (raw.get("outcome_home_win") or "").strip():
                pending.append(raw.get("game_id", f"line{i}")); continue
            r = {"game_id": raw["game_id"], "date": raw.get("date", ""),
                 "matchup": f"{raw.get('away','?')}@{raw.get('home','?')}",
                 "y": int(raw["outcome_home_win"])}
            for col, key in (("model_prob_home", "model"),
                             ("market_prob_home", "market"),
                             ("challenger_prob_home", "challenger")):
                v = (raw.get(col) or "").strip()
                r[key] = float(v) if v else None
                if r[key] is not None and not (0 < r[key] < 1):
                    sys.exit(f"line {i}: {col}={v} not in (0,1)")
            for col, v in raw.items():
                if col.startswith("factor_") and (v or "").strip():
                    r[col] = float(v)
            rows.append(r)
    rows.sort(key=lambda r: (r["date"], r["game_id"]))
    k, n, hr = hit_rate(rows, "model")
    mk, mn, mhr = hit_rate(rows, "market")
    report = {
        "n_scored": len(rows), "pending_excluded": pending,
        "model": {"hits": k, "n": n, "hit_rate": round(hr, 4) if hr is not None else None,
                  "hit_rate_wilson95": [round(x, 4) if x is not None else None for x in wilson(k, n)],
                  "brier": round(brier(rows, "model"), 4),
                  "log_loss": round(logloss(rows, "model"), 4)},
        "market_same_games": {"hits": mk, "n": mn,
                  "hit_rate": round(mhr, 4) if mhr is not None else None,
                  "brier": round(brier(rows, "market"), 4) if brier(rows, "market") is not None else None,
                  "log_loss": round(logloss(rows, "market"), 4) if logloss(rows, "market") is not None else None},
        "brier_model_minus_market_bootstrap": paired_bootstrap(rows),
        "calibration_bins_model": calibration_bins(rows),
        "note": "n<100: descriptive only, no calibration/parameter claims (model-discipline sample discipline).",
    }
    if any(r.get("challenger") is not None for r in rows):
        ck, cn, chr_ = hit_rate(rows, "challenger")
        report["challenger"] = {"hits": ck, "n": cn,
            "hit_rate": round(chr_, 4) if chr_ is not None else None,
            "brier": round(brier(rows, "challenger"), 4),
            "brier_challenger_minus_model_bootstrap":
                paired_bootstrap(rows, "challenger", "model")}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2)); return
    m, mk_ = report["model"], report["market_same_games"]
    print(f"Scored n={report['n_scored']}  pending excluded: {pending or 'none'}")
    print(f"Model : hits {m['hits']}/{m['n']} = {m['hit_rate']:.1%} "
          f"(Wilson95 {m['hit_rate_wilson95'][0]:.1%}-{m['hit_rate_wilson95'][1]:.1%}) "
          f"Brier {m['brier']} logloss {m['log_loss']}")
    if mk_["n"]:
        print(f"Market: hits {mk_['hits']}/{mk_['n']} = {mk_['hit_rate']:.1%} "
              f"Brier {mk_['brier']} logloss {mk_['log_loss']} (same games)")
    print(f"Brier model-market bootstrap: {report['brier_model_minus_market_bootstrap']}")
    print("Calibration bins (model):")
    for b in report["calibration_bins_model"]:
        print(f"  {b['bin']}: n={b['n']} mean_pred={b['mean_pred']:.3f} actual={b['actual_rate']:.3f}")
    print(report["note"])

if __name__ == "__main__":
    main()
