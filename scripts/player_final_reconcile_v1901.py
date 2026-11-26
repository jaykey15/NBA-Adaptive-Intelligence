"""Resolve only evidenced V1.9.0.1 remaining discrepancies; conditional training."""
import copy,io,hashlib,re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from records import read,require
from historical_quality import canonical_digest
from player_admission_v1901 import parse,named_lines,match_identity,clean
from player_quality_v190 import load_asset,reconcile,LOG
from official_final_box_v1869 import get_pdf,dual,fitz_layout

def jersey(s):
    s=str(s).strip()
    return str(int(s)) if s.isdigit() else None

def pdf(r,g):
    from pypdf import PdfReader
    import fitz
    raw=get_pdf(r["source_url"]);sha=hashlib.sha256(raw).hexdigest()
    if r.get("pdf_sha256"):require(sha==r["pdf_sha256"],"PDF changed")
    _,page=dual(raw,g["day"],{g["home"],g["away"]})
    a=PdfReader(io.BytesIO(raw)).pages[page-1].extract_text(extraction_mode="layout")
    with fitz.open(stream=raw,filetype="pdf") as d:b=fitz_layout(d[page-1])
    x,y=[named_lines(z,g["day"],{g["home"],g["away"]}) for z in (a,b)]
    require({t:Counter(v) for t,v in x.items()}=={t:Counter(v) for t,v in y.items()},"Named extraction disagreement")
    return x,sha,a,b

def resolve_named(line,all_candidates,names,lognames,logs,jerseys):
    active=[q for q in all_candidates if q["active"]]
    direct=match_identity(line,active,names,lognames)
    if len(direct)==1:return direct[0],"direct_name"
    j=jersey(line[1])
    pool=[q for q in all_candidates if j is not None and jersey(names[q["key"]]["jersey"])==j]
    if len(pool)!=1 or jerseys[j]!=1:return None,"unresolved"
    q=pool[0];k=q["key"]
    # Independent PDF jersey+team, unique source roster jersey, identical full
    # non-PM counts in PDF and both NBA statistical extracts, same player ID.
    if q["active"] and k in logs and q["counts"][:-1]==logs[k]["counts"][:-1]==line[3][:-1]:
        return q,"unique_jersey_and_14_counts_both_sources"
    return None,"unresolved"

def official(r,idx,groups,names,lognames,logs):
    g=idx[r["id"]];out={"id":g["id"],"status":"unresolved"}
    try:
        lines,sha,_,_=pdf(r,g);c=Counter();diff=Counter();fix=[];seen=set()
        for t,ls in lines.items():
            cand=groups[g["id"],t];j=Counter(jersey(z[1]) for z in ls)
            c["source_lines"]+=sum(q["active"] for q in cand)
            for line in ls:
                c["official_lines"]+=1
                q,method=resolve_named(line,cand,names,lognames,logs,j);c[method]+=1
                if q is None:continue
                require(q["key"] not in seen,"Duplicate matched identity");seen.add(q["key"])
                c["identity_matched"]+=1
                require(q["counts"][:-1]==line[3][:-1],"Non-PM count mismatch")
                c["non_pm_fields_matched"]+=14
                delta=abs(q["seconds"]-line[2]);c["original_delta_"+str(delta)]+=1
                if delta>1:fix.append((q,line[2],t,line))
        require(c["identity_matched"]==c["official_lines"]==c["source_lines"],"Unresolved identity or active row count")
        second_sha=None
        if fix:
            url=r["source_url"];other=url.replace("_book.pdf",".pdf") if url.endswith("_book.pdf") else url.replace(".pdf","_book.pdf")
            otherlines,second_sha,_,_=pdf({"source_url":other},g)
            for q,s,t,line in fix:
                require(sum(z==line for z in otherlines[t])==1,"Second official copy fails exact row confirmation")
                require(abs(q["seconds"]-s)==2,"Unexpected seconds difference")
            for q,s,t,line in fix:q["seconds"]=s
        out.update(status="match_training_fields_after_evidenced_reconciliation",counts=dict(c),seconds_overlays=len(fix),pdf_sha256=sha,source_url=r["source_url"],second_pdf_sha256=second_sha)
    except Exception as e:out.update(detail=str(e)[:220],counts=dict(locals().get("c",{})))
    return out

