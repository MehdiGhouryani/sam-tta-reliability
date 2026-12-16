# Related-work comparison matrix

> Compact evidence map for the supervisor discussion. This consolidates the first-pass screening in [Literature review](LITERATURE_REVIEW.md) and [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md); it is not a completed systematic review. Verify current versions, supplements, venue status, and official implementations before finalizing claims.

## Highest-priority overlap

| Work | Setting and unit | Main mechanism | What it already covers | Limitation / distinction to test | Relation |
|---|---|---|---|---|---|
| [Should This Case Be Adapted? / COQR](https://arxiv.org/abs/2609.20700) | Episodic TTA; per-case routing | Prediction-fragmentation statistics, calibrated holdout thresholds, rollback / curtailed adaptation | Case-level keep / revert decisions using unlabeled predictions | Reported signals are weak for global case-level Dice degradation (AUROC 0.37–0.56); HA is a local-edit metric; matched-quota results show ranking may not beat random. Does not establish stateful SAM-TTA rollback. | **Direct comparator; strongest overlap** |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) | TTA; adapted-model quality / recovery | Estimates accuracy from prediction disagreement across dropout inferences; includes recovery after estimated degradation | Label-free post-adaptation accuracy estimation and model recovery | Main evidence is not a paired per-case medical-segmentation benefit estimate for a stateful SAM-TTA update. Compare the same signal family, not only the framing. | **Direct conceptual comparator** |
| [TEGDA](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) · [code](https://github.com/HiLab-git/TEGDA) | Continual medical segmentation; online quality estimate | ADIC: dropout agreement adjusted by confidence; guides feature fusion, teacher updates, and loss weighting | Label-free segmentation-quality estimation used to regulate medical TTA | It guides adaptation dynamics rather than explicitly predicting paired benefit of a completed candidate update and committing / rolling back the whole state. Compare ADIC directly. | **Direct medical comparator** |
| [MORPHEUS](https://openreview.net/forum?id=YfyApJH1Rj) | Mainly target-batch / classification-style TTA; method selection | Source entropy and neural-collapse embedding geometry predict post-adaptation accuracy / choose TTA method | Prediction of post-adaptation quality from unlabeled evidence | Different task and decision unit; not per-case transactional rollback of a completed SAM-TTA update. | **Direct conceptual comparator** |
| [When Is TTA Identifiable from Unlabeled Evidence?](https://arxiv.org/abs/2609.11235) | Theory of TTA action selection; evidence channel | Formalizes oracle-action identifiability and ambiguity between deployment worlds | The general requirement that unlabeled evidence must be sufficient to identify an action | General Evidence Sufficiency is not new. A SAM-TTA support gate must add a concrete, measurable case-conditional test beyond a generic KNN / OOD threshold. | **Direct conceptual overlap** |

## Calibration, risk, and uncertainty

| Work | Setting and unit | Main mechanism | What it already covers | Limitation / distinction to test | Relation |
|---|---|---|---|---|---|
| [RALC](https://arxiv.org/abs/2611.28122) | Segmentation; local pixel / cell adoption | Nested local changes with calibration-derived expected error budget | Calibrated risk-controlled adoption of segmentation changes | Road-scene and local-edit setting; not automatically comparable to whole-case SAM-TTA rollback. Check exchangeability and calibration sample requirements. | **Adjacent / possible comparator** |
| [EATA-C](https://doi.org/10.1109/TPAMI.2025.3560696) | TTA objective and sample selection | Calibrated uncertainty objective, reliable-sample selection, anti-forgetting | Calibration and uncertainty-aware TTA | Changes adaptation objective; not a post-update paired-benefit controller. | **Conceptual overlap** |
| [CertainTTA](https://doi.org/10.1016/j.inffus.2025.103300) | Medical segmentation TTA; prediction uncertainty | Probabilistic source model and predictive-posterior uncertainty | Uncertainty estimation for medical TTA | Uncertainty alone does not establish incremental update benefit or safe commit / rollback. | **Conceptual overlap** |
| [Monitoring Risks in TTA](https://proceedings.neurips.cc/paper_files/paper/2025/hash/746960ad49ddb47248970a0e1404230c-Abstract-Conference.html) | TTA stream; sequential risk | Confidence-sequence risk monitoring and stream-level alerts | Calibrated monitoring under changing test-time conditions | Stream-level alerting is not the same as a per-case counterfactual update decision. | **Statistical comparator** |
| [Uncertainty-guided test-time optimization for longitudinal medical imaging](https://doi.org/10.1002/mp.70206) | Patient-specific longitudinal segmentation | Selects a personalization checkpoint using MC-dropout / ensemble uncertainty | Uncertainty-guided checkpoint selection / stopping | Uses longitudinal prior scans and a patient-specific trajectory; differs from a stateful SAM-TTA per-case transaction. | **Adjacent** |

## Medical continual adaptation and SAM-specific work

| Work | Setting and unit | Main mechanism | What it already covers | Limitation / distinction to test | Relation |
|---|---|---|---|---|---|
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859) · [code](https://github.com/HiLab-git/SicTTA) | Single-image continual medical segmentation | Source-friendly sample selection, bounded feature pool, source-aligned feature fusion | Continual medical TTA and per-image suitability selection | Does not, in the described method, estimate paired counterfactual benefit of a completed SAM-TTA update and restore all optimizer / teacher / SBCT state. | **Direct medical comparator if protocol matches** |
| [PATS](https://github.com/AIPMLab/PATS) | SAM prompt adaptation | Prediction-derived box refinement and predicted-IoU selection | SAM-specific prompt adaptation / refinement | Public code starts from perturbed boxes derived from GT masks; not a prompt-independent Track B source. Exact paper metadata / venue remains open. | **Track A prompt comparator** |
| [SAM-TTA](https://doi.org/10.1109/TIP.2026.3732647) | Foundation segmentation; continual test-time adaptation | SBCT and IoU-guided multi-scale adaptation | The base adaptation method being controlled | It is the target method, not evidence that a reliability controller is novel. Pin code revision separately from paper citation. | **Primary baseline** |
| [BAPA](https://arxiv.org/abs/2609.21743) | Episodic binary segmentation | Class-balanced anchors and prompt adaptation | Prompt adaptation and entropy-collapse concerns | Not a direct SAM-TTA reliability controller. | **Adjacent** |

## Non-adaptive control

| Work | Main mechanism | Why it matters |
|---|---|---|
| [When Online Adaptation Hurts: Parameter-Frozen Test-Time Ensembling](https://arxiv.org/abs/2609.21412) | Parameter-frozen scale / flip views and probability averaging | Tests whether adaptation is needed at all; a useful non-adaptive reference if architecture and prompts can be matched. |

## What the matrix says so far

1. Per-case TTA selection and rollback are prior art. COQR is the direct baseline; AETTA also covers label-free quality estimation and recovery.
2. Medical segmentation quality estimation is prior art. TEGDA and CertainTTA make generic uncertainty / agreement features insufficient as a novelty claim.
3. Evidence sufficiency is not new as a general principle. The identifiability work directly formalizes it.
4. Calibration and risk control are not new by themselves. EATA-C, RALC, and sequential TTA risk monitoring cover neighboring mechanisms.
5. SAM prompt adaptation exists. PATS must be treated carefully because its public initial boxes are GT-derived.
6. The candidate distinction worth testing is narrower: paired per-case incremental quality change for a candidate update in a stateful SAM-TTA stream, calibrated commit / rollback, and complete restoration of mutable adaptation state.

This distinction is **not yet a novelty claim**. It must be supported by primary-source comparison and implementation-level baselines.

## Verification queue

- [ ] Re-check latest versions and publication status for all 2026 preprints.
- [ ] Verify COQR's current version, official code, and exact medical protocol / matched-quota results.
- [ ] Inspect AETTA's segmentation evidence and official implementation; determine the closest comparable quality target.
- [ ] Inspect TEGDA's ADIC implementation and reproduce its signal under a matched SAM-TTA protocol if feasible.
- [ ] Verify MORPHEUS workshop metadata and determine whether its predictor can be adapted as a baseline.
- [ ] Verify RALC's exchangeability assumptions and sample-size requirements before making a risk-guarantee comparison.
- [ ] Verify PATS paper metadata and complete PAL / E-SBCT ablations; preserve the GT-derived initial-prompt caveat.
- [ ] Re-check all cited claims against supplements and source code before the supervisor report.
- [ ] Add complete BibTeX / citation metadata after source verification; do not invent missing fields.
