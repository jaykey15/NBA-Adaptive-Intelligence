"""One bounded actual-source capture and remote-readback pilot, not a forecast."""
import hashlib,io,json,re,urllib.request
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
from collections import Counter
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha,header
from player_availability_table_v1921 import table_rows
from providers import league,endpoint
from historical_training import team
ET=ZoneInfo("America/New_York")
def fetch(url,cap,hosts):
    require(urlsplit(url).scheme=="https" and urlsplit(url).hostname in hosts,"unapproved host")
    request=urllib.request.Request(url,headers={"User-Agent":"Private Basketball Research / bounded single-game observation","Accept":"*/*"})
    with urllib.request.urlopen(request,timeout=20) as r:
        require(urlsplit(r.geturl()).hostname in hosts,"redirect outside approved host")
        raw=r.read(cap+1)
    at=now()
    require(0<len(raw)<=cap,"source size outside cap")
    return raw,{"source_url":url,"retrieved_at_utc":at,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"published_at_utc":None}
def select_game(payload,at,hours):
    j=league(payload);require(j is not None,"schedule structure unavailable")
    out=[]
    for day in j["gameDates"]:
        for g in day.get("games",[]):
            gid=str(g.get("gameId",""))
            if not re.fullmatch(r"002\d{7}",gid) or int(g.get("gameStatus",0))!=1:continue
            try:
                tip=utc(g["gameDateTimeUTC"])
                if not at+timedelta(minutes=120)<tip<=at+timedelta(hours=hours):continue
                h,a=g["homeTeam"],g["awayTeam"]
                names={str(x["teamCity"])+" "+str(x["teamName"]):team(x["teamTricode"]) for x in (h,a)}
                f={"game_id":gid,"home_team":team(h["teamTricode"]),"away_team":team(a["teamTricode"]),"scheduled_tipoff_utc":g["gameDateTimeUTC"],"game_day_et":tip.astimezone(ET).date().isoformat(),"team_names":names}
                if len(names)!=2:continue
                out.append((tip,gid,f))
            except (ValueError,KeyError,TypeError):continue
    return min(out,key=lambda x:(x[0],x[1]))[2] if out else None
def pdf_candidates(html,at,hosts):
    # Use only explicitly linked PDFs on the official index, no guessed timestamps.
    import html as h
    txt=h.unescape(html.decode("utf-8",errors="replace")).replace("\\/","/")
    ret={}
    for url in re.findall(r'https://[A-Za-z0-9.-]+/referee/injury/Injury-Report_[0-9-]+_[0-9]+_[0-9]+[AP]M\.pdf',txt,re.I):
        if urlsplit(url).hostname not in hosts:continue
        m=re.search(r'Injury-Report_(\d{4}-\d\d-\d\d)_(\d\d?)_(\d\d)([AP]M)\.pdf$',url,re.I)
        if not m:continue
        try:t=datetime.strptime(m[1]+" "+m[2]+":"+m[3]+m[4].upper(),"%Y-%m-%d %I:%M%p").replace(tzinfo=ET)
        except ValueError:continue
        if t<=at:ret[url]=t
    return sorted(ret,key=lambda x:ret[x],reverse=True)
