# Experiment protocol

## Phase A — Establish whether the problem exists

Before implementing the proposed controller, compare the frozen source SAM and standard SAM-TTA on the same CVC cases.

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

Define neutral bands and clinically / technically meaningful harm thresholds on development data before final test evaluation. Do not label tiny numerical fluctuations as meaningful harm without a pre-specified rule.

## Phase B — Audit candidate unlabeled signals

For each case, collect only signals available without its ground-truth mask at test time, for example:
- source-model uncertainty;
- adapted-model uncertainty;
- source-versus-adapted mask disagreement;
- sensitivity to controlled prompt perturbations;
- embedding distance / KNN score against the permitted reference partition;
- adaptation loss and update magnitude, if available online.

The ground-truth delta metric may be used as a development target for analysis, but must not enter the online feature vector or final-test decision.

Assess association, ranking quality, calibration, and stability across seeds. Avoid selecting signals based on final-test labels.

## Phase C — Leakage-safe development

Create disjoint evaluator-training, calibration, and final-test groups. Prefer patient / volume / acquisition grouping. Freeze:
- feature definitions;
- evaluator architecture;
- training recipe;
- calibration method;
- target and harm definition;
- operating threshold;
- primary metrics and statistical analysis.

If the dataset is too small to support a reliable three-way split, use a pre-declared grouped cross-validation / nested development design and keep a final untouched test group if feasible. Explain limitations.

## Phase D — Five required arms

1. **Source SAM:** no adaptation.
2. **Standard SAM-TTA:** adaptation accepted according to the baseline protocol.
3. **Evidence-only:** accept / reject using Gate 1 only.
4. **Benefit-prediction-only:** accept / reject using Gate 2 only.
5. **Full method:** Gate 1 followed by Gate 2.

Add a direct selective-adaptation comparator when a faithful implementation and compatible input protocol are available. Do not claim a comparison if its prompt, data, or adaptation protocol differs materially.

## Phase E — Transactional adaptation and rollback

The trial update must be isolated from the committed state. A rejected update must restore all mutable state:
- model parameters and buffers;
- optimizer moments;
- scheduler state;
- replay buffer;
- normalization / running statistics;
- counters and stream state that affect future updates.

Write a unit test that deliberately triggers rejection and verifies bytewise / tensorwise equivalence of the restored state to the pre-trial snapshot.

## Primary evaluation metrics

- mean and median Dice / HD95;
- paired `delta_dice` and `delta_hd95`;
- harmful-update prevention rate;
- harmful updates accepted;
- useful-update retention rate;
- useful updates rejected;
- acceptance coverage;
- risk-coverage curve;
- calibration / reliability plot and interval coverage;
- runtime per case and total overhead;
- peak memory.

Use the exact same cases and prompt protocol across all arms.

## Statistical analysis

- Use paired per-case comparisons.
- Report confidence intervals for means and proportions.
- Account for repeated seeds and stream-order dependence.
- Use patient / volume-level bootstrap resampling where the grouping structure supports it.
- Report effect sizes, not only p-values.
- Pre-register / commit the primary analysis before evaluating final-test labels.

## Go / no-go decision

Proceed to full controller implementation only if:
1. the CVC prompt protocol can be made independent of test labels;
2. the frozen baseline is reproducible enough for paired analysis;
3. a non-trivial harmful-update problem is observed under a pre-specified definition;
4. unlabeled signals show development-set predictive value;
5. the proposed method has a fair, leakage-free evaluation design.

If Gate 1 does not add value over Gate 2 alone, remove it. If benefit prediction is unreliable, report that and simplify the proposal rather than overclaiming.
