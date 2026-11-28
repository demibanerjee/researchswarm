import json
import pytest
from engine.sources.adapters import extract
def test_syndicated_feed():
    body=json.dumps({"version":"https://jsonfeed.org/version/1.1","items":[
        {"title":"Quantum optics PhD","url":"https://example.org/job","_jobposting":{"title":"Quantum optics PhD"}},
        {"title":"Ignored","url":"https://example.org/other"}]}).encode()
    assert extract(body,"jsonfeed","https://example.org/jobs.json")==[{"title":"Quantum optics PhD","url":"https://example.org/job"}]
def test_invalid_feed():
    with pytest.raises(ValueError):
        extract(b'{}',"jsonfeed","https://example.org/jobs.json")
