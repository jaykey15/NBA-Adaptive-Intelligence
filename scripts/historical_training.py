"""Private historical facts lane, independent of prospective official ledger.
One pinned public facts coverage audit; licensed source access only after explicit scope approval.
"""
import argparse,csv,hashlib,io,json,math,os,tarfile,time,urllib.request,urllib.parse,urllib.error
from collections import Counter,defaultdict
from datetime import date,timedelta
from pathlib import Path
from statistics import NormalDist,fmean
from records import PROJECT,POLICY,encode,read,require,now,utc
from quantitative import fit_ridge,predict_ridge,save
from evaluation import loss,paired_delta
TEAMS=set(POLICY["teams"])
ALIASES={"BRK":"BKN","CHO":"CHA","PHO":"PHX","GS":"GSW","NO":"NOP","NY":"NYK","SA":"SAS","UTAH":"UTA","WSH":"WAS"}
def team(x):
    t=ALIASES.get(str(x).upper(),str(x).upper())
    require(t in TEAMS,"Unmapped team")
    return t

# Exact NBA IDs and source-declared BBR slugs; no venue/name-prefix guessing.
NBA_ID={str(1610612737+i):v for i,v in enumerate("ATL BOS CLE NOP CHI DAL DEN GSW HOU LAC LAL MIA MIL MIN BKN NYK ORL IND PHI PHX POR SAC SAS OKC TOR UTA MEM WAS DET CHA".split())}
def ege_team_map(rows):
    ids={};conflicts=0
    for x in rows:
        ident=str(x["team_id"]);candidates=set()
        for v in (x.get("abbreviation"),x.get("bbref_slug")):
            try:candidates.add(team(v))
            except (ValueError,TypeError):pass
        n=str(x.get("nba_stats_team_id") or "")
        if n in NBA_ID:candidates.add(NBA_ID[n])
        if ident.startswith("t_nba_") and ident[6:] in NBA_ID:candidates.add(NBA_ID[ident[6:]])
        if len(candidates)==1:
            v=next(iter(candidates))
            if ident in ids and ids[ident]!=v:raise ValueError("Conflicting exact EGE team identity")
            ids[ident]=v
        elif len(candidates)>1:conflicts+=1
    return ids,conflicts

def ege_resolve(ident,ids):
    k=str(ident)
    if k in ids:return ids[k]
    if k.startswith("t_nba_") and k[6:] in NBA_ID:return NBA_ID[k[6:]]
    raise ValueError("Unresolved exact EGE team identity")

def sha(raw):return hashlib.sha256(raw).hexdigest()
def season_label(y):return str(y)+"-"+str(y+1)[-2:]
def integer(x):
    if isinstance(x,str):
        require(x.isdigit(),"Noninteger source count");x=int(x)
    require(type(x) is int and x>=0,"Invalid integer count");return x
def game(gid,y,day,h,a,hp,ap):
    d=date.fromisoformat(str(day)[:10]);h,a=team(h),team(a);hp,ap=integer(hp),integer(ap)
    require(d.year in (y,y+1) and date(y,9,1)<=d<date(y+1,7,1),"Date outside season")
    require(h!=a and hp>0 and ap>0 and hp!=ap,"Invalid final result")
    require(bool(str(gid).strip()),"Missing source ID")
    return {"source_id":str(gid),"season":y,"date":d.isoformat(),"home":h,"away":a,"home_score":hp,"away_score":ap}

def audit(games,y,cfg):
    c=Counter();days=Counter();ids=set();keys=set();errors=[]
    for g in games:
        if g["season"]!=y:errors.append("wrong_season");continue
        k=(g["date"],*sorted((g["home"],g["away"])))
        if g["source_id"] in ids or k in keys:errors.append("duplicate_id_or_fixture")
        ids.add(g["source_id"]);keys.add(k)
        for t in (g["home"],g["away"]):c[t]+=1;days[g["date"],t]+=1
    if any(n>1 for n in days.values()):errors.append("team_twice_same_date")
    complete=(len(games)==cfg["expected_games"] and set(c)==TEAMS and all(c[t]==cfg["expected_team_games"] for t in TEAMS) and not errors)
    return {"season":y,"games":len(games),"expected":cfg["expected_games"],"team_counts":{t:c[t] for t in sorted(TEAMS)},
            "teams":len(c),"min_date":min((g["date"] for g in games),default=None),"max_date":max((g["date"] for g in games),default=None),
            "complete":complete,"errors":dict(Counter(errors)),"note":"Complete means counts, identities and same-day uniqueness; external score accuracy is a separate check."}

