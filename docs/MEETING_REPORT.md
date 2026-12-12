# Supervisor meeting brief — draft

## Project objective

Investigate whether harmful per-case updates occur during SAM-TTA on medical image segmentation and whether an unlabeled controller can prevent those updates without rejecting too many useful updates.

## Proposed approach

A two-stage controller is being considered:

1. Evidence Sufficiency: reject cases whose unlabeled signals fall outside a validated evidence region.
2. Calibrated Benefit/Risk Prediction: estimate the change in segmentation quality relative to source SAM and accept an update only when a pre-defined calibrated criterion is met.

The method is a hypothesis, not a finalized contribution. Gate 1 will be removed if it does not add measurable value.

## What the existing archive tells us

- CVC-ColonDB archived run: 266 official pairs; source-only native Dice 86.61; SAM-TTA native Dice 89.13 ± 0.16 over three seeds.
- The CVC notebook reports a separate padded metric path; its HD95 is not directly interchangeable with native 2-D HD95.
- The Pancreas archived CSV-order run reports 258/1,000 cases with lower Dice after SAM-TTA despite an aggregate Dice gain.
- Existing EviATTA code uses ground-truth-derived boxes and annotated GT pixels; those runs need protocol changes before being used as strict unlabeled TTA evidence.

All figures are archived notebook outputs, not yet freshly reproduced in this repository.

## First experiment

Before implementing a controller:
1. Verify CVC prompt provenance and data independence.
2. Reproduce the source SAM and SAM-TTA baseline on the same frozen stream.
3. Export per-case paired Dice / HD95.
4. Quantify the rate and severity of harmful updates.
5. Test whether candidate unlabeled signals can predict harm on development data.

## Planned comparison

Source SAM; standard SAM-TTA; Evidence-only; Benefit-prediction-only; Full method. A direct published selective-adaptation baseline will be added if its protocol can be matched fairly.

## Decisions requested

- Confirm CVC-ColonDB as the first feasibility dataset, subject to prompt-provenance audit.
- Confirm whether the study should prioritize per-case rollback or also consider partial / local update acceptance.
- Confirm the desired primary harm definition and clinically meaningful Dice degradation threshold before final-test analysis.