def zero_row(idx,logs,boxes,groups,names,lognames):
    a={k for k,q in logs.items() if q["active"]};b={k for k,q in boxes.items() if q["active"]}
    extra=a-b;other=b-a
    out={"log_only":len(extra),"box_only":len(other),"status":"unresolved"}
    try:
        require(len(extra)==1 and not other,"Unexpected appearance mismatch")
        k=next(iter(extra));gid,t,p=k;require((gid,t)==("0022200140","LAL"),"Unexpected game/team")
        q=logs[k];z=boxes.get(k)
        out.update(log_zero_seconds=q["seconds"]==0,log_non_pm_zero=not any(q["counts"][:-1]),box_row_exists=z is not None,
                   box_nonplaying=z is not None and not z["active"],box_zero_seconds=z is not None and z["seconds"]==0)
        require(q["seconds"]==0 and not any(q["counts"][:-1]) and z is not None and not z["active"] and z["seconds"]==0 and not any(z["counts"][:-1]),"Not a zero-exposure classification discrepancy")
        g=idx[gid];d=g["day"].replace("-","");url=f'https://statsdmz.nba.com/pdfs/{d}/{d}_{g["away"]}{g["home"]}.pdf'
        ls,sha,a_txt,b_txt=pdf({"source_url":url},g)
        n=names[k];jn=jersey(n["jersey"])
        # Verify explicitly named DNP/inactive/zero-exposure line in both
        # extractors, using source full name/short name and unique jersey.
        aliases={clean(n["name"]),clean(n["short"]),clean(lognames[k]["name"])}
        def evidence(txt):
            for line in txt.splitlines():
                m=re.match(r"^\s*(\d{1,2})\s+(.+)$",line)
                if not m or jersey(m[1])!=jn:continue
                parts=re.split(r"\s+(?:DNP|DND|NWT|Inactive|Did Not Play|0:00)\b",m[2],maxsplit=1,flags=re.I)
                if len(parts)==2 and clean(parts[0]) in aliases:return True
            return False
        require(evidence(a_txt) and evidence(b_txt),"Official zero-exposure identity not established")
        out.update(status="verified_zero_exposure_log_classification_only",source_url=url,pdf_sha256=sha)
    except Exception as e:out["detail"]=str(e)[:200]
    return out

def study(games,root,parent):
    cfg=copy.deepcopy(read(root/"config/player_scope_v190.json"))
    policy=read(root/"config/player_admission_v1901.json")
    for k,v in policy["additional_identity_columns"].items():cfg["columns"][k]+=v
    require(all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Isolation")
    prev=read(root/"reports/quantitative/player_admission_v1901.json")["player_audit"]
    require(prev["gate"]["normalized_309"] and prev["gate"]["all_pm_reviewed"] and prev["gate"]["all_team_minutes"],"Prior audit incomplete")
    idx={g["id"]:g for g in games};allrows={k:{} for k in cfg["columns"]};groups={k:{} for k in cfg["columns"]};names={k:{} for k in cfg["columns"]}
    for a in cfg["assets"]:
        raw,_=load_asset(a,cfg);rows,g,q,n,changed=parse(raw,a["kind"],a["season"],idx)
        require(not q["errors"],"Parse regression");allrows[a["kind"]].update(rows);groups[a["kind"]].update(g);names[a["kind"]].update(n)
    require({k:canonical_digest(sorted(rows.values(),key=lambda r:r["key"])) for k,rows in allrows.items()}==prev["canonical_player_digest"],"Player digest changed")
    logs=allrows["player_game_logs"];boxes=allrows["player_boxscores"];bg=groups["player_boxscores"]
    failed=[r for r in prev["official_sample"] if r["status"]!="match_training_fields"]
    require(len(failed)==13,"Prior failing sample changed")
    with ThreadPoolExecutor(max_workers=3) as pool:resolved=list(pool.map(lambda r:official(r,idx,bg,names["player_boxscores"],names["player_game_logs"],logs),failed))
    zero=zero_row(idx,logs,boxes,bg,names["player_boxscores"],names["player_game_logs"])
    qc=reconcile(idx,groups["player_game_logs"],bg);c=qc["counts"]
    gates={"all_60_named_training_fields":all(r["status"]=="match_training_fields_after_evidenced_reconciliation" for r in resolved),
           "full_team_sums_after_overlay":c["box_team_minutes_within_1s_per_row"]==12300 and c["box_team_fields_matched"]==110700,
           "only_evidenced_zero_exposure_exception":zero["status"]=="verified_zero_exposure_log_classification_only" and qc["mismatches"]=={"active_player_id_set_diff":1,"individual_plus_minus":37},
           "pm_reviewed":prev["pm_adjudication"]["pm_disputed_reviewed"]==37}
    out={"status":"player_final_admission_passed" if all(gates.values()) else "player_final_admission_blocked","gate":gates,"reused_47_passed_refs":47,
         "resolved_13":resolved,"zero_exposure":zero,"quality_after_overlay":qc,"raw_rows_persisted":0,
         "training":{"status":"blocked"}}
    if all(gates.values()):
        from player_impact_v1901 import study as train
        try:out["training"]=train(games,root,parent,bg)
        except Exception as e:out["training"]={"status":"failed","detail":str(e)[:300],"error":type(e).__name__}
    return out