def run():
    cfg=read(PROJECT/"config/v202b1_capture_scope.json")
    require(all(blob_sha(PROJECT/p)==h for p,h in cfg["pins"].items()),"scope pin changed")
    require(not any(cfg[k] for k in ("production_active","recurring_refresh","training_active","market_linkage")),"isolation")
    o=cfg["official"];lim=cfg["limits"]
    out={"version":"2.0.2-B1","status":"source_capture_pilot_attempted","started_at_utc":now(),"sources":{},"errors":{},"fixture":None,"raw_rows_persisted":0,"attribution":o["attribution"],"registered_cutoff":False,"true_prospective_admission":False,"training_active":False,"production_active":False,"publication_time_verified":False,"actual_tip_verified":False}
    # Reuse the existing dated public-page reconciliation, not the denied CDN endpoint.
    from dayfeed import daily
    class BoundedFeed:
        def __init__(self):self.receipts=[]
        def get(self,url,ttl=0):
            if url.startswith(cfg["fallback"]["nba_url"]):
                require(re.fullmatch(r"https://www\.nba\.com/games\?date=\d{4}-\d\d-\d\d",url),"dated NBA URL")
                hosts={"www.nba.com","nba.com"}
            elif url.startswith(cfg["fallback"]["espn_url"]):
                require(re.fullmatch(r"https://site\.api\.espn\.com/apis/site/v2/sports/basketball/nba/scoreboard\?limit=100&dates=\d{8}",url),"dated ESPN URL")
                hosts={"site.api.espn.com"}
            else:raise ValueError("source not scoped")
            raw,rec=fetch(url,cfg["fallback"]["max_bytes_each"],hosts)
            self.receipts.append(rec)
            if url.startswith(cfg["fallback"]["nba_url"]):
                match=re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S)
                require(match is not None,"no structured NBA page")
                raw=match[1]
            return {**rec,"payload":json.loads(raw)}
    f=None;feed=BoundedFeed()
    names={"ATL":"Atlanta Hawks","BOS":"Boston Celtics","BKN":"Brooklyn Nets","CHA":"Charlotte Hornets","CHI":"Chicago Bulls","CLE":"Cleveland Cavaliers","DAL":"Dallas Mavericks","DEN":"Denver Nuggets","DET":"Detroit Pistons","GSW":"Golden State Warriors","HOU":"Houston Rockets","IND":"Indiana Pacers","LAC":"LA Clippers","LAL":"Los Angeles Lakers","MEM":"Memphis Grizzlies","MIA":"Miami Heat","MIL":"Milwaukee Bucks","MIN":"Minnesota Timberwolves","NOP":"New Orleans Pelicans","NYK":"New York Knicks","OKC":"Oklahoma City Thunder","ORL":"Orlando Magic","PHI":"Philadelphia 76ers","PHX":"Phoenix Suns","POR":"Portland Trail Blazers","SAC":"Sacramento Kings","SAS":"San Antonio Spurs","TOR":"Toronto Raptors","UTA":"Utah Jazz","WAS":"Washington Wizards"}
    start=utc(out["started_at_utc"])
    for delta in range(cfg["fallback"]["max_days"]):
        day=(start.astimezone(ET).date()+timedelta(days=delta)).isoformat()
        try:
            j=daily(feed,day,"America/New_York")
            games=j["payload"]["gameDates"][0]["games"]
            at=utc(j["retrieved_at_utc"])
            elig=[]
            for g in games:
                gid=str(g["gameId"]);tip=utc(g["gameDateTimeUTC"])
                if not re.fullmatch(r"002\d{7}",gid) or g["gameStatus"]!=1 or not at+timedelta(minutes=120)<tip<=start+timedelta(hours=lim["horizon_hours"]):continue
                h=g["homeTeam"]["teamTricode"];a=g["awayTeam"]["teamTricode"]
                elig.append((tip,gid,{"game_id":gid,"home_team":h,"away_team":a,"scheduled_tipoff_utc":g["gameDateTimeUTC"],"game_day_et":day,"espn_event_id":g["espn_event_id"],"team_names":{names[t]:t for t in (h,a)}}))
            if elig:
                f=min(elig,key=lambda x:(x[0],x[1]))[2]
                out["fixture"]=f;out["sources"]["schedule"]={"retrieved_at_utc":j["retrieved_at_utc"],"source_url":j["source_url"],"component_receipts":feed.receipts,"identity_corroborated":True,"note":"NBA ID and teams matched to ESPN dated fixture; not independently verified actual tip."}
                break
        except Exception as e:out["errors"]["dated_"+day]=str(e)[:220]
    out["dated_source_receipts"]=feed.receipts
    if not f:out["completed_at_utc"]=now();return out
    try:
        raw,rec=fetch(o["injury_index"],lim["max_index_bytes"],{"www.nba.com","nba.com"})
        out["sources"]["injury_index"]=rec
        urls=pdf_candidates(raw,utc(rec["retrieved_at_utc"]),set(o["injury_pdf_hosts"]))
        out["linked_report_candidates"]=len(urls)
        require(urls,"No explicit currently linked official PDF")
        pdf,rec=fetch(urls[0],lim["max_pdf_bytes"],set(o["injury_pdf_hosts"]))
        printed=header(pdf).replace(tzinfo=ET)
        require(printed<=utc(rec["retrieved_at_utc"]),"printed timestamp later than capture")
        rec["printed_report_time_et"]=printed.isoformat();out["sources"]["injury_pdf"]=rec
        m=f["away_team"]+"@"+f["home_team"]
        rows,unknown,clocks,headers=table_rows(pdf,m,f["game_day_et"],f["team_names"])
        counts=Counter();statuses=[]
        for (t,n,s),v in sorted(rows.items()):
            counts[(t,s)]+=v
            # Retain only minimally necessary target-game status rows, no medical reasons.
            statuses.append({"team":t,"player_key":n or None,"status":s,"count":v})
        out["injury"]={"target_game_status_rows":statuses,"counts_by_team_status":[{"team":t,"status":s,"count":v} for (t,s),v in sorted(counts.items())],"unknown_cells":unknown,"printed_fixture_clocks":clocks,"header_pages":headers,"both_teams_present":{t for t,_,_ in rows}=={f["home_team"],f["away_team"]},"missing_is_unknown":True}
    except Exception as e:out["errors"]["injury"]=str(e)[:200]
    try:
        url=endpoint("box",f["game_id"])
        require(url==o["box_prefix"]+f["game_id"]+".json","box source")
        raw,rec=fetch(url,lim["max_box_bytes"],{"cdn.nba.com"})
        j=json.loads(raw)["game"]
        require(j["gameId"]==f["game_id"] and int(j["gameStatus"])==1,"not a verified pregame roster")
        rows=[]
        for side in ("home","away"):
            b=j[side+"Team"];t=f[side+"_team"]
            require(team(b["teamTricode"])==t,"roster team mismatch")
            for p in b.get("players",[]):
                rows.append({"team":t,"person_id":p["personId"],"starter_claim":p.get("starter"),"status":p.get("status")})
        require(rows,"no pregame roster rows")
        out["sources"]["roster"]=rec;out["roster"]={"players":rows,"starter_claims_not_confirmed":True}
    except Exception as e:out["errors"]["roster"]=str(e)[:200]
    out["completed_at_utc"]=now();out["lead_minutes_at_completion"]=(utc(f["scheduled_tipoff_utc"])-utc(out["completed_at_utc"])).total_seconds()/60
    out["capture_complete_for_all_required_sources"]=all(k in out["sources"] for k in ("schedule","injury_pdf","roster")) and bool(out.get("injury",{}).get("both_teams_present"))
    return out
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v202b1_capture_pilot.json";require(not p.exists(),"immutable pilot exists")
    try:r=run()
    except Exception as e:r={"version":"2.0.2-B1","status":"blocked","reason":str(e)[:220],"training_active":False,"production_active":False,"checked_at_utc":now()}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
