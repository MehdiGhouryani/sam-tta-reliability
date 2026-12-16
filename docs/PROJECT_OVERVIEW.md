# Project overview

## Working title

**Evidence-Sufficiency and Calibrated Risk Control for Test-Time Adaptation in Medical Foundation Segmentation Models**

Repository name: `sam-tta-reliability`.

## Problem statement

Test-time adaptation can improve average segmentation performance while harming individual cases. A controller should therefore evaluate whether an adaptation update should be retained for a particular case, rather than assuming that every update is beneficial.

The primary research question is:

> Can a controller using only information available at test time prevent harmful SAM-TTA updates while retaining useful updates, with measurable calibration and acceptable computational overhead?

## Candidate method

The current proposal contains two separable components; Gate 1 is optional pending its incremental value.

### Gate 1 — Evidence sufficiency

Estimate whether the unlabeled evidence for a case is sufficiently reliable and lies within a validated operating region. Candidate signals include:

- uncertainty of the pre- and post-adaptation predictions;
- disagreement between the current pre-update and candidate SAM predictions;
- prediction sensitivity to small, controlled prompt perturbations;
- distance to the evaluator/calibration feature distribution, e.g. a KNN score.

The exact signal set must be selected on development data only.

### Gate 2 — Calibrated benefit/risk prediction

A small evaluator, trained on a permitted labeled development partition, predicts the per-case change in segmentation quality relative to the current pre-update state. The target can initially be `delta_dice = dice_candidate - dice_pre_update`; HD95 change may be a secondary target.

A calibrated lower prediction bound or another pre-specified risk-control rule may govern acceptance. The calibration method, coverage target, and decision threshold must be fixed before final testing.

### Transactional update

The adaptation update must be evaluated as a trial. If rejected, restore the complete pre-update state, not just model parameters. This includes optimizer state, scheduler state, replay memory, running statistics, prompt state, and any other mutable adaptation state.

## Scientific hypotheses

- H1: harmful per-case SAM-TTA updates occur at a rate that is practically relevant on the chosen benchmark.
- H2: unlabeled signals contain information about whether an update is harmful.
- H3: a calibrated benefit/risk predictor improves the trade-off between harmful-update prevention and useful-update retention.
- H4: the evidence-sufficiency gate adds measurable value beyond the predictor-only controller.

Each hypothesis can be rejected. If H1 is not supported, or if Gate 1 adds no value, the method should be simplified.

## Evaluation arms

1. Source SAM (no adaptation).
2. Standard SAM-TTA.
3. Evidence-sufficiency gate only.
4. Calibrated benefit/risk predictor only.
5. Full two-stage controller.
6. Relevant published selective-adaptation baseline(s), where a faithful and fair implementation is feasible.

All arms must share the same cases, prompts, preprocessing, model initialization, stream order, and evaluation definitions.

## Data partitions

Three logically independent partitions are required:

- evaluator training;
- calibration / threshold selection;
- final test.

Split by patient, volume, or acquisition group where identifiers permit. If the benchmark lacks such identifiers, document the limitation and use the strongest available grouping unit. The final-test labels must not influence training, calibration, threshold selection, model selection, or online decisions.

## Success criteria

Do not define success only as higher mean Dice. Report:

- per-case `delta_dice` and `delta_hd95`;
- harmful updates prevented;
- harmful updates accepted;
- useful updates retained;
- useful updates rejected;
- acceptance coverage;
- risk versus empirical error / calibration;
- confidence intervals and paired statistical comparisons;
- runtime, memory, and added inference cost.

The primary operating point and acceptable trade-offs must be declared before final test evaluation.