def approved(source,at,scope):
    a=source.get("approval") or {}
    return bool(a.get("status")=="approved" and a.get("scope")==scope and a.get("permission_reference") and a.get("upstream_review_reference") and a.get("approved_at_utc") and utc(a["approved_at_utc"])<=utc(at) and (not a.get("expires_at_utc") or utc(at)<utc(a["expires_at_utc"])))

def request(url,cap,headers=None):
    req=urllib.request.Request(url,headers={"User-Agent":"Private-NBA-Historical-Research/1.7",**(headers or {})})
    with urllib.request.urlopen(req,timeout=30) as r:
        raw=r.read(cap+1)
    require(len(raw)<=cap,"Payload exceeds bounded size");return raw

def ege_audit(cfg,at,download=request):
    s=cfg["sources"]["ege"];out={"source":s["url"],"scope":s["scope"],"license":s["license"],"checked_at_utc":at,"status":"failed","season_coverage":{}}
    try:
        raw=download(s["url"],s["bytes"])
        require(len(raw)==s["bytes"] and sha(raw)==s["sha256"],"Pinned release checksum/size mismatch")
        import pyarrow.parquet as pq
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as arc:
            members=arc.getmembers()
            def table(name,cols):
                matches=[m for m in members if m.name.split("/")[-1]==name and m.isfile()]
                require(len(matches)==1 and 0<matches[0].size<=s["max_member_bytes"],"Missing, ambiguous or oversized member "+name)
                p=pq.ParquetFile(io.BytesIO(arc.extractfile(matches[0]).read(s["max_member_bytes"]+1)))
                require(set(cols)<=set(p.schema_arrow.names) and p.metadata.num_rows<=100000,"Unrecognized table")
                return p.read(columns=cols).to_pylist()
            teams=table("teams.parquet",["team_id","abbreviation","bbref_slug","nba_stats_team_id"])
            ids,conflicts=ege_team_map(teams)
            rows=table("games.parquet",["game_id","game_date","season_id","game_type","home_team_id","away_team_id","home_score","away_score"])
        by=defaultdict(list);rejected=Counter();types=Counter();reject_reasons=defaultdict(Counter)
        labels={season_label(y):y for y in cfg["seasons"]}
        for x in rows:
            y=labels.get(x["season_id"])
            if y is None:continue
            types[str(y)+"/"+str(x["game_type"])]+=1
            if x["game_type"]!="regular":continue
            try:by[y].append(game(x["game_id"],y,x["game_date"],ege_resolve(x["home_team_id"],ids),ege_resolve(x["away_team_id"],ids),x["home_score"],x["away_score"]))
            except (ValueError,KeyError,TypeError) as exc:
                rejected[y]+=1;reject_reasons[y][str(exc)[:80]]+=1
        for y in cfg["seasons"]:
            a=audit(by[y],y,cfg);a["source_regular_rows"]=types[str(y)+"/regular"];a["rejected_rows"]=rejected[y];a["reject_reasons"]=dict(reject_reasons[y]);a["complete"]=a["complete"] and not rejected[y];out["season_coverage"][str(y)]=a
        out.update(status="coverage_audited",sha256=sha(raw),release_rows=len(rows),team_mapping_count=len(ids),conflicting_team_mappings=conflicts,game_types=dict(types),
                   usable_training_rows=0,raw_rows_persisted=0)
    except Exception as exc:out["reason"]=str(exc)[:220]
    return out

def bdl_game(x,y):
    require(x.get("season")==y,"Wrong source season")
    require(x.get("status_state","final" if str(x.get("status","")).lower()=="final" else "unknown")=="final" and str(x.get("status","")).lower()=="final","Not final")
    require(x.get("postseason") is False and not x.get("postponed",False),"Postseason or postponed")
    require(str(x.get("ist_stage","")).lower()!="championship","Cup championship excluded")
    gid=integer(x["id"])
    return game("bdl:"+str(gid),y,x["date"],x["home_team"]["abbreviation"],x["visitor_team"]["abbreviation"],x["home_team_score"],x["visitor_team_score"])

