"""One synchronous iteration. Input state is immutable across failed attempts."""

from copy import deepcopy
from random import Random

from engine.algorithms.selection import choose, reliability
from engine.config.simulation import Trial


def node(labels, tuning):
    return {
        "labels": labels,
        "tau": tuning.initial_tau,
        "visits": 0,
        "last": None,
        "success": 0,
        "attempts": 0,
    }


def start(trial: Trial, policy, seeds):
    order = sorted(seeds)
    Random(trial.policy_seed).shuffle(order)
    return {
        "version": 1,
        "trial": trial.model_dump(),
        "policy": policy,
        "day": 0,
        "cursor": 0,
        "nodes": {s: node(seeds[s], trial.tuning) for s in order},
        "order": order,
        "edges": [],
        "recent": [],
        "seen": {},
        "history": [],
    }


def step(state, fetch, verify):
    trial = Trial.model_validate(state["trial"])
    tuning, day = trial.tuning, state["day"]
    if day >= trial.world.days:
        raise ValueError("Trial has ended")
    # Copy mutable working state only. Completed trace rows are immutable.
    new = deepcopy({k: v for k, v in state.items() if k != "history"})
    nodes, order = new["nodes"], new["order"]
    rng_seed = f"{trial.policy_seed}:{state['policy']}:{day}"
    rng = Random(rng_seed)
    limit = trial.requests_per_day
    spent, observations, pending, edges = 0, [], {}, set()
    eligible = [
        j
        for j, s in enumerate(order)
        if nodes[s]["last"] is None or day - nodes[s]["last"] >= tuning.revisit_interval
    ]
    while spent < limit and eligible:
        source_ids = [order[j] for j in eligible]
        if state["policy"] == "fixed":
            # Circular indexing over the admission order, including newly learned sources.
            j = next((j for j in eligible if j >= new["cursor"]), eligible[0])
            s, branch, probability = order[j], "fixed", 1.0
        else:
            s, branch, probability = choose(
                state["policy"], source_ids, nodes, day, new["recent"], tuning, rng
            )
            j = order.index(s)
        new["cursor"] = (j + 1) % len(order)
        eligible.remove(j)
        n = nodes[s]
        n["last"], n["visits"] = day, n["visits"] + 1
        new["recent"] = (new["recent"] + [s])[-tuning.window :]
        spent += 1
        event = {
            "source": s,
            "branch": branch,
            "probability": probability,
            "eligible": source_ids,
            "request": spent,
            "cost": 1,
            "freshness": None,
            "reward": 0.0,
        }
        observations.append(event)
        page = fetch(s, day)
        if page is None:
            event["outcome"] = "fetch_failed"
            continue
        pending.update(page.links)
        edges.update((s, target) for target in page.links)
        event["links"] = sorted(page.links)
        event["candidate"] = page.candidate
        if page.candidate is None or spent == limit:
            event["outcome"] = "empty" if page.candidate is None else "budget_exhausted"
            continue
        n["attempts"] += 1
        spent += 1
        event["cost"] += 1
        result = verify(page.candidate, s, day)
        if result is None:
            event["outcome"] = "verification_failed"
            continue
        event["evidence"] = result
        published = result["published"]
        if published is not None and published > day:
            event["outcome"] = "future_date"
            continue
        n["success"] += 1
        key = result["canonical"]
        if result["status"] != "open":
            event["outcome"] = result["status"]
        elif key in new["seen"]:
            event["outcome"] = "duplicate"
            event["credited_to"] = new["seen"][key]
        else:
            # Serial observation order provides a unique timestamp within each day.
            new["seen"][key] = [day, spent, s]
            event["outcome"] = "unique"
            freshness = (
                tuning.unknown_freshness
                if published is None
                else 2 ** (-(day - published) / tuning.half_life)
            )
            event["freshness"] = freshness
            event["reward"] = (
                reliability(n, tuning)
                * result["confidence"]
                * freshness
                / event["cost"]
            )
    rewards = {e["source"]: e["reward"] for e in observations}
    for s, n in nodes.items():
        n["tau"] = min(
            tuning.tau_max,
            max(tuning.tau_min, (1 - tuning.rho) * n["tau"] + rewards.get(s, 0)),
        )
    for s in sorted(pending.keys() - nodes.keys()):
        nodes[s] = node(pending[s], tuning)
        order.append(s)
    new["edges"] = sorted(
        [list(pair) for pair in edges.union(map(tuple, new["edges"]))]
    )
    row = {
        "day": day,
        "seed": rng_seed,
        "spent": spent,
        "events": observations,
        "tau": {s: n["tau"] for s, n in nodes.items()},
    }
    new.update(day=day + 1, history=state["history"] + [row])
    return new
