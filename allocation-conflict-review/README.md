# Allocation Conflict Review First Cast v0.1 PROTO

**Plain-language question:** Can these claims on the same resource stand together? If two ten-person groups are assigned to one ten-seat table, the answer is no even if each group was individually eligible. And if a table fits the group but lacks a supplied required feature, a capacity finding alone does not settle suitability. A correct original plan need not change.

This offline supplied-record tool examines **one resource occurrence and one identified claim over one interval**, against its supplied capacity and inventory of overlapping allocations, reservations and protected reserve. Select `review_existing` for an exact already recorded claim, or `proposed_new` for a genuinely new claim. It retains the plan identity, raw records, separate capacity, inventory coverage, required feature and release standings. It does not verify actual capacity, feature truth, completeness, permissions, settlement or the full multi-resource plan. Duplicate IDs and incomplete coverage remain contested/unresolved, not magically available. A release-required occupation after its scheduled interval is unresolved in the absence of applicable qualified release. Protected reserve is counted, and the checker never decides to spend it. Intervals are half-open [start,end), quantities integer units.

## Run
Python 3.10+, standard library. From the **allocation-conflict-review** directory:
```powershell
py -3 tests\run_frozen_cases.py --output results\windows_run.json
```
Linux:
```sh
python3 tests/run_frozen_cases.py --output results/linux_run.json
python3 allocation_conflict_review.py review --input example_input.json
python3 allocation_conflict_review.py review --input example_valid_plan.json
```
CLI to stdout or --output with a new file only. Max 2 MiB, 1000 claims/releases. No overwrite, no automatic allocation, cancellation, correction, scheduling, monitoring or priority determination.

## Qualification
35 frozen observations (34 explicit reviews and one no-invocation control), Linux first cast 35/35. Five separate interface smoke checks. Same-author unblinded ordinary SQLite ledger comparator matches measured fields across 34 explicit cases; no measured human savings or superiority demonstrated. Native Windows 11 build 26300 / Python 3.14.8: 35/35, all six fingerprints and complete result entries exactly match Linux. Real-source, large/hard cases, production policy, concurrency and enforcement qualification outstanding. Source plan version comparison is separate; even a favorable supplied capacity finding does not establish permission to change or use the plan. Nine earlier instruments unchanged. See [TEST_STATUS.md](TEST_STATUS.md), frozen contract and result files. Private source-coordinate material is not distributed.
