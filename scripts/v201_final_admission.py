"""One bounded final check of official full gamebooks, no model training."""
import io, json, re, hashlib
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from official_final_box_v1869 import dual,fitz_layout
import v201_event_quality_r2 as base

CLOCK=re.compile(r"^\s*(?:(\d{1,2})?):([0-5]\d)(?:\.(\d+))?(?:\s|$)")
REG=re.compile(r"\b([1-4])(?:st|nd|rd|th)\s+QUARTER\b",re.I)
OT=re.compile(r"\b(?:(\d+)(?:st|nd|rd|th)?\s+)?(?:OVERTIME|OT)\b",re.I)
START=re.compile(r"Start of Period\s*\(\s*(\d{1,2}:\d{2}(?::\d{2})?\s*[AP]M)\s*\)",re.I)
def page_events(text):
    if not re.search(r"OFFICIAL\s+PLAY.BY.PLAY",text,re.I):return None
    header="\n".join(text.splitlines()[:18])
    m=REG.search(header);o=OT.search(header)
    p=int(m[1]) if m else (4+int(o[1] or 1) if o else None)
    if not p:return None
    result=Counter();starts=set()
    for line in text.splitlines():
        cl=CLOCK.match(line)
        if not cl:continue
        sec=round(int(cl[1] or 0)*60+int(cl[2])+float("0."+(cl[3] or "0")),3)
        tail=line[cl.end():]
        t=START.search(tail)
        if t and p==1:starts.add(t[1].upper().replace(" ",""))
        # Explicit printed event words only; counts not a boundary oracle.
        for typ,pat in (("substitution",r"\bSUB\s*:"),("rebound",r"\bREBOUND\b"),("turnover",r"\bTURNOVER\s*#\s*\d+\b"),("free_throw",r"\bFree Throw\b")):
            n=len(re.findall(pat,tail,re.I))
            if n:result[(p,sec,typ)]+=n
    return p,result,starts

def extraction(pages):
    events=Counter();periods=set();starts=set();n=0
    for text in pages:
        q=page_events(text)
        if q:
            p,c,st=q;periods.add(p);events.update(c);starts.update(st);n+=1
    return events,periods,starts,n

def audit_book(a,g,old,candidate,limits):
    out={"id":g["id"],"url":a["url"],"status":"unresolved"}
    try:
        from pypdf import PdfReader
        import fitz
        raw=get(a["url"],limits["max_bytes_each"])
        require(raw.startswith(b"%PDF"),"not PDF")
        out.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        ref,page=dual(raw,g["day"],{g["home"],g["away"]})
        require(ref["overtime"]*300+2880==old["reference"]["official_duration_seconds"],"book overtime mismatch")
        require(ref["team_order"]==[g["away"],g["home"]],"book side mismatch")
        pdf=PdfReader(io.BytesIO(raw))
        require(1<len(pdf.pages)<=limits["max_pages_each"],"not full bounded gamebook")
        with fitz.open(stream=raw,filetype="pdf") as doc:
            x=extraction(p.extract_text(extraction_mode="layout") or "" for p in pdf.pages)
            y=extraction(fitz_layout(p) for p in doc)
        periods=set(range(1,5+ref["overtime"]))
        complete=x[1]==y[1]==periods
        c=Counter((base.intv(r["period"]),round(float(r["seconds_remaining"]),3),r["event_type"]) for r in candidate)
        out.update(status="compared",pages=len(pdf.pages),pbp_pages=[x[3],y[3]],periods_dual_complete=complete,periods_pypdf=sorted(x[1]),periods_pymupdf=sorted(y[1]),candidate_rows=len(candidate),first_period_start_clock_printed=sorted(x[2]&y[2]),actual_tip_utc_verified=False,independent_actual_boundary_truth=False)
        details={}
        for typ in ("substitution","rebound","turnover","free_throw"):
            xx=Counter({k:v for k,v in x[0].items() if k[-1]==typ})
            yy=Counter({k:v for k,v in y[0].items() if k[-1]==typ})
            cc=Counter({k:v for k,v in c.items() if k[-1]==typ})
            agree=complete and bool(xx) and xx==yy
            details[typ]={"pdf_counts":[sum(xx.values()),sum(yy.values())],"dual_extractors_agree":agree,"candidate_count":sum(cc.values()),"exact_clock_multiset_match":agree and xx==cc,"matched_clock_events":sum((xx&cc).values()) if agree else None,"official_only":sum((xx-cc).values()) if agree else None,"candidate_only":sum((cc-xx).values()) if agree else None}
            if typ=="substitution" and agree:
                details[typ]["official_same_clock_multi_sub_clusters"]=sum(v>1 for v in xx.values())
                details[typ]["official_max_same_clock_sub_count"]=max(xx.values(),default=0)
        out["events"]=details
        out["interpretation"]="Official publication format comparison, same NBA observation; not exact actor identity or derived possession boundaries."
        return out
    except Exception as e:out["reason"]=str(e)[:220];return out

