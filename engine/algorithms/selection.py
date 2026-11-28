"""Sampling uses only observed nodes and completed observations."""

from collections import Counter
from random import Random

from engine.config.simulation import Tuning

DIMENSIONS = ("country", "discipline", "institution", "category")


def credits(labels):
    unique = sorted(set(labels)) or ["unknown"]
    return {label: 1 / len(unique) for label in unique}


def coverage(nodes):
    counts = {dimension: Counter() for dimension in DIMENSIONS}
    for node in nodes:
        for dimension, counts_for_dimension in counts.items():
            counts_for_dimension.update(credits(node["labels"].get(dimension, [])))
    return counts


def reliability(node, tuning):
    return (tuning.prior_success + node["success"]) / (
        tuning.prior_success + tuning.prior_failure + node["attempts"]
    )


def choose(policy, eligible, nodes, day, recent, tuning: Tuning, rng: Random):
    if policy == "random":
        return rng.choice(eligible), "random", 1 / len(eligible)
    if policy != "adaptive":
        raise ValueError(f"Unknown policy {policy}")
    counts = coverage(nodes[i] for i in recent[-tuning.window :])
    scout = rng.random() < tuning.epsilon
    weights = []
    for i in eligible:
        node = nodes[i]
        diversity = sum(
            sum(
                mass / (1 + counts[d][label])
                for label, mass in credits(node["labels"].get(d, [])).items()
            )
            for d in DIMENSIONS
        ) / len(DIMENSIONS)
        age = (
            tuning.age_cap
            if node["last"] is None
            else min(tuning.age_cap, day - node["last"])
        )
        eta = (1 + age / tuning.age_cap) * reliability(node, tuning)
        weight = (
            diversity / (1 + node["visits"])
            if scout
            else (node["tau"] ** tuning.alpha * (eta * diversity) ** tuning.beta)
        )
        weights.append(weight)
    index = rng.choices(range(len(eligible)), weights=weights)[0]
    return (
        eligible[index],
        "scout" if scout else "forager",
        weights[index] / sum(weights),
    )