def bdl_fetch(y,s,key,download=request,sleep=time.sleep):
    # Regular and NBA Cup group/knockout counts; union by exact ID, exclude final.
    seen={};excluded=Counter();pages=0
    kinds=["regular"]+(["ist"] if y>=2023 else [])
    for kind in kinds:
        cursor=None;used=set()
        for _ in range(s["max_pages_per_query"]):
            q={"seasons[]":y,"season_type":kind,"per_page":s["per_page"]}
            if cursor is not None:q["cursor"]=cursor
            if pages:sleep(s["request_interval_seconds"])
            raw=download(s["endpoint"]+"?"+urllib.parse.urlencode(q),4000000,{"Authorization":key})
            d=json.loads(raw);pages+=1
            require(isinstance(d["data"],list) and len(d["data"])<=s["per_page"],"Invalid pagination")
            for x in d["data"]:
                if str(x.get("ist_stage","")).lower()=="championship":excluded["cup_final"]+=1;continue
                if str(x.get("status","")).lower()!="final":excluded["nonfinal"]+=1;continue
                g=bdl_game(x,y);k=g["source_id"]
                require(k not in seen or seen[k]==g,"Conflicting provider game")
                if k in seen:excluded["duplicate_identical"]+=1
                seen[k]=g
            nxt=d.get("meta",{}).get("next_cursor")
            if nxt is None:break
            require(str(nxt) not in used,"Pagination cursor loop")
            used.add(str(nxt));cursor=nxt
        else:raise ValueError("Pagination incomplete")
    return sorted(seen.values(),key=lambda g:(g["date"],g["source_id"])),{"pages":pages,"excluded":dict(excluded)}

def boxscore_parse(raw,y,cfg):
    s=cfg["sources"]["boxscorelab"]
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    require(set(s["fields"])<=set(reader.fieldnames or []),"BoxScore Lab header mismatch")
    by=defaultdict(list)
    for x in reader:
        require(x["season"]==season_label(y),"Wrong BoxScore Lab season")
        t,o=team(x["team"]),team(x["opponent"]);d=date.fromisoformat(x["game_date"][:10]).isoformat()
        k=(d,*sorted((t,o)));home=x["home"].strip().lower()
        require(home in ("true","false","1","0","yes","no"),"Unknown home flag")
        pts,opp=integer(x["points"]),integer(x["opponent_points"])
        counts={k:integer(x[k]) for k in s["fields"][7:]}
        require(counts["field_goals_made"]<=counts["field_goal_attempts"] and counts["three_point_makes"]<=counts["three_point_attempts"] and counts["free_throws_made"]<=counts["free_throw_attempts"],"Shooting arithmetic")
        require(2*counts["field_goals_made"]+counts["three_point_makes"]+counts["free_throws_made"]==pts,"Points arithmetic")
        by[k].append({"team":t,"opponent":o,"home":home in ("true","1","yes"),"pts":pts,"opp":opp,"counts":counts})
    games=[];stats={}
    for k,pair in by.items():
        require(len(pair)==2 and sum(x["home"] for x in pair)==1,"Unpaired or ambiguous fixture")
        h,a=sorted(pair,key=lambda x:not x["home"])
        require(h["team"]==a["opponent"] and a["team"]==h["opponent"] and h["pts"]==a["opp"] and a["pts"]==h["opp"],"Team/opponent score conflict")
        g=game("bsl:"+":".join(k),y,k[0],h["team"],a["team"],h["pts"],a["pts"])
        games.append(g);stats[g["source_id"]]={"home":h["counts"],"away":a["counts"]}
    return games,stats

def key(g):return (g["season"],g["date"],g["home"],g["away"])
def reconcile(left,right):
    a={key(g):g for g in left};b={key(g):g for g in right};common=a.keys()&b.keys()
    wrong=[k for k in sorted(common) if (a[k]["home_score"],a[k]["away_score"])!=(b[k]["home_score"],b[k]["away_score"])]
    return {"matched":len(common),"left_only":len(a.keys()-b.keys()),"right_only":len(b.keys()-a.keys()),"score_conflicts":len(wrong)}

def feature_rows(games,cfg):
    """Date-only conservative replay: all same-date features generated before ANY same-date updates.
    Season reset/regression fixed before training. No retrospective actual injury/availability.
    """
    c=cfg["model"];rating=defaultdict(lambda:c["elo_initial"]);history=defaultdict(list);last={};by=defaultdict(list)
    for g in games:by[g["season"],g["date"]].append(g)
    rows=[];previous=None
    for (y,d),gs in sorted(by.items()):
        if previous is not None and y!=previous:
            rating=defaultdict(lambda:c["elo_initial"],{t:c["elo_initial"]+(v-c["elo_initial"])*(1-c["season_regression"]) for t,v in rating.items()})
            history=defaultdict(list);last={}
        previous=y;updates=[]
        for g in sorted(gs,key=lambda x:x["source_id"]):
            h,a=g["home"],g["away"];hp,ap=g["home_score"],g["away_score"]
            venue_known=g.get("venue_known",True)
            logit=(rating[h]-rating[a]+c["elo_home"])*math.log(10)/400
            p=1/(1+math.exp(-logit));mh,ma=history[h][-10:],history[a][-10:]
            if venue_known and min(len(mh),len(ma))>=cfg["minimum_prior_team_games"]:
                day=date.fromisoformat(d)
                rest=lambda t:min(7,(day-date.fromisoformat(last[t])).days-1)
                x=[logit,(fmean(v[0] for v in mh)-fmean(v[0] for v in ma))/10,
                   (fmean(v[1] for v in mh+ma)-220)/20,(rest(h)-rest(a))/3]
                rows.append({"game_id":g["source_id"],"season":y,"date":d,"x":x,"elo_probability":p,"margin":hp-ap,"total":hp+ap,"home_win":int(hp>ap)})
            # Unknown venue: no oriented label and no assumed venue-specific Elo update.
            updates.append((h,a,c["elo_k"]*(int(hp>ap)-p) if venue_known else 0.,hp,ap))
        for h,a,delta,hp,ap in updates:
            rating[h]+=delta;rating[a]-=delta
            history[h].append((hp-ap,hp+ap));history[a].append((ap-hp,hp+ap));last[h]=d;last[a]=d
    return rows

