# Research decision log

## D-001 — Initial feasibility dataset
Status: PROVISIONAL

Use CVC-ColonDB as the first feasibility candidate. It is approved for the paper-faithful oracle-box benchmark. Its use for a prompt-independent test requires a separately frozen prompt-generation protocol and case-group audit.

## D-002 — No target-mask access by controller
Status: ACCEPTED

The controller must not read the target mask for feature extraction, evaluator training on final-test cases, calibration on final-test cases, threshold tuning, model selection, prompt generation in the prompt-independent track, or online accept / reject decisions.

The paper-faithful track intentionally supplies an oracle box derived from the target mask to every compared method. Results from that track must be labelled `oracle_box`; do not call it fully annotation-free end-to-end inference.

## D-003 — Three disjoint data roles
Status: ACCEPTED

Use evaluator training, calibration, and final testing as separate data roles. Split by patient / procedure / volume / acquisition group where identifiers permit.

## D-004 — Separate prompt protocols
Status: ACCEPTED

Keep paper-faithful oracle-box reproduction separate from any prompt-independent evaluation. All methods within a track must share the same prompt source and target-selection policy.

## D-005 — Direct selective-TTA prior art
Status: ACCEPTED

Per-case TTA routing and rollback are already addressed by [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700). A generic per-case accept / reject gate is not a novelty claim. Prediction fragmentation must be implemented or reproduced as a direct comparator before proposing a learned evaluator.

## D-006 — Candidate contribution remains provisional
Status: PROVISIONAL

Investigate calibrated prediction of paired `delta_dice` / `delta_hd95` and complete rollback in the stateful online SAM-TTA stream. This may differ from episodic routing based on harmful accepted area, but novelty and feasibility are not established.

## D-007 — Gate 1 is optional
Status: ACCEPTED

Do not retain Evidence Sufficiency merely because it appears in the initial proposal. Its incremental value over simpler signals / Gate 2 must be demonstrated.

## D-008 — Metrics must be definition-matched
Status: ACCEPTED

Keep native 2-D and repository-compatible padded metric calculations separate. Do not compare HD95 values calculated with different geometries / dimensional conventions.

## D-009 — Preserve original baselines
Status: ACCEPTED

Do not edit original notebooks in place. Preserve pristine snapshots and implement new logic in separate modules / notebooks.

## D-010 — Checkpoint identity
Status: VERIFIED WITH EXTERNAL CORROBORATION

The archived SAM ViT-B file hash `ec2df62732614e57411cdcf32a23ffdf28910380d03139ee0f4fcbe91eb8c912` matches independent mirrors of the official `sam_vit_b_01ec64.pth` file. Meta's official README identifies the same filename and download URL. The notebook's run-time manifest did not have an expected hash, but the recorded file is strongly corroborated.

## D-011 — SBCT learning-rate discrepancy
Status: OPEN

The pinned source code uses SBCT / Bézier optimizer LR 0.1; the paper reports 0.01. Preserve the pinned code path and run a separate 0.01 sensitivity experiment. Do not silently modify the official reproduction.

## Open questions

- Are CVC-ColonDB images independent by patient / procedure / video, or are some correlated frames?
- Can the archived run's source-only Dice gap (86.61 vs paper 87.58) be reconciled by preprocessing / prompt / metric parity?
- Which exact HD95 geometry / surface-distance definition produced the paper's CVC values?
- Can the archived baseline export aligned per-case source and post-update predictions for all seeds?
- Is there enough data for group-disjoint evaluator-training, calibration, and final-test partitions?
- Which prompt-independent protocol is appropriate for the intended application?
- Can the proposed evaluator predict global metric change better than prediction-fragmentation / disagreement features?
- Can complete SAM-TTA state be snapshotted and restored without prohibitive runtime / memory overhead?
- What are the licensing / citation conditions for each dataset and upstream implementation?
