from pathlib import Path
import pytest
from engine.sources.admission import admitted, submit, empty_queue, read_queue, write_queue, canonical_url, read_registry

def test_permission_fail_closed():
    source = {"permission": "pending", "approved_urls": ["https://example.org/jobs"]}
    assert not admitted(source, "https://example.org/jobs")
    source.update(permission="approved", permission_reference="https://example.org/policy", reviewed_on="2026-11-28")
    assert admitted(source, "https://example.org/jobs")
    assert not admitted(source, "https://example.org/jobs/other")
    assert not admitted(source, "https://other.example.org/jobs")

def test_review_queue_recovery(tmp_path):
    queue = empty_queue()
    key = submit(queue, "https://example.org/call#fragment", "example")
    assert key == submit(queue, "https://example.org/call", "example")
    path = tmp_path / "queue.json.gz"
    write_queue(path, queue)
    assert read_queue(path) == queue
    assert queue["items"][key]["status"] == "pending"

@pytest.mark.parametrize("url", ["http://example.org", "https://a:b@example.org", "https://example.org:81"])
def test_reject_unsafe_url(url):
    with pytest.raises(ValueError):
        canonical_url(url)

def test_registry_starts_pending():
    registry = read_registry(Path("data/source_registry.json"))
    assert len(registry) >= 30
    assert all(not admitted(s, s["url"]) for s in registry.values())
