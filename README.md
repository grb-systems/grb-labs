# GRB Labs

Runnable, bounded research specimens from Geometric Resource Bridging (G³GT). This repository is an experimental Workbench, not a production runtime or a claim of architecture-wide validation.

## First specimen — Handoff Check PROTO v0.1

[Handoff Check](handoff-check/README.md) is an offline Python reference tool for differentiating an attempted operation, effects supported by supplied assertions, wrong-target effects, contradictory evidence and the authorization label carried in a handoff. It never grants permission or contacts external services.

[Qualification record](handoff-check/TEST_STATUS.md) · [Workbench](handoff-check/workbench/WORKBENCH.md) · [Provenance](handoff-check/PROVENANCE.md)

### Quick start

Python 3.9+ (standard library only). Download or clone the repository, then from its root:

```powershell
py -3 handoff-check/first_cast/handoff_check.py handoff-check/first_cast/examples/invoice.json
py -3 handoff-check/workbench/run_structured_cases.py
```

On Linux/macOS use `python3`.

The original first cast and its fixtures are preserved byte-for-byte, including the separate Preservation Check. The additive trials are clearly differentiated. A synthetic pass does not establish semantic equivalence, source authenticity, authority, or demonstrated resource savings.

## Second specimen — Source Return PROTO v0.1

[Source Return](source-return/README.md) is an offline Python instrument that attempts to recover one exact addressed UTF-8 occurrence and reports what resolved, what matched, or why recovery failed. It does not authenticate origin, establish evidentiary sufficiency, or grant authority.

[Qualification record](source-return/TEST_STATUS.md) · [Windows result](source-return/results/windows_qualification.json) · [Composition results](source-return/results/handoff_composition_final.json)

Linux: 46/46 frozen cases passed. Windows 11: 43 passed, three host-dependent skips, zero failures; six supplemental Windows cases passed. The four separate paired observations with unchanged Handoff Check returned expected results. RC09 shows why the two tools remain distinct: a positive supplied assertion can coexist with a source coordinate that did not resolve.

From the repository root:

```powershell
py -3 source-return/source_return.py --root source-return/fixtures/sources --manifest source-return/fixtures/example_manifest.json --request source-return/fixtures/example_request.json
py -3 source-return/tests/run_frozen_cases.py
```

These are synthetic local trials, not production, Tower, authentication, or semantic qualification. No automated recruitment or integration is implied.

## Third specimen — Provenance Trace PROTO v0.1

[Provenance Trace](provenance-trace/README.md) binds a supplied Source Return span and an addressed derivative against separately supplied coordinate and span pins, then attempts one declared, bounded literal operation. It keeps endpoint binding, replay, history, semantic meaning and authority distinct.

[Qualification record](provenance-trace/TEST_STATUS.md) · [Native Windows result](provenance-trace/results/windows_run.json) · [Paired observations](provenance-trace/results/paired_composition.json)

Linux and native Windows 11: 30/30 frozen cases passed on each; four separate paired observations with unchanged Preservation Check and Source Return also matched expected outcomes. An exactly reproduced negation reversal can still be semantically unfaithful; identical bytes at a wrong occurrence fail coordinate binding. Neither replay nor a supplied record handle establishes historical attribution or authority.

From the repository root:

```powershell
py -3 provenance-trace/provenance_trace.py --packet provenance-trace/fixtures/example_packet.json --pins provenance-trace/fixtures/example_pins.json
py -3 provenance-trace/tests/run_frozen_cases.py
```

These are bounded synthetic local tests, not a historical provenance registry or a semantic verifier. No automatic integration or production qualification.

## Fourth specimen — DAP-It PROTO v0.1

[DAP-It](dap-it/README.md) is a qualified carry constructor for explicitly selected, already articulated material. It preserves supplied relation-local standing, warrant, constraints, open joints and return coordinates in either an inline or reference-only carrier. It does not automatically recruit any other tool, determine sufficient qualification or create obligations to continue.

