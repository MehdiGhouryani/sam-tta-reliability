# Proposed method v1 — evidence support and calibrated update benefit

**Status: provisional design hypothesis for the supervisor discussion; not validated or claimed as novel.** The current deliverable sequence is defined in [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md).

## 1. Objective

For each incoming image in a stateful SAM-TTA stream, decide whether to commit the candidate adaptation update or restore the complete pre-case state. The decision must use only image-derived / model-derived evidence available at test time. The target mask is used only to create training and calibration targets on their permitted partitions and to score the final experiment offline.

For a stateful stream, the controller must predict the incremental effect of the candidate update relative to the state it would replace:

- `delta_dice_local_i = Dice(candidate_i, GT_i) - Dice(pre_update_i, GT_i)`; positive is beneficial.
- `delta_hd95_local_i = HD95(candidate_i, GT_i) - HD95(pre_update_i, GT_i)`; negative is beneficial.

Also report cumulative quality relative to frozen source SAM, but do not use that source-relative quantity as the rollback target after earlier updates have been committed. The first case may have the source model as its pre-update state; later cases generally do not.

Both target types are offline labels only. Neither is an online feature. See [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md).

## 2. Input and protocol gate

Before reliability control, freeze one prompt source shared by all methods.

- **Track A — oracle-box reproduction:** retain the archived GT-derived box protocol for paper-faithful reproduction only.
- **Track B — prompt-independent:** use a train-only prompt proposer or documented human prompt. The test mask must not generate the test prompt. The prompt source, target-selection policy, and prompt-quality acceptance criteria are frozen before test evaluation.

PATS's public protocol starts from mask-derived perturbed boxes, so it is a Track A comparator unless a genuinely independent initial prompt is substituted.

## 3. Candidate feature vector (test-time, no GT)

Candidate features are grouped by what they measure. Each feature must be computed and logged before the accept/reject decision.

### A. Prediction quality / uncertainty
- SAM predicted-IoU score before and after the candidate update.
- MC-dropout prediction disagreement / variance where supported.
- Entropy and confidence summaries, including disagreement-region entropy.

### B. Source–candidate disagreement
- Pixel disagreement ratio between source SAM and candidate SAM-TTA.
- Connected-component count, size distribution, and fragmentation change.
- Boundary displacement / contour consistency.

### C. Evidence stability
- Output sensitivity under small, pre-specified prompt perturbations.
- Output stability under weak, label-free image perturbations.
- KNN / embedding distance to the permitted training-reference feature bank.

### D. Adaptation dynamics
- Current-step IoU / Dice / entropy / total losses.
- Gradient norm and update magnitude.
- Candidate trajectory deltas across adaptation steps.
- Student–anchor disagreement.

The archived SAM-TTA code computes `loss_iou = 1 - mean(pred_iou_predictions)` before the current optimizer step. This is a possible online signal, but its CVC AUROC screen is exploratory and the GT-derived prompt limits that run.

No feature may read target masks, offline Dice / HD95, HA, or any target-label-derived quantity.

## 4. Two-stage decision

### Stage 1 — Evidence Sufficiency

Purpose: reject a candidate when its unlabeled evidence lies outside the support region represented by the permitted training / support-calibration groups.

Candidate design:
1. Build a frozen reference feature representation using training groups.
2. Extract support distance, prediction uncertainty, and prompt-perturbation stability from the temporary candidate trial.
3. Apply limits fixed on a separate support-calibration partition.
4. If evidence is insufficient, restore the complete pre-case state.

The Stage 1 threshold logic is implemented as a transparent policy interface in `src/samtta_reliability/decision.py`; threshold fitting is not implemented yet. This is an operational support / applicability-domain check, not a claim that OOD detection or evidence identifiability is new. Remove it if it adds no value over Stage 2 alone.

### Stage 2 — Calibrated Benefit Prediction

Purpose: estimate the incremental benefit of retaining the candidate update relative to the current pre-update state, not merely its absolute quality or its difference from the original source model.

