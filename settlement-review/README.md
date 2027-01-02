# GRB Labs Settlement Review First Cast v0.1 PROTO

**Plain-language question:** What has actually been recorded as settled for this particular attempt, what remains unsettled, and what can be distinguished from the worker's continued participation?

This offline supplied-record instrument examines one named relation and attempt. It is neither a settlement service nor an authority or retry gate. An executed finding means supplied qualified evidence is structurally applicable for the stated interval, not independently proven external execution. Not observed, a timeout, a report of an attempt, and explicit qualified non-execution are different. A partial negative cannot establish non-execution. An explicit positive may be qualified within partial coverage under the supplied record; that does not establish completeness. Later reversal or other attempts are outside the named historical interval.

## Run (Python 3.10+, standard library)
From the **settlement-review** directory:
```powershell
py -3 tests\run_frozen_cases.py --output results\windows_run.json
```
Linux:
```sh
python3 tests/run_frozen_cases.py --output results/linux_run.json
python3 settlement_review.py review --input example_input.json
```
CLI output to stdout, or use --output for a new file only. Max input 2 MiB and 1000 evidence records. Refuses duplicate JSON keys, non-finite numbers and malformed identity/interval fields; no repair. Records are supplied, not authenticated, and source retrieval is not performed. No actual actions, retries, release commands, monitoring, automation, native policy enforcement or authority. Protection and continuation are echoed at supplied standing; no restriction lifted even if outcome recorded as executed. Expired lease is not proof of release. No automatic continuation based on an unresolved record.

## The cast
Frozen input and expected receipts written before implementation: 31 observations, including 30 explicit cases and one no-invocation control. Linux initial run 31/31. Evidence identity, window, coverage, qualification, conflict, occupation, owner, restrictions and continuation are separate. Raw input retained. Manual/ordinary ledger allowed same expressiveness. A same-author unblinded SQLite comparator also reconciled six fields across all thirty explicit cases; it may suffice. No measured human benefit or superiority. Native Windows 11 build 26300 (Python 3.14.8): 31/31; the complete results and six fingerprints match Linux exactly. Real-source, adversarial, concurrency and production qualification pending.

See FROZEN_CONTRACT.md, fixtures, tests and results. See [TEST_STATUS.md](TEST_STATUS.md) for qualification and public antecedent summary; the private historical source material is not distributed. No prior GRB Labs instrument was changed.
