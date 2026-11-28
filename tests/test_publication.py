from datetime import datetime,timezone
import pytest
from engine.storage.publication import export,write_catalog
from engine.agents.live import initial
from engine.config.simulation import Tuning
from engine.models import Catalog

T=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)

def test_test_checkpoint_rejected():
    with pytest.raises(ValueError):
        export(initial(T),{})

def test_empty_live_catalog(tmp_path):
    state=initial(T,"live")
    catalog=export(state,{})
    path=tmp_path/"opportunities.json"
    write_catalog(path,catalog)
    assert Catalog.model_validate_json(path.read_bytes()).opportunities==[]
