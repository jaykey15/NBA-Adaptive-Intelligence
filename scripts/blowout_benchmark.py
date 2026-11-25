"""One-time bounded retrospective method check; no raw data persisted or official forecasts created."""
import json
from collections import defaultdict
from records import read,PROJECT
from warehouse import pair_games
from warehouse_sample_check import read_sample
from blowout import assess
from datetime import datetime,timezone
from zoneinfo import ZoneInfo

def main():
    cfg=read(PROJECT/"config/warehouse.json")
    cutoff=datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    raw=read_sample(cfg["assets"]["team_log"]["url"])
    pairs=pair_games(raw,cutoff)
    days=defaultdict(list)
    for r in pairs:days[r["day"]].append(r)
    sums=defaultdict(float);counts=defaultdict(int);out=[]
    for day,seq in sorted(days.items()):
        # Entire day's outcomes are excluded from its forecasts.
        for r in seq:
            if r["home"] is not True:continue
            h,a=r["team"],r["opponent"]
            if counts[h]<3 or counts[a]<3:continue
            center=sums[h]/(counts[h]+5)-sums[a]/(counts[a]+5)+2
            out.append({"game_id":r["game_id"],"tip":day+"T00:00:00Z","known":day+"T23:59:59Z",
                        "center":center,"actual":r["stats"]["pts"]-r["opponent_stats"]["pts"],"quarters":None})
        for r in seq:
            sums[r["team"]]+=r["stats"]["pts"]-r["opponent_stats"]["pts"];counts[r["team"]]+=1
    a,_=assess(out)
    print(json.dumps({"scope":"retrospective score-log benchmark, not validation of frozen AI forecasts; no quarter data",
        "source":cfg["assets"]["team_log"]["url"],"raw_games":len(pairs)//2,"eligible_games":len(out),
        "excluded_ambiguous_venue_games":sum(r["home"] is None for r in pairs)//2,
        "center_method":"prior dates only; sum margins/(games+5), home minus away, +2 fixed home prior; min 3 prior games per team",
        "evaluation":a},ensure_ascii=False))
if __name__=="__main__":main()
