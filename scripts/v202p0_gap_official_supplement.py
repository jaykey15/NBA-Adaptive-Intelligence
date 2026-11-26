"""Bounded new-final data supplement: no historical replay or model changes.
Only independently reconciled Nov25 ET finals. Exact NBA page personId identity
and official PDF/book stats. Keep rows in memory, publish only receipt and digests.
"""
import json,re
from collections import Counter,defaultdict
from records import PROJECT,read,require,now
from historical_quality import canonical_digest
from historical_training import team
from v201_injury_and_metadata import blob_sha
from dayfeed import daily,ESPN,walk
from v202b1_capture_pilot import fetch
from v202p0_current_player_adjudication_retry2 import parse_pdf
from official_final_box_v1869 import parse as team_parse
from player_admission_v1901 import clean
from player_quality_v190 import TEAM_FIELDS,LOG
from sdv_advanced_audit_v1868 import BOX_SCOPE
from pace_efficiency import target
REPORT=PROJECT/"reports/quantitative/v202p0_gap_official_supplement.json"

def page_json(raw):
    m=re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S)
    require(m,"official structured page absent")
    return json.loads(m[1])

def page_players(payload,gid,h,a):
    # Only game-specific structured object explicitly carrying league gameId and both teams.
    found=[]
    for n in walk(payload):
        if str(n.get("gameId",""))!=gid:continue
        candidate={}
        for side,t in (("homeTeam",h),("awayTeam",a)):
            x=n.get(side)
            if not isinstance(x,dict) or x.get("teamTricode")!=t:break
            rows=x.get("players")
            if not isinstance(rows,list):break
            result={}
            for p in rows:
                if not isinstance(p,dict):break
                pid=p.get("personId")
                if pid is None:break
                pid=int(pid)
                name=p.get("name") or (str(p.get("firstName",""))+" "+str(p.get("familyName","")))
                if not clean(name) or pid<=0 or pid in result:break
                result[pid]={"name":clean(name),"short":clean(p.get("nameI","")),"jersey":str(p.get("jerseyNum","")).lstrip("0")}
            else:
                if 5<=len(result)<=30:
                    candidate[t]=result
                    continue
            break
        if set(candidate)=={h,a}:found.append(candidate)
    unique={canonical_digest(x):x for x in found}
    require(len(unique)==1,"no unique official game-specific player ID table")
    return next(iter(unique.values()))

def one(g,scores):
    gid=g["gameId"];h=g["homeTeam"]["teamTricode"];a=g["awayTeam"]["teamTricode"];day="2026-11-25"
    x={"id":gid,"day":day,"season":2026,"home":h,"away":a,"source_orientation":"reciprocal","stat_scope":dict(BOX_SCOPE)}
    out={"game_id":gid,"home":h,"away":a,"status":"blocked","sources":[],"pdf_diagnostics":[]}
    try:
        require(type(g["isNeutral"]) is bool,"venue unresolved")
        x["venue_type"]="neutral" if g["isNeutral"] else "home_court"
        d=day.replace("-","");url=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{a}{h}.pdf"
        lines,sha,txt,_=parse_pdf({"source_url":url},x,out["pdf_diagnostics"])
        tr=team_parse(txt,day,{a,h})
        second,sha2,txt2,_=parse_pdf({"source_url":url.replace(".pdf","_book.pdf")},x,out["pdf_diagnostics"])
        tr2=team_parse(txt2,day,{a,h})
        require(all(tr[k]==tr2[k] for k in ("teams","team_order","overtime")) and tr["team_order"]==[a,h],"two official team copies disagree")
        require({t:Counter(v) for t,v in lines.items()}=={t:Counter(v) for t,v in second.items()},"two official named copies disagree")
        x["duration_minutes"]=48+5*tr["overtime"]
        for side,t in (("home",h),("away",a)):
            x[side+"_box"]={k:v for k,v in tr["teams"][t].items() if k!="min"}
            require(x[side+"_box"]["pts"]==scores[t],"ESPN final score mismatch")
        target(x);out["team_stats_passed"]=True
        raw,rec=fetch(f"https://www.nba.com/game/{a.lower()}-vs-{h.lower()}-{gid}/box-score",6000000,{"www.nba.com","nba.com"});out["sources"].append(rec)
        pp=page_players(page_json(raw),gid,h,a)
        bg={}
        for t,ls in lines.items():
            seen=set();rr=[]
            for name,jersey,sec,counts in ls:
                # Exact full-name, or exact abbreviated name plus matching jersey.
                candidates=[p for p,v in pp[t].items() if name==v["name"] or (name==v["short"] and jersey is not None and str(jersey).lstrip("0")==v["jersey"])]
                require(len(candidates)==1 and candidates[0] not in seen,"unresolved or duplicate official ID")
                pid=candidates[0];seen.add(pid)
                rr.append({"key":(gid,t,pid),"seconds":sec,"counts":counts,"active":True,"comment_present":False})
            require(len(rr)>=5 and abs(sum(q["seconds"] for q in rr)-x["duration_minutes"]*300)<=len(rr),"team player seconds")
            bb=x["home_box"] if t==h else x["away_box"]
            require(all(sum(q["counts"][i] for q in rr)==bb[f] for f,i in zip(TEAM_FIELDS,(0,1,2,3,4,5,6,7,13))),"team player counts")
            require(sum(q["counts"][11] for q in rr)<=bb["tov"],"team turnover bound")
            bg[gid,t]=rr
        out.update(status="official_supplement_fields_verified",team_digest=canonical_digest(x),player_digest=canonical_digest(sorted((list(k),v) for k,v in bg.items())),active_player_rows=sum(map(len,bg.values())),identity_verified=True,checked_at_utc=now())
        return out,x,bg
    except Exception as e:
        out.update(reason=str(e)[:250]);return out,None,None

