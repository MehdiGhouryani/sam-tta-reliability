# Related-work comparison matrix

> Compact evidence map for the supervisor discussion. This consolidates the first-pass screening in [Literature review](LITERATURE_REVIEW.md) and [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md); it is not a completed systematic review. Verify current versions, supplements, venue status, and official implementations before finalizing claims.

## Highest-priority overlap

| Work | Setting and unit | Main mechanism | What it already covers | Limitation / distinction to test | Relation |
|---|---|---|---|---|---|
| [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700) | Episodic TTA; per-case routing | Prediction-fragmentation geometry between source/adapted masks; calibrated cut-points; case-level rollback | Directly predicts harmful accepted area (HA) and routes cases to keep or revert; on M&Ms, harmful cases fall from 58.7% to 20.0% | Uses labeled offline holdout (n=20); cut-points unstable under bootstrap; assumes useful contiguous edits and net-helped retained bucket; transformer/modality shifts can weaken the signal. It is episodic, not stateful SAM-TTA. Authors explicitly leave foundation-segmenter keep-or-revert open. | **Strongest direct comparator** |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) | TTA; adapted-model quality / recovery | Estimates accuracy from prediction disagreement across dropout inferences; includes recovery after estimated degradation | Label-free post-adaptation accuracy estimation and model recovery | Main evidence is not a paired per-case medical-segmentation benefit estimate for a stateful SAM-TTA update. Compare the same signal family, not only the framing. | **Direct conceptual comparator** |
| [TEGDA / TEGDA+](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) · [TEGDA code](https://github.com/HiLab-git/TEGDA) · [TEGDA+ code](https://github.com/HiLab-git/TEGDAplus) | Continual medical segmentation; online quality estimate and selective restoration | ADIC: dropout agreement calibrated by confidence; feature-bank refinement, teacher updates, pseudo-label weighting; TEGDA+ adds Fisher-guided restoration | Label-free segmentation-quality estimation, confidence-guided adaptation, and partial source restoration | TEGDA+ code restores selected EMA-encoder parameters toward source weights; decoder restore is commented out. Neither is a paired per-case candidate-benefit controller with full transaction rollback. Exact TEGDA+ publication metadata needs verification. | **Direct medical comparator** |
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
| [PATS code](https://github.com/AIPMLab/PATS) | SAM prompt-adaptation experiments | Prompt-adaptive loop, predicted-IoU selection, and shared perturbed prompt boxes | SAM-specific prompt adaptation / refinement | Inspected `protocol/gen_boxes.py`: boxes are derived from loaded GT masks before perturbation. Not a prompt-independent Track B source. Paper metadata / venue remains unverified. | **Prompt-protocol comparator; not Track B** |
| [SAM-TTA](https://doi.org/10.1109/TIP.2026.3732647) | Foundation segmentation; continual test-time adaptation | SBCT and IoU-guided multi-scale adaptation | The base adaptation method being controlled | It is the target method, not evidence that a reliability controller is novel. Pin code revision separately from paper citation. | **Primary baseline** |
| [BAPA](https://arxiv.org/abs/2609.21743) | Episodic binary segmentation | Class-balanced anchors and prompt adaptation | Prompt adaptation and entropy-collapse concerns | Not a direct SAM-TTA reliability controller. | **Adjacent** |

## Non-adaptive control

| Work | Main mechanism | Why it matters |
|---|---|---|
| [When Online Adaptation Hurts: Parameter-Frozen Test-Time Ensembling](https://arxiv.org/abs/2609.21412) | Parameter-frozen scale / flip views and probability averaging | Tests whether adaptation is needed at all; a useful non-adaptive reference if architecture and prompts can be matched. |

## What the matrix says so far

1. **Per-case no-go and rollback are established.** The prediction-fragmentation paper directly routes episodic segmentation updates; HD-TTA adds a per-case Gatekeeper and safe-output selector.
2. **Medical segmentation quality estimation is established.** TEGDA/TEGDA+, ReGA, and CertainTTA already use dropout agreement, boundary signals, confidence, or probabilistic uncertainty to guide adaptation.
3. **Accuracy/quality prediction is established.** AETTA estimates batch-level accuracy and supports recovery; MORPHEUS predicts post-adaptation accuracy and selects a TTA method.
4. **Risk control and restoration are established in narrower forms.** RALC controls local label adoption under exchangeability; TEGDA+ selectively restores EMA-encoder weights; AETTA resets model and optimizer; stream-level risk monitoring is also prior art.
5. **Evidence sufficiency is not new as a general principle.** The identifiability work shows that a selector cannot recover an action when its evidence channel does not distinguish deployments.
6. **SAM-specific prompt/adaptation work exists.** SAM-TTA is the target baseline; MedSAM latent refinement and PATS are relevant, but PATS's released prompt boxes are GT-derived. Clinical-SAM adds human binary acceptance feedback.
7. The only candidate distinction still worth testing is the **paired per-case incremental effect of a temporary update in a stateful SAM-TTA stream**, with a calibrated commit/rollback decision and restoration of all mutable state. COQR, AETTA, and TEGDA+ are close enough that this remains unproven.

This is **not a novelty claim**. It is a working hypothesis to test against full papers, supplements, and pinned code.

## Verification queue

- [ ] Finish COQR supplement analysis; verify whether any official code has been released.
- [ ] Inspect HD-TTA notebooks and ReGA implementation against their paper descriptions.
- [ ] Complete TEGDA+ publication metadata and inspect the 3D code path.
- [ ] Compare AETTA's batch-level estimate/recovery against per-case paired benefit targets.
- [ ] Verify MORPHEUS training data, domain split, and regression target before designing a comparator.
- [ ] Verify RALC's exchangeability assumptions and calibration sample-size behavior.
- [ ] Read the full Clinical-SAM paper and identify the linked code repository.
- [ ] Verify Multi-Agent TTA's final camera-ready CT threshold protocol and inspect its selection agent.
- [ ] Inspect PATS PAL / E-SBCT implementation; preserve the GT-derived prompt caveat.
- [ ] Complete metadata and BibTeX for all 2025–2026 works; do not invent missing fields.

## Additional high-priority 2026 comparators identified in source review

| Work | Setting and unit | Main mechanism | Existing overlap | What remains distinct / to verify | Relation |
|---|---|---|---|---|---|
| [HD-TTA](https://papers.miccai.org/miccai-2026/0449-Paper3549.html) · [code](https://github.com/kartikvi01091896/HD-TTA) | Binary brain-tumor segmentation; per-case | Gatekeeper skips confident cases; compact/diffuse logit hypotheses; representation-guided safe selection | Per-case no-go gate and unsupervised rejection of unsafe output refinements | Optimizes per-case logits on a frozen nnU-Net backbone, not a candidate model-weight update. Uses geometric thresholds (foreground <300 voxels or uncertainty ratio >5%) set by geometric intuition, not learned benefit calibration; confidently-wrong crisp predictions may be skipped. Review noted binary-only scope and latency; authors defended fixed cross-domain thresholds. | **Direct comparator** |
| [ReGA](https://papers.miccai.org/miccai-2026/1043-Paper1573.html) · [code](https://github.com/Ren-ling/ReGA) | Continual 3D pelvic CT segmentation; batch size 1 | SICE from dropout Dice/boundary discrepancy/confidence; trust-weighted feature bank; contrastive learning; teacher-student updates | Medical segmentation reliability estimation directly guides online adaptation | Not described as a commit/rollback controller for a temporary completed update. Reviewers questioned novelty versus TEGDA and requested stronger statistical/sensitivity analysis; authors' rebuttal must be read. | **Direct comparator** |
| [Clinical-SAM](https://pubmed.ncbi.nlm.nih.gov/43019264/) | SAM tumor segmentation; per-case human feedback | Self-prompting policy refined online by physician binary accept/reject feedback | Explicit acceptance feedback for SAM outputs | Requires human feedback; not fully label-free. Full paper and code link still need inspection. | **Adjacent / human-in-the-loop** |
| [MIRA](https://arxiv.org/abs/2611.02003) · [project](https://hyeongyu-kim.github.io/mira/) | Source-free TTA; batch / sample weighting | Last-layer Gaussian perturbations; MI and agreement choose probing scale; reliability-weighted entropy objective | Perturbation stability used to suppress brittle samples during adaptation | Does not estimate calibrated incremental benefit or decide transaction commit/rollback. Project page says code forthcoming. | **Direct conceptual overlap** |
| [Multi-Agent TTA](https://papers.miccai.org/miccai-2026/0680-Paper2376.html) · [code](https://github.com/arco-group/Multi-Agent-TTA) | Medical image-to-image translation; sample-specific | Separate predictor, shift monitor, selection, and adaptation agents | Explicit sample-specific adaptation selection in medical imaging | Translation, not segmentation. Reviewer raised CT threshold-calibration leakage; rebuttal says clarified, so inspect final protocol before treating it as a flaw. | **Adjacent** |
| [MedSAM latent-refinement TTA](https://openaccess.thecvf.com/content/ICCV2025/papers/Chen_Test-time_Adaptation_for_Foundation_Medical_Segmentation_Model_Without_Parametric_Updates_ICCV_2025_paper.pdf) | Foundation medical segmentation; prompt-conditioned | Refines latent embeddings with latent-CRF and entropy losses while model weights remain frozen | Foundation-model TTA and prompt perturbation evaluation | No per-case reliability controller or weight-update transaction. | **Foundation-model comparator** |
| [PTEA](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_Progressive_Test_Time_Energy_Adaptation_for_Medical_Image_Segmentation_ICCV_2025_paper.pdf) | Progressive medical segmentation TTA | Source-trained patch-level shape-energy model identifies implausible regions and drives adaptation | Shape/OOD signal as a test-time quality cue | Not a calibrated per-case update-benefit predictor. | **Adjacent** |
| [Uncertainty as Risk](https://doi.org/10.1016/j.media.2026.104291) · [code](https://github.com/Xingchao003/EviRisk-Seg) | Medical segmentation; pixel / region | Evidential prediction head, error-aligned uncertainty calibration, validation-set high-risk threshold | Calibrated uncertainty aligned to segmentation error and reference-free high-risk prompts | Uses labeled masks for training and validation; not a TTA adaptation-selection method. | **Risk-calibration adjacent** |
