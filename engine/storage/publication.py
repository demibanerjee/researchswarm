"""Fail-closed export from a reviewed live checkpoint.

No automatic publication or source admission. Registry review and fresh
evidence are necessary; the caller must audit the snapshot's provenance.
"""
import re
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from engine.models import Catalog, Opportunity
from engine.sources.admission import admitted

def export(snapshot, registry, now=None):
    if snapshot.get("classification") != "live":
        raise ValueError("Only live checkpoints can be exported")
    now = now or datetime.now(timezone.utc)
    accepted = []
    for key, raw in sorted(snapshot["records"].items()):
        record = Opportunity.model_validate(raw)
        if str(record.id) != key or record.verification != "verified" or record.status != "open" or record.duplicate_of:
            continue
        if not record.deadline or record.deadline <= now.date() or not record.last_verified_at:
            continue
        if not timedelta(0) <= now-record.last_verified_at <= timedelta(hours=24):
            continue
        # Require corroborating decision in the actual candidate queue.
        for item in snapshot["queue"]["items"].values():
            decision = item.get("decision", {})
            source = registry.get(item["source_id"], {})
            if (item["status"] != "open" or decision.get("canonical") != key
                or decision.get("status") != "open" or decision.get("record",{}).get("id") != key
                or not admitted(source,item["url"]) or source.get("official_detail") is not True
                or source.get("publication_approved") is not True):
                continue
            proof = decision.get("evidence", {})
            if proof.get("source_url") != item["url"] or not re.fullmatch(r"[0-9a-f]{64}", str(proof.get("sha256", ""))):
                continue
            if not any(str(p.source_url)==item["url"] and p.run_id==proof.get("run_id") and p.source_id==item["source_id"] for p in record.provenance):
                continue
            if proof.get("checked_at") != record.last_verified_at.isoformat():
                continue
            # All fields except merged provenance must match the verified decision.
            checked = Opportunity.model_validate(decision["record"])
            if checked.model_dump(exclude={"provenance"}) != record.model_dump(exclude={"provenance"}):
                continue
            if not any(row["run_id"]==proof.get("run_id") and any(e.get("id")==item["id"] and e.get("canonical")==key and e.get("status")=="open" for e in row.get("verification",[])) for row in snapshot["history"]):
                continue
            accepted.append(record)
            break
    return Catalog(schema_version=1,opportunities=accepted)

def write_catalog(path: Path, catalog: Catalog):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = None
    try:
        with NamedTemporaryFile(dir=path.parent,delete=False,mode="w",encoding="utf-8") as stream:
            tmp = Path(stream.name)
            stream.write(catalog.model_dump_json(indent=2)+"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp,path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
