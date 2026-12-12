# Project roadmap

Status labels: `NOT STARTED`, `IN PROGRESS`, `BLOCKED`, `DONE`. A stage is not complete until its outputs and validation evidence are committed.

## M0 — Repository and evidence preservation
Status: IN PROGRESS

- [x] Create the GitHub repository.
- [x] Initialize research scope and protocol documents.
- [x] Inspect the supplied baseline archive and record its file inventory.
- [ ] Import the three original notebooks without modifying their contents.
- [ ] Record source archive and notebook hashes in the repository.
- [ ] Add a reproducibility manifest for existing checkpoints, source revisions, runtime, and data-list hashes where available.

Exit condition: all existing artifacts needed to reproduce prior runs are preserved or explicitly listed as unavailable.

## M1 — Baseline audit
Status: NOT STARTED

- [ ] Re-run or independently validate the CVC source-only and SAM-TTA baselines.
- [ ] Verify exact SAM checkpoint, upstream repository commit, configuration, prompt construction, and stream order.
- [ ] Determine whether the CVC box prompt is generated independently of ground-truth masks.
- [ ] Export aligned per-case source and post-adaptation predictions / metrics.
- [ ] Confirm metric definitions and compare only like-for-like values.
- [ ] Measure per-case harmful / neutral / beneficial updates.

Exit condition: a trusted per-case CVC table exists, with all protocol caveats resolved or documented.

## M2 — Literature review and novelty analysis
Status: NOT STARTED

- [ ] Verify primary sources and publication status for each related method.
- [ ] Read full papers, supplements, and official implementations where available.
- [ ] Compare problem definition, signals, calibration, decision granularity, update/rollback behavior, and evaluation protocol.
- [ ] Identify the precise gap not already covered by prior work.
- [ ] Revise the method or title if the initial proposal overlaps too strongly with existing work.

Exit condition: a source-backed related-work matrix and a defensible, narrowly stated research hypothesis.

## M3 — CVC feasibility study
Status: NOT STARTED

- [ ] Audit CVC case identity, duplicate images, masks, and prompt provenance.
- [ ] Define leakage-safe train / calibration / final-test partitions.
- [ ] Freeze the test protocol before inspecting test labels.
- [ ] Quantify the baseline harmful-update rate and severity.
- [ ] Analyze candidate unlabeled signals against development labels only.
- [ ] Report whether the problem is large enough to justify a controller.

Exit condition: feasibility report with per-case distributions, paired tests, and explicit go / no-go recommendation.

## M4 — Proof of concept
Status: NOT STARTED

- [ ] Implement transactional trial adaptation and exact rollback.
- [ ] Implement Gate 1 and Gate 2 as independent modules.
- [ ] Implement all five evaluation arms.
- [ ] Add unit tests for leakage boundaries, calibration, state rollback, and metric calculations.
- [ ] Compare against a faithful selective-adaptation baseline where possible.

Exit condition: deterministic, testable CVC proof of concept and a reproducible experiment report.

## M5 — Generalization and ablations
Status: NOT STARTED

- [ ] Test transfer to the other existing datasets only after their prompt and split protocols are audited.
- [ ] Run component ablations and sensitivity analysis.
- [ ] Evaluate calibration under domain shift.
- [ ] Quantify computational and memory overhead.

Exit condition: evidence that the method is not specific to one stream, or a clear statement of its scope limits.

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
