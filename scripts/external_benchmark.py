"""Read only publisher-licensed Clutch probabilities; no third-party results imported.
No retrospective pregame admission. Existing NBA Stats source approvals are unchanged.
"""
import argparse,hashlib,json,math,urllib.request
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from records import PROJECT,read,encode,require,now,utc
from quantitative import save

def parse(payload,at,cfg):
    rows=payload.get("games") if isinstance(payload,dict) else payload
    require(isinstance(rows,list) and len(rows)<=cfg["max_rows"],"Unexpected benchmark payload")
    out=[];rejected=0
    for x in rows:
        try:
            p=x["clutch_home_win_prob"];tip=x["tip_utc"];sealed=x["sealed_at"]
            require(isinstance(p,(int,float)) and not isinstance(p,bool) and math.isfinite(p) and 0<=p<=1,"Invalid probability")
            require(utc(sealed)<=utc(at)<utc(tip),"Not actually read before scheduled tip")
            require(x.get("status")=="scheduled" and x.get("season_type")=="Regular Season" and x.get("neutral") is False,"Not an upcoming nonneutral regular season game")
            require(x["home"]!=x["away"] and all(isinstance(x[k],str) and len(x[k])==3 for k in ("home","away")),"Invalid fixture")
            require(x.get("seal_file") and x.get("game_id"),"Missing publisher seal")
            out.append({"external_id":str(x["game_id"]),"home_team":x["home"],"away_team":x["away"],"scheduled_tipoff_utc":tip,
                        "home_probability":p,"sealed_at_claimed_utc":sealed,"seal_file":x["seal_file"],"retrieved_at_utc":at})
        except (ValueError,TypeError,KeyError):rejected+=1
    return out,rejected

def match(report,g,at,cfg):
    if report.get("status")!="parsed":return None
    matches=[x for x in report["upcoming"] if x["home_team"]==g["home_team"] and x["away_team"]==g["away_team"]
             and abs((utc(x["scheduled_tipoff_utc"])-utc(g["scheduled_tipoff_utc"])).total_seconds())<=cfg["tip_tolerance_seconds"]
             and utc(x["retrieved_at_utc"])<=utc(at)<utc(g["scheduled_tipoff_utc"])
             and utc(at)-utc(x["retrieved_at_utc"])<=timedelta(hours=cfg["max_age_hours"])]
    if len(matches)!=1:return None
    x=matches[0]
    return dict(x,margin=None,total=None,attribution=cfg["attribution"],
                note="Publisher's own probability; exact teams and scheduled time; publisher seal timestamp not independently verified; our actual retrieval precedes scheduled tip.")

def fetch(root=PROJECT):
    cfg=read(root/"config/external_benchmark.json");at=now()
    report={"checked_at_utc":at,"status":"unavailable","source":cfg["url"],"license":cfg["license_reference"],"attribution":cfg["attribution"],
            "scope":cfg["scope"],"upcoming":[]}
    try:
        require(cfg["url"]=="https://clutchledger.com/data/games.json","Unexpected benchmark URL")
        req=urllib.request.Request(cfg["url"],headers={"User-Agent":"Private-Basketball-Research/1.8"})
        with urllib.request.urlopen(req,timeout=20) as res:raw=res.read(cfg["max_bytes"]+1)
        require(len(raw)<=cfg["max_bytes"],"Payload exceeds limit")
        at=now();rows,rejected=parse(json.loads(raw),at,cfg)
        report.update(checked_at_utc=at,status="parsed",payload_sha256=hashlib.sha256(raw).hexdigest(),upcoming=rows,
                      accepted=len(rows),excluded=rejected)
    except Exception as e:report["reason"]=str(e)[:200]
    save(root/"reports/quantitative/external_benchmark.json",report)
    print(encode({k:v for k,v in report.items() if k!="upcoming"}).decode())

if __name__=="__main__":fetch()
