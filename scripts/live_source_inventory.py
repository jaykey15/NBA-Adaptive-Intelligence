"""Documented research-source inventory; no collection of wagering prices or account data."""
import urllib.request,json
from records import PROJECT,read,now
from quantitative import save
def run(root=PROJECT):
    cfg=read(root/"config/totals_live_v185.json")["sources"];out=[]
    for item in cfg["candidates"]:
        z=dict(item)
        try:
            req=urllib.request.Request(item["url"],method="HEAD",headers={"User-Agent":"PrivateResearchMetadata/1.8.5"})
            with urllib.request.urlopen(req,timeout=12) as res:z["documentation_http_status"]=res.status
        except Exception as e:z["documentation_http_status"]=getattr(e,"code",None);z["error_type"]=type(e).__name__
        out.append(z)
    v={"checked_at_utc":now(),"mode":cfg["mode"],"candidates":out,"approved_sources":cfg["approved_live_market_sources"],"market_payloads_downloaded":0,"note":"Documentation reachability does not confirm live NBA coverage, collection rights, timestamp fidelity or executable prices."}
    save(root/"reports/market/live_source_inventory.json",v);print(json.dumps(v));return v
if __name__=="__main__":run()
