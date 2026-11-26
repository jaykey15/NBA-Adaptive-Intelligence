"""Free multi-source staging: explicit approval, bounded retrieval, per-game reconciliation.
No formal result, forecast, or packet is mutated by this module.
"""
import argparse, hashlib, io, json, math, urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path
from records import PROJECT, read, encode, now, utc, require
from source_sample import approved_asset, locate

def identifier(value, namespace, game=False):
    require(value is not None and not isinstance(value, bool), "Missing identifier")
    s=str(value)
    require(s.isdigit(), "Non-numeric identifier")
    if namespace=="NBA" and game:
        require(len(s)<=10, "Invalid NBA game id")
        return s.zfill(10)
    return s

def count(value):
    require(isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>=0 and int(value)==value,"Invalid count")
    return int(value)

def minutes(value):
    if isinstance(value,str) and ":" in value:
        a,b=value.split(":")
        require(a.isdigit() and b.isdigit() and int(b)<60,"Invalid minute clock")
        return int(a)*60+int(b)
    require(isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>=0,"Invalid minutes")
    return float(value)*60

def normalize(rows, spec, ns, cutoff):
    m=spec["mapping"];kind=spec["kind"]
    required={"team":{"game","team","date","points"},"player":{"game","team","player","points","minutes"},"rotation":{"game","team","player","start","end","verified"},"event":{"game","event","period","home","away"}}[kind]
    require(set(m)==required,"Incomplete explicit mapping")
    games=defaultdict(list);errors=defaultdict(list);seen=set()
    for row in rows:
        gid=identifier(row.get(m["game"]),ns,True)
        try:
            if kind=="team":
                day=str(row[m["date"]])[:10];date.fromisoformat(day)
                if day>=cutoff:continue
                item={"team":identifier(row[m["team"]],ns),"date":day,"points":count(row[m["points"]])}
                key=(gid,item["team"])
            elif kind=="player":
                item={"team":identifier(row[m["team"]],ns),"player":identifier(row[m["player"]],ns),"points":count(row[m["points"]]),"seconds":minutes(row[m["minutes"]])}
                key=(gid,item["team"],item["player"])
            elif kind=="rotation":
                a,b=row[m["start"]],row[m["end"]]
                require(all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in (a,b)) and 0<=a<=b,"Invalid stint")
                require(row[m["verified"]] is True,"Publisher rotation not reconciled")
                item={"team":identifier(row[m["team"]],ns),"player":identifier(row[m["player"]],ns),"start":a,"end":b}
                key=(gid,item["team"],item["player"],a)
            else:
                item={"action":count(row[m["event"]]),"period":count(row[m["period"]]),"home":count(row[m["home"]]),"away":count(row[m["away"]])}
                key=(gid,item["action"])
            require(key not in seen,"Duplicate key")
            seen.add(key);games[gid].append(item)
        except (ValueError,TypeError,KeyError) as exc:
            errors[gid].append(str(exc)[:180])
    for gid in errors:games.pop(gid,None)
    return games,errors

