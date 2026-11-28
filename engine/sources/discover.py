"""Bounded acquisition pilot using the Phase 2 selection policy.

Candidates do not earn pheromone rewards until independent verification exists.
"""
from random import Random
from xml.etree.ElementTree import ParseError
from http.client import HTTPException
from engine.agents.run import node
from engine.algorithms.selection import choose
from engine.config.simulation import Tuning
from engine.sources.admission import admitted, submit
from engine.sources.adapters import extract
from engine.sources.transport import Budget, fetch

def pilot(registry, state, queue, tuning: Tuning, limit=5, loader=fetch, budget=None, finalize=True, now=None):
    budget = Budget(limit) if budget is None else budget
    start_spent = budget.spent
    day = state.setdefault("day", 0)
    nodes = state.setdefault("nodes", {})
    recent = state.setdefault("recent", [])
    events = []
    eligible = []
    for key, source in registry.items():
        if admitted(source, source["url"]) and source.get("adapter") in ("rss","atom","json","html","jsonfeed"):
            n = nodes.setdefault(key, node(source["labels"], tuning))
            if n["last"] is None or day - n["last"] >= tuning.revisit_interval:
                eligible.append(key)
    rng = Random("live:" + str(day))
    while eligible and budget.spent < min(budget.limit, start_spent + limit):
        s, branch, probability = choose("adaptive", eligible, nodes, day, recent, tuning, rng)
        event = {"source":s,"branch":branch,"probability":probability,"eligible":eligible[:],"candidates":[],"reward":0}
        eligible.remove(s)
        n = nodes[s]
        n["visits"] += 1
        n["last"] = day
        recent.append(s)
        before = budget.spent
        try:
            body = loader(registry[s], registry[s]["url"], budget)
            for candidate in extract(body, registry[s]["adapter"], registry[s]["url"]):
                key = submit(queue, candidate["url"], s, "automatic", now=now)
                queue["items"][key].setdefault("title", candidate["title"])
                event["candidates"].append(key)
            event["outcome"] = "acquired"
        except (OSError, ValueError, RuntimeError, HTTPException, ParseError) as exc:
            event["outcome"] = "error"
            event["error_type"] = type(exc).__name__
        event["cost"] = budget.spent - before
        events.append(event)
    if events and finalize:
        for n in nodes.values():
            n["tau"] = max(tuning.tau_min, min(tuning.tau_max, (1-tuning.rho)*n["tau"]))
        state["day"] = day+1
    state["recent"] = recent[-tuning.window:]
    return {"day":day,"spent":budget.spent-start_spent,"events":events}

