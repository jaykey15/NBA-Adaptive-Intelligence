"""V1.9.0 isolated player data admission. No persistent player rows."""
import io,hashlib,re,json,urllib.request
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from records import read,require,now
from historical_training import team
from official_final_box_v1869 import get_pdf,dual,fitz_layout,NICKS,normalize
from historical_quality import canonical_digest

LOG=("fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","ast","stl","blk","tov","pf","pts","plus_minus")
BOX=("field_goals_made","field_goals_attempted","three_pointers_made","three_pointers_attempted","free_throws_made","free_throws_attempted","rebounds_offensive","rebounds_defensive","assists","steals","blocks","turnovers","fouls_personal","points","plus_minus_points")
TEAM_FIELDS=("fgm","fga","fg3m","fg3a","ftm","fta","orb","drb","pts")
def seconds(s):
    if s is None or str(s).strip()=="":return None
    m=re.fullmatch(r"(\d+):([0-5]\d)(?:\.\d+)?",str(s).strip())
    if m:return int(m[1])*60+int(m[2])
    m=re.fullmatch(r"PT(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?",str(s).strip())
    if m and (m[1] or m[2]):return round(int(m[1] or 0)*60+float(m[2] or 0))
    raise ValueError("Unrecognized minute representation")

def counts(row,fields):
    z=[]
    for k in fields:
        v=row[k];require(v is not None and float(v).is_integer(),"Missing/noninteger count")
        z.append(int(v))
    require(min(z[:-1])>=0 and z[0]<=z[1] and z[2]<=z[3]<=z[1] and z[2]<=z[0] and z[4]<=z[5],"Count bounds")
    require(z[-2]==2*z[0]+z[2]+z[4],"Points arithmetic")
    return tuple(z)

def load_asset(a,scope):
    import pyarrow.parquet as pq
    require(a in scope["assets"] and a["kind"] in ("player_game_logs","player_boxscores"),"Unexpected player asset")
    expected=f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_{a["kind"]}/{a["kind"]}_{a["season"]+1}.parquet'
    require(a["url"]==expected and 2021<=a["season"]<=2025,"Unexpected player URL")
    req=urllib.request.Request(a["url"],headers={"User-Agent":"Static-Private-Player-Research/1.9.0"})
    with urllib.request.urlopen(req,timeout=30) as resp:raw=resp.read(a["bytes"]+1)
    require(len(raw)==a["bytes"] and hashlib.sha256(raw).hexdigest()==a["sha256"],"Pinned hash/size mismatch")
    f=pq.ParquetFile(io.BytesIO(raw));require(0<f.metadata.num_rows<50000,"Asset row cap")
    rows=f.read(columns=scope["columns"][a["kind"]]).to_pylist()
    rec=dict(kind=a["kind"],season=a["season"],sha256=a["sha256"],bytes=len(raw),source_rows=len(rows),schema=str(f.schema_arrow),status="verified")
    return rows,rec

def parse(rows,kind,y,idx):
    rec=Counter();bad=Counter();out={};games=defaultdict(list)
    for x in rows:
        gid=str(x["game_id"]).zfill(10)
        if not gid.startswith("002"):rec["non_regular"]+=1;continue
        rec["regular_rows"]+=1
        try:
            require(gid in idx and idx[gid]["season"]==y,"Unknown game or season")
            g=idx[gid];islog=kind=="player_game_logs"
            t=team(x["team_abbreviation" if islog else "team_tricode"]);p=int(x["player_id" if islog else "person_id"])
            require(p>0 and t in (g["home"],g["away"]),"Player/team identity")
            k=(gid,t,p);require(k not in out,"Duplicate player-game-team key")
            if islog:
                require(str(x["game_date"])[:10]==g["day"],"Log date differs")
                require(str(x["season_type"]).lower().replace("-"," ").replace("_"," ")=="regular season","Season type")
                m=x["min"];require(m is not None and float(m).is_integer() and 0<=m<=g["duration_minutes"],"Log minutes invalid")
                v=counts(x,LOG);s=int(m)*60;active=True;comment=""
            else:
                require(str(x["season_type_id"])=="2","Box season type")
                require(x["side"] in ("home","away") and g[x["side"]]==t,"Box designated side differs")
                s=seconds(x["minutes"]);comment=str(x["comment"] or "").strip()
                # Blank minute means no recorded playing time, not known pre-tip status.
                active=s is not None and (s>0 or not comment)
                if active:
                    require(0<=s<=g["duration_minutes"]*60,"Box minutes invalid")
                    v=counts(x,BOX)
                else:
                    require(all(x[f] in (0,0.,None) for f in BOX),"Nonplaying row with counts")
                    v=(0,)*len(BOX);s=0
            row={"key":k,"seconds":s,"counts":v,"active":active,"comment_present":bool(comment)}
            out[k]=row;games[gid,t].append(row);rec["valid_rows"]+=1;rec["active_rows"]+=int(active)
            rec["nonplaying_rows"]+=int(not active)
            rec["comment_rows"]+=int(bool(comment))
        except Exception as e:bad[str(e)[:120]]+=1
    return out,games,{"counts":dict(rec),"errors":dict(bad)}

