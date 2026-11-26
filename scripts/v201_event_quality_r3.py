"""V2.0.1-R1 fixed-sample structure repair; original audit preserved.
The checks do not establish independent event-boundary truth or promote a model.
Only per-game counts, pass/fail and source receipts are persisted.
"""
import io, json, re, hashlib, math, copy
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT, read, require, now
from v201_injury_and_metadata import blob_sha, fixtures
from player_availability_v1921_retry2 import get
from official_final_box_v1869 import dual, fitz_layout, NICKS, get_pdf
from player_quality_v190 import load_asset
from player_admission_v1901 import parse, named_lines
from player_final_admit_v1901_retry2 import resolve_named, jersey

PBP=["location","description","sub_type","shot_value","shot_result","game_id","period","action_number","action_id","order_index","seconds_remaining","team_id","person_id","event_type","score_home","score_away","is_substitution"]
POS=["game_id","period","possession_number","offense_team_id","defense_team_id","start_order_index","end_order_index","start_seconds_remaining","end_seconds_remaining","points","count_as_possession","fg2a","fg2m","fg3a","fg3m","fta","ftm","oreb","dreb","tov"]
LUP=["game_id","period","action_number"]+[f"{side}_player_{i}" for side in ("home","away") for i in range(1,6)]
FIELDS={"pbp":PBP,"possession":POS,"lineup":LUP}
def intv(x):
    require(x is not None and not isinstance(x,bool) and float(x).is_integer(),"invalid integer")
    return int(x)
def action_key(r):return intv(r["period"]),intv(r["action_number"])
def event_key(r):return intv(r["order_index"])
def order_profile(rows):
    ordered=sorted(rows,key=event_key)
    keys=[event_key(r) for r in ordered]
    groups=defaultdict(list)
    for r in ordered:groups[action_key(r)].append(r)
    collision=[g for g in groups.values() if len(g)>1]
    ids=[r["action_id"] for r in ordered if r["action_id"] is not None]
    full=Counter(tuple(r[k] for k in PBP if k!="order_index") for r in ordered)
    sort_keys=[(intv(r["period"]),-float(r["seconds_remaining"]),intv(r["action_number"])) for r in ordered]
    return {"rows":len(rows),"order_index_unique":len(set(keys))==len(keys),"order_index_contiguous_zero_based":keys==list(range(len(rows))),"source_rows_already_ordered":[event_key(r) for r in rows]==keys,"producer_sort_order_matches":sort_keys==sorted(sort_keys),"repeated_period_action_groups":len(collision),"rows_in_repeated_groups":sum(map(len,collision)),"extra_rows_under_old_key":sum(len(g)-1 for g in collision),"repeated_groups_distinct_clocks":sum(len({r["seconds_remaining"] for r in g})>1 for g in collision),"repeated_groups_distinct_event_types":sum(len({r["event_type"] for r in g})>1 for g in collision),"repeated_groups_distinct_action_ids":sum(len({r["action_id"] for r in g})>1 for g in collision),"action_id_missing":len(rows)-len(ids),"action_id_duplicate_excess":len(ids)-len(set(ids)),"projected_identical_rows_excess":sum(n-1 for n in full.values() if n>1),"all_rows_preserved":True}
def align_lineups(rows,ordered):
    require(len(rows)==len(ordered)>0,"lineup vs PBP row count differs")
    require(all(a["game_id"]==b["game_id"] for a,b in zip(rows,ordered)),"lineup game mismatch")
    require([action_key(r) for r in rows]==[action_key(r) for r in ordered],"lineup ordered action sequence differs; no positional binding")
    snapshots=defaultdict(set)
    counts=Counter()
    for r in rows:
        k=action_key(r);counts[k]+=1
        snapshots[k].add(tuple(r[f"{side}_player_{i}"] for side in ("home","away") for i in range(1,6)))
    mp={event_key(p):r for p,r in zip(ordered,rows)}
    require(len(mp)==len(rows),"lineup assigned order key duplicate")
    return mp,{"alignment_method":"publisher_same_game_row_order_full_action_sequence_match","alignment_rows":len(mp),"repeated_action_groups":sum(n>1 for n in counts.values()),"repeated_action_groups_different_snapshots":sum(counts[k]>1 and len(v)>1 for k,v in snapshots.items()),"independent_row_identity_verified":False}

def length(p):return 720 if p<=4 else 300

def acquire(a,ids,lim):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    raw=get(a["url"],a["bytes"],sha=a["sha256"])
    f=pq.ParquetFile(io.BytesIO(raw));require(0<f.metadata.num_rows<=lim["max_rows_per_asset"],"row cap")
    cols=FIELDS[a["kind"]]
    require(set(cols)<=set(f.schema_arrow.names),"required columns missing: "+str(sorted(set(cols)-set(f.schema_arrow.names))))
    if "lineup_source" in f.schema_arrow.names:cols=cols+["lineup_source"]
    typ=f.schema_arrow.field("game_id").type
    require(pa.types.is_string(typ) or pa.types.is_large_string(typ),"game_id not documented string")
    values=pa.array(sorted(ids),type=typ)
    groups=defaultdict(list)
    for batch in f.iter_batches(columns=cols,batch_size=20000):
        subset=batch.filter(pc.is_in(batch.column(batch.schema.get_field_index("game_id")),value_set=values))
        for r in subset.to_pylist():groups[r["game_id"]].append(r)
    return groups,{"kind":a["kind"],"season_end":a["season_end"],"asset_id":a["id"],"bytes":len(raw),"sha256":a["sha256"],"source_rows":f.metadata.num_rows,"sample_rows":sum(map(len,groups.values())),"sample_games":len(groups),"schema":str(f.schema_arrow),"status":"hash_and_schema_verified"}

def reference_periods(txt,ref):
    rows=list(re.finditer(r"(?m)^\s*(\d{3}):00[ \t]+((?:-?\d+[ \t]+){15}-?\d+)[ \t]*$",txt))
    require(len(rows)==2,"missing team total anchors")
    tail=txt[rows[-1].end():];result={}
    for t,b in ref["teams"].items():
        nick=re.escape(NICKS[t]) if t!="POR" else r"(?:Trail\s+)?Blazers"
        hits=re.findall(r"(?im)^\s*"+nick+r"[ \t]+((?:\d+[ \t]+){4,10}\d+)(?:[ \t]*$|[ \t]+(?=[A-Za-z]))",tail)
        require(len(hits)==1,"ambiguous period score row")
        nums=list(map(int,hits[0].split()))
        require(len(nums)==5+ref["overtime"] and sum(nums[:-1])==nums[-1]==b["pts"],"period sums")
        result[t]=nums[:-1]
    return result