def compare_models(rows,cfg):
    splits={k:[x for x in rows if x["season"] in ys] for k,ys in cfg["splits"].items()}
    report={"split_n":{k:len(v) for k,v in splits.items()},"active":False,"status":"insufficient","feature_names":["elo_logit","recent_margin_difference_scaled","recent_total_scaled","rest_difference_scaled"]}
    if min(map(len,splits.values()))<20:return report
    tr=splits["train"];va=splits["validation"];te=splits["test"];lam=cfg["model"]["ridge_lambda"];sd=cfg["model"]["probability_sd"]
    co={k:fit_ridge(tr,k,lam) for k in ("margin","total")};home_rate=fmean(x["home_win"] for x in tr)
    naive_m=fmean(x["margin"] for x in tr);naive_t=fmean(x["total"] for x in tr)
    def score(seq):
        out={};paired=[]
        for name in ("fixed50","train_home_rate","elo","ridge"):
            cards=[]
            for x in seq:
                m=predict_ridge(co["margin"],x["x"]) if name=="ridge" else naive_m if name=="train_home_rate" else None
                t=predict_ridge(co["total"],x["x"]) if name=="ridge" else naive_t if name=="train_home_rate" else None
                p={"fixed50":.5,"train_home_rate":home_rate,"elo":x["elo_probability"],"ridge":NormalDist().cdf(predict_ridge(co["margin"],x["x"])/sd)}[name]
                y=x["home_win"];b=(p-y)**2
                cards.append({"brier":b,"log_loss":loss(p,y),"accuracy":None if p==.5 else int((p>.5)==bool(y)),"margin_mae":abs(m-x["margin"]) if m is not None else None,"total_mae":abs(t-x["total"]) if t is not None else None})
                if name=="ridge":paired.append((x["date"],b-(x["elo_probability"]-y)**2))
            out[name]={"n":len(cards),**{k:fmean(v) if (v:=[c[k] for c in cards if c[k] is not None]) else None for k in cards[0]}}
        return {"metrics":out,"ridge_minus_elo_brier":paired_delta(paired)}
    return dict(report,status="historical_exploratory_complete",coefficients=co,validation=score(va),test=score(te),
                notes=["Fixed parameters; no tuning on test; historical reconstructed date-only availability is not prospective evidence.","No injury, lineup, tracking or genuine causal effect inference.","No automatic deployment."])

def snapshot_path(root,provider,y,content):
    raw=encode(content);p=root/"warehouse/historical"/provider/str(y)/(sha(raw)+".json");save(p,content,True)
    return p.relative_to(root).as_posix()

