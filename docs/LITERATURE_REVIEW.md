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

This 2026 preprint asks whether each episodic TTA case should keep its adaptation. It uses disagreement geometry between source and adapted masks (including component count and disagreement ratio), calibrates routing thresholds on held-out labeled data, and makes label-free / gradient-free deployment decisions. It reports rollback, curtailed adaptation, and less restricted actions.

This overlaps strongly with a generic per-case reliability gate. It also reports that its evaluated signals do **not** predict case-level Dice degradation well (AUROC 0.37–0.56), while they do rank harmful accepted area. This distinction suggests a testable but unproven gap: predicting paired global `delta_dice` / `delta_hd95` in a stateful SAM-TTA stream rather than only local harmful-area risk.

Important differences to verify experimentally:
- their main setting is episodic source-reset adaptation; SAM-TTA code in our archive carries state across the online stream;
- their primary harm metric is HA, not paired global Dice / HD95 change;
- our setting uses SAM-TTA-specific student / EMA / LoRA / prompt / SBCT state;
- the original SAM-TTA benchmark uses oracle boxes, which must be declared.

See [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md) for details and caveats.

## Other relevant work

### RALC

RALC builds nested local adoption candidates from a fixed update and selects a local change set under a calibration-derived expected error budget. It is relevant to risk-controlled mask editing but is not automatically a direct competitor to whole-case SAM-TTA rollback. Verify exchangeability assumptions and calibration sample requirements before adaptation.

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

This remains a hypothesis. It must outperform prediction-fragmentation / disagreement signals, simple selective baselines, and no-adaptation controls. If not, the method must be simplified or the research question revised.

## Source handling

Keep exact paper versions, BibTeX, DOI / arXiv IDs, official code URLs, and access dates in `references/` where redistribution is permitted. Separate paper statements, our implementation observations, and hypotheses.
