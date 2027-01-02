"""GRB Allocation Conflict Review PROTO — one resource, one claim, supplied records, no allocation."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse,hashlib,json,sys
CAP=2*1024*1024
STANDINGS=("allocated","occupied","reserved","developmental_reserve","frozen")
PROTECTED=set(STANDINGS[2:])
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nonempty(x):return isinstance(x,str) and bool(x.strip())
def integer(x):return type(x) is int
def obj(x,n):
    need(isinstance(x,dict),n+" must be an object");return x
def bounded(x,n):
    need(isinstance(x,list) and len(x)<=1000,n+" must be list <=1000")
    for a in x:obj(a,n+" record")
    return x
def span(x):return integer(x.get("start")) and integer(x.get("end")) and x["start"]<x["end"]
def valid_claim(c):
    return (isinstance(c,dict) and all(nonempty(c.get(k)) for k in ("id","resource_id","resource_occurrence","unit"))
            and span(c) and integer(c.get("quantity")) and c["quantity"]>0 and c.get("standing") in STANDINGS
            and type(c.get("release_required")) is bool and isinstance(c.get("required_features"),list)
            and all(nonempty(f) for f in c["required_features"]) and len(set(c["required_features"]))==len(c["required_features"]))
def correct_resource(c,r):return c["resource_id"]==r["id"] and c["resource_occurrence"]==r["occurrence"]
def review(packet):
    obj(packet,"packet")
    p,r,claim=packet["plan"],packet["resource"],packet["claim"]
    obj(p,"plan");obj(r,"resource")
    mode,now=packet["mode"],packet["review_at"]
    need(mode in ("proposed_new","review_existing") and integer(now),"invalid review mode/time")
    need(all(nonempty(p.get(k)) for k in ("id","occurrence","revision_label")) and p["coverage"] in ("complete_as_declared","partial","unknown"),"invalid plan")
    need(all(nonempty(r.get(k)) for k in ("id","occurrence","unit")) and span(r) and integer(r.get("capacity")) and r["capacity"]>=0,"invalid capacity record")
    features=obj(r["features"],"resource features")
    need(all(nonempty(k) and (v is None or type(v) is bool) for k,v in features.items()),"invalid supplied features")
    need(valid_claim(claim),"invalid addressed claim")
    inv=bounded(packet["claims"],"claims");rels=bounded(packet["releases"],"releases")
    need(all(valid_claim(c) for c in inv),"malformed inventory claim")
    for x in rels:
        need(nonempty(x.get("id")) and valid_claim(x["claim"]) and integer(x["released_at"]),"invalid release record")
    issues=[];ignored=[];released=[];contested=False
    coverage=p["coverage"]
    if coverage!="complete_as_declared" or not nonempty(p.get("coverage_ref")):
        issues.append("inventory_coverage_unestablished")
        if coverage=="complete_as_declared":coverage="unknown"
    # Validate exact addressed plan and resource occurrence. No alteration of original inputs.
    span_ok=correct_resource(claim,r) and claim["unit"]==r["unit"] and r["start"]<=claim["start"]<claim["end"]<=r["end"] and nonempty(r.get("source_ref"))
    if not span_ok:issues.append("resource_interval_unestablished")
    counts=Counter(c["id"] for c in inv)
    candidate_matches=[c for c in inv if c["id"]==claim["id"]]
    selected=[]
    if mode=="proposed_new" and candidate_matches:
        issues.append("proposed_id_already_present:"+claim["id"]);contested=True
    elif mode=="review_existing" and (len(candidate_matches)!=1 or candidate_matches[0]!=claim):
        issues.append("existing_claim_not_exactly_bound:"+claim["id"])
        if len(candidate_matches)>1:contested=True
    elif nonempty(claim.get("source_ref")):selected.append(claim)
    else:issues.append("claim_source_unestablished:"+claim["id"])
    ambiguities=set()
    for c in inv:
        cid=c["id"]
        if cid==claim["id"]:continue
        if not correct_resource(c,r):
            if cid not in ignored:ignored.append(cid)
            continue
        if counts[cid]>1:
            if cid not in ambiguities:issues.append("duplicate_claim_id:"+cid);ambiguities.add(cid)
            contested=True;continue
        if c["unit"]!=r["unit"]:issues.append("claim_unit_mismatch:"+cid);continue
        if not nonempty(c.get("source_ref")):issues.append("claim_source_unestablished:"+cid);continue
        selected.append(c)
    # Release applies to one exact inventory claim, not a proposed-new claim. Separate named qualification is supplied only.
    release_by=defaultdict(list);rcount=Counter(x["id"] for x in rels)
    selected_existing=[c for c in selected if c in inv]
    for x in rels:
        xid=x["id"]
        if rcount[xid]>1:
            if "duplicate_release_id:"+xid not in issues:issues.append("duplicate_release_id:"+xid)
            contested=True;continue
        targets=[c for c in selected_existing if c==x["claim"]]
        if len(targets)!=1:
            issues.append("release_binding_mismatch:"+xid);continue
        if not (x.get("standing")=="qualified_as_supplied" and nonempty(x.get("issuer")) and nonempty(x.get("reviewer")) and x["issuer"]!=x["reviewer"] and nonempty(x.get("basis_ref")) and nonempty(x.get("source_ref"))):
            issues.append("release_unqualified:"+xid);continue
        if x["released_at"]>now:
            issues.append("release_future:"+xid);continue
        release_by[targets[0]["id"]].append(x)
    # Determine known interval and uncertainty after end separately.
    known=[]
    for c in selected:
        cid=c["id"];xs=release_by[cid]
        times={x["released_at"] for x in xs}
        effective=None
        if len(times)>1:
            contested=True;issues.append("conflicting_release_times:"+cid)
        elif times:
            effective=next(iter(times));released.extend(x["id"] for x in xs)
        start=max(claim["start"],c["start"])
        end=min(claim["end"],c["end"],effective if effective is not None else c["end"])
        if start<end:known.append((start,end,c))
        if c["release_required"] and c in selected_existing and c["end"]<claim["end"] and (effective is None or effective>max(c["end"],claim["start"])):
            issues.append("release_unestablished:"+cid)
    segments=[];conflicts=[];peak=occupied=protected=None
    if span_ok:
        boundaries=sorted({claim["start"],claim["end"]}|{t for s,e,c in known for t in (s,e)})
        for s,e in zip(boundaries,boundaries[1:]):
            active=[c for x,y,c in known if x<=s<y]
            total=sum(c["quantity"] for c in active)
            used=sum(c["quantity"] for c in active if c["standing"]=="occupied")
            reserve=sum(c["quantity"] for c in active if c["standing"] in PROTECTED)
            segments.append({"start":s,"end":e,"committed_as_supplied":total,"occupied_as_supplied":used,
                             "protected_as_supplied":reserve,"claim_ids":[c["id"] for c in active]})
            if total>r["capacity"]:
                conflicts.append({"start":s,"end":e,"committed":total,"protected":reserve,
                                  "would_fit_without_protected":reserve>0 and total-reserve<=r["capacity"]})
        peak=max(s["committed_as_supplied"] for s in segments)
        occupied=max(s["occupied_as_supplied"] for s in segments)
        protected=max(s["protected_as_supplied"] for s in segments)
    cap_status=("contested" if contested else "capacity_conflict" if conflicts else "unestablished" if issues else "compatible_as_supplied")
    req=claim["required_features"]
    miss=[x for x in req if features.get(x) is None]
    mismatch=[x for x in req if features.get(x) is False]
    fs=("none_requested" if not req else "conflict_and_unresolved" if mismatch and miss else "mismatch_as_supplied" if mismatch else "unestablished" if miss else "matched_as_supplied")
    return {"receipt":{"capacity_standing":cap_status,"inventory_coverage":coverage,"peak_known_committed":peak,
                       "peak_known_occupied":occupied,"peak_known_protected":protected,
                       "conflict_segments":conflicts,"issues":issues,"ignored_claim_ids":ignored,"qualified_release_ids":released,
                       "feature_standing":fs,"missing_features":miss,"mismatched_features":mismatch,
                       "operational_authority":"none_from_review","automatic_action":False},
            "segments_as_supplied":segments,"supplied_record":packet,
            "limits":"Supplied records only, no independent completeness, state, feature suitability, permission, scheduling, allocation, prioritization, restoration, release, remediation or monitoring."}
def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,"duplicate JSON key");d[k]=v
    return d
def reject_constant(x):raise ValueError("non-finite JSON constant")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=["review"])
    p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path);a=p.parse_args()
    try:
        with a.input.open("rb") as f:raw=f.read(CAP+1)
        need(len(raw)<=CAP,"input too large")
        result=review(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=reject_constant))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
        data=json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8",newline="\n") as f:f.write(data)
        else:sys.stdout.write(data)
        return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError) as e:
        print("Allocation Conflict Review: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
