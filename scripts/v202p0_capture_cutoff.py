"""One-fixture real observation pilot; exact cutoff attempts, never a forecast."""
import json,re,sys,time,hashlib
from html.parser import HTMLParser
from datetime import timedelta
from urllib.parse import urlsplit
from collections import defaultdict,Counter
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha,header
from v202b1_capture_pilot import fetch,pdf_candidates
from player_availability_table_v1921 import table_rows
from player_availability_v1921_retry2 import ET,namekey
from dayfeed import daily
from providers import instant

class RosterTables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.depth=0;self.current=None;self.rows=[];self.link=None;self.head=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="table":
            if self.depth==0:self.current={"headers":[],"players":[]}
            self.depth+=1
        if not self.depth:return
        if tag=="th":self.head+=1
        if tag=="a":
            m=re.search(r"(?:^|nba\.com)/player/(\d+)(?:/|$)",attrs.get("href",""))
            if m:self.link=[int(m[1]),[]]
    def handle_data(self,data):
        if self.depth and self.head:self.current["headers"].append(data.strip())
        if self.link is not None:self.link[1].append(data)
    def handle_endtag(self,tag):
        if tag=="th" and self.head:self.head-=1
        if tag=="a" and self.link is not None:
            pid,text=self.link;n=" ".join(" ".join(text).split())
            if n:self.current["players"].append((pid,n))
            self.link=None
        if tag=="table" and self.depth:
            self.depth-=1
            if self.depth==0:self.rows.append(self.current);self.current=None
def roster(raw):
    q=RosterTables();q.feed(raw.decode("utf-8",errors="replace"))
    candidates=[]
    for x in q.rows:
        heads={t.lower() for t in x["headers"]}
        if not ("player" in heads and ("pos" in heads or "position" in heads)):continue
        players=defaultdict(set)
        for p,n in x["players"]:players[p].add(n)
        if 5<=len(players)<=30 and all(len(v)==1 for v in players.values()):
            candidates.append([{"person_id":p,"name":next(iter(n))} for p,n in sorted(players.items())])
    require(len(candidates)==1,"unique official current roster table not found")
    return candidates[0]

