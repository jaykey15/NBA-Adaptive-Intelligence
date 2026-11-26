"""Targeted current-season model-input discrepancies only. No historical audit or fit.
Official final scorer documents are used to adjudicate conflicting fields; only summaries persist.
"""
import io,json
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from sdv_advanced_audit_v1868 import parse_rows
from sdv_venue_archive_v187 import game_rows,day_of
from v202p0_current_repair import corrected_rows
from historical_training import team
from player_admission_v1901 import parse
from player_quality_v190 import LOG,TEAM_FIELDS
from system_audit_admission_v193 import pdf,resolve_named,jersey
from official_final_box_v1869 import parse as team_parse
REPORT=PROJECT/"reports/quantitative/v202p0_current_player_adjudication.json"
MODEL_IDX=(13,1,5,8,7,11,9,10)
TEAM_IDX=(0,1,2,3,4,5,6,7,13)

def disputed(idx,logs,boxes,groups):
    result=defaultdict(Counter)
    for k,q in boxes.items():
        if not q["active"]:continue
        gid,t,p=k;x=logs.get(k)
        if x is None:result[gid]["missing_log_identity"]+=1;continue
        for i in MODEL_IDX:
            if x["counts"][i]!=q["counts"][i]:result[gid]["model_"+LOG[i]]+=1
        if abs(q["seconds"]-x["seconds"])>60:result[gid]["rounded_minutes_gt60s"]+=1
    for k,q in logs.items():
        if k not in boxes or not boxes[k]["active"]:result[k[0]]["missing_box_identity"]+=1
    for gid,g in idx.items():
        for s in ("home","away"):
            t=g[s];rr=groups.get((gid,t),[])
            for f,i in zip(TEAM_FIELDS,TEAM_IDX):
                if sum(x["counts"][i] for x in rr)!=g[s+"_box"][f]:result[gid]["team_"+f]+=1
            if sum(x["counts"][11] for x in rr)>g[s+"_box"]["tov"]:result[gid]["team_turnovers"]+=1
    return result

def resolve(g,reason,idx,logs,boxes,bg,names,ln):
    gid=g["id"];d=g["day"].replace("-","");url=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{g['away']}{g['home']}.pdf"
    out={"game_id":gid,"day":g["day"],"source_url":url,"disputes":dict(reason),"status":"unresolved"}
    try:
        lines,sha,txt,_=pdf({"source_url":url},g)
        out["pdf_sha256"]=sha
        tr=team_parse(txt,g["day"],{g["home"],g["away"]})
        require(tr["team_order"]==[g["away"],g["home"]] and tr["overtime"]*5+48==g["duration_minutes"],"official fixture duration/order")
        for s in ("home","away"):
            t=g[s];require(all(tr["teams"][t][k]==v for k,v in g[s+"_box"].items()),"official team box differs")
        c=Counter();fix=[];seen=set()
        for t,ls in lines.items():
            rr=bg[gid,t];js=Counter(jersey(z[1]) for z in ls)
            require(len(ls)==sum(q["active"] for q in rr),"official active count differs")
            for line in ls:
                q,method=resolve_named(line,rr,names,ln,logs,js)
                require(q is not None and q["key"] not in seen,"unresolved official identity")
                seen.add(q["key"]);c["named_rows"]+=1
                x=logs[q["key"]];v=line[3]
                for i in MODEL_IDX:
                    if q["counts"][i]!=x["counts"][i]:
                        c["disputed_model_fields"]+=1
                        c["official_agrees_box" if v[i]==q["counts"][i] else "official_agrees_log" if v[i]==x["counts"][i] else "official_neither"]+=1
                if q["counts"][:-1]!=v[:-1] or abs(q["seconds"]-line[2])>1:
                    fix.append((t,line,q))
                if abs(q["seconds"]-x["seconds"])>60:
                    c["minute_disputes"]+=1
                    c["official_seconds_agree_box_within_1" if abs(line[2]-q["seconds"])<=1 else "official_seconds_require_overlay"]+=1
        require(len(seen)==sum(q["active"] for t in (g["home"],g["away"]) for q in bg[gid,t]),"official identity coverage")
        if fix:
            second=url.replace(".pdf","_book.pdf")
            other,sha2,_,_=pdf({"source_url":second},g);out["second_source_url"]=second;out["second_pdf_sha256"]=sha2
            require(all(sum(z==line for z in other[t])==1 for t,line,q in fix),"second official copy differs")
        # Only calculate corrected totals; original rows and identifiers never written.
        adjusted={q["key"]:(line[2],line[3]) for t,line,q in fix}
        for s in ("home","away"):
            t=g[s];rr=bg[gid,t];stats=[adjusted.get(q["key"],(q["seconds"],q["counts"])) for q in rr]
            require(all(sum(v[i] for _,v in stats)==g[s+"_box"][f] for f,i in zip(TEAM_FIELDS,TEAM_IDX)),"post-adjudication team totals")
            require(sum(v[11] for _,v in stats)<=g[s+"_box"]["tov"],"post-adjudication turnovers")
            require(abs(sum(m for m,_ in stats)-g["duration_minutes"]*300)<=len(rr),"post-adjudication minute sum")
        out.update(status="official_adjudication_complete",counts=dict(c),rows_requiring_evidenced_overlay=len(fix))
    except Exception as e:out.update(reason=str(e)[:250])
    return out

