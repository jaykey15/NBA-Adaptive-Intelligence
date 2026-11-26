"""Restore admitted current evidence as an in-memory overlay, without changing source assets.
Reuse 30 pinned dual-copy adjudications, specifically adjudicate the last game, then
reconcile all 261 games. This is a snapshot gate, not a live forecast or training grant.
"""
import io,json,copy
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,require,now
from historical_quality import canonical_digest
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from sdv_advanced_audit_v1868 import parse_rows
from sdv_venue_archive_v187 import game_rows,day_of
from v202p0_current_repair import corrected_rows
from historical_training import team
from player_admission_v1901 import parse
from player_quality_v190 import LOG,TEAM_FIELDS,reconcile
from official_final_box_v1869 import parse as team_parse
from v202p0_current_player_adjudication import disputed,MODEL_IDX,TEAM_IDX
from v202p0_current_player_adjudication_retry2 import parse_pdf,previous
from pace_efficiency import target
REPORT=PROJECT/"reports/quantitative/v202p0_current_overlay.json"
LAST="0022600102"

def restore(g,receipt,logs,boxes,bg,names,ln):
    gid=g["id"];diag=[];out={"game_id":gid,"status":"blocked","team_differences":[]}
    try:
        lines,sha,txt,_=parse_pdf({"source_url":receipt["source_url"]},g,diag)
        require(sha==receipt["pdf_sha256"],"primary official PDF digest changed")
        tr=team_parse(txt,g["day"],{g["home"],g["away"]})
        require(tr["team_order"]==[g["away"],g["home"]] and tr["overtime"]*5+48==g["duration_minutes"],"official fixture identity or duration")
        gg=copy.deepcopy(g);diff=[]
        for side in ("home","away"):
            t=g[side]
            for k,v in g[side+"_box"].items():
                off=tr["teams"][t][k]
                if v!=off:diff.append({"team":t,"field":k,"source":v,"official":off});gg[side+"_box"][k]=off
        out["team_differences"]=diff
        require(not diff or gid==LAST,"unapproved team difference outside last game")
        require(not any(z["field"]=="pts" for z in diff),"score discrepancy must be independently adjudicated, not automatically corrected")
        fix=[];seen=set();c=Counter();named={}
        for t,ls in lines.items():
            rr=bg[gid,t];js=Counter(previous.jersey(z[1]) for z in ls)
            require(len(ls)==sum(q["active"] for q in rr),"official active count")
            for line in ls:
                q,method=previous.resolve_named(line,rr,names,ln,logs,js)
                require(q is not None and q["key"] not in seen,"official identity")
                k=q["key"];seen.add(k);named[k]=line;c["named_rows"]+=1
                require(k in logs,"missing cross-source identity")
                x=logs[k];v=line[3]
                for i in MODEL_IDX:
                    if q["counts"][i]!=x["counts"][i]:
                        c["disputed_model_fields"]+=1
                        c["official_agrees_box" if v[i]==q["counts"][i] else "official_agrees_log" if v[i]==x["counts"][i] else "official_neither"]+=1
                if q["counts"][:-1]!=v[:-1] or abs(q["seconds"]-line[2])>1:
                    fix.append((t,line,q))
                if abs(q["seconds"]-x["seconds"])>60:c["minute_disputes"]+=1
        require(len(seen)==sum(q["active"] for t in (g["home"],g["away"]) for q in bg[gid,t]),"identity coverage")
        out["planned_player_overlays"]=len(fix);out["counts"]=dict(c)
        if receipt["status"]=="official_adjudication_complete":
            require(len(fix)==receipt["rows_requiring_evidenced_overlay"],"prior adjudicated row count changed")
            require(all(c[k]==v for k,v in receipt["counts"].items() if not k.startswith("official_seconds_")),"prior adjudication counts changed")
        second=receipt.get("second_source_url") or receipt["source_url"].replace(".pdf","_book.pdf")
        if fix or diff:
            other,sha2,txt2,_=parse_pdf({"source_url":second},g,diag)
            if receipt.get("second_pdf_sha256"):require(sha2==receipt["second_pdf_sha256"],"second official digest changed")
            tr2=team_parse(txt2,g["day"],{g["home"],g["away"]})
            require(all(tr[k]==tr2[k] for k in ("teams","team_order","overtime")),"two official copies disagree on team values")
            require(all(sum(z==line for z in other[t])==1 for t,line,q in fix),"two official copies disagree on corrected row")
            out["second_pdf_sha256"]=sha2
        adj={q["key"]:(line[2],tuple(line[3][:-1])+(q["counts"][-1],)) for t,line,q in fix}
        for side in ("home","away"):
            t=gg[side];rr=bg[gid,t];stats=[adj.get(q["key"],(q["seconds"],q["counts"])) for q in rr]
            require(all(sum(v[i] for _,v in stats)==gg[side+"_box"][f] for f,i in zip(TEAM_FIELDS,TEAM_IDX)),"corrected team sums")
            require(sum(v[11] for _,v in stats)<=gg[side+"_box"]["tov"],"corrected team turnover bound")
            require(abs(sum(m for m,_ in stats)-gg["duration_minutes"]*300)<=len(rr),"corrected team minute sum")
        target(gg)
        # Apply only after all evidence and arithmetic checks pass. Keep PM untouched.
        for k,(sec,counts) in adj.items():
            boxes[k]["seconds"]=sec;boxes[k]["counts"]=counts
        g.update(gg)
        out.update(status="applied_evidence_overlay",applied_player_overlays=len(adj),applied_team_fields=len(diff),primary_pdf_sha256=sha)
    except Exception as e:out.update(reason=str(e)[:250])
    out["pdf_diagnostics"]=diag
    return out

