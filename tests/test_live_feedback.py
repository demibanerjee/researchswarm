import json
from datetime import datetime, timezone
from engine.agents.live import initial, iteration, run
from engine.config.simulation import Tuning

FEED="https://example.org/feed"
JOB="https://example.org/job"
T=Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
REG={"test":{"url":FEED,"approved_urls":[FEED,JOB],"permission":"approved",
 "permission_reference":"https://example.org/policy","reviewed_on":"2026-11-28",
 "adapter":"json","detail_adapter":"json","official_detail":True,"operator":"Fixture",
 "labels":{}}}

def loader(source,url,budget):
    budget.charge()
    if url==FEED:
        return json.dumps({"jobs":[{"title":"Research assistant","absolute_url":JOB}]}).encode()
    return json.dumps({"@type":"JobPosting","url":JOB,"title":"Research assistant",
        "hiringOrganization":{"name":"Fixture"},"datePosted":"2026-11-28",
        "validThrough":"2099-01-01","applicationUrl":JOB}).encode()

def test_feedback_and_duplicate(tmp_path):
    now=datetime.now(timezone.utc)
    # Fixture publication date must not depend on runner calendar.
    def current(source,url,budget):
        body=loader(source,url,budget)
        if url==JOB:
            p=json.loads(body);p["datePosted"]=now.date().isoformat()
            return json.dumps(p).encode()
        return body
    path=tmp_path/"live.json.gz"
    a=run(path,REG,T,2,now=now,loader=current)
    assert a["history"][-1]["spent"]==2
    assert len(a["records"])==1
    assert a["history"][-1]["rewards"]["test"]["reward"]>0
    assert a["swarm"]["nodes"]["test"]["tau"]>1
    b=run(path,REG,T,2,loader=current)
    assert len(b["records"])==1
    assert b["history"][-1]["rewards"]["test"]["reward"]==0
    assert b["swarm"]["nodes"]["test"]["tau"]<a["swarm"]["nodes"]["test"]["tau"]
    assert b["edges"]==[["test",JOB]]

def test_no_approved_sources():
    a=initial(T)
    b=iteration(a,{},T,2,loader=loader)
    assert b["history"][-1]["spent"]==0
    assert not b["records"]
    assert a["swarm"]=={}
