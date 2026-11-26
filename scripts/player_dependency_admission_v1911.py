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
    if len(pool)!=1 or jerseys[j]!=1:
        # Evidence from the fixed alias diagnostic: source jersey is absent,
        # both source names agree, official surname agrees (suffix-normalized),
        # and the entire non-PM vector plus seconds uniquely identifies one
        # player in the same team/game. No fuzzy-name-only matching.
        candidates=[q for q in active if q["counts"][:-1]==line[3][:-1] and abs(q["seconds"]-line[2])<=1]
        if len(candidates)!=1:return None,"unresolved"
        q=candidates[0];k=q["key"];n=names[k]
        suffix=lambda v:re.sub(r"(?:jr|sr|iii|ii|iv)$","",v)
        fam=clean(n["family"]);nm=line[0];full=clean(n["name"])
        if (j is not None and jerseys[j]==1 and jersey(n["jersey"]) is None
            and fam and (nm.endswith(fam) or suffix(nm).endswith(suffix(fam)))
            and k in logs and full==clean(lognames[k]["name"])
            and q["counts"][:-1]==logs[k]["counts"][:-1]):
            return q,"unique_same_team_surname_counts_seconds"
        return None,"unresolved"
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
        require(q["seconds"]==0 and not any(q["counts"]) and z is None,"Not the evidenced zero-exposure missing row")
        g=idx[gid];d=g["day"].replace("-","");url=f'https://statsdmz.nba.com/pdfs/{d}/{d}_{g["away"]}{g["home"]}.pdf'
        expected="111170f0fae950ec5a73e09fd2b72455ebfa2d063c828218c0445350f2b93893"
        ls,sha,a_txt,b_txt=pdf({"source_url":url,"pdf_sha256":expected},g)
        nm=clean(lognames[k]["name"]);require(nm,"Missing log name")
        require(all(nm not in clean(txt) for txt in (a_txt,b_txt)),"Unexpected official zero row name")
        # Verify complete official positive/recorded player lines against box,
        # so exclusion does not discard an observed player or any exposure.
        for team,lines in ls.items():
            candidates=[x for x in groups[gid,team] if x["active"]]
            require(len(lines)==len(candidates),"Official active set count differs")
            js=Counter(jersey(line[1]) for line in lines);seen=set()
            for line in lines:
                m,_=resolve_named(line,groups[gid,team],names,lognames,logs,js)
                require(m is not None and m["key"] not in seen,"Zero-row fixture identity incomplete")
                seen.add(m["key"])
                require(m["counts"][:-1]==line[3][:-1] and abs(m["seconds"]-line[2])<=1,"Zero-row fixture counts/time differ")
        out.update(status="verified_zero_exposure_log_classification_only",source_url=url,pdf_sha256=sha,
                   policy="Quarantine one all-zero log-only record; official name absent, not confirmed DNP or roster membership; no training row created.")
    except Exception as e:out["detail"]=str(e)[:200]
    return out

def study(games,root,parent):
    # Rebuild exactly the admitted player data; no new source or expanded scope.
    receipt=read(root/"reports/quantitative/player_final_admit_v1901_retry2.json")
    prior=receipt["player_audit"]
    require(receipt["status"]=="player_final_admission_passed" and all(prior["gate"].values()),"Prior admission not passed")
    require(prior["training"]["status"]=="historical_player_rotation_and_score_complete","Prior training incomplete")
    require(receipt["admission"]["canonical_corrected_games_sha256"]==canonical_digest(games),"Team digest changed")
    cfg=copy.deepcopy(read(root/"config/player_scope_v190.json"))
    policy=read(root/"config/player_admission_v1901.json")
    for k,v in policy["additional_identity_columns"].items():cfg["columns"][k]+=v
    require(all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Isolation")
    prev=read(root/"reports/quantitative/player_admission_v1901.json")["player_audit"]
    idx={g["id"]:g for g in games};allrows={k:{} for k in cfg["columns"]};groups={k:{} for k in cfg["columns"]};names={k:{} for k in cfg["columns"]}
    for a in cfg["assets"]:
        raw,_=load_asset(a,cfg);rows,g,q,n,changed=parse(raw,a["kind"],a["season"],idx)
        require(not q["errors"],"Parse regression");allrows[a["kind"]].update(rows);groups[a["kind"]].update(g);names[a["kind"]].update(n)
    require({k:canonical_digest(sorted(rows.values(),key=lambda r:r["key"])) for k,rows in allrows.items()}==prev["canonical_player_digest"],"Player digest changed")
    logs=allrows["player_game_logs"];boxes=allrows["player_boxscores"];bg=groups["player_boxscores"]
    # Reapply only the three previously proven second overlays. No repeat
    # requests for remaining 57 samples or the zero-exposure fixture.
    refs=[r for r in prior["resolved_13"] if r.get("seconds_overlays",0)>0]
    require(len(refs)==3,"Overlay receipt changed")
    with ThreadPoolExecutor(max_workers=3) as pool:resolved=list(pool.map(lambda r:official(r,idx,bg,names["player_boxscores"],names["player_game_logs"],logs),refs))
    require(all(r["status"]=="match_training_fields_after_evidenced_reconciliation" and r["seconds_overlays"]==1 for r in resolved),"Overlay replay failed")
    require(all(a["pdf_sha256"]==b["pdf_sha256"] and a["second_pdf_sha256"]==b["second_pdf_sha256"] for a,b in zip(refs,resolved)),"Official copy digest changed")
    corrected=canonical_digest(sorted(boxes.values(),key=lambda r:r["key"]))
    require(corrected==prior["canonical_corrected_box_sha256"],"Corrected player digest changed")
    out={"status":"player_dependency_pending","parent_receipt_sha256":canonical_digest(receipt),"corrected_box_sha256":corrected,
         "reused_admission":True,"raw_rows_persisted":0,"training":{"status":"pending"}}
    oracle=read(root/"reports/quantitative/player_oracle_v1902.json")
    require(oracle["status"]=="historical_player_oracle_complete" and oracle["player_audit"]["corrected_box_sha256"]==corrected,"Oracle parent changed")
    require(oracle["player_audit"]["experiment_sha256"]==canonical_digest(read(root/"config/player_oracle_v1902.json")),"Oracle experiment changed")
    out["oracle_parent_sha256"]=canonical_digest(oracle)
    value=read(root/"reports/quantitative/player_value_v191.json")
    require(value["status"]=="historical_player_value_complete" and value["player_audit"]["corrected_box_sha256"]==corrected,"Value parent changed")
    require(value["player_audit"]["experiment_sha256"]==canonical_digest(read(root/"config/player_value_v191.json")),"Value experiment changed")
    out["value_parent_sha256"]=canonical_digest(value)
    experiment=read(root/"config/player_dependency_v1911.json");out["experiment_sha256"]=canonical_digest(experiment)
    from player_dependency_v1911 import study as train
    try:
        out["training"]=train(games,root,parent,bg,receipt,experiment)
        out["status"]=out["training"]["status"]
    except Exception as e:
        out["status"]="player_dependency_failed";out["training"]={"status":"failed","error":type(e).__name__,"detail":str(e)[:400]}
    return out
