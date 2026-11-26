"""Aggregate structural diagnostics only; no raw player rows or identifiers retained."""
from collections import Counter
import re
from player_quality_v190 import load_asset,seconds
from records import read,require

def study(games,root,prior):
    cfg=read(root/"config/player_scope_v190.json");prior=read(root/"reports/quantitative/player_quality_v190_retry1.json")
    require(prior["status"]=="player_quality_audit_complete","First audit required")
    require(prior["player_audit"]["canonical_player_digest"],"Prior data digests missing")
    out={"status":"minute_format_diagnostic_complete","partitions":[],"raw_rows_persisted":0,"training":{"status":"blocked"}}
    for a in cfg["assets"]:
        if a["kind"]!="player_boxscores":continue
        rows,rec=load_asset(a,cfg);bad=Counter();shape=Counter();comments=Counter()
        for x in rows:
            if not str(x["game_id"]).zfill(10).startswith("002"):continue
            try:seconds(x["minutes"])
            except ValueError:
                # Only aggregate format distribution; bounded representative minute strings, no player data.
                s=str(x["minutes"]);shape[re.sub(r"\d","D",s)]+=1
                if len(s)<=20 and re.fullmatch(r"[0-9.:PTMS H]+",s):bad[s]+=1
                comments["comment_present" if x["comment"] else "no_comment"]+=1
        out["partitions"].append({"season":a["season"],"sha256":a["sha256"],"format_shapes":dict(shape),
             "common_minute_strings":dict(bad.most_common(8)),"comment_distribution":dict(comments)})
    return out