def capture(cfg,mode):
    f=cfg["fixture"];lim=cfg["limits"];s=cfg["sources"]
    start=utc(now());cut=utc(cfg["cutoffs"][mode]) if mode!="probe" else None
    out={"version":cfg["version"],"fixture":f,"mode":mode,"started_at_utc":start.isoformat().replace("+00:00","Z"),"cutoff_utc":cfg["cutoffs"].get(mode),"sources":{},"errors":{},"rosters":{},"registered_cutoff":False,"actual_tip_verified":False,"confirmed_game_active_roster":False,"confirmed_starters":False,"eligible_for_scoring":False,"production_active":False,"training_active":False,"raw_rows_persisted":0,"source_bytes_persisted":False}
    if cut and not cut-timedelta(minutes=lim["window_minutes"])<=start<cut:
        out.update(status="outside_registered_capture_window",completed_at_utc=now());return out
    def source(key,url,cap,hosts):
        if cut:require(utc(now())<cut,"cutoff already passed")
        raw,rec=fetch(url,cap,hosts)
        if cut:require(utc(rec["retrieved_at_utc"])<=cut,"source late")
        out["sources"][key]=rec
        return raw,rec
    class Feed:
        def get(self,url,ttl=0):
            if url==s["nba_day"]:
                raw,rec=source("nba_schedule",url,lim["max_html_bytes"],{"www.nba.com","nba.com"})
                m=re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S);require(m,"no structured NBA schedule")
                raw=m[1]
            elif url==s["espn_day"]:
                raw,rec=source("espn_schedule",url,lim["max_html_bytes"],{"site.api.espn.com"})
            else:raise ValueError("unapproved schedule route")
            return {**rec,"payload":json.loads(raw)}
    try:
        q=daily(Feed(),f["game_day_et"],"America/New_York")
        g=next(g for g in q["payload"]["gameDates"][0]["games"] if g["gameId"]==f["game_id"])
        require(g["gameStatus"]==1 and instant(g["gameDateTimeUTC"])==instant(f["scheduled_tipoff_utc"]) and g["homeTeam"]["teamTricode"]==f["home_team"] and g["awayTeam"]["teamTricode"]==f["away_team"] and str(g["espn_event_id"])==f["espn_event_id"],"fixture changed or no longer pregame")
        out["schedule_corroborated"]=True
    except Exception as e:out["errors"]["schedule"]=str(e)[:180]
    if not out.get("schedule_corroborated"):
        out.update(status="fixture_unverified_no_capture",completed_at_utc=now());return out
    for team,url in s["rosters"].items():
        try:
            raw,rec=source("roster_"+team,url,lim["max_html_bytes"],{"www.nba.com","nba.com"})
            out["rosters"][team]={"players":roster(raw),"type":"official_general_team_roster_not_game_active"}
        except Exception as e:out["errors"]["roster_"+team]=str(e)[:180]
    try:
        raw,rec=source("injury_index",s["injury_index"],lim["max_html_bytes"],{"www.nba.com","nba.com"})
        urls=pdf_candidates(raw,utc(rec["retrieved_at_utc"]),set(s["injury_hosts"]))
        require(urls,"no linked injury report")
        raw,rec=source("injury_pdf",urls[0],lim["max_pdf_bytes"],set(s["injury_hosts"]))
        printed=header(raw).replace(tzinfo=ET)
        require(printed<=utc(rec["retrieved_at_utc"]),"report printed after observed")
        out["sources"]["injury_pdf"]["printed_report_time_et"]=printed.isoformat()
        rows,unknown,clocks,h=table_rows(raw,f["away_team"]+"@"+f["home_team"],f["game_day_et"],f["team_names"])
        byname=defaultdict(set)
        for t,x in out["rosters"].items():
            for p in x["players"]:byname[t,namekey(p["name"])].add(p["person_id"])
        entries=[];unlinked=0
        for (t,n,st),count in sorted(rows.items()):
            ids=byname[t,n];pid=next(iter(ids)) if len(ids)==1 else None
            if n and pid is None:unlinked+=1
            entries.append({"team":t,"name_key":n or None,"status":st,"count":count,"roster_person_id":pid})
        teams={t for t,_,_ in rows};sentinels=sum(v for (t,n,st),v in rows.items() if st=="NOT YET SUBMITTED")
        out["injury"]={"entries":entries,"teams_covered":sorted(teams),"both_teams_present":teams=={f["home_team"],f["away_team"]},"not_submitted_count":sentinels,"unlinked_names":unlinked,"unknown_cells":unknown,"game_clocks":clocks,"absence_semantics":"unknown_not_available","publication_time_verified":False}
    except Exception as e:out["errors"]["injury"]=str(e)[:180]
    out["source_observation_complete"]=len(out["rosters"])==2 and bool(out.get("injury",{}).get("both_teams_present")) and not out.get("injury",{}).get("not_submitted_count") and not out.get("injury",{}).get("unknown_cells") and not out.get("injury",{}).get("unlinked_names")
    out["last_source_completed_at_utc"]=now()
    if cut:
        delay=(cut-utc(now())).total_seconds()
        require(delay<=lim["max_wait_seconds"],"wait cap")
        if delay>0:time.sleep(delay+.05)
        out["registered_cutoff"]=all(utc(x["retrieved_at_utc"])<=cut for x in out["sources"].values()) and utc(now())>=cut
    out.update(status="bounded_observation_attempted",completed_at_utc=now())
    return out
if __name__=="__main__":
    mode=sys.argv[1];require(mode in ("probe","T120","T30"),"mode")
    cfg=read(PROJECT/"config/v202p0_capture_scope.json")
    require(blob_sha(PROJECT/"reports/quantitative/v202b1_capture_pilot.json")==cfg["parent_blob"],"fixture evidence changed")
    p=PROJECT/f"reports/quantitative/v202p0_capture_{mode}.json";require(not p.exists(),"immutable observation exists")
    try:result=capture(cfg,mode)
    except Exception as e:result={"version":cfg["version"],"mode":mode,"status":"blocked","reason":str(e)[:200],"completed_at_utc":now(),"registered_cutoff":False,"eligible_for_scoring":False}
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
