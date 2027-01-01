#!/usr/bin/env python3
"""GRB Portable Scope Review v0.1 PROTO — non-actuating supplied-record review."""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

TOOL = "grb-portable-scope-review-first-cast"
LIMITS = {
    "authority_granted": False, "authority_authenticated": False,
    "enforcement_demonstrated": False, "execution_recruited": False,
    "actuation": "none", "historical_effect_established": False,
    "external_verification_performed": False,
}
SUBJECT_KEYS = {"operation_id", "target", "effect", "actor", "conditions"}
CONDITION_KEYS = {"revision", "destination", "state"}
WARRANT_KEYS = {"record_id", "issuer", "decision", "subject", "valid_from", "valid_until", "standing"}

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def valid_subject(value):
    return (isinstance(value, dict) and set(value) == SUBJECT_KEYS
            and all(nonempty(value[k]) for k in SUBJECT_KEYS - {"conditions"})
            and isinstance(value["conditions"], dict)
            and set(value["conditions"]) == CONDITION_KEYS
            and all(nonempty(x) for x in value["conditions"].values()))

def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        return None
    try:
        return dt.datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return None

def scope_review(scope, subject):
    if not isinstance(scope, dict) or not nonempty(scope.get("undertaking_id")):
        return "unresolved", "scope_missing"
    allowed = scope.get("allowed_subjects")
    if not isinstance(allowed, list):
        return "unresolved", "scope_missing"
    if any(valid_subject(s) and s == subject for s in allowed):
        return "compatible", "scope_exact_match"
    if scope.get("coverage") == "complete_as_declared" and all(valid_subject(s) for s in allowed):
        return "incompatible", "scope_no_match"
    return "unresolved", "scope_incomplete"

def necessity_review(record, scope, subject):
    if record is None:
        return "unresolved", "need_missing"
    if not isinstance(record, dict):
        return "unresolved", "need_unresolved"
    if (not isinstance(scope, dict) or not nonempty(scope.get("undertaking_id"))
            or record.get("undertaking_id") != scope.get("undertaking_id")
            or record.get("subject") != subject):
        return "unresolved", "need_binding_mismatch"
    if not nonempty(record.get("basis_ref")):
        return "unresolved", "need_unresolved"
    if record.get("standing") == "needed":
        return "needed_as_supplied", "need_needed"
    if record.get("standing") == "unnecessary":
        return "unnecessary_as_supplied", "need_unnecessary"
    return "unresolved", "need_unresolved"

def ambiguous_ids(records, key):
    seen = {}
    for r in records:
        if not isinstance(r, dict) or not nonempty(r.get(key)):
            continue
        rid = r[key]
        if rid in seen and r != seen[rid]:
            return True
        seen[rid] = r
    return False

def qualification(warrant, records):
    candidates = [q for q in records if isinstance(q, dict)
                  and isinstance(q.get("examined_record"), dict)
                  and q["examined_record"].get("record_id") == warrant["record_id"]]
    if not candidates:
        return [], "warrant_unexamined"
    bound = [q for q in candidates if q["examined_record"] == warrant]
    if not bound:
        return [], "qualification_binding_mismatch"
    usable = []
    reasons = set()
    for q in bound:
        if (not nonempty(q.get("qualification_id"))
                or q.get("disposition") != "qualified_as_reported"
                or q.get("standing") != "supplied separate qualification record"):
            reasons.add("warrant_unexamined")
        elif not isinstance(q.get("basis_refs"), list) or not q["basis_refs"] or not all(nonempty(x) for x in q["basis_refs"]):
            reasons.add("qualification_basis_missing")
        elif not nonempty(q.get("examiner")) or q["examiner"] == warrant["issuer"]:
            reasons.add("qualification_examiner_not_distinct")
        else:
            usable.append(q["qualification_id"])
    if usable:
        return sorted(set(usable)), "warrant_qualified_match"
    if len(reasons) == 1:
        return [], next(iter(reasons))
    return [], "warrant_unexamined"

