#!/usr/bin/env python3
"""Provenance Trace First Cast: compare two explicitly pinned endpoints and replay one supplied literal operation."""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

MAX_PACKET = 1024*1024
MAX_PINS = 64*1024
MAX_SPAN = 64*1024
HEX=re.compile(r"^[a-fA-F0-9]{64}$")
RESOLVED={"resolved_matched_source_and_span","resolved_matched_source_span_unpinned","resolved_unpinned"}
NONRECOVERY={"id_not_found","ambiguous_id","boundary_denied","source_unavailable","representation_unsupported","conflicting_expectations","version_mismatch","span_invalid","span_mismatch","resource_limit","input_invalid"}

class Invalid(ValueError): pass

def require(condition,reason):
    if not condition: raise Invalid(reason)

def keys(obj,required,optional=()):
    require(isinstance(obj,dict) and set(required)<=set(obj)<=set(required)|set(optional),"object fields do not match supported contract")

def nonempty(v,n=4096):
    return isinstance(v,str) and 0<len(v)<=n and bool(v.strip()) and not any(ord(c)<32 or 127<=ord(c)<=159 or 0xD800<=ord(c)<=0xDFFF for c in v)

def pin(v):
    require(isinstance(v,str) and HEX.fullmatch(v) is not None,"required SHA-256 pin is invalid")
    return v.lower()

def positive(v):
    return type(v) is int and v>=1

def coordinate(c):
    keys(c,{"source_id","relative_path","version","start_line","end_line"})
    require(nonempty(c["source_id"],512) and nonempty(c["relative_path"]),"invalid coordinate labels")
    require(c["version"] is None or nonempty(c["version"],512),"invalid version label")
    require(positive(c["start_line"]) and positive(c["end_line"]) and c["start_line"]<=c["end_line"],"invalid coordinate interval")
    return dict(c)

def binding(p):
    keys(p,{"coordinate","expected_span_sha256"})
    return {"coordinate":coordinate(p["coordinate"]),"expected_span_sha256":pin(p["expected_span_sha256"])}

def raw(text):
    require(isinstance(text,str),"span text must be supplied as a string")
    try: b=text.encode("utf-8","strict")
    except UnicodeError: raise Invalid("span is not strict UTF-8")
    require(len(b)<=MAX_SPAN,"span exceeds size bound")
    return b

def digest(data): return hashlib.sha256(data).hexdigest()