def ref_one(r,g,groups,names,lognames,logs):
    out={"id":g["id"],"source_url":r["source_url"],"reference_status":"unavailable"}
    try:
        from pypdf import PdfReader
        import fitz
        raw=get_pdf(r["source_url"]);sha=hashlib.sha256(raw).hexdigest()
        require(sha==r["pdf_sha256"],"official reference hash changed")
        ref,page=dual(raw,g["day"],{g["home"],g["away"]})
        require(ref["team_order"]==[g["away"],g["home"]],"official side mismatch")
        require(ref["overtime"]==r["overtime_periods"],"official overtime changed")
        a=PdfReader(io.BytesIO(raw)).pages[page-1].extract_text(extraction_mode="layout")
        with fitz.open(stream=raw,filetype="pdf") as d:b=fitz_layout(d[page-1])
        out.update(reference_status="verified",pdf_sha256=sha,reference_page=page,official_duration_seconds=(48+5*ref["overtime"])*60)
        try:out["official_gamebook_scan"]=official_book_scan(raw,page)
        except Exception as e:out["official_gamebook_scan"]={"reason":str(e)[:180]}
        periods=[]
        for txt in (a,b):
            try:periods.append(reference_periods(txt,ref))
            except Exception:pass
        if periods and all(x==periods[0] for x in periods):ref["period_points"]=periods[0]
        # Use independently parsed official named box rows to map player IDs.
        player_ref={}
        try:
            x,y=[named_lines(z,g["day"],{g["home"],g["away"]}) for z in (a,b)]
            require({t:Counter(v) for t,v in x.items()}=={t:Counter(v) for t,v in y.items()},"named extractors disagree")
            for t,ls in x.items():
                cand=groups[g["id"],t];j=Counter(jersey(z[1]) for z in ls)
                for line in ls:
                    q,method=resolve_named(line,cand,names,lognames,logs,j)
                    require(q is not None and q["counts"][:-1]==line[3][:-1],"unresolved independent player identity")
                    k=q["key"];require(k[2] not in player_ref,"duplicate player identity")
                    player_ref[k[2]]={"team":t,"seconds":line[2],"points":line[3][-2],"orb":line[3][6],"drb":line[3][7],"tov":line[3][11]}
            require(len(player_ref)==sum(map(len,x.values())),"incomplete identity map")
            ref["players"]=player_ref
            out["named_reference_players"]=len(player_ref)
        except Exception as e:out["named_reference_reason"]=str(e)[:180]
        return ref,out
    except Exception as e:out["reason"]=str(e)[:180];return None,out

def scorecell(v,old):
    if v is None or str(v).strip()=="":return old
    z=intv(v);require(z>=0,"negative scoreboard");return z

def pbp_check(rows,g,ref):
    require(rows,"no PBP rows")
    ordered=sorted(rows,key=lambda r:intv(r["order_index"]))
    profile=order_profile(rows)
    require(profile["order_index_unique"],"duplicate order index")
    require(profile["order_index_contiguous_zero_based"],"order index gap or nonzero origin")
    require(profile["producer_sort_order_matches"],"producer sort order mismatch")
    require(all(r["game_id"]==g["id"] for r in ordered),"PBP game id mismatch")
    ids={int(k):v for k,v in g["teams"].items()};byperiod=defaultdict(list);scores={g["home"]:0,g["away"]:0}
    end_scores={};errors=Counter();subs=Counter();actor_pts=Counter();unassigned=0;last_period=0;last_clock=0.0
    for r in ordered:
        p=intv(r["period"]);c=float(r["seconds_remaining"])
        require(p>=1 and math.isfinite(c) and 0<=c<=length(p),"invalid period clock")
        require(p>=last_period and (p!=last_period or c<=last_clock+1e-7),"clock goes backwards")
        last_period,last_clock=p,c;byperiod[p].append(r)
        if r["team_id"] not in (None,0) and intv(r["team_id"]) not in ids:errors["unknown_team_id"]+=1
        if r["is_substitution"] is True:subs[p,c]+=1
        new={g["home"]:scorecell(r["score_home"],scores[g["home"]]),g["away"]:scorecell(r["score_away"],scores[g["away"]])}
        diff={t:new[t]-scores[t] for t in new};changes=[t for t,z in diff.items() if z!=0]
        if any(z<0 for z in diff.values()):errors["score_correction"]+=1
        if len(changes)==1 and diff[changes[0]]>0 and diff[changes[0]]<=4 and r["team_id"] in ids and ids[r["team_id"]]==changes[0] and r["person_id"] not in (None,0) and str(r["event_type"]) in ("made_shot","free_throw"):
            actor_pts[intv(r["person_id"])]+=diff[changes[0]]
        elif changes:unassigned+=1
        scores=new;end_scores[p]=dict(scores)
    maxp=4+ref["overtime"]
    final_ok=all(scores[t]==b["pts"] for t,b in ref["teams"].items())
    period_coverage=sorted(byperiod)==list(range(1,maxp+1))
    period_score_match=None
    if ref.get("period_points") and period_coverage:
        period_score_match=all(end_scores[p][t]==sum(vals[:p]) for t,vals in ref["period_points"].items() for p in range(1,maxp+1))
    player_points_match=None
    if ref.get("players") and unassigned==0:
        player_points_match=all(actor_pts[k]==q["points"] for k,q in ref["players"].items()) and not (set(actor_pts)-set(ref["players"]))
    o={"rows":len(rows),"clock_and_key_check":True,"order_profile":profile,"period_coverage":period_coverage,"final_score_match":final_ok,"period_score_match":period_score_match,"player_points_match":player_points_match,"unassigned_score_change_events":unassigned,"score_or_identity_flags":dict(errors),"substitution_events_candidate":sum(subs.values()),"same_clock_multi_sub_clusters_candidate":sum(v>1 for v in subs.values())}
    return ordered,o