[Qualification record](dap-it/TEST_STATUS.md) · [Native Windows result](dap-it/results/windows_run.json) · [Example carry](dap-it/results/example_carry.json) · [Pre-cast specification](dap-it/PRE_CAST_SPEC.md)

Linux and native Windows 11: 35/35 frozen observations matched on each, including 33 explicit Cast cases (18 new artifacts, 15 expected refusals), one bare usage case and one no-invocation control. The latter is a harness observation, not execution by the tool. The global-only relocation, unresolved/missing, reference/inline and unfinished-articulation contrasts remained differentiated.

From the repository root using Python:

```powershell
py -3 dap-it/dap_it.py cast --inventory dap-it/fixtures/example_inventory.json --request dap-it/fixtures/example_request.json --output my_carry.json
py -3 dap-it/tests/run_frozen_cases.py
```

A same-selection ordinary text comparator is supplied for future Workbench examination, not evidence of superior human uptake, stopping behavior or resource savings. No automatic pipeline or production qualification.

## Fifth specimen — Portable Scope Review PROTO v0.1

[Portable Scope Review](portable-scope-review/README.md) examines one explicitly named operation within the declared present undertaking, a supplied current warrant and separate qualification record, and a supplied necessity record. It preserves three distinct findings, not an approval verdict. It neither authenticates authority nor recruits or enforces an operation.

[Qualification record](portable-scope-review/TEST_STATUS.md) · [Native Windows result](portable-scope-review/results/windows_run.json) · [Supplemental Windows result](portable-scope-review/results/windows_supplemental.json) · [Public specification](portable-scope-review/PUBLIC_SPEC.md)

Linux and native Windows 11: 35/35 frozen observations (34 explicit reviews, one no-invocation harness control) and 8/8 supplemental checks passed on each. PS05 preserves scope and warrant standing while recruitment is unnecessary; PS06 preserves warrant standing while scope is incompatible; PS21 retains conflicting separately qualified permission and prohibition. The qualification records and their evidence basis are supplied synthetic records, not independently authenticated authority.

From the repository root:

```powershell
py -3 portable-scope-review/portable_scope_review.py review --input portable-scope-review/fixtures/example_review.json
py -3 portable-scope-review/tests/run_frozen_cases.py --output psr_frozen_run.json
py -3 portable-scope-review/tests/run_supplemental.py --output psr_supplemental_run.json
```

No live gate, automatic execution, real-source qualification or measured human savings. PG Workbench B remains unrecruited.

## Sixth specimen — Selective Decision Requalification PROTO v0.1

[Selective Decision Requalification](selective-decision-requalification/README.md) examines one explicitly supplied correction against an ordered occurrence chain and an explicit decision-local dependency inventory. It distinguishes revision labels, supplied content fingerprints, distinct occurrence identities, materiality, scope, dependence and consequential history. It reports affected, unaffected relative to the correction, and unresolved decisions without automatically reopening work.

[Qualification record](selective-decision-requalification/TEST_STATUS.md) · [Native Windows result](selective-decision-requalification/results/windows_run.json) · [Supplemental result](selective-decision-requalification/results/windows_supplemental.json) · [Public specification](selective-decision-requalification/PUBLIC_SPEC.md)

Linux and native Windows 11: 29/29 frozen observations (28 explicit reviews, one no-invocation harness control), 12/12 supplemental checks. Same-revision supersession and label reuse do not revive older observations. SDR24 identifies D1 affected, D2/D5 unaffected on supplied evidence, D3/D4 unresolved. Consequential history does not confer remediation authority.

From the repository root:

```powershell
py -3 selective-decision-requalification/selective_decision_requalification.py review --input selective-decision-requalification/fixtures/example_review.json
py -3 selective-decision-requalification/tests/run_frozen_cases.py --output sdr_frozen_run.json
py -3 selective-decision-requalification/tests/run_supplemental.py --output sdr_supplemental_run.json
```

A prior privately preserved ASAR capability-sensitive workbench was reproduced and separately characterized; it is not a runtime dependency or part of the release. A competent manual checklist may suffice; no measured resource savings, production qualification, external authentication, authority, monitoring or remediation is established.

