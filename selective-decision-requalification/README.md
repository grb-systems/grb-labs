# Selective Decision Requalification — First Cast v0.1 PROTO

Published PROTO pre-release, bounded synthetic research instrument. A standalone read-only JSON review of one explicitly supplied correction, a bounded occurrence chain, and an explicit supplied inventory of decision dependencies. It is not a memory store, runtime, graph discovery, event monitor, authorization checker or remediation engine.

**REVISION LABEL ≠ CONTENT IDENTITY ≠ OCCURRENCE IDENTITY ≠ PRESENT RELATIONAL STANDING.**

## Run
From the **inner selective-decision-requalification folder**, Python 3.10+ standard library:

    python selective_decision_requalification.py review --input fixtures/example_review.json

Windows PowerShell (if in outer extraction folder first `cd .\selective-decision-requalification`):

    py -3 selective_decision_requalification.py review --input fixtures\example_review.json
    py -3 tests\run_frozen_cases.py --output results\windows_run.json
    py -3 tests\run_supplemental.py --output results\windows_supplemental.json

The review returns JSON to stdout by default. Optional --output takes a new receipt path, never overwrites. Exit 0 means review returned; not approval. Exit 2 means no receipt returned. No dependency on previous tools or external packages.

## What the receipt examines
A declared linear occurrence chain has exact unique occurrence IDs and source coordinates, revision labels and supplied content SHA-256 values, with explicit predecessor bindings. A returning revision label or matching supplied fingerprint is not the historical occurrence becoming current again. Materiality is independently **supplied**, never inferred from text similarity, hash change or equal hash. Source and basis references are not opened or authenticated.

Within the supplied decision inventory, match the correction's immediate prior occurrence, relation, decision and undertaking exactly against supported dependency records. Distinguish supported use, supported non-use, unknown/unresolved, and conflicts. Report affected, unaffected relative to this specific correction, and unresolved separately; no discovery of missing dependencies, assumption that every decision was inventoried, or automatic reopening. Preserve supplied records and conflicts. Consequential history is a distinct supplied finding; a prior error does not authorize remediation. Portable Scope Review remains an independent instrument.

In the five-locality example SDR24, affected D1, unaffected D2/D5, unresolved D3/D4. D5 is excluded by the explicitly complete correction scope. D2 has supplied supported non-use. D3 lacks established use/non-use; D4 contains conflicting claims.

## Qualification
28 explicit CLI reviews and one deliberate no-invocation harness observation, 29/29 initial Linux results and extracted-ZIP rerun. 12/12 supplemental CLI/boundary checks in both runs. Native Windows 11: 29/29 frozen and 12/12 supplemental, zero failures or skips; executable and fixture fingerprints and all 28 actual receipts match Linux. The original cases and expectations are byte-preserved. PUBLIC_SPEC.md is a public excerpt from the separately retained pre-cast design. Detailed receipts and fingerprints accompany results. Existing ASAR Decision02: original 17 tests and original nine-case comparison rerun in prior Boundary Walk; three subsequent characterization probes show specific occurrence/dependency representation limitations. Those prior results are not the new instrument's qualification. No original ASAR code modified or recruited at runtime.

Manual checklist may suffice. Same-reviewer crosswalk is descriptive, not a blinded human or performance comparison. No actual time, resource, human focus reserve savings or production standing established. No automatic reopening, remediation, authorization, monitoring, infrastructure change or live effect. GPL-3.0-only.
