# Source Coverage Audit — First Cast v0.1 PROTO

Published Seventh Forge PROTO pre-release. Linux and native Windows 11 synthetic qualification performed; real-source and production qualification remain outstanding.

Reconcile one caller-declared exact occurrence inventory with supplied recovery/examination records. Return denominator qualification, distinct occurrence and event counts, independent recovery, examination, depth, disposition, stratum and temporal findings, mismatched/duplicate/outside/contested records, and explicit negative contours.

**RECOVERED ≠ EXAMINED. EXAMINED ≠ VERIFIED. ACCOUNTED FOR ≠ EXHAUSTED.**

## Run

Extract the ZIP, enter the inner source-coverage-audit folder, and use an existing Python 3 (standard library only, no dependencies). Open PowerShell in that folder:

```powershell
py -3 source_coverage_audit.py review --input example_input.json
py -3 tests\run_frozen_cases.py --output results\another_windows_run.json
```

Linux: replace `py -3` with `python3`, paths use forward slashes. The CLI emits JSON on stdout or writes one explicitly requested new output with `--output`. It refuses an existing output, does not open any source paths mentioned in the supplied records, does not authenticate records, and does not make external calls. Exit 0 means a receipt was formed, including an ambiguous denominator; it is not a coverage pass or authorization. Invalid input returns exit 2 with an error, not an invented audit. This program reads one JSON file, maximum 2 MiB, up to 2000 inventory rows and 5000 records; ordinary local file access, not an adversarial filesystem sandbox. A malformed/inconsistent input outside the tested rack may be rejected. Multiple-event conflicts, tied recovery timestamps, general hostile inputs and other conditions outside this rack are not qualified.

For a repeat qualification, choose a new output path, e.g. results/another_windows_run.json (the reported Windows return is already preserved). The original native Windows 11 AMD64 / Python 3.14.8 report contains 31/31 matching full receipts and all four matching file fingerprints. There are exactly 18 named fixtures, 31 arrangements; no extra qualification fixtures were added.

## Frozen contract and comparison

The distributed `frozen/` fixtures, expectations, contract, comparator and original manifest are byte-preserved from the approved pre-cast ZIP, SHA256 7128273187f619f68f09338b014771ecefc485e829e8db6aebb8950778212684. Read its CONTRACT.md and COMPARATOR.md. No frozen receipt or fixture has been edited. The private boundary-walk source-coordinate note is withheld and its original digest retained in the manifest; the public harness skips only that absent private note. The sanitized public lineage is in PROVENANCE.md. Native Windows was run with the original private kit; the public harness adaptation has been examined on Linux only. All input/expected receipt comparisons are parsed JSON exact equality.

The ordinary ledger comparator `comparison/reconcile_ledger.py` uses SQLite standard-library queries over the same records, no imports from the candidate and no reference to the expected answers when reconciling. It is a same-author unblinded baseline limited to the same synthetic rack, not an independent reviewer or full spreadsheet timing study. The final comparison is saved under results. It permits the ledger to carry precisely the same distinctions; both matched the frozen findings. No superiority or Human Focus Reserve improvement established. A ledger can suffice; the executable's differentiated contribution is a repeatable receipt interface, not a presumed performance advantage.

## Explicit non-responsibilities

No source discovery, automatic search, independent inventory completeness or provenance authentication, assessment of competence or semantic correctness, inference of absence, execution authority or automated follow-up. A supplied full exam is not proof of competence. An examination-derived or unspecified denominator yields a bookkeeping fraction but no bounded percentage; an ambiguous or empty denominator yields no percentage. Earlier exam records remain visible if later recovery fails. No other GRB Labs tool is changed or mandatory. Claim Binding remains in developmental reserve and PG Workbench B is withheld.

GPL-3.0-only. Published as a bounded PROTO pre-release.
