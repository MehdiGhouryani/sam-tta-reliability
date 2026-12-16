# Related-work gap analysis

> Prior-art evidence and open literature checks. This document does not set the implementation sequence; see the [project roadmap](ROADMAP.md).

**Status: preliminary overlap analysis; full source/version verification and novelty review remain open.** See [Related-work matrix](RELATED_WORK_MATRIX.md) and the active [supervisor meeting plan](SUPERVISOR_MEETING_PLAN.md).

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

## Recent medical-segmentation TTA and stopping baselines (2025–2026)

### SicTTA: Single-image continual test-time adaptation for medical image segmentation

- Wu et al., *Medical Image Analysis*, Volume 108, Article 103859, February 2026.
- DOI: https://doi.org/10.1016/j.media.2025.103859
- PubMed: https://pubmed.ncbi.nlm.nih.gov/41207141/

SicTTA targets single-image continual medical segmentation. It selects source-friendly target images using class-compact-density analysis, maintains a FIFO pool of source-friendly images / features, and uses similarity-driven feature fusion with source-aligned batch enhancement for later images. It reports results on fundus and heart segmentation.

**Overlap:** it is a direct contemporary continual medical-segmentation TTA baseline and already addresses per-image suitability / selection for adaptation. A broad claim that the project introduces evidence-based sample selection for medical TTA would overlap.

**Difference to test:** SicTTA selects source-friendly samples and stabilizes feature statistics; it does not, in the published abstract, estimate the paired counterfactual effect of a completed SAM-TTA update and transactionally restore the full student / anchor / SBCT / optimizer state. Include it as an external method only if the dataset, model, and prompt protocol can be matched fairly.

### CertainTTA: Estimating uncertainty for test-time adaptation on medical image segmentation

- Dong et al., DOI: https://doi.org/10.1016/j.inffus.2025.103300
- Publisher record: https://www.sciencedirect.com/science/article/pii/S1566253525003732

CertainTTA constructs a probabilistic source model using variational inference and Gaussian parameter priors, then estimates target-prediction uncertainty from the predictive posterior.

**Overlap:** uncertainty estimation for medical segmentation TTA is already established. Entropy or uncertainty alone cannot be presented as a novel Evidence Sufficiency signal.

**Difference to test:** the proposed SAM-TTA controller would use uncertainty only as one feature and would have to demonstrate added value for predicting incremental paired quality change and deciding whether to commit a completed update. Compare its uncertainty signal / calibration where implementation permits.

### Uncertainty-guided test-time optimization for longitudinal medical imaging

- Chun et al., *Medical Physics*, 53(1), e70206, January 2026.
- DOI: https://doi.org/10.1002/mp.70206
- PubMed: https://pubmed.ncbi.nlm.nih.gov/41423658/

This work selects a patient-specific personalization checkpoint by minimizing predictive uncertainty (MC Dropout or deep ensembles) using longitudinal prior scans.

**Overlap:** uncertainty-guided stopping / checkpoint selection for patient-specific segmentation is already published. A generic uncertainty-based stop rule is not a novel contribution.

**Difference to test:** the setting relies on longitudinal patient-specific prior scans and selects a checkpoint along a personalization trajectory; our candidate is a per-case accept / rollback decision in a SAM-TTA stream, where a rejected update must restore all optimizer, teacher, SBCT, and running state. This distinction needs a direct experiment.

### When Online Adaptation Hurts: Parameter-Frozen Test-Time Ensembling for Continual Medical Image Segmentation

- Huang, arXiv:2609.21412, 18 September 2026.
- Preprint: https://arxiv.org/abs/2609.21412

This work proposes parameter-frozen inference enhancement through anatomy-preserving scale / flip views and probability averaging, reporting improved cardiac MRI stream results over source-only and several online-adaptation baselines in its reported setup.

**Implication:** source-only and standard SAM-TTA are not enough as the only non-adaptive references. If feasible under the same architecture / prompt constraints, include a parameter-frozen multi-view ensemble as a strong inference-only control. Do not assume adaptation is necessarily preferable.

## Other related direction

### Balanced Prompt Adaptation against Entropy-Induced Collapse for Episodic Test-Time Binary Segmentation

- arXiv: https://arxiv.org/abs/2609.21743 (v2 dated 10 December 2026).
- Introduces class-balanced anchors and prompt adaptation for episodic binary segmentation using vision-language prototypes, with frozen visual encoders.

This is not a direct SAM comparator, but it is relevant to prompt adaptation and the instability of entropy-driven binary segmentation.

## Additional direct prior art: quality estimation, calibrated monitoring, and SAM-specific TTA

### When Is Test-Time Adaptation Identifiable from Unlabeled Evidence?

- Jhawar and Wang, arXiv:2609.11235v1, 10 September 2026.
- Paper: https://arxiv.org/abs/2609.11235

