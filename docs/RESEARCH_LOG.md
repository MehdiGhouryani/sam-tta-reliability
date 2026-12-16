# Research log — supervisor meeting preparation

> **Single compact record** of verified research findings, completed actions, decisions, and open checks. Update this file after each meaningful research or engineering action. The roadmap controls task order; the comparison matrix holds the wider paper-by-paper map.

**Updated:** 2026-12-16  
**Active phase:** 1 — related-work investigation  
**Status:** <in progress> — important primary sources reviewed; source/code audit is not complete.

## 1. Scope and guardrails

Immediate supervisor request:
1. Find closely related work and explain its method.
2. Identify what those methods already solve and their documented limitations.
3. Establish a narrow, defensible research gap and proposed solution.
4. Prepare the existing code for a real, inspectable meeting demonstration.

**Not part of the current phase:** five-arm feasibility experiment, four-dataset execution, benefit-model training, threshold fitting, or full SAM-TTA integration. These remain later gates.

Rules:
- Distinguish full-paper/code findings from abstract-only screening and our own hypotheses.
- Treat reviewer comments as concerns, not proven defects; record author rebuttals separately.
- Never claim novelty from a title/abstract.
- No test Ground Truth in prompts, inference features, threshold selection, or final evaluation.
- Keep Track A oracle prompts separate from Track B independent prompts.

## 2. Main findings from the first source-verification pass

### Direct overlap — highest priority

