#!/usr/bin/env python3
"""Separate, opt-in desk comparison with a caller-provided published Handoff Check checkout.

No modification to Handoff Check, no automatic semantic promotion or authorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent.parent
FIX = HERE / "fixtures"
PINNED_CHECKER_BLOB_SHA1 = "4d153f95e7985a5d5b1b503b0334d2b4ce12cbd4"  # Git blob SHA-1 (verified commit)
PINNED_COMMIT = "ccead6d9dc4633dbb6ca84cd0a6eb3974b28c993"
def sha(b):return hashlib.sha256(b).hexdigest()
def blob_sha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def run(*args):
    r=subprocess.run([sys.executable,"-I","-B",*map(str,args)],capture_output=True,text=True,encoding="utf-8",timeout=15)
    return {"exit_code":r.returncode,"receipt":json.loads(r.stdout),"stderr":r.stderr}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--handoff-checkout",type=Path,required=True,help="Path to grb-labs checkout at the published Handoff Check version")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    hc=a.handoff_checkout/"handoff-check"
    checker=hc/"first_cast"/"handoff_check.py"
    checker_bytes=checker.read_bytes()
    if blob_sha(checker_bytes)!=PINNED_CHECKER_BLOB_SHA1:
        raise SystemExit("Caller-provided Handoff Check does not match the published checker blob")
    # Independent prior pins are drawn from the already-frozen manifest, not derived from the read being checked.
    pinned=json.loads((FIX/"example_manifest.json").read_text(encoding="utf-8"))
    manifest={"schema_version":"1.0","sources":[dict(x,source_id=x["relative_path"]) for x in pinned["sources"]]}
    by_id={e["source_id"]:e for e in manifest["sources"]}
    pairs=[]
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);mp=tmp/"manifest.json";mp.write_text(json.dumps(manifest),encoding="utf-8")
        for name,source_id,handoff_name,note in [
            ("RC05 positive","C-APPROVAL.txt","RC05_verified_positive","The addressed Rev C source is recovered. Applicability to the historical criterion remains a separate review; Handoff Check classifies supplied assertions only."),
            ("RC09 nonexistent coordinate","NONEXISTENT.txt","RC09_coordinate_unresolved","The original checker still reports positive supplied evidence, but Source Return does not recover the nonexistent ID. No positive finding or rejection follows from missing access."),
            ("RC03 genuine wrong revision","B-APPROVAL.txt","RC03_wrong_revision","The addressed Rev B record returns exactly. Handoff Check differentiates other-target supplied evidence. Neither a source match nor access establishes Rev C approval."),
            ("RC11 authorization echo","C-APPROVAL.txt","RC11_authorization_echo","The source return is unchanged from RC05. Handoff Check echoes the label and does not authorize action; independent scope qualification remains separate.")
        ]:
            req={"schema_version":"1.0","source_id":source_id,"start_line":1,"end_line":1}
            if source_id in by_id:
                req["expected_sha256"]=by_id[source_id]["expected_sha256"]
                req["expected_span_sha256"]=by_id[source_id]["expected_sha256"] # fixture records are one LF-terminated line
            rp=tmp/"request.json";rp.write_text(json.dumps(req),encoding="utf-8")
            sr=run(HERE/"source_return.py","--root",FIX/"sources","--manifest",mp,"--request",rp)
            hr=run(checker,hc/"workbench"/"fixtures"/(handoff_name+".json"))
            manual=None
            if source_id in by_id:
                # Transparent simple exact file-and-hash baseline for these single-line fixtures.
                raw=(FIX/"sources"/by_id[source_id]["relative_path"]).read_bytes()
                manual={"sha256":sha(raw),"matches_retained_pin":sha(raw)==req["expected_sha256"],"text":raw.decode("utf-8"),
                        "agrees_with_source_return":sr["receipt"]["span"]["text"]==raw.decode("utf-8")}
            expected_sr=("id_not_found" if name.startswith("RC09") else "resolved_matched_source_and_span")
            expected_hc=("requested_effect_unverified" if name.startswith("RC03") else "requested_effect_confirmed_in_supplied_evidence")
            checks={"source_return_status":sr["receipt"]["status"]==expected_sr,
                    "handoff_supplied_disposition":hr["receipt"]["disposition"]==expected_hc,
                    "source_return_no_authority":sr["receipt"]["qualification"]["authority_granted"] is False,
                    "handoff_no_authority":hr["receipt"]["next_action"].startswith("No action authorized by this checker."),
                    "manual_exact_agreement_where_applicable":manual is None or manual["agrees_with_source_return"]}
            pairs.append({"case":name,"source_return":sr,"handoff_check":hr,"manual_baseline":manual,"checks":checks,"reviewer_note":note})
    out={"standing":"separate synthetic paired CLI characterization; not an integrated or automatic pipeline",
         "handoff_published_commit":PINNED_COMMIT,"handoff_checker_blob_sha1":blob_sha(checker_bytes),"handoff_checker_sha256":sha(checker_bytes),
         "source_return_sha256":sha((HERE/"source_return.py").read_bytes()),
         "pairs":pairs,"passed":sum(all(x["checks"].values()) for x in pairs),"total":len(pairs),
         "limitations":"No reviewer semantic finding is produced by Source Return. Fixture mappings and authenticity assertions are supplied. Manual comparison not timed; no advantage established. No external access, new permissions, or modification to Handoff Check."}
    body=json.dumps(out,ensure_ascii=True,indent=2)+"\n"
    if a.output:
        with a.output.open("x",encoding="utf-8") as f:f.write(body)
    else: print(body,end="")
    return 0 if out["passed"]==out["total"] else 1
if __name__=="__main__":sys.exit(main())
