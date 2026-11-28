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

def test_reviewed_export_and_tampering():
    from copy import deepcopy
    import json
    from engine.agents.live import iteration
    now=datetime(2030,1,10,tzinfo=timezone.utc)
    feed="https://example.org/feed"
    job="https://example.org/job"
    registry={"reviewed":{"url":feed,"approved_urls":[feed,job],"permission":"approved",
        "permission_reference":"https://example.org/policy","reviewed_on":"2030-01-01",
        "adapter":"json","detail_adapter":"json","official_detail":True,
        "publication_approved":True,"operator":"Synthetic fixture","labels":{}}}
    def loader(source,url,budget):
        budget.charge()
        if url==feed:
            return json.dumps({"jobs":[{"title":"Research assistant","absolute_url":job}]}).encode()
        return json.dumps({"@type":"JobPosting","url":job,"title":"Research assistant",
            "hiringOrganization":{"name":"Synthetic fixture"},"datePosted":"2030-01-01",
            "validThrough":"2030-02-01","applicationUrl":job}).encode()
    # In-memory synthetic fixture exercising the live export gate only.
    # Never persist this snapshot or publish its output.
    state=iteration(initial(T,"live"),registry,T,2,now,loader)
    assert len(export(state,registry,now).opportunities)==1
    revoked=deepcopy(registry)
    revoked["reviewed"]["publication_approved"]=False
    assert not export(state,revoked,now).opportunities
    tampered=deepcopy(state)
    next(iter(tampered["records"].values()))["title"]="Altered title"
    assert not export(tampered,registry,now).opportunities
    missing=deepcopy(state)
    missing["history"]=[]
    assert not export(missing,registry,now).opportunities
    from datetime import timedelta
    assert not export(state,registry,now+timedelta(hours=25)).opportunities
