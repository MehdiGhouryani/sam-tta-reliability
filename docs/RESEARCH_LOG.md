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
| [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700) (2026 arXiv preprint; ICLR 2027 review) | Episodic source-reset TTA; prediction-fragmentation statistics route a case to rollback / curtailed / less adaptation. The target is local harmful accepted area (HA), not paired global Dice benefit. | **Strongest direct comparator.** Per-case routing and rollback are prior art. The paper explicitly leaves keep-or-revert for adapted foundation segmenters open, but its reported gains are conditional and its benefit-ranking evidence is weak; see the second-pass audit below. |
| [HD-TTA](https://papers.miccai.org/miccai-2026/0449-Paper3549.html) (MICCAI 2026) | Per-case Gatekeeper; if flagged, optimizes competing compact/diffuse output logits and selects the safer result. Backbone weights remain frozen. | Per-case no-go gating and unsupervised safe-output selection are prior art. The unit is a case's logits, not a candidate model-weight update or full-state transaction. The paper uses geometric thresholds and reports nontrivial latency; notebook-level reproduction remains open. |
| [ReGA](https://papers.miccai.org/miccai-2026/1043-Paper1573.html) (MICCAI 2026) | SICE combines MC-dropout overlap, boundary consistency, and confidence; TAFR stores high-SICE features; RCL and mean-teacher losses update the model online. | Reliability-guided continual medical TTA is established. It changes feature/pseudo-label/update weighting; it does not expose a per-case post-update commit/rollback decision. Official code is inspected, with portability and paper/code configuration caveats recorded below. |
| [TEGDA / TEGDA+](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) (MICCAI 2025; extended-code branch) | TEGDA ADIC estimates sample quality from dropout agreement and confidence. TEGDA+ adds a Fisher-guided source restoration step. | Quality estimation and partial restoration are prior art. In pinned 3D code, squared current-loss gradients act as the Fisher proxy; only the EMA encoder is restored, decoder restoration is commented out, and computed layer-normalized Fisher scores are not used by the selection loop. This is not full state rollback. Journal metadata remains to verify. |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) (CVPR 2024) | Ten-pass dropout agreement, entropy-normalized and EMA-smoothed, estimates current adapted-model accuracy; reset if estimate is below 20% or drops by more than 2 points across two 5-sample windows. | Label-free quality estimation and recovery are prior art. The official reset restores model and optimizer, but the inspected path does not restore the memory bank. It is a smoothed absolute-accuracy estimate, not paired per-case update benefit. |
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
| [AETTA](https://github.com/taeckyung/AETTA) | `8a19f2d` | `evaluate_dropout` uses 10 dropout passes and prediction agreement; `aetta` entropy-normalizes and EMA-smooths the estimate; hard reset restores model + optimizer, but not scheduler or the saved memory snapshot. |
| [TEGDA](https://github.com/HiLab-git/TEGDA) | `2f51507` | Official code and online-evaluation path inspected; ADIC feeds quality-guided feature/model adaptation. |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus) | `4ed09a8` | Inspected 3D and 2D paths: current-loss gradient squares are the Fisher proxy; only EMA encoder restoration is active; decoder call is commented; normalized layer scores are computed but unused. |
| [SicTTA](https://github.com/HiLab-git/SicTTA) | `cc0f105` | Reviewed README and `sotas/sictta.py`: CCD, feature/image/mask/name pools, and similarity-based feature fusion. |
| [PATS](https://github.com/AIPMLab/PATS) | `62a7724` | Inspected `protocol/gen_boxes.py`: boxes are generated from GT masks. |
| [HD-TTA](https://github.com/kartikvi01091896/HD-TTA) | `5b61a8f` | Official release is notebook-based; source checkpoints and dataset files are not included. |
| [ReGA](https://github.com/Ren-ling/ReGA) | `a8f7254` | Official repository revision recorded; deeper implementation audit pending. |
| [Multi-Agent TTA](https://github.com/arco-group/Multi-Agent-TTA) | `f359dab` | Official repository revision recorded; deeper implementation audit pending. |
| [SAM-TTA](https://github.com/JianghaoWu/SAM-TTA) | `f69bcdb` | Existing project pin retained; code-parity review remains open. |
| [MIRA](https://hyeongyu-kim.github.io/mira/) | — | Official project page says code is coming soon. |
| [PEOA-CTA](https://github.com/lixiangcog/PEOA-CTA) | `33044be` | Official repo has only the OPTIC implementation; dual reliability and adapter-memory code inspected. No brain-tumour implementation in the public tree. |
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


## 7. Second source-verification pass — 2026-12-16

### COQR / *Should This Case Be Adapted?* — corrected interpretation

- **Status:** arXiv:2609.20700; submitted to ICLR 2027 and publicly discussed on [OpenReview](https://openreview.net/forum?id=Y0GXV3xKCU). It is **not an accepted ICLR paper**.
- **Method:** episodic source-reset segmentation TTA; one-step prediction-fragmentation features from source/adapted masks; thresholds fitted on a labeled holdout (M&Ms calibration n=20); case-level rollback / curtailed / less-restricted action. No labels or backward pass are needed at decision time.
- **Target:** the signal is designed to predict **harmful accepted area (HA)**, a local edit-risk measure. It does not directly estimate paired global `delta_dice` / `delta_hd95`; the paper itself concludes that risky adaptation is easier to identify than beneficial adaptation.
- **Evidence limits:** the 90% HA reduction on M&Ms comes from the benchmark whose evaluation split was visible during design. Frozen-design transfer reports smaller 39–42% HA reductions. A bootstrap of the 20-case calibration split changes the assigned bucket for a median 15.2% of evaluation cases. The paper reports that matched-quota random controls reproduce much of the HA reduction under other adaptation objectives.
- **Author response / review discussion:** the response does not establish a positive signal-ranking advantage for voxel-level net error on scorable cases, nor that the router improves on simply not adapting in the cardiac setting. Treat reviewer comments as concerns and author responses as claims; do not convert either into universal conclusions.
- **Still important:** per-case episodic rollback is direct prior art. The authors explicitly list the same keep-or-revert decision on test-time-adapted foundation segmenters as open. A SAM-TTA extension is therefore a possible application gap, not novelty by itself.

### HD-TTA — paper-level method audit

- **Source:** [MICCAI 2026 paper](https://papers.miccai.org/miccai-2026/0449-Paper3549.html); [official code](https://github.com/kartikvi01091896/HD-TTA), revision `5b61a8f`.
- A Gatekeeper skips confident cases; uncertain cases are processed by compact/diffuse logit refinements and an unsupervised representation-based selector. The nnU-Net backbone weights remain frozen; only case-specific output logits are optimized.
- **Implication:** this is a direct per-case safety gate, but not a model-weight update controller and not a full mutable-state rollback method. The paper's geometric thresholds and per-flagged-case optimization latency must be included in a fair compute comparison. Notebook-level reproduction is still pending.

### ReGA — paper and official-code audit

- **Source:** [MICCAI 2026 paper](https://papers.miccai.org/miccai-2026/1043-Paper1573.html); [official code](https://github.com/Ren-ling/ReGA), revision `a8f7254`.
- **Paper method:** SICE combines MC-dropout volumetric agreement, boundary discrepancy, and confidence; TAFR stores trusted features and retrieves similar features; RCL plus mean-teacher losses update the model online.
- **Code path:** `TA_eval.py → setup_ReGA → sota.ReGA.TTA`; `episodic=False`, one online adaptation step, feature bank, optimizer, and EMA teacher persist. The controller adjusts pseudo-label/features/losses; it does not decide whether to commit or rollback the completed case update.
- **Reproducibility notes:** `TAFR.ImgUpdate` constructs `Prototype_Pool(max=1)`, while the paper reports memory length M=10; `CSCS.evaluate_dropout` writes dropout predictions to a hard-coded Windows path on each pass; the second feature bank includes a dataset-specific hard-coded reshape. These are code-portability / paper-code-parity risks, not proof that the published method is invalid.

### ReDi-FM — direct frozen-SAM / consensus comparator

- **Source:** [IJCAI 2026 paper](https://ijcai.org/proceedings/2026/140); [official code](https://github.com/M4cheal/ReDi-FM), revision `f91ad7d`.
- **Method:** the target being adapted is ResUNet-34 or SegFormer-B0; SAM ViT-H is a **frozen external teacher**, not the adapted target. Source-model pseudo-labels generate structure-aware prompts; SAM's candidate output is selected using agreement with the source pseudo-label; uncertainty-driven hard distillation, class-balanced soft distillation, and a consensus-aware gate transfer knowledge while the target model adapts online.
- **Code check:** the inspected point-prompt function accepts a label argument but does not use it; prompts are derived from source predictions. Target masks are used for offline evaluation, not this prompt-selection path.
- **Implication:** frozen SAM guidance, pseudo-label agreement, uncertainty weighting, and consensus-gated adaptation are prior art. The distinction to test is that our target is SAM-TTA itself and our proposed controller would decide whether to retain a candidate update, rather than only weighting teacher-to-student distillation.

### PEOA-CTA — dual-reliability continual adaptation comparator

- **Source:** Li et al., *Information Fusion* 133 (2026), article 104256, [DOI](https://doi.org/10.1016/j.inffus.2026.104256); [official code](https://github.com/lixiangcog/PEOA-CTA), revision `33044be`.
- **Method:** a frozen ResUNet source backbone with trainable PEOA adapters; entropy and prototype-distance filters form a dual-reliability pseudo-label mask; reliable BCE plus AdaBN loss updates the adapter. A memory bank retrieves similar latent features and commits one latent per test case.
- **Code check:** `BBA.py` computes the entropy/prototype intersection, performs per-case optimizer steps, then calls `commit_memory()`. `ResUnet_TTA.py` freezes all parameters except `my_module` adapters. Target masks are used for metrics, not pseudo-label construction. No case-level rollback / source restoration was found in the inspected path.
- **Implication:** prototype + uncertainty reliability, frozen-backbone adapters, BN alignment, and persistent memory are prior art. The remaining distinction must be calibrated prediction of the candidate update's global incremental benefit and transactional accept/reject, not generic dual reliability.

### SAM-TTA upstream — prompt provenance and mutable state

- **Pinned source:** [JianghaoWu/SAM-TTA](https://github.com/JianghaoWu/SAM-TTA), revision `f69bcdb`.
- **Prompt audit:** `configs/config_brats.py` sets `prompt="box"`; `base_config.py` sets `get_prompt=False`. The runner calls `get_prompts(cfg, bboxes_test, gt_masks_test)`; `datasets/NII_test.py` constructs `bboxes_test` from the test GT mask; `utils/eval_utils.py` returns those boxes for box prompts and samples points from `gt_masks_test` for point prompts. Thus the inspected default box and point protocols are **oracle-prompt Track A**, not prompt-independent Track B. The adaptation losses are self-supervised, but the prompt source is still test-GT-derived.
- **State audit:** trainable LoRA and prompt-encoder parameters; EMA anchor updated after each case; SAM optimizer and scheduler; learnable Bezier transform and its separate optimizer; persistent `w_max` loss normalizer. A correct reject action must restore all of these, plus any RNG / dataloader state that affects reproducibility.
- **Decision:** retain the existing Track A / Track B separation. Track B must use an image-only test loader and an independent prompt source; do not reuse the upstream GT-derived prompt loader.

## 8. Revised gap assessment

1. A generic two-stage design built from uncertainty, prototype/KNN support, quality prediction, and rollback is not novel. COQR, AETTA, TEGDA/TEGDA+, ReGA, HD-TTA, ReDi-FM, and PEOA-CTA cover substantial parts of this space.
2. The candidate distinction remains narrow and unverified: predict the **paired incremental effect of a temporary update relative to the current pre-case state** in a stateful SAM-TTA stream, then use calibrated risk/benefit bounds to commit or restore the complete mutable state.
3. COQR is the strongest per-case routing comparator, but its target is HA and its own evidence does not establish reliable prediction of global benefit. A learned `delta_dice` / `delta_hd95` predictor must outperform fragmentation, predicted-IoU, uncertainty, and matched-quota random baselines.
4. ReDi-FM and PEOA-CTA make generic “dual reliability” or “consensus gate” language insufficient. Our target-model role and transaction semantics must be the real difference.
5. Prompt independence is a validity requirement, not a novelty contribution. The upstream SAM-TTA default prompts are oracle-derived.

## 9. Actions completed and next actions

**Completed this pass:** primary paper/code inspection for COQR, HD-TTA, ReGA, ReDi-FM, PEOA-CTA, and the pinned SAM-TTA prompt/state path; corrected the COQR interpretation; recorded exact code revisions and reproducibility caveats.

**Next, still within Phase 1:**
1. Verify the PEOA-CTA brain-tumour paper protocol / supplement; the public repository has no brain-tumour code path.
2. Complete exact supplement/version checks for COQR, GAIN, Forecasting, ReDi-FM, ReGA, TACT, Feature-Space Consistency, and EviATTA; keep peer-review status explicit.
3. Compare GAIN-style prediction correction, Feature-Space early termination, TACT temporary reset, and EviATTA active annotation against the proposed method component by component.
4. Cross-check TEGDA+ and AETTA source audits against paper supplements and exact experimental settings.
5. Freeze one falsifiable gap statement with explicit disconfirming outcomes; do not start the five-arm study or train the benefit predictor yet.


## 10. New 2026–2027 prior art — third search pass

| Work | Verified mechanism | Exact overlap / boundary |
|---|---|---|
| [GAIN](https://arxiv.org/abs/2609.36655), ICLR 2027 under review | History-derived target correction; posterior-predictive source-relative gain; per-sample intervention coefficient `lambda∈[0,1]`; frozen ViT-B/16, no parameter updates | **Strongest conceptual gain comparator.** It controls a prediction correction from target statistics, not a candidate SAM weight update. Reviewers question class-imbalance assumptions and evaluator bias; no official code found. |
| [Forecasting When TTA Will Fail](https://acceptodds.com/papers/iclr2027-20848), ICLR 2027 under review | Pre-batch gate from predicted class composition and response to BN statistics; source-calibrated linear forecast; also reports a label-free `ΔH≤0` rule | **Strong pre-update gate comparator.** BN-specific and batch-level; requires source calibration for the full gate; not a SAM / promptable segmentation update. No public code yet. |
| [Feature-Space Consistency](https://doi.org/10.1109/IJCNN69854.2026.11728790), IJCNN 2026 | Feature-space consistency, entropy-guided gradient alignment, trusted updates first, hard-sample refinement, early termination if evidence is insufficient; BN-affine only, batch size 1 | **Direct Evidence-Sufficiency overlap.** The generic two-stage/early-stop concept is prior art. Public code repo revision `07b758a` contains README only. |
| [TACT](https://openaccess.thecvf.com/content/CVPR2026F/papers/Ji_Wake_the_Sleeping_Weights_Sparsely-Activated_Continual_Test-Time_Adaptation_for_Medical_CVPRF_2026_paper.pdf), CVPR Findings 2026 | Persistent sparse domain alignment plus per-sample refinement on inactive weights; per-sample weights are reloaded from persistent target model before the next case | **Direct temporary-update/reset overlap.** It does not estimate update benefit or selectively accept the temporary step. Code revision `90d15bc`; model parameters reset, but optimizer moments and the frequency memory persist. |
| [EviATTA](https://arxiv.org/abs/2603.14666), arXiv v2 14 Dec 2026; README labels AAAI 2027 | Dirichlet uncertainty decomposition; image/pixel active sampling; sparse point annotations; SAM-Med2D image-encoder LoRA and replay | **Direct medical-SAM/evidence overlap.** Requires sparse test annotations and GT-derived initial box prompts, so not fully label-free / Track B. Code revision `d3ae0d1` says release forthcoming; no implementation yet. |
| [Reliability-Gated TTA](https://acceptodds.com/papers/iclr2027-16515), ICLR 2027 under review | Pixel gate from entropy, aligned-view disagreement, boundary disagreement; source-posterior anchor; BN-affine updates | **Direct medical pixel-reliability overlap.** Reported DDTI Dice decreases and STU gains are marginal; reviews request entropy-only / random gates and stronger update-magnitude controls. No code found. |

### TACT implementation detail

- At each case, `model.load_state_dict(target_model.state_dict())` restores the persistent Stage-1 model; Stage 1 then updates `target_model`. Stage 2 performs sample-specific inactive-weight refinement but does not copy those parameters back to `target_model`; the next case therefore discards the Stage-2 parameter changes.
- The same SaRA optimizer is retained across cases; its Adam moments / step counter are not restored with model weights. The FFT memory bank is also updated and persists. TACT is therefore parameter-reset, not a complete optimizer-and-memory transaction.

### GAIN interpretation

- The evaluator's posterior-predictive gain is explicitly a **working-model expected correction gain**, not a lower bound on oracle gain. It controls the interpolation between source prediction and history-derived correction; it does not evaluate the result of an actual model-weight update.
- It uses class-conditional Gaussian target statistics and a frozen source model; the paper evaluates classification benchmarks, not medical segmentation. Public review raises class-imbalance and count-based uncertainty concerns.

## 11. Updated research conclusion

- “Evidence sufficiency / early termination” is already explicit in Feature-Space Consistency; “gain decides intervention” is explicit in GAIN; pre-update skip gates exist in Forecasting When TTA Will Fail; temporary per-case update/reset exists in TACT; evidential SAM adaptation exists in EviATTA.
- A defensible gap, if any, must therefore be the **counterfactual benefit of an actual candidate SAM-TTA model update** (not only prediction correction, pseudo-label reliability, or a BN-statistics forecast), evaluated for each case in a stateful promptable medical segmentation stream, with calibrated commit/rollback and exact restoration of model, optimizer, teacher, transform, and memory state.
- This is still a hypothesis. It must beat GAIN-style source-relative prediction correction, COQR fragmentation, TACT-style temporary refinement, Feature-Space early-stop, reliability-only gates, and matched-random / no-adapt controls.
