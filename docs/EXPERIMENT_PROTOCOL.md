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

**Pinned-source verification:** in SAM-TTA revision `f69bcdb`, `config_brats.py` selects `prompt="box"`, `base_config.py` sets `get_prompt=False`, and `adaptation_samtta.py` passes `bboxes_test` / `gt_masks_test` to `get_prompts`. The `NII_test` loader derives boxes from the test mask; point prompts are also sampled from `gt_masks_test`. Therefore the inspected default box and point paths are both oracle-prompt protocols.

PATS (AIPMLab/PATS) is a relevant prompt-refinement comparator for this track. Its public code starts from shared perturbed boxes generated from ground-truth masks, then refines candidate boxes using its own predictions and predicted IoU. It does not remove the initial oracle-box dependency.

### Track B: prompt-independent

Do not reuse the upstream SAM-TTA test loader: it reads the test mask to build boxes and points. Replace it with an image-only loader and choose a prompt source that does not read the test mask (for example, a documented human-provided prompt or a frozen image-only / SAM self-prompt proposal pipeline). Freeze the target-selection rule and prompt generator before final testing. The current upstream point prompt is also GT-derived and must not be used as a non-oracle substitute. PATS's current shared-box protocol is not a Track B solution by itself.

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

Directly compare candidate signals against the primary-paper prediction-fragmentation features from [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700): component count/change, disagreement ratio/change, and disagreement-region entropy. Evaluate prediction of both HA and paired per-case delta Dice/HD95 separately; the paper reports HA ranking but no useful case-level Dice-degradation prediction. Do not assume a learned evaluator is better than simple disagreement features.

## Phase D — Leakage-safe development

Create disjoint evaluator-training, calibration, and final-test groups. Prefer patient / procedure / volume / acquisition grouping. Freeze:
- prompt protocol and target-selection rule;
- feature definitions;
- evaluator architecture and training recipe;
- calibration method;
- target and harm definitions;
- operating threshold;
- primary metrics and statistical analysis.

**CVC status:** the 266-case CVC archive has already been used across all 15 video sequences for exploratory per-case harm and adaptation-loss screening. It is development evidence only; no subset of it may now be described as an untouched confirmatory test. The frame IDs are mapped to 15 video sequences using the published CVC README; see [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).

**Next confirmatory candidate:** the archived EviATTA notebook loads only REFUGE's 400 Zeiss training + 400 Canon validation cases (`g/n` and `V` filename patterns), not the official 400-case `T` test subset. Obtain the official `T` images and masks, verify subject / paired-eye disjointness, and audit prompt provenance. The pinned SAM-TTA repository has no REFUGE loader, so implement and test one before the five-arm study.

Calibration design must account for the two gates. If the Evidence Sufficiency threshold is tuned on a calibration set and the Benefit Predictor's conformal residual quantile is computed on the same selected cases, selection can invalidate nominal conditional coverage. Prefer separate group-level calibration roles or a pre-specified cross-fitting / joint calibration procedure. Report the number of independent calibration groups; do not claim precise 90% risk control from only a handful of groups.

If the dataset is too small for a reliable three-way split, use a pre-declared grouped cross-validation / nested development design and retain an untouched final test group if feasible. Any CVC grouped-CV result is exploratory because the full CVC cohort has already been examined. Explain limitations.

## Phase E — Required initial five-arm feasibility experiment

The first feasibility experiment must preserve the five arms explicitly requested by the professor:

1. **Source SAM:** no test-time adaptation.
2. **Standard SAM-TTA:** accept updates according to the baseline protocol.
3. **Evidence Sufficiency only:** use the evidence-sufficiency gate without calibrated benefit prediction.
4. **Calibrated Benefit Prediction only:** use calibrated benefit / risk prediction without the evidence-sufficiency gate.
5. **Full method:** combine Evidence Sufficiency and Calibrated Benefit Prediction.

The component-only arms are required to measure incremental contribution. Do not reclassify this five-arm experiment as an optional ablation or replace it with a different comparator list. The Evidence Sufficiency component may be removed after the experiment if it does not provide meaningful added value.

The required outcomes are:
- harmful updates prevented;
- useful updates retained;
- update acceptance rate / coverage;
- net segmentation improvement;
- risk calibration;
- computational cost / overhead.

The initial pilot should use **REFUGE or CVC-ColonDB**, after auditing data grouping and prompt provenance. The four dataset candidates named in the supervisor discussion are Pancreas MRI, FHPsAOP, REFUGE, and CVC-ColonDB; the first feasibility run does not need to include all four.

### Additional research comparators

The following are additional comparisons proposed in the repository's literature review. They strengthen the scientific evaluation but do not replace the five required arms:

- **Prediction-fragmentation / COQR-style router:** implement or reproduce the closest available case-level selective baseline under a compatible prompt and adaptation protocol.
- **Simple disagreement gate:** pre-specified thresholds on mask disagreement / predicted IoU.
- **No-update / rollback control:** explicitly deploy the source state.
- **Random matched-quota selection:** compare against the same update / rollback quota.
- **PATS prompt refinement:** include only in Track A, using the same shared initial boxes and seeds; report its prompt-selection / adaptation effects separately from a pure reliability router.
- **SicTTA:** external continual medical-segmentation TTA baseline if its source model, data, and prompt protocol can be matched.
- **CertainTTA / uncertainty-guided stopping:** compare uncertainty signals or stopping policies where their model and longitudinal-data assumptions are compatible.
- **Parameter-frozen multi-view ensemble:** a strong inference-only reference to test whether adaptation is needed at all.

For COQR, report the actual deployed medical fixed-depth-per-bucket behavior, not the vacuous medical stop-condition branch noted in its supplement. Match rollback / update quotas. Report harmful accepted area (HA) only as an offline, ground-truth-dependent metric; never use it as a feature or online decision.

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
