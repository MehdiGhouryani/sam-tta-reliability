# Literature review and novelty tracking

**Status: first-pass primary-source screening for the works below; not a completed systematic review.** The current meeting-preparation sequence and deliverables are in [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md), with a compact comparison in [Related-work matrix](RELATED_WORK_MATRIX.md). Verify the latest versions, supplements, venue status, and official implementations before finalizing the supervisor report or making novelty claims.

## Core questions

1. How have prior methods identified harmful TTA updates?
2. What is the decision unit: pixel, region, image / case, batch, or model update?
3. Which signals are available without labels at decision time?
4. Do methods predict local harmful edits, global metric change, uncertainty, or only instability?
5. Do they provide calibrated risk guarantees or heuristic thresholds?
6. Can they rollback a completed update and restore all mutable state?
7. Have they been evaluated on SAM / SAM-TTA and medical foundation segmentation?
8. How are prompts generated, and do they use ground-truth-derived boxes / points?
9. Are methods episodic or stateful online, and what are the split / stream assumptions?

## Directly relevant work

| Work | Main idea | Relation to this project |
|---|---|---|
| [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700), arXiv:2609.20700 (2026; ICLR 2027 under review) | Post-step-1 fragmentation features route an episodic case to rollback, curtailed, or fuller adaptation | Very high overlap; strongest direct comparator. Predicts HA-level harm, not paired whole-case delta Dice/HD95; paper reports no signal predicts case-level Dice degradation (AUROC 0.37–0.56) |
| [RALC](https://arxiv.org/abs/2611.28122), arXiv:2611.28122 (2026) | Calibration-based risk-controlled local adoption of segmentation updates | Relevant if we adopt local mask changes; different unit and application |
| [EATA-C](https://doi.org/10.1109/TPAMI.2025.3560696), IEEE TPAMI 2025 | Sample selection, anti-forgetting, and uncertainty-calibrated TTA objective | Relevant calibrated-TTA baseline; changes adaptation objective rather than post-update quality gating |
| [PATS: Prompt-Adaptive Test-Time Segmentation](https://github.com/AIPMLab/PATS) | SAM-based prompt refinement from predicted masks and predicted IoU | Relevant to prompt robustness; public protocol starts from perturbed GT-derived boxes |
| [BAPA](https://arxiv.org/abs/2609.21743), arXiv:2609.21743v2 (2026) | Class-balanced anchors and prompt adaptation for episodic binary segmentation | Related prompt-adaptation / entropy-collapse work; not a direct SAM comparator |
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859), Medical Image Analysis 108 (2026) | Single-image continual medical TTA with source-friendly sample selection and feature fusion | Direct continual medical TTA comparator; match data and prompt assumptions |
| [ReGA](https://doi.org/10.1007/978-3-032-38072-2_53), MICCAI 2026 | SICE combines dropout region agreement, boundary HD95 consistency, and entropy; TAFR/RCL and adaptive EMA update the model | Direct reliability-guided continual medical TTA; code pool max=1 vs paper M=10; no post-update commit/rollback; supplement not submitted |
| [ReDi-FM](https://doi.org/10.24963/ijcai.2026/140), IJCAI 2026 Main Track | Frozen SAM ViT-H, source-pseudo-label prompts, uncertainty-weighted distillation, consensus-aware gate | Direct SAM-guided continual adaptation; target is ResUNet/SegFormer, not SAM; runner reads masks for metrics only |
| [PEOA-CTA](https://doi.org/10.1016/j.inffus.2026.104256), Information Fusion 133 (September 2026) | Frozen ResUNet with two PEOA adapters; entropy + prototype pseudo-label filter, AdaBN, and persistent memory | Direct medical dual-reliability comparator; official code pinned at `33044be` covers OPTIC only. Brain Tumor protocol / +6.3% result not reproducible from the public release; runner reads masks for metrics but not adaptation loss |
| [TEGDA](https://papers.miccai.org/miccai-2025/0906-Paper2263.html), MICCAI 2025 | ADIC quality estimate guides feature-bank fusion, teacher EMA, and pseudo-label loss weighting | Direct medical quality-estimation comparator; no candidate-update accept/reject gate; official page says supplement not submitted |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus), official code release | ADIC quality estimation, prototype feature refinement, and Fisher-guided selective restoration in 2D/3D medical CTA | Partial EMA-encoder restoration only; decoder restoration commented. README calls it an extended journal version but provides no author list, venue, DOI, BibTeX, or supplement; publication identity unverified |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf), CVPR 2024 | Dropout disagreement + entropy-scaled, EMA-smoothed batch-accuracy estimate; stream-level reset | Direct label-free accuracy/recovery comparator, but classification only; hard reset restores model + optimizer, not full online state |
| [HD-TTA](https://papers.miccai.org/miccai-2026/0449-Paper3549.html), MICCAI 2026 | Gatekeeper and compact/diffuse logit hypotheses with representation-guided selection; frozen nnU-Net | Direct per-case safe-output gate; no model-weight update transaction; supplement not submitted |
| [GAIN](https://arxiv.org/abs/2609.36655), ICLR 2027 under review | Distinct history-based proposal and posterior-predictive evaluator choose sample-wise interpolation strength against frozen source predictions | Strong gain/intervention concept; classification prediction correction, no parameter update or realized-gain guarantee |
| [Forecasting When TTA Will Fail](https://acceptodds.com/papers/iclr2027-20848), ICLR 2027 under review | Source-calibrated pre-update gate from batch composition and BN-stat response; also reports a label-free entropy-change rule | Direct update-skip gate; BN/batch-specific and adds two frozen forward passes in the full version |
| [Feature-Space Consistency](https://doi.org/10.1109/IJCNN69854.2026.11728790), IJCNN 2026 | Trusted-update stage, hard-sample refinement, early termination on insufficient evidence | Direct two-stage evidence gate in medical segmentation; no rollback |
| [TACT](https://doi.org/10.1109/CVPRF71909.2026.00749), CVPR 2026 Findings | Temporary per-sample inactive-weight update/reset | Direct per-sample parameter reset, no benefit gate; optimizer and FFT memory persist |
| [EviATTA](https://arxiv.org/abs/2603.14666), arXiv v2 (Dec 2026); README labels AAAI 2027 | Evidential active TTA for medical SAM with sparse annotations and LoRA | Direct SAM/evidence overlap; active-label and GT-box setting; official code not released |
| [Reliability-Gated TTA](https://acceptodds.com/papers/iclr2027-16515), ICLR 2027 under review | Pixel-level reliability mask and source anchoring | Direct medical reliability gate; reported gains limited |
| [ToCoTTA](https://acceptodds.com/papers/iclr2027-7236), ICLR 2027 under review | Source class topology refines prototypes, monitors structural reliability, throttles updates, and repairs drift | Adjacent CTTA prior/monitor/repair; monitor is not an individual-update harm detector, optimizer state is retained; 3D point-cloud classification |
| [RMemSafe](https://arxiv.org/abs/2605.14063), ICLR 2027 under review | Normalized source entropy gates source anchoring, agreement filtering, and source-divergence terms | Adjacent source-reliability gate; cannot detect confidently wrong low-entropy source; not candidate-update benefit prediction |
| [SAM-TTA](https://doi.org/10.1109/TIP.2026.3732647), IEEE Transactions on Image Processing 35 (2026) | SBCT and IoU-guided multi-scale adaptation for SAM | Primary baseline method; journal article is the canonical citation |

## Closest overlap: “Should This Case Be Adapted?”

This 2026 arXiv preprint is under ICLR 2027 review, not an accepted ICLR paper. It studies episodic TTA: reset to source weights per case, adapt, then route the case using prediction-fragmentation statistics. A labeled holdout (M&Ms n=20) calibrates the cut-points; online decisions use predictions only.

Its primary target is harmful accepted area (HA), a local edit-risk measure, not paired global Dice / HD95 benefit. The M&Ms 90% HA headline comes from a design whose evaluation split was visible; frozen-design transfer reports 39–42% reductions. Bootstrap perturbation changes a median 15.2% of evaluation-case bucket assignments. Under other adaptation objectives, matched-quota random controls reproduce 69–86% of the HA reduction. The paper's own conclusion is that risky adaptation is easier to identify than beneficial adaptation.

The public ICLR 2027 discussion and author response further question whether the signal ranks voxel-level net harm and whether the router improves over no adaptation on the cardiac setting. The response does not establish a positive ranking advantage on the scorable voxel-level metric or a clear gain over simply not adapting there. Treat this as a limitation of the evidence, not a universal disproof.

**Most relevant sentence for our project:** the authors explicitly list the same keep-or-revert decision on test-time-adapted foundation segmenters as open work. This supports investigating SAM-TTA, but a simple port is only an application extension.

Potential distinctions to test:
- episodic source-reset control versus stateful online SAM-TTA;
- paired per-case `delta_dice` / `delta_hd95` relative to the current pre-update state, rather than HA or absolute post-update accuracy;
- exact transactional rollback of all mutable stream state;
- separate oracle-box and genuinely prompt-independent protocols.

These remain hypotheses. Compare against fragmentation, matched-quota random, simple confidence / disagreement gates, and no adaptation. Always report HA, Dice, HD95, coverage, and update count separately.

## Other relevant work

### RALC

RALC builds nested local adoption candidates from a fixed update and selects a local change set under a calibration-derived expected error budget. It is relevant to risk-controlled mask editing but is not automatically a direct comparator to whole-case SAM-TTA rollback. Verify exchangeability assumptions and calibration sample requirements before adaptation.

### EATA-C

EATA-C separates reducible model uncertainty from inherent data uncertainty and combines uncertainty calibration with EATA sample selection / anti-forgetting. It establishes that calibrated uncertainty-aware TTA is prior art. The proposed project must distinguish a post-update controller predicting quality change from a calibrated TTA objective.

### PATS

The AIPMLab/PATS code repository describes a prompt-adaptive SAM-TTA wrapper. Its PAL loop re-derives candidate boxes from model predictions and ranks them by predicted IoU. However, the public `protocol/gen_boxes.py` creates the initial shared perturbed boxes from ground-truth masks, and `adaptation_token.py` starts PAL from those boxes. PATS is therefore relevant to prompt refinement under a shared oracle-box protocol, not a fully prompt-independent prompt generator. Its exact paper identifier, version, and venue still need confirmation.

### BAPA

BAPA uses class-balanced pseudo-label anchors and prompt residuals for episodic binary segmentation with vision-language prototypes. It is not a SAM-TTA baseline, but it reinforces the need to inspect entropy-induced collapse and prompt adaptation.

## Broader TTA baseline family

EATA, SAR, TENT, CoTTA, MT, UPL-TTA, WESAM, GraTa, TEGDA, AETTA, and FOA remain in the screening list. Some are adaptation methods; others monitor uncertainty / risk or change optimization efficiency. Do not label all as direct comparators. Select comparators by matching architecture, prompt source, adaptation unit, and online / episodic protocol.

## Novelty discipline

The initial combination of an evidence gate and a benefit predictor is not proof of novelty. A possible narrower contribution is:

> calibrated prediction of per-case segmentation-quality change and complete transactional rollback for a stateful online SAM-TTA stream, tested under explicitly separated oracle-box and prompt-independent protocols.

The most plausible novelty basis is the stateful SAM foundation-segmentation setting and the target metric / rollback design, not the generic idea of per-case selection. This remains a hypothesis. It must outperform prediction-fragmentation / disagreement signals, simple selective baselines, and no-adaptation controls. If not, revise the research question.

## Source handling

Keep exact paper versions, BibTeX, DOI / arXiv IDs, official code URLs, and access dates in `references/` where redistribution is permitted. Separate paper statements, our implementation observations, and hypotheses.


## SAM-TTA primary method — journal publication verified

Wu et al., *SAM-Aware Test-Time Adaptation for Universal Medical Image Segmentation*, IEEE Transactions on Image Processing, Volume 35, pp. 10745–10756 (published 16 September 2026), DOI: [10.1109/TIP.2026.3732647](https://doi.org/10.1109/TIP.2026.3732647).

The journal abstract describes SBCT for mapping single-channel medical images to SAM-compatible three-channel inputs and IoU-guided multi-scale adaptation (IMA) for confidence, dual-scale prediction consistency, and intermediate-feature consistency. It reports eight public medical segmentation tasks and average Dice gains on six grayscale datasets over MedSAM and SAM-Med2D.

**Project implication:** cite this journal article as the canonical SAM-TTA source, while keeping the exact upstream code commit used for reproduction (f69bcdbade016dd2508352ea7e247a82aaa74c7f) separately pinned. The published journal method and the exact code revision are distinct provenance records; do not assume the repository code has changed to match every paper detail without a code–paper audit.

## SicTTA — direct continual medical TTA comparator

SicTTA is a direct contemporary medical-segmentation TTA comparator. It uses Class Compact Density analysis to identify source-friendly target images, maintains a bounded FIFO pool, builds source-aligned enhanced batches using feature similarity, and applies similarity-driven feature fusion. Its published setting is single-image continual adaptation for fundus and heart segmentation.

It overlaps with source-friendly case selection and continual medical TTA. It is not the same as a post-update paired-benefit decision that transactionally restores the full SAM-TTA student / anchor / SBCT / optimizer state. Include it as an external comparator only if model, data, and prompt assumptions can be matched. Sources: [Medical Image Analysis article](https://doi.org/10.1016/j.media.2025.103859), [official implementation](https://github.com/HiLab-git/SicTTA).