## Seventh specimen — Source Coverage Audit PROTO v0.1

[Source Coverage Audit](source-coverage-audit/README.md) reconciles an explicitly supplied inventory of exact occurrences with supplied recovery and examination records. It preserves denominator qualification, binding, independent recovery/examination/depth/disposition/stratum/time findings, and occurrence versus event counts. No source discovery, semantic review, authenticity verification, automatic recruitment or authority.

[Qualification record](source-coverage-audit/TEST_STATUS.md) · [Native Windows result](source-coverage-audit/results/windows_run.json) · [Frozen contract](source-coverage-audit/frozen/CONTRACT.md) · [Ledger comparison](source-coverage-audit/results/ledger_comparison.json)

Linux and native Windows 11: 31/31 arrangements across 18 named frozen cases, exact full receipts. The initial 30/31 run is retained: the duplicate record was correctly distinguished but its issue label differed; the executable was corrected, not the expected receipt. The extracted archive and public harness Linux reruns passed 31/31. The competent ordinary relational ledger also matched all 31 reconciliations; no superiority or human-time savings established.

From the repository root:

```powershell
py -3 source-coverage-audit/source_coverage_audit.py review --input source-coverage-audit/example_input.json
py -3 source-coverage-audit/tests/run_frozen_cases.py --output sca_frozen_run.json
```

Examination-derived and ambiguous denominator standings remain differentiated. Reported full examination is not competence; source universe completeness is not established. Real-source and production qualification remain outstanding.

## Eighth specimen — Settlement Review PROTO v0.1

[Settlement Review](settlement-review/README.md) reconciles supplied evidence for an exact operation attempt and interval, separately representing outcome, owner, occupation, protection and continuation. It does not perform settlement, authenticate records, lift restrictions, determine retry safety, grant authority, monitor or actuate.

[Qualification record](settlement-review/TEST_STATUS.md) · [Native Windows result](settlement-review/results/windows_run.json) · [Frozen contract](settlement-review/FROZEN_CONTRACT.md) · [Ledger comparison](settlement-review/results/ledger_comparison.json)

Linux and native Windows 11: 31/31 frozen observations (30 explicit reviews and one no-invocation harness control), exact full results and six fingerprints. Five separate Linux interface smoke checks passed. The same-author unblinded ordinary SQLite ledger matched all thirty explicit cases on six fields; no demonstrated superiority. An earlier privately retained ASAR H57 specimen reran 15/15; no runtime dependency. A released worker can coexist with an unsettled consequence and continuing restrictions.

From the repository root:

```powershell
py -3 settlement-review/settlement_review.py review --input settlement-review/example_input.json
py -3 settlement-review/tests/run_frozen_cases.py --output settlement_frozen_run.json
```

No observed effect is not evidence of non-execution; a qualified negative requires complete supplied coverage of the addressed interval. Conflicting eligible assertions remain contested. These synthetic results do not establish live settlement, future finality, production safety or resource savings.

## Ninth specimen — Qualified Re-Attempt Review PROTO v0.1

[Qualified Re-Attempt Review](qualified-re-attempt-review/README.md) examines separately qualified supplied conditions for a new attempt at the same named relation, operation, target and effect. It distinguishes historic settlement, late-effect finality, duplicate-effect protection, risk, conflict and unresolvedness while leaving present authority and recruitment necessity to separate examination.

[Qualification record](qualified-re-attempt-review/TEST_STATUS.md) · [Native Windows result](qualified-re-attempt-review/results/windows_run.json) · [Frozen contract](qualified-re-attempt-review/FROZEN_CONTRACT.md) · [Ledger comparison](qualified-re-attempt-review/results/ledger_comparison.json)

Linux and native Windows 11: 36/36 frozen observations (35 explicit reviews, one no-invocation harness control), exact full results and six fingerprints. Extracted archive and public Linux run passed 36/36. Five separate Linux interface smoke checks passed. A same-author unblinded SQLite comparator matched the four compared fields across all thirty-five explicit cases; no superiority claim.

From the repository root:

