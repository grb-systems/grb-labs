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

## License

GPL-3.0-only. See [LICENSE](LICENSE). This license covers the software and accompanying lab materials in this repository. The separate GRB architectural repositories retain their respective licenses.

Geometric Resource Bridging LLC · PROTO / DEV · ABIDE
