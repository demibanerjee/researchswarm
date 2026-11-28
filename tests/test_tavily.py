import json
import pytest
from engine.sources.tavily import search
class Response:
    status=200
    def read(self,n):return b'{"results":[{"url":"https://linkedin.com/posts/example","content":"ignored"}]}'
class Connection:
    def __init__(self,host,port,timeout):assert host=="api.tavily.com"
    def request(self,method,path,body,headers):
        assert method=="POST" and path=="/search"
        d=json.loads(body)
        assert d["search_depth"]=="basic" and d["auto_parameters"] is False
        assert d["include_domains"]==["linkedin.com"]
        assert d["include_raw_content"] is False
    def getresponse(self):return Response()
    def close(self):pass
def test_url_only():
    assert search('site:linkedin.com/posts/ "quantum optics" "PhD position"',key="fixture",connection=Connection)==["https://linkedin.com/posts/example"]
def test_no_key(monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY",raising=False)
    with pytest.raises(RuntimeError):search("query")
