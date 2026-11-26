"""Metadata-only release inventory; availability is NOT permission, freshness of games, or a data import."""
import argparse,os,json,re,urllib.request,urllib.error
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,encode,now,utc,require

def get_json(url):
    require(url.startswith("https://api.github.com/repos/"),"Only GitHub public release metadata")
    headers={"User-Agent":"NBA-Research-Metadata/1.5.1","Accept":"application/vnd.github+json"}
    if os.getenv("GH_TOKEN"):headers["Authorization"]="Bearer "+os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=15) as r:
        raw=r.read(8*1024*1024+1)
    require(len(raw)<=8*1024*1024,"Metadata exceeds cap")
    return json.loads(raw)

def release_asset(release,name):
    found=[x for x in release.get("assets",[]) if x.get("name")==name]
    if len(found)!=1:return {"status":"asset_missing_or_ambiguous"}
    a=found[0]
    return {"status":"asset_listed","url":a.get("browser_download_url"),"bytes":a.get("size"),"published_metadata_updated_at":a.get("updated_at"),"publisher_digest":a.get("digest"),"asset_id":a.get("id")}

def head_asset(url):
    require(url.startswith("https://basketball-data.billmill.org/nba/stats/"),"Unexpected metadata host")
    req=urllib.request.Request(url,headers={"User-Agent":"NBA-Research-Metadata/1.5.1"},method="HEAD")
    with urllib.request.urlopen(req,timeout=15) as r:
        return {"status":"head_accessible","url":url,"http_status":r.status,"bytes":r.headers.get("Content-Length"),"last_modified_http":r.headers.get("Last-Modified"),"etag":r.headers.get("ETag"),"content_type":r.headers.get("Content-Type")}

def inventory(config,at,github=get_json,head=head_asset):
    season=str(config["season_end_year"])
    groups={(config["providers"][x["provider"]]["repo"],x["tag"]) for x in config["assets"] if x["kind"]=="github_release"}
    def release(key):
        repo,tag=key
        try:
            require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) and re.fullmatch(r"[A-Za-z0-9_.-]+",tag),"Bad release locator")
            return key,github("https://api.github.com/repos/"+repo+"/releases/tags/"+tag),None
        except Exception as e:return key,None,type(e).__name__+(": "+str(e.code) if isinstance(e,urllib.error.HTTPError) else "")
    with ThreadPoolExecutor(max_workers=3) as ex:releases={k:(d,err) for k,d,err in ex.map(release,sorted(groups))}
    def inspect(x):
        provider=config["providers"][x["provider"]]
        r={"id":x["id"],"provider":x["provider"],"layer":x["layer"],"upstream":x["upstream"],"permission_status":provider["status"],"data_imported":False,"payload_schema_verified":False}
        if x["kind"]=="github_release":
            d,err=releases[(provider["repo"],x["tag"])]
            r.update({"status":"metadata_unavailable","error":err} if err else release_asset(d,x["name"].format(season=season)))
        else:
            try:r.update(head(x["url"].format(season=season)))
            except Exception as e:r.update(status="metadata_unavailable",error=type(e).__name__+(": "+str(e.code) if isinstance(e,urllib.error.HTTPError) else ""))
        ts=r.get("published_metadata_updated_at")
        if ts:
            age=(utc(at)-utc(ts)).total_seconds()/3600
            r["publication_age_hours"]=round(age,2)
            r["publication_age_status"]="future_metadata" if age<0 else "old_publication" if age>config["freshness_warning_hours"] else "recent_publication"
        else:r["publication_age_status"]="unknown"
        return r
    with ThreadPoolExecutor(max_workers=3) as ex:rows=list(ex.map(inspect,config["assets"]))
    return {"version":config["version"],"checked_at_utc":at,"season_end_year":config["season_end_year"],"mode":config["mode"],"providers":config["providers"],"assets":rows,"summary":{"registered_assets":len(rows),"listed_or_head_accessible":sum(r["status"] in ("asset_listed","head_accessible") for r in rows),"imported_assets":0,"permission_approved_assets":sum(r["permission_status"]=="approved" for r in rows)},"limitations":["Publication timestamp and HEAD are metadata, not verified dataset cutoff, file contents, download/parse or rights.","No statistical payload is downloaded, copied, or admitted by this inventory.","ESPN and NBA identifiers are different namespaces; no automatic join by name or fuzzy date.","No trading integration."]}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",default="reports/warehouse/source_inventory.json");a=p.parse_args()
    data=inventory(read(PROJECT/"config/source_candidates.json"),now())
    path=PROJECT/a.output;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(encode(data));print(json.dumps(data["summary"]))
if __name__=="__main__":main()