def possession_check(rows,ordered,g,ref):
    require(rows,"no possession rows")
    byorder={intv(r["order_index"]):r for r in ordered}
    ids=g["teams"];nums=set();intervals=[];tot=defaultdict(Counter);flags=Counter();source_labels=Counter()
    for r in rows:
        n=intv(r["possession_number"]);require(n not in nums,"duplicate possession number");nums.add(n)
        a,b=intv(r["start_order_index"]),intv(r["end_order_index"])
        require(a<=b and a in byorder and b in byorder,"invalid event boundary")
        p=intv(r["period"]);x,y=byorder[a],byorder[b]
        require(x["period"]==y["period"]==p,"possession spans periods")
        require(abs(float(r["start_seconds_remaining"])-float(x["seconds_remaining"]))<=1e-6 and abs(float(r["end_seconds_remaining"])-float(y["seconds_remaining"]))<=1e-6,"possession clock mismatch")
        off,defn=intv(r["offense_team_id"]),intv(r["defense_team_id"])
        require(off in ids and defn in ids and off!=defn,"invalid offense/defense team")
        require(type(r["count_as_possession"]) is bool,"count flag missing")
        intervals.append((a,b,n));z=tot[ids[off]];z["counted"]+=int(r["count_as_possession"]);z["uncounted"]+=int(not r["count_as_possession"])
        points=intv(r["points"]);z["pts"]+=points
        if points<0:flags["negative_points"]+=1
        for k in ("fg2a","fg2m","fg3a","fg3m","fta","ftm","oreb","dreb","tov"):
            v=intv(r[k]);require(v>=0,"negative event count")
            tot[ids[defn] if k=="dreb" else ids[off]][k]+=v
        if points!=2*intv(r["fg2m"])+3*intv(r["fg3m"])+intv(r["ftm"]):flags["points_not_shot_identity"]+=1
        if r.get("lineup_source"):source_labels[str(r["lineup_source"])]+=1
    s=sorted(intervals);require(all(a[1]<b[0] for a,b in zip(s,s[1:])),"overlapping event ranges")
    mismatches=Counter()
    for t,z in tot.items():
        b=ref["teams"][t]
        for k,v in dict(pts=z["pts"],fga=z["fg2a"]+z["fg3a"],fgm=z["fg2m"]+z["fg3m"],fg3a=z["fg3a"],fg3m=z["fg3m"],fta=z["fta"],ftm=z["ftm"],orb=z["oreb"],drb=z["dreb"],tov=z["tov"]).items():
            if b[k]!=v:mismatches[k]+=1
    return {"rows":len(rows),"key_event_boundary_check":True,"both_teams_present":set(tot)==set(ref["teams"]),"final_score_match":set(tot)==set(ref["teams"]) and mismatches["pts"]==0,"official_box_field_mismatch_counts":dict(mismatches),"counted_possessions_per_team":{t:z["counted"] for t,z in tot.items()},"uncounted_groups_per_team":{t:z["uncounted"] for t,z in tot.items()},"event_detail_flags":dict(flags),"lineup_source_counts":dict(source_labels),"independent_possession_boundary_verified":False}

def lineup_check(rows,ordered,g,ref):
    require(rows,"no lineup rows")
    mp,alignment=align_lineups(rows,ordered)
    require(set(mp)=={event_key(r) for r in ordered},"lineup vs PBP order coverage")
    groups=defaultdict(list)
    for r in ordered:groups[intv(r["period"])].append(r)
    secs=defaultdict(float);covered=Counter();bad=Counter();players=ref.get("players")
    for p,rr in groups.items():
        clockgroups=[]
        for r in rr:
            c=float(r["seconds_remaining"])
            if clockgroups and c==clockgroups[-1][0]:clockgroups[-1][1].append(r)
            else:clockgroups.append((c,[r]))
        if clockgroups[0][0]!=length(p) or clockgroups[-1][0]!=0:bad["period_edge_gap"]+=1
        for (a,items),(b,_) in zip(clockgroups,clockgroups[1:]):
            delta=a-b
            if delta<=0:continue
            # Use last ordered action at the same clock for the following
            # positive interval. This is a diagnostic interpretation, not
            # evidence that the provider's substitution-side semantics are correct.
            z=mp[event_key(items[-1])];v={}
            for side in ("home","away"):
                q=[z[f"{side}_player_{i}"] for i in range(1,6)]
                if any(x is None or not isinstance(x,int) or x<=0 for x in q) or len(set(q))!=5:
                    bad["invalid_five_positive_interval"]+=1;continue
                v[side]=q
            if len(v)!=2 or set(v["home"])&set(v["away"]):
                bad["invalid_ten_positive_interval"]+=1;continue
            for side,q in v.items():
                t=g[side]
                if players and any(i not in players or players[i]["team"]!=t for i in q):bad["player_team_not_verified"]+=1
                for i in q:secs[t,i]+=delta
                covered[t]+=delta
    duration=(48+5*ref["overtime"])*60
    duration_ok=all(abs(covered[t]-duration)<=1e-6 and abs(sum(z for (tm,i),z in secs.items() if tm==t)-5*duration)<=1e-5 for t in (g["home"],g["away"]))
    deltas=[]
    if players:
        deltas=[abs(secs.get((q["team"],i),0)-q["seconds"]) for i,q in players.items()]
    within1=sum(d<=1.000001 for d in deltas)
    return {"rows":len(rows),"event_key_coverage":True,**alignment,"positive_interval_coverage_seconds":dict(covered),"duration_5x_check":duration_ok,"interval_flags":dict(bad),"official_named_players_checked":len(deltas),"official_minutes_within_1_second":within1,"official_minutes_max_abs_seconds":max(deltas) if deltas else None,"all_named_minutes_within_1_second":bool(players) and within1==len(deltas) and not bad and duration_ok,"independent_same_clock_stint_truth_verified":False}


def elapsed(r):
    p=intv(r["period"])
    return ((p-1)*720+720-float(r["seconds_remaining"])) * 10 if p<=4 else (2880+(p-5)*300+300-float(r["seconds_remaining"]))*10

