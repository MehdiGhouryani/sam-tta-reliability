# Research decision log

## D-001 — Initial feasibility dataset
Status: PROVISIONAL

Use CVC-ColonDB as the first feasibility candidate, following the supervisor's recommendation. Do not treat it as an approved strict test until box-prompt provenance and case independence are verified.

## D-002 — No test-label access
Status: ACCEPTED

The final-test controller must not access ground-truth masks. This includes prompt construction, feature extraction, adaptation selection, calibration, threshold tuning, and model selection.

## D-003 — Three disjoint data roles
Status: ACCEPTED

Use evaluator training, calibration, and final testing as separate data roles. Split by patient / volume / acquisition group where identifiers permit.

## D-004 — Preserve the five experimental arms
Status: ACCEPTED

Compare Source SAM, standard SAM-TTA, Evidence-only, Benefit-prediction-only, and the full method. Add direct published comparators only when protocol parity is defensible.

## D-005 — Gate 1 is optional
Status: ACCEPTED

Do not retain Evidence Sufficiency merely because it appears in the initial proposal. Its incremental value over Gate 2 must be demonstrated.

## D-006 — Metrics must be definition-matched
Status: ACCEPTED

Keep native 2-D and repository-compatible padded metric calculations separate. Do not compare HD95 values calculated on different geometries / dimensional conventions.

## D-007 — Preserve original baselines
Status: ACCEPTED

Do not edit original notebooks in place. Keep pristine snapshots and implement new logic in separate modules / notebooks.

## Open questions

- Does the existing CVC box prompt use the ground-truth mask?
- Are CVC cases independent at patient / acquisition level?
- Can the existing baseline produce aligned per-case source and post-update predictions?
- What is the exact SAM checkpoint and upstream source commit used in each archived notebook?
- What are the licensing / citation conditions for each dataset and upstream implementation?
- Which selective-adaptation paper is the closest valid comparator after primary-source review?
- Is there enough development data for separate evaluator training, calibration, and final test without leakage?
