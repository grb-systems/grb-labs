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

## License

GPL-3.0-only. See [LICENSE](LICENSE). This license covers the software and accompanying lab materials in this repository. The separate GRB architectural repositories retain their respective licenses.

Geometric Resource Bridging LLC · PROTO / DEV · ABIDE
