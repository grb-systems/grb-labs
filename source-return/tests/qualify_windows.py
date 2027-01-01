#!/usr/bin/env python3
"""GRB Source Return - separate native Windows qualification, synthetic records only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ARCHIVE = BASE / "GRB Source Return First Cast v0.1 PROTO.zip"
ARCHIVE_HASH = "ee054e03f520a9f1f2818f182ac5d40fdb46a8abf8ca66bae133f7560715be29"
CAST_HASH = "447b9acc51df9d583d259facdbfa782410200023a262ea49c8dc0cae40296031"
EXPECT_HASH = "cfa90fe0ffff7fee47997bd867f5424af208ad2d93c01ed0a067109accc8fcc5"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("utf-8"))

def unpack(directory):
    if digest(ARCHIVE) != ARCHIVE_HASH:
        raise RuntimeError("Original First Cast ZIP does not match retained fingerprint.")
    with ZipFile(ARCHIVE) as z:
        # Verify all entries before extracting into a fresh temporary directory.
        for m in z.infolist():
            p = (directory / m.filename).resolve()
            p.relative_to(directory.resolve())
        z.extractall(directory)
    cast = directory / "source-return"
    if digest(cast / "source_return.py") != CAST_HASH or digest(cast / "fixtures/expected.json") != EXPECT_HASH:
        raise RuntimeError("Frozen expectation or implementation fingerprint mismatch.")
    for line in (cast / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if digest(cast / name) != expected:
            raise RuntimeError("Package file fingerprint mismatch: " + name)
    return cast

def call(cmd, cwd, timeout=120):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout)
    return {"exit_code": p.returncode,
            "stdout": p.stdout.decode("utf-8", "replace"),
            "stderr": p.stderr.decode("utf-8", "replace")}

def specimen(cast, work, root, relative, label, expected, expected_span=None):
    man = work / "manifest.json"
    req = work / "request.json"
    write_json(man, {"schema_version":"1.0", "sources":[{"source_id":"fixture",
                "relative_path":relative, "representation":"utf8-text"}]})
    write_json(req, {"schema_version":"1.0","source_id":"fixture","start_line":1,"end_line":1})
    o = call([sys.executable,"-I","-B",str(cast / "source_return.py"),
              "--root",str(root),"--manifest",str(man),"--request",str(req)], work)
    try:
        receipt = json.loads(o["stdout"])
        success = expected.startswith("resolved_")
        passed = (receipt["status"] == expected and o["exit_code"] == (0 if success else 2)
                  and receipt["qualification"]["authority_granted"] is False
                  and receipt["qualification"]["semantic_applicability"] == "not_evaluated"
                  and receipt["scope"]["source_mutation"] is False
                  and ("text" in (receipt.get("span") or {})) == success)
        if expected_span is not None:
            passed = passed and receipt["span"]["text"] == expected_span
        return {"case": label, "expected": expected, "status":"passed" if passed else "failed",
                "exit_code":o["exit_code"],"receipt":receipt,"stderr":o["stderr"]}
    except (ValueError, KeyError, TypeError):
        return {"case":label,"expected":expected,"status":"failed","process":o}

def junction(work, name, target):
    # Only fixed relative names in this new test directory; no external target.
    target_path = (work / target).resolve(strict=True)
    o = call(["cmd.exe","/d","/c","mklink","/J",name,str(target_path)],work,30)
    p = work / name
    if o["exit_code"] != 0:
        return None, o
    if not (getattr(p.lstat(),"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise RuntimeError("mklink returned success without a reparse-point attribute.")
    if p.resolve(strict=True) != target_path:
        os.rmdir(p)
        raise RuntimeError("Junction did not resolve to its designated synthetic target.")
    return p, o

def windows_cases(cast, work):
    work.mkdir()
    root = work / "collection"
    outside = work / "outside"
    inner = root / "inner"
    for directory in (root, outside, inner):
        directory.mkdir()
    source = root / "record.txt"
    source.write_bytes(b"exact synthetic record\r\nsecond line\r\n")
    (inner / "record.txt").write_bytes(b"inner fixture\r\n")
    (outside / "record.txt").write_bytes(b"outside fixture\r\n")
    files = [source, inner / "record.txt", outside / "record.txt"]
    before = {str(x.relative_to(work)):digest(x) for x in files}
    results = [
        specimen(cast,work,root,"record.txt","WIN01-native-CRLF","resolved_unpinned",
                 "exact synthetic record\r\n"),
        specimen(cast,work,root,"absent.txt","WIN02-missing-source","source_unavailable"),
    ]
    links = []
    try:
        for label, name, target, selected_root, relative in [
            ("WIN03-internal-junction","collection\\join_inner","collection\\inner",root,"join_inner/record.txt"),
            ("WIN04-escaping-junction","collection\\join_outer","outside",root,"join_outer/record.txt"),
            ("WIN05-junction-root","root_alias","collection",work / "root_alias","record.txt")
        ]:
            link, process = junction(work,name,target)
            if link is None:
                results.append({"case":label,"status":"skipped","reason":"native junction creation unavailable","process":process})
                continue
            links.append(link)
            results.append(specimen(cast,work,selected_root,relative,label,"boundary_denied"))
    finally:
        # Remove only the link entries we made, never their targets.
        for link in reversed(links):
            os.rmdir(link)
    after = {str(x.relative_to(work)):digest(x) for x in files}
    results.append({"case":"WIN06-synthetic-source-integrity","status":"passed" if before==after else "failed",
                    "before":before,"after":after})
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-kit",action="store_true",help="Verify package bytes only, no Windows result.")
    args=parser.parse_args()
    if not args.check_kit and os.name != "nt":
        print("This requires native Windows. No qualification result recorded.")
        return 2
    with tempfile.TemporaryDirectory(prefix="GRB-SR-qualification-") as directory:
        temp=Path(directory)
        cast=unpack(temp)
        if args.check_kit:
            print("Kit bytes verified. This is NOT a Windows qualification.")
            return 0
        when=datetime.now(timezone.utc)
        report={"standing":"native Windows synthetic local qualification; no real corpus or authority qualification",
                "observed_at_utc":when.isoformat(),"platform":platform.platform(),"python":sys.version,
                "archive_sha256":digest(ARCHIVE),"implementation_sha256":digest(cast/"source_return.py"),
                "expected_sha256":digest(cast/"fixtures/expected.json")}
        out=temp/"frozen_run.json"
        proc=call([sys.executable,"-I","-B",str(cast/"tests/run_frozen_cases.py"),"--output",str(out)],cast,300)
        report["frozen_process"]=proc
        report["frozen_run"]=json.loads(out.read_bytes()) if out.exists() else None
        try:
            report["windows_cases"]=windows_cases(cast,temp/"win_cases")
        except Exception as error:
            report["windows_cases"]=[{"case":"supplemental-run","status":"failed","error":repr(error)}]
        report["windows_totals"]={s:sum(x["status"]==s for x in report["windows_cases"]) for s in ("passed","failed","skipped")}
        report["post_run_implementation_sha256"]=digest(cast/"source_return.py")
        report["post_run_expected_sha256"]=digest(cast/"fixtures/expected.json")
        frozen_totals=(report["frozen_run"] or {}).get("totals")
        dest=BASE/("Windows_Qualification_"+when.strftime("%Y%m%dT%H%M%SZ")+".json")
        with dest.open("x",encoding="utf-8",newline="\n") as f:
            json.dump(report,f,indent=2,ensure_ascii=True)
            f.write("\n")
        print("Frozen rack:",frozen_totals)
        print("Windows supplemental:",report["windows_totals"])
        print("Return this report to Dot:",dest.name)
        fail=(not frozen_totals or proc["exit_code"]!=0 or frozen_totals["failed"] or report["windows_totals"]["failed"]
              or report["post_run_implementation_sha256"]!=CAST_HASH or report["post_run_expected_sha256"]!=EXPECT_HASH)
        return 1 if fail else 0
if __name__=="__main__":
    sys.exit(main())
