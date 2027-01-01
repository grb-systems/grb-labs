# GRB Portable Scope Review — First Cast v0.1 PROTO

Published PROTO pre-release; bounded synthetic research instrument, not a production runtime.

**QUALIFIED CARRY ≠ PRESENT WARRANT. SCOPE COMPATIBILITY ≠ AUTHORIZATION. RECRUITMENT NECESSITY ≠ PERMISSION. REVIEW ≠ ENFORCEMENT.**

A bounded standalone Python instrument examines one explicitly supplied operation and its present relation to a declared undertaking, a supplied warrant and separate qualification record, and a supplied necessity record. It emits distinct review findings plus supporting record coordinates and limits. It does not act, authorize, authenticate, enforce, access the destination, judge actual necessity, resolve the historical carry, or recruit a later operation. No dependency on other GRB executables, runtime, network or external packages. Python 3.10+ expected; tested platform/version recorded in results.

## Run

From the **inner portable-scope-review** folder:

    python portable_scope_review.py review --input fixtures/example_review.json

On Windows PowerShell:

    py -3 portable_scope_review.py review --input fixtures\example_review.json
    py -3 tests\run_frozen_cases.py --output results\windows_run.json
    py -3 tests\run_supplemental.py --output results\windows_supplemental.json

If you opened PowerShell in the outer extracted package folder, first run `cd .\portable-scope-review`. Use a fresh report filename if one exists. Reports default to the exact requested path; no overwrites. The review command can use `--output <new receipt.json>` or stdout. Exit 0 indicates a returned review, NOT an approval; exit 2 indicates no review returned. Findings include incompatible, unresolved, absent, conflict, etc. All are legitimate review results; the case runner compares each against independently frozen expectations.

## What the receipt can report

- Scope: exact declared subject match; no match within explicitly complete declaration; unresolved.
- Present warrant: absent, supplied unexamined, mismatched, expired, not yet effective, revoked, separately supported prohibition, matching separate qualification as supplied, conflicting, unresolved.
- Necessity: needed as supplied, unnecessary as supplied, unresolved.

The positive synthetic case uses W1 and separate Q1 bound to the **whole exact record** with supplied basis references and a distinctly named examiner. Matching record contents, distinct names and references do not authenticate identity, actual independence, qualification, authority or permission. No implicit external lookup. Time is the caller's as_of. The interval is inclusive start, exclusive end. Subject condition keys intentionally narrow: revision, destination, state.

A qualified positive on warrant can coexist with incompatible scope (PS06), or compatible scope with unnecessary recruitment (PS05). Matching qualified permission AND prohibition gives conflicting records (PS21); no favorable collapse. Unknown review subject is unresolved across all dimensions. No invocation yields no receipt (PS35, harness control). Actual execution capability and Fire-Time enforcement are outside the instrument's responsibilities.

## Qualification standing

Frozen rack: 35 observations, **34 explicit CLI reviews + 1 no-invocation harness observation**. 35/35 passed initial Linux execution and extracted-ZIP rerun; 8/8 additive supplemental CLI/boundary checks passed in both runs. Native Windows 11: 35/35 frozen observations and 8/8 supplemental; identical review receipts matched retained Linux results. Full reports record platform, Python, executable and frozen fixture fingerprints, receipts, and differences. The original cases/expectations and public frozen files are byte-preserved under FROZEN_SHA256SUMS.txt. PUBLIC_SPEC.md is a public excerpt of the separately retained private pre-cast design. SHA256SUMS.txt covers the cast artifact. No implementation claimed for PG Workbench B; it stays withheld.

Previously observed DAP/Handoff arrangement, same fixed carry, and prior reports preserved. New review anchor fixtures particularize the earlier narrative. Baseline comparison is descriptive, not independent measured efficiency or performance. The manual crosswalk is same-reviewer inspection, not human trial. Manual worksheet remains open for independent examination.

No production, real-source, authority or gate qualification, no new doctrine or automatic recruitment. GPL-3.0-only.
