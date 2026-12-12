# Literature review and novelty tracking

**Status: focused primary-source screening completed for the works below.** This is not yet a complete systematic review. Verify the latest versions, supplements, venue status, and official implementations before manuscript submission.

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
