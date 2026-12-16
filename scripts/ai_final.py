"""Derived AI decision records. Only the production ledger can supply final numbers."""
import json
from collections import defaultdict
from html import escape
from statistics import fmean
from records import utc, unique_pairs, require, read
from matchup_scope import identity
from working_memory import recent

MARK = "AI_DECISION_V1 "


def card(p):
    sections = (p.get("research") or {}).get("sections") or {}
    lines = [s.strip()[len(MARK):] for s in str(sections.get("prediction") or "").splitlines()
             if s.strip().startswith(MARK)]
    if not lines:
        return {"status":"unrecorded"}
    try:
        require(len(lines)==1,"duplicate")
        x = json.loads(lines[0],object_pairs_hook=unique_pairs)
        initial = x["initial_home_probability"]
        require(initial is None or (type(initial) in (float,int) and 0<=initial<=1),"initial")
        refs = x["evidence_ids"]
        require(isinstance(refs,list) and refs and all(isinstance(r,str) and r for r in refs)
                and set(refs)<={r["id"] for r in p["evidence_trace"]["items"]},"evidence")
        require(all(isinstance(x[k],str) and x[k].strip() for k in
                    ("model_view","reason","counterevidence","change_if","memory_use")),"missing")
        return {"status":"linked_self_report",**{k:x[k] for k in (
            "initial_home_probability","model_view","reason","counterevidence","change_if","memory_use","evidence_ids")}}
    except (ValueError,TypeError,KeyError,AttributeError):
        return {"status":"invalid"}


def production(ledger,at):
    by_game = defaultdict(list)
    for pid,(p,stamp) in ledger.rows["prediction"].items():
        if p.get("synthetic") or p.get("research",{}).get("variant","production")!="production":
            continue
        result = ledger.rows["result"].get(p["game_id"])
        tip = p["scheduled_tipoff_utc"]
        if result and utc(result[1])<=utc(at):
            tip = result[0]["actual_tipoff_utc"]
        if utc(stamp)>utc(at) or utc(stamp)>=utc(tip):
            continue
        by_game[p["game_id"]].append((utc(stamp),pid))
    return by_game


def side(prob):
    return "home" if prob>.5 else "away" if prob<.5 else "even"


def paired_feedback(root,ledger,rolling):
    groups = defaultdict(list)
    rows = []
    for pair in rolling.get("efficiency",{}).get("pairs",[]):
        pid = pair["prediction_id"]
        p,stamp = ledger.rows["prediction"][pid]
        q = read(root/pair["baseline_path"])
        base = q["models"]["efficiency"]["home_probability"]
        final = p["home_win_probability"]
        kind = ("tie" if "even" in (side(base),side(final)) else
                "reversed" if side(base)!=side(final) else "agreed")
        delta = pair["ai_errors"]["brier"]-pair["baseline_errors"]["brier"]
        row = dict(game_id=p["game_id"],prediction_id=pid,teams=[p["home_team"],p["away_team"]],
                   ai_home=final,efficiency_home=base,probability_delta=final-base,
                   direction=kind,brier_delta=delta,same_cutoff=pair["same_cutoff"],
                   evidence_status=card(p)["status"],freeze_utc=stamp)
        rows.append(row)
        groups[kind].append(delta)
    return {"cases":rows,"groups":{k:{"n":len(v),"mean_brier_delta":fmean(v),
                "lower_loss":sum(d<0 for d in v)} for k,v in groups.items()},
            "scope":"First freeze vs verified same-packet efficiency. Negative favors AI. Direction does not prove the AI saw the model."}


def inputs(c,quant,at):
    lock = c["game_lock"]
    v = quant.get("upcoming_previews",{}).get(lock["game_id"])
    if not v:
        return {"status":"unavailable"}
    brief = c.get("research_brief") or {}
    if brief.get("full_packet_status")!="within_age_limit":
        return {"status":"packet_not_admitted"}
    ref = (c.get("match_packet") or {}).get("sha256")
    if not (identity(v["fixture"])==identity(lock) and ref and
            (brief.get("packet") or {}).get("sha256")==ref and
            (v.get("packet") or {}).get("sha256")==ref and
            utc(quant["as_of_utc"])<=utc(at)<utc(lock["scheduled_tipoff_utc"])):
        return {"status":"stale_or_mismatched"}
    models = {}
    for name,m in v["models"].items():
        if not m or m.get("packet_sha256")!=ref:
            continue
        models[name] = {k:m.get(k) for k in ("home_probability","margin","total","assumptions")}
    rotation = v.get("rotation_absence_v1") or {}
    if rotation.get("packet_sha256")!=ref or set(rotation.get("teams",{}))!=set(c["teams"]):
        rotation = None
    probs = [x["home_probability"] for x in models.values() if type(x["home_probability"]) in (float,int)]
    return {"status":"preview_only" if probs else "no_same_packet_model",
            "as_of_utc":quant["as_of_utc"],"packet_sha256":ref,"models":models,
            "not_included":sorted(set(v["models"])-set(models)),
            "home_probability_range":[min(probs),max(probs)] if probs else None,
            "direction_disagreement":bool(probs and min(probs)<.5<max(probs)),
            "rotation_scenarios":rotation,"note":"No voting or averaging. Recheck source timestamps and current availability."}


