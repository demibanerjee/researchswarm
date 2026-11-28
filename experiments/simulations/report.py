"""Ground truth is consulted only after an experiment finishes."""

from collections import Counter
from math import log2

from engine.algorithms.selection import coverage


def summarize(state, world):
    days = []
    total_outcomes = Counter()
    for row in state["history"]:
        events = row["events"]
        outcomes = Counter(e["outcome"] for e in events)
        total_outcomes.update(outcomes)
        tau = row["tau"]
        groups = [
            [tau[s] for s in tau if (s in world.early) == early]
            for early in (True, False)
        ]
        late_visits = sum(e["source"] not in world.early for e in events)
        days.append(
            {
                "day": row["day"],
                "requests": row["spent"],
                "visits": len(events),
                "unique": outcomes["unique"],
                "late_visits": late_visits,
                "scout": sum(e["branch"] == "scout" for e in events),
                "early_tau": sum(groups[0]) / len(groups[0]) if groups[0] else None,
                "late_tau": sum(groups[1]) / len(groups[1]) if groups[1] else None,
            }
        )
    events = [e for row in state["history"] for e in row["events"]]
    diversity = {}
    for label, subset in [
        ("visits", events),
        ("discoveries", [e for e in events if e["outcome"] == "unique"]),
    ]:
        counts = coverage(state["nodes"][e["source"]] for e in subset)
        diversity[label] = {}
        for dimension, values in counts.items():
            total = sum(values.values())
            proportions = [v / total for v in values.values()]
            diversity[label][dimension] = {
                "richness": len(values),
                "entropy_bits": -sum(p * log2(p) for p in proportions),
                "fractional_counts": dict(sorted(values.items())),
            }
    requests = sum(d["requests"] for d in days)
    halves = {}
    for label, subset in [
        ("before", days[: world.config.shift]),
        ("after", days[world.config.shift :]),
    ]:
        visits = sum(d["visits"] for d in subset)
        late = sum(d["late_visits"] for d in subset)
        halves[label] = {
            "visits": visits,
            "late_visits": late,
            "late_share": late / visits if visits else None,
            "scouts": sum(d["scout"] for d in subset),
        }
    return {
        "requests": requests,
        "unique": total_outcomes["unique"],
        "yield_per_request": total_outcomes["unique"] / requests if requests else None,
        "outcomes": dict(total_outcomes),
        "halves": halves,
        "diversity": diversity,
        "visited": sum(n["visits"] > 0 for n in state["nodes"].values()),
        "known": len(state["nodes"]),
        "edges": len(state["edges"]),
        "days": days,
    }


def figure(metrics, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams["svg.hashsalt"] = "ResearchSwarm"
    fig, axes = plt.subplots(
        2, 1, figsize=(8.5, 6.3), sharex=True, layout="constrained"
    )
    shift = metrics["trial"]["world"]["shift"]
    days = metrics["policies"]["adaptive"]["days"]
    x = [d["day"] for d in days]
    for key, color, label in [
        ("early_tau", "#475cbb", "Initially productive"),
        ("late_tau", "#ad512b", "Productive after shift"),
    ]:
        axes[0].plot(x, [d[key] for d in days], color=color, label=label)
    for name, result in metrics["policies"].items():
        rows = result["days"]
        shares = []
        for i in range(len(rows)):
            segment = rows[max(0, i - 9) : i + 1]
            visits = sum(d["visits"] for d in segment)
            shares.append(
                sum(d["late_visits"] for d in segment) / visits if visits else None
            )
        axes[1].plot(x, shares, label=name, linewidth=2 if name == "adaptive" else 1.2)
    axes[0].set(
        ylabel="Mean pheromone",
        title="Adaptive policy · known sources by productivity cohort",
    )
    axes[1].set(
        xlabel="Simulated day",
        ylabel="Share of visits",
        ylim=(0, 1),
        title="Visits to the later-productive cohort · trailing 10 days",
    )
    for ax in axes:
        ax.axvline(shift, color="0.35", linestyle=":", label="Productivity shift")
        ax.legend(frameon=False, ncols=2, fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("ResearchSwarm  /  single-world simulation", fontsize=16)
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
