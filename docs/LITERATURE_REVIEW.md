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
| [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700), arXiv:2609.20700 (2026) | Prediction-fragmentation signal and case-level router with rollback / curtailed adaptation | Very high overlap with per-case accept / reject; direct comparator and novelty constraint |
| [RALC](https://arxiv.org/abs/2611.28122), arXiv:2611.28122 (2026) | Calibration-based risk-controlled local adoption of segmentation updates | Relevant if we adopt local mask changes; different unit and application |
| [EATA-C](https://doi.org/10.1109/TPAMI.2025.3560696), IEEE TPAMI 2025 | Sample selection, anti-forgetting, and uncertainty-calibrated TTA objective | Relevant calibrated-TTA baseline; changes adaptation objective rather than post-update quality gating |
| [PATS: Prompt-Adaptive Test-Time Segmentation](https://github.com/AIPMLab/PATS) | SAM-based prompt refinement from predicted masks and predicted IoU | Relevant to prompt robustness; public protocol starts from perturbed GT-derived boxes |
| [BAPA](https://arxiv.org/abs/2609.21743), arXiv:2609.21743v2 (2026) | Class-balanced anchors and prompt adaptation for episodic binary segmentation | Related prompt-adaptation / entropy-collapse work; not a direct SAM comparator |
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859), Medical Image Analysis 108 (2026) | Single-image continual medical TTA with source-friendly sample selection and feature fusion | Direct continual medical TTA comparator; match data and prompt assumptions |
| [SAM-TTA](https://doi.org/10.1109/TIP.2026.3732647), IEEE Transactions on Image Processing 35 (2026) | SBCT and IoU-guided multi-scale adaptation for SAM | Primary baseline method; journal article is the canonical citation |

## Closest overlap: “Should This Case Be Adapted?”

This 2026 preprint studies per-case control for episodic TTA. It resets the model to source weights for each case, takes an adaptation step, and routes the case using prediction-fragmentation statistics: connected disagreement-component count, changes in that count, disagreement ratio, and entropy over disagreement voxels. A labeled holdout calibrates the router; online decisions use predictions only and do not require labels or a backward pass.

Its primary target is harmful accepted area (HA), not global per-case Dice change. The paper reports that its tested signals do not predict case-level Dice degradation well (AUROC 0.37–0.56), although they rank HA-level harm. It also shows that reducing HA can cost Dice when the retained cases are not net-helped. On Prostate158, a frozen router transfers with a smaller HA reduction; at matched quota its ranking is not better than random. The paper discloses that four choices in its M&Ms design were made with evaluation-split visibility, and treats its larger M&Ms headline reduction as potentially selected.

**Most relevant sentence for our project:** the authors explicitly list the same keep-or-revert decision on test-time-adapted foundation segmenters as open work. This supports investigating SAM-TTA, but does not make a simple port novel by itself.

Potential distinctions to test:
- episodic source-reset control in the preprint versus stateful online SAM-TTA, where student / LoRA, prompt encoder, SBCT, EMA teacher, optimizer, scheduler, and running state persist;
- predicting paired per-case `delta_dice` / `delta_hd95` rather than HA alone;
- exact transactional rollback of the entire stateful SAM-TTA process;
- separate oracle-box and prompt-independent protocols.

These are research hypotheses. Compare against the fragmentation router, matched-quota random controls, simple confidence / disagreement gates, and no adaptation. Always report HA (if reproduced), Dice, HD95, coverage, and update count separately.

See [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md) for detailed caveats and protocol implications.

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