| Work | What it already does | Implication for our proposal |
|---|---|---|
| [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700) (2026 preprint) | Episodic per-case TTA; compares source/adapted masks using prediction-fragmentation geometry; predicts harmful accepted area (HA); routes each case to keep or rollback. On M&Ms, 58.7% of cases were worse after fixed adaptation; router reduced this to 20.0%. | **Strongest overlap.** Per-case harm prediction, selective adaptation, calibrated thresholds, and rollback are already prior art. Difference to test: episodic reset-to-source versus stateful SAM-TTA, HA/local edit harm versus paired per-case change in Dice/HD95, and complete stream-state transaction. Authors explicitly list foundation-segmenter keep-or-revert as open. |
| [HD-TTA](https://papers.miccai.org/miccai-2026/0449-Paper3549.html) (MICCAI 2026) | A per-case Gatekeeper skips confident cases; uncertain cases receive competing compact/diffuse logit refinements; an unsupervised selector chooses the safer output. Backbone weights stay frozen; only each case's logits are optimized. | A generic “skip harmful cases” gate and unsupervised safe-output selection are not new. It differs from our candidate because it refines output logits, not a temporary SAM-TTA model update followed by commit/rollback. Reviewers raised heuristic-threshold, binary-task, and latency concerns; authors defended fixed thresholds and reported cross-domain results. |
| [ReGA](https://papers.miccai.org/miccai-2026/1043-Paper1573.html) (MICCAI 2026) | SICE combines dropout prediction overlap, boundary discrepancy, and confidence; high-reliability samples guide a feature bank, feature refinement, contrastive learning, and teacher-student model updates. | Medical segmentation already has reliability scoring directly guiding continual TTA. Our gap cannot be “estimate reliability and use it to adapt.” ReGA reviewers questioned differentiation from TEGDA and requested stronger statistics/sensitivity analysis; these are reviewer concerns, not established failures. |
| [TEGDA / TEGDA+](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) (MICCAI 2025; extended-code branch) | TEGDA's ADIC estimates per-sample segmentation quality from dropout agreement calibrated by confidence and guides feature fusion, pseudo-label weighting, and mean-teacher updates. TEGDA+ adds Fisher-guided selective restoration toward source weights. | Quality estimation, confidence-guided adaptation, and partial restoration are already covered. Code inspection shows TEGDA+ restoration is applied to the EMA encoder; the decoder restoration call is commented out. This is not a full transactional rollback of all online state. Exact TEGDA+ journal citation metadata remains to verify. |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) (CVPR 2024) | Uses prediction disagreement between a model and dropout inferences to estimate accuracy on a test batch; includes a recovery/reset case study. Official code snapshots/restores model and optimizer state. | Label-free quality estimation and model recovery already exist. A possible distinction is paired **per-case incremental benefit** of a candidate update in stateful SAM-TTA, rather than batch-level absolute accuracy estimation. |
| [MORPHEUS](https://openreview.net/forum?id=YfyApJH1Rj) (ICLR Workshops 2026) | Uses source-model class entropy and embedding/neural-collapse geometry to select a TTA method and predict post-adaptation accuracy without first adapting the model. | Predicting post-adaptation accuracy is prior art. The reviewed work is classification/method selection; it does not establish per-case paired segmentation benefit or SAM-state rollback. |
| [When Is TTA Identifiable from Unlabeled Evidence?](https://arxiv.org/abs/2609.11235) (2026 preprint) | Shows that if two deployment worlds look identical through the selector's evidence channel but have different best actions, no selector can reliably choose between them. | “Evidence Sufficiency” cannot be reduced to a generic KNN/OOD distance. We must show that the chosen evidence contains information about the update decision and adds value beyond the benefit predictor. |

### Calibration, uncertainty, and risk-control overlap

| Work | What it already does | Implication |
|---|---|---|
| [RALC](https://arxiv.org/abs/2611.28122) (2026 preprint) | Uses conformal risk control to adopt local segmentation-label changes from a fixed model update under exchangeable calibration/test images. | Calibrated risk-controlled adoption is prior art. Its unit is local label replacement in road-scene segmentation, not a stateful model/optimizer/teacher transaction. |
| [EATA-C](https://doi.org/10.1109/TPAMI.2025.3560696) (TPAMI 2025) | Separates reducible model uncertainty from data uncertainty using full/subnetwork disagreement; adds uncertainty calibration to EATA's sample selection and Fisher anti-forgetting. | Uncertainty calibration and anti-forgetting are not novel by themselves; this is an adaptation objective, not a paired update-benefit gate. |
| [MIRA](https://hyeongyu-kim.github.io/mira/) (NeurIPS 2026) | Perturbs the final classifier, measures mutual information and agreement, then down-weights brittle samples in a stochastic entropy objective. Code was marked “coming soon” on the project page. | Perturbation stability and reliability-weighted adaptation are prior art. MIRA does not claim a calibrated probability of benefit or a commit/rollback decision. |
| [CertainTTA](https://doi.org/10.1016/j.inffus.2025.103300) (Information Fusion 2025) | Uses a variational probabilistic source model, predictive entropy, and mutual-information adaptability to guide low-frequency prompt optimization and model selection. | Medical TTA already combines predictive uncertainty and adaptability signals; not a separate update transaction controller. |
| [Monitoring Risks in TTA](https://proceedings.neurips.cc/paper_files/paper/2025/hash/746960ad49ddb47248970a0e1404230c-Abstract-Conference.html) (NeurIPS 2025) | Extends confidence-sequence monitoring to continuously adapted models without test labels, raising alerts when stream-level risk limits are crossed. | Statistical risk monitoring is prior art, but its unit is a stream-level alert, not a per-case counterfactual benefit decision. |
| [Uncertainty as Risk](https://doi.org/10.1016/j.media.2026.104291) (Medical Image Analysis, Nov. 2026) | Evidential prediction head, error-aligned pixel uncertainty, and validation-set threshold for reference-free high-risk-region prompts. Official [EviRisk-Seg code](https://github.com/Xingchao003/EviRisk-Seg) was inspected; it trains on labeled masks and selects an ASSD-optimal uncertainty threshold on validation data. | Relevant to calibrated segmentation-risk signals; not a TTA update-selection method. Full paper/code audit remains pending. |

### Medical / SAM-specific and adjacent work

| Work | What it already does | Implication |
|---|---|---|
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859) (MedIA 2026) | Single-image continual medical segmentation; CCD selects source-friendly samples; maintains image/feature/mask memory pools and uses similarity-driven feature fusion. | Continual per-image suitability selection and stateful memory are prior art; no paired candidate-update benefit gate was identified in the reviewed paper/code. |
| [PATS code](https://github.com/AIPMLab/PATS) | SAM prompt-adaptation experiments; `protocol/gen_boxes.py` builds perturbed boxes from loaded GT masks (`boundingRect(mask)`). | These boxes are **not** an independent Track B prompt source. Do not use PATS's GT-derived prompt protocol as evidence of prompt-independent performance. Paper metadata still needs verification. |
| [SAM-TTA](https://doi.org/10.1109/TIP.2026.3732647) (TIP 2026) | Target baseline: SBCT input transformation plus IoU-guided multi-scale adaptation (IMA). | The reliability controller must be evaluated around the actual SAM-TTA update/state, not a generic segmentation TTA surrogate. |
| [MedSAM latent-refinement TTA](https://openaccess.thecvf.com/content/ICCV2025/papers/Chen_Test-time_Adaptation_for_Foundation_Medical_Segmentation_Model_Without_Parametric_Updates_ICCV_2025_paper.pdf) (ICCV 2025) | Refines MedSAM latent embeddings with entropy and latent-CRF losses while freezing model parameters; evaluates prompt perturbations. | Important foundation-model TTA comparator, but not a reliability gate or model-update rollback method. |
| [Clinical-SAM](https://pubmed.ncbi.nlm.nih.gov/43019264/) (TMI, Nov. 2026) | Frozen SAM with an agent policy refined online using physician binary accept/reject feedback. | Human accept/reject feedback is a close operational analogue, but it is not fully label-free; paper/code inspection is pending. |
| [Multi-Agent TTA](https://papers.miccai.org/miccai-2026/0680-Paper2376.html) (MICCAI 2026) | Separates prediction, shift monitoring, adaptation selection, and update agents for medical image-to-image translation. | Sample-specific adaptation selection is already explored in medical imaging, though not segmentation. A reviewer raised a CT threshold-calibration leakage concern; the rebuttal says it was clarified, so verify the camera-ready protocol before citing this as a flaw. |
| [PTEA](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_Progressive_Test_Time_Energy_Adaptation_for_Medical_Image_Segmentation_ICCV_2025_paper.pdf) (ICCV 2025) | Uses a source-trained patch-level shape-energy model to identify implausible segmentation regions and progressively adapt the segmenter. | Shape/OOD evidence can guide medical TTA; it is not a calibrated per-case benefit predictor. |
| [Longitudinal uncertainty-guided TTO](https://doi.org/10.1002/mp.70206) (Medical Physics 2026) | Uses MC-dropout/deep-ensemble uncertainty to choose a patient-specific personalization checkpoint. | Uncertainty-based stopping/checkpoint selection is prior art in a longitudinal, prior-scan setting. |

## 3. Preliminary research interpretation — not a novelty claim

1. A two-stage design made from **uncertainty + KNN/OOD + benefit score + rollback** is not automatically novel. HD-TTA, ReGA, TEGDA/TEGDA+, COQR, AETTA, MIRA, and RALC cover substantial parts of that space.
2. The strongest candidate distinction still worth testing is narrower: **predict the paired, per-case change in segmentation quality caused by a temporary candidate update relative to the current state of a stateful SAM-TTA stream; accept only under a calibrated lower risk/benefit bound; otherwise restore the complete mutable state.**
3. This candidate is **unverified**. COQR already provides per-case routing and rollback, AETTA provides estimated accuracy and model/optimizer recovery, and TEGDA+ provides partial Fisher-guided restoration. We must compare their exact decision targets and state semantics before claiming a gap.
4. Evidence Sufficiency should remain a hypothesis/ablation, not a mandatory stage. A KNN distance alone does not prove that the unlabeled evidence identifies the best update action.
5. Any calibration claim must state its assumptions, unit, calibration sample size, group separation, and what happens under distribution shift. “No labels at test time” does not mean “no labeled calibration data offline.”

## 4. Code/source audit snapshots

| Repository | Pinned revision reviewed | Inspection result |
|---|---|---|
| [AETTA](https://github.com/taeckyung/AETTA) | `8a19f2d` | Reviewed `main.py`, `learner/dnn.py`, and reset helpers: batch-wise estimate; reset path snapshots/restores model and optimizer. |
| [TEGDA](https://github.com/HiLab-git/TEGDA) | `2f51507` | Official code and online-evaluation path inspected; ADIC feeds quality-guided feature/model adaptation. |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus) | `4ed09a8` | Inspected `tegda_plus.py`: Fisher-based restoration targets the EMA encoder; decoder restoration call is commented out. |
| [SicTTA](https://github.com/HiLab-git/SicTTA) | `cc0f105` | Reviewed README and `sotas/sictta.py`: CCD, feature/image/mask/name pools, and similarity-based feature fusion. |
| [PATS](https://github.com/AIPMLab/PATS) | `62a7724` | Inspected `protocol/gen_boxes.py`: boxes are generated from GT masks. |
| [HD-TTA](https://github.com/kartikvi01091896/HD-TTA) | `5b61a8f` | Official release is notebook-based; source checkpoints and dataset files are not included. |
| [ReGA](https://github.com/Ren-ling/ReGA) | `a8f7254` | Official repository revision recorded; deeper implementation audit pending. |
| [Multi-Agent TTA](https://github.com/arco-group/Multi-Agent-TTA) | `f359dab` | Official repository revision recorded; deeper implementation audit pending. |
| [SAM-TTA](https://github.com/JianghaoWu/SAM-TTA) | `f69bcdb` | Existing project pin retained; code-parity review remains open. |
| [MIRA](https://hyeongyu-kim.github.io/mira/) | — | Official project page says code is coming soon. |
| [EviRisk-Seg](https://github.com/Xingchao003/EviRisk-Seg) | `029d2ae` | Official code reviewed: evidential U-Net/backbone options, labeled training masks, and validation-set uncertainty threshold; no TTA controller. |

## 5. Decisions and action log

- **2026-12-16 — Phase 1 started:** reopened primary sources and official code rather than relying on the previous summary.
- **2026-12-16 — Scope expanded:** added HD-TTA, ReGA, TEGDA+, Clinical-SAM, Multi-Agent TTA, MIRA, MedSAM latent-refinement TTA, PTEA, and Uncertainty-as-Risk after finding close 2025–2026 work.
- **2026-12-16 — COQR correction:** removed the earlier unsupported AUROC summary. The paper reports Spearman association of fragmentation with HA (roughly 0.50–0.60 across selected settings) and documents limits from backbone, modality shift, small calibration split, and net-helped assumptions.
- **2026-12-16 — Prompt protocol:** confirmed PATS's released box generator derives perturbed boxes from GT masks; it cannot establish Track B independence.
- **2026-12-16 — No method change:** two-gate design remains provisional; no new controller code or experiments started.

## 6. Next actions — continue Phase 1

1. Complete exact bibliographic/version and supplement checks for COQR, HD-TTA, ReGA, TEGDA+, AETTA, MORPHEUS, RALC, EATA-C, and MIRA.
2. Finish implementation-level comparison for COQR (if official code exists), HD-TTA, ReGA, TEGDA+, and the SAM-TTA upstream runner.
3. Read Clinical-SAM and Multi-Agent TTA full papers/rebuttals; verify code and calibration protocol where available.
4. Expand the citation search from COQR/HD-TTA/ReGA to any newer case-selection, risk-calibration, or rollback methods.
5. Complete BibTeX/source-version metadata and mark each claim as verified, reviewer-reported, author-claimed, or unresolved.
6. Only after these checks, freeze one falsifiable gap statement and decide whether Evidence Sufficiency adds measurable value.

**Phase 1 exit condition:** a source-backed comparison of all direct comparators, a defensible gap statement with explicit counter-evidence, and a supervisor-ready summary. No five-arm experiment before that gate.
