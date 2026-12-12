# Related-work gap analysis

**Status: primary-source screening completed for the works below; full novelty review remains open.**

The initial idea—deciding whether a particular test case should keep a TTA update—is already directly addressed by recent work. The project must not claim this broad idea as novel.

## Closest work: per-case adaptation control

### Should This Case Be Adapted? Prediction Fragmentation Controls Test-Time Adaptation

- Authors: Lili Wang, Jing Li, Xiaowen Sun, Xiangyu Hu, Zhuangzhuang Gu, Jian Liu, Srihari Nelakuditi, Yan Tong.
- arXiv: https://arxiv.org/abs/2609.20700 (v1, 17 September 2026).
- PDF: https://arxiv.org/pdf/2609.20700
- Status checked: arXiv preprint; do not describe it as a peer-reviewed publication unless a later venue is verified.

**Problem and method:** the paper studies episodic TTA, resetting to source weights for each case. It measures disagreement geometry between source and adapted masks (including number of disagreement components and disagreement ratio) and uses these statistics to predict harmful accepted area (HA). A calibrated case-level router can rollback, curtail, or allow adaptation. Its thresholds are fitted on a held-out labeled split; deployment decisions use no labels or gradients.

**Important distinction in its target:** HA measures the harmful fraction of the area changed by the update. The paper explicitly reports that its evaluated signals do not predict case-level Dice degradation well (reported AUROC range 0.37–0.56). This distinction suggests a testable but unproven gap: predicting paired global `delta_dice` / `delta_hd95` in a stateful SAM-TTA stream rather than only local harmful-area risk.

**Overlap with our initial proposal:** very high at the problem-framing level. Both ask whether a per-case update should be deployed and use held-out calibration with label-free decisions at test time. A generic “reliability gate” or a generic per-case rollback contribution would not be a defensible novelty claim.

**Potentially differentiating dimensions to test—not novelty claims:**
- SAM / SAM-TTA-specific online continual adaptation, where model, EMA teacher, optimizer, SBCT, and running state persist across the stream, rather than episodic source-reset adaptation.
- Prediction of paired per-case `delta_dice` and `delta_hd95`, rather than only HA / disagreement-area harm. This is a hypothesis; the paper's negative result on Dice prediction makes feasibility uncertain.
- A calibrated risk / coverage guarantee for the *quality change* under the exact SAM-TTA trajectory, if such a guarantee can be justified.
- Explicit prompt-protocol analysis: the SAM-TTA paper uses oracle boxes, so reliability conditional on oracle prompts and reliability with non-oracle prompts must be separated.
- Complete rollback of all state in a continual SAM-TTA stream, not only selection among episodic output checkpoints.

Any proposed contribution must be compared directly against prediction-fragmentation signals and a matched-coverage / matched-compute router.

## Risk-controlled local adoption

### RALC: Risk-Controlled Local Adoption of Segmentation Updates with Few Calibration Images

- Author: Shize Yin.
- arXiv: https://arxiv.org/abs/2611.28122 (v1, 18 November 2026).
- Status checked: arXiv preprint; venue status not established in this audit.

RALC constructs nested local label-change candidates from a fixed model update, uses confidence differences and a calibration image score, and selects the largest local adoption set satisfying a calibration-derived expected error budget under exchangeability assumptions. Its unit is local pixel / cell changes rather than a whole-case accept/reject decision, and its application is road-scene segmentation updates rather than SAM-TTA.

**Implication:** a risk-controlled local adoption baseline is relevant if our eventual method considers partial mask adoption. Its statistical assumptions, calibration sample requirements, and task compatibility must be checked before using it as a direct comparator.

## Calibrated TTA

### Uncertainty-Calibrated Test-Time Model Adaptation without Forgetting (EATA-C)

- Authors: Mingkui Tan et al.
- IEEE TPAMI, 2025, 47(8), 6274–6289.
- DOI: https://doi.org/10.1109/TPAMI.2025.3560696
- arXiv: https://arxiv.org/abs/2403.11491

EATA-C combines EATA's reliable / non-redundant sample selection and Fisher anti-forgetting regularization with a calibrated TTA objective. It separates reducible model uncertainty from data uncertainty using full-network / subnetwork disagreement and a min-max entropy regularizer. The paper includes image classification and semantic segmentation.

**Difference:** EATA-C changes how adaptation is performed and calibrates prediction uncertainty; it is not simply a post-update controller that predicts the paired benefit of retaining a completed SAM-TTA update. It is nevertheless a relevant calibrated-TTA comparator and a warning against claiming calibration in TTA as a new idea.

## SAM prompt adaptation

### PATS: Prompt-Adaptive Test-Time Segmentation

- Public code: https://github.com/AIPMLab/PATS
- The repository describes a SAM-based TTA wrapper with PAL, which re-derives box candidates from model predictions and ranks them by predicted IoU, plus an edge-aware SBCT variant.
- **Prompt caveat verified in code:** `protocol/gen_boxes.py` constructs shared perturbed boxes from ground-truth masks, and `adaptation_token.py` starts PAL from `get_prompts(..., bboxes_test, ...)`. PAL refines a GT-derived initial box; it does not eliminate the oracle prompt.
- Status: code-level implementation inspected; exact paper identifier, version, and publication status still need verification.

**Implication:** PATS is a relevant comparator for prompt refinement and robustness to perturbed boxes under an oracle-box protocol. It is not a ready-made prompt-independent Track B solution.

## Other related direction

### Balanced Prompt Adaptation against Entropy-Induced Collapse for Episodic Test-Time Binary Segmentation

- arXiv: https://arxiv.org/abs/2609.21743 (v2 dated 10 December 2026).
- Introduces class-balanced anchors and prompt adaptation for episodic binary segmentation using vision-language prototypes, with frozen visual encoders.

This is not a direct SAM comparator, but it is relevant to prompt adaptation and the instability of entropy-driven binary segmentation.

## Revised research question to investigate

A narrower candidate question is:

> In a stateful, online SAM-TTA stream, can a controller estimate the per-case change in segmentation quality (Dice and boundary metrics) after an update, and selectively commit or transactionally rollback the update, with calibrated risk–coverage behaviour under both oracle-prompt and prompt-independent protocols?

This remains a hypothesis, not an approved novelty claim. It must survive:
1. direct comparison with prediction-fragmentation / COQR-style routing;
2. EATA-C and standard selective TTA baselines;
3. PATS prompt refinement under the same shared oracle-box protocol;
4. a no-adaptation baseline and matched-coverage / matched-compute controls;
5. a fair prompt protocol;
6. a leakage-safe calibration and final-test split.

If a learned `delta_dice` predictor does not outperform simple disagreement / fragmentation signals, simplify the method and report the negative result.

## Required next literature actions

- [ ] Read the full supplement of arXiv:2609.20700, especially its split selection, calibration, matched-rollback, and limitations sections.
- [ ] Verify the latest version / venue status of arXiv:2609.20700 and arXiv:2611.28122 before manuscript submission.
- [ ] Verify PATS paper identifier / venue; code-level prompt provenance is now audited.
- [ ] Inspect PATS's full PAL / E-SBCT ablations and reproduce its shared-box protocol if used as a comparator.
- [ ] Verify EATA-C's segmentation datasets, adaptation unit, and official implementation.
- [ ] Search for any additional work published after these preprints before finalizing novelty.
