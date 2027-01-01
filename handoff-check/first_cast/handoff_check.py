"""GRB Handoff Check first cast. Deterministic assessment of supplied facts only."""
import argparse
import json
from pathlib import Path
import sys

def assess(case):
    op = case["operation"]
    for key in ("operation_id", "requested_effect", "target"):
        if not isinstance(op[key], str) or not op[key].strip():
            raise ValueError("operation fields must be nonempty strings")
    attempts, reports, confirms, denies, other, ignored = [], [], [], [], [], []
    for ev in case.get("evidence", []):
        if not ev.get("source_handle") or not ev.get("target") or ev.get("operation_id") != op["operation_id"]:
            ignored.append(ev)
            continue
        kind = ev.get("kind")
        if kind == "attempt":
            attempts.append(ev)
        elif kind == "worker_report":
            reports.append(ev)
        elif kind in ("effect_confirmed", "effect_not_observed"):
            # 'authoritative' is an input assertion, not authentication.
            if ev.get("authoritative") is not True or ev.get("effect") != op["requested_effect"]:
                ignored.append(ev)
            elif ev["target"] == op["target"]:
                (confirms if kind == "effect_confirmed" else denies).append(ev)
            elif kind == "effect_confirmed":
                other.append(ev)
        else:
            ignored.append(ev)
    if confirms and denies:
        status = "conflicting_evidence"
    elif confirms:
        status = "requested_effect_confirmed_in_supplied_evidence"
    elif denies:
        status = "requested_effect_not_observed_in_supplied_evidence"
    else:
        status = "requested_effect_unverified"
    auth = case.get("authorization", {})
    if not isinstance(auth, dict):
        raise ValueError("authorization must be an object")
    return {
        "operation": op, "disposition": status,
        "attempt_recorded": any(e["target"] == op["target"] for e in attempts),
        "attempt_records": attempts, "worker_reports_not_confirmation": reports,
        "requested_effect_evidence": confirms, "requested_effect_negative_evidence": denies,
        "different_target_effects": other, "unqualified_or_unrecognized_evidence": ignored,
        "authorization_as_supplied_only": auth,
        "next_action": "No action authorized by this checker. Recover original evidence and independently qualify current status and permission before any consequential action.",
        "return": {"operation_id": op["operation_id"], "source_handles": sorted({e["source_handle"] for e in attempts+reports+confirms+denies+other}), "requalification_condition": "When current effect or a proposed next operation becomes material."},
        "limits": "This checks structured assertions, not actual external state, provenance authenticity, temporal validity, or permission. Conflicts remain unresolved. No actuation."
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", type=Path)
    p.add_argument("--output", type=Path)
    a=p.parse_args()
    try:
        out=json.dumps(assess(json.loads(a.case.read_text(encoding="utf-8-sig"))),ensure_ascii=True,indent=2)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8") as f: f.write(out)
        else: print(out,end="")
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
        print(f"Handoff Check: {e}",file=sys.stderr); return 2
    return 0
if __name__ == "__main__": sys.exit(main())
