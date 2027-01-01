"""GRB Preservation Check first cast: exact text/metadata comparison, no semantic interpretation."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(path):
    raw=path.read_bytes()
    txt=raw.decode("utf-8-sig")
    if path.suffix.lower()==".jsonl":
        records=[json.loads(s) for s in txt.splitlines() if s.strip()]
        meta={}
    else:
        x=json.loads(txt)
        if isinstance(x,list):
            records=x; meta={}
        else:
            records=x["records"]; meta={k:v for k,v in x.items() if k!="records"}
    if not isinstance(records,list) or any(not isinstance(r,dict) for r in records):
        raise ValueError("records must be a list of objects")
    return raw,records,meta

def usable(records):
    def goodid(r): return isinstance(r.get("id"),str) and bool(r["id"].strip())
    counts=Counter(r["id"] for r in records if goodid(r))
    dup=sorted(k for k,v in counts.items() if v>1)
    problems=[]
    result={}
    for i,r in enumerate(records):
        if not goodid(r):
            problems.append({"position":i,"issue":"missing_or_invalid_id"})
        elif counts[r["id"]]>1:
            problems.append({"position":i,"id":r["id"],"issue":"duplicate_id"})
        elif not isinstance(r.get("body"),str):
            problems.append({"position":i,"id":r["id"],"issue":"missing_or_nontext_body"})
        else:
            result[r["id"]]=r
    return result,counts,problems,dup

def compare(before,after,n=1):
    start=time.perf_counter(); cpu=time.process_time()
    ba,br,bm=load(before); aa,ar,am=load(after)
    b,bc,bp,bd=usable(br); a,ac,ap,ad=usable(ar)
    ambiguous=set((set(bc)-set(b))|(set(ac)-set(a)))
    added=sorted((set(a)-set(bc))-ambiguous)
    absent=sorted((set(b)-set(ac))-ambiguous)
    common=sorted((set(a)&set(b))-ambiguous)
    def body_hash(r): return sha(r["body"].encode("utf-8"))
    def metadata_hash(r): return sha(canonical({k:v for k,v in r.items() if k!="body"}))
    changes=[]; same=[]; meta_only=[]; comparisons=[]
    for k in common:
        bh,ah=body_hash(b[k]),body_hash(a[k])
        mh,nh=metadata_hash(b[k]),metadata_hash(a[k])
        row={"id":k,"body_before_sha256":bh,"body_after_sha256":ah,"metadata_before_sha256":mh,"metadata_after_sha256":nh,"body_changed":bh!=ah,"metadata_changed":mh!=nh}
        comparisons.append(row)
        if bh!=ah: changes.append(k)
        elif mh!=nh: meta_only.append(k)
        else: same.append(k)
    order_b=[r["id"] for r in br if isinstance(r.get("id"),str) and r["id"] in common]
    order_a=[r["id"] for r in ar if isinstance(r.get("id"),str) and r["id"] in common]
    order_changed=order_b!=order_a
    moved=[k for i,k in enumerate(order_b) if order_a[i]!=k] if order_changed else []
    selected=set(added+absent+changes+meta_only+sorted(ambiguous)+moved)
    def package(records):
        positions=set()
        for i,r in enumerate(records):
            k=r.get("id")
            if isinstance(k,str) and k in selected:
                positions.update(range(max(0,i-n),min(len(records),i+n+1)))
            if not isinstance(k,str) or not k.strip():
                positions.update(range(max(0,i-n),min(len(records),i+n+1)))
        return [{"position":i,"record":records[i]} for i in sorted(positions)]
    context={"before":{"metadata":bm,"records":package(br)},"after":{"metadata":am,"records":package(ar)},"radius":n}
    result={"before":{"file":str(before),"bytes":len(ba),"sha256":sha(ba),"record_count":len(br),"metadata":bm,"problems":bp,"duplicate_ids":bd},
            "after":{"file":str(after),"bytes":len(aa),"sha256":sha(aa),"record_count":len(ar),"metadata":am,"problems":ap,"duplicate_ids":ad},
            "delta":{"newly_captured":added,"not_captured_in_after":absent,"body_changed":changes,"metadata_only_changed":meta_only,"matching_body_and_metadata":same,"indeterminate_ids":sorted(ambiguous),"capture_metadata_changed":canonical(bm)!=canonical(am),"common_record_order_changed":order_changed,"reordered_common_ids":moved},
            "common_record_hashes":comparisons,"context_package":context,
            "qualification":{"independent_capture_origin":"not_verified_by_tool","completeness":"not_established","retrieval_fidelity":"exact supplied text comparison only","human_intervention":"not_measured","platform_allowance":"not_observed","semantic_or_relational_invariance":"not_established","absence_is_deletion":False,"temporal_refraction":"Independent warrant for renewed examination of unchanged material remains."}}
    result["observations"]={"context_package_utf8_canonical_bytes":len(canonical(context)),"before_canonical_record_bytes":len(canonical(br)),"after_canonical_record_bytes":len(canonical(ar)),"delta_id_count":len(selected),"local_wall_seconds":time.perf_counter()-start,"local_cpu_seconds":time.process_time()-cpu}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path); p.add_argument("after",type=Path)
    p.add_argument("--neighborhood",type=int,default=1)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.neighborhood < 0: p.error("neighborhood must be nonnegative")
    try:
        out=json.dumps(compare(a.before,a.after,a.neighborhood),ensure_ascii=True,indent=2,allow_nan=False)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8") as f: f.write(out)
        else: print(out,end="")
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
        print(f"Preservation Check: {e}",file=sys.stderr);return 2
    return 0
if __name__=="__main__":sys.exit(main())
