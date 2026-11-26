"""Explain exact frozen Unlinked semantics, without changing any feature or model.
Also check only the two missing prior ET dates on the reconciled dated schedule.
"""
import json,re
from collections import defaultdict,Counter
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha
from v202p0_current_rolling_state import restore_current_snapshot,current_reports
from player_availability_v1921_retry2 import norm
from player_impact_v1901 import actual_minutes
from player_participation_v1922 import team_report,report_features
from dayfeed import daily,ESPN
from v202b1_capture_pilot import fetch
REPORT=PROJECT/"reports/quantitative/v202p0_identity_and_gap.json"

def identity(games,bg,ln,idx,sel,ver):
    by=defaultdict(list);hist=defaultdict(list);latest={};prior=defaultdict(lambda:defaultdict(set));seen_global=defaultdict(set)
    for g in games:by[g["day"]].append(g)
    out=defaultdict(Counter);st=defaultdict(Counter);by_team=defaultdict(Counter)
    for day,gs in sorted(by.items()):
        pending=[]
        for g in gs:
            gid=g["id"];y=g["season"]
            for t in (g["home"],g["away"]):
                q=bg[gid,t];actual={p:m for p,m in actual_minutes(q,g["duration_minutes"]).items() if m>0}
                h=hist[t][-10:]
                pool=sorted({p for a in h for p in a if latest.get(p)==t}) if len(h)>=5 else []
                if len(pool)>=5:
                    for lead in (120,30):
                        times=sel[gid,lead,0]
                        for slot,ts in zip(("current","previous"),times):
                            z=out[f"T{lead}_{slot}"];z["eligible_team_games"]+=1;z["candidate_records"]+=len(pool)
                            rows=ver.get((gid,ts),{}).get(t) if ts is not None else None
                            linked,default,unlinked=team_report(rows,prior[t])
                            for p in pool:st[str(lead)][slot+"_"+linked.get(p,default)]+=1
                            if default=="Unlinked":
                                z["team_reports_with_unlinked_rows"]+=1
                                affected=sum(p not in linked for p in pool)
                                z["unlinked_candidate_records"]+=affected;by_team[t][f"T{lead}_{slot}_unlinked_candidates"]+=affected
                                bad_ids=set()
                                unknown_id=0
                                for n,(s,p) in rows.items():
                                    ids=prior[t].get(n,set())
                                    if len(ids)==1 and (p is None or p==next(iter(ids))):continue
                                    z["actually_unlinked_report_rows"]+=1
                                    if not ids:
                                        if p is not None and p in {v for vv in prior[t].values() for v in vv}:z["reason_prior_same_team_id_name_diff"]+=1
                                        elif p is not None and p in seen_global:z["reason_prior_other_team_id"]+=1
                                        elif p is None:z["reason_no_prior_name_missing_archive_id"]+=1
                                        else:z["reason_no_prior_seen_id"]+=1
                                    elif len(ids)>1:z["reason_ambiguous_prior_name"]+=1
                                    else:z["reason_archive_id_conflict"]+=1
                                    if p is not None:bad_ids.add(p)
                                    else:unknown_id+=1
                                z["unlinked_candidates_matching_unlinked_archive_id"]+=sum(p not in linked and p in bad_ids for p in pool)
                                z["unlinked_candidates_without_direct_archive_id_match"]+=sum(p not in linked and p not in bad_ids for p in pool)
                                z["unlinked_report_rows_missing_archive_id"]+=unknown_id
                            if rows is None:z["missing_team_report"]+=1
                            elif default!="NotSubmitted":
                                z["report_rows"]+=len(rows);z["linked_report_rows"]+=len(linked)
                pending.append((t,actual,q))
        for t,actual,q in pending:
            hist[t].append(actual)
            for p in actual:latest[p]=t
            for row in q:
                k=row["key"]
                if k in ln:
                    prior[t][norm(ln[k]["name"])].add(k[2]);seen_global[k[2]].add(t)
    expected=read(PROJECT/"reports/quantitative/v202p0_current_rolling_state.json")["current_candidate_state_counts"]
    require({k:dict(v) for k,v in st.items()}==expected,"frozen candidate counts mismatch")
    return {"candidate_counts_reproduced":True,"by_cutoff_and_version":{k:dict(v) for k,v in out.items()},"team_counts":{k:dict(v) for k,v in by_team.items()},"note":"Unlinked is team-level fallback for any unlinked report row; archive ID overlap is diagnostic, not trusted identity truth. No state changed."}

def gap(games):
    existing={g["id"] for g in games};out=[];all_missing=[]
    for day in ("2026-11-25","2026-11-26"):
        sources=[]
        class Feed:
            def get(self,url,ttl=0):
                require(url in ("https://www.nba.com/games?date="+day,ESPN+day.replace("-","")),"scope")
                raw,rec=fetch(url,4000000,{"www.nba.com","nba.com","site.api.espn.com"});sources.append(rec)
                if url.startswith("https://www.nba.com/"):
                    m=re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S);require(m,"structured page missing");raw=m[1]
                return {**rec,"payload":json.loads(raw)}
        d={"day_et":day,"sources":sources}
        try:
            rr=daily(Feed(),day,"America/New_York")["payload"]["gameDates"][0]["games"]
            ids=[g["gameId"] for g in rr if g["gameId"].startswith("00226")]
            require(len(ids)==len(set(ids)),"duplicate ids")
            final=[g["gameId"] for g in rr if g["gameId"].startswith("00226") and g["gameStatus"]==3]
            missing=sorted(set(final)-existing);all_missing.extend(missing)
            d.update(status="reconciled",scheduled_regular_games=len(ids),final_games=len(final),missing_final_ids=missing,nonfinal_games=len(ids)-len(final))
        except Exception as e:d.update(status="unverified",reason=str(e)[:200])
        out.append(d)
    return {"days":out,"missing_final_game_ids":sorted(set(all_missing)),"target_prior_history_complete":False,"reason":"Prior calendar days have not all elapsed and current snapshot ends Nov 24 ET; only gap identification, no source authorization or fabricated stats."}

def run():
    c=read(PROJECT/"config/v202p0_identity_and_gap.json")
    require(all(blob_sha(PROJECT/k)==v for k,v in c["pins"].items()),"pin changed")
    games,bg,ln,schedule,_=restore_current_snapshot()
    idx,sel,ver,avail=current_reports(games,schedule,c["injury_asset"])
    return {"status":"identity_and_gap_diagnostic_complete","checked_at_utc":now(),"identity":identity(games,bg,ln,idx,sel,ver),"data_gap":gap(games),"model_changed":False,"raw_rows_persisted":0,"forecast_created":False,"current_inference_ready":False}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:400],"checked_at_utc":now(),"current_inference_ready":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
