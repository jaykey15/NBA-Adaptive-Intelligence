"""As-observed live archive and preregistered checkpoint comparisons."""
import hashlib
import json
import math
import re
from pathlib import Path
from providers import instant


def ident(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()[:24]


def rows(folder):
    for path in sorted(Path(folder).glob("*.jsonl")):
        with path.open() as stream:
            for line in stream:
                yield json.loads(line)


def batch(folder, records, stamp):
    if not records:
        return
    folder.mkdir(parents=True,exist_ok=True)
    path = folder/(stamp.replace(":","-")+"-"+ident(records)+".jsonl")
    data = "".join(json.dumps(r,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n" for r in records)
    if path.exists():
        if path.read_text()!=data:
            raise ValueError("Batch content conflict")
        return
    with path.open("x") as stream:
        stream.write(data)


def seconds(clock):
    match = re.fullmatch(r"PT(\d+)M([\d.]+)S",clock or "")
    return int(match[1])*60+float(match[2]) if match else None


def ratio(numerator,denominator):
    if numerator is not None and denominator and denominator>0:
        return numerator/denominator


def event_changes(gid, actions, previous, envelope):
    if actions is None:
        return []
    output, grouped = [], {}
    for a in actions:
        num=a.get("actionNumber")
        if num is None: num=a.get("actionId")
        if num is None: continue
        key=f"{gid}:{num}"
        t=a.get("timeActual")
        if t and instant(t)>instant(envelope["retrieved_at_utc"]):
            raise ValueError("Future PBP event")
        grouped.setdefault(key,{})[ident(a)]=a
    for key,versions in grouped.items():
        alternatives=list(versions.values())
        rev=ident(alternatives)
        if previous.get(key)!=rev:
            output.append({"game_id":gid,"event_id":key,"revision":rev,"supersedes":previous.get(key),
                           "action":alternatives[-1],"same_fetch_variants":alternatives if len(alternatives)>1 else [],
                           "source_url":envelope["source_url"],"retrieved_at_utc":envelope["retrieved_at_utc"]})
    # A truncated feed is insufficient evidence of an official deletion.
    return output


def observe(game, board, box, pbp, retrieved, max_age):
    gid=game["game_id"]
    boxgame = box["payload"]["game"] if box else {}
    if box and str(boxgame.get("gameId"))!=gid:
        raise ValueError("Box identity mismatch")
    if pbp and str(pbp["payload"]["game"].get("gameId"))!=gid:
        raise ValueError("PBP identity mismatch")
    b = boxgame or board
    if not b or str(b.get("gameId"))!=gid:
        raise ValueError("Missing identified scoreboard and box")
    for side in ("home","away"):
        if b[side+"Team"].get("teamTricode")!=game[side+"_team"]:
            raise ValueError("Wrong team identity")
    actions = pbp["payload"]["game"].get("actions") if pbp else None
    latest = max((a["timeActual"] for a in actions or [] if a.get("timeActual")),key=instant,default=None)
    lag = (instant(retrieved)-instant(latest)).total_seconds() if latest else None
    if lag is not None and lag<0:
        raise ValueError("Future source event")
    issues = []
    if not box: issues.append("box_unavailable")
    if not pbp: issues.append("pbp_unavailable")
    if lag is None or lag>max_age: issues.append("unknown_or_stale_event_time")
    p = b.get("period")
    last = next((a for a in reversed(actions or []) if str(a.get("scoreHome")).isdigit()
                 and str(a.get("scoreAway")).isdigit()),{})
    if str(last.get("scoreHome")) not in ("None",str(b["homeTeam"].get("score"))) or str(last.get("scoreAway")) not in ("None",str(b["awayTeam"].get("score"))):
        issues.append("box_pbp_disagree")
    if board and box and (any(board.get(k)!=b.get(k) for k in ("gameStatus","period")) or
                          any(board[s+"Team"].get("score")!=b[s+"Team"].get("score") for s in ("home","away"))):
        issues.append("board_box_disagree")
    obs = {"game_id":gid,"retrieved_at_utc":retrieved,"source_event_time_utc":latest,"period":p,
           "game_clock":b.get("gameClock"),"game_status":b.get("gameStatus"),"status_text":b.get("gameStatusText"),
           "data_quality":issues,"lag_seconds":lag,"sources":[{k:e[k] for k in ("source_url","retrieved_at_utc")}
                       for e in (box,pbp) if e],"confirmed_injuries":None,"sides":{}}
    if not box:
        from providers import BOARD
        obs["sources"].append({"source_url":BOARD,"retrieved_at_utc":retrieved})
    for side,other in (("home","away"),("away","home")):
        team=b[side+"Team"]
        stats=team.get("statistics") or {}
        opp=(b[other+"Team"].get("statistics") or {})
        fg,ft,orb,tov=(stats.get(k) for k in ("fieldGoalsAttempted","freeThrowsAttempted","reboundsOffensive","turnovers"))
        dreb=opp.get("reboundsDefensive")
        poss=fg+.44*ft-orb+tov if None not in (fg,ft,orb,tov) else None
        pts=team.get("score")
        obs["sides"][side]={"score":pts,"periods":team.get("periods"),"shooting_statistics":stats or None,
                             "estimated_possessions":poss,"offensive_rating":ratio(100*pts if pts is not None else None,poss),
                             "orb_rate":ratio(orb,orb+dreb) if None not in (orb,dreb) else None,
                             "three_rate":ratio(stats.get("threePointersMade"),stats.get("threePointersAttempted")),
                             "players":[{"id":i.get("personId"),"name":i.get("name"),"oncourt":i.get("oncourt"),
                                         "statistics":i.get("statistics"),"status":i.get("status")} for i in team["players"]]
                                        if "players" in team else None}
    obs["observation_id"]=ident([gid,p,obs["game_clock"],obs["game_status"],obs["sides"],latest,issues,obs["status_text"]])
    return obs


def forecast(pred, obs, previous, generated):
    p,clock=obs["period"],seconds(obs["game_clock"])
    if obs["game_status"]!=2 or not p or clock is None or obs["data_quality"] or instant(generated)<instant(obs["retrieved_at_utc"]):
        return None
    length=720 if p<=4 else 300
    if not 0<=clock<=length or not obs.get("source_event_time_utc") or (p>=4 and clock==0):
        return None
    checkpoint=f"Q{p}_" + ("end" if clock==0 else "first_observed")
    rem=((max(0,4-p)*720)+clock)/2880
    sides=obs["sides"]
    scores=[sides[k]["score"] for k in ("home","away")]
    prior=[pred.get("projected_"+k+"_score") for k in ("home","away")]
    if None in scores or None in prior:
        return None
    projected=[round(score+rem*base,2) for score,base in zip(scores,prior)]
    margin=projected[0]-projected[1]
    scale=10*math.sqrt(rem)
    def sigmoid(x):
        return 1/(1+math.exp(-max(-50,min(50,x/scale))))
    changes, testing=[],[]
    contract=pred.get("live_contract",{})
    for test in contract.get("indicators",[]):
        if clock!=0 or p not in test["periods"]: continue
        side, metric=test["side"],test["metric"]
        val=sides[side].get(metric)
        if val is None: continue
        limit=test["threshold"]
        hit=val<limit if test["direction"]=="below" else val>=limit
        attempts=(sides[side]["shooting_statistics"] or {}).get("threePointersAttempted") if metric=="three_rate" else sides[side].get("estimated_possessions")
        if not hit or attempts is None or attempts<test["min_opportunities"]: continue
        prev_val=previous["sides"][side].get(metric) if previous else None
        prev_side=previous["sides"][side] if previous else {}
        prev_n=(prev_side.get("shooting_statistics") or {}).get("threePointersAttempted") if metric=="three_rate" else prev_side.get("estimated_possessions")
        sustained=prev_n is not None and prev_n>=test["min_opportunities"] and prev_val is not None and (prev_val<limit if test["direction"]=="below" else prev_val>=limit) and previous["period"]<p and not previous["data_quality"]
        testing.append({"id":test["id"],"observed":val,"threshold":limit,"opportunities":attempts,
                        "state":"persistent_deviation" if sustained else "watch","rule_version":"checkpoint-1",
                        "evidence":[obs["observation_id"]]+([previous["observation_id"]] if sustained else [])})
    expected=contract.get("cumulative_scores",{}).get(f"Q{p}")
    if expected and clock==0:
        changes=[{"metric":"cumulative_score","home_delta":scores[0]-expected["home"],
                  "away_delta":scores[1]-expected["away"],"margin_delta":scores[0]-scores[1]-expected["home"]+expected["away"]}]
    return {"live_forecast_id":ident([pred["prediction_id"],obs["observation_id"],"checkpoint-1"]),
            "game_id":obs["game_id"],"pregame_prediction_id":pred["prediction_id"],
            "current_observation_id":obs["observation_id"],"data_cutoff_utc":obs["retrieved_at_utc"],
            "generated_at_utc":generated,"period":p,"checkpoint":checkpoint,"model_version":"checkpoint-1",
            "original_home_probability":pred["home_win_probability"],"current_home_probability":sigmoid(margin),
            "score_time_baseline":sigmoid(scores[0]-scores[1]),"projected_final_score":dict(zip(("home","away"),projected)),
            "projected_final_margin":margin,"projected_final_total":sum(projected),
            "triggered_scenarios":testing,"changed_assumptions":[r["id"] for r in testing if r["state"]=="persistent_deviation"],
            "deviations_from_pregame":changes,"evidence_references":[obs["observation_id"],pred["prediction_id"]],
            "confidence_level":"exploratory_uncalibrated"}