```powershell
py -3 qualified-re-attempt-review/qualified_re_attempt_review.py review --input qualified-re-attempt-review/example_input.json
py -3 qualified-re-attempt-review/tests/run_frozen_cases.py --output qra_frozen_run.json
```

Historical non-execution does not establish that an earlier effect cannot still arrive. Duplicate-protection evidence, even if structurally qualified as supplied, does not establish actual retry safety, necessity, present warrant or permission. No execution, recommendatory retry, state monitoring, policy enforcement or real-world qualification.

## Tenth specimen — Allocation Conflict Review PROTO v0.1

[Allocation Conflict Review](allocation-conflict-review/README.md) examines whether one proposed or already recorded claim on an exact resource occurrence can coexist with supplied capacity, overlapping allocations, reservations, protected reserve and applicable release records. Capacity, inventory coverage and supplied required features remain distinct. It does not determine priority, schedule, allocate, release, repair or authorize.

[Qualification record](allocation-conflict-review/TEST_STATUS.md) · [Native Windows result](allocation-conflict-review/results/windows_run.json) · [Frozen contract](allocation-conflict-review/FROZEN_CONTRACT.md) · [Ledger comparison](allocation-conflict-review/results/ledger_comparison.json)

Linux and native Windows 11: 35/35 frozen observations (34 explicit reviews, one no-invocation control), exact full results and six fingerprints. Extracted ZIP and public Linux reruns passed 35/35. Five separate interface smoke checks passed. Same-author unblinded ordinary SQLite ledger matched 34/34 explicit cases on five fields; no superiority claimed. A fictional valid plan needs no correction; two ten-person allocations at a ten-seat table conflict; a capacity-compatible table with the wrong supplied setting is not thereby suitable.

From the repository root:

```powershell
py -3 allocation-conflict-review/allocation_conflict_review.py review --input allocation-conflict-review/example_input.json
py -3 allocation-conflict-review/allocation_conflict_review.py review --input allocation-conflict-review/example_valid_plan.json
py -3 allocation-conflict-review/tests/run_frozen_cases.py --output acr_frozen_run.json
```

Unoccupied capacity need not be uncommitted or unreserved. An expired scheduled interval need not establish actual release of release-required occupation. No entire-plan certification, actual feature verification, source authentication, authority, prioritization, automatic rearrangement or production qualification.

## Eleventh specimen — Plan Change Review PROTO v0.1

[Plan Change Review](plan-change-review/README.md) compares two addressed supplied plan snapshots against the same supplied requirements. It localizes changed records and distinguishes preserved, regressed, corrected and unresolved requirements; reasons, approvals and objections remain separate. No plan optimization, repair, recommendation, authority, predictive assessment or actuation.

[Qualification record](plan-change-review/TEST_STATUS.md) · [Native Windows result](plan-change-review/results/windows_run.json) · [Frozen contract](plan-change-review/frozen/CONTRACT.md) · [Ledger comparison](plan-change-review/results/ledger_comparison.json)

Linux and native Windows 11: 17/17 frozen observations (16 explicit reviews and one no-invocation control), exact full result entries and six fingerprints. Extracted ZIP and public Linux reruns passed 17/17. Seven separate Linux interface checks passed. A same-author unblinded ordinary SQLite ledger matched all 16 explicit cases on five dimensions; no demonstrated superiority. A capacity-compatible revision can still split previously intact groups or lose a supplied requirement. Approval does not resolve an objection.

From the repository root:

```powershell
py -3 plan-change-review/plan_change_review.py review --input plan-change-review/example_input.json
py -3 plan-change-review/tests/run_frozen_cases.py --output pcr_frozen_run.json
```

Static supplied one-unit allocations only, with no whole-plan certification, actual availability, source authentication, future consequence prediction, production qualification or automatic recruitment. All examples fictional.

## License

GPL-3.0-only. See [LICENSE](LICENSE). This license covers the software and accompanying lab materials in this repository. The separate GRB architectural repositories retain their respective licenses.

Geometric Resource Bridging LLC · PROTO / DEV · ABIDE
