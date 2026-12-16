# Related-work gap analysis

> Prior-art evidence and open literature checks. This document does not set the implementation sequence; see the [project roadmap](ROADMAP.md).

**Status: preliminary overlap analysis; full source/version verification and novelty review remain open.** See [Related-work matrix](RELATED_WORK_MATRIX.md) and the active [supervisor meeting plan](SUPERVISOR_MEETING_PLAN.md).

The initial idea—deciding whether a particular test case should keep a TTA update—is already directly addressed by recent work. The project must not claim this broad idea as novel.

## Closest work: per-case adaptation control

### Should This Case Be Adapted? Prediction Fragmentation Controls Test-Time Adaptation

- Authors: Lili Wang, Jing Li, Xiaowen Sun, Xiangyu Hu, Zhuangzhuang Gu, Jian Liu, Srihari Nelakuditi, Yan Tong.
- arXiv: https://arxiv.org/abs/2609.20700 (v1, 17 September 2026).
- Public review: https://openreview.net/forum?id=Y0GXV3xKCU
- **Status:** arXiv preprint submitted to ICLR 2027; do not describe it as an accepted ICLR paper.

**Setting and method:** episodic TTA resets to source weights on each case, performs an adaptation step, then uses prediction-fragmentation features (connected-component count, change in count, disagreement ratio, change in ratio, and disagreement-region entropy) to route the case to rollback, curtailed adaptation, or less restricted adaptation. Cut-points are fitted on a labeled holdout; the online decision itself uses predictions and no backward pass.

**Target:** harmful accepted area (HA), the fraction of edited area whose error worsens. HA is a local edit-risk measure, not the paired whole-case change in Dice / HD95 relative to the pre-update state. Crucially, the primary paper reports that none of its tested signals predicts case-level Dice degradation (AUROC 0.37–0.56), while the signals rank HA-level harm (AUROC 0.62–0.72). This is the most important target distinction for our comparison.

**What the primary paper reports:**
- On the M&Ms design benchmark, the router reduces HA from 0.129 to 0.013 at a matched Dice / update budget; however, the evaluation split was visible during the design process, so the 90% headline is not an unbiased estimate of transfer.
- Frozen-design transfer reports smaller HA reductions of 39% on Prostate158 and 42% on prostate OOD-all.
- The M&Ms calibration split has only 20 cases; bootstrap perturbation changes the assigned bucket for a median 15.2% of evaluation cases.
- Under other adaptation objectives, matched-quota random routing reproduces 69–86% of the HA reduction; the incremental value of ranking is therefore limited in those settings.
- The signal is sensitive to the geometry and scale of model edits. The paper reports a roughly 40× disagreement-scale difference between cardiac and fundus settings and states that absolute thresholds do not transfer without recalibration.
- HA's denominator is the controller-dependent edited area, so deployed HA is not monotone in the routing threshold and cannot be directly conformally certified by the paper's procedure; its fixed-denominator surrogate differs from deployed HA by 1.7×–4.0× across reported operating points. At decision time the signal is label-free, but thresholds and routing cut-points are fitted on labeled, per-domain holdouts. A rejected case still incurs the first probe update.

**Review / author-response caveat:** the public ICLR 2027 discussion questions whether the signal ranks clinically meaningful voxel-level harm and whether the router improves over no adaptation in the cardiac setting. The author response does not establish a positive ranking advantage on the scorable voxel-level metric or a clear improvement over simply not adapting there. Treat these as scoped evidence limitations, not a universal disproof of the method.

**Pipeline limitation:** “label-free” describes the decision at test time only. Thresholds are calibrated offline using labeled holdout data; the paper explicitly states that sites with no labeled calibration data are outside its scope.

**Overlap with our proposal:** very high. Per-case selective adaptation and rollback are already prior art. A generic reliability gate or a calibration-only contribution is not novel.

**Potentially differentiating dimensions to test—not novelty claims:**
1. **Foundation-model target:** apply the controller to SAM-TTA itself; the paper explicitly lists keep-or-revert on test-time-adapted foundation segmenters as open. This alone is only an application extension.
2. **Stateful online adaptation:** SAM-TTA carries LoRA, prompt-encoder, EMA-anchor, optimizer, scheduler, learnable input-transform, and running loss-normalization state across cases, unlike episodic source reset.
3. **Paired whole-case benefit:** predict per-case incremental `delta_dice_local` / `delta_hd95_local` relative to the current pre-case state, not only edited-area HA or absolute post-update accuracy.
4. **Complete transactional rollback:** restore every mutable component and verify that rejected cases do not change later predictions.
5. **Prompt-conditioned evaluation:** report oracle-prompt and genuinely prompt-independent protocols separately.

