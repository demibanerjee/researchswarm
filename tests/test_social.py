import pytest
from engine.sources.social import plans,post_url,scout
from engine.sources.admission import empty_queue
from engine.config.simulation import Tuning
def test_social_plans_and_urls():
    assert len(plans())==60
    assert post_url("x","https://twitter.com/a/status/123?s=1")=="https://x.com/a/status/123"
    assert post_url("linkedin","https://www.linkedin.com/posts/example?tracking=1")=="https://linkedin.com/posts/example"
    assert post_url("instagram","https://www.instagram.com/p/abc/")=="https://instagram.com/p/abc"
    assert post_url("x","https://x.com.evil.test/a/status/123") is None
def test_policy_gate_and_budget():
    tuning=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
    state={};queue=empty_queue()
    def fake(q):
        return ["https://linkedin.com/posts/example","https://instagram.com/p/abc","https://x.com/a/status/123"]
    with pytest.raises(PermissionError):scout(state,queue,tuning,{},fake)
    assert not state and not queue["items"]
    report=scout(state,queue,tuning,{"id":"fixture","permission":"approved","permission_reference":"fixture only","reviewed_on":"2026-11-28","durable_url_storage":True},fake,limit=3)
    assert report["spent"]==3
    assert queue["items"]
    assert all(x["status"]=="pending" for x in queue["items"].values())
    assert all(x["reward"]==0 for x in report["events"])
    assert all(n["tau"]==.9 for n in state["nodes"].values())
