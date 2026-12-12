# Experiment protocol

## Phase A — Establish whether the problem exists

Start with the archived CVC-ColonDB source SAM and standard SAM-TTA runs. The first analysis is a paired, per-image audit, not a controller experiment.

For case i:

`delta_dice_i = dice_tta_i - dice_source_i`

`delta_hd95_i = hd95_tta_i - hd95_source_i`

For Dice, a negative delta indicates degradation. For HD95, a positive delta indicates degradation.

Report:
- fraction with `delta_dice < 0`;
- fraction with `delta_dice > 0`;
- fraction within a pre-defined neutral band;
- magnitude and tail of Dice degradation;
- corresponding HD95 changes;
- joint Dice / HD95 outcomes;
- per-seed and pooled distributions;
- paired confidence intervals and statistical tests.

Define neutral bands and meaningful harm thresholds on development data before final-test evaluation. Do not treat tiny numerical fluctuations as meaningful harm without a pre-specified rule.

## Phase B — Freeze prompt protocol

Keep two protocols distinct.

### Track A: paper-faithful oracle boxes

Use the same ground-truth-derived bounding boxes for all methods, as specified by the SAM-TTA paper. Label every result `oracle_box`. This tests reliability conditional on an oracle target-location prompt; it is not fully annotation-free end-to-end inference.

PATS (AIPMLab/PATS) is a relevant prompt-refinement comparator for this track. Its public code starts from shared perturbed boxes generated from ground-truth masks, then refines candidate boxes using its own predictions and predicted IoU. It does not remove the initial oracle-box dependency.

### Track B: prompt-independent

Choose a prompt source that does not read the test mask (for example, a documented human-provided prompt or a frozen image-only / SAM self-prompt proposal pipeline). Freeze the target-selection rule and prompt generator before final testing. The current upstream point prompt is also GT-derived and must not be used as a non-oracle substitute. PATS's current shared-box protocol is not a Track B solution by itself.

All methods within a track must receive identical prompts. Never compare Track A and Track B scores as a direct method improvement.

## Phase C — Audit candidate unlabeled signals

For each case, collect only signals available without its ground-truth mask at decision time, for example:
- source-model uncertainty / predicted IoU;
- adapted-model uncertainty / predicted IoU;
- source-versus-adapted mask disagreement;
- connected-component fragmentation and disagreement ratio;
- sensitivity to controlled prompt perturbations;
- embedding distance / KNN score against the permitted reference partition;
- adaptation loss, gradient norm, update magnitude, and trajectory features if available online.

The paired ground-truth `delta_dice` / `delta_hd95` may be used as a development target for analysis and evaluator training, but must not enter the online feature vector or final-test decision.

Directly compare candidate signals against prediction-fragmentation statistics from [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700). Do not assume a learned evaluator is better than simple disagreement features.

## Phase D — Leakage-safe development

Create disjoint evaluator-training, calibration, and final-test groups. Prefer patient / procedure / volume / acquisition grouping. Freeze:
- prompt protocol and target-selection rule;
- feature definitions;
- evaluator architecture and training recipe;
- calibration method;
- target and harm definitions;
- operating threshold;
- primary metrics and statistical analysis.

If the dataset is too small for a reliable three-way split, use a pre-declared grouped cross-validation / nested development design and retain an untouched final test group if feasible. Explain limitations.

## Phase E — Evaluation arms

Minimum arms for the first feasibility comparison:

1. **Source SAM:** no adaptation.
2. **Standard SAM-TTA:** accept the update according to the baseline protocol.
3. **Prediction-fragmentation router:** implement / reproduce the closest available case-level selective baseline under a compatible prompt and adaptation protocol.
4. **Simple disagreement gate:** pre-specified thresholds on mask disagreement / predicted IoU.
5. **Proposed evaluator:** predict paired `delta_dice` and / or `delta_hd95`, then apply the frozen calibrated decision rule.
6. **No-update / rollback control:** explicitly deploy the source state.
7. **PATS prompt refinement:** include only in Track A, using the same shared initial boxes and seeds; report its prompt-selection / adaptation effects separately from a pure reliability router.

For the COQR comparison, report the actual deployed medical fixed-depth-per-bucket behavior, not the vacuous medical stop-condition branch noted in its supplement. Match rollback / update quotas and include random matched-quota selection. Report harmful accepted area (HA) only as an offline, ground-truth-dependent metric; never use it as a feature or online decision.

Only after these comparisons should an additional evidence-sufficiency gate be tested. The original five-arm design (Evidence-only, Benefit-prediction-only, Full method) remains an ablation plan, not a requirement to keep both components.

A direct RALC-style local adoption comparator is relevant only if the method adopts parts of a mask rather than accepting or rejecting a whole case, and if its assumptions can be matched.

## Phase F — Transactional adaptation and rollback

The SAM-TTA implementation is stateful across its stream: student / LoRA parameters, prompt encoder, SBCT variables, anchor / EMA teacher, optimizer moments, scheduler, and running loss weights persist. A rejected update must restore the complete pre-trial state, not only model weights.

Write tests that deliberately trigger rejection and verify exact restoration of:
- model parameters and buffers;
- EMA / teacher parameters;
- optimizer moments;
- scheduler state;
- SBCT / prompt state;
- running maxima and adaptation counters;
- replay / memory state if later introduced;
- stream position and any mutable state affecting future cases.

The controller must specify whether it evaluates a candidate update by snapshotting, branching, or replaying. Runtime overhead must include this procedure.

## Primary evaluation metrics

- mean and median Dice / HD95;
- paired `delta_dice` and `delta_hd95`;
- fraction and severity of per-case degradation;
- harmful-update prevention and harmful updates accepted;
- useful-update retention and useful updates rejected;
- acceptance / rollback coverage;
- risk–coverage curve;
- calibration / reliability plot and interval coverage;
- prediction-fragmentation signals and HA (with HA explicitly separated as an offline local-edit metric);
- runtime per case, memory, and extra forward / backward passes.

Report global Dice / HD95 and local HA separately; they measure different failure modes. HA=0 by rollback is not a meaningful success unless coverage and retained accuracy are also reported.

## Statistical analysis

- Use paired per-case comparisons.
- Report confidence intervals for means and proportions.
- Account for repeated seeds and stream-order dependence.
- Use patient / procedure / volume-level bootstrap resampling where grouping supports it.
- Report effect sizes, not only p-values.
- Pre-register / commit the primary analysis before final-test labels are evaluated.

## Go / no-go decision

Proceed to a full controller implementation only if:
1. the prompt protocol is frozen and its oracle status is explicit;
2. the baseline is reproducible enough for paired analysis;
3. a meaningful per-case harm problem is observed under a pre-specified definition;
4. candidate unlabeled signals predict the intended target on development data;
5. the proposed method adds value over fragmentation / disagreement and no-adaptation baselines;
6. calibration and rollback are leakage-safe and computationally defensible.

If the learned evaluator does not outperform simple signals, simplify. If a non-oracle prompt protocol cannot be made reliable, report the oracle-prompt scope honestly rather than overclaiming deployment readiness.
