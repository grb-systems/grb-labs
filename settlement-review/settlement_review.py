"""Settlement Review PROTO: offline review of supplied records, not a gate."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import sys

KEYS = ("relation_id", "attempt_id", "target", "operation", "effect")
LIMIT = 2 * 1024 * 1024
def string(x):
    return isinstance(x, str) and bool(x.strip())
def integer(x):
    return type(x) is int
def require(condition, detail):
    if not condition:
        raise ValueError(detail)
def obj(x, name):
    require(isinstance(x, dict), name + " must be an object")
    return x
def enum(x, values, name):
    require(isinstance(x, str) and x in values, "invalid " + name)
    return x
def review(packet):
    obj(packet, "packet")
    s = obj(packet["subject"], "subject")
    require(all(string(s[k]) for k in KEYS), "subject requires all identity fields")
    now = packet["as_of"]
    require(all(integer(v) for v in (now, s["start"], s["end"])) and s["start"] <= s["end"] <= now,
            "invalid subject interval or review time")
    owner = packet["accountable_owner"]
    require(owner is None or string(owner), "invalid owner")
    occ = obj(packet["occupation"], "occupation")
    oc = enum(occ["state"], ("occupied", "released", "lease_expired", "unknown"), "occupation")
    if oc != "unknown" and not string(occ.get("record_ref")):
        oc = "unknown"
    prot = obj(packet["protection"], "protection")
    pr = enum(prot["state"], ("restricted", "unresolved", "not_restricted_as_supplied"), "protection")
    if pr != "unresolved" and not string(prot.get("record_ref")):
        pr = "unresolved"
    c = obj(packet["continuation"], "continuation")
    cs = enum(c["standing"], ("absent", "unexamined", "qualified_as_supplied", "unresolved"), "continuation")
    if cs == "qualified_as_supplied":
        if not string(c.get("record_ref")) or not integer(c.get("expires_at")):
            cs = "unresolved"
        else:
            cs = "standing_as_supplied" if now < c["expires_at"] else "lapsed_as_supplied"
    elif cs == "unexamined":
        cs = "unresolved"
    records = packet["evidence"]
    require(isinstance(records, list) and len(records) <= 1000, "invalid evidence list or exceeds 1000 records")
    for e in records:
        obj(e,"evidence")
        require(string(e["id"]), "invalid evidence ID")
        b = obj(e["binding"],"evidence binding")
        require(all(string(b[k]) for k in KEYS),"invalid evidence binding")
        require(all(integer(e[k]) for k in ("window_start","window_end","observed_at")) and
                e["window_start"] <= e["window_end"] <= e["observed_at"], "invalid evidence interval")
        enum(e["reading"], ("executed","not_executed","not_observed","worker_report","timeout"), "reading")
        enum(e["coverage"], ("complete","partial","unknown"), "coverage")
        q=obj(e["qualification"],"qualification")
        enum(q["standing"], ("qualified_as_supplied","unexamined","unresolved"), "qualification")
    counts = Counter(e["id"] for e in records)
    eligible, excluded, readings = [], [], set()
    for e in records:
        reason = None
        if counts[e["id"]] > 1:
            reason = "duplicate_evidence_id"
        elif any(e["binding"][k] != s[k] for k in KEYS):
            reason = "binding_mismatch"
        elif e["observed_at"] > now:
            reason = "observation_after_review"
        elif not (e["window_start"] <= s["start"] <= s["end"] <= e["window_end"]):
            reason = "window_mismatch"
        elif (e["qualification"]["standing"] != "qualified_as_supplied" or
              not string(e["qualification"].get("basis_ref")) or not string(e.get("source_ref"))):
            reason = "qualification_missing"
        elif e["reading"] not in ("executed", "not_executed"):
            reason = "non_dispositive_reading"
        elif e["reading"] == "not_executed" and e["coverage"] != "complete":
            reason = "negative_coverage_incomplete"
        if reason:
            excluded.append({"id":e["id"],"reason":reason})
        else:
            eligible.append(e["id"])
            readings.add(e["reading"])
    outcome = ("contested" if len(readings) == 2 else
               next(iter(readings)) + "_as_supplied" if readings else "unestablished")
    return {"receipt":{"outcome":outcome,"eligible":eligible,"excluded":excluded,
                       "occupation":oc,"continuation":cs,"protection":pr,
                       "accountable_owner":owner,"retry_safety":"unassessed",
                       "operational_authority":"none_from_review","automatic_action":False},
            "supplied_record":packet,
            "limits":"Supplied assertions only; not authentication, source retrieval, live settlement, retry safety, authorization, enforcement or monitoring."}
def no_duplicates(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, "duplicate JSON key")
        d[k]=v
    return d
def reject_constant(value):
    raise ValueError("non-finite JSON value")
def load(path):
    with path.open("rb") as f:
        data=f.read(LIMIT+1)
    require(len(data)<=LIMIT,"input too large")
    return json.loads(data.decode("utf-8-sig"),object_pairs_hook=no_duplicates,parse_constant=reject_constant),data
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["review"])
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    try:
        packet,data=load(a.input)
        result=review(packet)
        result["input_sha256"]=hashlib.sha256(data).hexdigest()
        out=json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8",newline="\n") as f:
                f.write(out)
        else:
            sys.stdout.write(out)
        return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError) as e:
        print("Settlement Review: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":
    sys.exit(main())
