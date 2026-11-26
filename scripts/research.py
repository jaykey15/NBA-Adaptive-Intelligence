"""Research contract for 1.1. Legacy records retain their original rendering."""
from urllib.parse import urlparse
from records import require, utc

SECTIONS = {
    "identity":"核实赛前基础信息","team_strength":"比较球队基础实力","personnel":"实际阵容和球员表现分析",
    "tactics":"双方战术克制分析","schedule":"赛程、体能及外部变量","stress":"反向压力测试",
    "prediction":"建立预测结果","quarters":"四节走势推演","counterargument":"赛前反方审查","conclusion":"最终报告格式",
}


def narrative(d):
    """Numerical lead and section order have one source of truth."""
    def show(v):
        return "未知" if v is None else str(v)
    header = (f"{d['away_team']} @ {d['home_team']} | 主队胜率 {show(d['home_win_probability'])} | "
              f"主队 {show(d['projected_home_score'])}，客队 {show(d['projected_away_score'])} | "
              f"主队分差 {show(d['projected_margin'])} | 总分 {show(d['projected_total'])}")
    parts = [header]
    for i,(key,title) in enumerate(SECTIONS.items(),1):
        parts.append(f"## {i}. {title}\n\n{d['research']['sections'][key].strip()}")
    if "blowout_analysis" in d:
        b=d["blowout_analysis"]
        parts.append("## 11. 强弱差距与大胜路径（Blowout Analysis）")
        parts.append("优势方："+b["favorite"])
        for k,label in (("expanded","优势扩大"),("normal","正常比赛"),("upset","优势缩小/冷门")):
            x=b["scenarios"][k]
            parts.append("### "+label+"\n"+x["conditions"]+"；"+x["mechanism"]+"。观测："+"；".join(x["observable_indicators"])+"。来源："+",".join(x["source_ids"]))
        dist=b["distribution"]
        parts.append("分差概率状态："+dist["tail_status"]+"；分节状态："+dist["quarter_status"]+"；历史场数："+str(dist["sample_games"]))
        parts.append("主队/客队净胜≥10/20分："+ "；".join(k+"="+show(v) for k,v in dist["margin_probabilities"].items()))
        for q,x in dist["quarter_margin_distributions"].items():
            parts.append(q+" 单节="+show(x["single"])+"；累计="+show(x["cumulative"]))
        parts.append(dist["basis"])
    if "media_intelligence" in d:
        from media_intelligence import render_lines
        parts.extend(render_lines(d["media_intelligence"]))
    if "data_utilization" in d:
        a=d["data_utilization"];parts.append("## 13. 数据使用审计")
        for r in a["modules"]:
            parts.append(r["module"]+"｜"+r["status"]+"｜"+str(len(r["values"]))+"项核对值；"+r["interpretation"]+"；限制："+r["limitations"])
        parts.append("伤病核验："+a["current_injury_check"]["status"]+"；"+a["current_injury_check"]["detail"])
        parts.append("综合："+a["synthesis"]+"；反方："+a["adversarial_check"])
    if "evidence_trace" in d:
        from evidence_trace import prediction_lines
        parts.extend(prediction_lines(d))
    if "role_transition" in d:
        from player_roles import prediction_lines as role_lines
        parts.extend(role_lines(d))
    return "\n\n".join(parts)


