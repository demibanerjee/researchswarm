"""One-factor checks on the recorded world, using the same policy seed."""

import argparse
import json

from engine.agents.run import start, step
from experiments.simulations.report import summarize
from experiments.simulations.run import DEFAULT, Trial
from experiments.simulations.world import World


def sweep(base, variations):
    rows = []
    for parameter, values in variations.items():
        for value in values:
            data = base.model_dump()
            data["tuning"][parameter] = value
            trial = Trial.model_validate(data)
            world = World(trial.world)
            state = start(trial, "adaptive", world.seeds())
            for _ in range(trial.world.days):
                state = step(state, world.fetch, world.verify)
            result = summarize(state, world)
            rows.append(
                {
                    "parameter": parameter,
                    "value": value,
                    "unique": result["unique"],
                    "requests": result["requests"],
                    "yield_per_request": result["yield_per_request"],
                    "allocation": result["halves"],
                    "diversity": result["diversity"],
                }
            )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(DEFAULT))
    parser.add_argument(
        "--variations",
        default='{"window":[25,100],"age_cap":[5,20],"half_life":[15,60]}',
    )
    args = parser.parse_args()
    with open(args.config) as stream:
        base = Trial.model_validate_json(stream.read())
    print(
        json.dumps(
            {
                "simulated": True,
                "trial": base.model_dump(),
                "results": sweep(base, json.loads(args.variations)),
            },
            indent=2,
        )
    )
