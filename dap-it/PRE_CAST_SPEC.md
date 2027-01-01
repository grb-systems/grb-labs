# DAP-It WITH MQRS Qualified Carry and Release
## Fourth Forge — frozen rack 01 (2027-01-01)

Standing: candidate DEV / PROTO, pre-implementation expectations frozen. **No executable, test pass, publication, runtime, or new DAP is being claimed.**

### Jurisdiction

User-coined DAP = Dense Awareness Packet; DAP-It is the candidate operation for constructing a qualified carry artifact from already selected, supplied developmental material. It is not a semantic compressor, awareness or recognition detector, automatic MQRS extractor, retrieval or replay orchestrator. DAP formation, articulation, carriage and reception are distinct. No compulsory casting or continuation.

The historical source of the mixed-standing contrast is the December 12, 2026 Turn 09 Qualified Reserve occurrence: PSC-01 retained, addendum candidate reserve, GRB-NTCP-Q01 supported with execution unexamined. The fixture deliberately **particularizes this into fictional analogues** rather than distributing the private conversation. The architectural reference is grb-systems/grb-mqrs README, §§2–6, 8–11, 18–19, including relation-local qualification, available versus active state and relocation controls. The historical DAP reference/inline graft distinction and compression WITH release inform the two carriers and no-invocation control. None is made a mandatory runtime dependency.

### Proposed CLI (not yet implemented)

    py -3 dap_it.py cast --inventory fixtures/example_inventory.json --request fixtures/example_request.json --output my_carry.json

No default cast and no Hold subcommand. A bare invocation is a usage-control test (exit 2, no carry artifact; the harness may classify it as usage_error); absence of invocation creates no artifact and produces no tool receipt. No unrequested background task, retry, reminder, continuation, lookup, or operation. Success creates exactly one requested new JSON artifact and stdout receipt. Existing destinations are refused without modification. Failure returns a differentiated receipt without making a partial or unqualified carry file. Output is a deterministic text-native object, not a claim of meaningful compression.

### Inputs

- Inventory: schema_version "1.0", relation rows with a unique relation_id, exact supplied articulation (string or null), source_coordinate label, reachability_as_supplied, and relation-local qualification. IDs must be valid and unique throughout inventory; only actively selected rows require complete qualification. No unselected row is copied or required to have complete material/qualification.
- Request: schema_version "1.0", explicit ordered nonempty selection of unique relation IDs and carrier (inline/reference), envelope with current_undertaking, prior_open_undertaking (string or null), scope_constraints and global_notes. No extra fields accepted. Global notes are preserved but cannot substitute for required local fields.
- For a selected relation require qualification.standing, qualification.warrant, qualification.constraints, qualification.open_joints, qualification.qualifier_refs, qualification.receipt_refs. Standing/warrant are nonempty caller-supplied strings; explicitly unresolved is legitimate. Constraints/open_joints are lists of exact text strings; empty lists mean none **supplied**, not no constraints or open joints in reality. Qualifier references bind a supplied handle and supplied standing; receipt references bind supplied kind, handle, standing and limits. None is dereferenced or authenticated. The mandatory values are structural, not a claim that the operator selected sufficient qualifications.
- Inline must carry exactly the provided articulation; null is a differentiated missing-material error; reference explicitly omits the articulation field even when supplied. Reference may succeed with supplied null articulation if all required local qualification and coordinate fields stand. Reference mode does not demonstrate accessibility.
- Selected order follows request order. No automatic deduplication or whole-inventory export. A distinct prior open operation and present request are preserved without selecting/activating either. Limits for candidate implementation: inventory 1 MiB, request 64 KiB, selected relations at most 32, per inline text at most 64 KiB UTF-8, output at most 1 MiB. Explicit bounded metadata lists (at most 64 each) and labels (4096 chars or lower by use). Strict UTF-8, duplicate JSON keys and nonfinite values rejected; no source lookup.

### Expected artifact

Read the explicit expected artifact objects in fixtures/expected.json. Output qualification fields are constant negative contours: selection_sufficiency and qualification_sufficiency not_evaluated; source_reachability not_checked; source_authenticity not_verified; semantic_fidelity and human_recognition not_evaluated; historical_attribution not_established; authority_granted, continuation_recruited and external_access false; actuation none. These must stand on every successful case. Receipt on failure should also preserve relevant negative contours. Structural success is labelled cast / structural_carry_only, not a minimum sufficient carry or epistemic verdict.

### Failure and testing contract

Expected outcome file defines receipt_status, exit_code, whether a **new** artifact is created, existing output unchanged property, input/further file integrity, required_issue (field coordinate string where known), and full exact artifact on valid cast. Missing required selected local qualification: qualification_missing. Material missing for requested inline: material_missing. Unknown/duplicate selection IDs, unsupported carrier, empty selection: selection_invalid. Schema, duplicate inventory ID, invalid envelope or malformed input: input_invalid. Existing output: output_exists. Exit 0 only for successful new artifact; valid no-cast negative control is literally not invoked and has no exit value. Bare invocation gets usage_error classification in test runner, not an acknowledged Hold disposition.

The first rack has 35 fixtures, including the deliberate no-invocation control. It includes one malformed duplicate-key JSON case (not exhaustive malformed input security), exact CRLF/Unicode, independently differentiated standing, relocation, reference vs inline, missing vs unresolved, unfinished articulation, trace qualification and source nonrecovery, output collision, and selection controls. Preserve hashes and do not regenerate fixtures for regression execution. These are author-defined pre-implementation expectations, not independent peer review.

### Independent later Workbench question

Compare the constructed card with a competent ordinary human-prepared carry of **the same selected material**, access, scope and source availability. Ask a fresh reviewer to recover individual standings, distinguish inline from referenced material, and identify current rather than inherited work without reconstructing the preceding conversation. This is a proposed experiment, not a test passed by creating a packet. Human Focus Reserve, actual remount, sufficiency, minimum carry and semantic fidelity remain outside the constructor's deterministic claim.

**QUALIFICATION PRESERVED ≠ QUALIFICATION SUFFICIENT.**
**THE SMALLEST CARRY ≠ THE MINIMUM QUALIFIED CARRY.**
