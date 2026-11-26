"""Evidence-based watches; descriptive deviations never establish a tactical cause."""
from livegame import ident,seconds


def watches(o, prev, pred, forecast_row):
    candidates=[]
    def add(kind,subject,value,reference,state="watch"):
        candidates.append(dict(kind=kind,subject=subject,observed=value,reference=reference,state=state))
    if o["data_quality"]:
        add("feed_health",o["game_id"],o["data_quality"],"synchronized recent NBA sources")
    if o["game_status"]!=2 or not pred:
        return finish(candidates,o,pred)
    for side in ("home","away"):
        players=o["sides"][side]["players"] or []
        official={p["name"]:p for p in players}
        stats=o["sides"][side]["shooting_statistics"] or {}
        elapsed=seconds(o["game_clock"])
        if o["period"] and elapsed is not None:
            minutes=(min(o["period"]-1,4)*12+max(o["period"]-5,0)*5+
                     (12 if o["period"]<=4 else 5)-elapsed/60)
            poss=o["sides"][side]["estimated_possessions"]
            pace=48*poss/minutes if poss and minutes>=12 else None
            form=(pred.get("team_form",{}).get(side) or {}).get("season") or {}
            for metric,current,expected,threshold in (("pace",pace,form.get("pace"),12),
                     ("off_rating",o["sides"][side]["offensive_rating"],form.get("off_rating"),18),
                     ("three_pct",o["sides"][side]["three_rate"],form.get("three_pct"),.13)):
                if (not o["data_quality"] and current is not None and expected is not None and minutes>=12 and
                    (metric!="three_pct" or (stats.get("threePointersAttempted") or 0)>=12) and abs(current-expected)>=threshold):
                    add(metric,side,round(current,3),{"season_reference":expected,"absolute_threshold":threshold})
        for player in pred.get("player_projections") or []:
            if player["team"]!=pred[side+"_team"] or player["player"] not in official: continue
            entry=official[player["player"]]
            s=entry["statistics"] or {}
            f=s.get("foulsPersonal")
            if f is not None and o["period"] and f>=(3 if o["period"]<=2 else 5):
                add("foul_exposure",player["player"],f,"3 by halftime or 5 in second half")
            if entry.get("status") in ("EJECTED","INJURED"):
                add("official_player_status",player["player"],entry["status"],"official box status")
            if player["points"] and s.get("points") is not None and s["points"]>player["points"][1]:
                add("player_above_full_game_range",player["player"],s["points"],player["points"])
    if forecast_row:
        for r in forecast_row["triggered_scenarios"]:
            add("registered_indicator",r["id"],r["observed"],r,r["state"])
    return finish(candidates,o,pred)


def finish(candidates,obs,pred):
    for c in candidates:
        c.update(game_id=obs["game_id"],observation_id=obs["observation_id"],
                 pregame_prediction_id=pred["prediction_id"] if pred else None,
                 rule_version="live-watches-1",retrieved_at_utc=obs["retrieved_at_utc"])
        c["alert_id"]=ident(c)
    return candidates