A faithful fragmentation baseline remains mandatory. Implement the source-vs-candidate features (component count/change, disagreement ratio/change, disagreement entropy) and compare them against the learned paired-benefit predictor at matched coverage, update count, and compute. Include random matched-quota and no-adaptation controls. Report HA, per-case paired delta Dice/HD95, global Dice/HD95, coverage, and retained useful updates separately. HA=0 can be achieved by rejecting all updates.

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

### TEGDA — medical segmentation quality estimation

- Zhou et al., MICCAI 2025, LNCS 15965, pp. 628–637. Paper: https://papers.miccai.org/miccai-2025/0906-Paper2263.html. Code: https://github.com/HiLab-git/TEGDA.
- ADIC (Agreement with Dropout Inferences calibrated by Confidence) estimates per-sample segmentation quality from MC-dropout agreement and confidence. It guides feature-bank fusion, ADIC-aware teacher EMA, and pseudo-label loss weighting; it is **not** used as an accept/reject decision for a completed candidate weight update.
- The MICCAI page explicitly says **Supplementary Material: Not Submitted**. Author feedback specifies 10 dropout inferences, dropout rate 0.5, independent domain evaluation from the source model, and volume-wise batches of slices. It notes 345 public M&Ms cases because 30 Canadian-center cases could not be downloaded. The response reports 2.58 s on BraTS-PED versus 14.77 s for CoTTA in its stated setup.
- Reviewers questioned ADIC's confidence calibration rationale, possible feature-fusion bias, reproducibility, and the marginal (<1 Dice point) contribution of AFFR/SMU; the authors replied with ablations and protocol details. Keep reviewer critique separate from author claims.
- **Overlap:** direct medical segmentation quality estimation, confidence calibration, and reliability-guided pseudo-label / teacher updates are prior art.
- **Difference to test:** our candidate would predict the paired per-case change from pre-case SAM to an actual candidate SAM-TTA update and explicitly commit / rollback full mutable state. This remains a hypothesis; compare ADIC directly and account for dropout inference cost.

### TEGDA+ — Fisher-guided partial source restoration

- Official extended-version code: https://github.com/HiLab-git/TEGDAplus, revision 4ed09a8. README lists BraTS-GLI, BraTS-PED, BraTS-MEN, and M&Ms, with 2D and 3D pipelines.
- The code computes squared current-loss gradients as a Fisher proxy for encoder and decoder. It computes normalized layer scores but does not use them in the selection loop. In both 3D and 2D paths, selective restoration is applied only to the EMA encoder; the decoder restoration call is commented out.
- **Difference:** this is partial restoration of teacher parameters, not per-case benefit estimation or complete rollback of student, teacher, optimizer, scheduler, and memory. The exact publication metadata for the extended journal version remains unverified.

### AETTA: Label-Free Accuracy Estimation for Test-Time Adaptation

- Paper: https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf
- Official code: https://github.com/taeckyung/AETTA, revision 8a19f2d.
- AETTA uses 10 dropout inferences to estimate prediction disagreement, scales the error by batch-aggregated entropy (alpha=3), and EMA-smooths the result (0.6 previous / 0.4 current). At time t, it estimates the absolute accuracy of the already-adapted model on batch Xt, then uses that same batch for adaptation.
- The paper evaluates classification only (CIFAR10-C, CIFAR100-C, ImageNet-C), with test batch size 64, 15 corruptions, and three seeds. It is not a medical-segmentation experiment or a paired estimate of candidate-update benefit.
- Paper reset text says reset below 20% estimated accuracy or when the recent five estimates are lower than the preceding five. Pinned code adds a 2-percentage-point margin to the five-vs-five comparison. hard_reset restores model + optimizer only; it does not reload the saved memory snapshot or scheduler / other estimator state.
- **Difference to test:** our target is paired per-case segmentation benefit, delta_dice / delta_hd95, of an actual candidate SAM-TTA update relative to the same case's pre-update state, with a calibrated decision interval and complete state restoration. This is a target/unit distinction to test, not an automatic novelty claim.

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

