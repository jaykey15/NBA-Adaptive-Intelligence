"""Private static multi-game report and game-grouped, chronological checkpoint evaluation."""
from html import escape
from statistics import fmean
from pathlib import Path
from providers import instant
from records import read


def evaluate(forecasts,results,observation_index,pregame=None):
    games={}
    for f in sorted(forecasts,key=lambda f:instant(f["generated_at_utc"])):
        gid=f["game_id"]
        if gid not in results: continue
        r=results[gid][0]
        if pregame is not None:
            source=pregame.get(f["pregame_prediction_id"])
            if not source or instant(source[1])>=instant(r["actual_tipoff_utc"]): continue
        o=observation_index.get(f["current_observation_id"])
        if (not o or f["game_id"]!=o["game_id"] or
            not instant(r["actual_tipoff_utc"])<=instant(o["retrieved_at_utc"])<=instant(f["data_cutoff_utc"])<=instant(f["generated_at_utc"])<instant(r.get("final_time_bounds",{}).get("lower_utc",r["final_at_utc"]))):
            continue
        home=r["final_score"]["home"]>r["final_score"]["away"]
        games.setdefault(gid,{}).setdefault(f.get("checkpoint",str(f["period"])),{
            "period":f["period"],"model_version":f["model_version"],"live_brier":(f["current_home_probability"]-home)**2,
            "baseline_brier":(f["score_time_baseline"]-home)**2,
            "pregame_brier":(f["original_home_probability"]-home)**2 if f["original_home_probability"] is not None else None,
            "margin_error":abs(f["projected_final_margin"]-r["final_score"]["home"]+r["final_score"]["away"])})
    ids=sorted(games,key=lambda gid:(instant(results[gid][0]["actual_tipoff_utc"]),gid))
    # All checkpoints of a game stay in one partition. Frozen formula has no fitted parameters.
    split=int(len(ids)*.8)
    cohorts={}
    for name,group in (("development",ids[:split]),("holdout",ids[split:])):
        vals=list(games[i].values() for i in group)
        cohorts[name]={"game_ids":group,"independent_games":len(group),"checkpoints":sum(map(len,vals)),
                       "metrics":{k:fmean(per_game) if (per_game:=[fmean(v) for g in vals
                                  if (v:=[row[k] for row in g if row[k] is not None])]) else None
                                  for k in ("live_brier","baseline_brier","pregame_brier","margin_error")}}
    return {"status":"exploratory_no_independent_validation","comparison":"paired, equal game weight",
            "cohorts":cohorts,"checkpoints":games}


