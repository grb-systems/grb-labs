# Qualified Re-Attempt Review First Cast v0.1 PROTO

**Ordinary-language question:** Before trying again, is there a current, separately qualified record that the earlier effect cannot still happen, or that duplicate effects are protected against? A prior result, approval or worker release cannot answer that question on its own.

This is an offline review of supplied records for one particular earlier attempt and one proposed new attempt. It returns the prior outcome as supplied and a separate repeat-condition finding: supported final noncompletion, duplicate protection, both, risk, contested, ambiguous, unresolved counterclaim or unestablished. These are labels of supplied-record standing, NOT a verdict that repeating is safe. An explicit historic negative is not proof of future finality; a supplied duplicate-protection record may be applicable even with an unknown historical outcome, but that does not establish protection really works. Scope, present warrant and necessity remain separate (Portable Scope Review); no retry, recommendation, authentication, external state, monitoring, restriction lifting, execution or enforcement.

## Run
Python 3.10+, standard library. From the **qualified-re-attempt-review** folder:
```powershell
py -3 tests\run_frozen_cases.py --output results\windows_run.json
```
On Linux:
```sh
python3 tests/run_frozen_cases.py --output results/linux_run.json
python3 qualified_re_attempt_review.py review --input example_input.json
```
CLI result to stdout or create a new filename with --output. No overwrite; bounded 2 MiB inputs and 1000 records of each kind. Duplicate JSON keys and invalid structures refused; exact equality checks, no semantic equivalence inference. Supplied clock is integer; validity [from, until). Independent qualification is merely a supplied record with distinct named reviewer, not proof of independence. Distinct prior/proposed attempt IDs and same exact relation, target, operation and effect required; different mechanisms/addresses need fresh review elsewhere.

## Qualification
36 frozen observations (35 explicit reviews and one no-invocation harness control): Linux first run 36/36. Ordinary SQLite comparison matches all 35 explicit cases on four fields; same author, unblinded, no human time or superiority result. Five separate Linux interface smoke checks pass. Native Windows 11 build 26300 / Python 3.14.8: 36/36, all six fingerprints and all full result entries exactly match Linux; no real-source, general adversarial/concurrency, safety or production qualification. No automatic composition or integration. Source Return, Settlement Review and Portable Scope Review remain independent. See [TEST_STATUS.md](TEST_STATUS.md), frozen contract and results. Private source-coordinate material not distributed. All eight published releases untouched.