def raw_rotation(asset,g,ref,ordered,lineups):
    from bisect import bisect_left
    out={"status":"unresolved","source_url":asset["url"]}
    raw=get(asset["url"],100000)
    out.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    payload=json.loads(raw)
    require(payload["resource"]=="gamerotation" and str(payload["parameters"]["GameID"])==g["id"],"rotation fixture mismatch")
    sides={r["name"]:r for r in payload["resultSets"]}
    require(set(sides)=={"HomeTeam","AwayTeam"},"rotation side schema")
    require(ref.get("players"),"independent named official players unavailable")
    mp,_=align_lineups(lineups,ordered)
    total=(48+5*ref["overtime"])*600
    c=Counter();seconds={};by_side={};boundary_matches=Counter()
    for side in ("home","away"):
        box=sides[side.capitalize()+"Team"]
        stints=[];seen=set()
        for v in box["rowSet"]:
            r=dict(zip(box["headers"],v))
            require(str(r["GAME_ID"])==g["id"] and g["teams"].get(intv(r["TEAM_ID"]))==g[side],"rotation game/team mismatch")
            pid=intv(r["PERSON_ID"]);a=float(r["IN_TIME_REAL"]);b=float(r["OUT_TIME_REAL"])
            require(pid>0 and math.isfinite(a) and math.isfinite(b) and 0<=a<=b<=total,"rotation invalid stint")
            k=(pid,a,b);require(k not in seen,"duplicate rotation stint");seen.add(k)
            if a==b:c["zero_duration_stints"]+=1;continue
            require(pid in ref["players"] and ref["players"][pid]["team"]==g[side],"rotation player not verified")
            stints.append((a,b,pid));seconds[pid]=seconds.get(pid,0)+(b-a)/10
        require(stints,"no positive rotation stints")
        bounds=sorted({0,total}|{x for a,b,p in stints for x in (a,b)})
        states=[]
        for a,b in zip(bounds,bounds[1:]):
            mid=(a+b)/2
            players=[p for x,y,p in stints if x<=mid<y]
            if len(players)!=5 or len(set(players))!=5:c["invalid_five_intervals"]+=1
            states.append(frozenset(players));c["positive_intervals"]+=1
        by_side[side]=(bounds,states)
        subs=defaultdict(list)
        tid=next(k for k,v in g["teams"].items() if v==g[side])
        for e in ordered:
            if e["is_substitution"] and e["team_id"]==tid:subs[round(elapsed(e),5)].append(e)
        # Compare actual raw boundaries (not period starts/ends) to event substitution clocks.
        period_edges={7200,14400,21600,28800}|{28800+3000*i for i in range(1,ref["overtime"]+1)}
        for k,t in enumerate(bounds[1:-1],1):
            if states[k-1]==states[k] or t in period_edges:continue
            c["raw_in_period_changes"]+=1
            exact=[q for q in subs if abs(q-t)<=1e-5]
            if exact:
                c["raw_changes_with_exact_sub_clock"]+=1
                c["raw_changes_with_multi_sub_clock"]+=int(len(subs[exact[0]])>1)
            elif any(abs(q-t)<=10.00001 for q in subs):c["raw_changes_with_sub_clock_within_1s"]+=1
            else:c["raw_changes_without_sub_clock_within_1s"]+=1
        for q,es in subs.items():
            c["pbp_substitution_clock_groups"]+=1
            c["pbp_multi_substitution_clock_groups"]+=int(len(es)>1)
            if not any(abs(t-q)<=1e-5 for t in bounds):c["pbp_sub_clock_without_exact_raw_boundary"]+=1
        for e in ordered:
            t=elapsed(e);q=bisect_left(bounds,t-1e-5)
            snap=frozenset(mp[event_key(e)][f"{side}_player_{i}"] for i in range(1,6))
            if q<len(bounds) and abs(bounds[q]-t)<=1e-5:
                prev=states[q-1] if q>0 else None
                nxt=states[q] if q<len(states) else None
                c["snapshot_boundary_checks"]+=1
                c["snapshot_boundary_neither_pre_nor_post"]+=int(snap not in (prev,nxt))
                if prev is not None and nxt is not None and prev!=nxt:
                    c["snapshot_changed_boundary_checks"]+=1
                    c["snapshot_changed_boundary_pre"]+=int(snap==prev)
                    c["snapshot_changed_boundary_post"]+=int(snap==nxt)
            elif 0<q<len(bounds):
                c["snapshot_interior_checks"]+=1
                c["snapshot_interior_mismatch"]+=int(snap!=states[q-1])
            else:c["snapshot_outside_raw_clock"]+=1
    d=[abs(seconds.get(pid,0)-r["seconds"]) for pid,r in ref["players"].items()]
    out.update(signed_exceptions=[{"player_id":pid,"team":r["team"],"official_seconds":r["seconds"],"rotation_seconds":round(seconds.get(pid,0),3),"signed_error_seconds":round(seconds.get(pid,0)-r["seconds"],3)} for pid,r in ref["players"].items() if abs(seconds.get(pid,0)-r["seconds"])>1.000001],status="diagnostic_executed",counts=dict(c),named_players=len(d),named_within_1s=sum(v<=1.000001 for v in d),max_abs_seconds=max(d),mean_abs_seconds=sum(d)/len(d),raw_interval_5x_pass=c["invalid_five_intervals"]==0 and all(abs(sum(seconds.get(pid,0) for pid,r in ref["players"].items() if r["team"]==g[side])-total/2)<=1e-5 for side in ("home","away")),all_named_within_1s=all(v<=1.000001 for v in d),independent_transition_truth=False)
    return out

