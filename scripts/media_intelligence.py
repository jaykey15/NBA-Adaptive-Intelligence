"""Attributed, cutoff-safe media research. Frozen in forecast/review bundles, no sentiment model."""
from records import utc,require
from datetime import timedelta
PRE_PHASES={"previous_game_postgame","practice_shootaround","current_pregame","latest_team_news"}
POST_PHASES={"postgame_coach","postgame_player","postgame_team_news","independent_reporting"}

def validate_phases(d,phase,cutoff,final=None):
    refs={x["source_id"]:x for x in d["source_references"]}; limit=utc(cutoff)
    phases=PRE_PHASES if phase=="pregame" else POST_PHASES
    for team in d["media_intelligence"]["teams"]:
        rows=team.get("phase_checks",[])
        require(len(rows)==len(phases) and {r["phase"] for r in rows}==phases,"Media temporal coverage missing")
        for r in rows:
            checked=utc(r["checked_at_utc"]);ids=set(r["source_ids"])
            require(checked<=limit and limit-checked<=timedelta(hours=6),"Media search stale or future")
            if final:require(checked>=utc(final),"Postgame search before actual final")
            require(ids<=refs.keys(),"Unknown media phase source")
            require(all(utc(refs[i]["retrieved_at_utc"])<=checked and "media_intelligence" in refs[i]["covers"] for i in ids),"Media phase source timing or mapping invalid")
            if r["status"]=="found":
                items=[x for x in team["items"] if ids&set(x["source_ids"])]
                require(ids and items,"Found phase needs attributed finding")
                if r["phase"] in ("postgame_coach","postgame_player"):
                    role=r["phase"].split("_")[1]
                    require(any(x["role"]==role for x in items),"Wrong postgame interview speaker")
                if r["phase"]=="current_pregame":
                    require(any(limit-utc(x["observed_at_utc"])<=timedelta(hours=24) for x in items),"Current pregame finding not current")
            else:
                require(not ids,"No-finding phase must not claim finding sources")
INTERVIEW_PHASES={"previous_game_postgame","practice_shootaround","current_pregame","postgame_coach","postgame_player"}
INTERVIEW_TYPES={"direct_statement","attributed_reporting"}
INTERVIEW_MARKER="content_status=statement_read;"

def validate_interview_admission(d,phase,cutoff,final=None):
    """New admission only. Check attributed-content metadata, not the truth of a quote.
    Never require a successful interview; honest no-content states are allowed.
    """
    limit=utc(cutoff)
    for team in d["media_intelligence"]["teams"]:
        for row in team["phase_checks"]:
            name=row["phase"]
            if name not in INTERVIEW_PHASES or row["status"]!="found":
                continue
            require(row.get("detail","").startswith(INTERVIEW_MARKER),
                    "Interview found needs actual statement-read attestation")
            ids=set(row["source_ids"])
            roles={name.split("_",1)[1]} if name in {"postgame_coach","postgame_player"} else {"coach","player"}
            matching=set()
            for item in team["items"]:
                if item.get("role") not in roles or item.get("evidence_type") not in INTERVIEW_TYPES or item.get("event_time_status")!="confirmed":
                    continue
                observed=utc(item["observed_at_utc"])
                if observed>limit or (name=="current_pregame" and limit-observed>timedelta(hours=24)):
                    continue
                if phase=="postgame" and final and observed<utc(final):
                    continue
                matching.update(ids & set(item["source_ids"]))
            require(bool(ids) and matching==ids,
                    "Interview found needs matching attributed coach/player content for every phase source")

CHANNELS={"official_team","league_media","beat_reporting","player_media"}

