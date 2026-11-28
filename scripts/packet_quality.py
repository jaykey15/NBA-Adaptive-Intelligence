"""Read-only prospective packet coverage and actual forecast-quality evaluation."""
from collections import Counter
from records import Ledger,PROJECT,read,now,encode
from analytics import scorecard
from evaluation import metrics
from providers import instant
from warehouse import ROOT_URL,digest
from research_brief import limited_shot_coverage,LIMITED_SHOT_LABEL

def audit(root=PROJECT):
    l=Ledger(root).load(); cohorts={};coverage=Counter();errors=[]
    for p,stamp in l.rows["prediction"].values():
        if p.get("research",{}).get("variant","production")!="production":continue
        refs=[s for s in p["source_references"] if s["source_id"]=="PACKET"]
        label="legacy_without_packet";packet=None
        if refs:
            path=refs[0]["url"].removeprefix(ROOT_URL)
            try:
                f=root/path
                if not path.startswith("match_packets/"+p["game_id"]+"/"):raise ValueError("packet identity")
                if f.stem!=digest(f.read_bytes()):raise ValueError("hash")
                packet=read(f)
                if instant(packet["generated_at_utc"])>instant(p["data_cutoff_utc"]):raise ValueError("future packet")
                label=LIMITED_SHOT_LABEL if limited_shot_coverage(packet) else packet["coverage_status"]
            except Exception as e:
                label="invalid_packet";errors.append({"prediction_id":p["prediction_id"],"reason":type(e).__name__})
        coverage[label]+=1
        if p["game_id"] not in l.rows["result"]:continue
        r,_=l.rows["result"][p["game_id"]]
        if instant(stamp)>=instant(r["actual_tipoff_utc"]):continue
        bucket=cohorts.setdefault(label,{})
        if p["game_id"] not in bucket or instant(stamp)>instant(bucket[p["game_id"]][0]):
            bucket[p["game_id"]]=(stamp,scorecard(p,r))
    return {"generated_at_utc":now(),"forecast_versions_by_packet_status":dict(coverage),"errors":errors,
            "completed_games_by_packet_status":{k:{"n":len(v),"metrics":metrics([row[1] for row in v.values()])} for k,v in cohorts.items()},
            "validation_status":"descriptive_only_no_matched_prospective_comparison",
            "note":"Do not compare different opponents or dates as an estimate of packet benefit. Compare fixed baseline vs enriched shadow using the same game and cutoff; existing governance requires prospective registration."}
if __name__=="__main__":print(encode(audit()).decode(),end="")
