# Related-work gap analysis

**Status: primary-source screening completed for the works below; full novelty review remains open.**

The initial idea—deciding whether a particular test case should keep a TTA update—is already directly addressed by recent work. The project must not claim this broad idea as novel.

## Closest work: per-case adaptation control

### Should This Case Be Adapted? Prediction Fragmentation Controls Test-Time Adaptation

- Authors: Lili Wang, Jing Li, Xiaowen Sun, Xiangyu Hu, Zhuangzhuang Gu, Jian Liu, Srihari Nelakuditi, Yan Tong.
- arXiv: https://arxiv.org/abs/2609.20700 (v1, 17 September 2026).
- PDF: https://arxiv.org/pdf/2609.20700
- Status checked: arXiv preprint; no peer-reviewed venue verified in this audit.

**Setting and method:** the main medical setting is episodic TTA: reset to source weights for each case, take one or more adaptation steps, and choose which adapted state to deploy. The signal family includes disagreement-component count, its step-to-step change, disagreement ratio, its change, and mean predictive entropy over disagreement voxels. The COQR router scores a case after one adaptation step, uses cut-points fitted on a labeled holdout, and routes to rollback / curtailed / less restricted actions. The per-case decision itself reads predictions only and uses no labels or backward pass.

For the medical implementation, the deployed actions are fixed depths per bucket (M&Ms: depth 3 or depth 2 with 0.5 shrink; prostate: depth 1 or depth 1). The appendix identifies a vacuous medical stop-condition branch caused by indexing; the reported medical router is the fixed-depth-per-bucket behavior, not a geometry-triggered stop. The authors also disclose four design choices made with an evaluation split visible in the M&Ms design process.

**Harmful accepted area (HA):** for each disagreement component of at least 16 voxels (medical), compare source and adapted error rates against ground truth. HA is the area of harmful retained components divided by the *full* disagreement area, including components below the minimum size. HA=0 is trivial under full rollback, so the paper reports it beside Dice, deployed steps, edit coverage, and matched-quota controls. HA is a local edit-risk metric, not global Dice change.

**Target distinction:** the paper reports that none of its evaluated signals predicts case-level Dice degradation well (AUROC 0.37–0.56), while they rank HA-level harm better. It also reports that at matched quota the ranking is not better than random on Prostate158. This is an important limitation, not evidence that our proposed Dice predictor will work.

**Limitations and caveats from the paper itself:**
- The controller requires a labeled holdout; its “label-free” claim applies to the online decision, not the full pipeline.
- Four design choices were made with an evaluation split visible in the main M&Ms design search.
- The authors describe the 90% HA reduction on M&Ms as potentially affected by selection; their frozen-design transfer to Prostate158 and prostate OOD-all reports smaller reductions (39–42%).
- On prostate OOD-all, the router lowers HA but also reduces Dice relative to the deployable fixed-1 baseline. Lower HA does not automatically mean higher Dice or net benefit.
- At matched quota on Prostate158, the case ranking is not better than random; much of the reduction can come from deploying fewer updates rather than selecting better cases.
- The authors explicitly identify “the same keep-or-revert decision on test-time-adapted foundation segmenters” as open work.

**Overlap with our initial proposal:** very high at the problem-framing level. A generic per-case reliability gate, rollback controller, or calibration-only contribution is not a defensible novelty claim.

**Potentially differentiating dimensions to test—not novelty claims:**
1. **Foundation-model extension:** apply a reliability controller to SAM / SAM-TTA, which the paper identifies as an open direction. This alone may be incremental; it must reveal SAM-specific behavior or new technical constraints.
2. **Stateful online adaptation:** SAM-TTA's archived implementation carries student / LoRA, prompt encoder, SBCT, EMA teacher, optimizer, scheduler, and running state across the stream. This differs from episodic per-case reset. The controller must handle state-dependent trajectories and exact rollback without corrupting future cases.
3. **Global quality-change prediction:** predict paired per-case `delta_dice` and `delta_hd95`, not only HA. Their reported failure to predict case-level Dice makes this a challenging hypothesis.
4. **Prompt-conditioned reliability:** separate reliability conditional on oracle prompts from reliability under a prompt-independent protocol.
5. **Complete transactional rollback:** restore every mutable part of the continual SAM-TTA state, not just select a previously saved episodic model checkpoint.

A faithful fragmentation / COQR-style baseline must be implemented or reproduced before the proposed evaluator. Compare at matched coverage, update count, and compute; include random matched-quota and no-adaptation controls. Report HA and global Dice / HD95 separately. HA=0 can be achieved trivially by rollback, so it must always be paired with coverage and accuracy.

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
4. no-adaptation and matched-coverage / matched-compute / random-quota controls;
5. a fair prompt protocol;
6. leakage-safe calibration and final-test splits.

If a learned `delta_dice` predictor does not outperform simple disagreement / fragmentation signals, simplify the method and report the negative result.

## Required next literature actions

- [x] Read the main method, signal definitions, controller, and limitations of arXiv:2609.20700.
- [x] Inspect its supplement sections on design provenance and frozen-design transfer.
- [ ] Verify the latest version / venue status of arXiv:2609.20700 and arXiv:2611.28122 before manuscript submission.
- [ ] Verify PATS paper identifier / venue; code-level prompt provenance is now audited.
- [ ] Inspect PATS's full PAL / E-SBCT ablations and reproduce its shared-box protocol if used as a comparator.
- [ ] Verify EATA-C's segmentation datasets, adaptation unit, and official implementation.
- [ ] Search for any additional work published after these preprints before finalizing novelty.
