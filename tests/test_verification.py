import json
from datetime import datetime, timezone
import pytest
from engine.sources.admission import empty_queue, submit
from engine.sources.transport import Budget
from engine.verification.lifecycle import evaluate, process

URL = "https://example.org/job/1"
NOW = datetime(2030, 1, 10, tzinfo=timezone.utc)

def fixture(url=URL, **changes):
    p = {"@type":"JobPosting","title":"Research Assistant","url":url,
         "hiringOrganization":{"name":"Synthetic University"},
         "identifier":{"value":"123"},"datePosted":"2030-01-01",
         "validThrough":"2030-02-01","applicationUrl":"https://example.org/apply"}
    p.update(changes)
    return json.dumps(p).encode()

def setup(urls=(URL,)):
    source={"permission":"approved","permission_reference":"https://example.org/policy",
            "reviewed_on":"2030-01-01","approved_urls":list(urls),"operator":"Synthetic University",
            "official_detail":True,"detail_adapter":"json"}
    q=empty_queue()
    for url in urls:
        key=submit(q,url,"test")
        q["items"][key]["discovered_at"]="2030-01-09T00:00:00+00:00"
    return q,source

@pytest.mark.parametrize("changes,expected",[
    ({},"open"),({"status":"closed"},"closed"),({"validThrough":"2030-01-01"},"expired"),
    ({"applicationOpens":"2030-01-20"},"upcoming"),({"validThrough":None},"unknown"),
    ({"validThrough":"2030-01-10"},"unknown"),({"datePosted":"2030-01-11"},"unknown"),
    ({"title":"Accountant"},"unknown"),({"applicationUrl":None},"unknown"),
    ({"datePosted":"not a date"},"unknown"),({"applicationOpens":"2030-03-01"},"unknown"),
])
def test_lifecycle(changes,expected):
    q,s=setup()
    item=next(iter(q["items"].values()))
    assert evaluate(item,s,fixture(**changes),NOW,"test")["status"] == expected

def test_pending_source_and_malformed():
    q,s=setup()
    item=next(iter(q["items"].values()))
    assert evaluate(item,s,b"invalid",NOW,"test")["status"] == "unknown"
    s["permission"]="pending"
    assert evaluate(item,s,fixture(),NOW,"test")["reason"] == "detail_not_approved"

def test_budget_duplicate_and_provenance():
    q,s=setup((URL,"https://example.org/job/alias"))
    def loader(source,url,budget):
        budget.charge()
        return fixture(url)
    records,events=process(q,{"test":s},Budget(1),"first",NOW,loader)
    assert len(records)==1 and len(events)==1
    assert any(i["status"]=="pending" for i in q["items"].values())
    records,events=process(q,{"test":s},Budget(1),"second",NOW,loader,records)
    assert len(records)==1 and events[0]["status"]=="duplicate"
    assert len(next(iter(records.values()))["provenance"])==2

def test_failure_stays_pending():
    q,s=setup()
    def loader(source,url,budget):
        budget.charge()
        raise OSError("offline")
    records,events=process(q,{"test":s},Budget(1),"test",NOW,loader)
    assert not records and events[0]["cost"]==1
    assert next(iter(q["items"].values()))["status"]=="pending"
