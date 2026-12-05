"""Bounded Tavily basic search, URL-only output; no scraping or retries."""
import json
import os
from engine.sources.transport import PinnedHTTPS, MAX_BYTES
from engine.sources.social import PLATFORMS

PROVIDER={"id":"tavily","permission":"approved","reviewed_on":"2026-11-28",
          "permission_reference":"https://help.tavily.com/articles/1612400809-storing-caching-retaining-output",
          "durable_url_storage":True}

def search(query, key=None, connection=PinnedHTTPS, metadata=False):
    key=key or os.environ.get("TAVILY_API_KEY")
    if not key:raise RuntimeError("Missing TAVILY_API_KEY")
    domain=next((domain for domain,prefix in PLATFORMS.values() if query.startswith(prefix+" ")),None)
    if not domain:raise ValueError("Unsupported social query")
    body=json.dumps({"query":query,"search_depth":"basic","auto_parameters":False,
                     "max_results":10,"include_domains":[domain],
                     "include_answer":False,"include_raw_content":False,"include_images":False})
    conn=connection("api.tavily.com",443,timeout=20)
    try:
        conn.request("POST","/search",body=body,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json","Accept-Encoding":"identity"})
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError("Search HTTP status "+str(response.status))
        raw=response.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("Response too large")
        data=json.loads(raw)
        if not isinstance(data,dict) or not isinstance(data.get("results"),list):raise ValueError("Invalid search response")
        rows=[x for x in data["results"][:10] if isinstance(x,dict) and isinstance(x.get("url"),str)]
        if metadata:
            from engine.sources.social_extract import classify
            return [{"url":x["url"],**classify(x.get("title"),x.get("content"))} for x in rows]
        return [x["url"] for x in rows]
    finally:conn.close()
