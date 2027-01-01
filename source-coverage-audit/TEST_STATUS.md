# First Cast examination record

Frozen 18 named fixtures / 31 arrangements remained unchanged. The first execution returned 30/31: SCA03/duplicated reported the correct duplicate binding but used the issue label duplicate_exact:2 rather than frozen duplicate_exact_record:2. Initial report retained. The executable's issue label was corrected, not the frozen expectation. Corrected Linux run: 31/31 exact full parsed receipts, zero failures. All input bytes preserved. The original code fingerprint is retained in initial_run.json; the issued executable fingerprint differs after that narrowly scoped correction.

Separate ordinary SQLite ledger comparison: 31/31 matched the eight compared frozen reconciliation fields (identity, cutoff, input, denominator, bindings, findings, summary, issues); the candidate matched 31/31 full receipts. Same-author unblinded exercise, not independent trial; no comparison of preparation cost, elapsed human attention, performance, or independent source quality. No claimed superiority. Full candidate tests exclude new unapproved fixtures.

Original native Windows 11 AMD64 (build 26300), Python 3.14.8: 31/31 across all 18 named cases, zero failures. All four fingerprints and all 31 full result entries exactly match the corrected Linux report, including retained input fingerprints. The original report is results/windows_run.json (JSON values unchanged). No production or real-source qualification. The six earlier published releases remain intact.

Extracted-archive rerun: 31/31 from the packaging checkpoint containing the identical corrected executable, original frozen rack, harness and comparison. Report retained in results/extracted_run.json. The final distribution archive adds this receipt and a manifest; its own extraction passed 31/31 as recorded in final_extracted_run.json.

Public harness: omits verification only for the undistributed private boundary source-coordinate note; original digest remains in frozen/SHA256SUMS.txt. All other frozen files and receipts are unchanged. Public wrapper rerun on Linux; the native result above refers to the original private harness.