def summaries(kind,games,errors):
    out={};bad=dict(errors)
    for gid,rows in games.items():
        try:
            if kind=="team":
                require(len(rows)==2 and len({r["team"] for r in rows})==2 and len({r["date"] for r in rows})==1 and rows[0]["points"]!=rows[1]["points"],"Incomplete or tied final team pair")
                out[gid]={"date":rows[0]["date"],"scores":{r["team"]:r["points"] for r in rows}}
            elif kind=="player":
                by=defaultdict(lambda:{"points":0,"seconds":0,"players":0})
                for r in rows:
                    t=by[r["team"]];t["points"]+=r["points"];t["seconds"]+=r["seconds"];t["players"]+=1
                require(len(by)==2,"Missing player side")
                out[gid]={"teams":dict(by)}
            elif kind=="rotation":
                by=defaultdict(list)
                for r in rows:by[r["team"]].append(r)
                require(len(by)==2,"Missing rotation side")
                lengths=[]
                for team,stints in by.items():
                    changes=defaultdict(int);players=defaultdict(list)
                    for s in stints:
                        a,b=s["start"],s["end"];players[s["player"]].append((a,b))
                        if a<b:changes[a]+=1;changes[b]-=1
                    for seq in players.values():
                        seq.sort();require(all(a[1]<=b[0] for a,b in zip(seq,seq[1:])),"Overlapping stints")
                    active=0;last=0
                    for t,d in sorted(changes.items()):
                        if t>last:require(active==5,"Rotation not five players")
                        active+=d;last=t
                    require(active==0 and last>=2880 and (last-2880)%300==0,"Incomplete rotation")
                    lengths.append(last)
                require(lengths[0]==lengths[1],"Rotation duration mismatch")
                out[gid]={"stints":len(rows),"game_seconds":lengths[0]}
            else:
                rows=sorted(rows,key=lambda r:r["action"])
                require(rows[0]["period"]==1 and rows[-1]["period"]>=4,"Incomplete period span")
                require(all(a["period"]<=b["period"] and a["home"]<=b["home"] and a["away"]<=b["away"] for a,b in zip(rows,rows[1:])),"Event order/score reversal")
                out[gid]={"events":len(rows),"last_period":rows[-1]["period"],"last_score":{"home":rows[-1]["home"],"away":rows[-1]["away"]},"coverage":"observed sequence, not certified complete PBP"}
        except (ValueError,TypeError,KeyError) as exc:bad[gid]=[str(exc)[:180]]
    return out,bad

def reconcile(assets):
    # Same NBA namespace only. ESPN requires a reviewed crosswalk, not matching by integer id.
    team_sources=[a for a in assets if a.get("kind")=="team" and a.get("games")]
    keys=sorted({(a["namespace"],gid) for a in team_sources for gid in a["games"]})
    output={}
    for ns,gid in keys:
        candidates=[(a["asset_id"],a["games"][gid]) for a in team_sources if a["namespace"]==ns and gid in a["games"]]
        base=candidates[0][1];conflicts=[];checks=[]
        for aid,row in candidates[1:]:
            if row!=base:conflicts.append(aid)
        for a in assets:
            if a.get("namespace")!=ns or a.get("kind")!="player" or gid not in a.get("games",{}):continue
            teams=a["games"][gid]["teams"]
            if set(teams)!=set(base["scores"]) or any(t["points"]!=base["scores"][k] for k,t in teams.items()):
                conflicts.append(a["asset_id"]);continue
            durations=[t["seconds"] for t in teams.values()]
            # 5*48 minutes plus 5*5 per overtime, tolerate reported rounding only.
            ot=round((durations[0]-14400)/1500)
            if ot<0 or any(abs(x-(14400+1500*ot))>10 for x in durations):
                conflicts.append(a["asset_id"]);continue
            checks.append(a["asset_id"])
        output[ns+":"+gid]={"date":base["date"],"scores":base["scores"],"team_sources":[a for a,_ in candidates],"player_box_reconciled":checks,"conflicts":sorted(set(conflicts)),"status":"quarantined" if conflicts else "arithmetic_consistent_research_only"}
    return output

def fetch_approved(reg,asset,spec,at,limits):
    approval=approved_asset(reg,asset,at) # before any payload/network access
    meta=locate(reg,asset);url=meta["url"]
    require(url.endswith(".parquet"),"Only parquet supported")
    cap=limits["max_bytes"]
    req=urllib.request.Request(url,headers={"User-Agent":"NBA-Free-Research/1.6"})
    with urllib.request.urlopen(req,timeout=30) as response:raw=response.read(cap+1)
    require(len(raw)<=cap,"Download exceeds cap")
    sha=hashlib.sha256(raw).hexdigest()
    require(not meta.get("bytes") or int(meta["bytes"])==len(raw),"Size mismatch")
    require(not meta.get("publisher_digest") or meta["publisher_digest"]=="sha256:"+sha,"Digest mismatch")
    import pyarrow.parquet as pq
    p=pq.ParquetFile(io.BytesIO(raw))
    require(0<p.metadata.num_rows<=limits["max_rows"],"Row cap or empty dataset")
    ns=limits["providers"][asset["provider"]]["namespace"]
    record={"asset_id":asset["id"],"namespace":ns,"kind":spec["kind"],"retrieved_at_utc":now(),"source":meta,"sha256":sha,"rows":p.metadata.num_rows,"columns":p.schema_arrow.names,"approval":approval}
    if spec["kind"]=="schema_pending":
        record["status"]="schema_verified_mapping_pending";return record
    cols=list(spec["mapping"].values())
    require(set(cols)<=set(p.schema_arrow.names),"Configured columns absent")
    from zoneinfo import ZoneInfo
    cutoff=utc(at).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    groups,errors=normalize(p.read(columns=cols).to_pylist(),spec,ns,cutoff)
    games,bad=summaries(spec["kind"],groups,errors)
    record.update(status="staged_research_summary",games=games,quarantined_games=bad,cutoff_date_exclusive=cutoff)
    return record

