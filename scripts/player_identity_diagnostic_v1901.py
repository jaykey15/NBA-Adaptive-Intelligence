"""Targeted remaining alias diagnostics; public identity data processed in memory."""
import copy,re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from records import read,require
from player_admission_v1901 import parse,clean,match_identity
from player_final_reconcile_v1901 import pdf,jersey
from player_quality_v190 import load_asset

def edit(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        v=[i]
        for j,y in enumerate(b,1):v.append(min(v[-1]+1,d[j]+1,d[j-1]+(x!=y)))
        d=v
    return d[-1]

def study(games,root,parent):
    cfg=copy.deepcopy(read(root/"config/player_scope_v190.json"));pol=read(root/"config/player_admission_v1901.json")
    for k,v in pol["additional_identity_columns"].items():cfg["columns"][k]+=v
    idx={g["id"]:g for g in games};rows={k:{} for k in cfg["columns"]};groups={k:{} for k in cfg["columns"]};names={k:{} for k in cfg["columns"]}
    for a in cfg["assets"]:
        raw,_=load_asset(a,cfg);rr,gg,q,nn,_=parse(raw,a["kind"],a["season"],idx);require(not q["errors"],"Parse regression")
        rows[a["kind"]].update(rr);groups[a["kind"]].update(gg);names[a["kind"]].update(nn)
    logs=rows["player_game_logs"];boxes=rows["player_boxscores"];bg=groups["player_boxscores"];bn=names["player_boxscores"];ln=names["player_game_logs"]
    prior=read(root/"reports/quantitative/player_admission_v1901.json")["player_audit"]
    failed=[r for r in prior["official_sample"] if r["counts"].get("identity_unmatched_or_ambiguous",0)>0]
    def diag(r):
        g=idx[r["id"]];ls,sha,_,_=pdf(r,g);out=[]
        for t,v in ls.items():
            c=[q for q in bg[g["id"],t] if q["active"]]
            for z in v:
                if len(match_identity(z,c,bn,ln))==1:continue
                p=[q for q in c if q["counts"][:-1]==z[3][:-1] and abs(q["seconds"]-z[2])<=1]
                a={"team":t,"official_jersey_present":z[1] is not None,"unique_count_time_fingerprint":len(p)==1,"fingerprint_candidates":len(p)}
                if len(p)==1:
                    q=p[0];k=q["key"];n=bn[k];o=z[0];full=clean(n["name"]);log=clean(ln.get(k,{}).get("name",""));fam=clean(n["family"])
                    suffix=lambda v:re.sub(r"(?:jr|sr|iii|ii|iv)$","",v)
                    a.update(source_jersey_present=jersey(n["jersey"]) is not None,jersey_same=jersey(n["jersey"])==jersey(z[1]),
                        box_log_name_equal=full==log,source_family_suffix_match=bool(fam and (o.endswith(fam) or suffix(o).endswith(suffix(fam)))),
                        official_equals_suffix_stripped=suffix(o)==suffix(full) or suffix(o)==suffix(log),
                        official_endswith_full=o.endswith(full) or o.endswith(log),official_startswith_full=o.startswith(full) or o.startswith(log),
                        official_equals_short=o==clean(n["short"]),edit_distance=min(edit(o,full),edit(o,log)),official_chars=len(o),source_chars=len(full),
                        source_same_counts=k in logs and logs[k]["counts"][:-1]==q["counts"][:-1])
                out.append(a)
        return {"id":g["id"],"details":out,"pdf_sha256":sha}
    with ThreadPoolExecutor(max_workers=3) as pool:details=list(pool.map(diag,failed))
    gid="0022200140";g=idx[gid];k=next(k for k in logs if k[0]==gid and k not in boxes)
    d=g["day"].replace("-","");url=f'https://statsdmz.nba.com/pdfs/{d}/{d}_{g["away"]}{g["home"]}.pdf'
    ls,sha,a,b=pdf({"source_url":url},g);nm=clean(ln[k]["name"])
    # Report only aggregate evidence for exact normalized full-name substring and
    # zero-minute/absence category; no player names, IDs, or raw text persisted.
    def find(txt):
        hits=[line for line in txt.splitlines() if nm and nm in clean(line)]
        return {"name_occurrences":len(hits),"dnp_or_inactive":sum(bool(re.search(r"DNP|DND|NWT|Inactive|Did Not Play",x,re.I)) for x in hits),"zero_minutes":sum(bool(re.search(r"\b0:00\b",x)) for x in hits)}
    zero={"game_id":gid,"pdf_sha256":sha,"source_url":url,"extractors":[find(a),find(b)],"log_all_counts_zero":not any(logs[k]["counts"]),"log_minutes_zero":logs[k]["seconds"]==0,"box_row_absent":True}
    return {"status":"remaining_identity_diagnostic_complete","alias_details":details,"zero_exposure":zero,"raw_rows_persisted":0,"training":{"status":"blocked"}}
