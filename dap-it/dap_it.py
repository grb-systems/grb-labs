#!/usr/bin/env python3
"""DAP-It First Cast: explicitly selected, relation-local qualified carry constructor."""
import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

MAX_INVENTORY=1024*1024
MAX_REQUEST=64*1024
MAX_ARTIFACT=1024*1024
MAX_TEXT=64*1024
MAX_SELECTION=32
MAX_LIST=64
MAX_LABEL=4096

class Refusal(ValueError):
    def __init__(self,status,field,detail):
        super().__init__(detail)
        self.status=status
        self.field=field
        self.detail=detail

def require(ok,status,field,detail):
    if not ok: raise Refusal(status,field,detail)

def exact_keys(obj,required,field,status="input_invalid"):
    require(isinstance(obj,dict),status,field,"expected an object")
    for k in required:
        require(k in obj,status,field+"."+k if field else k,"required field absent")
    require(set(obj)==set(required),status,field,"unsupported object field")

def label(x,limit=MAX_LABEL,opaque=False):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:return False
    try:x.encode("utf-8","strict")
    except UnicodeError:return False
    if opaque and any(ord(c)<32 or 127<=ord(c)<=159 for c in x):return False
    return True

def bounded_text(x):
    if not isinstance(x,str):return False
    try:return len(x.encode("utf-8","strict"))<=MAX_TEXT
    except UnicodeError:return False

def text_array(x):
    return isinstance(x,list) and len(x)<=MAX_LIST and all(label(y) for y in x)

def negative_contours():
    return {"selection_sufficiency":"not_evaluated","qualification_sufficiency":"not_evaluated",
            "source_reachability":"not_checked","source_authenticity":"not_verified",
            "semantic_fidelity":"not_evaluated","historical_attribution":"not_established",
            "human_recognition":"not_evaluated","authority_granted":False,
            "continuation_recruited":False,"external_access":False,"actuation":"none"}

def unique_object(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d

def no_constant(v):raise ValueError("nonfinite JSON value")

def read_json(path,limit,field):
    try:
        st=path.lstat()
        require(stat.S_ISREG(st.st_mode) and not getattr(st,"st_file_attributes",0)&0x400,
                "input_invalid",field,"explicit input must be a regular non-reparse file")
        require(st.st_size<=limit,"input_invalid",field,"input exceeds bound")
        with path.open("rb") as f:raw=f.read(limit+1)
        require(len(raw)<=limit,"input_invalid",field,"input exceeds bound")
        return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=unique_object,parse_constant=no_constant)
    except Refusal:raise
    except (OSError,UnicodeError,ValueError,RecursionError) as e:
        raise Refusal("input_invalid",field,"bounded strict JSON input could not be read") from e

def inventory_index(inventory):
    exact_keys(inventory,("schema_version","relations"),"inventory")
    require(inventory["schema_version"]=="1.0","input_invalid","inventory.schema_version","unsupported schema")
    require(isinstance(inventory["relations"],list),"input_invalid","relations","expected relation list")
    result={}
    for row in inventory["relations"]:
        require(isinstance(row,dict) and label(row.get("relation_id"),512,True),
                "input_invalid","relations.relation_id","missing or invalid stable relation ID")
        rid=row["relation_id"]
        require(rid not in result,"input_invalid","relations.relation_id","duplicate inventory ID")
        result[rid]=row
    return result

def validate_request(request):
    exact_keys(request,("schema_version","selection","envelope"),"request")
    require(request["schema_version"]=="1.0","input_invalid","request.schema_version","unsupported schema")
    envelope=request["envelope"]
    exact_keys(envelope,("current_undertaking","prior_open_undertaking","scope_constraints","global_notes"),"envelope")
    require(label(envelope["current_undertaking"]),"input_invalid","envelope.current_undertaking","current undertaking required")
    require(envelope["prior_open_undertaking"] is None or label(envelope["prior_open_undertaking"]),"input_invalid","envelope.prior_open_undertaking","invalid prior undertaking")
    for field in ("scope_constraints","global_notes"):
        require(text_array(envelope[field]),"input_invalid","envelope."+field,"invalid bounded supplied text array")
    choice=request["selection"]
    require(isinstance(choice,list) and 1<=len(choice)<=MAX_SELECTION,"selection_invalid","selection","explicit bounded nonempty selection required")
    seen=set()
    for c in choice:
        exact_keys(c,("relation_id","carrier"),"selection","selection_invalid")
        rid=c["relation_id"]
        require(label(rid,512,True) and rid not in seen,"selection_invalid","selection.relation_id","missing or duplicated selected ID")
        seen.add(rid)
        require(c["carrier"] in ("inline","reference"),"selection_invalid","selection.carrier","carrier must be inline or reference")
    return envelope,choice

