# Provenance Trace — First Cast v0.1

**Standing:** DEV / PROTO, third GRB Labs instrument. Linux and native Windows 11 synthetic qualification performed; real-source and production qualification remain outstanding. Python standard library only. No new runtime or automatic composition.

**SOURCE RECOVERED ≠ RELATION ESTABLISHED.**
**DELTA DETECTED ≠ TRANSFORMATION TRACED.**
**TRANSFORMATION REPRODUCED ≠ HISTORICAL OPERATION ESTABLISHED ≠ HISTORICAL ATTRIBUTION ESTABLISHED.**
**TRACEABILITY ≠ FIDELITY.**

Provenance Trace consumes exactly one supplied Source Return receipt, one supplied addressed derivative and one optional declared transformation, with separately supplied expected endpoint coordinates and span fingerprints. It attempts to bind the supplied endpoints and reproduce a narrow declared operation. It never queries, authenticates, searches, or follows a record handle. It never decides semantic fidelity or transfers authority.

## Quick start

Extract into an ordinary folder, open PowerShell in the `provenance-trace` directory, and use existing Python:

```powershell
py -3 provenance_trace.py --packet fixtures/example_packet.json --pins fixtures/example_pins.json
py -3 tests/run_frozen_cases.py
```

Linux/macOS: use `python3`. The CLI emits JSON only; exit 0 means exact replay at bound supplied endpoints, exit 2 means no such successful replay (including invalid input). Exit 0 is not historical or evidentiary verification. No writes by the instrument. To preserve a new test receipt: `py -3 tests/run_frozen_cases.py --output results/new_run.json` (the runner refuses an existing output name).

## From the Boundary Walk

Published D177 Preservation Check compares stable IDs, exact UTF-8 bodies, canonical metadata, ordering, absence and surrounding records. In its actual fixture, m2 changes from “Attempt recorded” to “Attempt recorded; delivery unverified”; m4's body remains the same while its role changes. It does not establish how a change came about. Source Return recovers addressed bytes or records non-recovery. Neither establishes provenance from a positive match. Provenance Trace adds a bound, separately inspectable declared-replay test without replacing either tool. [Preservation Check occurrence](https://github.com/grb-systems/grb-labs/blob/handoff-check-v0.1.0-proto/handoff-check/workbench/results/standalone_preservation.json) · [Source Return](https://github.com/grb-systems/grb-labs/releases/tag/source-return-v0.1.0-proto).

## Two independent inputs

- **pins**: schema version 1.0; source and derivative each contain `coordinate` and `expected_span_sha256`. These should be independently retained before examining the supplied packet. The program requires separate explicit pins but cannot authenticate their independence, collection identity or origin.
- **packet**: schema version 1.0; `source_receipt` is a Source Return 1.0 receipt (or null); `derivative` holds `coordinate`, exact supplied `text`, and `observed_sha256` (or null); `transformation` is null or contains the source and derivative binding objects, `record_handle` (null or a nonempty string), and `operation` (null or a supported object). See actual complete example JSON files.
- Coordinate fields: exact `source_id`, exact `relative_path` label, declared `version` (string or null), inclusive positive `start_line`, `end_line`. These are supplied coordinates, not authenticated global occurrence identifiers. The tool does not open the paths or verify a historical document/version identity. LF line delimiters are retained; CRLF and Unicode spelling are preserved; no normalization.

Source receipt status alone is not enough: the indicated span text, byte count, internal coordinate and supplied span hash must agree. Separate source/derivative expected coordinates and span hashes must then match. Whole-source verification is not repeated; only the supplied span bytes are available. A failed source receipt is not reconstructed. A wrong coordinate fails even for identical bytes. Binding claims do not authenticate the caller's source, expectation, address, receipt or record handle.

## Narrow deterministic operations

- `{"kind":"copy"}` exact source span bytes.
- `{"kind":"literal_replace","start_byte":10,"end_byte_exclusive":27,"old_text":"did not establish","new_text":"established"}` exactly one contiguous edit using zero-based, half-open UTF-8 byte offsets relative to the supplied source span. Verify old bytes and character boundaries before replay; zero-width insertion is allowed. There is no regex, shell, generated rewrite, normalization, network, arbitrary code or automatic correction.
- `{"kind":"external","description":"human redaction"}` records an unsupported operation without attempting replay. Other kind-only objects are unsupported. Null operation means declared only or documented-as-supplied but not reproduced, depending on the record handle. A record handle is never dereferenced or independently verified.

The derivative of “The trial did not establish approval.” can exactly reproduce as “The trial established approval.” The explicit edit is reproducible, even though a human reviewer can identify the reversal. Same endpoints with no record leave linkage unresolved. Matching text copied under a different context or role does not preserve semantic or authority standing.

## Separate receipt dispositions

- Endpoint statuses: bound (to supplied pins only), coordinate mismatch, fingerprint mismatch, unresolved, receipt inconsistent, not examined. Both endpoints retain separate readings.
- Transformation record: none supplied, declaration only, record handle supplied unresolved. Link binding: bound, mismatch, not examined. Reproduction: reproduced, contradicted, unsupported, declared only, documented not reproduced, unresolved, invalid, not attempted.
- Historical linkage, historical operation, historical attribution: not established. Meaning, standing and semantic fidelity: not evaluated. Authority granted: false. Record-handle resolution: not attempted. These small negative contours are part of the contract and are tested after successful as well as unsuccessful replays.

Read only explicitly supplied bounded JSON files (packet 1 MiB, pins 64 KiB); source/derivative/replay text each at most 64 KiB UTF-8. Reject duplicate input keys, nonfinite JSON numbers, malformed schemas, inconsistent receipts and invalid edits. Read-only ordinary local use, not an adversarial filesystem sandbox, trusted provenance registry, source authentication, semantic analyzer, actual history reconstruction, or production authorization system.

## Qualification and reproduction of comparison

The pre-implementation frozen rack contains 30 cases; the two decisive paired contrasts are PT01/PT02 (identical endpoints, transformation record present/absent) and PT03/PT04 (identical bytes, different source coordinate relative to separately supplied pin). Retain results, frozen hashes and explicit negative contours. The actual synthetic Source Return receipts were generated via its published First Cast CLI before forging this tool. The fixture preparation script is historical build tooling, not a runtime requirement. Do not regenerate frozen fixtures for a test run.

Separately, the original D177 Preservation Check specimen and four paired cases were re-executed with both existing published instruments unchanged. The two baselines characterized the changed/equal body and resolved source; the proposed tool additionally differentiated replay vs unresolved, and coordinate binding vs equal-byte wrong coordinate. To repeat the composition from a checkout with both published instruments:

```powershell
py -3 tests/examine_composition.py --source-return "path/to/grb-labs/source-return/source_return.py" --handoff-root "path/to/grb-labs/handoff-check" --output results/new_composition.json
```

No demonstrated performance or Human Focus Reserve advantage; no historical, semantic or operational validation. DAP-It, multi-edge discovery, cryptographic origin authentication, semantic assessment, external evidence verification, native-thread/DOCX/PDF adapters, production gates and automatic pipeline remain in reserve.

Published as a bounded PROTO under GPL-3.0-only; private FITB records are not distributed. The original executable and frozen inputs/expectations are byte-preserved. Windows 11 AMD64 / Python 3.14.8: 30 passed, 0 failed, 0 skips; see results/windows_run.json and TEST_STATUS.md.