def reconcile(idx,logs,boxes):
    totals=Counter();diff=Counter();by=defaultdict(Counter);examples=defaultdict(list)
    def fail(k,g,t): 
        diff[k]+=1;by[g["season"]][k]+=1
        if len(examples[k])<10:examples[k].append({"id":g["id"],"team":t})
    for gid,g in idx.items():
        for side in ("home","away"):
            t=g[side];a=logs.get((gid,t),[]);b=boxes.get((gid,t),[])
            totals["team_games"]+=1
            if a:totals["log_team_coverage"]+=1
            if b:totals["box_team_coverage"]+=1
            if not a or not b:fail("missing_team",g,t);continue
            x={r["key"][2]:r for r in a};y={r["key"][2]:r for r in b if r["active"]}
            totals["log_active_rows"]+=len(x);totals["box_active_rows"]+=len(y)
            totals["paired_active_rows"]+=len(x.keys()&y.keys())
            if x.keys()!=y.keys():fail("active_player_id_set_diff",g,t)
            for p in x.keys()&y.keys():
                totals["cross_source_player_counts_checked"]+=len(LOG)
                for k,v,w in zip(LOG,x[p]["counts"],y[p]["counts"]):
                    if v==w:totals["cross_source_player_counts_matched"]+=1
                    else:fail("individual_"+k,g,t)
                if abs(x[p]["seconds"]-y[p]["seconds"])>60:fail("rounded_minutes_gt60s",g,t)
            # Team TOV includes nonplayer turnovers; compare as lower bound, not equality.
            ref=g[side+"_box"]
            for kind,rows in (("log",a),("box",b)):
                s=[sum(q["counts"][i] for q in rows) for i in range(len(LOG))]
                totals[kind+"_team_fields_checked"]+=len(TEAM_FIELDS)
                for field,i in zip(TEAM_FIELDS,(0,1,2,3,4,5,6,7,13)):
                    if s[i]==ref[field]:totals[kind+"_team_fields_matched"]+=1
                    else:fail(kind+"_team_"+field,g,t)
                if s[11]>ref["tov"]:fail(kind+"_player_tov_gt_team",g,t)
                if kind=="box":
                    delta=sum(q["seconds"] for q in rows)-g["duration_minutes"]*300
                    totals["box_team_minutes_checked"]+=1
                    if abs(delta)<=len(rows):totals["box_team_minutes_within_1s_per_row"]+=1
                    else:fail("box_team_minutes",g,t)
                else:
                    delta=sum(q["seconds"] for q in rows)-g["duration_minutes"]*300
                    if abs(delta)<=60*len(rows):totals["log_team_minutes_rounding_bound"]+=1
                    else:fail("log_team_minutes",g,t)
    return {"counts":dict(totals),"mismatches":dict(diff),"by_season":{str(k):dict(v) for k,v in by.items()},"example_game_ids":dict(examples)}

def player_lines(txt,day,teams):
    # Match numeric player box rows bounded by verified team headings and totals.
    # Multiset reconciliation, not a player-ID mapping from PDFs.
    from official_final_box_v1869 import parse as team_parse
    b=team_parse(txt,day,teams,require_period=False)
    heads=[]
    for h in re.finditer(r"(?im)^([^\n]*?)\s*\(\d+\s*-\s*\d+\)\s*$",txt):
        for t in teams:
            if re.search(r"\b"+re.escape(NICKS[t])+r"$",normalize(h[1])):heads.append((t,h.end()))
    result={}
    for i,(t,start) in enumerate(heads):
        chunk=txt[start:heads[i+1][1] if i==0 else len(txt)]
        end=re.search(r"(?m)^\s*\d{3}:00[ \t]+",chunk);require(end is not None,"No player section total")
        vals=[]
        # Official ordering: 8 shooting/rebound counts, REB AST PF STL TO BLK +/- PTS.
        for m in re.finditer(r"(?m)^[^\n]*?\b(\d{1,2}:[0-5]\d)[ \t]+((?:-?\d+[ \t]+){15}-?\d+)[ \t]*$",chunk[:end.start()]):
            n=list(map(int,m[2].split()))
            vals.append((seconds(m[1]),tuple(n[j] for j in (0,1,2,3,4,5,6,7,9,11,13,12,10,15,14))))
        require(len(vals)>=5,"Insufficient official player lines")
        require(sum(x[1][13] for x in vals)==b["teams"][t]["pts"],"Player line points do not sum")
        result[t]=Counter(vals)
    require(len(result)==2,"Two player sections required")
    return result

