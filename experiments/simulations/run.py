"""Run from the repository root with python -m experiments.simulations.run."""

import argparse
import json
from pathlib import Path

from engine.agents.run import start, step
from engine.config.simulation import Trial
from engine.storage.checkpoint import load, save
from experiments.simulations.report import figure, summarize
from experiments.simulations.world import World

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "experiments/simulations/trial.json"


def run(trial, output, resume=False):
    world = World(trial.world)
    output.mkdir(parents=True, exist_ok=True)
    metrics = {
        "simulated": True,
        "version": 1,
        "trial": trial.model_dump(),
        "policies": {},
    }
    for policy in ("adaptive", "fixed", "random"):
        path = output / f"{policy}.json.gz"
        state = (
            load(path)
            if resume and path.exists()
            else start(trial, policy, world.seeds())
        )
        if (
            state["version"] != 1
            or state["trial"] != trial.model_dump()
            or state["policy"] != policy
        ):
            raise ValueError("Checkpoint configuration mismatch")
        while state["day"] < trial.world.days:
            state = step(state, world.fetch, world.verify)
            save(path, state)
        metrics["policies"][policy] = summarize(state, world)
    expected = trial.world.days * trial.requests_per_day
    if any(p["requests"] != expected for p in metrics["policies"].values()):
        raise ValueError(
            "Frontier exhausted: comparison requires every policy to spend its full budget"
        )
    (output / "metrics.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n"
    )
    figure(metrics, output / "adaptation.svg")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "experiments/results/phase2"
    )
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    trial = Trial.model_validate_json(args.config.read_bytes())
    for name, result in run(trial, args.output, args.resume)["policies"].items():
        print(
            name,
            result["unique"],
            "/",
            result["requests"],
            "=",
            result["yield_per_request"],
        )
