"""One official PDF pilot first, remaining 30 only on full adjudication success.
Header normalization is permitted only when both official tokens actually occur in the
first 1200 extracted characters, including character-spaced glyphs. No numeric repair
or substituted score evidence. Original historical parser remains unchanged.
"""
import io,json,hashlib,re,unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from sdv_advanced_audit_v1868 import parse_rows,get_pdf
from sdv_venue_archive_v187 import game_rows,day_of
from v202p0_current_repair import corrected_rows
from historical_training import team
from player_admission_v1901 import parse,named_lines
from player_quality_v190 import LOG,TEAM_FIELDS
from official_final_box_v1869 import parse as team_parse,fitz_layout
from v202p0_current_player_adjudication import disputed,MODEL_IDX,TEAM_IDX
import v202p0_current_player_adjudication as previous

REPORT=PROJECT/"reports/quantitative/v202p0_current_player_adjudication_retry2.json"
def header_evidence(txt):
    head=unicodedata.normalize("NFKC",txt[:1200]).upper()
    compact=re.sub(r"[^A-Z]","",head)
    return {"official_scorer_present":"OFFICIALSCORER" in compact,
            "final_box_present":"FINALBOX" in compact,
            "plain_header_present":"OFFICIAL SCORER" in re.sub(r"\s+"," ",head) and "FINAL BOX" in re.sub(r"\s+"," ",head),
            "text_chars":len(txt)}

def normalized_header(txt):
    ev=header_evidence(txt)
    require(ev["official_scorer_present"] and ev["final_box_present"],"official header evidence absent")
    # Canonical tokens only if both already exist in the extracted header;
    # all original body lines and numeric cells are unchanged.
    return txt if ev["plain_header_present"] else "OFFICIAL SCORER'S REPORT FINAL BOX\n"+txt

def plumber_layout(page):
    # Independent pdfminer/pdfplumber text engine; group words by actual top coordinates.
    words=sorted(page.extract_words(x_tolerance=3,y_tolerance=2,keep_blank_chars=False),key=lambda w:(w["top"],w["x0"]))
    groups=[]
    for w in words:
        if not groups or abs(w["top"]-groups[-1][0])>2.5:groups.append((w["top"],[w]))
        else:groups[-1][1].append(w)
    return "\n".join(" ".join(w["text"] for w in sorted(rr,key=lambda w:w["x0"])) for _,rr in groups)

def parse_pdf(r,g,diagnostic):
    from pypdf import PdfReader
    import fitz,pdfplumber
    raw=get_pdf(r["source_url"]);sha=hashlib.sha256(raw).hexdigest()
    rec={"url":r["source_url"],"sha256":sha,"bytes":len(raw),"retrieved_at_utc":now(),"pages":[]}
    diagnostic.append(rec)
    a=PdfReader(io.BytesIO(raw))
    with fitz.open(stream=raw,filetype="pdf") as b, pdfplumber.open(io.BytesIO(raw)) as pl:
        for i in range(min(len(a.pages),len(b),3)):
            p={"page":i+1,"extractors":{}};rec["pages"].append(p)
            texts={"pypdf":a.pages[i].extract_text(extraction_mode="layout"),"pymupdf":fitz_layout(b[i]),"pdfplumber":plumber_layout(pl.pages[i])}
            parsed={};named={};period={};norm={}
            for k,t in texts.items():
                z=header_evidence(t);p["extractors"][k]=z
                try:
                    norm[k]=normalized_header(t)
                    parsed[k]=team_parse(norm[k],g["day"],{g["home"],g["away"]},require_period=False)
                    named[k]=named_lines(norm[k],g["day"],{g["home"],g["away"]})
                    z["team_and_named_parse_passed"]=True
                    try:period[k]=team_parse(norm[k],g["day"],{g["home"],g["away"]})["overtime"]
                    except Exception as e:z["period_error"]=str(e)[:120]
                except Exception as e:z["parse_error"]=str(e)[:120]
            # Fixed priority: pypdf layout if fully parsed, otherwise independent pdfplumber.
            # Never select an extractor by whether its numeric values favor the source.
            other=next((k for k in ("pypdf","pdfplumber") if k in parsed and k in named),None)
            if other is None or "pymupdf" not in parsed or "pymupdf" not in named:continue
            try:
                x,y=parsed[other],parsed["pymupdf"]
                require(all(x[k]==y[k] for k in ("teams","team_order")),"Independent team extracts disagree")
                selected_period={k:v for k,v in period.items() if k in (other,"pymupdf")}
                require(selected_period and len(set(selected_period.values()))==1,"Period count unavailable or disagrees")
                require({t:Counter(v) for t,v in named[other].items()}=={t:Counter(v) for t,v in named["pymupdf"].items()},"Independent named extracts disagree")
                p["dual_extraction_passed"]=True;p["selected_independent_pair"]=[other,"pymupdf"]
                # use extractor with valid period proof in resolve; old resolve
                # independently checks date/order, team values and every active identity.
                k=next(iter(selected_period))
                return named[k],sha,norm[k],norm["pymupdf" if k==other else other]
            except Exception as e:p["comparison_error"]=str(e)[:120]
    raise ValueError("No page passed official header, team, named and period gates")