def official_one(r,idx,boxes):
    from pypdf import PdfReader
    import fitz
    g=idx[r["id"]];out={"id":r["id"],"status":"unavailable"}
    try:
        raw=get_pdf(r["source_url"]);require(hashlib.sha256(raw).hexdigest()==r["pdf_sha256"],"Official PDF digest changed")
        _,page=dual(raw,g["day"],{g["home"],g["away"]});p=page-1
        a=player_lines(PdfReader(io.BytesIO(raw)).pages[p].extract_text(extraction_mode="layout"),g["day"],{g["home"],g["away"]})
        with fitz.open(stream=raw,filetype="pdf") as d:b=player_lines(fitz_layout(d[p]),g["day"],{g["home"],g["away"]})
        require(a==b,"Independent player line extractors disagree")
        n=0;matched=0
        for t,v in a.items():
            source=Counter((q["seconds"],q["counts"]) for q in boxes.get((g["id"],t),[]) if q["active"])
            n+=sum(v.values());matched+=sum((v&source).values())
            require(sum(source.values())==sum(v.values()),"Official/source player count differs")
        out.update(status="match" if matched==n else "mismatch",official_active_lines=n,matched_lines=matched,pdf_sha256=r["pdf_sha256"],source_url=r["source_url"])
    except Exception as e:out.update(error=type(e).__name__,detail=str(e)[:200])
    return out

def study(games,root,prior):
    cfg=read(root/"config/player_scope_v190.json")
    require(cfg["decision"]=="approved_one_time_closed_season_player_quality_research","Scope not approved")
    require(all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Isolation required")
    require(len(cfg["assets"])==10 and sum(x["bytes"] for x in cfg["assets"])<=cfg["limits"]["max_total_bytes"],"Asset cap")
    idx={g["id"]:g for g in games};require(len(idx)==6150,"Parent coverage changed")
    out={"status":"player_quality_incomplete","asset_receipts":[],"partitions":[],"raw_rows_persisted":0,"training":{"status":"blocked"}}
    allrows={k:{} for k in cfg["columns"]};groups={k:{} for k in cfg["columns"]}
    for a in cfg["assets"]:
        try:
            raw,rec=load_asset(a,cfg);rows,g,qual=parse(raw,a["kind"],a["season"],idx)
            out["asset_receipts"].append(rec);out["partitions"].append(dict(kind=a["kind"],season=a["season"],**qual))
            allrows[a["kind"]].update(rows);groups[a["kind"]].update(g)
        except Exception as e:out["asset_receipts"].append(dict(kind=a["kind"],season=a["season"],status="failed",detail=str(e)[:300]))
    if len(out["asset_receipts"])!=10 or any(r["status"]!="verified" for r in out["asset_receipts"]):return out
    out["quality"]=reconcile(idx,groups["player_game_logs"],groups["player_boxscores"])
    out["distinct_player_ids"]={k:len({x[2] for x in rows}) for k,rows in allrows.items()}
    out["canonical_player_digest"]={k:canonical_digest(sorted(rows.values(),key=lambda r:r["key"])) for k,rows in allrows.items()}
    audit=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")
    require(len(audit["reference_receipts"])==60,"Frozen reference sample missing")
    with ThreadPoolExecutor(max_workers=3) as pool:refs=list(pool.map(lambda r:official_one(r,idx,groups["player_boxscores"]),audit["reference_receipts"]))
    out["official_sample"]=refs;out["official_sample_counts"]=dict(Counter(r["status"] for r in refs))
    out["official_player_lines_checked"]=sum(r.get("official_active_lines",0) for r in refs);out["official_player_lines_matched"]=sum(r.get("matched_lines",0) for r in refs)
    out["status"]="player_quality_audit_complete"
    out["training"]={"status":"blocked","reason":"New player-specific admission requires resolution of all observed discrepancies and player-ID official identity checks. Postgame participant rows cannot establish pre-tip active roster; no current-game actual minutes or DNP as inputs."}
    return out