def validate(d,teams,cutoff,phase="pregame",final=None,prediction=None):
    m=d.get("media_intelligence")
    if m is None:return
    refs={x["source_id"]:x for x in d["source_references"]}; limit=utc(cutoff)
    require(len(m["teams"])==2 and {t["team"] for t in m["teams"]}==set(teams),"Media coverage must include both teams")
    seen=set()
    for t in m["teams"]:
        checks=t["checks"]
        require(len(checks)==len(CHANNELS) and {x["channel"] for x in checks}==CHANNELS,"Check every media channel exactly once")
        require(all(utc(x["checked_at_utc"])<=limit for x in checks),"Future media search")
        if t["items"]:require(any(x["status"]=="found" for x in checks),"Media findings need a found search")
        for x in t["items"]:
            require(x["id"] not in seen,"Duplicate media item");seen.add(x["id"])
            ids=x["source_ids"]
            require(set(ids)<=refs.keys(),"Unknown media source")
            require(all("media_intelligence" in refs[i]["covers"] for i in ids),"Media source mapping missing")
            observed=utc(x["observed_at_utc"])
            require(observed<=limit and all(observed<=utc(refs[i]["retrieved_at_utc"])<=limit for i in ids),"Media observation outside evidence time")
            if phase=="postgame" and final and x["event_time_status"]=="confirmed":
                require(observed>=utc(final),"Postgame statement predates final; use pregame evidence instead")
            if x["event_time_status"]=="uncertain" or x["evidence_type"]=="unverified":
                require(x["application"]=="context_only","Uncertain or unverified media is context only")
            if x["application"]=="verified_fact":
                require(x["evidence_type"]=="official_action" and any(refs[i]["grade"]=="official" for i in ids),"Only verified official actions can be facts; statements are attributed claims")
            if x["topic"] in ("effort","chemistry"):
                require(x["application"]!="verified_fact","Team atmosphere is not an objectively established fact")
    if any("phase_checks" in t for t in m["teams"]):
        validate_phases(d,phase,cutoff,final)
    if phase=="postgame":
        original={x["id"] for t in (prediction or {}).get("media_intelligence",{}).get("teams",[]) for x in t["items"]}
        rows=m["pregame_checks"]
        require(len(rows)==len(original) and {x["item_id"] for x in rows}==original,"Review every frozen media finding")
        for x in rows:
            require(set(x["source_ids"])<=refs.keys(),"Unknown media review source")
            if x["verdict"]!="unknown":require(x["source_ids"],"Media verdict needs evidence")

def gate(ledger,kind,d):
    if not (ledger.root/"config/media_intelligence.json").is_file():return
    if kind=="prediction":
        require("media_intelligence" in d,"New prediction requires both-team media research")
        if (ledger.root/"config/research_pipeline.json").exists():
            validate_phases(d,"pregame",d["data_cutoff_utc"])
            validate_interview_admission(d,"pregame",d["data_cutoff_utc"])
    if kind=="review":
        pair=ledger.rows["prediction"].get(d["prediction_id"])
        if pair and ("media_intelligence" in pair[0] or (ledger.root/"config/research_pipeline.json").exists()):
            require("media_intelligence" in d,"Review requires linked media evidence checks")
            if (ledger.root/"config/research_pipeline.json").exists():
                result=ledger.rows["result"].get(d["game_id"])
                require(result is not None,"Postgame media needs verified final")
                validate_phases(d,"postgame",d["reviewed_at_utc"],result[0]["final_at_utc"])
                validate_interview_admission(d,"postgame",d["reviewed_at_utc"],result[0]["final_at_utc"])

def render_lines(m):
    lines=["## 12. 赛前采访及球队动态"]
    for t in m["teams"]:
        lines.append("### "+t["team"])
        lines.append("检索覆盖："+"；".join(c["channel"]+"="+c["status"]+"（"+c["detail"]+"）" for c in t["checks"]))
        if "phase_checks" in t:
            lines.append("时段核验："+"；".join(c["phase"]+"="+c["status"]+"（"+c["detail"]+"）" for c in t["phase_checks"]))
        lines.append(t["summary"])
        for x in t["items"]:
            lines.append(x["id"]+"｜"+x["speaker"]+"｜"+x["topic"]+"｜"+x["statement_summary"]+"；解读："+x["interpretation"]+"；用途："+x["application"]+"；待核验："+x["test_indicator"]+"；来源："+",".join(x["source_ids"]))
    lines.append(m["impact_summary"])
    return lines

def prior_media(ledger,teams,at,limit=5):
    """Read prior reviews only if admitted before the new research cutoff; no carry-forward availability."""
    from working_memory import recent,result_recent,ROLE_MEDIA_DAYS
    result=[];seen=set()
    for d,t in sorted(ledger.rows["review"].values(),key=lambda x:utc(x[1]),reverse=True):
        if not recent(t,at,ROLE_MEDIA_DAYS) or d["game_id"] in seen or "media_intelligence" not in d:continue
        if "result" in ledger.rows and not result_recent(ledger,d["game_id"],at,ROLE_MEDIA_DAYS):continue
        m=d["media_intelligence"]
        selected=[x for x in m["teams"] if x["team"] in teams]
        if not selected:continue
        seen.add(d["game_id"])
        refs={x["source_id"]:x for x in d["source_references"]}
        result.append({"game_id":d["game_id"],"prediction_id":d["prediction_id"],"recorded_at_utc":t,
            "teams":selected,"source_references":[refs[i] for i in sorted({i for x in selected for y in x["items"] for i in y["source_ids"]})],
            "note":"Historical attributed observations only; verify current roles, availability and tactics. Do not infer stable chemistry."})
    return result[:limit]
