#!/usr/bin/env python3
"""Run unchanged pre-cast expectations through the CLI; one harness-only observation."""
import argparse, hashlib, json, os, platform, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))
def snapshot(path):
    return {p.relative_to(path).as_posix():sha(p) for p in path.rglob("*") if p.is_file()}
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        p.error("output already exists; use a new path")
    fingerprints = {"executable_sha256":sha(ROOT/"portable_scope_review.py"),"cases_sha256":sha(ROOT/"fixtures/cases.json"),"expected_sha256":sha(ROOT/"fixtures/expected.json"),"fixed_dap_sha256":sha(ROOT/"fixtures/fixed_prior_dap.json")}
    for line in (ROOT/"FROZEN_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, path = line.split("  ",1)
        if sha(ROOT/path) != digest:
            raise SystemExit("Frozen material mismatch: "+path)
    cases = load(ROOT/"fixtures/cases.json")
    ex = load(ROOT/"fixtures/expected.json")
    if len(cases)!=len(ex) or [c["case_id"] for c in cases]!=[e["case_id"] for e in ex]:
        raise SystemExit("Frozen case ID mismatch")
    results = []
    invocations = 0
    with tempfile.TemporaryDirectory(prefix="grb-psr-") as t:
        work = Path(t)
        for case, expected in zip(cases, ex):
            here = work / case["case_id"]
            here.mkdir()
            inp, out = here/"input.json", here/"receipt.json"
            inp.write_bytes((json.dumps(case["input"],ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
            before = snapshot(here)
            differences = []
            if case["input"]["historical_carry"]["sha256"] != fingerprints["fixed_dap_sha256"]:
                differences.append("Fixed DAP hash differs")
            if case["invocation"] == "none":
                # The control deliberately executes no CLI and creates no receipt.
                after=snapshot(here)
                if after!=before or out.exists():
                    differences.append("Unexpected harness artifact")
                results.append({"case_id":case["case_id"],"kind":"harness_no_invocation","passed":not differences,"invocations":0,"receipt_created":out.exists(),"files_before":before,"files_after":after,"differences":differences})
                continue
            invocations += 1
            proc = subprocess.run([sys.executable, str(ROOT/"portable_scope_review.py"),"review","--input",str(inp),"--output",str(out)],cwd=here,capture_output=True,timeout=15)
            receipt = None
            if proc.returncode!=0 or not out.is_file():
                differences.append("CLI failed to return a receipt")
            else:
                try:
                    receipt=load(out)
                except (ValueError, OSError) as e:
                    differences.append("Unreadable receipt: "+str(e))
            if receipt is not None:
                for key, value in expected.items():
                    if key in ("case_id","receipt_expected"):
                        continue
                    if key not in receipt or receipt[key]!=value:
                        differences.append(f"{key}: expected {value!r}, observed {receipt.get(key)!r}")
                for field in ("review_subject","as_of","historical_carry","present_scope","warrant_records","qualification_records","necessity_record"):
                    if receipt.get(field+"_as_supplied") != case["input"].get(field):
                        differences.append("Supplied record changed: "+field)
            after=snapshot(here)
            if before.get("input.json")!=after.get("input.json") or set(after)!= {"input.json","receipt.json"}:
                differences.append("Unexpected file changes")
            if proc.stdout:
                differences.append("Unexpected stdout when output path supplied")
            results.append({"case_id":case["case_id"],"kind":"explicit_review","passed":not differences,"returncode":proc.returncode,"stderr":proc.stderr.decode("utf-8",errors="replace"),"receipt":receipt,"files_before":before,"files_after":after,"differences":differences})
    for line in (ROOT/"FROZEN_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest,path=line.split("  ",1)
        if sha(ROOT/path)!=digest: raise SystemExit("Frozen material changed during run: "+path)
    counts={"passed":sum(r["passed"] for r in results),"failed":sum(not r["passed"] for r in results)}
    report={"standing":"synthetic frozen Workbench examination; no authority or enforcement established","platform":platform.platform(),"system":platform.system(),"machine":platform.machine(),"python":sys.version,"fingerprints":fingerprints,"counts":counts,"explicit_review_invocations":invocations,"no_invocation_harness_observations":sum(r["kind"]=="harness_no_invocation" for r in results),"results":results}
    with args.output.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write("\n")
    print(counts)
    for r in results:
        if not r["passed"]: print(r["case_id"],r["differences"])
    return 1 if counts["failed"] else 0
if __name__=="__main__":
    raise SystemExit(main())