def run():
    import pyarrow.parquet as pq
    c=read(PROJECT/"config/v202p0_current_player_adjudication.json")
    require(all(blob_sha(PROJECT/k)==v for k,v in c["pins"].items()),"pin changed")
    p=read(PROJECT/"config/v202p0_inference_scope.json")
    require(not any(p[k] for k in ("production_active","training_active","market_linkage","raw_rows_persisted")),"isolation")
    assets={a["kind"]:a for a in p["assets"]}
    def load(k,cols):
        a=assets[k];raw=get(a["url"],a["bytes"],sha=a["sha256"])
        return pq.ParquetFile(io.BytesIO(raw)).read(columns=cols).to_pylist()
    fixed,_=corrected_rows(load("team",read(PROJECT/"config/sdv_advanced_scope_v1868.json")["allowed_columns"]),read(PROJECT/"config/v202p0_current_repairs.json"))
    games,_=parse_rows(fixed,2026);idx={g["id"]:g for g in games};require(len(idx)==261,"snapshot size")
    sc=p["schedule"];schedule={str(g["gameId"]).zfill(10):g for g in game_rows(json.loads(get(sc["url"],sc["bytes"],blob=sc["blob"])))}
    for g in games:
        z=schedule[g["id"]];require((team(z["homeTeam"]["teamTricode"]),team(z["awayTeam"]["teamTricode"]),day_of(z["gameDateEst"]))==(g["home"],g["away"],g["day"]),"schedule")
        g["venue_type"]="neutral" if z["isNeutral"] else "home_court"
    pc=read(PROJECT/"config/player_scope_v190.json");ic=read(PROJECT/"config/player_admission_v1901.json")["additional_identity_columns"]
    rows={};gr={};nm={}
    for k in ("player_game_logs","player_boxscores"):
        rows[k],gr[k],q,nm[k],_=parse(load(k,pc["columns"][k]+ic[k]),k,2026,idx)
        require(not q["errors"],"snapshot parse")
    logs=rows["player_game_logs"];boxes=rows["player_boxscores"];bg=gr["player_boxscores"]
    cases=disputed(idx,logs,boxes,bg)
    require(0<len(cases)<=c["max_disputed_games"],"disputed fixture cap: "+str(len(cases)))
    def work(gid):return resolve(idx[gid],cases[gid],idx,logs,boxes,bg,nm["player_boxscores"],nm["player_game_logs"])
    with ThreadPoolExecutor(max_workers=2) as pool:items=list(pool.map(work,sorted(cases)))
    pass_n=sum(x["status"]=="official_adjudication_complete" for x in items)
    return {"status":"targeted_current_player_adjudication_complete","checked_at_utc":now(),"affected_games":len(cases),"official_adjudicated_games":pass_n,"unresolved_games":len(cases)-pass_n,"items":items,"player_snapshot_disputes_adjudicated":pass_n==len(cases),"model_fields":[LOG[i] for i in MODEL_IDX],"plus_minus_used":False,"target_cutoff_history_complete":False,"current_inference_ready":False,"forecast_created":False,"training":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:300],"checked_at_utc":now(),"current_inference_ready":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
