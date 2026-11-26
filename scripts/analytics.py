"""Deterministic scoring and compact retrieval from verified, append-only inputs."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
import os
import tempfile
import unicodedata

from records import POLICY, PROJECT, encode, now, path_for, require, utc, write_lock


def diff(predicted, actual):
    return None if predicted is None else predicted - actual


def player_key(name):
    return ''.join(c for c in unicodedata.normalize('NFKD',name).casefold() if not unicodedata.combining(c)).strip()


def scorecard(p, r):
    final = r["final_score"]
    home, away = final["home"], final["away"]
    y, prob = int(home > away), p["home_win_probability"]
    pick = None if prob in (None, 0.5) else int(prob > 0.5)
    player_rows = []
    actuals = {(x["team"],x["player"]):x for x in r["player_actuals"] or []}
    normalized=defaultdict(list)
    for (team,name),actual in actuals.items():
        normalized[(team,player_key(name))].append(actual)
    for row in p["player_projections"] or []:
        actual = actuals.get((row["team"],row["player"]))
        if actual is None:
            matches=normalized.get((row["team"],player_key(row["player"])),[])
            if len(matches)==1:actual=matches[0]
        for stat in ("points","rebounds","assists","minutes"):
            band = row[stat]
            if actual and band is not None:
                value = actual[stat]
                player_rows.append({"player":row["player"],"stat":stat,"observed":value,"interval":band,
                                    "covered":band[0] <= value <= band[1],
                                    "midpoint_error":sum(band)/2-value})
    coverage = {s:band[0] <= final[s] <= band[1] for s,band in p["score_intervals"].items() if band is not None}
    return {"game_id":p["game_id"],"prediction_id":p["prediction_id"],"home_win":y,"probability":prob,
            "correct":None if pick is None else int(pick == y),"brier":None if prob is None else (prob-y)**2,
            "home_error":diff(p["projected_home_score"],home),"away_error":diff(p["projected_away_score"],away),
            "margin_error":diff(p["projected_margin"],home-away),"total_error":diff(p["projected_total"],home+away),
            "score_interval_hits":coverage,"player_scores":player_rows}


def summarize(ledger, asof):
    rows = {k:[(d,t) for d,t in entries.values() if utc(t) <= utc(asof)]
            for k,entries in ledger.rows.items()}
    by_game = defaultdict(list)
    for d,t in rows["prediction"]:
        if d.get("research",{}).get("variant","production")=="production":
            by_game[d["game_id"]].append((d,t))
    cards, late = [], []
    for result,_ in sorted(rows["result"],key=lambda pair:(pair[0]["actual_tipoff_utc"],pair[0]["game_id"])):
        valid = []
        for p,stamp in by_game[result["game_id"]]:
            if utc(stamp) < utc(result["actual_tipoff_utc"]):
                valid.append((p,stamp))
            else:
                late.append(p["prediction_id"])
        if valid:
            p,_ = max(valid,key=lambda item:utc(item[1]))
            cards.append(scorecard(p,result))
    metrics = {}
    for name,key in (("accuracy","correct"),("brier","brier"),("margin_mae","margin_error"),
                     ("total_mae","total_error"),("home_score_mae","home_error"),("away_score_mae","away_error")):
        values = [abs(c[key]) for c in cards if c[key] is not None]
        metrics[name] = {"n":len(values),"value":fmean(values) if values else None}
    selected = {c["prediction_id"] for c in cards}
    errors = Counter(code for d,_ in rows["review"] if d["prediction_id"] in selected
                     for code in {e["code"] for e in d["errors"]})
    bins = []
    for i in range(5):
        group = [c for c in cards if c["probability"] is not None and min(4,int(c["probability"]*5)) == i]
        bins.append({"lower":i/5,"upper":(i+1)/5,"n":len(group),
                     "mean_prediction":fmean(c["probability"] for c in group) if group else None,
                     "home_win_rate":fmean(c["home_win"] for c in group) if group else None})
    return {"sample_games":len(cards),"metrics":metrics,"games":cards,"late_predictions_excluded":sorted(late),
            "reviewed_scoring_games":sum(d["prediction_id"] in selected for d,_ in rows["review"]),
            "error_game_counts":dict(sorted(errors.items())),"reliability_bins":bins,"status":"exploratory" if cards else "no_samples"}


def state(ledger, asof):
    counts = {k:sum(utc(t)<=utc(asof) for _,t in v.values()) for k,v in ledger.rows.items()}
    stamps = [t for entries in ledger.rows.values() for _,t in entries.values() if utc(t)<=utc(asof)]
    return {"system_version":POLICY["system_version"],"rule_version":POLICY["rule_version"],
            "counts":counts,"last_record_at_utc":max(stamps,key=utc) if stamps else None,
            "validation_status":"no_independent_evaluation","scoring_policy":POLICY["scoring_policy"],
            "rules":"knowledge/rules/v1.0.0.md","performance":"reports/latest.md",
            "calibration":"calibration/latest.json","context_index":"reports/context_index.json"}


def outputs(ledger):
    at = now()
    s, report = state(ledger,at), summarize(ledger,at)
    index = {}
    for team in POLICY["teams"]:
        cases = sorted(((p,t) for p,t in ledger.rows["prediction"].values()
                        if team in (p["home_team"],p["away_team"])),key=lambda item:utc(item[1]),reverse=True)
        index[team] = {"profile":f"knowledge/teams/{team}.md","latest_predictions":[p["prediction_id"] for p,t in cases[:5]],
                       "knowledge_folder":f"knowledge/teams/{team}/",
                       "reviewed_cases":[str(path_for("review",ledger.rows["review"][p["prediction_id"]][0]))
                            for p,t in cases if p["prediction_id"] in ledger.rows["review"]][:5],
                       "entries":[{"path":str(path_for("knowledge",d)), "subject":d["subject"],
                                   "topic":d["topic"],"valid_until_utc":d["valid_until_utc"],"status":d["status"]}
                                  for d,t in sorted(ledger.rows["knowledge"].values(),key=lambda row:utc(row[1]),reverse=True)
                                  if d["team"]==team]}
    lines = ["# 系统表现","",f"合格完赛样本 {report['sample_games']} 场。按最终比分（含加时）评价。","","| 指标 | 有效样本 | 数值 |","|---|---:|---:|"]
    for key,m in report["metrics"].items():
        val = "—" if m["value"] is None else f"{m['value']:.4f}"
        lines.append(f"| {key} | {m['n']} | {val} |")
    lines += ["","错误分类按比赛去重，限正式计分版本。","",str(report["error_game_counts"]),
              "","独立样本验证尚未完成。逐场记录见 performance.json。"]
    from evaluation import evaluate
    from research import quality_report, recheck
    extended = evaluate(ledger,at)
    s.update(operations_config="config/operations.json",research_dashboard="dashboard/README.md",operations_status="reports/automation/latest.json",live_evaluation="live/evaluation/latest.json",prediction_schema="1.1", evaluation="reports/evaluation.json", quality="reports/quality.json",
             trial_status="research_only")
    from governance import compare
    studies = {sid:compare(ledger,rec,at) for sid,(rec,_) in ledger.rows["study"].items()}
    decisions = sorted((t,d) for d,t in ledger.rows["decision"].values())
    rule_status = {key:{"status":"Proposed"} for key in ledger.rows["candidate"]}
    for sid,(study,_) in ledger.rows["study"].items():
        rule_status[study["rule_id"]] = {"status":"Testing","study":sid}
    for t,d in decisions:
        rule = ledger.rows["study"][d["study_id"]][0]["rule_id"]
        label = {"validate":"Validated","reject":"Rejected","deprecate":"Deprecated","rollback":"RolledBack"}[d["action"]]
        rule_status[rule] = {"status":label,"decision":d["decision_id"],"recorded_at":t}
    from blowout import audit as blowout_audit
    from evidence_trace import report as evidence_report
    return {"reports/evidence/latest.json":encode(evidence_report(ledger)),"reports/blowout/latest.json":encode(blowout_audit(ledger,at,POLICY["rule_version"])),
            "reports/rule-trials.json":encode({"studies":studies,"candidates":rule_status}),
            "reports/independent-checks.json":encode([recheck(ledger,d,t) for d,t in ledger.rows["audit"].values()]),
            "reports/evaluation.json":encode(extended),
            "reports/quality.json":encode([quality_report(d) for d,t in ledger.rows["prediction"].values()]),
            "SYSTEM_STATE.json":encode(s),"reports/performance.json":encode(report),
            "reports/latest.md":("\n".join(lines)+"\n").encode(),
            "calibration/latest.json":encode({"status":"unfitted","sample_games":report["sample_games"],
                "population":"home win probability; equal-width bins, upper endpoint belongs to next bin except 1",
                "bins":report["reliability_bins"]}),
            "reports/context_index.json":encode(index)}


def refresh(ledger, check=False):
    with write_lock(ledger.root):
        for name,content in outputs(ledger.load()).items():
            path = ledger.root/name
            if check:
                require(path.is_file() and path.read_bytes()==content, f"Stale derived file: {name}; run refresh")
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
                    tmp.write(content)
                os.replace(tmp.name,path)


def context(ledger, teams, players=(), topics=(), limit=5, asof=None):
    at = asof or now()
    require(0 < limit <= 30 and utc(at) <= utc(now()), "Invalid limit or future context")
    report = summarize(ledger,at)
    entries = []
    for d,stamp in ledger.rows["knowledge"].values():
        if utc(stamp) > utc(at):
            continue
        if d["team"] in teams or d["subject"] in players or d["topic"] in topics:
            entries.append((d,stamp))
    newest = {}
    for d,t in sorted(entries,key=lambda row:utc(row[1])):
        newest[(d["subject_type"],d["subject"],d["topic"])] = (d,t)
    current = [d for d,t in reversed(list(sorted(newest.values(),key=lambda row:utc(row[1])))) if d["status"] != "retired" and utc(at) < utc(d["valid_until_utc"])]
    cases = []
    for d,t in ledger.rows["review"].values():
        if utc(t) > utc(at):
            continue
        p,freeze = ledger.rows["prediction"][d["prediction_id"]]
        result,_ = ledger.rows["result"][d["game_id"]]
        overlap = len(set(teams) & {p["home_team"],p["away_team"]})
        topics_hit = len(set(topics) & {e["code"] for e in d["errors"]})
        if (overlap or topics_hit) and utc(freeze)<utc(result["actual_tipoff_utc"]):
            cases.append((overlap+topics_hit,utc(t),{"game_id":d["game_id"],"prediction_id":d["prediction_id"],
                "errors":d["errors"],"tactics":d["assessment"]["tactics"],"prediction":str(path_for("prediction",p)),
                "review":str(path_for("review",d))}))
    ordered = {}
    for _,__,case in sorted(cases,key=lambda row:(row[0],row[1]),reverse=True):
        ordered.setdefault(case["game_id"],case)
    from research import recheck
    audits = []
    for d,stamp in sorted(ledger.rows["audit"].values(),key=lambda item:utc(item[1]),reverse=True):
        if utc(stamp)<=utc(at):
            p,_ = ledger.rows["prediction"][d["prediction_id"]]
            if {p["home_team"],p["away_team"]} & set(teams):
                audits.append(recheck(ledger,d,stamp))
    from operational_handoff import prior_results
    from media_intelligence import prior_media
    from player_roles import prior_roles
    return {"prior_role_transitions":prior_roles(ledger,teams,at,limit),"prior_media_intelligence":prior_media(ledger,teams,at,limit),"recent_verified_games":prior_results(ledger,teams,at,limit),"source_audits":audits[:limit],"as_of_utc":at,"state":state(ledger,at),"rules":(PROJECT/"knowledge/rules/v1.0.0.md").read_text(encoding="utf-8"),
            "teams":{t:(PROJECT/f"knowledge/teams/{t}.md").read_text(encoding="utf-8") for t in teams},
            "knowledge":current[:limit*3],"similar_reviewed_games":list(ordered.values())[:limit],
            "performance":report["metrics"],"calibration":{"status":"unfitted","bins":report["reliability_bins"]}}