Candidate design:
1. Train a small evaluator on training groups using offline `delta_dice_local` and `delta_hd95_local` targets.
2. Fit the predictor using only unlabeled pre-update / candidate features.
3. Calibrate prediction intervals on separate benefit-calibration groups, after the Stage 1 support rule is frozen.
4. Accept only if the calibrated lower bound on Dice benefit exceeds a pre-specified margin and the calibrated upper bound on HD95 change stays below its harm margin. Otherwise restore the complete pre-case state.

The exact interval method, group-level coverage target, and margins must be frozen before final-test labels are examined. A nominal conformal guarantee is not credible if calibration treats correlated frames as independent or if the calibration sample contains only a few independent sequences. The two calibration roles must not be conflated without a pre-specified joint calibration argument.

## 5. Transactional state handling

The pinned SAM-TTA implementation is stateful across the stream. A rejected candidate must restore all state that can affect later cases, including:

- SAM student / LoRA and prompt-encoder parameters and buffers;
- anchor / EMA teacher parameters and buffers;
- learnable Bezier transform parameters;
- main optimizer moments and learning rate;
- Bezier optimizer moments;
- scheduler state;
- running `w_max` and any running loss / adaptation counters;
- RNG states if any stochastic operation is used;
- model train/eval mode and stream position.

A rollback that restores only model weights is insufficient. The generic snapshot / restore primitives now exist in `src/samtta_reliability/transaction.py` and are used by the single-case adapter in `src/samtta_reliability/runner.py`. The upstream `train_sam` stream loop is not yet replaced, and real Fabric rollback remains unverified. Measure snapshot / candidate / restore runtime and memory overhead. See [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md).

## 6. Required five arms

1. Source SAM.
2. Standard SAM-TTA.
3. Evidence Sufficiency only.
4. Calibrated Benefit Prediction only.
5. Full method (both stages).

Additional comparisons: COQR fragmentation router; GAIN-style source-relative prediction correction; Forecasting-style pre-update gate where BN-compatible; Feature-Space early-stop; TACT temporary refinement; EviATTA only as an active-label comparator; AETTA / TEGDA / ReGA / PEOA reliability baselines; simple disagreement / predicted-IoU threshold; random matched-coverage routing; and no-adaptation. PATS is a prompt-refinement comparator only under a shared Track A oracle-box protocol.

## 7. Evaluation

Report both global quality and local update effects:

- Dice, HD95, paired `delta_dice` / `delta_hd95`;
- harmful updates prevented and harmful updates accepted;
- useful updates retained and useful updates rejected;
- acceptance / rollback coverage;
- risk–coverage curve and calibrated interval coverage;
- reliability diagrams / calibration error;
- HA as an offline, GT-dependent local-edit outcome only;
- runtime, memory, extra forward/backward passes, and rollback overhead.

A zero harmful-accepted rate achieved by rejecting every update is not success. Always report coverage and retained useful updates beside harm.

## 8. Current evidence and constraints

- Archived CVC baseline: 266 official cases, 3 seeds; mean Dice rises from 86.61 to 89.12, while 57/266 cases have negative mean Dice change and 49/266 worsen in all three seeds.
- All 266 frames map to 15 documented video sequences. Use sequence ID as the grouping cluster; patient IDs are not separately verified.
- The entire CVC cohort has already been explored, so it is development evidence, not an untouched confirmatory test.
- The archived prompt is GT-derived oracle box. Track B is not yet implemented. The pinned upstream loaders also construct box / point prompts from test GT and derive instance counts from test masks; the Track B inference loader must remove these paths entirely.
- The ZIP has step-loss logs but no prediction masks. Re-run / instrument the pipeline to export unlabeled features before decision and prediction masks or derived fragmentation features.
- Direct prior art also includes GAIN (source-relative prediction gain), Forecasting When TTA Will Fail (pre-update skip gate), Feature-Space Consistency (two-stage evidence gate), TACT (temporary per-sample parameter reset), EviATTA (evidential active medical-SAM TTA), Reliability-Gated TTA, ToCoTTA (topology prior/monitor/repair), RMemSafe (source-reliability gate), HD-TTA, ReGA, ReDi-FM, and PEOA-CTA, in addition to COQR, AETTA, TEGDA/TEGDA+, MORPHEUS, RALC, and TTA action-identifiability. The two-stage combination is not itself a novelty claim.

