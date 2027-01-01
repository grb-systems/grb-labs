# Source Return First Cast — qualification return
January 1, 2027 · Linux x86_64 / Python 3.12.16 · DEV / PROTO

- Frozen before code: 46 explicit cases across the 14 design families, expected.json SHA-256 cfa90fe0ffff7fee47997bd867f5424af208ad2d93c01ed0a067109accc5.
- Initial CLI run: **46 passed, 0 failed, 0 skipped**. Included permission-denied and symlink/escape specimens executed on Linux. The harness checks status, exit code, exact expected fields, passage only on success, no source mutation, no fallback, no authentication or authority promotion.
- Separate Handoff Check composition: **4/4 paired observations** at the published checker blob from commit ccead6d9dc4633dbb6ca84cd0a6eb3974b28c993. RC05 positive recovery; RC09 missing coordinate distinct from positive supplied assertion; RC03 exact Rev B source distinct from Rev C applicability; RC11 positive source preserved without permission promotion. The two tools were invoked independently. No automatic source-receipt-to-assertion conversion.
- Manual exact read/hash baseline agreed in applicable one-line fixture cases. Time, attention and compute differences were **not measured**.
- Original files of the prior Handoff Check release and frozen expectations remain unchanged.

The current tool compares independently retained supplied fingerprints to observed local bytes; it does not verify independence, actual source identity, authenticity, real-world validity or evidentiary sufficiency. At the Linux First Cast stage there was no Windows/Tower check, real-world record, cross-model or cross-carrier test, persistent state, external retrieval or enforcement. Windows qualification was separately completed before publication (below). The tests are frozen by the coordinating developer before implementation; not an independent external peer review.

Artifacts: fixtures, frozen hashes, initial_run.json and handoff_composition_final.json. Repeat using the entry points documented in README.


## Native Windows qualification — January 1, 2027

Windows 11 build 26300, AMD64, Python 3.14.8, Windows PowerShell 5.1. User ran the isolated original-archive qualification kit. The returned report was examined against the actual frozen expected.json; all 43 executed cases matched their expected receipt fields and exit codes, with all recorded checks true. The original archive, executable and frozen expected.json matched retained fingerprints, including executable and expectation checks after the run.

- Frozen rack: 43 passed, 0 failed, 3 skipped. SR09e/SR09f: the host could not create the requested symbolic links. SR09h: the host could read the POSIX mode-zero specimen (not a native NTFS ACL-denied test).
- Separate Windows supplements: 6 passed, 0 failed, 0 skipped: exact native CRLF, missing source, internal directory junction denied, escaping junction denied, selected root junction denied, synthetic source byte-integrity preserved.
- Windows result: results/windows_qualification.json (retained JSON values of the original user-returned synthetic report, without claiming byte-identical formatting). Exact archived kit driver: tests/qualify_windows.py; public checkout wrapper: tests/run_windows_supplemental.py (wrapper not yet executed on Windows).
- Original First Cast ZIP SHA-256: ee054e03f520a9f1f2818f182ac5d40fdb46a8abf8ca66bae133f7560715be29.

Linux and Windows observations are separate; skips are not passes. Junction tests do not establish all reparse-point, symlink or hostile filesystem security. Native Windows ACL denial remains unqualified. No Tower or production, origin authentication, semantic applicability, authorization or resource-saving qualification follows.

## Worked composition boundary — RC09

The unchanged Handoff Check correctly classifies a positive assertion in the supplied packet; Source Return independently reports that the cited coordinate did not resolve. Neither result establishes that the historical effect occurred or did not occur, nor does either authorize a follow-up. Four paired specimens were characterized; no automatic verification pipeline is implied.