This paper asks whether the unlabeled evidence channel is sufficient to identify the best TTA action at all. It formalizes **oracle-action identifiability** and proves that if two deployment worlds look identical through the permitted evidence but have different best actions, no selector using that evidence can reliably choose correctly—even with a perfect predictor and unlimited data. It also shows that order-blind summaries can fail when stateful TTA is sensitive to stream order, and that richer evidence can sometimes resolve the ambiguity.

**Overlap:** extremely direct conceptual overlap with the professor's Evidence Sufficiency stage. The general principle “check whether the available unlabeled evidence is enough before trusting a selector” is already formalized. We must not claim this principle alone as new.

**Difference to test:** this paper studies identifiability of deployment-level TTA actions and evidence channels, mainly on classification benchmarks. The SAM-TTA project could operationalize a case-conditional support test for a completed medical-segmentation update and combine it with a calibrated prediction of paired per-case `delta_dice` / `delta_hd95`. This is an application / operationalization hypothesis, not a proven theoretical novelty. We should derive testable ambiguity checks rather than merely adding a KNN distance threshold.

### TEGDA: Test-time Evaluation-Guided Dynamic Adaptation for Medical Image Segmentation

- Zhou et al., MICCAI 2025, LNCS 15965, pp. 628–637.
- Paper: https://papers.miccai.org/miccai-2025/0906-Paper2263.html
- Code: https://github.com/HiLab-git/TEGDA

TEGDA proposes ADIC (Agreement with Dropout Inferences calibrated by Confidence), based on MC-dropout agreement adjusted by confidence, as an online segmentation-quality estimate. It uses ADIC to guide feature fusion from a memory bank, teacher-model updates, and loss weighting in a continual student–teacher TTA framework. The MICCAI paper evaluates on M&Ms cardiac and BraTS2023 brain-tumour segmentation. Its author feedback specifies 10 dropout inferences with dropout rate 0.5; the authors report 2.58 s on BraTS-PED versus 14.77 s for CoTTA in their stated setup.

**Overlap:** very high with estimating reliability from unlabeled predictions and using that estimate to regulate medical-segmentation adaptation. ADIC already provides a label-free quality score for segmentation predictions, so a generic uncertainty / agreement score is not novel. The MICCAI paper is a direct medical-segmentation comparator and must be studied before claiming novelty for Evidence Sufficiency or calibrated prediction quality.

**Difference to test:** TEGDA uses quality estimates to weight pseudo-labels and update a feature bank / teacher. Our candidate would predict the paired per-case change from source SAM to a completed SAM-TTA candidate and make an explicit commit / rollback decision with a calibrated lower bound. This difference is a hypothesis, not proof of novelty. Compare against ADIC directly and measure the cost of repeated dropout inference / feature-bank computation.

### AETTA: Label-Free Accuracy Estimation for Test-Time Adaptation

- Lee et al., CVPR 2024, pp. 28643–28652.
- Paper: https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf
- arXiv: https://arxiv.org/abs/2404.01351

AETTA estimates the accuracy of an adapted model from prediction disagreement between the adapted model and multiple dropout inferences. It also proposes a model-recovery case study that resets the model after estimated accuracy degradation or a sudden drop.

**Overlap:** direct prior art for label-free post-adaptation quality estimation and recovery / rollback. Therefore, neither “estimate quality without GT” nor “reset after estimated degradation” is novel on its own.

**Difference to test:** AETTA's primary experiments are classification benchmarks and its target is adapted-model accuracy. Our proposed target is a paired segmentation benefit, `delta_dice` / `delta_hd95`, relative to the same case's source SAM prediction, with a calibrated decision interval and SAM-TTA's complete state restoration. This distinction needs an implementation-level comparison, not only wording.

### MORPHEUS: Meta Test-Time Adaptation via Neural Collapse Geometry

- Danilowski et al., ICLR 2026 Test-Time Updates (TTU) Workshop, main track (confirmed from the workshop paper and an author-affiliation research page). It is a workshop paper, not an ICLR 2026 main-conference paper.
- Paper: https://openreview.net/forum?id=YfyApJH1Rj
- Indexed paper summary: https://lacuna.tiptreesystems.com/work/morpheus-meta-test-time-adaptation-via-neural-collapse

MORPHEUS uses source-model entropy and neural-collapse-inspired embedding geometry to predict post-adaptation accuracy and select among candidate TTA methods before running adaptation, using regression models and one forward pass. Its demonstrated setting is unlabeled target batches for classification-style benchmarks and method selection; it does not perform a per-case transactional accept / rollback of a completed SAM-TTA update.

**Overlap:** close conceptual overlap with predicting adaptation benefit / post-adaptation performance from unlabeled evidence. The “predict benefit before accepting an update” framing is not sufficient as a novelty claim.

