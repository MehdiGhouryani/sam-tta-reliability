# Research decision log

## D-001 — Initial feasibility dataset
Status: PROVISIONAL

Use CVC-ColonDB as the first exploratory feasibility candidate. Its 266 official cases are mapped to 15 documented video sequences, but the full cohort has already been explored and cannot serve as an untouched confirmatory test. Retain its oracle-box run as Track A. Audit REFUGE for the next untouched confirmatory study.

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

Per-case TTA routing and rollback are already addressed by [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700). Its primary paper predicts edited-area HA from post-step-1 fragmentation, but reports no signal predicts case-level Dice degradation (AUROC 0.37–0.56). A generic per-case accept / reject gate is not a novelty claim. Reproduce its fragmentation features as a direct comparator before proposing a learned evaluator.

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

## D-012 — CVC video-sequence grouping
Status: VERIFIED FROM PUBLISHED DATASET README

The CVC-ColonDB README provides frame-number ranges for 15 video studies. All 266 selected frame IDs map to these sequences. Use sequence ID as the split / bootstrap cluster; do not equate sequence IDs with patient IDs without separate evidence. See [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).

## D-013 — CVC cohort is exploratory only
Status: ACCEPTED

All 15 CVC sequence groups have already been included in per-case outcome and loss-signal exploration. Do not call any part of this cohort an untouched confirmatory test. Use it for development / pilot reporting; reserve an untouched dataset / split for confirmatory evaluation.

## D-014 — Novelty must be narrowed against direct prior art
Status: ACCEPTED

TEGDA/TEGDA+, AETTA, MORPHEUS, COQR, HD-TTA, ReGA, ReDi-FM, PEOA-CTA, GAIN, Forecasting When TTA Will Fail, Feature-Space Consistency, TACT, EviATTA, Reliability-Gated TTA, ToCoTTA, RMemSafe, RALC, and sequential risk monitoring overlap with one or more elements of the proposed idea. A generic evidence gate plus calibrated quality prediction is not a novelty claim. The candidate must be tested as paired per-case benefit prediction, evidence-support filtering, calibrated commit/rollback, and full state restoration in SAM-TTA. COQR's target is HA rather than global paired benefit, but its episodic per-case routing remains direct prior art.


## D-015 — Predict incremental action benefit
Status: ACCEPTED

For each candidate update in the stateful stream, train and calibrate against the incremental outcome relative to the current pre-update state: `delta_dice_local` and `delta_hd95_local`. Also report cumulative change relative to frozen source SAM, but do not use that source-relative quantity as the rollback target after earlier updates have been committed. See [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md).

## D-016 — REFUGE T-mask access is unresolved
Status: OPEN

The official REFUGE challenge page documents GT provision for the 400 training images and describes the other 800 as testing images. Third-party data-preparation documentation lists a `REFUGE-Test-GT.zip`, but its provenance / authorization is not verified. Do not treat the 400-case T split as a scored confirmatory set until the reference masks are obtained from an authorized source and verified. See [REFUGE prior-run audit](REFUGE_PRIOR_RUN_AUDIT.md).

## D-017 — Trial-state rollback and grouped calibration foundations
Status: SINGLE-CASE ADAPTER IMPLEMENTED; UPSTREAM STREAM INTEGRATION OPEN

The repository contains a fail-closed two-gate decision policy, named-component state snapshot / restore primitives, a SAM-TTA state registry, and group-level split-conformal interval calibration. The single-case runner now connects the transactional controller to the pinned unsupervised update sequence and returns paired evaluation-mode predictions plus unlabeled features. The upstream `train_sam` loop has not yet been replaced, and the adapter has not been executed against the user's real Fabric / checkpoint / dataset. No benefit predictor has been trained. Group-level conformal calibration also makes the CVC limitation explicit: three benefit-calibration sequences cannot produce a finite 90% group-level radius.

## Open questions

- Does the exact CVC 380-image release's sequence mapping also correspond one-to-one with patients? Sequence groups are verified; patient IDs are not.
- Can the archived run's source-only Dice gap (86.61 vs paper 87.58) be reconciled by preprocessing / prompt / metric parity?
- Which exact HD95 geometry / surface-distance definition produced the paper's CVC values?
- Can the archived baseline export aligned per-case source and post-update predictions for all seeds?
- Is there enough independent sequence-level data for group-disjoint evaluator training and calibration? The 15 CVC sequences are few; REFUGE may be a better untouched confirmatory set.
- Which prompt-independent protocol is appropriate for the intended application?
- Can the proposed evaluator predict global metric change better than prediction-fragmentation / disagreement features?
- Can complete SAM-TTA state be snapshotted and restored without prohibitive runtime / memory overhead?
- Can an authorized, scored REFUGE T-mask package be obtained, or should another existing labelled dataset serve as the confirmatory set?
- Is the test inference path fully mask-blind after replacing the upstream GT-derived prompt / instance-count loader?
- What are the licensing / citation conditions for each dataset and upstream implementation?


## D-018 — Upstream SAM-TTA prompt provenance
Status: VERIFIED FROM PINNED SOURCE CODE

At SAM-TTA revision `f69bcdb`, the default BraTS config selects box prompts and the base config has `get_prompt=False`. The test runner passes test boxes and masks into `get_prompts`; the NIfTI test loader derives boxes from the test GT mask, and the point-prompt path samples points from that mask. Therefore the inspected default box and point runs are Track A oracle-prompt evaluations. Track B must use an image-only test loader and an independent prompt source. See [Research log](RESEARCH_LOG.md).


