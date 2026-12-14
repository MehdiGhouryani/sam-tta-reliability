# Project roadmap

Status labels: `NOT STARTED`, `IN PROGRESS`, `BLOCKED`, `DONE`. A stage is not complete until its outputs and validation evidence are committed.

## M0 — Repository and evidence preservation
Status: IN PROGRESS

- [x] Create the GitHub repository.
- [x] Initialize research scope and protocol documents.
- [x] Inspect the supplied baseline archive and record its file inventory / hashes.
- [ ] Import the three original notebooks byte-for-byte into `notebooks/baselines/`.
- [ ] Add a reproducibility manifest for checkpoint hashes, source revisions, runtime, and data-list hashes.

Exit condition: all original artifacts needed to reproduce prior runs are preserved or explicitly listed as unavailable.

## M1 — Baseline and prompt-provenance audit
Status: IN PROGRESS

- [x] Verify CVC prompt provenance against the pinned upstream loader and paper.
- [x] Confirm that both upstream box and point prompts are GT-derived in the archived protocol.
- [x] Separate oracle-box reproduction from prompt-independent evaluation.
- [x] Corroborate the recorded SAM ViT-B checkpoint SHA-256 against independent copies of the official checkpoint.
- [x] Audit the selected config and identify the SBCT learning-rate discrepancy with the paper.
- [x] Add a strict per-case export / merge path for the archived notebook outputs.
- [ ] Reconcile source-only Dice and HD95 metric-definition gaps against the paper.
- [ ] Re-run or independently validate source SAM and SAM-TTA on the frozen CVC stream.
- [ ] Export aligned per-case source and post-adaptation predictions / metrics.
- [ ] Determine patient / procedure / video grouping for CVC.

Exit condition: trusted per-case CVC tables with protocol, metric, and independence caveats resolved or documented.

## M2 — Literature review and novelty analysis
Status: IN PROGRESS

- [x] Read the SAM-TTA paper's prompt, CVC results, and implementation-details sections.
- [x] Screen EATA-C and direct selective-TTA / risk-control prior art.
- [x] Read the main method, signal definitions, controller, and limitations of prediction-fragmentation routing.
- [x] Identify prediction-fragmentation routing as a direct overlap and required comparator.
- [x] Inspect PATS's public PAL and box-generation code; verify its initial oracle-box dependency.
- [ ] Verify latest versions / venue status and complete remaining full supplements.
- [ ] Complete a source-backed comparison matrix and revise the research question if needed.

Exit condition: a defensible, narrowly stated research hypothesis with direct baselines and explicit limits.

## M3 — CVC-ColonDB initial feasibility study
Status: BLOCKED pending sequence metadata, output recovery, and prompt protocol

- [x] Select CVC-ColonDB as the first feasibility candidate.
- [x] Reopen and inspect the exact archived CVC notebook; verify its historical E0 + three-seed run completed.
- [x] Confirm the notebook already writes per-case E0 / seed CSVs into its Kaggle output ZIP.
- [x] Record that the official 266-row list has image / mask pairs but no patient / video identifiers.
- [x] Add [CVC feasibility audit](CVC_FEASIBILITY_AUDIT.md) and a fail-closed [source-mapping grouping auditor](../scripts/audit_cvc_grouping.py).
- [x] Recover the historical `samtta_v1_cvc_outputs.zip` and validate all four 266-row per-case CSVs.
- [x] Quantify image-level harm / benefit across the three seeds; 57/266 cases (21.4%) have negative mean Dice change.
- [x] Screen logged unsupervised adaptation losses as exploratory candidate signals; no threshold or calibration selected.
- [ ] Obtain and verify a documented frame-to-sequence / patient mapping for the exact 380-image release; do not infer groups from numeric frame IDs.
- [ ] Review repeated image-mask pairs and same-image / different-mask pairs.
- [ ] Freeze a prompt source independent of test Ground Truth for the primary track; retain the existing oracle-box run as Track A only.
- [ ] Modify the runner to export pre-commit unlabeled features; historical output has no prediction masks (`keep_predictions=false`).
- [ ] Verify group-disjoint Train / Calibration / Test feasibility; report the actual number of groups and images per group.
- [ ] Freeze the final-test protocol before inspecting final-test labels.

Detailed findings: [CVC per-case results](CVC_PER_CASE_RESULTS.md).
- [ ] Freeze the final-test protocol before inspecting final-test labels.
- [ ] Run the five required arms: SAM, SAM-TTA, Evidence Sufficiency only, Calibrated Benefit Prediction only, and Full method.
- [ ] Quantify per-case Dice / HD95 gains and losses under the chosen prompt track.
- [ ] Compare harmful updates prevented, useful updates retained, acceptance rate, improvement, risk calibration, and computational cost.
- [ ] Compare candidate unlabeled signals against development labels only and remove Evidence Sufficiency if it adds no value.
- [ ] Report a go / no-go recommendation.

Exit condition: feasibility report with per-case distributions, paired tests, and explicit prompt provenance.

## M4 — Proof of concept
Status: IN PROGRESS

- [x] Implement a transparent 2-D prediction-fragmentation signal extractor (disagreement ratio, components, trajectory deltas, optional entropy).
- [x] Implement offline harmful accepted area (HA) evaluation, explicitly separated from online features.
- [x] Add unit tests for connectivity, area filtering, entropy, trajectory signals, and HA.
- [x] Add a strict merger for E0 and per-seed CVC exports, preserving case order and rejecting missing / non-finite rows.
- [ ] Match the exact COQR component connectivity / filtering conventions before claiming faithful reproduction.
- [ ] Integrate fragmentation features and HA with exported CVC per-case metrics.
- [ ] Implement the benefit / risk evaluator only if development results justify it.
- [ ] Add calibration and risk–coverage evaluation.
- [ ] Implement complete transactional state snapshots and rollback for SAM-TTA.
- [ ] Add unit tests for leakage boundaries, calibration, and state restoration.

Exit condition: deterministic, testable proof of concept with a reproducible report.

## M5 — Generalization and ablations
Status: NOT STARTED

- [ ] Test transfer to other archived datasets only after their prompt and split protocols are audited.
- [ ] Run component ablations and sensitivity analysis.
- [ ] Evaluate calibration under domain / prompt shift.
- [ ] Quantify runtime, memory, and state-snapshot overhead.

Exit condition: evidence of scope beyond one stream, or a clear limitation statement.

## M6 — Paper-ready package
Status: NOT STARTED

- [ ] Freeze final code, configs, and environment.
- [ ] Generate tables and figures from machine-readable results.
- [ ] Document limitations, statistical methods, and reproducibility.
- [ ] Prepare the supervisor report and manuscript artifacts.

## Working rules

- Prefer small, reviewable commits.
- Never overwrite original baseline artifacts.
- Never commit datasets, patient-level images, model weights, API keys, or private credentials.
- Every reported result must point to a run manifest and source commit.
- If a proposed component fails its feasibility test, simplify rather than retaining it for complexity's sake.
