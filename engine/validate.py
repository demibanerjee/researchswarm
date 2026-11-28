"""Validate the tracked catalog and parameter files from the repository root."""
from pathlib import Path

from .models import Catalog, Parameters


def validate(root: Path) -> None:
    Catalog.model_validate_json((root / "data/opportunities.json").read_bytes())
    Parameters.model_validate_json((root / "engine/config/defaults.json").read_bytes())


if __name__ == "__main__":
    validate(Path.cwd())
    print("Catalog and parameters valid.")
