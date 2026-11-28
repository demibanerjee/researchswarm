from copy import deepcopy
from random import Random

import pytest

from engine.agents.run import node, start, step
from engine.algorithms.selection import choose, coverage
from engine.config.simulation import Trial
from engine.storage import checkpoint
from experiments.simulations.run import DEFAULT
from experiments.simulations.world import Page, World


@pytest.fixture
def trial():
    return Trial.model_validate_json(DEFAULT.read_bytes())


def evidence(candidate, source, day):
    return {"canonical": "one", "status": "open", "published": day, "confidence": 1}


def test_duplicate_credit_and_hidden_frontier(trial):
    state = start(trial, "fixed", {"a": {}, "b": {}})
    result = step(state, lambda s, d: Page({"hidden": {}}, "mirror-" + s), evidence)
    first, second = result["history"][0]["events"]
    assert [first["outcome"], second["outcome"]] == ["unique", "duplicate"]
    assert second["credited_to"] == [0, 2, first["source"]]
    assert first["reward"] == pytest.approx((2 / 3) / 2)
    assert second["reward"] == 0
    assert result["nodes"][first["source"]]["tau"] == pytest.approx(0.9 + 1 / 3)
    assert result["nodes"][second["source"]]["tau"] == pytest.approx(0.9)
    assert len(result["edges"]) == 2
    assert all("hidden" not in e["eligible"] for e in (first, second))
    assert result["nodes"]["hidden"]["visits"] == 0
    resumed = step(result, lambda s, d: Page({}, "again"), evidence)
    assert all(e["outcome"] == "duplicate" for e in resumed["history"][-1]["events"])


@pytest.mark.parametrize(
    "published,expected", [(None, 0.5), (-30, 0.5), (-60, 0.25), (0, 1)]
)
def test_freshness(trial, published, expected):
    state = start(trial, "fixed", {"a": {}})
    result = step(
        state,
        lambda *args: Page({}, "x"),
        lambda *args: evidence(*args) | {"published": published},
    )
    event = result["history"][0]["events"][0]
    assert event["freshness"] == expected
    assert event["reward"] == pytest.approx(expected / 3)


@pytest.mark.parametrize(
    "result,outcome",
    [
        (None, "verification_failed"),
        ({"status": "expired", "published": 0, "canonical": "closed"}, "expired"),
        ({"status": "open", "published": 1, "canonical": "future"}, "future_date"),
    ],
)
def test_zero_credit(trial, result, outcome):
    after = step(
        start(trial, "fixed", {"a": {}}),
        lambda *args: Page({}, "x"),
        lambda *args: result,
    )
    event = after["history"][0]["events"][0]
    assert (event["outcome"], event["cost"], event["reward"]) == (outcome, 2, 0)
    assert not after["seen"]


def test_empty_frontier_budget_and_failure(trial):
    trial.requests_per_day = 2
    state = start(trial, "fixed", {"a": {}, "b": {}})
    visits = iter([None, Page({}, "x")])
    after = step(
        state, lambda *args: next(visits), lambda *args: pytest.fail("over budget")
    )
    row = after["history"][0]
    assert [e["outcome"] for e in row["events"]] == ["fetch_failed", "budget_exhausted"]
    assert row["spent"] == 2
    trial.tuning.revisit_interval = 2
    after["trial"] = trial.model_dump()
    idle = step(after, lambda *args: pytest.fail("ineligible"), None)
    assert idle["history"][-1]["spent"] == 0
    assert idle["nodes"]["a"]["tau"] == pytest.approx(0.81)


def test_fractional_labels_and_missing_strata():
    mass = coverage(
        [{"labels": {"discipline": ["arts", "arts", "history"]}}, {"labels": {}}]
    )
    assert mass["discipline"] == {"arts": 0.5, "history": 0.5, "unknown": 1}
    assert all(sum(axis.values()) == 2 for axis in mass.values())


@pytest.mark.parametrize("epsilon,branch", [(0, "forager"), (1, "scout")])
def test_branch_weights(trial, epsilon, branch):
    t = trial.tuning
    t.epsilon = epsilon
    nodes = {i: node({"country": [i]}, t) for i in ("a", "b")}
    nodes["a"].update(visits=1, tau=2)
    # One observed selection of a. Three common unknown strata, one distinct country.
    s, mode, p = choose("adaptive", list(nodes), nodes, 0, ["a"], t, Random(9))
    weights = [0.5 / 2, 0.625] if epsilon else [2 * 0.5, 0.625]
    assert mode == branch and p == pytest.approx(
        weights[list(nodes).index(s)] / sum(weights)
    )


def test_bounds(trial):
    trial.tuning.tau_min = 0.95
    trial.tuning.tau_max = 1.05
    after = step(
        start(trial, "fixed", {"a": {}, "b": {}}), lambda s, d: Page({}, "x"), evidence
    )
    assert sorted(n["tau"] for n in after["nodes"].values()) == [0.95, 1.05]


def test_restore_replay_and_interruption(trial, tmp_path, monkeypatch):
    world = World(trial.world)
    state = start(trial, "adaptive", world.seeds())
    for _ in range(5):
        state = step(state, world.fetch, world.verify)
    original = deepcopy(state)
    path = tmp_path / "checkpoint.gz"
    checkpoint.save(path, state)
    expected = step(state, world.fetch, world.verify)
    with pytest.raises(RuntimeError):
        step(state, lambda *args: (_ for _ in ()).throw(RuntimeError()), world.verify)
    assert state == original

    def interrupt(*args):
        raise OSError("simulated failure before atomic replacement")

    monkeypatch.setattr(checkpoint.os, "replace", interrupt)
    with pytest.raises(OSError):
        checkpoint.save(path, expected)
    restored = checkpoint.load(path)
    assert restored == original and list(tmp_path.iterdir()) == [path]
    assert step(restored, world.fetch, world.verify) == expected


def test_full_trial_and_logged_evidence(trial):
    world = World(trial.world)
    for policy in ("adaptive", "fixed", "random"):
        state = start(trial, policy, world.seeds())
        for day in range(trial.world.days):
            state = step(state, world.fetch, world.verify)
            row = state["history"][-1]
            assert (
                sum(e["cost"] for e in row["events"])
                == row["spent"]
                == trial.requests_per_day
            )
            assert all(
                e["source"] in e["eligible"] and 0 < e["probability"] <= 1
                for e in row["events"]
            )
        assert len(state["nodes"]) > trial.world.visible
        discoveries = [
            e for r in state["history"] for e in r["events"] if e["outcome"] == "unique"
        ]
        assert (
            len(state["seen"])
            == len(discoveries)
            == len({e["evidence"]["canonical"] for e in discoveries})
        )
