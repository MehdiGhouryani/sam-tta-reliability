# Project roadmap

Status labels: `NOT STARTED`, `IN PROGRESS`, `BLOCKED`, `DONE`. A stage is not complete until its outputs and validation evidence are committed.

## M0 — Repository and evidence preservation
Status: IN PROGRESS

- [x] Create the GitHub repository.
- [x] Initialize research scope and protocol documents.
- [x] Add minimal package metadata for editable installation into the pinned SAM-TTA environment.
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
- [x] Map all 266 CVC frame IDs to 15 documented video-sequence groups; keep sequence IDs distinct from unverified patient IDs.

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

## M3 — CVC-ColonDB exploratory feasibility / confirmatory protocol
Status: EXPLORATORY BASELINE COMPLETE; confirmatory five-arm study blocked by prompt and untouched-test requirements

- [x] Select CVC-ColonDB as the first feasibility candidate.
- [x] Inspect the archived CVC notebook and confirm its historical E0 + three-seed run completed.
- [x] Recover the Kaggle output ZIP and validate all four aligned 266-row per-case CSVs.
- [x] Quantify image-level harm / benefit: 57/266 cases (21.4%) have negative mean Dice change across three seeds; 49/266 worsen in all three.
- [x] Screen logged adaptation losses as exploratory candidate signals; no threshold or calibration selected.
- [x] Add per-case effects CSV, aggregate JSON, and [CVC per-case report](CVC_PER_CASE_RESULTS.md).
- [x] Extend the grouping auditor to detect exact duplicate image-mask pairs and identical-image / different-mask cases.
- [ ] Review repeated image-mask pairs and resolve same-image / different-mask cases (108/139 and 276/289).
- [x] Recover documented frame-number-to-video-sequence mapping for the 380-image CVC release and assign all 266 cases to 15 groups.
- [x] Record sequence-level outcome counts and identify the small effective group count (15 sequences).
- [x] Mark all 266 CVC cases as exploratory development evidence because every sequence was included in the full-cohort outcome / signal screen.
- [x] Implement a strict image-only Track B JSONL manifest loader with safe relative paths, image dimensions, and original-pixel prompt coordinates.
- [x] Add exact ResizeLongestSide + center-pad prompt coordinate conversion and CLI checks for image existence / dimensions.
- [x] Add an image-only Track B dataset adapter that checks actual RGB image dimensions and emits SAM-compatible box / point prompt tensors.
- [ ] Freeze a prompt source independent of test Ground Truth; retain the oracle-box experiment as Track A only. The pinned test loaders currently derive boxes / points from GT masks.
- [x] Implement the single-case runner export of pre-update / candidate predictions and validated unlabeled features; historical baseline output still has no prediction masks (`keep_predictions=false`).
- [x] Inspect the archived REFUGE EviATTA notebook: it used 400 Zeiss + 400 Canon validation cases, not the official T test subset; document the prior-run limitation.
- [ ] Verify whether authorized ground-truth masks exist for the official REFUGE 400-case T subset; third-party archive listings alone are insufficient. Audit subject / paired-eye split provenance.
- [ ] Implement a SAM-TTA REFUGE data adapter; the pinned upstream SAM-TTA repo has no REFUGE loader.
- [ ] Freeze the prompt-independent source shared by all five methods.
- [ ] Freeze a group-disjoint Train / Calibration / Test protocol on an untouched dataset before inspecting its final-test labels.
- [ ] Run the five required arms: SAM, SAM-TTA, Evidence Sufficiency only, Calibrated Benefit Prediction only, and Full method.
- [ ] Compare harmful updates prevented, useful updates retained, acceptance rate, net improvement, calibration, and computation cost.
- [ ] Remove Evidence Sufficiency if it adds no meaningful value.
- [ ] Report a go / no-go recommendation.

Exit condition: a leakage-safe five-arm feasibility report with per-case distributions, group-level protocol, and explicit prompt provenance.

## M4 — Proof of concept
Status: IN PROGRESS

- [x] Implement a transparent 2-D prediction-fragmentation signal extractor (disagreement ratio, components, trajectory deltas, optional entropy).
- [x] Add a prediction-only feature builder that combines fragmentation, disagreement entropy, and pre/post predicted-IoU deltas into validated scalar features.
- [x] Implement offline harmful accepted area (HA) evaluation, explicitly separated from online features.
- [x] Add unit tests for connectivity, area filtering, entropy, trajectory signals, and HA.
- [x] Add a strict merger for E0 and per-seed CVC exports, preserving case order and rejecting missing / non-finite rows.
- [ ] Match the exact COQR component connectivity / filtering conventions before claiming faithful reproduction.
- [ ] Integrate fragmentation features and HA with exported CVC per-case metrics.
- [ ] Implement the benefit / risk evaluator only if development results justify it.
- [ ] Add calibration and risk–coverage evaluation.
- [x] Implement generic named-component state snapshots / rollback, scalar state storage, atomic trial commit / rollback, RNG restoration, per-submodule modes, non-persistent buffers, parameter gradients / requires-grad flags, and state-dict metadata preservation.
- [x] Add a SAM-TTA-specific state registry adapter for student, anchor, SBCT, both optimizers, scheduler, and mutable counters; pinned-runner integration remains open.
- [x] Add a per-case SAM-TTA transaction wrapper that advances stream_step once after either commit or rollback and preserves it on failure.
- [x] Implement a single-case adapter for the pinned unsupervised loss, optimizer, scheduler, EMA, candidate inference, and prediction-only feature sequence.
- [x] Match pre-update / candidate deployment predictions in evaluation mode while preserving the upstream training mode for adaptation losses.
- [x] Require a single prompt kind per Track B smoke stream and infer it from the manifest.
- [x] Add a one-device Track B smoke runner that can force accept / reject and compare real-model state hashes after rollback; output overwrite is now opt-in.
- [x] Audit exact insertion points and document the pinned runner integration / synthetic rollback test plan.
- [x] Implement a fail-closed two-gate decision policy interface for evidence support and calibrated benefit bounds.
- [x] Implement a mask-blind inference record contract that rejects GT / label fields, GT-derived prompts, and missing group / prompt provenance.
- [x] Implement transactional prediction selection: decision callbacks receive only validated scalar unlabeled features; rejection deploys the retained pre-update prediction.
- [x] Preserve both paired predictions and validated features in the post-decision outcome for isolated offline scoring / predictor training.
- [x] Add unit tests for decision arms, missing evidence / bounds, state restoration, training modes, and RNG restoration.
- [ ] Run the smoke runner in the pinned Fabric 2.4.0 environment on one real case; then replace the pinned upstream per-case loop and verify full-stream behavior.
- [x] Implement group-level split-conformal interval calibration and tests for small calibration-group counts.
- [ ] Fit the calibrator on permitted, untouched group-level calibration data after a benefit predictor exists.
- [x] Add unit tests for the mask-blind inference contract.
- [x] Add unit tests for the SAM-TTA registry, alias rejection, and all-component rollback using stateful test doubles.
- [ ] Add end-to-end leakage tests and exact rollback in the pinned SAM-TTA runtime.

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
