"""Fixed player audit with seconds carry, named official rows, and PM adjudication."""
import io,hashlib,re,unicodedata
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from records import read,require
from historical_quality import canonical_digest
from official_final_box_v1869 import get_pdf,dual,fitz_layout,NICKS,normalize,parse as team_parse
from player_quality_v190 import load_asset,parse as old_parse,reconcile,seconds as old_seconds,LOG

def seconds(s):
    m=re.fullmatch(r"(\d+):60",str(s).strip())
    return (int(m[1])+1)*60 if m else old_seconds(s)

def clean(s):
    return "".join(c for c in unicodedata.normalize("NFKD",str(s)).lower() if c.isascii() and c.isalnum())

def parse(rows,kind,y,idx):
    # Pass a copy to the previous strict parser; source bytes unchanged.
    changed=0
    for x in rows:
        if kind=="player_boxscores" and str(x["game_id"]).zfill(10).startswith("002"):
            m=re.fullmatch(r"(\d+):60",str(x["minutes"]).strip())
            if m:x["minutes"]=f"{int(m[1])+1}:00";changed+=1
    result,groups,quality=old_parse(rows,kind,y,idx)
    names={}
    for x in rows:
        if not str(x["game_id"]).zfill(10).startswith("002"):continue
        from historical_training import team
        log=kind=="player_game_logs"
        k=(str(x["game_id"]).zfill(10),team(x["team_abbreviation" if log else "team_tricode"]),int(x["player_id" if log else "person_id"]))
        if k not in result:continue
        if log:names[k]={"name":str(x["player_name"])}
        else:names[k]={"name":str(x["first_name"])+" "+str(x["family_name"]),"short":str(x["name_i"]),
                      "first":str(x["first_name"]),"family":str(x["family_name"]),"jersey":str(x["jersey_num"])}
    return result,groups,quality,names,changed

def named_lines(txt,day,teams):
    b=team_parse(txt,day,teams,require_period=False)
    heads=[]
    for h in re.finditer(r"(?im)^([^\n]*?)\s*\(\d+\s*-\s*\d+\)\s*$",txt):
        for t in teams:
            if re.search(r"\b"+re.escape(NICKS[t])+r"$",normalize(h[1])):heads.append((t,h.end()))
    out={}
    for i,(t,start) in enumerate(heads):
        chunk=txt[start:heads[i+1][1] if i==0 else len(txt)]
        end=re.search(r"(?m)^\s*\d{3}:00[ \t]+",chunk);require(end is not None,"Missing totals")
        vals=[]
        for m in re.finditer(r"(?m)^([^\n]*?)\b(\d{1,2}:[0-5]\d)[ \t]+((?:-?\d+[ \t]+){15}-?\d+)[ \t]*$",chunk[:end.start()]):
            n=list(map(int,m[3].split()))
            pre=m[1].strip()
            j=re.match(r"^(\d{1,2})\s+",pre)
            jersey=j[1] if j else None
            name=pre[j.end():] if j else pre
            name=re.sub(r"\s+(?:[GFC]|[GF]-[GF]|[FC]-[FC])\s*$","",name).strip()
            vals.append((clean(name),jersey,seconds(m[2]),tuple(n[k] for k in (0,1,2,3,4,5,6,7,9,11,13,12,10,15,14))))
        require(len(vals)>=5 and sum(z[3][13] for z in vals)==b["teams"][t]["pts"],"Official player sum incomplete")
        out[t]=vals
    require(len(out)==2,"Two teams required")
    return out

def aliases(n):
    a={clean(n["name"]),clean(n.get("short",""))}
    if n.get("first"):a.add(clean(n["first"][0]+n["family"]))
    return a-{""}

def match_identity(line,candidates,names,lognames):
    nm,j,_,_=line
    # Unique full-name match, or short-name match with jersey corroboration.
    matches=[]
    for q in candidates:
        k=q["key"];n=names[k]
        full={clean(n["name"]),clean(lognames.get(k,{}).get("name",""))}-{""}
        if nm in full or (nm in aliases(n) and j is not None and str(j).lstrip("0")==n["jersey"].lstrip("0")):
            matches.append(q)
    return matches

def compare(r,idx,boxes,names,lognames,logs,extra=False):
    from pypdf import PdfReader
    import fitz
    g=idx[r["id"]];out={"id":r["id"],"status":"unavailable","extra_pm_review":extra}
    try:
        raw=get_pdf(r["source_url"]);sha=hashlib.sha256(raw).hexdigest()
        if "pdf_sha256" in r:require(sha==r["pdf_sha256"],"PDF hash changed")
        _,page=dual(raw,g["day"],{g["home"],g["away"]});p=page-1
        a=named_lines(PdfReader(io.BytesIO(raw)).pages[p].extract_text(extraction_mode="layout"),g["day"],{g["home"],g["away"]})
        with fitz.open(stream=raw,filetype="pdf") as d:b=named_lines(fitz_layout(d[p]),g["day"],{g["home"],g["away"]})
        # Normalize jersey/name in both extractors and require identical rows.
        require({t:Counter(v) for t,v in a.items()}=={t:Counter(v) for t,v in b.items()},"Independent named extractors disagree")
        c=Counter();fielddiff=Counter();used=set()
        for t,lines in a.items():
            candidates=[q for q in boxes[g["id"],t] if q["active"]]
            c["source_lines"]+=len(candidates)
            for line in lines:
                c["official_lines"]+=1
                m=match_identity(line,candidates,names,lognames)
                if len(m)!=1:c["identity_unmatched_or_ambiguous"]+=1;continue
                q=m[0];k=q["key"]
                if k in used:c["duplicate_identity"]+=1;continue
                used.add(k);c["identity_matched"]+=1
                for f,v,w in zip(LOG,line[3],q["counts"]):
                    if v!=w:fielddiff[f]+=1
                c["non_pm_fields_checked"]+=14
                c["non_pm_fields_matched"]+=sum(v==w for v,w in zip(line[3][:-1],q["counts"][:-1]))
                delta=abs(line[2]-q["seconds"])
                c["seconds_exact"]+=int(delta==0);c["seconds_within_1"]+=int(delta<=1)
                c["seconds_gt_1"]+=int(delta>1)
                c["max_seconds_delta"]=max(c["max_seconds_delta"],delta)
                if k in logs and logs[k]["counts"][-1]!=q["counts"][-1]:
                    c["pm_disputed_reviewed"]+=1
                    c["pm_official_agrees_box"]+=int(line[3][-1]==q["counts"][-1])
                    c["pm_official_agrees_log"]+=int(line[3][-1]==logs[k]["counts"][-1])
                    c["pm_official_neither"]+=int(line[3][-1] not in (q["counts"][-1],logs[k]["counts"][-1]))
        ok=c["official_lines"]==c["source_lines"]==c["identity_matched"] and c["non_pm_fields_checked"]==c["non_pm_fields_matched"] and c["seconds_gt_1"]==0
        out.update(status="match_training_fields" if ok else "mismatch",counts=dict(c),field_differences=dict(fielddiff),pdf_sha256=sha,source_url=r["source_url"])
    except Exception as e:out.update(error=type(e).__name__,detail=str(e)[:200])
    return out

