#!/usr/bin/env python3
"""GRB Source Return first cast: one bounded local UTF-8 source receipt.

Read-only, standard library, no search, network, semantic verification or authorization.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SCHEMA = "1.0"
MAX_SOURCE_BYTES = 8 * 1024 * 1024
MAX_SPAN_BYTES = 64 * 1024
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_REQUEST_BYTES = 64 * 1024
MATCHED = "resolved_matched_source_and_span"
MATCHED_SOURCE = "resolved_matched_source_span_unpinned"
UNPINNED = "resolved_unpinned"
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


class Disposition(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def refuse(status, detail):
    raise Disposition(status, detail)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def reject_duplicate_keys(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate JSON object key")
        d[k] = v
    return d


def reject_constant(value):
    raise ValueError("non-finite JSON number")


def is_text(value, limit=512):
    return (isinstance(value, str) and 0 < len(value) <= limit
            and bool(value.strip()) and not any(ord(c) < 32 or 127 <= ord(c) <= 159
                                                or 0xD800 <= ord(c) <= 0xDFFF for c in value))


def check_object(obj, required, optional, label):
    if not isinstance(obj, dict):
        refuse("input_invalid", label + " must be a JSON object")
    if not required.issubset(obj):
        refuse("input_invalid", label + " is missing required fields")
    if set(obj) - required - optional:
        refuse("input_invalid", label + " contains unsupported fields")


def version_label(obj, key, label):
    if key in obj and not is_text(obj[key]):
        refuse("input_invalid", label + " must be a bounded nonempty string")


def pin(obj, key, label):
    if key not in obj:
        return None
    value = obj[key]
    if not isinstance(value, str) or not HEX64.fullmatch(value):
        refuse("input_invalid", label + " must be a 64-digit SHA-256 hex string")
    return value.lower()


def read_config(path, limit, label):
    """The caller explicitly names config files; they are not source coordinates."""
    try:
        st = path.lstat()
        if is_reparse_or_symlink(st) or not stat.S_ISREG(st.st_mode):
            refuse("input_invalid", label + " must be a regular non-symlink file")
        if st.st_size > limit:
            refuse("resource_limit", label + " exceeds its input size limit")
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as f:
            opened = os.fstat(f.fileno())
            if not stat.S_ISREG(opened.st_mode) or (st.st_dev, st.st_ino) != (opened.st_dev, opened.st_ino):
                refuse("input_invalid", label + " changed before read")
            if opened.st_size > limit:
                refuse("resource_limit", label + " exceeds its input size limit")
            raw = f.read(limit + 1)
            finished = os.fstat(f.fileno())
            if len(raw) > limit:
                refuse("resource_limit", label + " exceeds its input size limit")
            if not same_snapshot(opened, finished, len(raw)):
                refuse("input_invalid", label + " changed during read")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=reject_duplicate_keys,
                          parse_constant=reject_constant)
    except Disposition:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError):
        refuse("input_invalid", label + " could not be read as strict UTF-8 JSON")


def is_reparse_or_symlink(st):
    # Windows reparse points include junctions. Static checks are intentionally conservative.
    attributes = getattr(st, "st_file_attributes", 0)
    return stat.S_ISLNK(st.st_mode) or bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def same_snapshot(first, last, byte_count):
    return ((first.st_dev, first.st_ino, first.st_size, first.st_mtime_ns, first.st_ctime_ns) ==
            (last.st_dev, last.st_ino, last.st_size, last.st_mtime_ns, last.st_ctime_ns)
            and last.st_size == byte_count)


def make_receipt():
    return {
        "schema_version": SCHEMA,
        "tool": "grb-source-return-first-cast",
        "status": None, "detail": None, "requested": None, "source": None, "span": None,
        "scope": {
            "operation": "one caller-specified local UTF-8 source occurrence",
            "root": "caller-selected root",
            "line_basis": "1-based inclusive; LF delimiters retained, CRLF retained; no phantom final line",
            "max_source_bytes": MAX_SOURCE_BYTES,
            "max_span_bytes": MAX_SPAN_BYTES,
            "max_manifest_bytes": MAX_MANIFEST_BYTES,
            "max_request_bytes": MAX_REQUEST_BYTES,
            "search_or_fallback": False,
            "external_access": False,
            "source_mutation": False,
        },
        "qualification": {
            "manifest_identity": "caller_supplied_mapping_not_authenticated",
            "version_label": "caller_supplied_label_not_authenticated",
            "expected_fingerprint_origin": "caller_supplied_not_independently_verified",
            "provenance_authenticity": "not_verified",
            "semantic_applicability": "not_evaluated",
            "source_completeness": "not_established",
            "authority_granted": False,
            "actuation": "none",
            "boundary_strength": "bounded local read; not a hostile-filesystem sandbox or authorization gate",
        },
        "next_action": "No automatic further action; requalify any subsequent examination separately."
    }


def validate_request(request, receipt):
    check_object(request, {"schema_version", "source_id", "start_line", "end_line"},
                 {"expected_sha256", "expected_span_sha256", "expected_version"}, "request")
    if request["schema_version"] != SCHEMA:
        refuse("input_invalid", "unsupported request schema version")
    if not is_text(request["source_id"]):
        refuse("input_invalid", "source_id must be a bounded nonempty exact string")
    source_pin = pin(request, "expected_sha256", "request expected_sha256")
    span_pin = pin(request, "expected_span_sha256", "request expected_span_sha256")
    version_label(request, "expected_version", "request expected_version")
    start, end = request["start_line"], request["end_line"]
    # Do not include arbitrary non-coordinate objects in the return receipt.
    receipt["requested"] = {
        "source_id": request["source_id"],
        "start_line": start if type(start) is int else None,
        "end_line": end if type(end) is int else None,
        "expected_sha256": source_pin, "expected_span_sha256": span_pin,
        "expected_version": request.get("expected_version")
    }
    if type(start) is not int or type(end) is not int or start < 1 or end < start:
        refuse("span_invalid", "line range must contain positive integers with start <= end")
    return source_pin, span_pin


def locate(manifest, source_id):
    check_object(manifest, {"schema_version", "sources"}, set(), "manifest")
    if manifest["schema_version"] != SCHEMA:
        refuse("input_invalid", "unsupported manifest schema version")
    if not isinstance(manifest["sources"], list):
        refuse("input_invalid", "manifest sources must be a list")
    records = {}
    duplicate = False
    for row in manifest["sources"]:
        check_object(row, {"source_id", "relative_path", "representation"},
                     {"version", "expected_sha256"}, "manifest source row")
        if not is_text(row["source_id"]) or not is_text(row["relative_path"], 4096) or not is_text(row["representation"], 80):
            refuse("input_invalid", "manifest ID, path and representation must be bounded nonempty strings")
        version_label(row, "version", "manifest version")
        pin(row, "expected_sha256", "manifest expected_sha256")
        if row["source_id"] in records:
            duplicate = True
        else:
            records[row["source_id"]] = row
    if duplicate:
        refuse("ambiguous_id", "manifest does not satisfy the unique source-ID contract")
    if source_id not in records:
        refuse("id_not_found", "requested ID is not present in this supplied manifest")
    return records[source_id]


def path_parts(rel):
    # A deliberately portable POSIX-style address grammar, including Windows protections.
    if (rel.startswith("/") or "\\" in rel or ":" in rel):
        refuse("boundary_denied", "source path must be relative and POSIX-style")
    parts = rel.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL"} | {"COM" + str(i) for i in range(1, 10)} | {"LPT" + str(i) for i in range(1, 10)}
    for part in parts:
        if not part or part in (".", "..") or part.endswith((".", " ")) or part.split(".")[0].upper() in reserved:
            refuse("boundary_denied", "source path contains a nonportable or traversal component")
    return parts


def checked_source(root: Path, rel: str):
    parts = path_parts(rel)
    try:
        original_root = root.lstat()
        if is_reparse_or_symlink(original_root):
            refuse("boundary_denied", "selected root must not itself be a symlink or reparse point")
        if not stat.S_ISDIR(original_root.st_mode):
            refuse("source_unavailable", "selected root is not an available directory")
        base = root.resolve(strict=True)
        cur = base
        st = original_root
        for i, part in enumerate(parts):
            cur = cur / part
            st = cur.lstat()
            if is_reparse_or_symlink(st):
                refuse("boundary_denied", "source path includes a symlink or reparse point")
            if i < len(parts) - 1 and not stat.S_ISDIR(st.st_mode):
                refuse("source_unavailable", "source intermediate component is not a directory")
        if not stat.S_ISREG(st.st_mode):
            refuse("representation_unsupported", "source is not a regular file")
        try:
            cur.resolve(strict=True).relative_to(base)
        except ValueError:
            refuse("boundary_denied", "source resolves outside the selected root")
        return base, parts, cur, st
    except Disposition:
        raise
    except (OSError, RuntimeError, ValueError):
        refuse("source_unavailable", "source or selected root could not be resolved within scope")


def open_source(base, parts, path):
    # On hosts with dir_fd and O_NOFOLLOW, walk directory descriptors without following links.
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    if os.open in getattr(os, "supports_dir_fd", set()) and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"):
        dflags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        directory = os.open(base, dflags)
        try:
            for part in parts[:-1]:
                next_dir = os.open(part, dflags, dir_fd=directory)
                os.close(directory)
                directory = next_dir
            return os.open(parts[-1], flags, dir_fd=directory)
        finally:
            os.close(directory)
    return os.open(path, flags)


def read_source(base, parts, path, inspected):
    if inspected.st_size > MAX_SOURCE_BYTES:
        refuse("resource_limit", "source exceeds byte cap; no partial passage returned")
    try:
        fd = open_source(base, parts, path)
        with os.fdopen(fd, "rb") as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or (inspected.st_dev, inspected.st_ino) != (st.st_dev, st.st_ino):
                refuse("source_unavailable", "source changed between inspection and opening")
            if st.st_size > MAX_SOURCE_BYTES:
                refuse("resource_limit", "source exceeds byte cap; no partial passage returned")
            data = f.read(MAX_SOURCE_BYTES + 1)
            after = os.fstat(f.fileno())
        if len(data) > MAX_SOURCE_BYTES:
            refuse("resource_limit", "source exceeds byte cap; no partial passage returned")
        if not same_snapshot(st, after, len(data)):
            refuse("source_unavailable", "source changed during read")
        return data
    except Disposition:
        raise
    except OSError:
        refuse("source_unavailable", "source could not be opened or read within caller's scope")


def exact_span(data, start, end):
    # Raw bytes; LF only. CRLF and bare CR preserved. A terminal LF is not an extra line.
    count = data.count(b"\n") + int(bool(data) and not data.endswith(b"\n"))
    if end > count:
        refuse("span_invalid", "requested line range exceeds the exact source line count")
    pos = 0
    for _ in range(start - 1):
        pos = data.index(b"\n", pos) + 1
    stop = pos
    for _ in range(end - start + 1):
        i = data.find(b"\n", stop)
        stop = len(data) if i == -1 else i + 1
    if stop - pos > MAX_SPAN_BYTES:
        refuse("resource_limit", "requested span exceeds byte cap; no partial passage returned")
    return data[pos:stop], count


def assess(root, manifest_path, request_path):
    receipt = make_receipt()
    try:
        request = read_config(request_path, MAX_REQUEST_BYTES, "request")
        req_pin, span_pin = validate_request(request, receipt)
        manifest = read_config(manifest_path, MAX_MANIFEST_BYTES, "manifest")
        row = locate(manifest, request["source_id"])
        m_pin = pin(row, "expected_sha256", "manifest expected_sha256")
        expected = req_pin if req_pin is not None else m_pin
        expected_origin = ("manifest_and_request" if req_pin is not None and m_pin is not None
                           else "request" if req_pin is not None else "manifest" if m_pin is not None else None)
        src = {
            "source_id": row["source_id"], "relative_path": row["relative_path"],
            "representation": row["representation"], "declared_version": row.get("version"),
            "expected_version": request.get("expected_version"), "version_match": None,
            "manifest_expected_sha256": m_pin, "request_expected_sha256": req_pin,
            "expected_sha256": expected, "expected_pin_origin": expected_origin,
            "observed_sha256": None, "byte_count": None, "hash_match": None,
            "line_count": None
        }
        receipt["source"] = src
        if m_pin is not None and req_pin is not None and m_pin != req_pin:
            src["expected_sha256"] = None
            src["expected_pin_origin"] = "conflict"
            refuse("conflicting_expectations", "manifest and request fingerprint expectations disagree")
        if "expected_version" in request:
            src["version_match"] = row.get("version") == request["expected_version"]
            if not src["version_match"]:
                refuse("version_mismatch", "requested version label does not match the manifest declaration")
        if row["representation"] != "utf8-text":
            refuse("representation_unsupported", "only exact UTF-8 text representation is supported")
        base, parts, path, inspected = checked_source(root, row["relative_path"])
        data = read_source(base, parts, path, inspected)
        src["byte_count"] = len(data)
        src["observed_sha256"] = sha256(data)
        if expected is not None:
            src["hash_match"] = expected == src["observed_sha256"]
            if not src["hash_match"]:
                refuse("version_mismatch", "observed source bytes do not match retained expected SHA-256")
        # A byte match does not mean text can be interpreted in the nominated representation.
        try:
            data.decode("utf-8", errors="strict")
        except UnicodeError:
            refuse("representation_unsupported", "source is not strict UTF-8; no replacement decoding")
        payload, count = exact_span(data, request["start_line"], request["end_line"])
        src["line_count"] = count
        span = {"start_line": request["start_line"], "end_line": request["end_line"],
                "byte_count": len(payload), "expected_sha256": span_pin,
                "observed_sha256": sha256(payload), "hash_match": None}
        receipt["span"] = span
        if span_pin is not None:
            span["hash_match"] = span["observed_sha256"] == span_pin
            if not span["hash_match"]:
                refuse("span_mismatch", "observed span bytes do not match retained expected span SHA-256")
        span["text"] = payload.decode("utf-8", errors="strict")
        receipt["status"] = MATCHED if expected is not None and span_pin is not None else MATCHED_SOURCE if expected is not None else UNPINNED
        receipt["detail"] = "Exactly addressed text recovered within scope; no provenance, semantic or authority qualification follows."
    except Disposition as exc:
        receipt["status"], receipt["detail"] = exc.status, exc.detail
        if receipt["span"] is not None:
            receipt["span"].pop("text", None)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Explicit permitted local source directory")
    parser.add_argument("--manifest", type=Path, required=True, help="UTF-8 manifest JSON")
    parser.add_argument("--request", type=Path, required=True, help="UTF-8 request JSON")
    args = parser.parse_args(argv)
    receipt = assess(args.root, args.manifest, args.request)
    # ASCII JSON escaping preserves Unicode in decoded JSON and avoids Windows console encodings.
    print(json.dumps(receipt, ensure_ascii=True, indent=2, allow_nan=False))
    return 0 if receipt["status"].startswith("resolved_") else 2


if __name__ == "__main__":
    sys.exit(main())