## D-019 — Evidence Sufficiency is not a standalone novelty claim
Status: ACCEPTED AS A RESEARCH CONSTRAINT

Feature-Space Consistency (IJCNN 2026) explicitly uses trusted updates, conditional hard-sample refinement, and early termination when evidence is insufficient. EviATTA adds evidential uncertainty-based sample/pixel selection for medical SAM, and PEOA-CTA combines prototype and uncertainty reliability. Stage 1 remains only if it adds predictive value beyond these methods and simple coverage / support baselines; otherwise simplify or remove it.

## D-020 — Gain-guided intervention is prior art
Status: ACCEPTED AS A RESEARCH CONSTRAINT

GAIN (arXiv:2609.36655; ICLR 2027 under review) estimates source-relative gain for a history-derived prediction correction and chooses a sample-wise intervention strength. Forecasting When TTA Will Fail predicts whether to skip a BN-based batch update. The project must target the incremental benefit of an actual candidate SAM-TTA model update and compare against both concepts; “gain-aware gate” alone is not a contribution.


## D-021 — PEOA-CTA dual reliability is established prior art; Brain Tumor result remains unverified
Status: VERIFIED FROM PINNED PUBLIC CODE / PAPER PREVIEW

At PEOA-CTA revision `33044be`, the official OPTIC code uses entropy + feature-prototype pseudo-label filtering, two trainable PEOA adapters, AdaBN loss, persistent Adam state, and a 64-slot latent memory. It has no candidate-update benefit gate or case-level rollback. The adaptation loss does not use target masks, but the released runner loads masks for metrics and is not an image-only Track B loader. The paper reports a Brain Tumor result, but its public code contains no Brain Tumor path and the accessible article preview does not specify its protocol. Therefore, generic dual reliability / prototype filtering is not novel; PEOA is a signal-level medical comparator, not a like-for-like SAM transaction baseline.


## D-022 — AETTA and TEGDA estimate quality; neither is a candidate-update benefit gate
Status: ACCEPTED AS A RESEARCH CONSTRAINT

AETTA estimates batch-level absolute accuracy of the current adapted classifier and uses stream-level reset rules. TEGDA's ADIC guides feature-bank fusion, teacher EMA, and loss weighting; it does not accept/reject a completed candidate weight update. TEGDA+ adds partial EMA-encoder restoration, not full transaction rollback. Therefore, quality estimation and partial restoration are prior art; the remaining candidate must be evaluated as paired per-case benefit of an actual SAM-TTA update with complete mutable-state restoration.


## D-023 — Structural topology and source-entropy gates are prior art, not candidate-update benefit estimators
Status: ACCEPTED AS A RESEARCH CONSTRAINT

ToCoTTA uses source-classifier topology as a prior, structural monitor, and repair signal; its authors explicitly distinguish this from identifying harmful individual gradient updates and retain optimizer state during restoration. RMemSafe uses frozen-source normalized entropy to gate source anchoring and source-expert agreement, but cannot detect confidently wrong low-entropy sources. These works rule out novelty claims based only on topology monitoring, source-reliability gating, adaptive throttling, or parameter repair. The remaining candidate must be evaluated against the paired effect of an actual candidate SAM-TTA update and a complete state transaction.


## D-024 — COQR's harm target is not paired whole-case benefit
Status: VERIFIED FROM PRIMARY PAPER

The COQR paper uses post-step-1 prediction-fragmentation features to route episodic cases and predicts edited-area harmful accepted area (HA). It explicitly reports no tested signal predicts case-level Dice degradation (AUROC 0.37–0.56), despite stronger HA-harm ranking (AUROC 0.62–0.72). Because HA's denominator depends on the deployed edit set, the paper cannot directly conformally certify deployed HA and instead uses a fixed-denominator surrogate with a 1.7×–4.0× gap. The project target remains paired per-case delta Dice / delta HD95 relative to the current pre-update state. This distinction is testable, not a novelty claim by itself; a matched fragmentation baseline is mandatory.


## D-025 — ReGA and ReDi-FM establish medical reliability and SAM-teacher priors, not candidate-update acceptance
Status: VERIFIED FROM PRIMARY PAPERS AND PINNED CODE

ReGA uses SICE (dropout volume agreement, boundary HD95 consistency, entropy calibration), trusted feature memory, region-level contrastive learning, and SICE-weighted EMA teacher updates; its code pool capacity is 1 while the paper specifies M=10. ReDi-FM uses frozen SAM ViT-H as an external teacher, source-pseudo-label prompts, and a consensus-aware distillation gate, while adapting a ResUNet/SegFormer target. These works establish medical reliability weighting and SAM-guided teacher consensus as prior art. Neither estimates the paired benefit of a completed SAM-TTA model update or performs complete candidate-state commit/rollback.


## D-026 — ReGA is a comparator, not a ready-to-run reproduction artifact
Status: VERIFIED FROM OFFICIAL REPOSITORY TREE

The ReGA README's run path points to ReGA_min/code while the repository contains ReGA_main/code. The README lists source and adapted checkpoint paths, but the public tree contains no corresponding weight files; the default runner also contains hard-coded Windows paths and no pinned dependency manifest. The code feature pool is max=1 versus paper M=10. A reproduction requires obtaining or training the missing source checkpoint, correcting paths, and restoring the paper memory size before interpreting results. Do not treat a failed out-of-box run as a method failure.
