# Supervisor report — research positioning and prototype

**Project:** Evidence-Sufficiency and Calibrated Risk Control for Test-Time Adaptation in Medical Foundation Segmentation Models  
**Date:** [YYYY-MM-DD]  
**Prepared for:** Supervisor  
**Status:** Draft / reviewed / ready for discussion

## 1. Executive summary

[In 5–8 concise lines: problem, closest prior art, provisional gap, proposed solution, code readiness, and the decision requested from the supervisor.]

## 2. Problem definition

- What can go wrong with standard SAM-TTA?
- What is the decision unit?
- Why is aggregate Dice alone insufficient?
- What is the intended operational decision?

## 3. Related work

Use [RELATED_WORK_MATRIX.md](RELATED_WORK_MATRIX.md). For each closest paper, summarize its primary-source evidence, method, setting, labels / calibration, result, limitation, and relation to this project.

### Directly overlapping work

[COQR, AETTA, TEGDA, MORPHEUS]

### Evidence and risk foundations

[Action identifiability, RALC, EATA-C, Monitoring Risks in TTA, CertainTTA]

### Medical continual TTA and SAM-specific work

[SicTTA, PATS, SAM-TTA, other verified work]

## 4. What is already solved?

[Separate established prior art from what the proposed project may still contribute. Avoid claiming that a generic gate, uncertainty score, calibration, or rollback is new.]

## 5. Candidate research gap

[State one narrow, falsifiable claim. Link every clause to the closest comparator. Mark it provisional until primary-source and implementation checks are complete.]

## 6. Proposed method

- Inputs available at decision time:
- Temporary candidate-update procedure:
- Evidence Sufficiency role:
- Calibrated Benefit Prediction role:
- Commit / rollback state:
- Calibration and split assumptions:
- Conditions for removing or simplifying a component:

## 7. Current implementation and prototype

| Component | Implemented? | Verified how? | Remaining limitation |
|---|---|---|---|
| Transaction snapshot / restore | | | |
| SAM-TTA state registry | | | |
| Image-only Track B manifest | | | |
| Single-case runner | | | |
| Evidence thresholds | | | |
| Benefit predictor | | | |
| Calibration | | | |
| Upstream stream integration | | | |

## 8. Demonstration record

| Run | Environment / commit | Prompt provenance | Decision mode | Rollback verified? | Artifacts | Interpretation |
|---|---|---|---|---|---|---|
| | | | | | | |

Clearly label smoke tests, synthetic tests, and research experiments separately.

## 9. Limitations and unresolved risks

[Prior-art overlap, prompt source, data authorization / grouping, calibration sample size, stateful rollback, compute, and metric parity.]

## 10. Questions for the supervisor

1. [Research-gap / novelty decision]
2. [Evidence Sufficiency: retain as hypothesis or simplify?]
3. [Prompt protocol]
4. [Dataset and feasibility-study approval]
5. [Minimum prototype / experiment required before next phase]

## 11. Recommended next step

[One action only, with a measurable completion criterion.]
