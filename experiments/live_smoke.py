"""One actual HTTPS request to our own public synthetic fixture; never publish."""
import json
from engine.config.simulation import Tuning
from engine.sources.admission import empty_queue
from engine.sources.discover import pilot

URL = "https://raw.githubusercontent.com/demibanerjee/researchswarm/phase3-live-discovery/tests/fixtures/public_smoke.json"

def main():
    source = {
        "url": URL, "approved_urls": [URL], "permission": "approved",
        "permission_reference": "https://github.com/demibanerjee/researchswarm",
        "reviewed_on": "2026-11-28", "adapter": "json",
        "labels": {"institution": ["synthetic test only"]},
    }
    tuning = Tuning(epsilon=.25, rho=.1, alpha=1, beta=1, tau_min=.1, tau_max=10)
    state, queue = {}, empty_queue()
    result = pilot({"owned-test-fixture": source}, state, queue, tuning, limit=1)
    print(json.dumps({"classification":"synthetic network smoke test", "run":result, "queue":queue, "state":state}, indent=2))
    assert result["spent"] == 1
    assert result["events"][0]["outcome"] == "acquired"
    assert len(queue["items"]) == 1
    assert result["events"][0]["reward"] == 0
    assert all(item["status"] == "pending" for item in queue["items"].values())

if __name__ == "__main__":
    main()