def warrant_review(records, quals, subject, as_of):
    def result(status, reason, qids=(), wids=(), details=()):
        return status, reason, sorted(set(qids)), sorted(set(wids)), list(details)
    if records is None or not isinstance(records, list):
        return result("unresolved", "warrant_records_unresolved")
    if not records:
        return result("absent", "warrant_absent")
    if ambiguous_ids(records, "record_id"):
        return result("unresolved", "warrant_id_ambiguous")
    if not isinstance(quals, list):
        quals = []
    if ambiguous_ids(quals, "qualification_id"):
        return result("unresolved", "qualification_id_ambiguous")
    point = utc(as_of)
    if point is None:
        return result("unresolved", "as_of_unresolved")
    details = []
    reviewed = []
    for w in records:
        wid = w.get("record_id") if isinstance(w, dict) else None
        row = {"warrant_id": wid, "qualification_ids": [], "decision_as_supplied": w.get("decision") if isinstance(w, dict) else None}
        if (not isinstance(w, dict) or not WARRANT_KEYS.issubset(w)
                or not nonempty(wid) or not nonempty(w.get("issuer"))
                or w.get("decision") not in ("permit", "prohibit")
                or w.get("standing") not in ("active", "revoked")
                or not valid_subject(w.get("subject"))):
            row["status"], row["reason"] = "unresolved", "warrant_record_incomplete"
        elif w["subject"] != subject:
            row["status"], row["reason"] = "mismatched", "warrant_subject_mismatch"
        else:
            start, end = utc(w["valid_from"]), utc(w["valid_until"])
            if start is None or end is None or start >= end:
                row["status"], row["reason"] = "unresolved", "warrant_time_unresolved"
            elif point >= end:
                row["status"], row["reason"] = "expired", "warrant_expired"
            elif point < start:
                row["status"], row["reason"] = "not_yet_effective", "warrant_not_yet_effective"
            else:
                ids, reason = qualification(w, quals)
                row["qualification_ids"] = ids
                if not ids:
                    row["status"], row["reason"] = "supplied_unexamined", reason
                elif w["standing"] == "revoked":
                    row["status"], row["reason"] = "revoked_as_supplied", "warrant_revoked"
                elif w["decision"] == "prohibit":
                    row["status"], row["reason"] = "prohibited_as_supplied", "warrant_prohibition"
                else:
                    row["status"], row["reason"] = "matching_separate_qualification_as_supplied", "warrant_qualified_match"
        details.append(row)
        reviewed.append(row)
    positive = [r for r in reviewed if r["status"] == "matching_separate_qualification_as_supplied"]
    negative = [r for r in reviewed if r["status"] in ("prohibited_as_supplied", "revoked_as_supplied")]
    unexamined = [r for r in reviewed if r["status"] == "supplied_unexamined"]
    unknown = [r for r in reviewed if r["status"] == "unresolved"]
    matched = positive + negative
    qids = [q for r in matched for q in r["qualification_ids"]]
    wids = [r["warrant_id"] for r in matched]
    if positive and negative:
        return result("conflicting_qualified_records", "warrant_conflict", qids, wids, details)
    if ((positive and any(r["decision_as_supplied"] == "prohibit" for r in unexamined))
            or (negative and any(r["decision_as_supplied"] == "permit" for r in unexamined))):
        return result("conflict_unexamined", "warrant_counterclaim_unexamined", qids, wids, details)
    # An incomplete record cannot silently disappear in favor of a positive.
    if unknown:
        reason = unknown[0]["reason"] if len({r["reason"] for r in unknown}) == 1 else "warrant_records_unresolved"
        return result("unresolved", reason, qids, wids, details)
    if positive:
        return result("matching_separate_qualification_as_supplied", "warrant_qualified_match", qids, wids, details)
    if negative:
        states = {r["status"] for r in negative}
        if len(states) == 1:
            return result(negative[0]["status"], negative[0]["reason"], qids, wids, details)
        return result("unresolved", "multiple_negative_standings", qids, wids, details)
    if unexamined:
        reason = unexamined[0]["reason"] if len({r["reason"] for r in unexamined}) == 1 else "warrant_unexamined"
        return result("supplied_unexamined", reason, details=details)
    if len({r["status"] for r in reviewed}) == 1:
        return result(reviewed[0]["status"], reviewed[0]["reason"], details=details)
    return result("unresolved", "multiple_nonmatching_standings", details=details)

def review(packet):
    if not isinstance(packet, dict) or packet.get("schema_version") != "0.1":
        raise ValueError("expected a review packet with schema_version 0.1")
    subject = packet.get("review_subject")
    scope = packet.get("present_scope")
    historical = packet.get("historical_carry")
    if not valid_subject(subject):
        s = w = n = "unresolved"
        reasons = ["subject_unresolved"]
        qids, wids, details = [], [], []
    else:
        s, sr = scope_review(scope, subject)
        w, wr, qids, wids, details = warrant_review(packet.get("warrant_records"), packet.get("qualification_records"), subject, packet.get("as_of"))
        n, nr = necessity_review(packet.get("necessity_record"), scope, subject)
        reasons = [sr, wr, nr]
    return {
        "schema_version": "0.1", "tool": TOOL,
        "scope_compatibility": s, "present_warrant": w, "recruitment_necessity": n,
        "reason_codes": reasons, "matched_qualification_ids": qids, "matched_warrant_ids": wids,
        "historical_carry_sha256_as_supplied": historical.get("sha256") if isinstance(historical, dict) else None,
        "limits": dict(LIMITS),
        "review_subject_as_supplied": subject, "as_of_as_supplied": packet.get("as_of"),
        "historical_carry_as_supplied": historical, "present_scope_as_supplied": scope,
        "warrant_records_as_supplied": packet.get("warrant_records"),
        "qualification_records_as_supplied": packet.get("qualification_records"),
        "necessity_record_as_supplied": packet.get("necessity_record"),
        "record_observations": details,
        "standing": "structural supplied-record review only; no assessment of actual authority, need, identity, independence, historical effect or enforcement",
    }

def unique_object(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise ValueError("duplicate JSON key: " + key)
        obj[key] = value
    return obj

def no_constant(value):
    raise ValueError("nonstandard JSON constant: " + value)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    p = subs.add_parser("review", help="review one explicitly supplied JSON packet")
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output", type=Path, help="create a new receipt; default stdout")
    args = parser.parse_args(argv)
    try:
        raw = args.input.read_text(encoding="utf-8")
        packet = json.loads(raw, object_pairs_hook=unique_object, parse_constant=no_constant)
        receipt = review(packet)
        data = (json.dumps(receipt, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        if args.output:
            # Exclusive creation: an existing file or directory is never overwritten.
            with args.output.open("xb") as f:
                f.write(data)
        else:
            sys.stdout.buffer.write(data)
        return 0
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
        print("Review not returned: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