def revision_audit(finals,ledger,at):
    rows = []
    for gid,final in finals.items():
        known = ledger.rows["result"].get(gid)
        if not known or utc(known[1])>utc(at) or known[0].get("synthetic"):
            continue
        p = final["home_win_probability"]
        initial = final["decision"].get("initial_home_probability")
        if p is None or initial is None:
            continue
        score = known[0]["final_score"]
        y = int(score["home"]>score["away"])
        rows.append(dict(game_id=gid,prediction_id=final["prediction_id"],
                         probability_delta=p-initial,brier_delta=(p-y)**2-(initial-y)**2,
                         changed_side=side(p)!=side(initial)))
    return {"n":len(rows),"games":rows,
            "mean_brier_delta":fmean(x["brier_delta"] for x in rows) if rows else None,
            "scope":"Latest eligible freeze vs self-reported initial judgment within that version. Not a blinded experiment."}


def attach(root,handoff,quant,ledger):
    at = handoff["generated_at_utc"]
    versions = production(ledger,at)
    finals = {}
    for gid,items in versions.items():
        _,pid = max(items)
        p,stamp = ledger.rows["prediction"][pid]
        finals[gid] = {**{k:p[k] for k in ("prediction_id","home_team","away_team","scheduled_tipoff_utc",
                        "home_win_probability","projected_home_score","projected_away_score")},
                       "freeze_utc":stamp,"version_count":len(items),"decision":card(p),
                       "source":"predictions/"+pid+"/data.json"}
    try:
        feedback = paired_feedback(root,ledger,handoff.get("rolling_comparison",{}))
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        feedback = {"status":"audit_error","error":type(exc).__name__,"cases":[],"groups":{}}
    handoff["ai_final"] = {"latest_by_game":finals,"efficiency_feedback":feedback,
                          "revision_audit":revision_audit(finals,ledger,at),"executor":"external_ai_required","note":"No model fallback for missing AI freezes."}
    for gid,c in handoff["pregame_contexts"].items():
        try:
            data = inputs(c,quant,at)
        except (KeyError,TypeError,ValueError,AttributeError):
            data = {"status":"invalid_preview"}
        cases = [x for x in feedback["cases"] if x["game_id"]!=gid and set(c["teams"])&set(x["teams"])
                 and recent(x["freeze_utc"],at,30)]
        cases.sort(key=lambda x:utc(x["freeze_utc"]),reverse=True)
        final = finals.get(gid)
        if final and identity(dict(final,game_id=gid))!=identity(c["game_lock"]):
            final = None
        if c.get("coverage_stale"):
            data = {"status":"stale_schedule"}
        c["ai_research"] = {"game_id":gid,"latest_ai":final,"model_review":data,
            "prior_comparisons":cases[:4],"instructions":"For initial pregame work, start with the .first.json file. If already exposed to estimates, report null for the initial probability. AI alone submits final numbers. See prompts/ai-final.md."}

