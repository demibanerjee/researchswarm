"""Conservative, transient search excerpt classification; never a vacancy verification."""
import re
from datetime import date
ROLE=re.compile(r"\b(postdoc(?:toral)?|ph\.?d\.?|doctoral studentship|research assistant(?:ship)?|research intern(?:ship)?|undergraduate research|graduate research)\b",re.I)
FIELD=re.compile(r"\b(quantum|photonics?|optics?|optical|lasers?|spectroscopy|optomechanics?)\b",re.I)
CALL=re.compile(r"\b(hiring|recruiting|applications? (?:are )?(?:open|invited)|looking for|seeking|vacancy|open position|apply|studentship|opening)\b",re.I)
CLOSED=re.compile(r"\b(applications? (?:are |now )?closed|position (?:is |has been )?filled|no longer accepting|deadline has passed)\b",re.I)
TOPIC_PATTERNS={"quantum optics":r"quantum optics|quantum optical","integrated photonics":r"integrated photonics|silicon photonics|photonic integrated","nonlinear optics":r"nonlinear opt|non-linear opt","ultrafast optics":r"ultrafast|femtosecond","quantum information":r"quantum information|quantum communication","quantum computing":r"quantum comput","optical materials":r"optical materials","imaging and sensing":r"imaging|sensing|sensors?"}
def classify(title,excerpt,today=None):
    text=(str(title or "")+" "+str(excerpt or ""))[:12000]
    today=today or date.today()
    # Require an explicit ISO date following a deadline phrase; never infer year.
    match=re.search(r"\b(?:application deadline|closing date|apply by|deadline)\s*[:–-]?\s*(\d{4}-\d{2}-\d{2})\b",text,re.I)
    deadline=None
    if match:
        try:deadline=date.fromisoformat(match.group(1))
        except ValueError:pass
    if CLOSED.search(text) or (deadline and deadline<today):return {"assessment":"closed_or_expired"}
    role=ROLE.search(text)
    if not (role and FIELD.search(text) and CALL.search(text)):return {"assessment":"insufficient_evidence"}
    raw=role.group().lower()
    category="postdoc" if raw.startswith("postdoc") else "doctoral studentship" if raw.startswith(("ph","doctoral")) else "research assistantship" if raw.startswith("research assistant") else "summer internship or REU" if raw.startswith("research intern") else raw
    topics=[k for k,v in TOPIC_PATTERNS.items() if re.search(v,text,re.I)]
    # Only normalized research metadata, not copied social text or personal names.
    return {"assessment":"possible_opportunity","category":category,"topics":topics,"deadline":deadline.isoformat() if deadline else None}
