"""Derived longitudinal catalog; indexes actual admitted records, never promotes live observations."""
from collections import defaultdict
from datetime import timedelta
from records import read,encode,require
from providers import instant
from livegame import rows
from warehouse import digest,prepare_packet,packet_file
def write(root,path,data):
    f=root/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(encode(data))
def enabled(root):
    return (root/"config/longitudinal.json").exists()

def refresh_packets(root,ledger,at):
    """Generate missing fixture packets from an immutable snapshot, without refreshing source age."""
    if not enabled(root):return {}
    f=root/"warehouse/index.json"
    if not f.exists():return {}
    idx=read(f)
    if not idx.get("snapshot") or not idx.get("team_paths"):return idx
    path=root/idx["snapshot"]
    require(path.stem==digest(path.read_bytes()),"Snapshot integrity mismatch")
    snap=read(path)
    manifest=snap["sources"]
    require(all(instant(s["retrieved_at_utc"])<=instant(at) for s in manifest.values()),"Future snapshot source")
    # Supplemental injury/context snapshot is published independently of
    # packets; attach it when repacking so a blocked core refresh still
    # delivers current injury rows to future fixtures.
    supplemental={}
    supplemental_hash=None
    if idx.get("supplemental_snapshot"):
        spath=root/idx["supplemental_snapshot"]
        if spath.exists() and spath.stem==digest(spath.read_bytes()):
            candidate=read(spath)
            # Freshness gate (audit P1): a stale supplemental snapshot must
            # not masquerade as current injury/odds. 36h matches the
            # quantitative max_source_age_hours discipline.
            try:
                age_hours=(instant(at)-instant(candidate.get("generated_at_utc"))).total_seconds()/3600
            except Exception:
                age_hours=None
            if age_hours is not None and 0<=age_hours<=36:
                supplemental=candidate;supplemental_hash=spath.stem
                idx.pop("supplemental_freshness_status",None)
                idx["supplemental_age_hours"]=round(age_hours,1)
            else:
                idx["supplemental_freshness_status"]="stale_or_unverifiable_not_attached"
                idx["supplemental_age_hours"]=round(age_hours,1) if age_hours is not None else None
    injury_rows=supplemental.get("injury_rows") or []
    context=supplemental.get("context")
    packets=idx["packets"];changed=False
    # Remove invalid active pointers, not immutable files or historical receipts.
    for gid,item in list(packets.items()):
        candidate=root/item["path"];old=read(candidate)
        require(candidate.stem==digest(candidate.read_bytes()),"Packet integrity mismatch")
        if old.get("degraded_web_fallback"):
            del packets[gid];changed=True
    for file in sorted((root/"schedules").glob("????-??-??.json")):
        book=read(file)
        if book.get("coverage_stale"):continue
        for gid,g in book["games"].items():
            tip=instant(g["scheduled_tipoff_utc"]);current=instant(at)
            if g.get("disposition") or g.get("status_code") in (2,3) or not current<tip<=current+timedelta(days=3):continue
            if any(x in g["status_text"].lower() for x in ("cancel","postpon","suspend")):continue
            if gid in packets:
                oldpath=root/packets[gid]["path"];old=read(oldpath)
                require(oldpath.stem==digest(oldpath.read_bytes()),"Old packet integrity mismatch")
                # Repack when the supplemental snapshot changed (audit P1:
                # previously any existing supplement froze the packet
                # forever). No fresh supplement => keep the old packet
                # rather than downgrading it.
                same_identity=(old["scheduled_tipoff_utc"],old["home_team"],old["away_team"])==(g["scheduled_tipoff_utc"],g["home_team"],g["away_team"])
                if not old.get("degraded_web_fallback") and same_identity and (not supplemental_hash or old.get("supplemental_snapshot_sha256")==supplemental_hash):continue
            missing=dict(snap["missing_sources"])
            if injury_rows:missing.pop("injury",None)
            if context:
                for k in [k for k in missing if k.startswith("context")]:missing.pop(k,None)
            pkt=prepare_packet(g,snap["profiles"],manifest,at,missing,ledger,snap["date_only_log_cutoff_exclusive"],injury_rows)
            if context is not None:
                try:
                    from context_feed import packet_context
                    pkt["context"]=packet_context(context,g)
                except Exception:
                    pkt["context"]=None
                    pkt["missing_sources"]["context_feed"]="packet_context_failed_non_blocking"
            if supplemental_hash:pkt["supplemental_snapshot_sha256"]=supplemental_hash
            pkt["warehouse_snapshot_sha256"]=path.stem
            pkt["coverage_status"]="repacked_existing_snapshot" if manifest else "degraded_no_approved_external_data"
            pkt["snapshot_reuse"]={"snapshot_created_at_utc":snap["created_at_utc"],"scope":snap["scope"],"note":"Stats from existing snapshot, original retrieval dates apply; injury/context from supplemental snapshot when present."}
            if "dual_source_quality" in snap:pkt["dual_source_quality"]=snap["dual_source_quality"]
            if "license_notice" in snap:pkt["license_notice"]=snap["license_notice"]
            packets[gid]=packet_file(root,pkt);changed=True
    if changed:
        idx["packet_index_updated_at_utc"]=at
        f.write_bytes(encode(idx))
    return idx

