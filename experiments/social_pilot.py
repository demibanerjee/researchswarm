"""One-shot pilot, three basic queries maximum. No public result publication."""
import os
from pathlib import Path
from engine.sources.social import scout
from engine.sources.tavily import search,PROVIDER
from engine.sources.admission import empty_queue
from engine.config.simulation import Tuning
from engine.storage.checkpoint import save

def main():
    if not os.environ.get("TAVILY_API_KEY"):raise SystemExit("Configure the repository secret TAVILY_API_KEY first")
    tuning=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
    state={};queue=empty_queue()
    report=scout(state,queue,tuning,PROVIDER,search,limit=3)
    # Keep candidate URLs in local checkpoint only. Hosted workflow prints no post URLs.
    out=Path("experiments/results/social-pilot")
    out.mkdir(parents=True,exist_ok=True)
    save(out/"checkpoint.json.gz",{"classification":"unverified social pilot","swarm":state,"queue":queue,"report":report})
    print("Queries attempted:",report["spent"])
    print("Successful queries:",sum(e["outcome"]=="acquired" for e in report["events"]))
    print("Unique pending candidates:",len(queue["items"]))
    print("Verified vacancies: 0")
if __name__=="__main__":main()