def run():
    cfg=read(PROJECT/"config/v201_final_admission.json")
    require(all(blob_sha(PROJECT/p)==sha for p,sha in cfg["pins"].items()),"final evidence pin changed")
    require(cfg["no_training"] and cfg["no_production"] and cfg["no_market"] and cfg["raw_rows_persisted"]==0,"isolation")
    old=read(PROJECT/"reports/quantitative/v201_event_quality_r3.json")
    r2=read(PROJECT/"reports/quantitative/v201_event_quality_r2.json")
    inj=read(PROJECT/"reports/quantitative/v201_injury_and_metadata.json")["injury"]
    plan=read(PROJECT/"config/v201_data_admission.json")
    require(all(blob_sha(PROJECT/p["path"])==p["expected"] for p in plan["baseline_pins"]),"baseline changed")
    games={g["id"]:g for g in plan["reference_cohort"]["sample"]}
    oldg={g["id"]:g for g in old["games"]}
    refs={r["id"]:r for r in read(PROJECT/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")["reference_receipts"]}
    bounds=cfg["official_gamebooks"];assets=bounds["assets"]
    require(len(games)==len(assets)==len({a["id"] for a in assets})==bounds["max_files"]==60,"fixed cohort")
    require(all(a["url"]==refs[a["id"]]["source_url"].replace(".pdf","_book.pdf") for a in assets),"book URL outside exact scope")
    scope=read(PROJECT/"config/v201_event_asset_scope.json");lim=scope["limits"]
    require(not any(lim[k] for k in ("raw_rows_persisted","production_active","recurring_refresh","market_linkage","wagering_use","training")),"source scope")
    base.FIELDS["pbp"]=base.PBP
    candidate={};receipts=[]
    for a in scope["assets"]:
        if a["kind"]!="pbp":continue
        ids={gid for gid,g in games.items() if int(gid[3:5])+2001==a["season_end"]}
        try:r,rec=base.acquire(a,ids,lim);candidate.update(r)
        except Exception as e:rec={"season_end":a["season_end"],"status":"unavailable","reason":str(e)[:200]}
        receipts.append(rec)
    with ThreadPoolExecutor(max_workers=2) as pool:
        books=list(pool.map(lambda a:audit_book(a,games[a["id"]],oldg[a["id"]],candidate.get(a["id"],[]),bounds),assets))
    require(len(books)==60,"book denominator")
    sub=sum(x.get("events",{}).get("substitution",{}).get("exact_clock_multiset_match") is True for x in books)
    sub_agree=sum(x.get("events",{}).get("substitution",{}).get("dual_extractors_agree") is True for x in books)
    complete=sum(x.get("periods_dual_complete") is True for x in books)
    rotation=[x["raw_rotation"] for x in r2["games"]]
    stats=[x["stat_definitions"] for x in r2["games"]]
    exact_personal_reb=sum(x.get("all_personal_rebounds_exact") is True for x in stats)
    q=old["counts"]
    grades=[
      {"module":"previously_admitted_team_player_basic_stats","grade":"existing","scope":"Original exact authorized fields/sources only. No expansion."},
      {"module":"historical_event_keys_order_final_period_scores","grade":"sample_verified" if all(q[k]==60 for k in ("pbp_clock_keys","pbp_final_score","pbp_period_score")) else "restricted","scope":"60-game field diagnostics only; no training"},
      {"module":"personal_rebound_aggregates","grade":"sample_verified" if exact_personal_reb==60 else "restricted","scope":"60-game personal aggregate only; not possession rebound labels"},
      {"module":"raw_rotation_and_oncourt_snapshots","grade":"restricted","scope":"48/60 all named seconds <=1 vs official PDF; 18 exceptions retained. Archive agreement is not independent clock truth."},
      {"module":"possession_boundaries_lineup_ppp","grade":"restricted","scope":"Structural and aggregate checks only; no independent exact possession boundary truth"},
      {"module":"historical_injury_content","grade":"restricted","scope":"Historical descriptive only; 120/120 printed-cutoff matched, 59/60 both teams submitted; identity and publication gaps"},
      {"module":"strict_point_in_time_injury","grade":"blocked","scope":"Actual publication/acquisition time and actual tip UTC not proven"}]
    return {"version":"2.0.1-Final","status":"bounded_diagnostic_stage_closed_partial_grades","checked_at_utc":now(),"sample_games":60,"book_receipts":books,"pbp_asset_receipts":receipts,"book_counts":{"full_books_compared":sum(x["status"]=="compared" for x in books),"complete_periods_dual":complete,"sub_clock_dual_agree":sub_agree,"sub_clock_exact_match":sub,"first_period_start_printed":sum(bool(x.get("first_period_start_clock_printed")) for x in books)},"grades":grades,"retained_r2_rotation_all_named_1s_games":sum(x.get("all_named_within_1s") is True for x in rotation),"retained_injury_gate":{"actual_publication_time_verified":inj["actual_publication_time_verified"],"actual_tip_verified":inj["actual_tip_verified"],"true_prospective_admission":False},"full_independent_boundary_verified":False,"independent_complexity_gate_passed":False,"full_admission_passed":False,"no_additional_historical_quality_round_without_new_evidence":True,"new_feature_training_authorized":False,"existing_training_scope_unchanged":True,"production_active":False,"training":False,"raw_rows_persisted":0}
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v201_final_admission.json"
    require(not p.exists(),"immutable receipt exists")
    try:r=run()
    except Exception as e:r={"version":"2.0.1-Final","status":"blocked","reason":str(e)[:240],"full_admission_passed":False,"training":False,"production_active":False,"checked_at_utc":now()}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
