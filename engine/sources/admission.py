"""Phase 3 admission and durable candidate queue. No network access for pending sources."""
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid5, NAMESPACE_URL
from pathlib import Path
import json
from engine.storage.checkpoint import save, load

def canonical_url(value):
    p = urlsplit(value)
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.port not in (None, 443):
        raise ValueError("Only credential-free HTTPS URLs are accepted")
    return urlunsplit(("https", p.hostname.lower(), p.path or "/", p.query, ""))

def admitted(source, url):
    if source.get("permission") != "approved" or not source.get("permission_reference") or not source.get("reviewed_on"):
        return False
    try:
        target = canonical_url(url)
        return target in {canonical_url(v) for v in source.get("approved_urls", [])}
    except ValueError:
        return False

def empty_queue():
    return {"version": 1, "items": {}}

def submit(queue, url, source_id, origin="submitted", now=None):
    url = canonical_url(url)
    key = str(uuid5(NAMESPACE_URL, url))
    if key not in queue["items"]:
        queue["items"][key] = {
            "id": key, "url": url, "source_id": source_id,
            "origin": origin, "status": "pending",
            "discovered_at": (now or datetime.now(timezone.utc)).isoformat(),
        }
    return key

def read_queue(path: Path):
    return load(path) if path.exists() else empty_queue()

def write_queue(path: Path, queue):
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, queue)

def read_registry(path: Path):
    data = json.loads(path.read_text())
    sources = data["sources"]
    if len({s["id"] for s in sources}) != len(sources):
        raise ValueError("Duplicate source ID")
    return {s["id"]: s for s in sources}