def stat_definitions(ordered,poss,g,ref):
    players=ref.get("players")
    require(players,"independent named player box unavailable")
    ids=g["teams"];counts=Counter();cum={};pts={};tov_direct=Counter();tov_max=Counter();tov_seq=defaultdict(set);tov_missing=Counter();poss_tot=defaultdict(Counter)
    for r in ordered:
        et=r["event_type"];tid=r["team_id"];pid=r["person_id"];desc=str(r.get("description") or "")
        if et=="rebound":
            counts["all_rebound_events"]+=1
            if pid in players and ids.get(tid)==players[pid]["team"]:
                counts["personal_rebound_events"]+=1
                m=re.search(r"\(Off:\s*(\d+)\s+Def:\s*(\d+)\)",desc,re.I)
                if not m:counts["personal_rebound_no_counter"]+=1;continue
                prev=cum.get(pid,(0,0));n=tuple(map(int,m.groups()))
                if (n[0]-prev[0],n[1]-prev[1]) not in ((1,0),(0,1)):counts["personal_rebound_nonunit_change"]+=1
                cum[pid]=n
            elif pid in ids or tid in ids and pid in (0,None):counts["team_rebound_events"]+=1
            else:counts["unresolved_rebound_events"]+=1
        if et=="turnover":
            t=ids.get(tid) or ids.get(pid)
            if t is None:counts["unresolved_turnover_team"]+=1
            else:
                tov_direct[t]+=1
                m=re.search(r"\bT(\d+)\)",desc)
                if m:
                    v=int(m[1]);tov_max[t]=max(tov_max[t],v);tov_seq[t].add(v)
                else:tov_missing[t]+=1
        if et in ("made_shot","free_throw") and pid in players:
            m=re.search(r"\((\d+)\s+PTS\)",desc,re.I)
            if m:
                n=int(m[1]);prev=pts.get(pid,0)
                if n<prev:counts["printed_player_points_decreased"]+=1
                pts[pid]=n
    for r in poss:
        off=ids.get(r["offense_team_id"]);de=ids.get(r["defense_team_id"])
        require(off and de and off!=de,"possession team invalid")
        poss_tot[off]["orb"]+=intv(r["oreb"]);poss_tot[de]["drb"]+=intv(r["dreb"]);poss_tot[off]["tov"]+=intv(r["tov"])
    per={}
    for t,b in ref["teams"].items():
        pids=[pid for pid,v in players.items() if v["team"]==t]
        named={k:sum(players[pid][k] for pid in pids) for k in ("orb","drb","tov")}
        pbp={"orb":sum(cum.get(pid,(0,0))[0] for pid in pids),"drb":sum(cum.get(pid,(0,0))[1] for pid in pids)}
        per[t]={"official_box_rebounds":{k:b[k] for k in ("orb","drb")},"official_personal_rebounds":{k:named[k] for k in ("orb","drb")},"pbp_personal_counter_totals":pbp,"published_possession_rebounds":{k:poss_tot[t][k] for k in ("orb","drb")},"personal_rebound_players_exact":sum(cum.get(pid,(0,0))==(players[pid]["orb"],players[pid]["drb"]) for pid in pids),"named_players":len(pids),"official_total_turnovers":b["tov"],"official_personal_turnovers":named["tov"],"direct_turnover_events":tov_direct[t],"published_possession_turnovers":poss_tot[t]["tov"],"printed_team_turnover_counter_max":tov_max[t],"printed_team_turnover_counter_complete":tov_seq[t]==set(range(1,b["tov"]+1)),"turnover_events_without_counter":tov_missing[t],"printed_points_exact_players":sum(pts.get(pid,0)==players[pid]["points"] for pid in pids)}
    return {"status":"diagnostic_executed","counts":dict(counts),"teams":per,"all_personal_rebounds_exact":all(v["personal_rebound_players_exact"]==v["named_players"] for v in per.values()),"all_printed_player_points_exact":all(v["printed_points_exact_players"]==v["named_players"] for v in per.values()),"all_team_turnover_counters_exact":all(v["printed_team_turnover_counter_complete"] for v in per.values()),"independent_possession_boundaries_verified":False}


def box_comparison(asset,g,ref,rotation):
    raw=get(asset["url"],100000)
    j=json.loads(raw)["boxScoreTraditional"]
    require(str(j["gameId"])==g["id"],"traditional game id mismatch")
    observed={}
    for side in ("home","away"):
        for p in j[side+"Team"]["players"]:
            q=p.get("statistics",{});pid=intv(p["personId"])
            if pid not in ref["players"]:continue
            require(ref["players"][pid]["team"]==g[side],"traditional player team mismatch")
            m=re.fullmatch(r"(\d+):(\d{2})(?:\.(\d+))?",str(q.get("minutes","")))
            if m:
                sec=int(m[1])*60+int(m[2])+float("0."+(m[3] or "0"))
                observed[pid]={"seconds":sec,"points":q.get("points"),"tov":q.get("turnovers")}
    e=[]
    for x in rotation.get("signed_exceptions",[]):
        p=observed.get(x["player_id"],{})
        y={**x,"traditional_seconds":p.get("seconds"),"traditional_points":p.get("points")}
        if p.get("seconds") is not None:
            y["traditional_vs_pdf_seconds"]=p["seconds"]-x["official_seconds"]
            y["traditional_vs_rotation_seconds"]=round(p["seconds"]-x["rotation_seconds"],3)
        e.append(y)
    return {"status":"compared","source_url":asset["url"],"sha256":hashlib.sha256(raw).hexdigest(),"named_rows":len(observed),"exceptions":e,"traditional_points_disagreements":[{"player_id":p,"pdf":ref["players"][p]["points"],"traditional":v["points"]} for p,v in observed.items() if v["points"]!=ref["players"][p]["points"]],"independent_clock_measurement":False}
def norm(s):return str(s or "").strip().lower()
def clockkey(r):return r["period"],r["seconds_remaining"]
def resolved(r,g):
    tid=r["team_id"]
    if tid in g["teams"]:return tid
    if not tid:
        side={"h":"home","v":"away"}.get(r.get("location"))
        if side:return next(k for k,v in g["teams"].items() if v==g[side])
    return None
def rebound_reason(rows,i,co):
    r=rows[i];team=not r["team_id"];prev=None
    for v in reversed(rows[:i]):
        e=v["event_type"]
        if e=="missed_shot":prev=v;break
        if e=="free_throw":
            if not any(str(v.get(k) or "").strip() not in ("","0") for k in ("score_home","score_away")):prev=v
            break
        if e in ("made_shot","turnover","rebound","jump_ball","period"):break
    if prev and prev["event_type"]=="free_throw":
        sub=norm(prev["sub_type"]);m=re.search(r"(\d+)\s+of\s+(\d+)",sub)
        if "flagrant" in sub or not(m and m[1]==m[2]):return "non_live_ft_placeholder"
    if team and any(rows[k]["event_type"]=="turnover" and norm(rows[k]["sub_type"]) in ("shot clock turnover","kicked ball violation") for k in co[clockkey(r)]):return "turnover_coincident_placeholder"
    if team and float(r["seconds_remaining"])<=3:
        n=i+1
        while n<len(rows) and rows[n]["event_type"]=="rebound":n+=1
        if (n==len(rows) or rows[n]["event_type"]=="period") and (r["seconds_remaining"]==0 or prev and prev["seconds_remaining"]==r["seconds_remaining"]):return "period_end_placeholder"
    return "real"
