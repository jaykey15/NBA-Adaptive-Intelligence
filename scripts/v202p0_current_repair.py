"""Reconcile only the two current snapshot exceptions; no historical replay/refit."""
import json
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
import v202p0_inference_readiness as prior
from historical_training import team

REPORT=PROJECT/"reports/quantitative/v202p0_current_repair.json"
def corrected_rows(rows,policy):
    out=[dict(x) for x in rows];changed=[]
    for fix in policy["repairs"]:
        group=[x for x in out if str(x["game_id"]).zfill(10)==fix["id"]]
        require(len(group)==2,"repair pair size")
        by={team(x["team_abbreviation"]):x for x in group}
        require(set(by)=={fix["away"],fix["home"]},"repair team identity")
        for t,x in by.items():
            require(str(x["game_date"])[:10]==fix["day"] and x["min"]==fix["original_minutes"][t] and x["pts"]==fix["points"][t],"repair precondition")
        if fix["neutral"]:
            by[fix["away"]]["matchup"]=fix["away"]+" @ "+fix["home"]
            by[fix["home"]]["matchup"]=fix["home"]+" vs. "+fix["away"]
        else:
            by["DEN"]["min"]=fix["replacement_minutes"]
        changed.append(fix["id"])
    return out,changed

def run():
    c=read(PROJECT/"config/v202p0_inference_scope.json")
    p=read(PROJECT/"config/v202p0_current_repairs.json")
    require(blob_sha(PROJECT/p["parent_report"])==p["parent_blob"],"diagnostic pin changed")
    require(all(blob_sha(PROJECT/k)==v for k,v in c["pins"].items()),"scope pin changed")
    require(not(p["training"] or p["production"]),"isolation")
    original=prior.parse_rows;changes=[]
    def parse(rows,y):
        fixed,ids=corrected_rows(rows,p);changes.extend(ids)
        return original(fixed,y)
    prior.parse_rows=parse
    try:result=prior.input_snapshot(c)
    finally:prior.parse_rows=original
    require(set(changes)=={x["id"] for x in p["repairs"]},"repair application")
    return {"version":p["version"],"checked_at_utc":now(),"status":"corrected_snapshot_diagnostic_complete","corrections":changes,"snapshot":result,"scope":"fixed prior snapshot only, not the complete target cutoff history","missing_from_snapshot_known":["0022600055","0022600057"],"current_inference_ready":False,"forecast_created":False,"training":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable receipt")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:300],"checked_at_utc":now(),"forecast_created":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
