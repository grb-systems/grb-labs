# Source Return — First Cast v0.1

**Standing:** DEV / PROTO, second GRB Labs instrument; bounded cross-platform synthetic qualification. Python standard library only. Tested on Linux x86_64 (Python 3.12.16) and Windows 11 AMD64 (Python 3.14.8). Windows symlink and native ACL-denial qualification, Tower and real-corpus qualification remain outstanding.

Recover an exact addressed occurrence from a caller-selected local UTF-8 collection or return a differentiated non-recovery. The instrument is read-only, human-invoked, bounded to one source. It does not search, guess, retry, modify sources, contact external services, authenticate source provenance, decide semantic applicability, or authorize an action.

## Quick start

Extract the package. From the source-return directory:

```powershell
py -3 source_return.py --root fixtures/sources --manifest fixtures/example_manifest.json --request fixtures/example_request.json
py -3 tests/run_frozen_cases.py
```

On Linux/macOS, replace py -3 with python3. To preserve a new test report use --output results/new_run.json on the test runner (existing files are refused). The Source Return executable emits JSON to stdout only. Redirect explicitly if desired; no files are created or changed by the instrument. Anticipated receipt outcomes use exit 0 for resolved_* and exit 2 for non-recovery; malformed CLI arguments are handled by argparse.

Optional, separately qualified comparison using a downloaded copy of the previously published GRB Labs commit:

```powershell
py -3 tests/examine_handoff_composition.py --handoff-checkout "C:\path\to\grb-labs"
```

The composition driver checks the published Handoff Check blob before running it, uses only supplied fictional records, and creates no automatic approval or authorization.

## Manifest and request contract

The caller supplies a single JSON manifest (schema_version: "1.0", sources array). Each row has exact unique source_id, POSIX-style relative_path, representation: "utf8-text", optional version label and optional expected_sha256 raw-byte fingerprint. No unknown fields or duplicate JSON object keys; duplicate IDs anywhere cause a differentiated ambiguity return.

The request must contain schema_version: "1.0", source_id, and inclusive positive 1-based integer start_line and end_line. Optional expected_version, expected_sha256 and expected_span_sha256 express caller-retained expectations. Check the actual examples for JSON syntax and pinned hashes. An expected source hash may be in the manifest, request or both; conflicting pins are not silently resolved. The expected version label is a declared manifest label, not proof of a historical version. Independent origin of a fingerprint is not verified by this tool.

**Representation:** strict UTF-8 source bytes, LF-indexed lines. LF (including CRLF) remains in the returned exact text; bare CR stays literal; a terminal newline creates no phantom final line. No Unicode normalization or replacement decoding. Empty file contains no lines; a single LF is an actual blank line. Hashes refer to raw bytes, not a normalized passage. Returned JSON may escape Unicode but preserves decoded text and raw-span SHA-256.

**Resource bounds:** 1 MiB manifest, 64 KiB request, 8 MiB source, 64 KiB exact returned span. Invalid range, malformed input, unsupported carrier, mismatch, size limit and access failure return explicit dispositions; no partial passage is silently substituted.

## Return and qualification

| Status | Meaning |
|---|---|
| resolved_matched_source_and_span | Exact selected source bytes and exact span both match supplied retained pins. |
| resolved_matched_source_span_unpinned | Source pin matches; selected span recovered without a supplied span pin. |
| resolved_unpinned | Source recovered; source fingerprint not supplied. Span pin, if supplied, may match independently. |
| id_not_found / ambiguous_id | No exact ID in this manifest, or unique-ID contract not met. |
| boundary_denied / source_unavailable | A path crosses the permitted static boundary or a source cannot be opened/read. |
| representation_unsupported | Unsupported representation, nonregular file or invalid UTF-8. |
| conflicting_expectations / version_mismatch | Pins conflict or observed source/version label does not match supplied expectation. |
| span_invalid / span_mismatch | Selected interval is invalid or span fingerprint differs. |
| resource_limit / input_invalid | Bounded input or reading requirements are not met. |

A receipt records request, resolved caller-declared source metadata, independently computed observed byte and span hashes, comparisons, scope, limitations and an exact passage only on success. Failure returns no source passage. A successful unpinned read does not establish a prior version match. Matching bytes do not establish source authenticity, identity, completeness or claim applicability. Even a genuine Rev B approval does not establish Rev C approval. No execution permission follows.

## Boundary and threat model

The caller selects the local root and config files. Source paths must be relative; parent traversal, absolute/drive/backslash paths, nonportable components, source symlinks and reparse points are rejected. Files must be regular, and opened identity/size/timestamps are checked. On hosts supporting directory descriptors and O_NOFOLLOW, source path components are opened without following symlinks; other hosts use static checks and final-file inspection. This is a bounded local instrument, **not a hostile-filesystem sandbox**, filesystem-wide policy, authenticated provenance service or production authorization gate. It does not defend against all concurrent adversarial filesystem manipulation, root replacement, deceptive manifest mapping, hard-link provenance, or altered caller expectations. Use in an ordinary caller-controlled collection.

## G³GT provenance and qualification

The recovered D140 Kraft Compendium names Source Return separately from DAP-It, Provenance Trace and Boundary Walk. The design is informed by the private FITB tool-formation boundary walk, Address Geometry, MQRS, Locality Provisioning, SAR/Tweezer, Two-Pillar Gating, and ABIDE. None needs to become a runtime dependency.

See TEST_STATUS.md, fixtures/FROZEN_SHA256SUMS.txt and results/. The 46 frozen synthetic cases span 14 original families. All passed on Linux. On Windows, 43 passed and three host-dependent cases were skipped; six supplemental Windows cases passed, including three junction dispositions. The four separate paired CLI observations also matched expected dispositions. Competent ordinary exact file-and-hash comparison matched in the applicable cases; no resource, human-time or superiority result follows. DOCX/PDF/native-thread adapters, source scouting, provenance graph traversal, enforcement and automatic integration remain in reserve.

Published as a bounded PROTO under GPL-3.0-only, with the original instrument and frozen fixtures unchanged. For native Windows supplemental testing from this checkout, run:

```powershell
py -3 tests/run_windows_supplemental.py
```

The original kit driver is preserved in tests/qualify_windows.py as the historical test entry point, used with the original First Cast archive. The small checkout wrapper calls its unchanged supplemental test functions; this wrapper was added for publication and has not itself been executed on Windows. The original native report is retained as JSON values in results/windows_qualification.json. See TEST_STATUS.md for precise standing.