def detailed_stats(ordered,poss,g,ref,targets):
    player=ref["players"];by=defaultdict(list);co=defaultdict(list);mapped={}
    for i,r in enumerate(ordered):co[clockkey(r)].append(i)
    for p in poss:
        for i in range(intv(p["start_order_index"]),intv(p["end_order_index"])+1):
            require(i not in mapped,"overlapping possession");mapped[i]=p
    official={t:{k:b[k] for k in ("orb","drb","tov")} for t,b in ref["teams"].items()}
    pub=defaultdict(Counter);rebuild=defaultdict(Counter);personal=defaultdict(Counter);team_reb=defaultdict(Counter);c=Counter();perpos=defaultdict(Counter);prev={};pts={};tovrows=[];pointrows=defaultdict(list)
    for p in poss:
        off=g["teams"][p["offense_team_id"]];de=g["teams"][p["defense_team_id"]]
        pub[off]["orb"]+=p["oreb"];pub[de]["drb"]+=p["dreb"];pub[off]["tov"]+=p["tov"]
    for i,r in enumerate(ordered):
        et=r["event_type"];p=mapped.get(i);tid=resolved(r,g);tm=g["teams"].get(tid);pid=r["person_id"];desc=str(r.get("description") or "")
        if et=="rebound":
            reason=rebound_reason(ordered,i,co);is_person=pid in player
            kind="personal" if is_person else "team"
            c[kind+"_"+reason]+=1
            if is_person:
                m=re.search(r"\(Off:\s*(\d+)\s+Def:\s*(\d+)\)",desc,re.I)
                if m:
                    n=tuple(map(int,m.groups()));old=prev.get(pid,(0,0));prev[pid]=n
                    if (n[0]-old[0],n[1]-old[1]) not in ((1,0),(0,1)):c["personal_counter_nonunit"]+=1
            if reason!="real":continue
            if not tm or p is None:c[kind+"_real_unassigned"]+=1;continue
            k="orb" if tid==p["offense_team_id"] else "drb"
            rebuild[tm][k]+=1
            (personal if is_person else team_reb)[tm][k]+=1
            perpos[p["possession_number"]][k]+=1
        if et=="turnover":
            off=p["offense_team_id"] if p else None
            if p and tid==off:
                rebuild[tm]["tov"]+=1;perpos[p["possession_number"]]["tov"]+=1
            if g["id"] in targets["turnover_targets"]:
                tovrows.append({"order_index":i,"period":r["period"],"team":tm,"sub_type":r["sub_type"],"has_counter":bool(re.search(r"\bT\d+\)",desc)),"team_matches_possession_offense":tid is not None and tid==off,"mapped_possession_number":p["possession_number"] if p else None})
        if et in ("made_shot","free_throw") and pid in player:
            m=re.search(r"\((\d+)\s+PTS\)",desc,re.I)
            if m:pts[pid]=int(m[1])
            if g["id"] in targets["points_targets"]:
                made=et=="made_shot" or any(str(r.get(k) or "").strip() not in ("","0") for k in ("score_home","score_away"))
                pointrows[pid].append({"order_index":i,"type":et,"shot_value":r["shot_value"],"made":made,"printed_cumulative":int(m[1]) if m else None})
    # Arithmetic bridge: publisher minus official = team inclusions + personal basis difference + unexplained publisher-rule residual.
    result={}
    for tm,b in official.items():
        result[tm]={}
        for k in ("orb","drb"):
            result[tm][k]={"published":pub[tm][k],"official":b[k],"reconstructed":rebuild[tm][k],"team_included":team_reb[tm][k],"personal_basis_delta":personal[tm][k]-b[k],"unexplained_published_minus_reconstruction":pub[tm][k]-rebuild[tm][k]}
        result[tm]["tov"]={"published":pub[tm]["tov"],"official":b["tov"],"reconstructed_offense_filtered":rebuild[tm]["tov"]}
    mismatch=Counter()
    for p in poss:
        for k,src in (("orb","oreb"),("drb","dreb"),("tov","tov")):
            if perpos[p["possession_number"]][k]!=p[src]:mismatch[k]+=1
    # Store only exceptional point actor and turnover anomaly metadata (no event descriptions).
    pp=[]
    if g["id"] in targets["points_targets"]:
        for pid,v in player.items():
            if pts.get(pid,0)!=v["points"]:
                ev=pointrows[pid];shot=sum((int(x["shot_value"] or 0) if x["type"]=="made_shot" else 1) for x in ev if x["made"])
                pp.append({"player_id":pid,"official_points":v["points"],"last_printed_points":pts.get(pid,0),"made_event_shot_sum":shot,"events":ev})
    return {"status":"compared","counts":dict(c),"teams":result,"possession_field_mismatch_counts":dict(mismatch),"turnover_anomaly_metadata":[x for x in tovrows if not x["team_matches_possession_offense"] or not x["has_counter"]],"point_actor_exceptions":pp,"shared_upstream_reconstruction_only":True}
