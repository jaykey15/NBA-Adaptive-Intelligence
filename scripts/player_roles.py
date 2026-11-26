"""Separate role intentions, observed execution and impact."""
from records import require,utc
from evidence_trace import media_items
ROLES={"primary_initiator","secondary_initiator","pick_roll_handler","primary_finisher","off_ball","defensive_assignment","development_priority"}
DIRECT={"tracking","tagged_video"}
def direct(role,method):
    return method in DIRECT or (role=="pick_roll_handler" and method=="playtype")
def validate_prediction(d):
    data=d.get("role_transition")
    if data is None:return
    refs={x["source_id"]:x for x in d["source_references"]}
    media=media_items(d);trace={x["id"]:x for x in d.get("evidence_trace",{}).get("items",[])}
    media_team={x["id"]:t["team"] for t in d.get("media_intelligence",{}).get("teams",[]) for x in t["items"]}
    require(len(data["teams"])==2 and {t["team"] for t in data["teams"]}=={d["home_team"],d["away_team"]},"Roles must cover both teams")
    seen=set()
    for t in data["teams"]:
        require(len(t["roles"])==7 and {x["role"] for x in t["roles"]}==ROLES,"Seven role dimensions required for each team")
        for x in t["roles"]:
            require(x["id"] not in seen,"Duplicate role ID");seen.add(x["id"])
            ids=set(x["source_ids"]);mids=set(x["media_item_ids"]);eids=set(x["evidence_ids"])
            require(ids<=refs.keys() and mids<=media.keys() and eids and eids<=trace.keys(),"Unknown role evidence")
            require(all(media_team[mid]==t["team"] for mid in mids),"Role media belongs to wrong team")
            require(all("role_transition" in refs[i]["covers"] for i in ids),"Role source mapping missing")
            require(ids<=set().union(*(set(trace[i]["source_ids"]) for i in eids)) and mids<=set().union(*(set(trace[i]["media_item_ids"]) for i in eids)),"Role must link sources and media to evidence trace")
            for mid in mids:require(set(media[mid]["source_ids"])<=ids,"Missing role media source")
            for m in x["measurements"]:require(set(m["source_ids"])<=ids,"Unlinked role metric")
            basis=x["change_basis"];status=x["status"]
            if status!="unknown":require(ids,"Known role needs evidence")
            if status=="unknown":require(basis=="insufficient","Unknown role requires insufficient evidence label")
            if basis=="coach_intent":require(any(media[i]["role"]=="coach" and media[i]["evidence_type"]=="direct_statement" for i in mids),"Coach intent requires actual attributed statement")
            if status in ("stable","observed_change"):
                require(basis=="direct_observation","Intent or proxy cannot prove observed role")
                require(x["expected_players"] and any(direct(x["role"],m["method"]) for m in x["measurements"]),"Observed role needs direct observation and identified players")
            if status=="expected_change":
                require(x["expected_players"] and basis!="insufficient","Expected change needs identified actors and evidence")
            if basis in ("coach_intent","attributed_reporting","indirect_proxy","insufficient"):
                require(not any("margin_delta" in trace[i] for i in eids),"Intent/proxy alone cannot justify quantified role adjustment")
