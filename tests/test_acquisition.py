import pytest
from engine.sources.adapters import extract
from engine.sources.transport import Budget, fetch
from engine.sources.discover import pilot
from engine.config.simulation import Tuning
from engine.sources.admission import empty_queue

def test_rss_and_atom():
    assert extract(b'<rss><channel><item><title>PhD</title><link>https://example.org/1</link></item></channel></rss>', 'rss', 'https://example.org') == [{"title":"PhD","url":"https://example.org/1"}]
    assert extract(b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>RA</title><link href="/2"/></entry></feed>', 'atom', 'https://example.org') == [{"title":"RA","url":"https://example.org/2"}]

def test_structured():
    assert extract(b'<script type="application/ld+json">{"@type":"JobPosting","title":"Postdoc","url":"/3"}</script>', 'html', 'https://example.org')[0]["title"] == "Postdoc"
    assert extract(b'{"jobs":[{"title":"RA","absolute_url":"https://example.org/4"}]}','json','https://example.org')[0]["title"] == "RA"

def test_budget_and_permission():
    b = Budget(1)
    with pytest.raises(PermissionError):
        fetch({}, "https://example.org", b)
    assert b.spent == 0
    b.charge()
    with pytest.raises(RuntimeError):
        b.charge()

def test_pilot_fixture():
    source = {"url":"https://example.org/feed","approved_urls":["https://example.org/feed"],"permission":"approved","permission_reference":"https://example.org/policy","reviewed_on":"2026-11-28","adapter":"rss","labels":{}}
    def loader(source, url, budget):
        budget.charge()
        return b'<rss><channel><item><title>PhD</title><link>https://example.org/1</link></item></channel></rss>'
    tuning = Tuning(epsilon=.25,rho=.1,alpha=1,beta=1,tau_min=.1,tau_max=10)
    state, queue = {}, empty_queue()
    result = pilot({"fixture":source},state,queue,tuning,1,loader)
    assert result["spent"] == 1
    assert len(queue["items"]) == 1
    assert result["events"][0]["reward"] == 0
    assert state["nodes"]["fixture"]["tau"] == pytest.approx(.9)