def resolve(g,reason,idx,logs,boxes,bg,names,ln):
    diag=[]
    # Each resolve runs in isolation; no process-global monkeypatch in worker threads.
    out=_resolve(g,reason,idx,logs,boxes,bg,names,ln,diag)
    out["pdf_diagnostics"]=diag
    return out

def _resolve(g,reason,idx,logs,boxes,bg,names,ln,diag):
    gid=g["id"];d=g["day"].replace("-","");url=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{g['away']}{g['home']}.pdf"
    out={"game_id":gid,"day":g["day"],"source_url":url,"disputes":dict(reason),"status":"unresolved"}
    try:
        lines,sha,txt,_=parse_pdf({"source_url":url},g,diag)
        out["pdf_sha256"]=sha
        tr=team_parse(txt,g["day"],{g["home"],g["away"]})
        require(tr["team_order"]==[g["away"],g["home"]] and tr["overtime"]*5+48==g["duration_minutes"],"official fixture duration/order")
        for s in ("home","away"):
            t=g[s];require(all(tr["teams"][t][k]==v for k,v in g[s+"_box"].items()),"official team box differs")
        c=Counter();fix=[];seen=set()
        for t,ls in lines.items():
            rr=bg[gid,t];js=Counter(previous.jersey(z[1]) for z in ls)
            require(len(ls)==sum(q["active"] for q in rr),"official active count differs")
            for line in ls:
                q,method=previous.resolve_named(line,rr,names,ln,logs,js)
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
            other,sha2,_,_=parse_pdf({"source_url":second},g,diag);out["second_source_url"]=second;out["second_pdf_sha256"]=sha2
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
    c=read(PROJECT/"config/v202p0_current_player_adjudication_retry2.json")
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
    prior=read(PROJECT/"reports/quantitative/v202p0_current_player_adjudication.json")
    require(set(cases)=={x["game_id"] for x in prior["items"]} and len(cases)==31,"original affected set changed")
    pilot=work("0022600003")
    items=[pilot]
    if pilot["status"]=="official_adjudication_complete":
        with ThreadPoolExecutor(max_workers=2) as pool:items.extend(pool.map(work,sorted(set(cases)-{"0022600003"})))
    pass_n=sum(x["status"]=="official_adjudication_complete" for x in items)
    return {"status":"single_fixture_gate_and_conditional_adjudication","checked_at_utc":now(),"affected_games":len(cases),"official_adjudicated_games":pass_n,"unresolved_games":len(cases)-pass_n,"attempted_games":len(items),"remaining_not_attempted":len(cases)-len(items),"pilot_passed":pilot["status"]=="official_adjudication_complete","items":items,"player_snapshot_disputes_adjudicated":pass_n==len(cases),"model_fields":[LOG[i] for i in MODEL_IDX],"plus_minus_used":False,"target_cutoff_history_complete":False,"current_inference_ready":False,"forecast_created":False,"training":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:300],"checked_at_utc":now(),"current_inference_ready":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
