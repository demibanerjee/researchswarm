"""Phase 3D: atomic acquisition + verification + adaptive feedback.

Internal pilot only. No public catalog writes. Single writer required.
"""
from copy import deepcopy
from datetime import datetime, timezone, date
from pathlib import Path
from uuid import uuid4
from collections import defaultdict

from engine.algorithms.selection import reliability
from engine.config.simulation import Tuning
from engine.sources.admission import empty_queue
from engine.sources.discover import pilot
from engine.sources.transport import Budget, fetch
from engine.storage.checkpoint import save, load
from engine.verification.lifecycle import process

def initial(tuning, classification="test"):
    if classification not in {"test","live"}:
        raise ValueError("Unknown snapshot classification")
    return {"version":1,"classification":classification,"tuning":tuning.model_dump(),"swarm":{},
            "queue":empty_queue(),"records":{},"history":[],"edges":[]}

def iteration(snapshot, registry, tuning, limit=5, now=None, loader=fetch):
    if snapshot["tuning"] != tuning.model_dump():
        raise ValueError("Tuning differs from checkpoint")
    if limit < 2:
        raise ValueError("Use at least two requests")
    new = deepcopy(snapshot)
    now = now or datetime.now(timezone.utc)
    run_id = str(uuid4())
    state, queue = new["swarm"], new["queue"]
    budget = Budget(limit)
    # Reserve at least one request for verification.
    acquisition = pilot(registry,state,queue,tuning,limit=limit//2,
                        loader=loader,budget=budget,finalize=False,now=now)
    records, verification = process(queue,registry,budget,run_id,now,loader,new["records"])
    new["records"] = records
    costs, mass = defaultdict(int), defaultdict(float)
    nodes = state["nodes"]
    edges = {tuple(e) for e in new["edges"]}
    for event in acquisition["events"]:
        s = event["source"]
        costs[s] += event["cost"]
        for key in event["candidates"]:
            edges.add((s,queue["items"][key]["url"]))
    for event in verification:
        item = queue["items"][event["id"]]
        s = item["source_id"]
        costs[s] += event["cost"]
        if s not in nodes:
            continue
        n = nodes[s]
        n["attempts"] += 1
        if event["status"] in {"open","duplicate","expired","closed","upcoming"}:
            n["success"] += 1
        # The first successful canonical record alone may receive credit.
        if event["status"] == "open" and item["origin"] == "automatic":
            record = records[event["canonical"]]
            published = record.get("published_on")
            freshness = (2 ** (-max(0,(now.date()-date.fromisoformat(published)).days)/tuning.half_life)
                         if published else tuning.unknown_freshness)
            mass[s] += record["confidence"] * freshness
    rewards = {}
    if acquisition["events"] or verification:
        for s,n in nodes.items():
            reward = reliability(n,tuning)*mass[s]/max(1,costs[s])
            before = n["tau"]
            n["tau"] = min(tuning.tau_max,max(tuning.tau_min,(1-tuning.rho)*before+reward))
            rewards[s] = {"before":before,"after":n["tau"],"reward":reward,
                          "cost":costs[s],"mass":mass[s],"reliability":reliability(n,tuning)}
        state["day"] += 1
    new["edges"] = sorted([list(e) for e in edges])
    row = {"run_id":run_id,"at":now.isoformat(),"day":acquisition["day"],
           "spent":budget.spent,"acquisition":acquisition,"verification":verification,
           "rewards":rewards}
    new["history"].append(row)
    return new

def run(path: Path, registry, tuning: Tuning, limit=5, now=None, loader=fetch, classification="test"):
    path.parent.mkdir(parents=True,exist_ok=True)
    previous = load(path) if path.exists() else initial(tuning, classification)
    if previous.get("classification") != classification:
        raise ValueError("Snapshot classification mismatch")
    result = iteration(previous,registry,tuning,limit,now,loader)
    save(path,result)
    return result
