"""One fixture only: exact explicit official name/initial-family and jersey.
No approximate name matching, no invented identity, no changed model.
"""
import json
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
                    require(len(alternatives)==1,"unresolved official identity: "+t+" "+name+" jersey "+str(jersey))
                    p,v=alternatives[0]
                    fields={13:"points",1:"fieldGoalsAttempted",5:"freeThrowsAttempted",8:"assists",7:"reboundsDefensive",11:"turnovers",9:"steals",10:"blocks"}
                    stats=v["statistics"]
                    comparable=[i for i,k in fields.items() if k in stats and stats[k] is not None]
                    require(all(int(stats[fields[i]])==counts[i] for i in comparable),"official page player fields disagree")
                    candidates=[p];d.update(status="exact_official_alias_and_jersey",person_id=p,official_name=v["full"],official_jersey=v["jersey"],comparable_model_fields=len(comparable))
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