## Additional 2026 direct comparators and implementation audit

### HD-TTA — per-case safe output refinement

- Paper: https://papers.miccai.org/miccai-2026/0449-Paper3549.html (MICCAI 2026; Supplementary Material: Not Submitted).
- Code: https://github.com/kartikvi01091896/HD-TTA (revision `5b61a8f`; notebook-only release without checkpoints or data).
- A Gatekeeper skips cases using fixed geometric thresholds; uncertain cases undergo compact/diffuse logit refinement and an unsupervised representation-based selector. The nnU-Net backbone weights remain frozen; only per-case logits are optimized. Authors state thresholds were fixed across PED/MEN without target-specific tuning; the Gatekeeper uses an uncertainty ratio rather than max-logit confidence, so crisp confidently-wrong predictions can still be skipped.
- **Difference:** no candidate model-weight update and no full-state rollback. Include as a per-case safe-output baseline, not as a direct model-update transaction comparator.

### ReGA — reliability-guided continual medical TTA

- Paper: https://doi.org/10.1007/978-3-032-38072-2_53 (MICCAI 2026, LNCS 16881, pp. 556–566); official page: https://papers.miccai.org/miccai-2026/1043-Paper1573.html.
- Code: https://github.com/Ren-ling/ReGA, revision `a8f7254`.
- SICE combines MC-dropout volumetric Dice agreement, boundary HD95 consistency, and entropy calibration. TAFR stores high-SICE features; RCL enforces region-level anatomical consistency; SICE weights refined pseudo-label loss and adaptive EMA. Paper settings: batch 1, K=5, M=10, gamma=95, tau=70, beta=0.01.
- **Code parity / reproduction blocker:** official code instantiates the prototype pool with max=1, not M=10. README points to `ReGA_min/code`, but the tree contains `ReGA_main/code`; README-listed source/adapted checkpoints are absent from the tree. `TA_eval.py` / CSCS contain hard-coded Windows paths and dataset-specific feature reshape, and no pinned dependency manifest is provided. The runner reads target masks, but the adaptation call receives image/low-res input; GT is used for post-adaptation evaluation.
- **Difference:** reliability controls feature / pseudo-label / loss weighting, not whether to commit a completed update. MICCAI page says no supplement was submitted; reviewers questioned overlap with TEGDA and limited novelty, while the author response argues SICE boundary scoring and RCL are task-specific additions. This is direct medical reliability prior art, not a candidate-update benefit gate.

### ReDi-FM — frozen foundation model as external teacher

- Paper: https://doi.org/10.24963/ijcai.2026/140 (IJCAI 2026 Main Track, pp. 1252–1260).
- Code: https://github.com/M4cheal/ReDi-FM (revision `f91ad7d`).
- The adapted target is ResUNet-34 or SegFormer-B0; SAM ViT-H is frozen. Source pseudo-labels generate center/hard-point prompts; SAM candidates are selected by agreement with source predictions; uncertainty-driven hard distillation, class-balanced soft distillation, and a consensus-aware gate guide one online update per image.
- **Label-access nuance:** the runner loads target masks for metrics, but the inspected prompt selection and distillation losses use source/SAM predictions, not GT. A label parameter is passed into one prompt helper but is unused. Thus the objective is label-free, but the public runner is not mask-blind.
- **Difference:** this is SAM-guided adaptation of another model, not adaptation of SAM itself; its gate weights distillation rather than accepting/rejecting a completed update. Generic consensus-gating language is not novel.

### PEOA-CTA — dual reliability for parameter-efficient continual adaptation

