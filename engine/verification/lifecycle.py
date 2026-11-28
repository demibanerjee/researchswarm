"""Conservative structured verification for Phase 3C.

Only an admitted official detail URL can supply evidence. A deadline is
not by itself sufficient: require a research role, institution, dated
posting and explicit application link on that same record.
"""
from copy import deepcopy
import hashlib
import json
import re
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from uuid import uuid5, NAMESPACE_URL

from engine.models import Opportunity, Catalog
from engine.sources.admission import admitted, canonical_url
from engine.sources.adapters import MAX_BYTES
from engine.sources.transport import Budget, fetch

ROLE = (
    (r"\b(postdoctoral fellow|postdoc(?:toral)? fellowship)\b", "postdoctoral fellowship"),
    (r"\b(postdoc(?:toral)?|post-doc)\b", "postdoc"),
    (r"\b(funded phd|fully funded doctoral)\b", "funded PhD"),
    (r"\b(ph\.?d\.?|doctoral studentship|doctoral candidate)\b", "doctoral studentship"),
    (r"\b(research assistantship|research assistant)\b", "research assistantship"),
    (r"\b(undergraduate research)\b", "undergraduate research"),
    (r"\b(research internship|research experience for undergraduates|reu)\b", "summer internship or REU"),
    (r"\b(graduate research)\b", "graduate research"),
)

def role(title):
    return next((category for pattern, category in ROLE if re.search(pattern, title, re.I)), None)

def day(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Date must be a string")
    if len(value) == 10:
        return date.fromisoformat(value)
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()

def text(value):
    return value.strip() if isinstance(value, str) and value.strip() else None

def link(value, base):
    return canonical_url(urljoin(base, value)) if text(value) else None

class StructuredParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.active = False
        self.docs = []
    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.active = dict(attrs).get("type", "").lower() == "application/ld+json"
    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False
    def handle_data(self, data):
        if self.active:
            self.docs.append(json.loads(data))

def postings(body, kind):
    if len(body) > MAX_BYTES:
        raise ValueError("Response too large")
    if kind == "html":
        p = StructuredParser()
        p.feed(body.decode("utf-8"))
        stack = p.docs[:]
    elif kind == "json":
        stack = [json.loads(body)]
    else:
        raise ValueError("Only structured detail pages supported")
    result = []
    while stack:
        obj = stack.pop()
        if isinstance(obj, list):
            stack.extend(obj)
        elif isinstance(obj, dict):
            if obj.get("@type") == "JobPosting":
                result.append(obj)
            elif "@graph" in obj:
                stack.append(obj["@graph"])
    return result

def evaluate(item, source, body, now, run_id):
    """Return decision plus evidence; no network or implicit trust."""
    url = item["url"]
    if not admitted(source, url) or source.get("official_detail") is not True:
        return {"status":"unknown","reason":"detail_not_approved"}
    evidence = {"source_url":url, "sha256":hashlib.sha256(body).hexdigest(),
                "checked_at":now.isoformat(), "run_id":run_id}
    def result(status, reason, **extra):
        return {"status":status,"reason":reason,"evidence":evidence,**extra}
    try:
        records = [p for p in postings(body, source.get("detail_adapter")) if link(p.get("url"),url) == url]
        if len(records) != 1:
            return result("unknown","missing_or_ambiguous_record")
        p = records[0]
        title = text(p.get("title"))
        institution = p.get("hiringOrganization")
        institution = text(institution.get("name")) if isinstance(institution,dict) else None
        category = role(title or "")
        if not title or not institution or not category:
            return result("unknown","unsupported_research_role_or_institution")
        published, deadline, opens = (day(p.get(k)) for k in ("datePosted","validThrough","applicationOpens"))
        if published and published > now.date():
            return result("unknown","future_publication")
        if opens and deadline and opens > deadline:
            return result("unknown","conflicting_dates")
        status = text(p.get("status"))
        status = status.casefold() if status else None
        if status in {"closed","filled","withdrawn","cancelled"}:
            return result("closed","explicit_closure")
        if deadline and deadline < now.date():
            return result("expired","past_deadline")
        if opens and opens > now.date():
            return result("upcoming","future_opening")
        # Do not infer active recruitment from accessible pages or rolling text.
        application = link(p.get("applicationUrl"),url)
        if status not in (None,"open","active") or not published or not deadline or not application:
            return result("unknown","insufficient_active_evidence")
        if deadline == now.date():
            return result("unknown","deadline_day_timezone_uncertain")
        # No untrusted application domain is fetched automatically.
        identity = p.get("identifier")
        identifier = text(identity.get("value")) if isinstance(identity,dict) else None
        # Identifiers are scoped to the reviewed operator, not globally unique.
        operator = text(source.get("operator"))
        key = ("vacancy:" + operator.casefold() + ":" + identifier) if operator and identifier else "url:" + url
        canonical = str(uuid5(NAMESPACE_URL,key))
        normalized = Opportunity(
            id=canonical,title=title,institution=institution,category=category,
            summary=title + " — " + institution,original_url=url,application_url=application,
            platform="official detail page",published_on=published,deadline=deadline,
            discovered_at=item["discovered_at"],last_verified_at=now,
            confidence=0.8,verification="verified",status="open",
            agent_id="verification:"+item["source_id"],
            provenance=[{"source_id":item["source_id"],"source_url":url,
                         "run_id":run_id,"adapter_version":"phase3c-v1"}],
        )
        return result("open","dated_structured_official_listing",
                      canonical=canonical,record=normalized.model_dump(mode="json"))
    except (ValueError, TypeError, OverflowError, AttributeError):
        return result("unknown","invalid_structured_evidence")

def process(queue, registry, budget, run_id, now=None, loader=fetch, records=None):
    """Process pending entries within a shared budget, preserving deferred work.

    records is an INTERNAL verified-candidate map, not the public catalog.
    A caller must save queue and records together; no automatic publication.
    """
    now = now or datetime.now(timezone.utc)
    records = {} if records is None else records
    events = []
    for item in queue["items"].values():
        if item["status"] not in {"pending","unknown"}:
            continue
        if budget.spent >= budget.limit:
            break
        source = registry.get(item["source_id"],{})
        if not admitted(source,item["url"]) or source.get("official_detail") is not True:
            continue
        before = budget.spent
        try:
            body = loader(source,item["url"],budget)
            decision = evaluate(item,source,body,now,run_id)
        except Exception as exc:
            # Leave retryable failures pending. Never turn a failed fetch into closure.
            events.append({"id":item["id"],"status":"pending","reason":type(exc).__name__,
                           "cost":budget.spent-before})
            continue
        item["status"] = decision["status"]
        item["decision"] = decision
        if decision["status"] == "open":
            key = decision["canonical"]
            if key in records:
                existing = records[key]
                for entry in decision["record"]["provenance"]:
                    if entry not in existing["provenance"]:
                        existing["provenance"].append(entry)
                item["status"] = "duplicate"
            else:
                records[key] = deepcopy(decision["record"])
        events.append({"id":item["id"],"status":item["status"],"reason":decision["reason"],
                       "cost":budget.spent-before,"canonical":decision.get("canonical")})
    Catalog.model_validate({"schema_version":1,"opportunities":list(records.values())})
    return records, events
