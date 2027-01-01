# Contract — candidate receipt v1.0

## Scope

Given one supplied inventory of exact occurrences and a finite array of caller-supplied recovery and examination records, reconcile membership, binding, recovery, examination, depth, disposition, evaluation stratum and temporal standing. This is an examination of supplied records, not source discovery or semantic evaluation. No compulsory next action. All fixtures use constructed harmless ticket/file/message examples; no external person's notes were copied.

## Input grammar

The object in each cases.json arrangement is the full input, including schema_version "1.0", audit_id, as_of (caller-supplied UTC cutoff), inventory and records. The fixture wrapper is not part of the input. JSON values and arrays are preserved. The candidate should report or reject malformed inputs distinctly from a legitimate unresolved audit. No malformed-input fixtures are added here; robustness beyond the frozen arrangements remains unqualified.

Inventory fields:
- inventory_id, unit = "exact_occurrence", scope (plain supplied description), derivation_as_supplied = independently_supplied | examination_derived | unspecified, derivation_basis_as_supplied (text or null), completeness_as_supplied (text label).
- items: ordered rows with occurrence_id, coordinate, stratum = flagged | pass_side | abstained | unspecified, content_sha256_as_supplied (nullable). Coordinates comprise collection, source_id, relative_path, version_label, start_line, end_line (positive inclusive). Match the whole coordinate, not filename, label, content hash or line range alone. Content hash is not a substitute for occurrence identity. No path resolution or authentication; strings are supplied labels.

Records: ordered rows with unique asserted record_id, occurrence_id, coordinate, observed_at (UTC instant at or before cutoff in this rack), kind.
- recovery: recovery = recovered | unavailable | not_attempted | unresolved.
- examination: event_id (unique within occurrence, not globally), examination = recorded | explicitly_skipped, depth = full | excerpt | skim | unspecified | not_applicable, disposition = agreement | discrepancy | abstained | unspecified | not_applicable. An explicitly skipped event must specify not_applicable for depth and disposition.
- All timestamps, statuses, depth, content and evaluation strata are supplied, not verified. Examination may be recorded without a separate recovery record. Examination disposition (agreement/discrepancy/abstention) does not establish truth or verification, and is separate from the inventory's supplied flag/pass-side classification. A later reader may disagree with a flag; changing the stratum from the disposition is out of scope.

## Exact receipt grammar and rules

Return an object with fields illustrated exhaustively in expected_receipts.json: schema_version, tool = grb-source-coverage-audit-first-cast, audit_id, as_of, input_as_supplied (exact parsed input), denominator_qualification, record_bindings, occurrence_findings, summary, issues, qualification.

### Denominator Qualification

Retain the inventory ID, unit, scope, derivation, basis, supplied completeness, raw row count, denominator, basis standing and ambiguity IDs. Denominator is the number of distinct specified inventory rows only when the entire inventory has unique IDs AND coordinates, including distinct occurrence IDs having identical content. Repeated IDs or coordinates make the denominator ambiguous, not an authorization to deduplicate. In the frozen ambiguity specimen, issue duplicate_inventory_coordinate:A,B then denominator_ambiguous, mark the implicated IDs in their input order, report denominator null, no occurrence aggregation rows, null counts/fraction/percentage, and resolve no implicated record as valid coverage. Preserve raw inputs intact. Ambiguity beyond this specific fixture remains untested.

Independent supply is only a caller-declared derivation, not authenticated independence. Basis standing is independent_as_supplied_not_authenticated, circular_as_supplied, derivation_unspecified, empty_inventory or ambiguous_inventory. No independent completeness certification; no promotion of a bounded projection to the source universe.
 
### Binding

Input record position is zero-based. One binding entry per supplied record, in supplied order. A record with matching unique declared occurrence ID and complete exact coordinate is matched. If an ID is present but its coordinate is wrong, coordinate_mismatch; a record outside the inventory (neither ID nor coordinate in inventory), outside_inventory; a record attached to an ambiguous inventory coordinate, ambiguous_inventory_binding. A repeated byte-equivalent JSON record with the same record_id (exact parsed value) is duplicate_exact after its first occurrence. It remains in input_as_supplied but is not counted again. Repeated IDs with different data are not an exact duplicate and must not be silently reconciled; no additional such fixture is authorized. Preserve conflicts and never guess a substitute.

