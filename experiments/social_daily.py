"""Daily public-link discovery preview, not verified vacancies."""
import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from engine.sources.social import scout,plans,post_url,PLATFORMS
from engine.sources.tavily import search,PROVIDER
from engine.sources.admission import empty_queue
from engine.config.simulation import Tuning
from engine.storage.checkpoint import save,load

def main():
    if not os.environ.get("TAVILY_API_KEY"):raise SystemExit("Missing repository secret")
    now=datetime.now(timezone.utc)
    path=Path("state/social.json.gz")
    old=load(path) if path.exists() else {"swarm":{},"queue":empty_queue(),"last_run":None}
    if old["last_run"] and now-datetime.fromisoformat(old["last_run"])<timedelta(hours=20):
        print("Daily cooldown: using previous results");return
    tuning=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
    state,queue=old["swarm"],old["queue"]
    reports=[scout(state,queue,tuning,PROVIDER,lambda q:search(q,metadata=True),limit=4,now=now,platform=p) for p in PLATFORMS]
    events=[e for r in reports for e in r["events"]]
    if not any(e["outcome"]=="acquired" for e in events):raise SystemExit("All search requests failed; previous snapshot retained")
    specs=plans()
    for e in events:
        for key in e["candidate_ids"]:queue["items"][key]["last_seen"]=now.isoformat()
    cutoff=now-timedelta(days=14)
    queue["items"]={k:v for k,v in queue["items"].items() if datetime.fromisoformat(v.get("last_seen",v["discovered_at"]))>=cutoff}
    rows=[]
    for v in queue["items"].values():
        spec=specs.get(v["source_id"])
        if not spec or not post_url(spec["platform"],v["url"]):continue
        rows.append({"id":v["id"],"url":v["url"],"platform":spec["platform"],"topic":spec["labels"]["discipline"][0],"role_hint":spec["labels"]["category"][0],"discovered_at":v["discovered_at"],"last_seen":v.get("last_seen",v["discovered_at"]),**v.get("assessment",{"assessment":"unassessed"})})
    rows=[x for x in rows if x.get("assessment") not in ("closed_or_expired","insufficient_evidence")]
    rows.sort(key=lambda x:x["last_seen"],reverse=True)
    path.parent.mkdir(parents=True,exist_ok=True)
    save(path,{"swarm":state,"queue":queue,"last_run":now.isoformat()})
    Path("data/social_leads.json").write_text(json.dumps({"updated_at":now.isoformat(),"attempts":len(events),"successful":sum(e["outcome"]=="acquired" for e in events),"platforms":{p:sum(e["outcome"]=="acquired" and specs[e["query_id"]]["platform"]==p for e in events) for p in PLATFORMS},"leads":rows},indent=2)+"\n")
    print("Searches:",len(events),"pending social links:",len(rows))
if __name__=="__main__":main()
