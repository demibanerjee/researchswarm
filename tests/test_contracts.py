import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from engine.models import Catalog, Opportunity, Parameters
from engine.validate import validate

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def record():
    url = "https://example.org/synthetic"
    return dict(id="00000000-0000-4000-8000-000000000001", title="Synthetic fixture",
                summary="Only used in tests.", original_url=url, platform="fixture",
                discovered_at="2026-01-01T00:00:00Z", agent_id="fixture",
                provenance=[dict(source_id="fixture", source_url=url, run_id="test", adapter_version="1")],
                verification="verified", last_verified_at="2026-01-02T00:00:00Z",
                confidence=0.9, status="unknown")


def test_repository_contracts():
    validate(ROOT)


def test_missing_values_round_trip(record):
    item = Opportunity(**record)
    assert item.deadline is None and item.funding_status is None
    assert Opportunity.model_validate_json(item.model_dump_json()) == item


@pytest.mark.parametrize("change", [
    {"original_url": "file:///etc/hosts"}, {"confidence": 1.01}, {"positions": 0},
    {"last_verified_at": None}, {"last_verified_at": "2025-01-01T00:00:00Z"},
    {"duplicate_of": "00000000-0000-4000-8000-000000000001"}, {"provenance": []},
    {"discovered_at": "2026-01-01T00:00:00"}, {"title": " "},
])
def test_invalid_records(record, change):
    with pytest.raises(ValidationError):
        Opportunity(**(record | change))


@pytest.mark.parametrize("change", [{"verification": "unverified"},
                                     {"duplicate_of": "00000000-0000-4000-8000-000000000002"}])
def test_publication_gate(record, change):
    with pytest.raises(ValidationError):
        Catalog(schema_version=1, opportunities=[record | change])


def test_duplicate_id(record):
    with pytest.raises(ValidationError):
        Catalog(schema_version=1, opportunities=[record, record])


@pytest.mark.parametrize("change", [{"epsilon": -0.1}, {"rho": 1.1}, {"tau_min": 12}, {"alpha": -1}])
def test_invalid_parameters(change):
    defaults = json.loads((ROOT / "engine/config/defaults.json").read_text())
    with pytest.raises(ValidationError):
        Parameters(**(defaults | change))
