#!/usr/bin/env python3
"""Checkout entry point for the exact kit's six Windows supplemental specimens."""
import json
import os
from pathlib import Path
import sys
import tempfile
from qualify_windows import windows_cases, CAST_HASH, EXPECT_HASH, digest

if __name__ == "__main__":
    if os.name != "nt":
        print("Native Windows is required; no qualification result recorded.")
        sys.exit(2)
    cast = Path(__file__).resolve().parent.parent
    if digest(cast / "source_return.py") != CAST_HASH or digest(cast / "fixtures/expected.json") != EXPECT_HASH:
        raise RuntimeError("Executable or frozen expectation fingerprint mismatch.")
    with tempfile.TemporaryDirectory(prefix="GRB-SR-win-") as temp:
        results = windows_cases(cast, Path(temp) / "win_cases")
    totals = {s: sum(x["status"] == s for x in results) for s in ("passed", "failed", "skipped")}
    print(json.dumps({"standing": "separate synthetic Windows supplements", "totals": totals, "results": results}, indent=2, ensure_ascii=True))
    sys.exit(1 if totals["failed"] else 0)
