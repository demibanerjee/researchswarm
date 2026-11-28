"""Validated inputs shared by the CLI and replay tests."""

from typing import Annotated, Self

from pydantic import Field, model_validator

from engine.models import Parameters, Probability, Record, Text

Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Count = Annotated[int, Field(gt=0)]


class Tuning(Parameters):
    initial_tau: Positive = 1
    window: Count = 50
    age_cap: Count = 10
    half_life: Positive = 30
    unknown_freshness: Probability = 0.5
    prior_success: Positive = 1
    prior_failure: Positive = 1
    revisit_interval: Count = 1

    @model_validator(mode="after")
    def initial_within_bounds(self) -> Self:
        if not self.tau_min <= self.initial_tau <= self.tau_max:
            raise ValueError("Initial pheromone must lie within bounds")
        return self


Labels = Annotated[list[Text], Field(min_length=1)]


class WorldConfig(Record):
    countries: Labels
    disciplines: Labels
    categories: Labels
    sources_per_institution: Count = 2
    multilabel_interval: Count = 3
    extra_links: Annotated[int, Field(ge=0)] = 1
    early_fraction: Probability = 0.5
    seed: int = 731
    sources: Count = 32
    visible: Count = 12
    days: Count = 100
    shift: Count = 50
    hot_probability: Probability = 0.93
    cold_probability: Probability = 0.10
    fetch_failure: Probability = 0.06
    verification_failure: Probability = 0.08
    duplicate_probability: Probability = 0.18
    expired_probability: Probability = 0.14
    unknown_date_probability: Probability = 0.12
    max_age: Count = 24
    confidence_min: Probability = 0.72

    @model_validator(mode="after")
    def valid_world(self) -> Self:
        if not self.visible <= self.sources or self.shift >= self.days:
            raise ValueError("Invalid visible frontier or shift day")
        return self


class Trial(Record):
    world: WorldConfig
    tuning: Tuning
    policy_seed: int = 481
    requests_per_day: Count = 8
