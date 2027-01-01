#!/usr/bin/env python3
"""Check Source Return CLI against frozen independent expectations (offline)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent.parent
FIX = BASE / "fixtures"
CLI = BASE / "source_return.py"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def lookup(value, key):
    for part in key.split("."):
        value = value[part]
    return value

def dump(path, v):
    path.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def frozen_integrity():
    for row in (FIX / "FROZEN_SHA256SUMS.txt").read_text().splitlines():
        h, name = row.split("  ", 1)
        if sha((FIX / name).read_bytes()) != h:
            raise RuntimeError("Frozen fixture changed: " + name)

def source_fingerprints(root):
    # Verify regular file contents and symlink targets without crossing links.
    rows = {}
    for p in sorted(root.rglob("*")):
        k = p.relative_to(root).as_posix()
        if p.is_symlink():
            rows[k] = ("symlink", os.readlink(p))
        elif p.is_file():
            try: rows[k] = ("file", sha(p.read_bytes()))
            except PermissionError: rows[k] = ("unreadable", None)
        elif p.is_dir():
            rows[k] = ("directory", None)
    return rows

def setup_case(directory, root, case):
    setup = case.get("setup", {})
    for name, body in setup.get("write_text", {}).items():
        (root / name).write_bytes(body.encode())
    for name, count in setup.get("repeat_bytes", {}).items():
        (root / name).write_bytes(b"x" * count)
    for name in setup.get("mkdir", []):
        (root / name).mkdir()
    try:
        for name, target in setup.get("symlink", {}).items():
            (root / name).symlink_to(target)
        if "outside_symlink" in setup:
            other = directory / "outside-source"
            other.mkdir()
            (other / "hidden.txt").write_text("private synthetic outsider")
            (root / setup["outside_symlink"]).symlink_to(other, target_is_directory=True)
    except (OSError, NotImplementedError):
        return "host cannot create test symlink"
    if "chmod_zero" in setup:
        p = root / setup["chmod_zero"]
        try:
            p.chmod(0)
            try:
                with p.open("rb"):
                    pass
            except PermissionError:
                return None
            p.chmod(0o600)
            return "host permits reading mode-zero test file"
        except OSError:
            return "host cannot apply permission-denied specimen"
    return None

def run_all():
    frozen_integrity()
    cases = json.loads((FIX / "cases.json").read_text(encoding="utf-8"))
    expected = json.loads((FIX / "expected.json").read_text(encoding="utf-8"))
    results = []
    for case in cases:
        cid = case["id"]
        with tempfile.TemporaryDirectory(prefix="grb-sr-") as temp:
            directory = Path(temp)
            root = directory / "collection"
            shutil.copytree(FIX / "sources", root)
            skipped = setup_case(directory, root, case)
            if skipped:
                results.append({"case":cid,"status":"skipped","reason":skipped})
                continue
            for kind in ["manifest", "request"]:
                path = directory / (kind + ".json")
                if kind in case.get("raw_config", {}):
                    path.write_text(case["raw_config"][kind], encoding="utf-8")
                else:
                    dump(path, case[kind])
            before = source_fingerprints(root)
            command = [sys.executable,"-I","-B",str(CLI),"--root",str(root),"--manifest",str(directory/"manifest.json"),"--request",str(directory/"request.json")]
            proc = subprocess.run(command,capture_output=True,text=True,encoding="utf-8",timeout=15,cwd=directory)
            e = expected[cid]
            actual = None
            try:
                actual = json.loads(proc.stdout)
                checks = {"status":actual["status"]==e["status"],"exit_code":proc.returncode==e["exit_code"],
                          "no_authority":actual["qualification"]["authority_granted"] is False,
                          "no_actuation":actual["qualification"]["actuation"]=="none",
                          "no_semantic_promotion":actual["qualification"]["semantic_applicability"]=="not_evaluated",
                          "no_authentication_claim":actual["qualification"]["provenance_authenticity"]=="not_verified",
                          "no_fallback":actual["scope"]["search_or_fallback"] is False,
                          "no_source_mutation":before==source_fingerprints(root),
                          "passage_only_on_success":("text" in (actual.get("span") or {})) == (e["exit_code"]==0)}
                for field,v in e["checks"].items():
                    try: checks[field] = lookup(actual,field) == v
                    except (KeyError,TypeError): checks[field] = False
            except (ValueError,KeyError,TypeError):
                checks={"valid_receipt":False}
            # Permit shutil teardown for the explicit permission-denied case.
            if "chmod_zero" in case.get("setup", {}):
                (root / case["setup"]["chmod_zero"]).chmod(0o600)
            results.append({"case":cid,"expected_status":e["status"],"status":"passed" if all(checks.values()) else "failed",
                            "exit_code":proc.returncode,"checks":checks,"receipt":actual,"stderr":proc.stderr})
    frozen_integrity()
    return {"standing":"deterministic synthetic local-source qualification only",
            "python":sys.version.split()[0],
            "expected_sha256":sha((FIX/"expected.json").read_bytes()),
            "implementation_sha256":sha(CLI.read_bytes()),
            "totals":{x:sum(r["status"]==x for r in results) for x in ["passed","failed","skipped"]},
            "results":results}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,help="Optional new report file only")
    a=p.parse_args()
    r=run_all()
    doc=json.dumps(r,ensure_ascii=True,indent=2)+"\n"
    if a.output:
        with a.output.open("x",encoding="utf-8") as f:f.write(doc)
    else:print(doc,end="")
    return 1 if r["totals"]["failed"] else 0
if __name__=="__main__":sys.exit(main())
