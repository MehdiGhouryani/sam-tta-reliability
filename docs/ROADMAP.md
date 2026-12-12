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
- [ ] Verify latest versions / venue status and complete full supplements.
- [ ] Inspect PATS implementation and identify its prompt / target-selection assumptions.
- [ ] Complete a source-backed comparison matrix and revise the research question if needed.

Exit condition: a defensible, narrowly stated research hypothesis with direct baselines and explicit limits.

## M3 — CVC feasibility study
Status: BLOCKED pending protocol and data checks

- [ ] Freeze whether the initial feasibility study uses Track A oracle boxes, Track B prompt-independent prompts, or both as separate experiments.
- [ ] Verify case / procedure independence and group-level splits.
- [ ] Freeze the final-test protocol before inspecting final-test labels.
- [ ] Quantify per-case Dice / HD95 gains and losses under the chosen prompt track.
- [ ] Compare candidate unlabeled signals against development labels only.
- [ ] Report a go / no-go recommendation.

Exit condition: feasibility report with per-case distributions, paired tests, and explicit prompt provenance.

## M4 — Proof of concept
Status: NOT STARTED

- [ ] Implement complete transactional state snapshots and rollback for SAM-TTA.
- [ ] Implement a simple disagreement / prediction-fragmentation baseline first.
- [ ] Implement the benefit / risk evaluator only if development results justify it.
- [ ] Add calibration and risk–coverage evaluation.
- [ ] Implement ablations and direct comparators.
- [ ] Add unit tests for leakage boundaries, calibration, state restoration, and metrics.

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