## 9. Go / no-go logic

Proceed only if:
1. Track B prompt generation is frozen and shared across arms;
2. the evaluator's paired benefit prediction generalizes across independent groups;
3. Stage 1 adds measurable value over Stage 2 and direct routing baselines;
4. calibrated bounds achieve the pre-specified risk target at useful coverage;
5. full state rollback is exact and computationally feasible.

If any component fails, simplify the method and report the negative result.


## Prior-art constraint added after the third search pass

The following components are already explicit in recent work:
- **Evidence sufficiency / early termination:** Feature-Space Consistency (IJCNN 2026).
- **Source-relative gain / intervention strength:** GAIN (ICLR 2027 under review), but for prediction correction from target statistics rather than model-weight updates.
- **Pre-update skip gate:** Forecasting When TTA Will Fail (ICLR 2027 under review), but BN-specific and batch-level.
- **Temporary per-sample update / reset:** TACT (CVPR Findings 2026), without a benefit-based accept/reject gate.
- **Evidential uncertainty for medical SAM:** EviATTA, but with sparse test annotations and GT-derived initial boxes.

Therefore Stage 1 is optional: retain Evidence Sufficiency only if it adds measurable value beyond these signals and a simple support/coverage baseline. Stage 2 must predict the benefit of an **actual candidate SAM-TTA model update**, not merely the value of a prediction correction. Full state rollback must include optimizer moments and persistent memory, not only model weights.

## 10. Falsifiable decision criteria for supervisor approval

**Candidate hypothesis:** information from paired pre-update and candidate SAM-TTA predictions and update dynamics can distinguish beneficial from harmful actual model updates relative to the current stream state, sufficiently to improve the empirical risk–coverage trade-off of complete commit/rollback over simple controllers. This is a testable objective, not a first-ever claim.

| Question | Pre-specified later comparison | Disconfirming outcome |
|---|---|---|
| Can the evidence rank actual paired benefit? | Held-out independent-group sign-of-local-Dice-change AUROC plus paired Dice/HD95 prediction error against fragmentation, predicted-IoU/disagreement and absolute-quality estimates | No improvement over simple baselines; no meaningful ranking beyond chance |
| Does accepting updates improve safety at useful coverage? | Compare harmful-accepted fraction among accepted cases, useful-retained fraction among useful trials, net Dice/HD95 and runtime at the same nonzero acceptance quotas (proposed 25/50/75%) with random matched-quota, COQR-style, standard adaptation and frozen source | No reliable gain over matched-quota controls, or worse segmentation/compute without a defensible trade-off; reject-all is trivial |
| Does support gating add value? | Full versus benefit-only and evidence-only; compare matched coverage, compute and group-paired intervals | No reproducible incremental improvement: remove Gate 1 |
| Does rollback work? | Forced reject vs no-trial control, full state digest and subsequent prediction; force accept and verify candidate selection | Any unexplained state or subsequent output mismatch: no deployment claim |
| Is a risk bound valid? | Frozen group calibration, joint metric coverage and risk–coverage on untouched groups | Too few groups, exchangeability failure, closed-loop shift, or poor empirical coverage: report descriptive results only |

These operating points and failure conditions are proposed for the meeting, not tuned on CVC or approved thresholds. Final statistical margins, seeds, resampling units, and sample-size targets must be fixed with supervisor approval before any held-out evaluation. Simultaneous group interval coverage is not conditional risk among selected updates; stateful cross-group adaptation may invalidate group exchangeability even with disjoint images. Evaluate under an explicit group-reset or pre-specified independent-stream protocol, or justify the sequential statistical assumptions; never equate nominal coverage with clinical safety.
