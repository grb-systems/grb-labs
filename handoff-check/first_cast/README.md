# GRB First Cast 01

Two offline, portable, inspectable prototypes. Python 3.9+ standard library only.
Standing: PROTO, synthetic regression tests passed. Not a deployment, public release, qualified operational controller, or validated resource-saving result.

## Windows quick start

Extract the ZIP to an ordinary unprotected working folder. Open PowerShell in that folder. Use your already installed Python interpreter: `py -3` below, or substitute its known executable (e.g. `& 'C:\Path\python.exe'`). Nothing installs or communicates with external services.

```powershell
py -3 -m unittest -v
py -3 handoff_check.py examples/invoice.json
py -3 handoff_check.py examples/wrong_record.json
py -3 preservation_check.py examples/before.json examples/after.jsonl --neighborhood 1 --output comparison.json
```

All commands read input only; explicit --output creates a new file and refuses an existing name. Without --output the JSON report is printed. Use a new output name for each run. No operation is performed on business systems.

## Handoff Check

Use the example files as input templates. A human supplies a structured operation (operation_id, requested_effect, target) and evidence rows, each with a source_handle, operation_id, target, and kind:
- attempt: indicates a recorded attempt, not an effect.
- worker_report: report is not confirmation.
- effect_confirmed / effect_not_observed: additionally requires exact matching requested effect in the effect field and authoritative=true **as supplied by the caller**. It is not an independent authentication of the evidence.
- Any mismatched/unknown/unqualified evidence stays separate.

The tool distinguishes supported effect, an unverified effect, negative evidence, conflicting evidence and effects on a different target. It never promotes a supplied authorization to executable permission. It preserves the operation and return handles; the receiving human requalifies temporal relevance, evidence and authorization independently. A structured evidence row is an assertion, not a trusted receipt. This prototype does not read natural-language logs, prove source identity, settle conflicting times, or send anything. Use it to compare a proposed handoff against explicit evidence, not as a substitute for verification.

Expected synthetic results: invoice = unverified with an attempt; wrong record = requested effect not observed, confirmed other-target effect B, no correction authorized by tool.

## Preservation Check

Compare two independently retained source captures. Supply UTF-8 JSON envelope { "capture_id": "...", "records": [...] }, JSON list, or JSONL (one record per line). Every record must have a unique stable string `id` and text string `body`. Additional fields (role, source, timestamp, provenance, attachment reference, content_omitted flag, native IDs, parent ID etc.) are retained and compared as metadata, not interpreted. Envelope metadata remains available. Empty body "" is distinguished from missing body.

This is a **normalized JSON/JSONL input boundary**, not a direct importer for historical TXT captures or a native ChatGPT export parser. Example conversion: take a prior record with native conversation ID C, message ID M, exact visible text T, source timestamp and omission flag; serialize as:
```json
{"id":"C/M","body":"T","conversation_id":"C","message_id":"M","created_at":"2026-12-01T00:00:00Z","content_omitted":false}
```
Do not fill unavailable text from memory. Capture those metadata fields and omit body if text is missing. Preserve original captures separately; if exporting exact text into normalized records, preserve newline and Unicode spelling (no trimming). Stable ID must designate the same occurrence across captures, not a position, summary, or content hash.

Exact UTF-8 SHA256 compares bodies. Canonical JSON SHA256 compares remaining record fields. The report separately identifies new captures, not captured later (not proof of deletion), body changes, metadata changes, record-order changes, equal bodies/metadata, and indeterminate IDs (duplicates or missing bodies). Missing/invalid IDs are flagged by position. No record is silently deduplicated. The context package includes each affected occurrence and nearby source records on both sides, in original order; --neighborhood 0 selects only affected records, default 1 selects immediate neighbors. This local package assists later human interpretation, not establishes relational equivalence. No source content is modified.

The report includes input file byte sizes and hashes, counts, canonical record/package byte sizes, and observed local process wall and CPU time. No token, monetary, energy, platform allowance, completeness, source independence, or human-intervention savings are inferred. Matching hashes only establish matching supplied bytes; omissions/branch scope may remain; absent records need not be deleted. Temporal Refraction remains an independent warrant for revisiting unchanged material. A tiny fixture is not a corpus-wide qualification. Preserve source neighborhoods sufficient for interpretation.

## Test and maintenance record

Six tests: invoice attempt, wrong-target effect, conflicting evidence, changed/added/absent/metadata delta and context selection, duplicate/missing records, and overwrite refusal for both tools. Run the same regression tests after any change. Future extensions should add independently defined expected outcomes before changing code; keep original fixtures and provenance. Test exact format adapters separately before using real captures. No new runtime, job, connector permission or service required.

## Boundaries

This was written and tested on the Dot cloud computer with synthetic fixtures. Windows commands are supplied, but not executed on the Tower. No Tower access, publication, MCP changes or real capture comparison performed. Preserve reserves and human focus; ordinary direct resolution remains legitimate.
