# DAP-It — First Cast v0.1

**Standing:** DEV / PROTO, fourth GRB Labs instrument. Bounded synthetic qualification on Linux and native Windows 11; real-source and production qualification remain outstanding. Python standard library only. No runtime or automatic composition.

DAP = Dense Awareness Packet (user-coined term). DAP-It is a qualified carry constructor, not the awareness packet's exhaustive definition. The tool receives already selected and articulated material, keeps its supplied qualifications relation-local and produces one explicit new text-native JSON artifact. What is carried need not recruit continuing attention. Neither recognition nor meaning nor sufficiency is established by the constructor.

**QUALIFICATION PRESERVED ≠ QUALIFICATION SUFFICIENT.**
**THE SMALLEST CARRY ≠ THE MINIMUM QUALIFIED CARRY.**
**CARRY ≠ RECRUITMENT.**

## Quick start

Extract the package. In the inner `dap-it` directory, open PowerShell and run:

```powershell
py -3 dap_it.py cast --inventory fixtures/example_inventory.json --request fixtures/example_request.json --output my_carry.json
py -3 tests/run_frozen_cases.py --output results/windows_run.json
```

Linux/macOS: use `python3`. The CLI requires an explicit `cast` subcommand and a new output path. It prints a JSON receipt; exit 0 only for a new structural carry, exit 2 for refusal or invalid usage. A pre-existing output is refused. Use a different output name for a repeat. For no cast, **do not invoke the tool**. No Hold command, hold packet, timer, reminder, retry, automatic continuation, external service, or prior tool call is provided.

The supplied sample output and command receipt are in results/example_carry.json and results/example_cast_receipt.json. A competent ordinary text carry comparator for the same selected synthetic input is supplied in results/manual_carry_comparator.txt; no independent reviewer trial or time/attention comparison has been performed.

## The narrow contract

Read PRE_CAST_SPEC.md, actual examples, frozen cases and expectations. Inventory and request are separately supplied structured UTF-8 JSON; the explicit selection chooses one or more supplied stable relation IDs and their carrier (inline/reference). IDs throughout the inventory must be unique. Unselected rows do not cross, and do not need fully formed local qualifications for the current selection. Selected rows must have their own supplied standing, warrant, constraints, open joints, qualifier references and receipt references. A qualified reference remains a provided address; no reachability, authenticity or access is inferred.

The `inline` form includes exact supplied articulation (including unfinished text), with strict UTF-8 and no normalization. The `reference` form omits the articulation field even if present in inventory, retaining its coordinate and supplied reachability standing. Missing inline material is a differentiated refusal, not reconstructible text. Missing local standing/warrant/constraint fields cannot be substituted by global notes; explicitly unresolved qualifications are valid as supplied. Empty lists mean none supplied, not that none exist. The supplied receipt references preserve kind, handle, standing and limits without resolving or independently authenticating them.

The envelope preserves the current undertaking separately from the prior open undertaking, plus supplied scope constraints and global notes. No implicit resume of earlier operations and no selection or inference of next work. The result uses **structural_carry_only** standing. Source paths and handles are strings, never opened or searched. Global annotation does not replace relation-local qualification.

Limits: 1 MiB inventory, 64 KiB request, 32 selected relations, 64 KiB inline UTF-8 per row, 1 MiB serialized output, bounded metadata lists/labels. Duplicate JSON keys, nonfinite numbers, missing required fields, invalid types and ambiguous IDs are refused. Input files must be regular non-reparse files; output uses exclusive creation and attempts cleanup on write error. This is bounded ordinary local use, not a hostile filesystem sandbox or crash-atomic persistence mechanism. If output cleanup fails, the receipt explicitly directs inspection of the requested destination rather than claiming absence.

## Original developmental aperture

Early DAP work differentiates formation, articulation and reception, reserve and re-entry; the later DAP-It / Packetize work specifies a bounded qualified carry. The public [MQRS architectural specification](https://github.com/grb-systems/grb-mqrs/blob/main/README.md), especially relation-local qualification and ablation/relocation, informs this particularized candidate without becoming a runtime dependency. The original mixed-standing reserve occurrence was examined privately; the frozen synthetic analogue deliberately avoids distributing a private conversation.

Preservation Check observes deltas and context neighborhoods. Source Return recovers one addressed occurrence. Provenance Trace checks separately supplied endpoint binding and literal replay. Handoff Check examines supplied claims about an undertaking. DAP-It does not automatically invoke any of them. A supplied reference to their receipt can carry its extant standing and limits.

## Qualification

The pre-cast ZIP froze 35 input/expectation specimens before implementation. One is explicitly a **no-invocation** control and one is a bare usage control; 34 cases invoke the CLI, including 33 explicit Cast cases. No-invocation is a harness observation, not evidence about external attention or services. The complete frozen rack passed initially and again from the packaged artifact. See TEST_STATUS.md and results/initial_run.json. The expected artifact is compared as a full structured object, not only labels; corrupting or relocating relation-local fields changes the expected disposition. Source and input integrity, output collision and no extraneous local outputs are tested.

Historical recognition, sufficiency of selected relations/qualifications, source authenticity, semantic fidelity, human uptake, future remount, meaningful compression, historical linkage, resource savings and Human Focus Reserve all remain separate reviewer/Workbench questions. No claim regarding actual hidden model state. Published as a bounded PROTO under GPL-3.0-only with the original frozen inputs and executable unchanged. Windows 11 AMD64 / Python 3.14.8: all 35 observations matched with no failures. These controls do not measure a receiving worker’s ability to stop appropriately.