def dashboard(handoff):
    data = handoff["ai_final"]
    finals = data["latest_by_game"]
    html = ["<section id='ai-final'><h2>AI 最终判断</h2><p>北京时间 · 主队胜率 · 比分按客队在前。模型范围仅供研究。</p>"]
    md = ["## AI 最终判断","","北京时间，客队在前。未冻结的比赛不显示正式胜率。","",
          "| 开球 | 比赛 | AI 正式判断 | 同包模型主胜范围 |","|---|---|---|---|"]
    missed = sum(v.get("initial_states",{}).get("missed",0) for v in handoff.get("daily_coverage",{}).values())
    waiting = sum(not v["ai_research"]["latest_ai"] for v in handoff["pregame_contexts"].values())
    notice = f"当前赛程窗口 · 待赛未冻结 {waiting} 场 · 已漏初版 {missed} 场 · 研究由外部 AI 执行"
    html.append("<p class='coverage'>"+notice+"</p>")
    md[2:2] = [notice,""]
    from datetime import timedelta
    def line(gid,g,comparison=None):
        when = (utc(g["scheduled_tipoff_utc"])+timedelta(hours=8)).strftime("%m-%d %H:%M")
        pair = g["away_team"]+" @ "+g["home_team"]
        final = g["ai_research"]["latest_ai"] if "ai_research" in g else finals.get(gid)
        reason = ""
        if final:
            p = final["home_win_probability"]
            label = f"主胜 {p:.1%}" if p is not None else "未给出概率"
            if final["projected_home_score"] is not None and final["projected_away_score"] is not None:
                label += f" · {final['projected_away_score']}–{final['projected_home_score']}"
            reason = final["decision"].get("reason","未记录结构化依据")
            url = "../"+final["source"]
            link = f"[{label}]({url})"
        else:
            label = link = "赛程需复核" if (comparison or {}).get("status")=="stale_schedule" else "等待 AI 冻结"
        span = (comparison or {}).get("home_probability_range")
        band = f"{span[0]:.1%} 至 {span[1]:.1%}" if span else "—"
        if (comparison or {}).get("direction_disagreement"):
            band += " · 方向分歧"
        html.append(f"<details><summary><span>{escape(when+' · '+pair)}</span>　{escape(label)}</summary><p>同包模型主胜范围 {escape(band)}</p>")
        if final:
            html.append(f"<p>{escape(reason)}</p><p>冻结时间 UTC {escape(final['freeze_utc'])}</p>")
            for key,title in (("counterevidence","反证"),("change_if","改判条件"),("memory_use","历史经验")):
                if key in final["decision"]:
                    html.append(f"<p><b>{title}</b>　{escape(final['decision'][key])}</p>")
        for model,v in (comparison or {}).get("models",{}).items():
            if isinstance(v.get("home_probability"),(int,float)):
                names = {"elo":"Elo","efficiency":"攻防效率","efficiency_hca":"效率与主场",
                         "opponent_ridge_v1":"对手强度","season_points_v1":"赛季均值",
                         "recent_points_v1":"近五场加权","recent_three_reset_v1":"三分修正"}
                html.append(f"<div>{escape(names.get(model,model))}　{v['home_probability']:.1%}</div>")
        html.append("</details>")
        md.append(f"| {when} | {pair} | {link} | {band} |")
    contexts = handoff["pregame_contexts"]
    for gid,c in sorted(contexts.items(),key=lambda x:x[1]["game_lock"]["scheduled_tipoff_utc"]):
        line(gid,{**c["game_lock"],"ai_research":c["ai_research"]},c["ai_research"]["model_review"])
    if not contexts:
        html.append("<p>当前无待赛材料</p>")
    html.append("<h3>最近五场已冻结判断</h3>")
    md.extend(["","### 最近五场已冻结判断","","| 开球 | 比赛 | AI 正式判断 | 赛前范围 |","|---|---|---|---|"])
    for gid in sorted((k for k in finals if k not in contexts),key=lambda k:finals[k]["freeze_utc"],reverse=True)[:5]:
        line(gid,finals[gid])
    html.append("<h3>AI 初版与独立效率基准</h3>")
    md.extend(["","### AI 初版与独立效率基准",""])
    for k,v in data["efficiency_feedback"]["groups"].items():
        label = {"reversed":"方向相反","agreed":"方向相同","tie":"至少一方五五开"}[k]
        msg = f"{label} · {v['n']} 场 · AI 误差较低 {v['lower_loss']} 场 · 平均 Brier 差 {v['mean_brier_delta']:+.4f}"
        html.append("<p>"+msg+"</p>")
        md.append("- "+msg)
    audit = data["revision_audit"]
    msg = f"可比较初判和终判的场次 {audit['n']}（初判由 AI 自报，未独立冻结）。"
    html.append("<p>"+msg+"</p>")
    md.append(msg)
    note = "负差表示 AI 概率误差较小。信息截止时间可能不同，方向相反不代表 AI 主动推翻模型。"
    html.append("<p>"+note+"</p></section>")
    return "".join(html),md+["",note,""]


def dispatch_links(out):
    """Enrich existing events only. Never create or retry a delivery here."""
    for row in out["batch"]:
        gid = row["game_id"]
        if row["phase"] in ("pregame","pretip"):
            row["ai_task"] = {"context":f"reports/automation/matchups/{gid}.json",
                              "guide":"prompts/ai-final.md","completion":"eligible_freeze" if row["phase"]=="pregame" else "eligible_revision_or_verified_no_change",
                              "freeze_deadline_utc":row["scheduled_tipoff_utc"]}
            if row["phase"]=="pregame":
                task=row["ai_task"]
                task["after_initial_context"]=task["context"]
                task["context"]=f"reports/automation/matchups/{gid}.first.json"
        elif row["phase"]=="postgame":
            row["ai_task"] = {"guide":"prompts/ai-final.md","context":"reports/automation/handoff.json",
                              "game_id":gid,"completion":"verified_review"}
