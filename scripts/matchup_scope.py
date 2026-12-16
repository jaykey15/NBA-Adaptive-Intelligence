"""Single-game research scope. Structural/source mapping checks, not a web crawler.
Current roster attestations are never inferred from historical player logs."""
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse
import re
import unicodedata
from records import require,utc,encode

TEAM_IDS=dict(ATL=1610612737,BOS=1610612738,CLE=1610612739,NOP=1610612740,CHI=1610612741,DAL=1610612742,DEN=1610612743,GSW=1610612744,HOU=1610612745,LAC=1610612746,LAL=1610612747,MIA=1610612748,MIL=1610612749,MIN=1610612750,BKN=1610612751,NYK=1610612752,ORL=1610612753,IND=1610612754,PHI=1610612755,PHX=1610612756,POR=1610612757,SAC=1610612758,SAS=1610612759,OKC=1610612760,TOR=1610612761,UTA=1610612762,MEM=1610612763,WAS=1610612764,DET=1610612765,CHA=1610612766)

def identity(d):
    return tuple(d[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc"))

def namekey(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s).casefold() if c.isalnum())

def packet_scope(packet,fixture):
    require(identity(packet)==identity(fixture),"Matchup scope: packet/game identity mismatch")
    h,a=fixture["home_team"],fixture["away_team"]
    require(h!=a and h in TEAM_IDS and a in TEAM_IDS,"Matchup scope: invalid team pair")
    for side,t in (("home",h),("away",a)):
        p=packet[side]
        require(p["team"]==t,"Matchup scope: nested team/profile side mismatch")
        for row in p.get("player_season_advanced",[]):
            if row.get("team_id") is not None:
                require(str(row["team_id"]) in (str(TEAM_IDS[t]),str(TEAM_IDS[t])+".0"),"Matchup scope: foreign player-stat team ID")
    require(set(packet.get("injury_timeline",{}).get("teams",{}))<={h,a},"Matchup scope: foreign injury team")
    require(set(packet.get("fixture_context",{}))<={h,a},"Matchup scope: foreign fixture context")
    require(set(packet.get("four_factor_matchup",{}))<={h+"_offense",a+"_offense"},"Matchup scope: foreign matchup metrics")
    for old in packet.get("recent_verified_results",[]):
        require(old["game_id"]!=fixture["game_id"] and {old["home_team"],old["away_team"]}&{h,a},"Matchup scope: unrelated historical game")
        require(utc(old["final_at_utc"])<=utc(packet["generated_at_utc"]) and utc(old["result_recorded_at_utc"])<=utc(packet["generated_at_utc"]),"Matchup scope: future historical result")

def official_affiliation(ref,row,fixture,cutoff):
    require(ref["grade"]=="official" and "matchup_scope" in ref["covers"],"Matchup scope: affiliation requires mapped official source")
    u=urlparse(ref["url"]);host=u.hostname or "";path=u.path.lower()
    require(u.scheme=="https" and (host=="nba.com" or host.endswith(".nba.com")),"Matchup scope: affiliation source is not NBA official")
    require(timedelta(0)<=utc(cutoff)-utc(ref["retrieved_at_utc"])<=timedelta(hours=24),"Matchup scope: stale/future affiliation source")
    kind=row["source_kind"];t=row["team"];gid=fixture["game_id"]
    if kind=="team_roster":
        require(str(TEAM_IDS[t]) in path.split("/") and ("roster" in path.split("/") or "players" in path.split("/")),"Matchup scope: wrong official team roster URL")
    elif kind=="game_roster":
        require(gid in path and "/game/" in path,"Matchup scope: wrong official game roster URL")
    elif kind=="injury_report":
        require("injury" in path and path.endswith(".pdf"),"Matchup scope: cite actual official injury PDF, not the index")
        require(utc(cutoff)-utc(ref["retrieved_at_utc"])<=timedelta(hours=6),"Matchup scope: injury source too old")
    else:
        require(False,"Matchup scope: invalid affiliation source kind")
    require(ref["applies_to"] in (gid,t,gid+":"+t),"Matchup scope: source belongs to another fixture/team")
    # Locator is an attributed human/AI transcription; program checks its binding,
    # not whether the remote web page actually contains that text.
    require(row["locator"].strip() and namekey(row["player"]) in namekey(row["locator"]) and re.search(r"(?<![A-Za-z0-9])"+re.escape(t)+r"(?![A-Za-z0-9])",row["locator"]),"Matchup scope: missing team/player-specific source locator")
    if "player_id" in row:
        require(re.search(r"(?<![0-9])"+re.escape(row["player_id"])+r"(?![0-9])",row["locator"]),"Matchup scope: supplied player ID needs explicit source locator")

def current_player_claims(d):
    for field in ("player_projections","injury_status"):
        for row in d.get(field) or []:yield row["team"],row["player"],field
    for row in d.get("research",{}).get("players") or []:yield row["team"],row["player"],"research.players"
    for side in ("home","away"):
        lineup=d.get("projected_lineups",{}).get(side)
        if lineup:
            for n in lineup["starters"]:yield d[side+"_team"],n,"starters"
            for row in lineup["rotation"]:yield d[side+"_team"],row["player"],"rotation"
    for t in d.get("role_transition",{}).get("teams",[]):
        for role in t["roles"]:
            for n in role["expected_players"]:yield t["team"],n,"current role"
    # baseline_players are explicitly historical; never treat them as current roster.

def validate_affiliation(d):
    s=d.get("matchup_scope")
    require(s is not None,"Matchup scope: missing current-game affiliation attestation")
    require(identity(s)==identity(d),"Matchup scope: attestation game/side mismatch")
    teams={d["home_team"],d["away_team"]}
    require(set(s["roster_status"])==teams,"Matchup scope: both roster statuses required")
    refs={r["source_id"]:r for r in d["source_references"]}
    for ref in refs.values():
        path=urlparse(ref["url"]).path.split("/")
        for folder in ("match_packets","research_briefs"):
            if folder in path:
                i=path.index(folder)
                require(i+1<len(path) and path[i+1]==d["game_id"],"Matchup scope: other game's packet/brief cited")
    known={};owners={};ids={}
    for row in s["players"]:
        t=row["team"];n=namekey(row["player"]);key=(t,n)
        require(t in teams and n and key not in known,"Matchup scope: foreign/duplicate player")
        require(s["roster_status"][t]!="unavailable","Matchup scope: unavailable roster cannot contain confirmed names")
        require(row["source_id"] in refs,"Matchup scope: unknown affiliation source")
        official_affiliation(refs[row["source_id"]],row,d,d["data_cutoff_utc"])
        require(n not in owners or owners[n]==t,"Matchup scope: player assigned to both teams")
        owners[n]=t
        if "player_id" in row:
            pid=row["player_id"]
            require(pid not in ids or ids[pid]==key,"Matchup scope: player ID assigned to multiple names/teams")
            ids[pid]=key
        known[key]=row
    for t in teams:
        if s["roster_status"][t]=="complete":
            require(any(x["team"]==t and x["source_kind"]=="team_roster" for x in s["players"]),"Matchup scope: complete roster needs official team roster")
    for t,n,field in current_player_claims(d):
        require((t,namekey(n)) in known,"Matchup scope: unverified current player "+t+"/"+n+" in "+field)
    audit=d.get("research",{}).get("audit",{}).get("checks",{}).get("player_affiliation",{})
    require(audit.get("status")!="confirmed" or all(v=="complete" for v in s["roster_status"].values()),"Matchup scope: incomplete roster cannot claim complete affiliation audit")
    for row in s["players"]:
        require(row["source_id"] in audit.get("source_ids",[]),"Matchup scope: affiliation not linked to existing audit")
    return True

def old_pair(x):
    if "home_team" in x:return {x["home_team"],x["away_team"]}
    return set(x.get("teams",[]))

def case_stub(x):
    return {k:x[k] for k in ("game_id","prediction_id","review","review_path","prediction_path","correct","margin_error","total_error","freeze_utc","final_at_utc","result_receipt_utc","review_receipt_utc","error_codes","dimension_verdicts") if k in x}

def check_pointer(item,gid,folder):
    if item is None:return None
    require(item["path"].startswith(folder+"/"+gid+"/"),"Matchup scope: other game pointer")
    return item

def isolated_context(gid,c):
    h,a=c["game_lock"]["home_team"],c["game_lock"]["away_team"]
    require(c["game_lock"]["game_id"]==gid and c["teams"]==[h,a],"Matchup scope: handoff identity mismatch")
    require(h!=a and h in TEAM_IDS and a in TEAM_IDS,"Matchup scope: invalid handoff teams")
    out={"game_lock":c["game_lock"],"as_of_utc":c["as_of_utc"],"match_packet":check_pointer(c["match_packet"],gid,"match_packets"),"research_brief":check_pointer(c["research_brief"],gid,"research_briefs"),
         "quantitative_shadow_current":[x for x in c.get("quantitative_shadow_current",[]) if x["game_id"]==gid],
         "team_contexts":{},"note":"Only these two current teams. Historical opponents are labeled reference evidence, never current roster/strength. Verify official current roster and availability; cross-team research only by explicit question."}
    for t in (h,a):
        hist=[]
        for x in c["recent_verified_games"]:
            pair=old_pair(x)
            if t not in pair or x["game_id"]==gid:continue
            side="home" if x["home_team"]==t else "away";other="away" if side=="home" else "home"
            hist.append({"game_id":x["game_id"],"subject_team":t,"historical_opponent":x[other+"_team"],"historical_side":side,"final_at_utc":x["final_at_utc"],"score_for":x["final_score"][side],"score_against":x["final_score"][other],"team_stats":(x.get("team_stats") or {}).get(side,(x.get("team_stats") or {}).get(t,{})),"result_path":"results/"+x["game_id"]+"/data.json"})
        roles=[]
        for x in c["prior_role_transitions"]:
            subset=[v for v in x["roles"] if v["team"]==t]
            if not subset:continue
            # Keep only target team's role definitions and references; full opposing-team review on demand.
            roles.append({"game_id":x["game_id"],"prediction_id":x["prediction_id"],"subject_team":t,"reviewed_at_utc":x["reviewed_at_utc"],"role_ids":[v["id"] for y in subset for v in y["roles"]],"review_path":"reviews/"+x["prediction_id"]+"/data.json"})
        media=[]
        for x in c["prior_media_intelligence"]:
            subset=[v for v in x["teams"] if v["team"]==t]
            if not subset:continue
            media.append({"game_id":x["game_id"],"prediction_id":x["prediction_id"],"subject_team":t,"recorded_at_utc":x["recorded_at_utc"],"teams":subset,"source_references":[r for r in x["source_references"] if r["source_id"] in {i for v in subset for item in v["items"] for i in item["source_ids"]}],"note":"Historical media only; verify current affiliation and role."})
        cases=[]
        for group in c.get("review_learning_cases",[]):
            x=group["latest_reviewed_version"];pair=old_pair(x)
            if t not in pair or x["game_id"]==gid:continue
            cases.append({**case_stub(x),"subject_team":t,"historical_opponents":sorted(pair-{t})})
        out["team_contexts"][t]={"side":"home" if t==h else "away","knowledge":[x for x in c["knowledge"] if x["team"]==t],"recent_results":hist,"prior_role_index":roles,"prior_media":media,"recent_review_index":cases,"review_checks":review_checks(cases,gid,c["as_of_utc"]),"quantitative_shadow_prior_index":[{"game_id":x["game_id"],"stage":x["stage"],"subject_team":t,"historical_opponents":sorted(set(x["teams"])-{t}),"feedback_path":"reports/quantitative/shadow/"+x["game_id"]+"/ai-feedback.md"} for x in c.get("quantitative_shadow_prior_feedback",[]) if t in x["teams"] and x["game_id"]!=gid]}
    if c.get("ai_research",{}).get("game_id")==gid:
        out["ai_research"]=c["ai_research"]
    return out

def review_checks(cases,gid,at):
    """Game-level review flags, never attribute a team's causal responsibility."""
    from working_memory import recent, RECENT_CASE_DAYS
    by_game={}
    for x in cases:
        old=x["game_id"]
        if old==gid or not all(x.get(k) for k in ("final_at_utc","review_receipt_utc","result_receipt_utc")):
            continue
        if not (recent(x["final_at_utc"],at,RECENT_CASE_DAYS) and
                utc(x["final_at_utc"])<=utc(x["result_receipt_utc"])<=utc(x["review_receipt_utc"])<=utc(at)):
            continue
        if old not in by_game or utc(x["review_receipt_utc"])>utc(by_game[old]["review_receipt_utc"]):
            by_game[old]=x
    codes={}
    dims={}
    for old,x in sorted(by_game.items()):
        for code in sorted(set(x.get("error_codes",[]))):
            codes.setdefault(code,[]).append(old)
        for dim,v in sorted(x.get("dimension_verdicts",{}).items()):
            dims.setdefault(dim,{}).setdefault(v,[]).append(old)
    return {"games":sorted(by_game),
            "repeated_codes":{k:v for k,v in codes.items() if len(v)>=2},
            "repeated_misses":{k:v for k,v in dims.items() if len(v.get("missed",[]))>=2},
            "scope":"Selected recent reviewed games involving this team. Check supported and mixed cases too. No automatic adjustment."}


def first_look(context):
    """Allowlist to keep current model estimates and prior current-game AI out."""
    out={k:context[k] for k in ("game_lock","as_of_utc","match_packet","research_brief","note")}
    out["team_contexts"]={team:{k:row[k] for k in
        ("side","knowledge","recent_results","prior_role_index","prior_media","recent_review_index","review_checks")}
        for team,row in context["team_contexts"].items()}
    out["stage"]="before_model_review"
    out["instructions"]="Verify live evidence first. If already exposed to current estimates, report null for initial_home_probability."
    return out


def publish(root,report):
    folder=root/"reports/automation/matchups";folder.mkdir(parents=True,exist_ok=True)
    keep=set()
    for gid,c in report["pregame_contexts"].items():
        require(re.fullmatch(r"[0-9]{10}",gid),"Matchup scope: invalid game path")
        path=folder/(gid+".json")
        context=isolated_context(gid,c)
        path.write_bytes(encode(context))
        initial=folder/(gid+".first.json")
        initial.write_bytes(encode(first_look(context)))
        keep.add(initial)
        c["first_look_path"]=initial.relative_to(root).as_posix()
        c["isolated_context_path"]=path.relative_to(root).as_posix()
        keep.add(path)
    # Derived working context only; immutable predictions/results/packet history untouched.
    for path in folder.glob("*.json"):
        if path not in keep and re.fullmatch(r"[0-9]{10}(?:[.]first)?",path.stem):path.unlink()