**Difference to test:** MORPHEUS studies method selection / estimated accuracy over target data and mainly classification-style settings; the SAM-TTA project would study a per-image paired quality change for a specific stateful medical segmentation update, with explicit uncertainty calibration and transactional commit / rollback. Its regression approach should be included as a conceptual baseline where features can be adapted.

### Monitoring Risks in Test-Time Adaptation

- Schirmer et al., NeurIPS 2025.
- Paper: https://proceedings.neurips.cc/paper_files/paper/2025/hash/746960ad49ddb47248970a0e1404230c-Abstract-Conference.html

This work extends sequential risk monitoring with confidence sequences to TTA, allowing stream-level alerts when performance criteria are violated despite the absence of test labels.

**Overlap:** calibrated risk monitoring under changing model states is already established. The paper focuses on sequential stream-level monitoring / alerting rather than per-case counterfactual benefit prediction and commit / rollback for SAM-TTA. It is a relevant statistical comparator and may inform stream-level safety monitoring.

### PATS: Prompt-Adaptive Test-Time Segmentation — code-level status

The public repository describes a SAM-based wrapper with prediction-derived box candidate refinement (PAL) and edge-aware SBCT. Its documented shared-box protocol starts from perturbed boxes generated from masks. Therefore, PATS is relevant to prompt refinement and robustness under an oracle-box protocol, but is not by itself a prompt-independent Track B solution. The exact paper identifier / venue remains unverified in this audit; cite the code repository rather than inventing a bibliographic record.

## Updated novelty assessment

The combined ingredients are already represented across prior work:

- evidence sufficiency / action identifiability: Jhawar & Wang (arXiv:2609.11235);
- single-image continual medical TTA / source-friendly sample selection: SicTTA (MedIA 2026);
- uncertainty-based medical TTA and checkpoint stopping: CertainTTA and Chun et al. (Medical Physics 2026);
- parameter-frozen continual inference enhancement: Huang (arXiv:2609.21412);
- per-case accept / rollback routing: COQR;
- prediction-fragmentation risk signals: COQR;
- label-free accuracy estimation and recovery: AETTA;
- medical segmentation quality estimation that guides TTA: TEGDA;
- post-adaptation accuracy prediction / TTA selection: MORPHEUS;
- calibrated local adoption of segmentation changes: RALC;
- sequential risk monitoring under TTA: Monitoring Risks in TTA;
- SAM prompt adaptation: PATS.

Consequently, the project must not claim novelty from simply combining “evidence sufficiency” with “calibrated benefit prediction.” Evidence sufficiency as a general prerequisite for TTA action selection has already been formalized; our stage must add a specific, measurable case-conditional support test in SAM-TTA or be removed. A defensible candidate contribution, if experiments support it, is the specific combination of:

1. a **case-conditional support / evidence-domain check** that rejects cases outside the validated feature-support region;
2. a **paired counterfactual quality-change predictor** for the candidate SAM-TTA update (`delta_dice` and boundary-quality change), rather than only absolute post-update accuracy or HA;
3. **calibrated lower-bound acceptance** with an explicit risk–coverage trade-off;
4. **transactional rollback of the full continual SAM-TTA state**, including optimizer, EMA teacher, prompt encoder, SBCT parameters, and running state;
5. evaluation under both oracle-prompt reproduction and a genuinely prompt-independent protocol.

Each item must be compared against its closest prior art. If the evidence-domain check adds no value beyond the predictor / COQR signals, remove it as the professor instructed. If the paired benefit predictor does not outperform AETTA / TEGDA / MORPHEUS-style estimates and simple fragmentation features, simplify the method rather than defending the original architecture.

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

## Open literature checks (not current execution order)

- [x] Read the main method, signal definitions, controller, and limitations of arXiv:2609.20700.
- [x] Inspect its supplement sections on design provenance and frozen-design transfer.
- [x] Verify MORPHEUS venue: ICLR 2026 Test-Time Updates (TTU) Workshop, main track; do not describe it as a main-conference ICLR paper.
- [ ] Verify the latest version / venue status of arXiv:2609.20700 and arXiv:2611.28122 before manuscript submission.
- [ ] Verify PATS paper identifier / venue; code-level prompt provenance is now audited.
- [ ] Inspect PATS's full PAL / E-SBCT ablations and reproduce its shared-box protocol if used as a comparator.
- [ ] Verify EATA-C's segmentation datasets, adaptation unit, and official implementation.
- [x] Add SicTTA (MedIA 2026), CertainTTA, and uncertainty-guided longitudinal TTO (Medical Physics 2026) to the overlap audit.
- [x] Add parameter-frozen multi-view inference as a possible strong non-adaptive control.
- [ ] Search for any additional work published after these preprints before finalizing novelty.