def study(games,root,prior):
    import copy
    cfg=copy.deepcopy(read(root/"config/player_scope_v190.json"));policy=read(root/"config/player_admission_v1901.json")
    for k,v in policy["additional_identity_columns"].items():cfg["columns"][k]+=v
    idx={g["id"]:g for g in games};require(len(idx)==6150,"Game coverage")
    require(all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Isolation")
    allrows={k:{} for k in cfg["columns"]};groups={k:{} for k in cfg["columns"]};names={k:{} for k in cfg["columns"]}
    out={"status":"player_admission_incomplete","partitions":[],"raw_rows_persisted":0,"training":{"status":"blocked"}}
    for a in cfg["assets"]:
        raw,rec=load_asset(a,cfg)
        rows,g,q,n,changed=parse(raw,a["kind"],a["season"],idx)
        allrows[a["kind"]].update(rows);groups[a["kind"]].update(g);names[a["kind"]].update(n)
        out["partitions"].append({"kind":a["kind"],"season":a["season"],"sha256":rec["sha256"],"normalized_seconds60":changed,**q})
    out["quality"]=reconcile(idx,groups["player_game_logs"],groups["player_boxscores"])
    logs=allrows["player_game_logs"];boxes=allrows["player_boxscores"]
    disputed={k for k in logs.keys()&boxes.keys() if logs[k]["counts"][-1]!=boxes[k]["counts"][-1]}
    out["pm_disputed_rows"]=len(disputed);out["pm_disputed_games"]=sorted({k[0] for k in disputed})
    out["canonical_player_digest"]={k:canonical_digest(sorted(rows.values(),key=lambda r:r["key"])) for k,rows in allrows.items()}
    audit=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")
    refs=audit["reference_receipts"];require(len(refs)==60,"Frozen sample")
    def work(r):return compare(r,idx,groups["player_boxscores"],names["player_boxscores"],names["player_game_logs"],logs)
    with ThreadPoolExecutor(max_workers=3) as pool:result=list(pool.map(work,refs))
    out["official_sample"]=result;out["official_sample_counts"]=dict(Counter(r["status"] for r in result))
    extras=[]
    for gid in out["pm_disputed_games"]:
        if gid in {r["id"] for r in refs}:continue
        g=idx[gid];d=g["day"].replace("-","")
        extras.append({"id":gid,"source_url":f'https://statsdmz.nba.com/pdfs/{d}/{d}_{g["away"]}{g["home"]}.pdf'})
    with ThreadPoolExecutor(max_workers=3) as pool:out["pm_extra_refs"]=list(pool.map(lambda r:compare(r,idx,groups["player_boxscores"],names["player_boxscores"],names["player_game_logs"],logs,True),extras))
    aggregate=Counter()
    for r in result:aggregate.update(r.get("counts",{}))
    out["official_aggregate"]=dict(aggregate)
    pm=Counter()
    for r in result+out["pm_extra_refs"]:
        pm.update({k:v for k,v in r.get("counts",{}).items() if k.startswith("pm_")})
    out["pm_adjudication"]=dict(pm)
    qc=out["quality"];m=qc["mismatches"];c=qc["counts"]
    out["gate"]={"normalized_309":sum(p["normalized_seconds60"] for p in out["partitions"])==309,
        "no_parse_errors":all(not p["errors"] for p in out["partitions"]),
        "all_team_counts":c["box_team_fields_matched"]==c["box_team_fields_checked"]==110700,
        "all_team_minutes":c["box_team_minutes_within_1s_per_row"]==12300,
        "all_non_pm_cross_source":not {k:v for k,v in m.items() if k!="individual_plus_minus"},
        "all_official_named":out["official_sample_counts"]=={"match_training_fields":60},
        "all_pm_reviewed":pm["pm_disputed_reviewed"]==len(disputed)}
    out["status"]="player_admission_passed" if all(out["gate"].values()) else "player_admission_blocked"
    out["training"]={"status":"blocked","reason":"Training requires completed named audit; PM excluded regardless of adjudication."}
    if out["status"]=="player_admission_passed":
        from player_impact_v1901 import study as train
        try:out["training"]=train(games,root,prior,groups["player_boxscores"])
        except Exception as e:out["training"]={"status":"failed","error":type(e).__name__,"detail":str(e)[:300]}
    return out
