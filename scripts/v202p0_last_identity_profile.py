"""One fixture only: exact explicit official name/initial-family and jersey.
No approximate name matching, no invented identity, no changed model.
"""
import json,re
from html.parser import HTMLParser
from collections import Counter
from records import PROJECT,read,require,now
from historical_quality import canonical_digest
from v201_injury_and_metadata import blob_sha
from v202p0_gap_official_supplement import page_json,walk,fetch,parse_pdf,team_parse,clean,TEAM_FIELDS,BOX_SCOPE,target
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
                first=str(p.get("firstName") or "");family=str(p.get("familyName") or "")
                result[pid]={"name":clean(name),"full":str(name),"short":clean(p.get("nameI","")),"jersey":str(p.get("jerseyNum","")).lstrip("0"),"initial_family":clean(first[:1]+family) if first and family else "","explicit_names":[clean(p[k]) for k in ("name","nameI","playerName","displayName") if p.get(k)],"statistics":p.get("statistics") if isinstance(p.get("statistics"),dict) else {}}
            else:
                if 5<=len(result)<=30:
                    candidate[t]=result
                    continue
            break
        if set(candidate)=={h,a}:found.append(candidate)
    unique={canonical_digest(x):x for x in found}
    require(len(unique)==1,"no unique official game-specific player ID table")
    return next(iter(unique.values()))

def corroborate_yang(pp,team,name,jersey,seen,out):
    """Scoped official identity adjudication, only the identified SAS@POR row."""
    require(team=="POR" and name=="yanghansen" and str(jersey)=="16","not approved exact fallback row")
    pid=1642905
    require(pid not in seen,"duplicate corroborated identity")
    require(not any(p!=pid and v["jersey"]=="16" for p,v in pp[team].items()),"game page conflicting jersey holder")
    class RowReader(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True);self.rows=[];self.row=None;self.cell=None
        def handle_starttag(self,tag,attrs):
            if tag=="tr":self.row={"cells":[],"links":[]}
            if self.row is not None and tag=="td":self.cell=[]
            if self.row is not None and tag=="a":
                self.row["links"].append(dict(attrs).get("href",""))
        def handle_data(self,s):
            if self.cell is not None:self.cell.append(s)
        def handle_endtag(self,tag):
            if tag=="td" and self.row is not None and self.cell is not None:
                self.row["cells"].append(" ".join("".join(self.cell).split()));self.cell=None
            if tag=="tr" and self.row is not None:self.rows.append(self.row);self.row=None;self.cell=None
    roster_url="https://www.nba.com/team/1610612757/roster"
    raw,rec=fetch(roster_url,6000000,{"www.nba.com","nba.com"});out["sources"].append(rec)
    parser=RowReader();parser.feed(raw.decode("utf-8",errors="replace"))
    matches=[]
    for row in parser.rows:
        if not any(re.search(r"/player/1642905(?:/|$)",x) for x in row["links"]):continue
        if not any(clean(c)=="yanghansen" for c in row["cells"]):continue
        if "16" not in row["cells"]:continue
        matches.append(tuple(row["cells"]))
    require(len(set(matches))==1,"official roster name+ID+jersey not uniquely corroborated")
    url="https://www.nba.com/player/1642905/yang-hansen"
    raw,rec=fetch(url,6000000,{"www.nba.com","nba.com"});out["sources"].append(rec)
    class TextReader(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=True);self.parts=[];self.skip=0
        def handle_starttag(self,t,a):
            if t in ("script","style"):self.skip+=1
        def handle_endtag(self,t):
            if t in ("script","style") and self.skip:self.skip-=1
        def handle_data(self,s):
            if not self.skip:self.parts.append(s)
    p=TextReader();p.feed(raw.decode("utf-8",errors="replace"));txt=" ".join(" ".join(p.parts).split())
    require(re.search(r"\bYang\s+Hansen\b",txt,re.I) and re.search(r"\bPortland Trail Blazers\b",txt,re.I) and re.search(r"#\s*16\b",txt),"official profile name/team/jersey not corroborated")
    out["official_identity_override"]={"team":"POR","game_id":"0022600063","pdf_name_key":name,"official_name":"Yang Hansen","jersey":"16","person_id":pid,"game_page_has_id":pid in pp[team],"evidence":"two official final box copies + exact roster row linked to NBA player ID + official profile; no fabricated game-page row"}
    return pid,{"full":"Yang Hansen","jersey":"16","statistics":pp[team].get(pid,{}).get("statistics",{})}

def one_last(g,scores):
    require(g['gameId']=='0022600063','last fixture only')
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
                if len(candidates)!=1 or candidates[0] in seen:
                    same_jersey=[(p,v) for p,v in pp[t].items() if jersey is not None and str(jersey).lstrip("0")==v["jersey"]]
                    # Only official explicitly supplied names or exact initial+family.
                    # A unique jersey plus exact explicit name is required. If the
                    # official page exposes statistics, also compare the model fields.
                    alternatives=[(p,v) for p,v in same_jersey if name in ({v["initial_family"],v["name"],v["short"]}|set(v["explicit_names"]))-{"","none"} and p not in seen]
                    d={"team":t,"pdf_name_key":name,"pdf_jersey":jersey,"original_matches":candidates,"same_jersey":[{"person_id":p,"name":v["full"],"short_key":v["short"],"initial_family":v["initial_family"],"stat_keys":sorted(v["statistics"])} for p,v in same_jersey]}
                    out.setdefault("identity_diagnostics",[]).append(d)
                    if not alternatives and t=="POR" and name=="yanghansen" and str(jersey)=="16":
                        p,v=corroborate_yang(pp,t,name,jersey,seen,out)
                        d["method"]="official_profile_and_roster_exact_identity"
                    else:
                        require(len(alternatives)==1,"unresolved official identity: "+t+" "+name+" jersey "+str(jersey))
                        p,v=alternatives[0]
                    fields={13:"points",1:"fieldGoalsAttempted",5:"freeThrowsAttempted",8:"assists",7:"reboundsDefensive",11:"turnovers",9:"steals",10:"blocks"}
                    stats=v["statistics"]
                    comparable=[i for i,k in fields.items() if k in stats and stats[k] is not None]
                    require(all(int(stats[fields[i]])==counts[i] for i in comparable),"official page player fields disagree")
                    candidates=[p];d.update(status=d.get("method","exact_official_alias_and_jersey"),person_id=p,official_name=v["full"],official_jersey=v["jersey"],comparable_model_fields=len(comparable))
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