def source_attempt(root,reg,manifest,missing,at,status):
    if not enabled(root):return
    write(root,"reports/warehouse/source_attempt.json",{"attempted_at_utc":at,"status":status,"sources":{k:{"provider":v["source"],"permission_status":reg["sources"][v["source"]]["status"],"outcome":"downloaded" if k in manifest else missing.get(k,"not_attempted"),"retrieved_at_utc":manifest.get(k,{}).get("retrieved_at_utc")} for k,v in reg["assets"].items()},"note":"Attempt time is not data freshness. No permission inferred from public access."})

def catalog(root,ledger,books,at):
    if not enabled(root):return {}
    cutoff=instant(at);games={};teams=defaultdict(list)
    def entry(gid):
        return games.setdefault(gid,{"game_id":gid,"fixture":None,"verified_result":None,"observations":[],"event_revisions":0,"distinct_event_ids":0,"media":[],"roles":[]})
    for day,b in sorted(books.items()):
        for gid,g in b.get("games",{}).items():
            if g.get("disposition"):continue
            entry(gid)["fixture"]={k:g[k] for k in ("home_team","away_team","scheduled_tipoff_utc")}
    event_ids=defaultdict(set)
    for o in rows(root/"live/observations"):
        if instant(o["retrieved_at_utc"])>cutoff:continue
        x=entry(o["game_id"])
        x["observations"].append({"observation_id":o["observation_id"],"retrieved_at_utc":o["retrieved_at_utc"],"period":o["period"],"game_status":o["game_status"],"quality":o["data_quality"],"score":{k:v["score"] for k,v in o["sides"].items()},"has_player_rows":all(bool(v.get("players")) for v in o["sides"].values())})
    for x in rows(root/"live/events"):
        if "event_id" not in x or instant(x["retrieved_at_utc"])>cutoff:continue
        g=entry(x["game_id"]);g["event_revisions"]+=1;event_ids[x["game_id"]].add(x["event_id"])
    for gid,(r,t) in ledger.rows["result"].items():
        if instant(t)>cutoff or instant(r["final_at_utc"])>cutoff:continue
        x=entry(gid);x["verified_result"]={"path":"results/"+gid+"/data.json","receipt_utc":t,"home_team":r["home_team"],"away_team":r["away_team"],"final_score":r["final_score"],"period_scores_available":r["period_scores"] is not None,"player_rows":len(r["player_actuals"]) if r["player_actuals"] is not None else None,"lineups_available":all(v is not None for v in r["final_lineups"].values()),"team_stats_available":all(v is not None for v in r["team_stats"].values()),"actual_tipoff_utc":r["actual_tipoff_utc"],"final_at_utc":r["final_at_utc"]}
    for kind,folder in (("prediction","predictions"),("review","reviews")):
        for pid,(d,t) in ledger.rows[kind].items():
            if instant(t)>cutoff:continue
            g=entry(d["game_id"]);base=folder+"/"+pid+"/data.json"
            for team in d.get("media_intelligence",{}).get("teams",[]):
                for item in team["items"]:
                    g["media"].append({"team":team["team"],"item_id":item["id"],"speaker":item["speaker"],"topic":item["topic"],"observed_at_utc":item["observed_at_utc"],"admitted_at_utc":t,"phase":kind,"path":base,"source_ids":item["source_ids"]})
            if kind=="prediction":
                for team in d.get("role_transition",{}).get("teams",[]):
                    for item in team["roles"]:
                        g["roles"].append({"team":team["team"],"role_id":item["id"],"role":item["role"],"status":item["status"],"baseline_players":item["baseline_players"],"expected_players":item["expected_players"],"basis":item["change_basis"],"admitted_at_utc":t,"path":base,"prediction_id":pid,"review":None})
            else:
                checks={x["role_id"]:x for x in d.get("role_transition_review",{}).get("checks",[])}
                for item in g["roles"]:
                    if item["prediction_id"]==pid and item["role_id"] in checks:
                        c=checks[item["role_id"]];item["review"]={"path":base,"admitted_at_utc":t,"execution":c["execution"],"effect":c["effect"],"actual_players":c["actual_players"]}
    for gid,g in games.items():
        g["distinct_event_ids"]=len(event_ids[gid])
        g["observations"].sort(key=lambda x:x["retrieved_at_utc"])
        g["observed_final"]=any(x["game_status"]==3 for x in g["observations"])
        g["status"]="verified_result" if g["verified_result"] else "unverified_final_observed" if g["observed_final"] else "partial_observation" if g["observations"] else "no_observations"
        ident=g["verified_result"] or g["fixture"]
        if not ident:
            p=next((d for d,t in ledger.rows["prediction"].values() if d["game_id"]==gid and instant(t)<=cutoff),None)
            ident=p
        if ident:
            for team in (ident["home_team"],ident["away_team"]):teams[team].append(gid)
    idx=read(root/"warehouse/index.json") if (root/"warehouse/index.json").exists() else {}
    source_time=None
    if idx.get("snapshot"):
        snap=read(root/idx["snapshot"]);ts=[x["retrieved_at_utc"] for x in snap["sources"].values()]
        source_time=min(ts,key=instant) if ts else None
    age=(cutoff-instant(source_time)).total_seconds()/3600 if source_time else None
    verified=[g["verified_result"] for g in games.values() if g["verified_result"]]
    metrics={"indexed_games":len(games),"verified_results":len(verified),"unverified_final_observations":sum(g["status"]=="unverified_final_observed" for g in games.values()),"games_with_observations":sum(bool(g["observations"]) for g in games.values()),"observation_rows":sum(len(g["observations"]) for g in games.values()),"distinct_event_ids":sum(g["distinct_event_ids"] for g in games.values()),"event_revision_rows":sum(g["event_revisions"] for g in games.values()),"verified_games_with_period_scores":sum(v["period_scores_available"] for v in verified),"verified_games_with_player_rows":sum(bool(v["player_rows"]) for v in verified),"verified_games_with_lineups":sum(v["lineups_available"] for v in verified),"verified_games_with_team_stats":sum(v["team_stats_available"] for v in verified),"media_findings":sum(len(g["media"]) for g in games.values()),"frozen_role_rows":sum(len(g["roles"]) for g in games.values()),"reviewed_role_rows":sum(bool(r["review"]) for g in games.values() for r in g["roles"])}
    report={"version":"1.5.0","as_of_utc":at,"metrics":metrics,"snapshot":{"paired_games":idx.get("paired_games"),"oldest_source_utc":source_time,"age_hours":round(age,3) if age is not None else None,"freshness_status":"unavailable" if age is None else "future" if age<0 else "stale" if age>read(root/"config/warehouse.json")["max_packet_age_hours"] else "within_age_limit"},"teams":{k:sorted(v) for k,v in teams.items()},"games":games,"limitations":["Snapshot game counts are aggregates, not complete individual boxscores.","Observed finals and partial event feeds are not verified final results or complete possession histories.","Media and roles index frozen entries; duplicate versions are not independent findings.","No direct tracking or defensive assignment data inferred from boxscore."]}
    write(root,"reports/warehouse/longitudinal.json",report)
    return report
