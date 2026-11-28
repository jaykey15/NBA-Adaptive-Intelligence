"""Rebuild private queue and dashboard from merged records, without reobserving a game."""
from datetime import timedelta
from zoneinfo import ZoneInfo
from analytics import refresh
from court_report import publish
from courtside import existing,save,decisions
from providers import STAMP,instant
from records import Ledger,PROJECT,read
from slate import jobs
from livegame import rows


def rebuild(root=PROJECT):
    ledger=Ledger(root).load()
    refresh(ledger)
    at=instant(STAMP())
    cfg=read(root/"config/operations.json")
    today=at.astimezone(ZoneInfo(cfg["timezone"])).date()
    books={}
    latest={o["game_id"]:o for o in rows(root/"live/observations")}
    finals=set(ledger.rows["result"])|{gid for gid,o in latest.items() if o["game_status"]==3}
    for offset in (-1,0,1):
        day=(today+timedelta(days=offset)).isoformat()
        b=existing(root/"schedules"/(day+".json"),{"games":{}})
        books[day]=b
        if "source_url" in b:
            path=root/"jobs"/(day+".json")
            save(path,jobs(b["games"],at,list(ledger.rows["prediction"].values()),ledger.rows["review"],finals,existing(path,{}),decisions(root),verified_finals=set(ledger.rows["result"]),verified_results=ledger.rows["result"]))
    publish(root,books,ledger,latest,list(rows(root/"live/forecasts")))


if __name__=="__main__":
    rebuild()
