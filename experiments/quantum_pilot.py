"""One-shot specialist feed acquisition; no automatic verification or publication."""
import json
from pathlib import Path
from urllib.robotparser import RobotFileParser
from engine.agents.live import run
from engine.config.simulation import Tuning
from engine.sources.transport import Budget, fetch
from engine.verification.lifecycle import role

HOME="https://quantumcomputingjobs.co.uk"
FEED=HOME+"/jobs.json"
POLICY=HOME+"/feeds"
ROBOTS=HOME+"/robots.txt"

def main():
    out=Path("experiments/results/quantum-pilot")
    out.mkdir(parents=True,exist_ok=True)
    source={"url":FEED,"approved_urls":[ROBOTS,FEED],"permission":"approved",
            "permission_reference":POLICY,"reviewed_on":"2026-11-28",
            "operator":"Quantum Computing Jobs","adapter":"jsonfeed",
            "official_detail":False,"publication_approved":False,
            "rate_limit":"one feed request per hour","labels":{"discipline":["quantum science"],"country":["unknown"],"institution":["Quantum Computing Jobs"],"category":["unknown"]}}
    budget=Budget(1)
    report={"classification":"specialist syndicated candidates; not independently verified",
            "source":HOME,"license":"CC BY 4.0","policy":POLICY,"verified_open":0,
            "candidate_count":0,"research_title_matches":0}
    try:
        robots=fetch(source,ROBOTS,budget).decode("utf-8")
        if "<html" in robots.lower() or not robots.strip() or "user-agent:" not in robots.lower():
            raise ValueError("Ambiguous robots response")
        parser=RobotFileParser()
        parser.parse(robots.splitlines())
        if not parser.can_fetch("ResearchSwarm",FEED):
            raise PermissionError("Robots excludes feed")
        report["robots"]="allowed"
    except (OSError,ValueError,RuntimeError) as exc:
        report["robots"]="blocked_or_unavailable"
        report["reason"]=str(exc)
    report["preflight_requests"]=budget.spent
    if report["robots"]=="allowed":
        tuning=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
        state=run(out/"checkpoint.json.gz",{"quantum-computing-jobs":source},tuning,2,classification="live")
        items=list(state["queue"]["items"].values())
        matches=[{"title":x["title"],"url":x["url"],"category_hint":role(x["title"])} for x in items if role(x.get("title",""))]
        report.update(candidate_count=len(items),research_title_matches=len(matches),candidate_research_links=matches,
                      history=state["history"],pilot_requests=state["history"][-1]["spent"])
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