def official_book_scan(raw,box_page):
    from pypdf import PdfReader
    import fitz
    a=PdfReader(io.BytesIO(raw));b=fitz.open(stream=raw,filetype="pdf")
    def extract(text):
        # Deliberately strict: only clock-bearing substitution rows, with explicit period heading.
        period=None;subs=Counter();term=Counter();pages=0;other=0
        for line in text.splitlines():
            if re.search(r"PLAY.BY.PLAY",line,re.I):pages+=1
            m=re.search(r"\b(?:Quarter|Period)\s+([1-4])\b|\b([1-4])(?:st|nd|rd|th)\s+(?:Quarter|Period)\b|\bOvertime\s+(\d+)\b",line,re.I)
            if m:
                period=int(m[1] or m[2]) if (m[1] or m[2]) else 4+int(m[3])
            cl=re.search(r"(?<!\d)(\d{1,2}):([0-5]\d)(?:\.(\d+))?(?!\d)",line)
            if not cl:continue
            sec=int(cl[1])*60+int(cl[2])+float("0."+(cl[3] or "0"))
            if re.search(r"\bSUB(?:STITUTION)?\s*:|\benters the game\b",line,re.I):
                if period is None:other+=1
                else:subs[f"{period}:{sec:.3f}"]+=1
            if period is not None and re.search(r"\bTurnover\b|\bREBOUND\b|Free Throw",line,re.I):term[f"{period}:{sec:.3f}"]+=1
        return subs,term,pages,other
    x=extract("\n".join(p.extract_text(extraction_mode="layout") or "" for p in a.pages[box_page:]))
    y=extract("\n".join(fitz_layout(b[i]) for i in range(box_page,len(b))))
    b.close()
    return {"pages":len(a.pages),"pbp_heading_hits":[x[2],y[2]],"sub_rows":[sum(x[0].values()),sum(y[0].values())],"unperiodized_sub_rows":[x[3],y[3]],"sub_clock_extractors_agree":bool(x[0]) and x[0]==y[0],"sub_clock_counts":dict(x[0]) if x[0] and x[0]==y[0] else {},"terminal_candidate_rows":[sum(x[1].values()),sum(y[1].values())],"terminal_clock_extractors_agree":bool(x[1]) and x[1]==y[1],"full_independent_boundary_verified":False}

