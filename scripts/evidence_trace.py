"""Frozen evidence-to-decision trace. Verifies links and arithmetic, not causal claims."""
import math
from records import require
from research_brief import ptr

def media_items(d):
    return {x["id"]:x for t in d.get("media_intelligence",{}).get("teams",[]) for x in t["items"]}

def validate_prediction(d):
    trace=d.get("evidence_trace")
    if trace is None:return
    refs={x["source_id"]:x for x in d["source_references"]}
    modules={x["module"]:x["values"] for x in d["data_utilization"]["modules"]}
    media=media_items(d); seen=set(); covered=set(); news=set(); sources=set(); deltas=[]
    for x in trace["items"]:
        require(x["id"] not in seen,"Duplicate evidence ID");seen.add(x["id"])
        m=set(x["modules"]); paths=set(x["anchor_paths"]); mids=set(x["media_item_ids"]); ids=set(x["source_ids"])
        require(m<=modules.keys() and mids<=media.keys() and ids<=refs.keys(),"Unknown trace reference")
        allowed={k for n in m for k in modules[n]}
        require(paths<=allowed,"Trace anchor not in audited module")
        for n in m:
            if modules[n]:require(paths & modules[n].keys(),"Available module needs actual anchor")
        if paths:require("PACKET" in ids,"Packet anchors need PACKET source")
        for mid in mids:
            require(set(media[mid]["source_ids"])<=ids,"Trace missing media source")
        if any(media[mid]["application"]=="context_only" for mid in mids):
            require("margin_delta" not in x,"Context-only media cannot justify quantified adjustment")
        if "margin_delta" in x:
            require(x["target"]=="margin" and x["impact"] in ("supports_home","supports_away"),"Adjustment needs signed margin target")
            delta=x["margin_delta"]
            require((delta>0 and x["impact"]=="supports_home") or (delta<0 and x["impact"]=="supports_away"),"Margin direction mismatch")
            require(bool(paths or ids-{"PACKET","BRIEF"}),"Adjustment needs specific evidence")
            deltas.append(delta)
        covered|=m;news|=mids;sources|=ids
    require(covered==modules.keys(),"Trace must account for all audited modules, including gaps")
    require(news==media.keys(),"Trace must account for every media finding")
    require(sources==refs.keys(),"Trace must account for every source, including unused context")
    a=trace["margin_accounting"]
    require(set(a["baseline_source_ids"])<=refs.keys(),"Unknown baseline source")
    if d["projected_margin"] is None:
        require(a["mode"]=="unavailable" and not deltas and "baseline_margin" not in a and "final_margin" not in a,"No invented margin accounting")
    else:
        require(a["mode"]=="quantified" and "baseline_margin" in a and "final_margin" in a and a["baseline_source_ids"],"Known margin needs baseline accounting")
        require(math.isclose(a["baseline_margin"]+sum(deltas),a["final_margin"],abs_tol=1e-6) and math.isclose(a["final_margin"],d["projected_margin"],abs_tol=1e-6),"Margin accounting does not reconcile")
def numeric_outcome(test,result):
    try:v=ptr(result,test["result_path"])
    except (KeyError,IndexError,ValueError,TypeError):v=None
    if isinstance(v,bool) or not isinstance(v,(int,float)):return {"status":"unavailable"}
    met=v>=test["threshold"] if test["operator"]=="ge" else v<=test["threshold"]
    return {"status":"met" if met else "not_met","actual":v}

