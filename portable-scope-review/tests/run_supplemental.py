#!/usr/bin/env python3
"""Supplemental CLI boundary examination. Separate from the frozen rack."""
import argparse, copy, hashlib, json, platform, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    if args.output.exists():parser.error("choose a new output path")
    cases={c["case_id"]:c["input"] for c in load(ROOT/"fixtures/cases.json")}
    rows=[]
    with tempfile.TemporaryDirectory(prefix="grb-psr-supp-") as temp:
        for num in range(1,9):
            here=Path(temp)/str(num);here.mkdir()
            inp=here/"input.json";out=here/"receipt.json";packet=copy.deepcopy(cases["PS03"])
            if num==1:
                packet=copy.deepcopy(cases["PS21"])
                packet["warrant_records"].reverse();packet["qualification_records"].reverse()
            if num==2:packet["as_of"]="invalid date"
            if num==7:packet["warrant_records"].append({"record_id":"W2","decision":"prohibit"})
            if num==8:packet["historical_carry"]["handle"]="never-created/not-a-source.json"
            inp.write_bytes((json.dumps(packet,indent=2)+"\n").encode("utf-8") if num!=5 else b'{"schema_version":"0.1","schema_version":"0.1"}')
            inp_hash=sha(inp)
            if num==4:out.write_bytes(b"original receipt sentinel")
            cmd=[sys.executable,str(ROOT/"portable_scope_review.py")]
            if num!=6:
                cmd+=["review","--input",str(inp)]
                if num!=3:cmd+=["--output",str(out)]
            proc=subprocess.run(cmd,cwd=here,capture_output=True,timeout=15)
            result=None
            if proc.returncode==0:result=json.loads(proc.stdout) if num==3 else load(out)
            ok=sha(inp)==inp_hash
            expected_files={"input.json"}
            if num in (1,2,7,8):
                expected_files.add("receipt.json");ok &= proc.returncode==0 and result is not None
            if num==1:
                ok &= result is not None and result["present_warrant"]=="conflicting_qualified_records" and result["matched_warrant_ids"]==["W1","W2"] and result["matched_qualification_ids"]==["Q1","Q2"]
            if num==2:
                ok &= result is not None and result["scope_compatibility"]=="compatible" and result["present_warrant"]=="unresolved" and result["recruitment_necessity"]=="needed_as_supplied"
            if num==3:ok &= proc.returncode==0 and result is not None and result["present_warrant"]=="matching_separate_qualification_as_supplied"
            if num==4:
                expected_files.add("receipt.json");ok &= proc.returncode==2 and out.read_bytes()==b"original receipt sentinel"
            if num in (5,6):ok &= proc.returncode==2 and not out.exists()
            if num==7:ok &= result is not None and result["present_warrant"]=="unresolved" and result["matched_warrant_ids"]==["W1"]
            if num==8:ok &= result is not None and result["scope_compatibility"]=="compatible" and result["present_warrant"]=="matching_separate_qualification_as_supplied" and result["recruitment_necessity"]=="needed_as_supplied" and result["historical_carry_as_supplied"]["handle"]==packet["historical_carry"]["handle"]
            if result is not None:
                ok &= result["limits"]["authority_granted"] is False and result["limits"]["external_verification_performed"] is False and result["limits"]["actuation"]=="none"
            ok &= {p.relative_to(here).as_posix() for p in here.rglob("*") if p.is_file()}==expected_files
            rows.append({"case_id":f"S{num:02}","passed":bool(ok),"returncode":proc.returncode,"receipt":result,"stderr":proc.stderr.decode("utf-8",errors="replace")})
    counts={"passed":sum(x["passed"] for x in rows),"failed":sum(not x["passed"] for x in rows)}
    with args.output.open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"standing":"supplemental synthetic checks only","platform":platform.platform(),"python":sys.version,"executable_sha256":sha(ROOT/"portable_scope_review.py"),"counts":counts,"results":rows},f,indent=2);f.write("\n")
    print(counts)
    return 1 if counts["failed"] else 0
if __name__=="__main__":raise SystemExit(main())