def publish(root,books,ledger,latest,forecasts):
    from courtside import existing,save
    from livegame import rows
    from analytics import summarize
    from providers import STAMP
    from live_readiness import readiness,current_checkpoint
    from longitudinal import refresh_packets,catalog
    refresh_packets(root,ledger,STAMP())
    catalog(root,ledger,books,STAMP())
    from research_brief import build_index
    build_index(root,STAMP())

    quant={}
    if (root/"config/quantitative.json").exists():
        from quantitative import build as build_quantitative
        quant=build_quantitative(root,ledger,books,STAMP(),archive=True)
    report_at=STAMP()
    cfg=existing(root/"config/operations.json",{"stale_seconds":300})
    obs={o["observation_id"]:o for o in rows(root/"live/observations")}
    alerts={}
    for e in rows(root/"live/events"):
        if "alert_id" in e: alerts.setdefault(e["game_id"],[]).append(e)
    scored=evaluate(forecasts,ledger.rows["result"],obs,ledger.rows["prediction"])
    save(root/"live/evaluation/latest.json",scored)
    performance=summarize(ledger,STAMP())
    from operational_handoff import build_handoff
    handoff=build_handoff(root,books,ledger,obs,forecasts,report_at)
    from supervision import review_quality
    audit_items=handoff.get("supervision",{}).get("items",[])
    from ai_final import attach, dashboard
    try:
        attach(root,handoff,quant,ledger)
        header, ai_md = dashboard(handoff)
    except (ValueError,KeyError,TypeError,AttributeError,OSError,IndexError) as exc:
        print("::warning::AI decision report unavailable: "+type(exc).__name__)
        header, ai_md = "<p>AI 决策报告生成失败</p>",["AI 决策报告生成失败"]
        handoff["ai_report_error"]=type(exc).__name__
    pages=[header]
    def display(value):
        return "—" if value is None else str(value).replace("|","／").replace("\n"," ")
    md=["# NBA 比赛研究", "", "下方赛中明细按主队在前。静态快照并非实时比分；读取时必须另行核验当前比赛钟与源端时间。", "",
        f"正式完赛样本 {performance['sample_games']} 场 · 胜负准确率 {display(performance['metrics']['accuracy']['value'])} · Brier {display(performance['metrics']['brier']['value'])}。",
        "", "[累计成绩](../reports/latest.md) · [赛中独立评价](../live/evaluation/latest.json) · [最新采集时间与异常](../reports/automation/latest.json)"]

    md[2:2]=ai_md
    def cell(x):
        return escape("待核实" if x is None else str(x))
    for day,b in sorted(books.items()):
        queue=existing(root/"jobs"/(day+".json"),{})
        summary=[]
        for gid,g in sorted(b["games"].items(),key=lambda pair:pair[1]["scheduled_tipoff_utc"]):
            ps=[(d,t) for d,t in ledger.rows["prediction"].values() if d["game_id"]==gid and d.get("research",{}).get("variant")!="challenger"]
            d=max(ps,key=lambda item:instant(item[1]))[0] if ps else {}
            o=latest.get(gid,{})
            fc=next((f for f in reversed(forecasts) if f["game_id"]==gid),{})
            gate=readiness(o,report_at,cfg["stale_seconds"])
            same_checkpoint=current_checkpoint(o,fc,gate)
            forecasts_g=[f for f in forecasts if f["game_id"]==gid and f["deviations_from_pregame"]]
            first=next((f["data_cutoff_utc"] for f in forecasts_g if any(v.get("margin_delta",0)!=0 for v in f["deviations_from_pregame"])),None)
            players={}
            for side,team in o.get("sides",{}).items():
                projected={p["player"]:p for p in d.get("player_projections") or []}
                for p in team["players"] or []:
                    if p["name"] in projected:
                        stats=p["statistics"] or {}
                        players[p["name"]]={"points":stats.get("points"),"fouls":stats.get("foulsPersonal"),
                                            "minutes":stats.get("minutes"),"pregame_points":projected[p["name"]]["points"]}
            q={phase:queue.get(gid+"-"+phase,{}).get("state") for phase in ("initial","injury","lineup","review")}
            summary.append({"game_id":gid,"teams":g["away_team"]+" @ "+g["home_team"],"tip":g["beijing_time"],
                            "review_quality":review_quality(gid,[p["prediction_id"] for p,t in ps if p["prediction_id"] in ledger.rows["review"]],audit_items),
                            "schedule_status":g.get("disposition") or g["status_text"],"jobs":q,
                            "prediction_ids":[p["prediction_id"] for p,t in ps],"home_win_probability":d.get("home_win_probability"),
                            "pregame_home_away":[d.get("projected_home_score"),d.get("projected_away_score")],
                            "status":o.get("status_text"),"score_home_away":[o.get("sides",{}).get(k,{}).get("score") for k in ("home","away")],
                            "period":o.get("period"),"clock":o.get("game_clock"),"retrieved":o.get("retrieved_at_utc"),
                            "event_lag_seconds_at_retrieval":o.get("lag_seconds"),"quality":o.get("data_quality"),
                            "players":players,"alerts":alerts.get(gid,[])[-10:],"latest_live_forecast":fc or None,"live_readiness_at_report":gate,"checkpoint_is_current_at_report":same_checkpoint,"first_observed_margin_difference":first})
        info={"report_generated_at_utc":report_at,"research_date":day,"coverage":"retained_stale" if b.get("coverage_stale") else ("published" if "source_url" in b else "unknown"),
              "scheduled_count":len(summary) if "source_url" in b else None,
              "with_frozen_prediction":sum(bool(s["prediction_ids"]) for s in summary),
              "completed_reviews":sum(s["review_quality"]!="not_archived" for s in summary),
              "quality_accepted_reviews":sum(s["review_quality"]=="accepted" for s in summary),
              "independently_audited_reviews":sum(s["review_quality"] in ("accepted","needs_correction","audit_incomplete") for s in summary),"games":summary}
        save(root/"daily"/(day+".json"),info)
        pages.append(f"<h2>{day} · 北京时间</h2><p>官方赛程 {cell(info['scheduled_count'])} 场，已冻结 {info['with_frozen_prediction']} 场，复盘已入库 {info['completed_reviews']} 场，质量合格 {info['quality_accepted_reviews']} 场。</p>")
        md.extend(["",f"## {day} · 北京时间","",f"覆盖 {info['coverage']}，赛程 {display(info['scheduled_count'])} 场，已冻结 {info['with_frozen_prediction']} 场，复盘已入库 {info['completed_reviews']} 场，质量合格 {info['quality_accepted_reviews']} 场。",
                   "", "| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |",
                   "|---|---|---:|---|---|---|---:|---|"])
        for s in summary:
            ids=s["prediction_ids"]
            match=("["+s["teams"]+"](../predictions/"+ids[-1]+"/report.md)") if ids else s["teams"]
            def pair(ps): return "–".join(map(display,ps)) if any(x is not None for x in ps) else "—"
            def pct(p): return f"{p:.0%}" if p is not None else "—"
            md.append("| "+" | ".join([match,s["tip"][11:16],pct(s["home_win_probability"]),pair(s["pregame_home_away"]),
                        pair(s["score_home_away"]),display(s["status"] or s["schedule_status"]),
                        pct((s["latest_live_forecast"] or {}).get("current_home_probability")) if s["checkpoint_is_current_at_report"] else "—",display(s["review_quality"])])+" |")
            def score(pair):
                return " / ".join(cell(n) for n in pair)
            pages.append(f"<details open><summary>{cell(s['teams'])} · {cell(s['tip'][11:16])} · {cell(s['status'] or s['schedule_status'])}</summary>"
                         f"<p>主 / 客赛前 {score(s['pregame_home_away'])}　观测 {score(s['score_home_away'])}　节次 {cell(s['period'])}　计时 {cell(s['clock'])}</p>")
            values={"数据取得 UTC":s["retrieved"],"抓取时事件延迟（秒）":s["event_lag_seconds_at_retrieval"],
                    "质量提示":s["quality"],"复盘质量":s["review_quality"],"研究任务":s["jobs"],"重点球员":s["players"],"最近异常及证据":s["alerts"],"报告生成时的时效状态":s["live_readiness_at_report"],"历史赛中预测检查点（非当前概率）":s["latest_live_forecast"]}
            import json
            pages.append("<dl>"+"".join("<dt>"+cell(k)+"</dt><dd><pre>"+cell(json.dumps(v,ensure_ascii=False,indent=2) if isinstance(v,(list,dict)) else v)+"</pre></dd>" for k,v in values.items())+"</dl></details>")
    body="<!doctype html><html lang='zh'><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>NBA 每日研究</title><style>body{max-width:60rem;margin:2rem auto;padding:0 1rem;font:16px/1.55 system-ui;color:#152536}summary,h1{font-weight:700}details{border-top:1px solid #bbc6d0;padding:.6rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}dt{color:#37637a}dd{margin-left:1rem}#ai-final{background:#f3f7fa;border-radius:16px;padding:1rem;margin:1rem 0}#ai-final summary{cursor:pointer;color:#154b5e}#ai-final summary span{display:inline-block;min-width:15rem;color:#19344a}#ai-final .coverage{background:#12374b;color:white;padding:.8rem;border-radius:8px}#ai-final details{border-color:#d5e1e7;overflow-wrap:anywhere}#ai-final h2{margin:0}</style><h1>NBA 每日研究</h1>"
    body+=f"<p>静态快照 UTC {cell(report_at)}，读取时请重新核验即时比分和时钟。</p><p>正式完赛样本 {performance['sample_games']} 场。赛中评价按比赛分组。</p>"+"".join(pages)+"</html>"
    path=root/"dashboard/index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(body,encoding="utf-8")
    from matchup_scope import publish as publish_matchups
    publish_matchups(root,handoff)
    save(root/"reports/automation/handoff.json",handoff)
    from reliability import publish as publish_reliability
    publish_reliability(root,ledger,books,STAMP())
    if (root/"config/market_benchmark.json").exists():
        from market_benchmark import prospective as build_market_benchmark
        build_market_benchmark(root,ledger,STAMP())
    if (root/"config/totals_live_v185.json").exists():
        from live_dynamic import evaluate as evaluate_dynamic
        evaluate_dynamic(root,ledger,STAMP(),read(root/"config/totals_live_v185.json")["live"])
    md.extend(["","[自动研究交接：待办、逐版数值复盘和知识回读](../reports/automation/handoff.json)"])
    (path.parent/"README.md").write_text("\n".join(md)+"\n",encoding="utf-8")