def validate_review(d,p,result):
    if "evidence_review" not in d:return
    original={x["id"]:x for x in p.get("evidence_trace",{}).get("items",[])}
    rows=d["evidence_review"]["checks"];refs={x["source_id"]:x for x in d["source_references"]}; media=media_items(d)
    require(len(rows)==len(original) and {x["item_id"] for x in rows}==original.keys(),"Review every frozen evidence item exactly once")
    for x in rows:
        require(set(x["source_ids"])<=refs.keys() and set(x["media_item_ids"])<=media.keys(),"Unknown review evidence reference")
        for mid in x["media_item_ids"]:
            require(set(media[mid]["source_ids"])<=set(x["source_ids"]),"Missing postgame media source")
        for path in x["actual_result_paths"]:
            try:v=ptr(result,path)
            except (KeyError,IndexError,TypeError,ValueError):raise ValueError("Invalid result pointer: "+path)
            require(v is not None and not isinstance(v,(dict,list)),"Actual result pointer must be known scalar")
        if x["verdict"] in ("supported","mixed","missed"):
            require(x["source_ids"] and (x["actual_result_paths"] or x["media_item_ids"] or any("evidence_review" in refs[i].get("covers",[]) for i in x["source_ids"])),"Review verdict needs linked actual data, media or explicitly mapped external evidence")
        test=original[x["item_id"]].get("numeric_test")
        if test:
            outcome=numeric_outcome(test,result)
            require(x.get("numeric_result")==outcome,"Numeric outcome does not match admitted result")
            if outcome["status"]!="unavailable":
                require(test["result_path"] in x["actual_result_paths"],"Numeric result missing pointer")
            # Hypothesis/causality remains a separate reviewer judgment.
        else:require("numeric_result" not in x,"Cannot invent a prefrozen numeric test")

def gate(ledger,kind,d):
    if not (ledger.root/"config/evidence_trace.json").exists():return
    if kind=="prediction":
        require("evidence_trace" in d,"New prediction requires evidence-to-decision trace")
    elif kind=="review":
        pair=ledger.rows["prediction"].get(d["prediction_id"])
        if pair and "evidence_trace" in pair[0]:require("evidence_review" in d,"Review requires frozen evidence checks")

def prediction_lines(d):
    t=d["evidence_trace"];a=t["margin_accounting"]
    lines=["## 14. 证据—判断追踪","分差账本（主队减客队）："+a["mode"]+"；基础方法："+a["baseline_method"]+"；"+a["explanation"]]
    if a["mode"]=="quantified":lines.append("基础分差 "+str(a["baseline_margin"])+" → 最终 "+str(a["final_margin"]))
    for x in t["items"]:
        lines.append(x["id"]+"｜"+x["finding"]+"；依据："+",".join(x["source_ids"])+"；数据库字段："+",".join(x["anchor_paths"])+"；采访："+",".join(x["media_item_ids"])+"；解释："+x["interpretation"]+"；影响："+x["target"]+"/"+x["impact"]+("；分差调整："+str(x["margin_delta"]) if "margin_delta" in x else "")+"；限制："+x["limitation"]+"；赛后检验："+x["verification"]+("；数值检验："+str(x["numeric_test"]) if "numeric_test" in x else ""))
    return lines
def review_lines(d):
    t=d["evidence_review"];lines=["## 证据逐项验收",t["summary"]]
    for x in t["checks"]:
        lines.append(x["item_id"]+"｜"+x["verdict"]+"｜"+x["finding"]+"；实际字段："+",".join(x["actual_result_paths"])+"；来源："+",".join(x["source_ids"])+"；经验："+x["lesson"]+("；数值结果："+str(x["numeric_result"]) if "numeric_result" in x else ""))
    return lines
def report(ledger):
    from collections import Counter
    rows=[]
    for pid,(p,stamp) in sorted(ledger.rows["prediction"].items()):
        t=p.get("evidence_trace");review=ledger.rows["review"].get(pid)
        checks=(review[0].get("evidence_review",{}).get("checks",[]) if review else [])
        rows.append({"prediction_id":pid,"game_id":p["game_id"],"frozen_at_utc":stamp,"trace_present":t is not None,
                     "evidence_items":len(t["items"]) if t else 0,"review_present":bool(review),"reviewed_items":len(checks),
                     "verdict_counts":dict(Counter(x["verdict"] for x in checks)),"prediction_path":"predictions/"+pid+"/report.md",
                     "review_path":"reviews/"+pid+"/report.md" if review else None})
    return {"prediction_versions":len(rows),"traced_versions":sum(x["trace_present"] for x in rows),"reviewed_traced_versions":sum(x["trace_present"] and x["review_present"] and x["reviewed_items"]==x["evidence_items"] for x in rows),"versions":rows,"note":"Version-level coverage; not independent games or proof of causal contribution. Legacy records remain unchanged."}