- Paper: https://doi.org/10.1016/j.inffus.2026.104256 (Information Fusion 133, article 104256, September 2026).
- Official code: https://github.com/lixiangcog/PEOA-CTA, revision `33044be` (the paper's `lixiang007666` URL redirects here).
- The released OPTIC model freezes ResUNet and trains two PEOA adapters: one in the ResNet encoder and one before the segmentation head. The pseudo-label mask intersects low entropy / confidence with feature-prototype agreement. The objective is reliable BCE + weighted AdaBN loss; the default runner uses two per-case updates with one persistent Adam optimizer.
- Each PEOA module has a 64-slot FIFO latent memory with top-5 retrieval; memory is committed after inference. AdaBN also carries a per-sample counter. The inspected code has no candidate-update benefit estimator, per-case snapshot, accept/reject gate, or rollback.
- **Label-access nuance:** `BBA.py` builds the stream from target `train.csv` then `test.csv`; the dataloader reads masks. The update loss is built from model logits/features, and `y` is passed to metrics after the update. Therefore the objective is label-free, but the released runner is not mask-blind and aggregates metrics over the combined stream; it is not a ready-made image-only Track B runner.
- **Brain Tumor gap in the release:** the article abstract reports +6.3% Dice and its reference list includes the Menze et al. 2015 BraTS benchmark, but the accessible article preview only details OD/OC domains. The official repository tree and README contain OPTIC/Fundus code only, with no BraTS/brain/tumour path. The exact BraTS edition, modalities, source/target split, preprocessing, stream order, architecture, metric aggregation, and +6.3% calculation remain unverified.
- A separate owner repository, [STTA](https://github.com/lixiangcog/STTA), is a MICCAI 2024 cache-driven spatial TTA implementation; its README documents CHAOS CT-to-T2-SPIR MRI, and it is not PEOA. A BraTS-T2 config in that repository is only a possible lineage clue, not evidence of the PEOA Brain Tumor protocol. Older BraTS repositories under the same owner are standalone pre-2021 segmentation projects, not PEOA/CTA code.
- **Difference:** dual reliability, prototype support, uncertainty filtering, BN alignment, and persistent memory are prior art. PEOA is a strong medical reliability comparator, but not a like-for-like SAM update controller. Do not claim entropy-plus-prototype reliability as novel; obtain the full paper/supplement or author clarification before treating the Brain Tumor result as reproducible.

### SAM-TTA — pinned prompt and state audit

- Code: https://github.com/JianghaoWu/SAM-TTA (revision `f69bcdb`).
- `configs/config_brats.py` sets `prompt="box"`; `base_config.py` sets `get_prompt=False`. The adaptation runner calls `get_prompts(cfg, bboxes_test, gt_masks_test)`; `datasets/NII_test.py` derives test boxes from GT masks; `utils/eval_utils.py` returns those boxes for box prompts and samples point prompts from the GT mask. Thus the inspected default box and point protocols are oracle-prompt Track A, not Track B.
- The update state spans trainable LoRA / prompt-encoder parameters, EMA anchor, SAM optimizer and scheduler, learnable Bezier transform and its optimizer, and persistent loss-normalization state. A valid reject must restore all of them.
- The adaptation losses are self-supervised; this does not remove the GT-derived prompt dependency. Track B needs a separate image-only test loader and independent prompt source.

## New direct 2026–2027 comparators

### GAIN — source-relative gain decides prediction correction

- Paper: https://arxiv.org/abs/2609.36655; ICLR 2027 under review: https://acceptodds.com/papers/iclr2027-23113.
- GAIN keeps a frozen ImageNet-pretrained ViT-B/16 and recursive class-conditional Gaussian target statistics. The posterior-mean geometry proposes a history-based target prediction; a separate posterior-predictive evaluator integrates uncertainty in estimated class centers and chooses lambda in [0,1] along a source-to-proposal log-probability path by maximizing expected log-risk reduction.
- **Overlap:** source-relative expected gain, uncertainty-aware evaluation, and sample-specific reject / partial / full intervention are prior art. On ImageNet-C the paper reports 61.9% accuracy / 6.0% ECE versus 44.2% / 5.4% for the frozen source; realized gain uses labels only for retrospective evaluation.
- **Difference:** GAIN changes the prediction distribution, not model weights; it is classification CTTA, not medical segmentation. Its posterior-predictive optimum is only for the chosen path and working model, not a guarantee of realized target-risk improvement or an optimum over arbitrary predictions. No attributable official code was found.
- **Implication:** source-relative gain is not a novel framing. Our distinction must be the paired effect of an actual candidate SAM model update, not gain from a history-derived prediction correction.

### Forecasting When Test-Time Adaptation Will Fail — pre-update gate

- Paper: https://acceptodds.com/papers/iclr2027-20848; ICLR 2027 under review.
- Before each batch update, a source-calibrated linear gate uses predicted batch composition and the frozen model's response to the current batch's BN statistics. The authors also report a calibration-free ΔH≤0 rule. The full gate adds two frozen forward passes per batch; the paper reports collapse prevention for BN-based methods on class-/slide-ordered streams, while the simpler rule can be close on some skewed streams but sacrifices more adaptation on shuffled ImageNet-C.
- **Overlap:** predicts before an update whether to run or skip it; source fallback is an explicit safety action.
- **Difference:** BN-specific, per-batch, and tied to normalization-statistics failure; it does not inspect a completed candidate SAM/LoRA/prompt-encoder update. The full version depends on held-out labeled source calibration. Code is promised upon acceptance.
- **Implication:** pre-update risk gates and source-calibrated abstention are prior art; a post-update candidate-effect estimator must be compared separately.

### Feature-Space Consistency — evidence sufficiency and early termination

- Paper: https://doi.org/10.1109/IJCNN69854.2026.11728790; IJCNN 2026.
- Uses feature-space consistency, entropy-guided gradient alignment, trusted updates first, conditional hard-sample refinement, and early termination when reliable evidence is insufficient. It is evaluated on optic-disc/cup segmentation, batch size 1, updating BN affine parameters.
- **Overlap:** explicit two-stage evidence sufficiency / early-stop logic in medical segmentation.
- **Difference:** no paired benefit predictor for a completed candidate update and no full-state commit/rollback. Public code repository revision `07b758a` contains only README.
- **Implication:** “evidence sufficiency gate” alone cannot be the contribution.

### TACT — temporary per-sample update and reset

- Paper: https://openaccess.thecvf.com/content/CVPR2026F/papers/Ji_Wake_the_Sleeping_Weights_Sparsely-Activated_Continual_Test-Time_Adaptation_for_Medical_CVPRF_2026_paper.pdf
- Code: https://github.com/M4cheal/TACT, revision `90d15bc`.
- Stage 1 updates a persistent target model using sparse inactive parameters. Stage 2 refines the current sample using remaining inactive weights; at the next sample, the model is reloaded from the persistent Stage-1 target model, discarding Stage-2 parameter changes.
- **Overlap:** medical segmentation, per-sample temporary updates, and parameter reset to avoid cross-case interference.
- **Difference:** the temporary update is not accepted/rejected based on predicted benefit. The same optimizer state and FFT memory persist across cases, so parameter reload is not a complete transaction rollback.

### EviATTA — evidential active adaptation of medical SAM

- Paper: https://arxiv.org/abs/2603.14666 (v2, 14 Dec 2026; README labels AAAI 2027).
- Uses Dirichlet evidence to split distribution and data uncertainty; selects shifted images and ambiguous pixels for sparse annotation; adapts SAM-Med2D image-encoder LoRA with prompt consistency, replay, and unlabeled feature consistency.
- **Overlap:** evidential uncertainty, sample/pixel selection, and LoRA adaptation of a medical SAM.
- **Difference:** it is active TTA with sparse human annotations and GT-derived initial box prompts; not fully label-free or prompt-independent. Code revision `d3ae0d1` says release forthcoming.
- **Implication:** evidential uncertainty and SAM-specific uncertainty-guided adaptation are prior art; our setting must state its no-test-label and prompt-source assumptions clearly.

### Reliability-Gated TTA — pixel-level medical reliability gate

- Paper: https://acceptodds.com/papers/iclr2027-16515; ICLR 2027 under review.
- Combines entropy, aligned-view disagreement, and boundary-response disagreement into a pixel gate; reliable pixels guide losses, excluded pixels are anchored to source posterior; only BN-affine parameters update.
- Reported DDTI Dice decreases and STU gains are marginal. Reviewers ask for entropy-only / random-gate controls and larger update-magnitude sensitivity checks.
- **Implication:** pixel-level reliability masks and source anchoring are prior art; the negative result warns that error enrichment alone does not prove that gating improves segmentation.

### ToCoTTA — topology as prior, monitor, and repair

- Paper: https://acceptodds.com/papers/iclr2027-7236; ICLR 2027 under review.
- Uses source-classifier-derived inter-class topology to refine online prototypes, monitor reliability, throttle entropy updates, and restore drifting parameters in 3D point-cloud classification CTTA.
- **Overlap:** explicit Prior / Monitor / Repair architecture, reliability monitoring, adaptive update throttling, and parameter restoration.
- **Evidence boundary:** authors explicitly state that the monitor measures structural reliability of the evolving representation, not harmful individual gradient updates. They report within-domain ShapeNet-C Pearson correlations of 0.61 / 0.59 / 0.63, non-IID Dirichlet-stream ablations, and comparisons with normalized-entropy gating and matched fixed restoration.
- **State boundary:** trust scaling reduces actual update magnitude by 51.1% when g<0.2, but Adam momentum can still update parameters at g=0; optimizer steps are not skipped and moments are not reset. Optimizer state is retained during restoration. This is gradual repair, not transaction rollback. It is point-cloud classification, not medical segmentation; no official code was found.

### RMemSafe — source-reliability-gated anchoring

- Paper: https://arxiv.org/abs/2605.14063; ICLR 2027 under review: https://acceptodds.com/papers/iclr2027-45384.
- Defines R_src=max(0,1−H_src) from normalized entropy of the frozen source. This scalar gates the L2 source anchor, source-expert agreement filter, and source-divergence term. As source entropy approaches one, those source-coupled terms vanish and the objective reduces to ROID base losses plus marginal calibration.
- **Overlap:** source reliability gates and dynamically weighted anchoring are prior art.
- **Difference / scope:** this is a source-trust gate, not an estimate of the incremental benefit of a candidate update. The authors explicitly test and acknowledge that a confidently wrong low-entropy source is not detected. No official GitHub code link is present in the paper.

## Updated novelty assessment

The combined ingredients are already represented across prior work:

- evidence sufficiency / action identifiability: Jhawar & Wang (arXiv:2609.11235);
- single-image continual medical TTA / source-friendly sample selection: SicTTA (MedIA 2026);
- uncertainty-based medical TTA and checkpoint stopping: CertainTTA and Chun et al. (Medical Physics 2026);
- parameter-frozen continual inference enhancement: Huang (arXiv:2609.21412);
- per-case accept / rollback routing: COQR; per-case no-go / safe-output refinement: HD-TTA; source-relative gain intervention: GAIN; pre-update skip forecasting: Forecasting When TTA Will Fail; topology prior/monitor/repair: ToCoTTA; source-reliability-gated anchoring: RMemSafe;
- prediction-fragmentation risk signals: COQR;
- label-free accuracy estimation and recovery: AETTA;
- medical segmentation quality estimation that guides TTA: TEGDA and ReGA; dual-reliability pseudo-labeling: PEOA-CTA; frozen-SAM consensus distillation: ReDi-FM; evidential SAM active TTA: EviATTA; two-stage evidence-gated TTA: Feature-Space Consistency; temporary per-sample reset: TACT;
- post-adaptation accuracy prediction / TTA selection: MORPHEUS;
- calibrated local adoption of segmentation changes: RALC;
- sequential risk monitoring under TTA: Monitoring Risks in TTA;
- SAM prompt adaptation: PATS; frozen SAM as an external CTTA teacher: ReDi-FM.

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
- [x] Check the public ICLR 2027 review / author-response discussion for arXiv:2609.20700; it remains a preprint under review, not an accepted conference paper.
- [ ] Verify the latest version / venue status of arXiv:2611.28122 before manuscript submission.
- [ ] Verify PATS paper identifier / venue; code-level prompt provenance is now audited.
- [ ] Inspect PATS's full PAL / E-SBCT ablations and reproduce its shared-box protocol if used as a comparator.
- [ ] Verify EATA-C's segmentation datasets, adaptation unit, and official implementation.
- [x] Add SicTTA (MedIA 2026), CertainTTA, and uncertainty-guided longitudinal TTO (Medical Physics 2026) to the overlap audit.
- [x] Add parameter-frozen multi-view inference as a possible strong non-adaptive control.
- [x] Add HD-TTA, ReGA, ReDi-FM, and PEOA-CTA to the direct-overlap audit.
- [x] Verify SAM-TTA's default test-prompt provenance from the pinned official code.
- [x] Resolve and inspect PEOA-CTA's official optic-disc code; confirm the public repository has no brain-tumour code path.
- [ ] Obtain the full PEOA-CTA paper/supplement or author clarification for the Brain Tumor dataset edition, modalities, source/target split, stream order, architecture, and +6.3% Dice calculation; the public code and accessible preview do not specify these.
- [ ] Search for any additional work published after these preprints before finalizing novelty.
