"""Version 1 contracts for publication and experimental configuration."""
from datetime import date
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import (
    AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field, HttpUrl,
    StringConstraints, model_validator,
)


def public_link(url: HttpUrl) -> HttpUrl:
    if url.username or url.password:
        raise ValueError("Announcement URLs must omit credentials")
    return url


Link = Annotated[HttpUrl, AfterValidator(public_link)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Probability = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(Record):
    source_id: Text
    source_url: Link
    run_id: Text
    adapter_version: Text


class Opportunity(Record):
    id: UUID
    title: Text
    institution: Text | None = None
    research_group: Text | None = None
    supervisor: Text | None = None
    category: Literal["undergraduate research", "summer internship or REU",
                      "research assistantship", "graduate research", "funded PhD",
                      "doctoral studentship", "postdoc", "postdoctoral fellowship"] | None = None
    discipline: Text | None = None
    keywords: list[Text] | None = None
    country: Text | None = None
    city: Text | None = None
    funding_status: Literal["funded", "partially funded", "unfunded"] | None = None
    funding_amount: Text | None = None
    eligibility: Text | None = None
    international_eligibility: Literal["yes", "no", "conditional"] | None = None
    deadline: date | None = None
    expected_start: date | None = None
    positions: Annotated[int, Field(gt=0)] | None = None
    summary: Text
    original_url: Link
    application_url: Link | None = None
    platform: Text
    published_on: date | None = None
    discovered_at: AwareDatetime
    last_verified_at: AwareDatetime | None = None
    confidence: Probability | None = None
    verification: Literal["verified", "unverified"]
    status: Literal["upcoming", "open", "closed", "expired", "unknown"]
    agent_id: Text
    provenance: Annotated[list[Evidence], Field(min_length=1)]
    duplicate_of: UUID | None = None

    @model_validator(mode="after")
    def check_history(self) -> Self:
        if self.last_verified_at and self.last_verified_at < self.discovered_at:
            raise ValueError("Verification predates discovery")
        if self.verification == "verified" and (self.last_verified_at is None or self.confidence is None):
            raise ValueError("Verified records require verification time and confidence")
        if self.id == self.duplicate_of:
            raise ValueError("A record cannot duplicate itself")
        return self


class Catalog(Record):
    schema_version: Literal[1]
    opportunities: list[Opportunity]

    @model_validator(mode="after")
    def publishable(self) -> Self:
        ids = {item.id for item in self.opportunities}
        if len(ids) != len(self.opportunities):
            raise ValueError("Duplicate publication ID")
        if any(item.verification != "verified" or item.duplicate_of for item in self.opportunities):
            raise ValueError("Publish only verified canonical records")
        return self


class Parameters(Record):
    epsilon: Probability
    rho: Probability
    alpha: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    beta: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    tau_min: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    tau_max: Annotated[float, Field(gt=0, allow_inf_nan=False)]

    @model_validator(mode="after")
    def ordered_bounds(self) -> Self:
        if self.tau_min >= self.tau_max:
            raise ValueError("tau_min must be below tau_max")
        return self
