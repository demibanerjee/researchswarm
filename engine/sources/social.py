"""Provider-independent social search planning. No direct platform requests.

A provider must be separately reviewed and explicitly authorized for durable
URL storage. Candidate URLs are not vacancy evidence.
"""
from random import Random
from urllib.parse import urlsplit, urlunsplit
import re
from engine.agents.run import node
from engine.algorithms.selection import choose
from engine.sources.admission import submit
from engine.sources.transport import Budget

PLATFORMS={
    "linkedin":("linkedin.com","site:linkedin.com/posts/"),
    "instagram":("instagram.com","site:instagram.com/p/"),
    "x":("x.com","site:x.com"),
}
TOPICS=("quantum optics","integrated photonics","nonlinear optics","quantum information","ultrafast optics")
ROLES=("PhD position","postdoctoral position","research internship","research assistant")
def plans():
    return {f"{p}:{i}:{j}":{"platform":p,"query":f'{site} "{topic}" "{role}"',
             "labels":{"country":["unknown"],"institution":[p],"discipline":[topic],"category":[role]}}
            for p,(_,site) in PLATFORMS.items()
            for i,topic in enumerate(TOPICS) for j,role in enumerate(ROLES)}

def post_url(platform,url):
    if not isinstance(url,str):return None
    try:
        u=urlsplit(url)
        host=u.hostname or ""
        if u.scheme!="https" or u.username or u.password or u.port not in (None,443):return None
        host=host.lower().removeprefix("www.")
        path=u.path.rstrip("/")
        if platform=="linkedin" and host=="linkedin.com" and re.fullmatch(r"/(?:posts/[^/]+|feed/update/urn:li:activity:[0-9]+)",path):pass
        elif platform=="instagram" and host=="instagram.com" and re.fullmatch(r"/(?:p|reel)/[A-Za-z0-9_-]+",path):pass
        elif platform=="x" and host in ("x.com","twitter.com") and re.fullmatch(r"/[A-Za-z0-9_]+/status/[0-9]+",path):host="x.com"
        else:return None
        return urlunsplit(("https",host,path,"",""))
    except ValueError:return None

def scout(state,queue,tuning,provider,search,limit=3,now=None,platform=None):
    if not all(provider.get(k) for k in ("id","permission_reference","reviewed_on")) or provider.get("permission")!="approved" or provider.get("durable_url_storage") is not True:
        raise PermissionError("Search provider and durable URL storage require review")
    budget=Budget(limit)
    day=state.setdefault("day",0);nodes=state.setdefault("nodes",{});recent=state.setdefault("recent",[])
    specs=plans()
    for key,spec in specs.items():nodes.setdefault(key,node(spec["labels"],tuning))
    eligible=[k for k in specs if (platform is None or specs[k]["platform"]==platform) and (nodes[k]["last"] is None or day-nodes[k]["last"]>=tuning.revisit_interval)]
    events=[];rng=Random(f"social:{day}")
    while eligible and budget.spent<budget.limit:
        key,branch,probability=choose("adaptive",eligible,nodes,day,recent,tuning,rng)
        spec=specs[key];event={"query_id":key,"branch":branch,"probability":probability,"eligible":eligible[:],"cost":1,"candidate_ids":[],"reward":0}
        eligible.remove(key);n=nodes[key];n["last"]=day;n["visits"]+=1;recent.append(key)
        budget.charge()
        try:
            from itertools import islice
            for raw in islice(search(spec["query"]),50):
                url=post_url(spec["platform"],raw.get("url") if isinstance(raw,dict) else raw)
                if url:
                    item=submit(queue,url,key,"automatic",now=now)
                    if isinstance(raw,dict):
                        queue["items"][item]["assessment"]={k:v for k,v in raw.items() if k in ("assessment","category","topics","deadline")}
                    event["candidate_ids"].append(item)
            event["candidate_ids"]=sorted(set(event["candidate_ids"]))
            event["outcome"]="acquired"
        except (OSError,RuntimeError,ValueError):
            event["outcome"]="error"
        events.append(event)
    state["recent"]=recent[-tuning.window:]
    if events:
        for key in specs:
            n=nodes[key];n["tau"]=max(tuning.tau_min,min(tuning.tau_max,(1-tuning.rho)*n["tau"]))
        state["day"]=day+1
    return {"spent":budget.spent,"events":events,"classification":"unverified social candidates"}
