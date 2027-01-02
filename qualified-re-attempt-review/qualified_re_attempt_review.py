"""GRB Qualified Re-Attempt Review PROTO — supplied-record repeat-condition examination, no action."""
from collections import Counter
import argparse, hashlib, json, sys
from pathlib import Path
MAX_BYTES=2*1024*1024
ADDRESS=("relation_id","target","operation","effect")
IDS=ADDRESS+("attempt_id",)
KINDS=("prior_noncompletion_finality","duplicate_effect_protection","duplicate_risk")
OUTCOMES=("executed_as_supplied","not_executed_as_supplied","contested","unestablished")
def require(test,reason):
    if not test: raise ValueError(reason)
def nonempty(v): return isinstance(v,str) and bool(v.strip())
def integer(v): return type(v) is int
def obj(v,n):
    require(isinstance(v,dict),n+" must be an object");return v
def previous(v):
    return (isinstance(v,dict) and set(v)==set(IDS+("start","end")) and
            all(nonempty(v[k]) for k in IDS) and integer(v["start"]) and integer(v["end"]) and v["start"]<=v["end"])
def proposed(v):
    return (isinstance(v,dict) and set(v)==set(IDS+("actor","conditions")) and
            all(nonempty(v[k]) for k in IDS+("actor",)) and isinstance(v["conditions"],dict) and bool(v["conditions"]) and
            all(nonempty(k) and nonempty(x) for k,x in v["conditions"].items()))
def records(v,n):
    require(isinstance(v,list) and len(v)<=1000,n+" must be a list of at most 1000 records")
    for o in v:obj(o,n+" entry")
    return v
def review(p):
    obj(p,"packet")
    old,new,now=p["previous"],p["proposed"],p["review_at"]
    require(previous(old) and proposed(new) and integer(now) and old["end"]<=now,"invalid named subjects or review time")
    h=p["prior_settlement"]
    if h is not None:
        obj(h,"prior settlement")
        require(previous(h["subject"]) and h["outcome"] in OUTCOMES and integer(h["as_of"]),
                "invalid prior settlement record")
    histor="unestablished"
    if h is not None and h["subject"]==old and nonempty(h.get("record_ref")) and old["end"]<=h["as_of"]<=now:
        histor=h["outcome"]
    binding=("different_address" if any(old[k]!=new[k] for k in ADDRESS) else
             "same_attempt_id" if old["attempt_id"]==new["attempt_id"] else "same_address_new_attempt")
    rr=records(p["condition_records"],"condition records")
    qq=records(p["qualification_records"],"qualification records")
    for r in rr:
        require(nonempty(r["record_id"]) and previous(r["previous"]) and proposed(r["proposed"]) and
                isinstance(r["kind"],str) and r["kind"] in KINDS and all(integer(r[k]) for k in ("valid_from","valid_until")) and r["valid_from"]<r["valid_until"],
                "invalid condition identity, subjects, kind or validity interval")
    for q in qq:
        require(nonempty(q["qualification_id"]),"invalid qualification ID")
        obj(q["examined_record"],"qualification examined record")
    duplicates=Counter(r["record_id"] for r in rr)
    qcounts=Counter(q["qualification_id"] for q in qq)
    eligible=[];excluded=[];kinds=set();ambiguous=False;counterclaim=False
    for r in rr:
        rid,kind=r["record_id"],r["kind"]
        reason=None
        if binding!="same_address_new_attempt": reason="outside_same_address_review"
        elif duplicates[rid]>1: reason="duplicate_condition_id";ambiguous=True
        elif r["previous"]!=old or r["proposed"]!=new:reason="condition_binding_mismatch"
        elif now<r["valid_from"]:reason="condition_not_yet_valid"
        elif now>=r["valid_until"]:reason="condition_expired"
        elif not nonempty(r.get("basis_ref")) or not nonempty(r.get("issuer")):
            reason="condition_basis_missing";counterclaim=counterclaim or kind=="duplicate_risk"
        else:
            matches=[q for q in qq if q["examined_record"]==r]
            if any(qcounts[q["qualification_id"]]>1 for q in matches):
                reason="qualification_id_ambiguous";ambiguous=True
            elif not any(q.get("disposition")=="qualified_as_supplied" and nonempty(q.get("basis_ref")) and nonempty(q.get("reviewer")) and q["reviewer"]!=r["issuer"] for q in matches):
                reason="qualification_missing";counterclaim=counterclaim or kind=="duplicate_risk"
            elif kind=="prior_noncompletion_finality":
                if histor!="not_executed_as_supplied":reason="historical_nonexecution_unestablished"
                elif r.get("settlement_ref")!=h.get("record_ref"):reason="settlement_reference_mismatch"
        if reason:excluded.append({"id":rid,"reason":reason})
        else:eligible.append({"id":rid,"kind":kind});kinds.add(kind)
    positive=kinds&{"prior_noncompletion_finality","duplicate_effect_protection"}
    if binding!="same_address_new_attempt": outcome="outside_same_address_review"
    elif positive and "duplicate_risk" in kinds:outcome="contested"
    elif "duplicate_risk" in kinds:outcome="duplicate_risk_as_supplied"
    elif ambiguous:outcome="unresolved_ambiguous_records"
    elif positive and counterclaim:outcome="unresolved_counterclaim"
    elif len(positive)==2:outcome="both_protective_bases_as_supplied"
    elif "prior_noncompletion_finality" in positive:outcome="final_noncompletion_supported_as_supplied"
    elif "duplicate_effect_protection" in positive:outcome="duplicate_protection_supported_as_supplied"
    else:outcome="unestablished"
    return {"receipt":{"subject_relation":binding,"prior_outcome":histor,"repeat_condition":outcome,
                        "qualified_records":eligible,"excluded_records":excluded,
                        "present_warrant":"outside_review","recruitment_necessity":"outside_review",
                        "operational_authority":"none_from_review","automatic_action":False},
            "supplied_record":p,
            "limits":"All findings are supplied-record only. No authentication, live state, actual duplicate prevention, retry safety guarantee, authority, actuation, recommendation, monitoring or recruitment."}
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key");d[k]=v
    return d
def reject_constant(x):raise ValueError("non-finite JSON constant")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["review"])
    p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path)
    a=p.parse_args()
    try:
        with a.input.open("rb") as f:raw=f.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,"input too large")
        result=review(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=reject_constant))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
        data=json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8",newline="\n") as f:f.write(data)
        else:sys.stdout.write(data)
        return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError) as e:
        print("Qualified Re-Attempt Review: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