def validate_review(d,p):
    data=d.get("role_transition_review")
    if data is None:return
    original={x["id"]:x for t in p.get("role_transition",{}).get("teams",[]) for x in t["roles"]}
    rows=data["checks"];refs={x["source_id"]:x for x in d["source_references"]};media=media_items(d)
    trace={x["item_id"]:x for x in d.get("evidence_review",{}).get("checks",[])}
    require(len(rows)==len(original) and {x["role_id"] for x in rows}==original.keys(),"Review each frozen role exactly once")
    for x in rows:
        old=original[x["role_id"]];ids=set(x["source_ids"]);mids=set(x["media_item_ids"]);eids=set(x["evidence_review_ids"])
        require(ids<=refs.keys() and mids<=media.keys() and eids<=trace.keys() and eids==set(old["evidence_ids"]),"Role review must link original evidence review")
        require(all("role_transition_review" in refs[i]["covers"] for i in ids),"Role review source mapping missing")
        for mid in mids:require(set(media[mid]["source_ids"])<=ids,"Missing postgame role media source")
        for m in x["measurements"]:require(set(m["source_ids"])<=ids,"Unknown role review measurement source")
        if x["execution"] in ("consistent","different","partial"):
            require(ids and x["actual_players"] and direct(old["role"],x["basis"]),"Role execution requires direct evidence, not statement or box proxy")
            require(any(m["method"]==x["basis"] for m in x["measurements"]),"Direct execution requires measured/tagged observation")
        if x["effect"] in ("supported","mixed","missed"):
            require(ids and x["measurements"] and x["execution"] in ("consistent","different","partial"),"Role impact needs observed execution and measurements")
def gate(ledger,kind,d):
    if not (ledger.root/"config/player_role_transition.json").exists():return
    if kind=="prediction":require("role_transition" in d,"New prediction requires seven-role research for both teams")
    if kind=="review":
        p=ledger.rows["prediction"].get(d["prediction_id"])
        if p and "role_transition" in p[0]:require("role_transition_review" in d,"Review requires frozen role checks")
def prediction_lines(d):
    data=d["role_transition"];lines=["## 15. 球员战术角色变化",data["summary"]]
    for t in data["teams"]:
        lines.append("### "+t["team"]+"｜"+t["summary"])
        for x in t["roles"]:
            lines.append(x["id"]+"｜"+x["role"]+"｜"+x["status"]+"｜"+(", ".join(x["baseline_players"]) or "未知")+" → "+(", ".join(x["expected_players"]) or "未知")+"；基线："+x["baseline_window"]+" / "+x["baseline_basis"]+"；依据："+x["change_basis"]+"；机制："+x["mechanism"]+"；对位影响："+x["matchup_effect"]+"；替代解释："+x["alternative_explanation"]+"；验证："+x["verification"]+"；证据："+",".join(x["evidence_ids"])+"；来源："+",".join(x["source_ids"]))
    return lines
def review_lines(d):
    data=d["role_transition_review"];lines=["## 球员战术角色验收",data["summary"]]
    for x in data["checks"]:lines.append(x["role_id"]+"｜执行："+x["execution"]+"；影响："+x["effect"]+"；"+x["finding"]+"；替代解释："+x["alternative_explanation"]+"；经验："+x["lesson"])
    return lines
def prior_roles(ledger,teams,at,limit=5):
    from working_memory import result_recent,ROLE_MEDIA_DAYS
    out=[];seen=set()
    for d,t in sorted(ledger.rows["review"].values(),key=lambda v:utc(v[1]),reverse=True):
        if utc(t)>utc(at) or d["game_id"] in seen or "role_transition_review" not in d:continue
        p,stamp=ledger.rows["prediction"][d["prediction_id"]]
        r,rs=ledger.rows["result"][d["game_id"]]
        if utc(stamp)>=utc(r["actual_tipoff_utc"]) or utc(rs)>utc(at) or not result_recent(ledger,d["game_id"],at,ROLE_MEDIA_DAYS):continue
        subset=[x for x in p.get("role_transition",{}).get("teams",[]) if x["team"] in teams]
        if not subset:continue
        ids={x["id"] for team in subset for x in team["roles"]}
        out.append({"game_id":d["game_id"],"prediction_id":d["prediction_id"],"reviewed_at_utc":t,"roles":subset,"checks":[x for x in d["role_transition_review"]["checks"] if x["role_id"] in ids],"pregame_sources":p["source_references"],"postgame_sources":d["source_references"],"note":"Historical role observations; recheck current roster, coach and context. No automatic causal or forecast weight."})
        seen.add(d["game_id"])
        if len(out)>=limit:break
    return out