def run(reg,config,inventory,previous,at,fetch=fetch_approved):
    assets=[];meta={x["id"]:x for x in inventory.get("assets",[])}
    old={x["asset_id"]:x for x in previous.get("assets",[])}
    for asset in reg["assets"]:
        aid=asset["id"]
        if aid not in config["assets"]:continue
        spec=config["assets"][aid];base={"asset_id":aid,"kind":spec["kind"],"namespace":config["providers"][asset["provider"]]["namespace"],"metadata_status":meta.get(aid,{}).get("status","unknown")}
        try:approval=approved_asset(reg,asset,at)
        except (ValueError,TypeError,KeyError) as exc:
            assets.append(dict(base,status="permission_pending",reason=str(exc)[:180]));continue
        current=meta.get(aid,{});prior=old.get(aid,{})
        digest=current.get("publisher_digest")
        # Only a cryptographic publisher digest is sufficient to reuse a previously verified payload.
        if digest and prior.get("sha256") and digest=="sha256:"+prior["sha256"] and prior.get("approval")==approval and prior.get("status") in ("staged_research_summary","schema_verified_mapping_pending") and prior.get("mapping")==spec and prior.get("cutoff_date_exclusive")==utc(at).astimezone(__import__("zoneinfo").ZoneInfo("America/New_York")).date().isoformat():
            assets.append(dict(prior,metadata_status=base["metadata_status"],reuse="unchanged_digest_original_retrieval_retained"));continue
        try:assets.append(dict(base,**{k:v for k,v in fetch(reg,asset,spec,at,config).items() if k not in base},mapping=spec))
        except Exception as exc:
            assets.append(dict(base,status="fetch_or_validation_failed",reason=str(exc)[:240],previous_verified_sha256=prior.get("sha256")))
    games=reconcile(assets)
    return {"version":config["version"],"checked_at_utc":at,"mode":"approved_free_research_staging","assets":assets,"game_checks":games,"summary":{"configured_assets":len(assets),"staged_assets":sum(a["status"]=="staged_research_summary" for a in assets),"permission_pending":sum(a["status"]=="permission_pending" for a in assets),"schema_mapping_pending":sum(a["status"]=="schema_verified_mapping_pending" for a in assets),"reconciled_game_keys":sum(g["status"]!="quarantined" for g in games.values()),"quarantined_game_keys":sum(g["status"]=="quarantined" for g in games.values()),"production_imports":0},"limitations":["No formal result or packet promotion; same NBA upstream mirrors are not independent evidence.","Date-only team records exclude current US date; staged data must not be backdated.","No verified permission means no statistical payload download. ESPN IDs remain separate."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=PROJECT);a=p.parse_args();root=a.root
    path=root/"reports/warehouse/free_source_engine.json"
    report=run(read(root/"config/source_candidates.json"),read(root/"config/free_source_engine.json"),read(root/"reports/warehouse/source_inventory.json"),read(path) if path.exists() else {},now())
    path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(".tmp");tmp.write_bytes(encode(report));tmp.replace(path)
    print(json.dumps(report["summary"]))
if __name__=="__main__":main()