def run():
    c=read(PROJECT/"config/v202p0_gap_official_supplement.json");require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"pin changed")
    day=c["day_et"];sources=[];espn_scores={}
    class Feed:
        def get(self,url,ttl=0):
            require(url in ("https://www.nba.com/games?date="+day,ESPN+day.replace("-","")),"dated scope")
            raw,rec=fetch(url,4000000,{"www.nba.com","nba.com","site.api.espn.com"});sources.append(rec)
            data=page_json(raw) if url.startswith("https://www.nba.com/") else json.loads(raw)
            if url.startswith(ESPN):
                from dayfeed import ALIASES
                for ev in data["events"]:
                    comp=ev["competitions"][0]
                    if comp.get("status",ev.get("status",{})).get("type",{}).get("state")=="post":
                        espn_scores[str(comp["id"]) ]={ALIASES.get(q["team"]["abbreviation"],q["team"]["abbreviation"]):int(q["score"]) for q in comp["competitors"]}
            return {**rec,"payload":data}
    rr=daily(Feed(),day,"America/New_York")["payload"]["gameDates"][0]["games"]
    games=[g for g in rr if g["gameId"].startswith("00226")]
    require(0<len(games)<=c["max_games"] and len({g["gameId"] for g in games})==len(games),"bounded fixture set")
    old=read(PROJECT/"reports/quantitative/v202p0_identity_and_gap.json")["data_gap"]["missing_final_game_ids"]
    require(set(old)<={g["gameId"] for g in games},"prior missing IDs changed")
    final=[g for g in games if g["gameStatus"]==3]
    items=[];verified=[];bg={}
    for g in final:
        out,x,gr=one(g,espn_scores.get(str(g["espn_event_id"]),{}));items.append(out)
        if x is not None:verified.append(x);bg.update(gr)
    return {"status":"bounded_official_supplement_diagnostic_complete","checked_at_utc":now(),"scheduled_games":len(games),"final_games":len(final),"nonfinal_ids":[g["gameId"] for g in games if g["gameStatus"]!=3],"verified_team_and_player_games":len(verified),"verified_team_only_games":sum(x.get("team_stats_passed",False) and x["status"]!="official_supplement_fields_verified" for x in items),"items":items,"schedule_sources":sources,"all_final_fields_verified":len(verified)==len(final)==len(games),"supplement_team_digest":canonical_digest(verified),"supplement_player_digest":canonical_digest(sorted((list(k),v) for k,v in bg.items())),"admission_complete":False,"historical_injury_publication_verified":False,"forecast_created":False,"raw_rows_persisted":0,"production":False}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:400],"checked_at_utc":now(),"forecast_created":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
