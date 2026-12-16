# Supervisor meeting report — SAM-TTA Reliability

**Date:** 2026-12-16  
**Status:** Ready for supervisor discussion; real one-case smoke passed in supplied Kaggle log.  
**Scope:** Latest supervisor request. The earlier five-arm feasibility study remains a later approval gate.

Previous meeting snapshot: [15 December brief at the pre-update revision](https://github.com/MehdiGhouryani/sam-tta-reliability/blob/11f1cdc4dcaa9d415d2bbcc133ebbc9cd712b3e8/docs/MEETING_REPORT.md).

## 1. Executive summary

Standard SAM-TTA can improve mean segmentation scores while harming individual cases. The relevant question is not whether generic reliable TTA is new: existing studies already cover uncertainty-based gating, per-case routing, quality estimation and recovery. We propose investigating whether the **paired local benefit of an actual stateful SAM update** can be predicted without test labels and used to commit or restore the full mutable state. Evidence Sufficiency is optional pending its incremental benefit. The prototype is unit-tested and completed a real pinned-runtime one-case smoke run with forced decisions. We seek the supervisor's decision on this narrowed question, prompt protocol and the later controlled feasibility study.

## 2. Motivation and existing evidence

The archived CVC-ColonDB analysis (three seeds, 266 cases, 15 video groups) reports:

| Metric | Archived result |
|---|---:|
| Source SAM Dice | 86.61 |
| SAM-TTA Dice | 89.12 |
| Mean gain | +2.51 percentage points |
| Negative mean Dice change | 57/266 (21.4%) |
| Worse in all three seeds | 49/266 (18.4%) |

Source: [per-case audit](CVC_PER_CASE_RESULTS.md) and [group audit](CVC_SEQUENCE_GROUP_AUDIT.md). All CVC groups were explored and prompts were derived from GT masks (Track A). These results indicate the motivation, not effectiveness of the proposed controller or an untouched Track B test.

## 3. Closest research and boundaries

Detailed citations, settings, reviewer caveats, official code revisions and other comparators are in the [comparison matrix](RELATED_WORK_MATRIX.md) and [gap analysis](RELATED_WORK_GAP_ANALYSIS.md).

| Method | Existing result / mechanism | Remaining distinction to test |
|---|---|---|
| [COQR](https://arxiv.org/abs/2609.20700) (under review) | Episodic post-probe fragmentation routing. Paper reports HA ranking AUROC 0.62–0.72 vs case Dice degradation 0.37–0.56. Labeled holdout and domain-specific cutoffs; random matched-quota comparison matters. | Paired case Dice/HD95 change from current state, rather than local edited-area harm; continual full-state transaction |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) | CVPR 2024 classification batch absolute-accuracy estimate and model recovery; inspected reset restores model/optimizer, not all mutable state | Paired effect of one actual SAM update |
| [TEGDA](https://doi.org/10.1007/978-3-032-04978-0_60) / [TEGDA+ code](https://github.com/HiLab-git/TEGDAplus) | Dropout agreement/confidence guides medical feature fusion, teacher and loss; extended code adds partial EMA encoder restoration | Candidate-effect estimate and full transactional rollback; extended journal citation unverified |
| [MORPHEUS](https://openreview.net/forum?id=YfyApJH1Rj) | Workshop method selection via predicted post-adaptation performance | Same-case paired benefit and transaction rather than selecting methods |
| [GAIN](https://arxiv.org/abs/2609.36655) (under review) | Source-relative interpolation gain for frozen-model predictions | Actual parameter update rather than output correction |
| [TACT](https://doi.org/10.1109/CVPRF71909.2026.00749) | Temporary per-sample refinement, parameter reset; optimizer and memory can persist | Benefit-based decision with complete restored state |
| [ReGA](https://doi.org/10.1007/978-3-032-38072-2_53) / [PEOA-CTA](https://doi.org/10.1016/j.inffus.2026.104256) | Medical reliability-guided pseudo-label/adaptation weighting | Candidate-update accept/reject; ReGA code assets/parity block reproduction and PEOA brain-tumor protocol unavailable |
| [ReDi-FM](https://doi.org/10.24963/ijcai.2026/140) / [EviATTA](https://arxiv.org/abs/2603.14666) / [PATS](https://github.com/AIPMLab/PATS) | Frozen SAM teacher, active-label SAM adaptation, and prompt refinement respectively | Adapt SAM itself without test masks or active labels; identical independent initial prompts |

Evidence sufficiency, selective restoration and risk calibration are also established by adjacent work (Feature-Space Consistency, action identifiability, EATA-C, RALC, Monitoring Risks, ToCoTTA). HD-TTA refines outputs without model-weight update. See primary-source links and limitations in the matrix; not a systematic-review claim. PEOA's publisher reports relative +6.3% Dice for brain tumors; full protocol remains unavailable. TEGDA+ journal metadata, PATS paper identity and additional source checks remain open.

## 4. Narrow candidate research gap and solution

**Hypothesis:** paired pre/candidate predictions and update dynamics can predict local Dice and boundary-quality changes of actual continual SAM-TTA weight updates, enabling a useful empirical risk–coverage trade-off with full-state commit/rollback relative to simple selection baselines.

1. Freeze an independent prompt and acquire a prediction from the current state.
2. Snapshot student/LoRA/prompt encoder, teacher, Bezier transform, optimizers, scheduler, buffers, gradients, RNG, and counters.
3. Run a temporary standard candidate update; extract only prediction/model/image-derived features.
4. Optional evidence-support check, followed by calibrated paired benefit prediction: lower Dice-gain bound and upper HD95-change bound versus fixed margins.
5. Accept candidate or restore the complete prior state. Score with labels offline, never during online selection.

Training and calibration must use separate independent patient/volume/acquisition groups. No test-driven threshold, feature or model selection. A disjoint split alone does not guarantee exchangeability of a stateful stream. Group-level interval coverage is not conditional risk among accepted cases.

**Falsification:** no meaningful advantage over fragmentation/disagreement/simple quality or matched-random routing at nonzero coverage, no net benefit relative to frozen source, excessive overhead or insufficient calibration evidence defeats or narrows the hypothesis. Remove Gate 1 if it adds no measurable value over benefit-only. See [method and measurable criteria](PROPOSED_METHOD_V1.md#10-falsifiable-decision-criteria-for-supervisor-approval).

## 5. Implementation and run record

| Component | Status |
|---|---|
| Transaction/controller and mutable state registry | Implemented; unit-tested |
| Image-only Track B manifest, loader, coordinate transform | Implemented; schema and unit tests passed |
| Single-case SAM-TTA adapter and forced decisions | Implemented; Kaggle r8 PASS |
| Upstream/config/checkpoint checks and compact smoke audit output | Implemented; unit-tested |
| Evidence thresholds, benefit predictor, project-data calibration | Not trained/fitted |
| Full upstream continual stream and five-arm study | Paused |

| Verification | Result | Meaning |
|---|---|---|
| Local Python 3.12.16 editable install / compile | Passed | Package integrity |
| Unit suite | 133/133 passed | Software contracts, synthetic state tests and new preflight tests |
| Example manifest + CLI | Schema valid; help passed | Example is not a real case |
| Real forced reject / accept | PASS on Tesla T4, 279.7 s total | Both selected predictions match; reject digest matches exactly; accept state digest not recorded |

Reproduce via [meeting demo runbook](MEETING_DEMO_RUNBOOK.md). Run forced reject and accept in separate output directories, with one authorized independent-prompt development image. Examine pre/candidate/selected masks and cases.jsonl; reject must match prior state digest and selected prior prediction. Acceptance checks candidate selection. Forced modes only validate plumbing, not learned decisions.

## 6. Limitations and meeting decisions

- Research distinction is not proven; never claim novelty from a generic gate or rollback.
- One-case captured-state rollback passed; subsequent-case equivalence, accept-state digest and general overhead remain unverified.
- CVC has few independent sequence groups; a three-group calibration split cannot yield finite 90% group-conformal radius. REFUGE test masks / grouping authorization unresolved.
- Dataset metric geometry (especially HD95), source baseline parity and SBCT learning-rate sensitivity remain later checks.
- Decide whether the narrow hypothesis is worthwhile, retain Evidence Sufficiency only as an ablation, agree on independent prompt provenance and choose sufficient authorized groups for the later five-arm feasibility study.

**Recommended next step:** discuss the candidate gap and obtain supervisor approval before the controlled five-arm study. The [r8 summary](../results/meeting_demo_r8_summary.json) is transcribed from the supplied log; raw artifacts were not inspected. The full-image box is smoke-only, and no accuracy was measured.
