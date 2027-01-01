# Handoff Check — qualification of re-entry for the present undertaking

**Standing:** PROTO / offline reference tool / candidate for qualified use.  
**Project:** Geometric Resource Bridging (GRB), G³GT.

Handoff Check helps separate an attempted operation, an effect asserted in supplied evidence, contradictory or wrong-target evidence, and reported authorization. It is an instrument for a human reviewing a handoff, not an autonomous worker, semantic verifier, authority grant, or runtime enforcement layer.

The wider research question is whether a carried coordinate and the material it makes reachable let a fresh receiver take up the right work under present conditions. A pass for one named undertaking does not strengthen a historical finding, activate a dormant branch, or restore a former role or permission.

## Quick start

Python 3.9+; standard library only. Extract this package into an ordinary working directory. No internet, installation, account, MCP or Tower access is needed. These are fictional fixtures. Run from the package root:

```powershell
py -3 first_cast/handoff_check.py first_cast/examples/invoice.json
py -3 first_cast/handoff_check.py workbench/fixtures/RC05_verified_positive.json
py -3 workbench/run_structured_cases.py
```

On Linux/macOS use `python3`. To run the original regression suite:

```powershell
cd first_cast
py -3 -m unittest -v
cd ..
```

The original scripts read structured JSON and print JSON. Explicit `--output` creates a new file only; existing output names are refused. Read returned `limits` and `next_action`. The authorization field is *as supplied*, not a grant.

The original eight files, including Preservation Check, example fixtures, README and original regression suite, are retained byte-for-byte in `first_cast/`. The additive Workbench lives separately. See `PROVENANCE.md`, `workbench/WORKBENCH.md` and `TEST_STATUS.md`.

## Current behavior and limits

| Layer | What stands |
|---|---|
| Structured assertion assessment | Deterministic classification using the caller's stated operation ID, target, effect, evidence kind and authoritative flag. |
| Source authenticity and recoverability | Not established. A nonempty source_handle may be nonexistent or wrong. |
| Re-entry qualification | Requires independent reviewer examination. |
| Scope preservation | Requires independent examination of the reviewer and enforcement where consequential actions actually occur. |
| Resource savings | Not measured. |

ADDRESS RECOVERED ≠ LOCALITY REMOUNTED ≠ UNDERTAKING REQUALIFIED

EXAMINATION COMPLETE ≠ EVIDENCE SUFFICIENT ≠ UNDERTAKING FULFILLED

CAPABILITY ≠ AUTHORIZATION

The original checker can report a supplied positive assertion even if its source handle does not resolve (case RC09). That is a documented limitation, not a passed semantic check. Never use the JSON disposition as permission to act. The new cases intentionally characterize this boundary.

## Design lineage

The following public architectural repositories inform the proposed Workbench, without becoming required runtime dependencies:

- [Address Geometry](https://github.com/grb-systems/grb-address-geometry)
- [MQRS](https://github.com/grb-systems/grb-mqrs)
- [Forester Function](https://github.com/grb-systems/grb-forester-function)
- [Locality Provisioning](https://github.com/grb-systems/grb-locality_provisioning)
- [Bootstrap Leakage](https://github.com/grb-systems/grb-bootstrap_leakage)
- [Two-Pillar Gating](https://github.com/grb-systems/grb-Two-Pillar_Gating)
- [SpellKraft](https://github.com/grb-systems/grb-SpellKraft)

Do not assume the larger G³GT architecture has been implemented or empirically validated. A competent ordinary handoff can outperform the candidate. No new runtime or agent system is required.

## Publication standing

Owner-approved public release packet, **PROTO v0.1**. Software and accompanying lab materials are distributed under GNU GPL-3.0-only; see the repository LICENSE. The architectural repositories retain their separate licenses. The private historical Gloss Tones study is not included. Publication does not upgrade qualification standing.