def no_duplicates(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key")
        d[k]=v
    return d

def read(path,limit):
    try:
        st=path.lstat()
        require(stat.S_ISREG(st.st_mode) and not (getattr(st,"st_file_attributes",0)&0x400),"input must be a regular non-reparse file")
        require(st.st_size<=limit,"input exceeds size bound")
        with path.open("rb") as f: b=f.read(limit+1)
        require(len(b)<=limit,"input exceeds size bound")
        return json.loads(b.decode("utf-8"),object_pairs_hook=no_duplicates,parse_constant=lambda _: (_ for _ in ()).throw(Invalid("non-finite JSON value")))
    except (OSError,UnicodeError,ValueError,RecursionError) as e: raise Invalid("bounded strict JSON input unavailable or invalid") from e

def initial():
    return {"schema_version":"1.0","tool":"grb-provenance-trace-first-cast","status":"not_reproduced",
        "endpoint_binding":{"source":{"status":"not_examined"},"derivative":{"status":"not_examined"}},
        "transformation":{"record_standing":"not_examined","binding_status":"not_examined","reproduction_status":"not_attempted"},
        "qualification":{"expected_coordinate_and_fingerprint_origin":"separately_supplied_not_independently_authenticated",
            "source_receipt_origin":"not_authenticated","collection_identity":"not_established",
            "historical_operation":"not_established","historical_attribution":"not_established",
            "historical_linkage":"not_established","semantic_fidelity":"not_evaluated","meaning_and_standing":"not_evaluated",
            "authority_granted":False,"actuation":"none","external_access":False,"source_mutation":False,
            "record_handle_resolution":"not_attempted","whole_source_reverification":"not_attempted"},
        "scope":"One supplied Source Return receipt, one supplied addressed derivative, separate expected endpoint pins, one declared transformation; no discovery or historical assertion."}

def checked(c,b,p):
    actual=digest(b)
    r={"coordinate":c,"observed_span_sha256":actual,"expected_span_sha256":p["expected_span_sha256"],
       "coordinate_match":c==p["coordinate"],"fingerprint_match":actual==p["expected_span_sha256"],"byte_count":len(b)}
    r["status"]="coordinate_mismatch" if not r["coordinate_match"] else "fingerprint_mismatch" if not r["fingerprint_match"] else "bound"
    return r,b

def source_endpoint(receipt,p):
    if receipt is None:return {"status":"unresolved","detail":"source receipt absent"},None
    try:
        require(isinstance(receipt,dict) and receipt.get("schema_version")=="1.0" and receipt.get("tool")=="grb-source-return-first-cast","not a supported Source Return receipt")
        status=receipt.get("status")
        if status in NONRECOVERY:
            require(not isinstance(receipt.get("span"),dict) or "text" not in receipt["span"],"non-recovery receipt carries passage")
            return {"status":"unresolved","source_return_status":status},None
        require(status in RESOLVED,"unknown Source Return status")
        s=receipt["source"]; q=receipt["requested"]; span=receipt["span"]
        require(isinstance(s,dict) and isinstance(q,dict) and isinstance(span,dict),"missing source coordinate or span")
        c=coordinate({"source_id":s["source_id"],"relative_path":s["relative_path"],"version":s["declared_version"],"start_line":span["start_line"],"end_line":span["end_line"]})
        require(q["source_id"]==c["source_id"] and positive(q["start_line"]) and positive(q["end_line"]) and q["start_line"]==c["start_line"] and q["end_line"]==c["end_line"],"source/request coordinate inconsistency")
        b=raw(span["text"]);h=digest(b)
        line_count = len(b.split(b"\n")) - int(b.endswith(b"\n")) if b else 0
        require(line_count == c["end_line"]-c["start_line"]+1,"span line count differs from addressed interval")
        require(type(span["byte_count"]) is int and span["byte_count"]==len(b) and pin(span["observed_sha256"])==h,"source span receipt fingerprint/size inconsistency")
        expected=span.get("expected_sha256")
        require(q.get("expected_span_sha256")==expected,"request/receipt span pin inconsistency")
        if expected is not None:require(pin(expected)==h and span.get("hash_match") is True,"receipt span pin contradicts supplied bytes")
        if status=="resolved_matched_source_and_span":require(expected is not None,"resolved-with-span-match lacks pin")
        result,b=checked(c,b,p);result["source_return_status"]=status
        return result,b
    except (Invalid,KeyError,TypeError,UnicodeError):return {"status":"receipt_inconsistent","detail":"Supplied source receipt is not a consistent supported span receipt."},None

def derivative_endpoint(d,p):
    if d is None:return {"status":"unresolved","detail":"addressed derivative absent"},None
    try:
        keys(d,{"coordinate","text","observed_sha256"})
        c=coordinate(d["coordinate"]);b=raw(d["text"])
        require(pin(d["observed_sha256"])==digest(b),"derivative text contradicts supplied fingerprint")
        n=len(b.split(b"\n"))-int(b.endswith(b"\n")) if b else 0
        require(n==c["end_line"]-c["start_line"]+1,"derivative line count differs from interval")
        return checked(c,b,p)
    except (Invalid,KeyError,TypeError,UnicodeError):return {"status":"receipt_inconsistent","detail":"Supplied addressed derivative is inconsistent."},None

def evaluate(packet,pins):
    r=initial()
    try:
        keys(pins,{"schema_version","source","derivative"});require(pins["schema_version"]=="1.0","unsupported pin schema")
        sp,dp=binding(pins["source"]),binding(pins["derivative"])
        keys(packet,{"schema_version","source_receipt","derivative","transformation"})
        require(packet["schema_version"]=="1.0","unsupported packet schema")
    except (Invalid,KeyError,TypeError):
        r["status"]="input_invalid";return r,2
    se,sb=source_endpoint(packet["source_receipt"],sp)
    de,db=derivative_endpoint(packet["derivative"],dp)
    r["endpoint_binding"]={"source":se,"derivative":de}
    t=packet["transformation"];out=r["transformation"]
    if t is None:
        out.update(record_standing="none_supplied",reproduction_status="unresolved");return r,2
    try:
        keys(t,{"source","derivative","record_handle","operation"})
        handle=t["record_handle"]
        require(handle is None or nonempty(handle),"invalid supplied record handle")
        out["record_standing"]="declaration_only" if handle is None else "record_handle_supplied_unresolved"
        if handle is not None:out["record_handle_as_supplied"]=handle
        if se["status"]!="bound" or de["status"]!="bound":return r,2
        if binding(t["source"])!=sp or binding(t["derivative"])!=dp:
            out["binding_status"]="mismatch";return r,2
        out["binding_status"]="bound"
        op=t["operation"]
        if op is None:
            out["reproduction_status"]="declared_only" if handle is None else "documented_not_reproduced"
            return r,2
        require(isinstance(op,dict) and nonempty(op.get("kind"),80),"invalid operation")
        kind=op["kind"];out["operation_kind"]=kind
        if kind=="copy":
            keys(op,{"kind"})
            replay=sb
        elif kind=="literal_replace":
            keys(op,{"kind","start_byte","end_byte_exclusive","old_text","new_text"})
            a,b=op["start_byte"],op["end_byte_exclusive"]
            require(type(a) is int and type(b) is int and 0<=a<=b<=len(sb),"invalid byte interval")
            old,new=raw(op["old_text"]),raw(op["new_text"])
            try:sb[:a].decode("utf-8");sb[a:b].decode("utf-8");sb[b:].decode("utf-8")
            except UnicodeError:raise Invalid("interval splits a UTF-8 character")
            out["interval"]={"start_byte":a,"end_byte_exclusive":b}
            if sb[a:b]!=old:
                out.update(reproduction_status="contradicted",detail="literal old bytes do not match addressed span");return r,2
            replay=sb[:a]+new+sb[b:]
            require(len(replay)<=MAX_SPAN,"replayed output exceeds span bound")
        elif kind=="external":
            keys(op,{"kind","description"});require(nonempty(op["description"]),"invalid unsupported-operation descriptor")
            out["reproduction_status"]="unsupported";return r,2
        else:
            keys(op,{"kind"})
            out["reproduction_status"]="unsupported";return r,2
        out["reproduced_span_sha256"]=digest(replay)
        out["derivative_span_sha256"]=digest(db)
        out["exact_bytes_match"]=replay==db
        if replay!=db:
            out["reproduction_status"]="contradicted";return r,2
        out["reproduction_status"]="reproduced";r["status"]="reproduced";return r,0
    except (Invalid,KeyError,TypeError,UnicodeError):
        out["reproduction_status"]="invalid";return r,2

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packet",type=Path,required=True)
    p.add_argument("--pins",type=Path,required=True)
    a=p.parse_args()
    try:r,code=evaluate(read(a.packet,MAX_PACKET),read(a.pins,MAX_PINS))
    except (Invalid,TypeError):
        r=initial();r["status"]="input_invalid";code=2
    print(json.dumps(r,ensure_ascii=True,indent=2,allow_nan=False))
    return code

if __name__=="__main__":sys.exit(main())
