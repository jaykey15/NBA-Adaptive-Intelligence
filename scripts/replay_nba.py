"""Retrospective score path from an official completed game. Never writes live observations."""
from livegame import event_changes
from providers import STAMP,instant
from courtside import game_feed, save


def replay(feed,g,root):
    errors=[]
    box=game_feed(feed,"box",g,errors)
    pbp=game_feed(feed,"pbp",g,errors)
    report={"game_id":g["game_id"],"mode":"retrospective_official_revision","retrieved_at_utc":STAMP(),
            "issues":errors,"eligible_for_live_or_pregame_scoring":False}
    if box and pbp:
        game=box["payload"]["game"]
        actions=pbp["payload"]["game"]["actions"]
        last={}
        for a in actions:
            if a.get("period") and str(a.get("scoreHome")).isdigit() and str(a.get("scoreAway")).isdigit():
                last[int(a["period"])]=[int(a["scoreHome"]),int(a["scoreAway"])]
        final=[game[s+"Team"].get("score") for s in ("home","away")]
        try:
            from result_capture import official_result
            from records import validator
            candidate=official_result(g,box,pbp)
            validator("result").validate(candidate)
            report.update(final_import_dry_run="passed",confirmed_tip=candidate["actual_tipoff_utc"],confirmed_end=candidate["final_at_utc"])
        except (ValueError,TypeError,KeyError) as exc:
            report.update(final_import_dry_run="insufficient",final_gap=str(exc))
        normalized=event_changes(g["game_id"],actions,{},pbp)
        previous={e["event_id"]:e["revision"] for e in normalized}
        report.update(archivable_events=len(normalized),
                      duplicate_additions_on_second_ingest=len(event_changes(g["game_id"],actions,previous,pbp)),
                      events_with_wall_time=sum(bool(v.get("timeActual")) for v in actions),
                      sources=[e["source_url"] for e in (box,pbp)],events=len(actions),
                      unique_actions=len({a.get("actionNumber") for a in actions}),checkpoints=last,final=final,
                      verified=bool(last and game.get("gameStatus")==3 and last[max(last)]==final))
    else: report["verified"]=False
    save(root/"reports/automation"/("replay-"+g["game_id"]+".json"),report)
    return report