def run():
    import pyarrow.parquet as pq
    c=read(PROJECT/"config/v202p0_current_overlay.json")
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
    receipt=read(PROJECT/"reports/quantitative/v202p0_current_player_adjudication_retry2.json")
    require(receipt["official_adjudicated_games"]==30 and receipt["unresolved_games"]==1 and set(cases)=={x["game_id"] for x in receipt["items"]},"fixed affected set")
    byid={x["game_id"]:x for x in receipt["items"]}
    require(byid[LAST]["status"]=="unresolved","last-game precondition")
    raw_team_digest=canonical_digest(games);raw_player_digest=canonical_digest(sorted(boxes.values(),key=lambda x:x["key"]))
    # Last unresolved game first; replay 30 exact already verified evidence receipts,
    # not a new historical audit or re-selection of data sources.
    first=restore(idx[LAST],byid[LAST],logs,boxes,bg,nm["player_boxscores"],nm["player_game_logs"])
    def work(gid):return restore(idx[gid],byid[gid],logs,boxes,bg,nm["player_boxscores"],nm["player_game_logs"])
    with ThreadPoolExecutor(max_workers=2) as pool:others=list(pool.map(work,sorted(set(cases)-{LAST})))
    results=[first]+others
    old_applied=sum(x.get("applied_player_overlays",0) for x in others)
    ok=sum(x["status"]=="applied_evidence_overlay" for x in results)
    r=reconcile(idx,gr["player_game_logs"],bg)
    remaining=disputed(idx,logs,boxes,bg)
    # A corrected official count can differ from the secondary extract.
    # Every residual model discrepancy must belong to a successfully evidenced game;
    # the official exact seconds, not rounded log minutes, remain authoritative.
    verified={x["game_id"] for x in results if x["status"]=="applied_evidence_overlay"}
    unexplained=sorted(set(remaining)-verified)
    all_team_sums=not any(k.startswith("box_team_") or k in ("box_player_tov_gt_team","missing_team","active_player_id_set_diff") for k in r["mismatches"])
    valid=0;errors=[]
    for g in games:
        try:target(g);valid+=1
        except Exception as e:errors.append({"id":g["id"],"reason":str(e)})
    gate=ok==31 and old_applied==91 and not unexplained and all_team_sums and valid==261
    return {"status":"corrected_fixed_snapshot_ready" if gate else "fixed_snapshot_overlay_blocked","checked_at_utc":now(),"last_fixture":first,"prior_30_receipts_applied":sum(x["status"]=="applied_evidence_overlay" for x in others),"prior_player_overlays_applied":old_applied,"total_player_overlays_applied":sum(x.get("applied_player_overlays",0) for x in results),"total_team_fields_applied":sum(x.get("applied_team_fields",0) for x in results),"games":len(games),"valid_estimator_games":valid,"estimator_errors":errors,"player_rows":len(boxes),"active_player_rows":sum(x["active"] for x in boxes.values()),"post_overlay_reconciliation":r,"residual_disputed_games":len(remaining),"unexplained_model_disputed_games":unexplained,"all_corrected_box_team_sums_pass":all_team_sums,"raw_team_digest":raw_team_digest,"raw_player_digest":raw_player_digest,"corrected_team_digest":canonical_digest(games),"corrected_player_digest":canonical_digest(sorted(boxes.values(),key=lambda x:x["key"])),"all_31_applied":ok==31,"snapshot_statistical_gate":gate,"items":[{k:v for k,v in x.items() if k!="pdf_diagnostics"} for x in others],"full_target_cutoff_history_complete":False,"current_inference_ready":False,"forecast_created":False,"training":False,"production":False,"raw_rows_persisted":0}

if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:400],"checked_at_utc":now(),"current_inference_ready":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