def run():
    r3=read(PROJECT/"config/v201_r3_scope.json")
    require(all(blob_sha(PROJECT/p)==sha for p,sha in r3["pins"].items()),"R3 pin changed")
    previous=read(PROJECT/"reports/quantitative/v201_event_quality_r2.json")
    old={g["id"]:g for g in previous["games"]}
    rotations={a["id"]:a for a in r3["rotation_targets"]};boxes={a["id"]:a for a in r3["box_targets"]}
    require(len(rotations)==12 and sum(x["excess"] for x in rotations.values())==18,"rotation exception scope")
    r2=read(PROJECT/"config/v201_r2_scope.json")
    require(all(blob_sha(PROJECT/p)==sha for p,sha in r2["pins"].items()),"R2 pin changed")
    raw_assets={a["id"]:a for a in r2["raw_rotation"]["assets"]}
    require(len(raw_assets)==60 and r2["raw_rotation"]["max_total_bytes"]==6000000 and r2["raw_rotation"]["max_bytes_each"]==100000,"raw rotation scope")
    repair=read(PROJECT/"config/v201_r1_structure.json")
    require(all(blob_sha(PROJECT/p)==sha for p,sha in repair["pins"].items()),"original audit pin changed")
    cfg=read(PROJECT/"config/v201_event_asset_scope.json");lim=cfg["limits"]
    require(cfg["decision"]=="owner-requested_one_time_fixed_60_game_private_noncommercial_quality_only","scope")
    require(not any(lim[k] for k in ("raw_rows_persisted","production_active","recurring_refresh","market_linkage","wagering_use","training")),"isolation")
    require(all(blob_sha(PROJECT/p)==sha for p,sha in cfg["reference_pins"].items()),"reference pin changed")
    plan=read(PROJECT/"config/v201_data_admission.json")
    require(all(blob_sha(PROJECT/p["path"])==p["expected"] for p in plan["baseline_pins"]),"baseline changed")
    sample=plan["reference_cohort"]["sample"];require(len(sample)==len({z["id"] for z in sample})==60,"fixed sample")
    assets=cfg["assets"];require(len(assets)==lim["max_assets"]==15 and len({(a["kind"],a["season_end"]) for a in assets})==15,"asset inventory")
    require(sum(a["bytes"] for a in assets)==lim["max_total_bytes"] and all(a["bytes"]<=lim["max_asset_bytes"] for a in assets),"asset cap")
    refs=read(PROJECT/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")["reference_receipts"]
    require(len(refs)==lim["official_final_box_max_pdfs"]==60 and {r["id"] for r in refs}=={s["id"] for s in sample},"official references changed")
    idx=fixtures(sample);prior={r["id"]:r for r in refs}
    require(set(raw_assets)==set(idx),"rotation sample mismatch")
    for gid,g in idx.items():
        expected=f'https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-stats-raw/{r2["raw_rotation"]["commit"]}/nba_stats/json/gamerotation/{g["season"]+1}/{gid}.json'
        require(raw_assets[gid]["url"]==expected,"raw rotation URL outside scope")
    for gid,g in idx.items():g["duration_minutes"]=48+5*prior[gid]["overtime_periods"]
    players=copy.deepcopy(read(PROJECT/"config/player_scope_v190.json"))
    for k,v in read(PROJECT/"config/player_admission_v1901.json")["additional_identity_columns"].items():players["columns"][k]+=v
    require(sum(a["bytes"] for a in players["assets"])<=players["limits"]["max_total_bytes"],"player reference cap")
    rows={k:{} for k in players["columns"]};groups={k:{} for k in players["columns"]};names={k:{} for k in players["columns"]}
    player_errors=[]
    for a in players["assets"]:
        try:
            raw,rec=load_asset(a,players)
            r,g,q,n,_=parse([x for x in raw if str(x["game_id"]).zfill(10) in idx],a["kind"],a["season"],idx)
            rows[a["kind"]].update(r);groups[a["kind"]].update(g);names[a["kind"]].update(n)
            if q["errors"]:player_errors.append({"kind":a["kind"],"season":a["season"],"errors":q["errors"]})
        except Exception as e:player_errors.append({"kind":a["kind"],"season":a["season"],"reason":str(e)[:180]})
    with ThreadPoolExecutor(max_workers=2) as pool:
        rr=list(pool.map(lambda r:ref_one(r,idx[r["id"]],groups["player_boxscores"],names["player_boxscores"],names["player_game_logs"],rows["player_game_logs"]),refs))
    refdata={z["id"]:d for d,z in rr};refreceipts={z["id"]:z for d,z in rr}
    result=[];receipts=[]
    for y in range(2022,2027):
        ids={k for k,v in idx.items() if v["season"]==y-1};layer={}
        for a in [a for a in assets if a["season_end"]==y]:
            try:layer[a["kind"]],receipt=acquire(a,ids,lim)
            except Exception as e:layer[a["kind"]]={};receipt={"kind":a["kind"],"season_end":y,"asset_id":a["id"],"status":"unavailable","reason":str(e)[:220]}
            receipts.append(receipt)
        for gid in sorted(ids):
            g=idx[gid];ref=refdata[gid];z={"id":gid,"season_end":y,"reference":refreceipts[gid],"pbp":{"status":"unresolved"},"possession":{"status":"unresolved"},"lineup":{"status":"unresolved"}}
            try:z["structural_profile"]=order_profile(layer["pbp"].get(gid,[]))
            except Exception as e:z["structural_profile"]={"reason":str(e)[:180]}
            if ref is None:result.append(z);continue
            ordered=None
            try:ordered,check=pbp_check(layer["pbp"].get(gid,[]),g,ref);z["pbp"]={"status":"diagnostic_executed",**check}
            except Exception as e:z["pbp"]["reason"]=str(e)[:180]
            if ordered is not None:
                for name,fn in (("possession",possession_check),("lineup",lineup_check)):
                    try:z[name]={"status":"diagnostic_executed",**fn(layer[name].get(gid,[]),ordered,g,ref)}
                    except Exception as e:z[name]["reason"]=str(e)[:180]
            z["raw_rotation"]={"status":"unresolved","reason":"PBP or reference unavailable"}
            z["stat_definitions"]={"status":"unresolved","reason":"PBP or reference unavailable"}
            if ordered is not None:
                z["raw_rotation"]={"status":"retained_R2_pass","all_named_within_1s":True} if gid not in rotations else {"status":"unresolved"}
                if gid in rotations:
                    try:
                        z["raw_rotation"]=raw_rotation(raw_assets[gid],g,ref,ordered,layer["lineup"].get(gid,[]))
                        require(z["raw_rotation"]["sha256"]==rotations[gid]["sha256"],"rotation source changed")
                        require(len(z["raw_rotation"]["signed_exceptions"])==rotations[gid]["excess"],"rotation exception count changed")
                    except Exception as e:z["raw_rotation"]={"status":"unresolved","reason":str(e)[:200]}
                if gid in boxes:
                    try:z["traditional_box_comparison"]=box_comparison(boxes[gid],g,ref,z["raw_rotation"])
                    except Exception as e:z["traditional_box_comparison"]={"status":"unresolved","reason":str(e)[:200]}
                try:z["stat_definitions"]=detailed_stats(ordered,layer["possession"].get(gid,[]),g,ref,r3)
                except Exception as e:z["stat_definitions"]={"status":"unresolved","reason":str(e)[:200]}
                scan=z["reference"].get("official_gamebook_scan",{})
                candidate=Counter(f'{intv(e["period"])}:{float(e["seconds_remaining"]):.3f}' for e in ordered if e["is_substitution"])
                scan["candidate_sub_rows"]=sum(candidate.values())
                scan["clock_multiset_matches_candidate"]=bool(scan.get("sub_clock_counts")) and Counter(scan["sub_clock_counts"])==candidate
                scan.pop("sub_clock_counts",None)
            result.append(z)
    require(len(result)==len({z["id"] for z in result})==60,"sample coverage")
    return {"version":"2.0.1-R3","status":"fixed_sample_exception_and_final_gate_diagnostics_complete","r2_receipt_blob":r3["pins"]["reports/quantitative/v201_event_quality_r2.json"],"injury_gate":{"prior_receipt":r3["pins"]["reports/quantitative/v201_injury_and_metadata.json"],"actual_publication_time_verified":False,"actual_tip_verified":False,"true_prospective_admission":False,"reason":"No independent publication/acquisition or actual tip evidence in prior receipts; printed timestamps not substituted."},"r2_raw_rotation_source":r2["raw_rotation"]["commit"],"r2_raw_rotation_diagnostic_games":sum(z.get("raw_rotation",{}).get("status")=="diagnostic_executed" for z in result),"r2_stat_diagnostic_games":sum(z.get("stat_definitions",{}).get("status")=="diagnostic_executed" for z in result),"parent_receipt_blob":repair["pins"]["reports/quantitative/v201_event_quality.json"],"original_thresholds_unchanged":True,"checked_at_utc":now(),"sample_games":60,"asset_receipts":receipts,"player_reference_errors":player_errors,"games":result,"counts":{"official_reference_verified":sum(z["reference"]["reference_status"]=="verified" for z in result),"pbp_clock_keys":sum(z["pbp"].get("clock_and_key_check") is True for z in result),"pbp_final_score":sum(z["pbp"].get("final_score_match") is True for z in result),"pbp_period_score":sum(z["pbp"].get("period_score_match") is True for z in result),"pbp_player_points":sum(z["pbp"].get("player_points_match") is True for z in result),"possession_event_boundaries_structural":sum(z["possession"].get("key_event_boundary_check") is True for z in result),"possession_final_score":sum(z["possession"].get("final_score_match") is True for z in result),"lineup_action_coverage":sum(z["lineup"].get("event_key_coverage") is True for z in result),"lineup_5x_duration":sum(z["lineup"].get("duration_5x_check") is True for z in result),"lineup_official_named_minutes":sum(z["lineup"].get("all_named_minutes_within_1_second") is True for z in result)},"limitations":["Candidate PBP substitution counts are not independent high-complexity reference strata.","Structural possession checks and final-box agreement do not prove each boundary; technical/end-period exceptions require event-level adjudication.","Lineups are reconstructed per action. Last same-clock action exposure is a test interpretation; independent stint/transition verification remains required.","No source data used for prediction, raw rows not persisted."],"independent_event_truth_complete":False,"complexity_gate_passed":False,"admission_passed":False,"production_active":False,"training":False,"raw_rows_persisted":0}

if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v201_event_quality_r3.json"
    require(not p.exists(),"immutable receipt exists")
    try:out=run()
    except Exception as e:out={"version":"2.0.1-R3","status":"blocked","checked_at_utc":now(),"reason":str(e)[:250],"admission_passed":False,"raw_rows_persisted":0,"training":False,"production_active":False}
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