def qualification(q,rid):
    required=("standing","warrant","constraints","open_joints","qualifier_refs","receipt_refs")
    require(isinstance(q,dict),"qualification_missing","qualification","relation-local qualification required for "+rid)
    for k in required:
        require(k in q,"qualification_missing","qualification."+k,"selected relation has no supplied local field: "+rid)
    require(set(q)==set(required),"input_invalid","qualification","unsupported qualification field")
    for k in ("standing","warrant"):
        require(label(q[k]),"input_invalid","qualification."+k,"supplied label invalid or empty; use an explicit unresolved label if appropriate")
    for k in ("constraints","open_joints"):
        require(text_array(q[k]),"input_invalid","qualification."+k,"expected bounded array of supplied text")
    refs=q["qualifier_refs"]
    require(isinstance(refs,list) and len(refs)<=MAX_LIST,"input_invalid","qualification.qualifier_refs","invalid bounded reference list")
    for ref in refs:
        exact_keys(ref,("handle","standing"),"qualification.qualifier_refs")
        require(label(ref["handle"],MAX_LABEL,True) and label(ref["standing"]),"input_invalid","qualification.qualifier_refs","invalid supplied handle or standing")
    refs=q["receipt_refs"]
    require(isinstance(refs,list) and len(refs)<=MAX_LIST,"input_invalid","qualification.receipt_refs","invalid bounded receipt reference list")
    for ref in refs:
        exact_keys(ref,("kind","handle","standing","limits"),"qualification.receipt_refs")
        require(label(ref["kind"],512,True) and label(ref["handle"],MAX_LABEL,True) and label(ref["standing"]) and text_array(ref["limits"]),"input_invalid","qualification.receipt_refs","invalid supplied receipt reference or limits")
    return q

def selected_row(record,carrier):
    rid=record["relation_id"]
    require("qualification" in record,"qualification_missing","qualification","selected relation local qualification absent: "+rid)
    q=qualification(record["qualification"],rid)
    if carrier=="inline":
        require(isinstance(record.get("articulation"),str),"material_missing","articulation","inline requested but supplied text unavailable: "+rid)
    exact_keys(record,("relation_id","articulation","source_coordinate","reachability_as_supplied","qualification"),"relations")
    require(label(record["source_coordinate"],MAX_LABEL,True),"input_invalid","relations.source_coordinate","missing or invalid supplied source coordinate")
    require(label(record["reachability_as_supplied"]),"input_invalid","relations.reachability_as_supplied","missing or invalid supplied reachability standing")
    require(record["articulation"] is None or bounded_text(record["articulation"]),"input_invalid","relations.articulation","supplied text invalid or too large")
    row={"relation_id":rid,"carrier":carrier,"source_coordinate":record["source_coordinate"],
         "reachability_as_supplied":record["reachability_as_supplied"],"qualification":q}
    if carrier=="inline":row["articulation"]=record["articulation"]
    return row

def construct(inventory,request):
    index=inventory_index(inventory)
    envelope,choices=validate_request(request)
    rows=[]
    for c in choices:
        rid=c["relation_id"]
        require(rid in index,"selection_invalid","selection.relation_id","selected ID not in inventory: "+rid)
        rows.append(selected_row(index[rid],c["carrier"]))
    return {"schema_version":"1.0","tool":"grb-dap-it-first-cast","standing":"structural_carry_only",
            "envelope":envelope,"selected_relations":rows,"qualification":negative_contours()}

def encode(artifact):
    try: data=(json.dumps(artifact,ensure_ascii=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    except (UnicodeError,ValueError,RecursionError) as e:raise Refusal("input_invalid","output","artifact cannot be serialized") from e
    require(len(data)<=MAX_ARTIFACT,"input_invalid","output","serialized artifact exceeds bound")
    return data

def receipt(status,issue=None,detail=None):
    return {"schema_version":"1.0","tool":"grb-dap-it-first-cast","status":status,
            "issue":issue,"detail":detail,"artifact_created":False,"qualification":negative_contours()}

def create_new(path,data):
    # A single explicitly requested new file; no overwrite; not an adversarial filesystem or crash-atomic store.
    # If a write error occurs after exclusive creation, remove only the newly created file if possible.
    created=False
    try:
        with path.open("xb") as f:
            created=True
            n=f.write(data)
            if n!=len(data):raise OSError("short write")
            f.flush()
    except FileExistsError as e:
        if not created:raise Refusal("output_exists","output","requested output already exists; left untouched") from e
        raise Refusal("output_failed","output","new file write failed") from e
    except OSError as e:
        if created:
            try:path.unlink()
            except OSError:raise Refusal("output_cleanup_failed","output","write failed; inspect requested destination for partial file") from e
        raise Refusal("output_failed","output","could not create complete requested file") from e

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    c=sub.add_parser("cast",help="construct one explicitly requested new carry artifact")
    c.add_argument("--inventory",type=Path,required=True)
    c.add_argument("--request",type=Path,required=True)
    c.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        inventory=read_json(a.inventory,MAX_INVENTORY,"inventory")
        request=read_json(a.request,MAX_REQUEST,"request")
        artifact=construct(inventory,request)
        data=encode(artifact)
        create_new(a.output,data)
        result=receipt("cast",detail="Structural carry created from selected supplied material; no sufficiency or uptake claim.")
        result.update(artifact_created=True,artifact_sha256=hashlib.sha256(data).hexdigest(),artifact_bytes=len(data),selected_count=len(artifact["selected_relations"]))
        code=0
    except Refusal as e:
        result=receipt(e.status,e.field,e.detail)
        if e.status=="output_cleanup_failed": result["artifact_created"]=None
        code=2
    print(json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False))
    return code

if __name__=="__main__":sys.exit(main())