Issues use **the exact strings** in expected_receipts.json; record-position issues use zero-based position. Examination conflict issue identifies occurrence/event. In the rack the issue array order is supplied by the expected receipts (where multiple inventory issues exist, ambiguity detail before denominator_ambiguous). Outside, mismatched, ambiguous and duplicate records are never counted as successful binding. 
   
### Occurrence findings and temporal standing

For qualified unambiguous inventory, return one row per item, in inventory order. Include all matched record positions (ascending, excluding duplicate_exact) and count distinct qualifying examination events within the occurrence. The full record history is retained in input_as_supplied, not discarded by summary selection.
 
- Current recovery as recorded: latest matched recovery by supplied UTC instant at or before as_of; unresolved if no record. If same-time contradictory recovery is encountered, do not infer a winner; this condition is not part of the frozen rack.
- Examination standing: recorded when at least one distinct undisputed recorded event exists and no conflicting event exists for that occurrence in the supplied scope; explicitly_skipped when the supplied relevant records express skip only; no_record when no matching examination record; contested if incompatible records describe the same examination event. In the conflict fixture, retain both positions with matched binding (binding is not agreement), depth/disposition contested and zero undisputed recorded events for that conflicting event. An earlier exam and a subsequent different event are not inherently contradictory. The rack does not exhaust multievent conflict combinations; avoid a positive unqualified coverage result for a contested occurrence.
- Distinct recorded examination events: count occurrence + event pairs with consistent recorded standing, not number of rows or checks over different records. For examination depth and disposition, use the latest undisputed recorded event (by timestamp); earlier depths/dispositions remain explicitly preserved in the input history. No upgrade by accumulating several excerpt reads. For skip/no-record use not_applicable; contested uses contested. Multiple independent examinations may differ in disposition without implying contradiction about the same event. Unassessed tie cases remain outside the rack.
- Stratum: carry exactly the declared inventory item stratum, never derive from outcome. Count flagged/pass-side/other stratum denominators independently.
- Temporal standing: unresolved if no matched record; contested_as_recorded for examination conflict; historical_examination_with_current_non_recovery_as_recorded if an undisputed recorded examination precedes latest unavailable recovery; otherwise as_of_recorded for a represented occurrence relation. These labels report only the supplied history; they do not certify continuing access, current applicability or historical authenticity.

### Summary

Independent counts for each axis including recovery, examination, depth, disposition, stratum, temporal_standing. Within each axis, counts sum to the unambiguous denominator (omit zero-value categories). Do NOT sum across axes. Per-stratum declared/recorded/contested counts. Distinct recorded occurrences count only examination_standing=recorded. Contested is not counted as recorded and is reported separately; zero recorded coverage is not proof that nobody examined anything. Distinct recorded events is a separate total (not an occurrence denominator). No invented records for unknowns, no inference from no record to non-use.

recorded_fraction contains numerator (distinct recorded occurrences) and denominator only for nonempty unambiguous inventory. For independently supplied, nonempty and unambiguous declared inventory only, bounded_coverage_percent is a decimal string with two places, rounded half-up (e.g. "16.67"). It measures supplied recorded examinations at any depth, not full examination or verified results. It is not a qualified independent population estimate. For an examination-derived inventory retain raw fraction as bookkeeping but withhold percent; percent_standing=withheld_circular_denominator. For unspecified derivation withhold percent likewise. Empty inventory: fraction and percent null, count 0, empty axis counts/strata, issue empty_inventory. Ambiguous inventory: denominator, counts, fraction and percent null and qualified occurrence findings withheld. Do not substitute a misleading 100%.

### Qualification and non-responsibilities

All receipts retain the exact negative contours provided in expected_receipts.json. No source search, semantic judgment, independent record authentication, determination of examination competence, proof of absence, inventory completeness certification, automatic further examination or follow-up, authorization or external actuation. Reporting a full examination is not proof it occurred or was competent; reported agreement is not verification. Reported present non-recovery does not erase historical examination. Available unexamined material does not automatically recruit review.

This is a bounded read-only candidate, not a mandatory pipeline, audit authority, enforcement gate, completeness guarantee, statistical estimate, or autonomous search tool.

## Scope of qualification

Eighteen named synthetic controls only. Paired arrangements isolate one relevant variable. Parsed JSON full receipt equality is planned, not yet executed. Unspecified hostile input, race, limitless histories, cross-collection discovery, native-document adapters, time measurement and production use are unqualified. No seventh cast or new tests are authorized by this freeze.
