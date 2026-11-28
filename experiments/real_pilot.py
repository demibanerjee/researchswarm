"""One external open-data feed, no publication, no detail crawling."""
import json
from pathlib import Path
from urllib.robotparser import RobotFileParser
from engine.agents.live import run
from engine.config.simulation import Tuning
from engine.sources.transport import Budget, fetch

FEED = "https://open-models.org/jobs/index.xml"
ROBOTS = "https://open-models.org/robots.txt"
POLICY = "https://open-models.org/jobs/index.html"

def main():
    out = Path("experiments/results/phase3e")
    out.mkdir(parents=True, exist_ok=True)
    source = {"url":FEED,"approved_urls":[ROBOTS,FEED],"permission":"approved",
              "permission_reference":POLICY,"reviewed_on":"2026-11-28",
              "operator":"Open Models","adapter":"rss","official_detail":False,
              "labels":{"institution":["Open Models"],"discipline":["open science"]}}
    budget = Budget(1)
    report = {"classification":"real external candidate acquisition; not verified vacancies",
              "source":FEED,"policy":POLICY,"preflight_requests":0,"pilot_requests":0,
              "verified_open":0}
    try:
        robots = fetch(source, ROBOTS, budget).decode("utf-8")
        if "<html" in robots.lower() or not robots.strip():
            raise ValueError("Ambiguous robots response")
        parser = RobotFileParser()
        parser.parse(robots.splitlines())
        if not parser.can_fetch("ResearchSwarm", FEED):
            raise PermissionError("Robots policy excludes feed")
        report["robots"]="allowed"
    except (OSError, ValueError, RuntimeError) as exc:
        report["robots"]="blocked_or_unavailable"
        report["reason"]=str(exc)
    report["preflight_requests"]=budget.spent
    if report["robots"]=="allowed":
        tuning=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
        state=run(out/"checkpoint.json.gz",{"open-models-pilot":source},tuning,2,classification="live")
        report["pilot_requests"]=state["history"][-1]["spent"]
        report["candidates"]=len(state["queue"]["items"])
        report["history"]=state["history"]
        report["verified_open"]=len(state["records"])
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
