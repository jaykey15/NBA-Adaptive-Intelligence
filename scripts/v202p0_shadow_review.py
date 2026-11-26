"""Separate numeric feedback from true pretip research-only shadow.
Runs from existing result import/archive; no new poll, no new LLM call, no
causal claim. Never alter formal scorecards. Fixed cohort one fixture."""
import hashlib,json,math
from records import PROJECT,read,require,now,encode
from providers import instant
ROOT=PROJECT/"reports/quantitative/shadow/0022600064"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def evaluate(p,receipt,result):
    require(p["forecast_created"] and receipt["forecast_created"] and receipt["predicted_and_readback_before_scheduled_tip"],"no valid remote freeze")
    require(p["fixture"]["game_id"]==result["game_id"] and p["fixture"]["home_team"]==result["home_team"] and p["fixture"]["away_team"]==result["away_team"],"identity mismatch")
    require(instant(p["data_cutoff_utc"])<=instant(p["created_at_utc"])<=instant(receipt["remote_readback_at_utc"])<instant(result["actual_tipoff_utc"]),"not frozen before actual tip")
    require(not result.get("synthetic") and p["shadow_only"] and not p["eligible_for_scoring"],"isolation")
    f=result["final_score"];scale=48/(48+5*result["overtime_periods"])
    a={"margin":(f["home"]-f["away"])*scale,"total":(f["home"]+f["away"])*scale}
    def e(x):return {k:{"signed":x[k]-a[k],"absolute":abs(x[k]-a[k])} for k in ("margin","total")}
    b=e(p["team_only"]);s=e(p["player_adjusted"])
    return {"status":"observed_shadow_error","game_id":result["game_id"],"stage":p["stage"],"actual_regulation_equivalent":a,"actual_final_score":f,"actual_tipoff_utc":result["actual_tipoff_utc"],"team_only_errors":b,"player_adjusted_errors":s,"player_adjustment_absolute_error_delta":{k:s[k]["absolute"]-b[k]["absolute"] for k in ("margin","total")},"predictive_delta":p["delta"],"actual_tip_verified":True,"formal_scoring":False,"independent_trial":False,"causal_attribution":None,"research_questions":["Did player adjustment improve or worsen total and margin on the same game?","Check pace versus efficiency, absences/actual minutes and role redistribution using archived evidence; separate random shooting from structural explanations. No causal claim from one game."],"created_at_utc":now()}
def main():
    r=PROJECT/"results/0022600064/data.json";rr=r.with_name("receipt.json")
    if not r.exists() or not rr.exists():return
    rec=read(rr);require(rec["data_sha256"]==sha(r),"official result receipt mismatch");result=read(r)
    for stage in ("early","T120","T30"):
        p=ROOT/(stage+".json");q=ROOT/(stage+"_readback.json");o=ROOT/(stage+"_review.json")
        if o.exists() or not p.exists() or not q.exists():continue
        x=read(p);a=read(q)
        if not x.get("forecast_created"):continue
        require(a["source_path"]==str(p.relative_to(PROJECT)) and a["sha256"]==sha(p),"shadow readback hash")
        try:out=evaluate(x,a,result)
        except ValueError as e:out={"status":"not_eligible_even_for_shadow_numeric_review","reason":str(e),"game_id":result["game_id"],"stage":stage,"formal_scoring":False}
        out.update(result_data_sha256=sha(r),shadow_data_sha256=sha(p));o.write_bytes(encode(out))
if __name__=="__main__":main()
