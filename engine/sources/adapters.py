"""Bounded candidate extraction; no verification or publication implied."""
import json
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urljoin
from engine.sources.admission import canonical_url

MAX_BYTES = 2_000_000

def extract(body, kind, base):
    if len(body) > MAX_BYTES:
        raise ValueError("Response too large")
    rows = []
    def add(title, link):
        if not isinstance(title, str) or not isinstance(link, str) or not title.strip():
            return
        try:
            url = canonical_url(urljoin(base, link))
        except ValueError:
            return
        rows.append({"title": title.strip()[:500], "url": url})
    if kind in ("rss", "atom"):
        if b"<!DOCTYPE" in body.upper() or b"<!ENTITY" in body.upper():
            raise ValueError("XML declarations forbidden")
        root = ET.fromstring(body)
        for item in root.iter():
            if item.tag.split("}")[-1] not in ("item", "entry"):
                continue
            title, link = "", ""
            for child in item:
                tag = child.tag.split("}")[-1]
                if tag == "title":
                    title = "".join(child.itertext())
                elif tag == "link" and child.get("rel", "alternate") == "alternate":
                    link = child.get("href") or child.text or ""
            add(title, link)
    elif kind == "jsonfeed":
        doc = json.loads(body)
        if not isinstance(doc, dict) or not str(doc.get("version","")).startswith("https://jsonfeed.org/version/") or not isinstance(doc.get("items"),list):
            raise ValueError("Invalid JSON Feed")
        for item in doc["items"][:50]:
            if not isinstance(item,dict):
                continue
            posting = item.get("_jobposting")
            if not isinstance(posting,dict):
                continue
            add(posting.get("title") or item.get("title"), item.get("url"))
    elif kind in ("json", "html"):
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.active = False
                self.parts = []
            def handle_starttag(self, tag, attrs):
                self.active = tag == "script" and dict(attrs).get("type") == "application/ld+json"
            def handle_endtag(self, tag):
                if tag == "script":
                    self.active = False
            def handle_data(self, data):
                if self.active:
                    self.parts.append(data)
        docs = []
        if kind == "html":
            p = Parser()
            p.feed(body.decode("utf-8"))
            for chunk in p.parts:
                try:
                    docs.append(json.loads(chunk))
                except ValueError:
                    continue
        else:
            docs.append(json.loads(body))
        stack = docs[:]
        while stack:
            item = stack.pop()
            if isinstance(item, list):
                stack.extend(item)
            elif isinstance(item, dict):
                if item.get("@type") == "JobPosting" or "absolute_url" in item:
                    add(item.get("title"), item.get("url") or item.get("absolute_url"))
                for k in ("@graph", "jobs", "itemListElement", "item"):
                    if k in item:
                        stack.append(item[k])
    else:
        raise ValueError("Unsupported adapter")
    return list({r["url"]: r for r in rows}.values())
