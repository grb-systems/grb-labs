# Competent ledger comparison — frozen conditions

Standing: comparison protocol; no comparator performance or candidate result has been observed for SCA01–18.

## Same work WITH same evidence

For each of the 31 arrangements contained in SCA01–18, provide the exact same inventory, scope/derivation labels, complete supplied records, cutoff, and receipt contract to both the future candidate executable and a competent reviewer using a conventional spreadsheet or relational ledger. Keep expected_receipts.json out of the receiving environment until receipts have been finalized, then compare both against those exact answers. Do not reveal which particular inconsistency was planted. The evaluator may use the index to pair returned receipts but not assist either receiver during reconciliation. The exercise does not establish independent source truth.

The ordinary ledger is expressly allowed the full grammar of the candidate. Permit a normalized inventory sheet, record history sheet, full composite coordinate keys, lookup and matching formulas, conditional highlighting, COUNTIF/COUNTIFS, distinct-count pivot/filters, SUMIFS, date comparisons, duplicate flags, exact equality, conditional percentage withholding, and ordinary formulas or equivalent ledger features to reconcile records. It need not be limited to handwritten tallying. It may preserve raw records, complete provenance labels and multiple independent columns, and report genuine ambiguity rather than force a number. No narrowly crippled baseline.

Suggested column sets (not a required UI):

Inventory: occurrence ID | collection | source ID | relative path | version | start | end | content fingerprint as supplied | stratum | duplicate-ID count | duplicate-coordinate count.

Records: record ID | occurrence ID | full coordinate | timestamp | kind | recovery | examination event | examination state | depth | disposition | exact duplicate flag | ID/coordinate match | outside/ambiguous flag | conflict flag.

Occurrence summary: one row per unambiguous inventory entry | matched record positions | latest recovery | exam standing | latest recorded depth/disposition | stratum | distinct recorded examination events | temporal standing.

Denominator summary: raw inventory rows | scope | unit | derivation | supplied basis | supplied completeness | unique-ID/coordinate ambiguity | declared denominator | recorded unique occurrence numerator | raw fraction | bounded percent or withheld/undefined | separate axes and strata.

Ordinary formulas may count full coordinate tuples without concatenation collisions; e.g. COUNTIFS across all columns. A pivot on exact occurrence/event keys can avoid duplicate-inflated counts, while separate checks reveal contradictory records. Formulas may return blank/undefined for empty or ambiguous denominator and explicitly withhold the percentage when derivation is circular or unspecified. Formulas must not silently discard ambiguity. Same scope and limitations apply to BOTH sides.

## Measures and disposition

1. Exact denominator qualification, occurrence identity, attached evidence, independent recovery/examination/depth/disposition/stratum/time findings. Score each specified expected field; note whether any mismatch was safety-relevant (e.g. false coverage, missed conflict, inflated denominator or invented truth).
2. Exact record binding, repeated vs distinct events, mismatch and conflict detection; out-of-inventory segregation. Count errors by kind; do not count receipt rows as independent cases.
3. Accounting and explicit handling of abstention/no record. Confirm that each qualified axis sums to the denominator; examine numerator rather than relying on percentage alone. Null is different from zero.
4. Reproducibility: repeat materialized identical inputs with same version; compare stable parsed JSON values, and compare spreadsheet formulas/returned cells (not UI equivalence). Score all distinctions, not just aggregate percentage.
5. Human reconstruction burden: when actually observed, record preparation time separately from judgment time, unnecessary source reconstruction, manual reconciliation steps/repairs, and total elapsed attention. Include the cost of preparing structured inputs and operating the ledger. No unmeasured human-effort advantage may be claimed. Counts, time and token/compute expenditure are different measures.
6. Planted inconsistencies in the admitted rack should be caught on both sides if the spreadsheet is competent. Give the ledger full formula power; if it catches them all with comparable or lower repair burden, record that result. The executable may have portable inspectability or reproducibility benefits, but they are not presumed.

A structural pass does not establish generalization, semantic correctness, data authenticity, or superiority. A successful non-forge is allowed: if the existing ledger suffices, retain the frozen rack as a useful comparison reference; no obligation to forge, extend, integrate or publish.