def validate_research(d):
    research = d["research"]
    refs = {s["source_id"]:s for s in d["source_references"]}
    teams = (d["home_team"], d["away_team"])
    audit = research["audit"]
    require(utc(d["data_cutoff_utc"]) <= utc(audit["reviewed_at_utc"]) <= utc(d["prediction_created_at_utc"]),
            "Audit must follow cutoff and precede publication")
    require(d["analysis_markdown"] == narrative(d), "Report differs from the canonical forecast and reviewed sections")
    def check_ids(row):
        ids = row["source_ids"]
        require(set(ids) <= refs.keys() and len(set(ids)) == len(ids), "Invalid research evidence references")
    for section,check in audit["checks"].items():
        check_ids(check)
        if check["status"] == "confirmed":
            require(check["source_ids"], "Confirmation needs traceable evidence")
        if section == "game_identity" and check["status"] == "confirmed" and not d["synthetic"]:
            def official_match(key):
                host = urlparse(refs[key]["url"]).hostname or ""
                return (host == "nba.com" or host.endswith(".nba.com")) and d["game_id"] in urlparse(refs[key]["url"]).path
            require(any(official_match(key) for key in check["source_ids"]), "Game ID lacks a matching NBA game URL")
    for windows in research["windows"].values():
        for name,row in windows.items():
            if row is None:
                continue
            check_ids(row)
            if name in ("last5","last10"):
                require(row["sample_games"] <= int(name[4:]), "Statistical window too large")
            require(row["sample_games"] > 0, "Use null for an empty statistical window")
            require(row["opponent_strength"] is None or row["strength_definition"], "Undefined schedule strength")
    for row in [*(research["players"] or []),*research["original_scenarios"].values()]:
        check_ids(row)
        require(row["team"] in teams,"Research player/scenario team mismatch")
    odds = research["two_way_odds"]
    if odds:
        require(odds["source_id"] in refs and utc(odds["observed_at_utc"]) <= utc(d["data_cutoff_utc"]), "Invalid market cutoff/source")
    require(research["context_flags"]["favorite"] in (*teams,None), "Favorite not playing")
    from blowout import validate_structure
    validate_structure(d)
    from media_intelligence import validate as validate_media
    validate_media(d,teams,d["data_cutoff_utc"])
    from evidence_trace import validate_prediction as validate_trace
    validate_trace(d)
    from player_roles import validate_prediction as validate_roles
    validate_roles(d)


def quality_report(d):
    refs = d["source_references"]
    out = {"prediction_id":d["prediction_id"],"schema":d.get("schema_version","1.0"),
           "structural_validation":"passed","unavailable_fields":d["missing_data"],
           "sources":{s["source_id"]:{"url":s["url"],"grade":s["grade"],"covers":s["covers"],
                         "retrieved":s["retrieved_at_utc"]} for s in refs}}
    if "research" not in d:
        return dict(out,source_verification="legacy_no_structured_attestation",research_quality="ungraded")
    audit = d["research"]["audit"]
    checks = audit["checks"]
    statuses = {v["status"] for v in checks.values()}
    quality = "conflicted" if "conflict" in statuses else ("complete_attestation" if statuses == {"confirmed"} else "incomplete")
    return dict(out,source_verification="attributed_review",review=audit,research_quality=quality,
                narrative_check="canonical_lead_and_sections_match",review_scope="URL/ID mapping and timing are machine-checked; semantic support is the named reviewer's assessment.")


def recheck(ledger,d,stamp):
    """Compare observations collected separately to the exact frozen JSON pointers."""
    pair = ledger.rows["prediction"].get(d["prediction_id"])
    require(pair and pair[0]["game_id"]==d["game_id"] and utc(pair[1])<=utc(stamp),"Audit needs earlier frozen prediction")
    prediction = pair[0]
    findings = []
    for row in d["observations"]:
        require(utc(row["retrieved_at_utc"])<=utc(stamp),"Future independent observation")
        target = prediction
        for key in row["path"][1:].split("/"):
            key = key.replace("~1","/").replace("~0","~")
            if isinstance(target,list):
                require(key.isdigit() and int(key)<len(target),"Unknown audit array index")
                target = target[int(key)]
            else:
                require(isinstance(target,dict) and key in target,"Unknown audit path")
                target = target[key]
        require(not isinstance(target,(list,dict)),"Expected a scalar audit target")
        if d["method"]=="second_source":
            section = row["path"].split("/")[1]
            require(not any(s["url"]==row["source_url"] and section in s["covers"]
                            for s in prediction["source_references"]),"Second source repeats original field source")
        verdict = "unverified" if target is None or row["observed"] is None else (
            "matched" if target==row["observed"] else "conflict")
        findings.append(dict(row,frozen_value=target,verdict=verdict))
    return {"audit_id":d["audit_id"],"prediction_id":d["prediction_id"],"method":d["method"],
            "reviewer":d["reviewer"],"observations":findings}
