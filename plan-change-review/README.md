# Plan Change Review — First Cast v0.1 PROTO
Published PROTO pre-release. GPL-3.0-only. Python 3.10+ standard library. Offline, non-actuating, no dependencies on other GRB instruments.

**CAPACITY PRESERVED ≠ REQUIREMENTS PRESERVED.** Compare two supplied exact plan snapshots against the same explicitly supplied requirements. Localize changed record subjects and distinguish preserved, regressed, corrected and unresolved requirements. Report change reasons and approvals separately from objections. Do not certify improvement, authenticate evidence, optimize, allocate, implement a change or recommend adoption. A report is not permission. An uninvoked instrument makes no report.

## Run
Extract ZIP into ordinary directory. From the outer folder, enter:
```powershell
cd .\plan-change-review
py -3 tests\run_frozen_cases.py --output results\windows_run.json
```
Return `results\windows_run.json`. On Linux:
```sh
python3 tests/run_frozen_cases.py --output results/new_run.json
python3 plan_change_review.py review --input example_input.json
```
Output defaults to stdout; optional --output creates a new file, never overwrites. Exit 0 means review returned, not approval. Exit 2 means no review returned.

## Scope
Static one-unit allocation snapshots (fictional tables, persons and features), not a general scheduling/reconfiguration engine. Explicit declared coverage; independently addressed capacity requirements, group togetherness, and a required feature. No discovery of actual requirements, omissions, semantic suitability or completeness. Duplicate or missing identity can remain unresolved; added/absent refers to supplied snapshots, not actual occurrence/deletion. Exact occurrence binding does not authenticate identity or continuity. Positive standing is only as supplied. Separate qualification requires structurally supplied record and separately named reviewer; no proof of actual independence. Objections are retained, not automatically correct or dismissed by approval. No combined verdict, automatic recruitment, action, enforcement, monitoring or cause determination. Supplied snapshot record is echoed.

## Examination
See frozen/CONTRACT.md and results/. 17 frozen observations, including 16 explicit reviews and one no-invocation control. First Linux execution 17/17. Seven additive interface checks passed. Ordinary same-author unblinded SQLite ledger matched all 16 explicit cases on comparison binding, annotation change, changes including support/objections, requirement findings and unmatched records. No demonstrated superiority or human savings. The ledger may be sufficient. Native Windows 11 build 26300 / Python 3.14.8: 17/17, all six fingerprints and complete result entries match Linux exactly. Real-source, production, temporal plan standing and larger problem qualification not yet completed. All ten earlier GRB Labs releases untouched. Extracted ZIP and public Linux reruns 17/17.