def run(root=PROJECT,at=None):
    at=at or now();cfg=read(root/"config/historical_training.json")
    report={"version":cfg["version"],"checked_at_utc":at,"mode":cfg["mode"],"splits":cfg["splits"],"target_games":len(cfg["seasons"])*cfg["expected_games"],"sources":{},"training":{"status":"blocked_no_complete_authorized_dataset","active":False,"n":0}}
    ege=ege_audit(cfg,at);report["sources"]["ege"]=ege
    b=cfg["sources"]["bdl"];bs=cfg["sources"]["boxscorelab"]
    keysecret=os.getenv(b["key_secret"]);enabled=os.getenv(b["enable_variable"])=="true"
    bdl={"status":"blocked","key_present":bool(keysecret),"enabled":enabled,"scope_approved":approved(b,at,"historical_final_score_facts_private_model_training"),"seasons":{}}
    report["sources"]["bdl"]=bdl
    data={};bsl_data={}
    if enabled and keysecret and bdl["scope_approved"]:
        for y in cfg["seasons"]:
            try:
                # Completed seasons are immutable content-addressed research snapshots; no repeat request when an approved snapshot exists.
                paths=sorted((root/"warehouse/historical/bdl"/str(y)).glob("*.json"))
                if paths:
                    require(len(paths)==1,"Multiple historical versions need explicit selection")
                    p=paths[0];old=read(p);require(sha(p.read_bytes())==p.stem and old["approval"]==b["approval"] and old["source"]==b["endpoint"],"Historical receipt mismatch")
                    games=old["games"];meta={"reused":True}
                else:
                    games,meta=bdl_fetch(y,b,keysecret)
                a=audit(games,y,cfg);a.update(meta)
                if a["complete"]:
                    if not paths:
                        content={"provider":"bdl","source":b["endpoint"],"retrieved_at_utc":now(),"approval":b["approval"],"season":y,"games":games}
                        a["path"]=snapshot_path(root,"bdl",y,content)
                    else:a["path"]=p.relative_to(root).as_posix()
                    data[y]=games
                bdl["seasons"][str(y)]=a
            except Exception as exc:bdl["seasons"][str(y)]={"complete":False,"error_type":type(exc).__name__,"http_status":getattr(exc,"code",None)}
            # Limit the total request rate across seasons as well.
            time.sleep(b["request_interval_seconds"])
        bdl["status"]="complete" if len(data)==len(cfg["seasons"]) else "incomplete"
    else:bdl["reasons"]=[x for x,fail in (("free_api_key_missing",not keysecret),("activation_required",not enabled),("scope_review_required",not bdl["scope_approved"])) if fail]
    box={"status":"scope_review_required","publisher_license":bs["publisher_license"],"seasons":{},"scope_approved":approved(bs,at,"historical_team_box_private_model_training")}
    report["sources"]["boxscorelab"]=box
    for y in bs["seasons"]:
        url=bs["template"].format(season=season_label(y));meta={"url":url}
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Private-NBA-Historical-Research/1.7"},method="HEAD")
            with urllib.request.urlopen(req,timeout=20) as res:meta.update(http_status=res.status,content_length=res.headers.get("Content-Length"))
        except Exception as exc:meta.update(metadata_error=type(exc).__name__)
        if box["scope_approved"]:
            try:
                raw=request(url,bs["max_bytes"]);games,stats=boxscore_parse(raw,y,cfg);a=audit(games,y,cfg)
                meta.update(a,sha256=sha(raw))
                if a["complete"]:
                    if y in data:
                        check=reconcile(data[y],games);meta["bdl_reconciliation"]=check
                        require(check["score_conflicts"]==check["left_only"]==check["right_only"]==0,"Source mismatch")
                    content={"provider":"boxscorelab","source":url,"retrieved_at_utc":now(),"approval":bs["approval"],"season":y,"games":games,"team_counts":stats,"attribution":"BoxScore Lab, boxscorelab.com, CC BY 4.0; NBA Stats upstream"}
                    meta["path"]=snapshot_path(root,"boxscorelab",y,content);bsl_data[y]=games
            except Exception as exc:meta.update(complete=False,reason=str(exc)[:140])
        box["seasons"][str(y)]=meta
    if box["scope_approved"]:box["status"]="complete" if len(bsl_data)==len(bs["seasons"]) else "incomplete"
    # The fixed five-season protocol is not replaced by a partial or mixed dataset.
    report["admitted_history_games"]=sum(map(len,data.values()))
    if len(data)==len(cfg["seasons"]):
        games=[g for y in cfg["seasons"] for g in data[y]];rows=feature_rows(games,cfg)
        report["training"]=dict(compare_models(rows,cfg),n=len(rows))
        report["historical_dataset"]={"source":"bdl","season_paths":{str(y):bdl["seasons"][str(y)]["path"] for y in data}}
    report["limitations"]=["EGE is a pinned coverage audit only; no training rows from it.","BoxScore Lab HEAD is metadata only unless approved.","No existing snapshot aggregates repurposed as historical rows; no retrospective pregame entries.","No paid endpoints; no credentials written or logged."]
    save(root/"reports/historical/latest.json",report)
    print(json.dumps({"target":report["target_games"],"admitted":report["admitted_history_games"],"training":report["training"]["status"],"ege":ege["status"],"ege_counts":{k:v["games"] for k,v in ege["season_coverage"].items()},"bdl":bdl["status"],"bdl_reasons":bdl.get("reasons"),"boxscorelab":box["status"]},ensure_ascii=False))
    return report

if __name__=="__main__":run()
