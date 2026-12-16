# Research log — Phase 1

> **Single compact record** of verified findings, code audits, decisions, and next actions. Detailed comparisons live in [RELATED_WORK_MATRIX](RELATED_WORK_MATRIX.md) and [RELATED_WORK_GAP_ANALYSIS](RELATED_WORK_GAP_ANALYSIS.md).

**Updated:** 2026-12-16  
**Phase:** 1 — prior-art investigation  
**Status:** In progress. No defensible novelty claim is established.

## 1. Scope and rules

Current milestone: identify direct prior art, verify primary papers / supplements / official code, narrow a falsifiable gap, and prepare the supervisor discussion.

- No five-arm feasibility experiment, benefit-model training, threshold fitting, or full SAM-TTA integration in this phase.
- Separate paper claims, reviewer concerns, author responses, code observations, and our hypotheses.
- No test Ground Truth in Track B prompts, features, calibration, or decisions.
- A label-free test-time decision may still rely on labeled offline calibration; state that dependency explicitly.

## 2. Direct and adjacent prior art

| Work | What it already covers | Boundary / implication for this project |
|---|---|---|
| [COQR / Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700) — ICLR 2027 under review | Episodic per-case prediction-fragmentation routing, rollback, and curtailed adaptation; calibrated on labeled holdout (n=20). | Strongest direct router. Target is local harmful accepted area (HA), not paired global Dice/HD95 benefit. M&Ms headline is design-selected; transfer is smaller; bootstrap changes median 15.2% of bucket assignments; matched-random controls often recover much of HA reduction. Authors leave foundation-segmenter keep/revert open. |
| [GAIN](https://arxiv.org/abs/2609.36655) — ICLR 2027 under review | Posterior-predictive source-relative gain decides per-sample strength of a history-derived prediction correction. | Strongest conceptual gain comparator. Frozen classifier; no model-weight update or medical segmentation. Evaluator is a working-model expected gain, not a bound on oracle gain; reviews question class-imbalance assumptions. |
| [Forecasting When TTA Will Fail](https://acceptodds.com/papers/iclr2027-20848) — ICLR 2027 under review | Pre-batch gate predicts whether a BN-based update should run, using predicted batch composition and response to BN statistics; source-calibrated and also reports a label-free ΔH rule. | Direct pre-update skip gate, but BN-specific and batch-level; not SAM/LoRA update control. Code promised on acceptance. |
| [Feature-Space Consistency](https://doi.org/10.1109/IJCNN69854.2026.11728790) — IJCNN 2026 | Trusted updates first, conditional hard-sample refinement, feature-space consistency, and early termination when evidence is insufficient. | Direct medical-segmentation overlap with Evidence Sufficiency. Updates BN affine parameters; no paired candidate-update benefit or full rollback. |
| [TACT](https://openaccess.thecvf.com/content/CVPR2026F/papers/Ji_Wake_the_Sleeping_Weights_Sparsely-Activated_Continual_Test-Time_Adaptation_for_Medical_CVPRF_2026_paper.pdf) — CVPR Findings 2026 | Persistent sparse domain alignment plus temporary per-sample inactive-weight refinement, with parameters reloaded before the next case. | Direct temporary-update/reset overlap, but no benefit-based accept/reject gate. Optimizer moments and FFT memory persist. |
| [EviATTA](https://arxiv.org/abs/2603.14666) — arXiv v2, 14 Dec 2026; README labels AAAI 2027 | Evidential uncertainty decomposition, shifted-sample / ambiguous-pixel selection, sparse point annotations, and SAM-Med2D LoRA adaptation. | Direct medical-SAM/evidence overlap, but active-label setting with GT-derived initial boxes; not fully label-free or prompt-independent. |
| [Reliability-Gated TTA](https://acceptodds.com/papers/iclr2027-16515) — ICLR 2027 under review | Pixel gate from entropy, aligned-view disagreement, and boundary disagreement; source-posterior anchoring; BN-affine updates. | Direct medical reliability gate. Reported DDTI Dice declines and marginal STU gain; reviews request entropy-only / random gates and stronger update-magnitude controls. |
| [ToCoTTA](https://acceptodds.com/papers/iclr2027-7236) — ICLR 2027 under review | Source class topology acts as prior, monitor, and repair signal; throttles adaptation and restores parameters in 3D point-cloud CTTA. | Strong prior/monitor/repair overlap, but the monitor is domain-level topology reliability, not harmful individual-update detection; point-cloud classification, not medical segmentation. Optimizer state is intentionally retained during parameter restoration. |
| [RMemSafe](https://acceptodds.com/papers/iclr2027-45384) — ICLR 2027 under review | Frozen-source normalized entropy gates source anchoring and source-expert agreement in CTTA. | Source-reliability gating is prior art, but it does not estimate candidate-update benefit; entropy can miss confidently wrong sources. |
| [HD-TTA](https://papers.miccai.org/miccai-2026/0449-Paper3549.html) — MICCAI 2026 | Per-case Gatekeeper and compact/diffuse logit refinement with a frozen nnU-Net backbone. | Safe-output selection, not model-weight update or full-state rollback. |
| [ReGA](https://papers.miccai.org/miccai-2026/1043-Paper1573.html) — MICCAI 2026 | SICE reliability, trusted feature bank, region contrastive learning, and EMA teacher updates. | Reliability guides feature/pseudo-label/loss weighting, not completed-update commit/rollback. |
| [ReDi-FM](https://ijcai.org/proceedings/2026/140) — IJCAI 2026 | Frozen SAM teacher, source-pseudo-label prompts, uncertainty-weighted distillation, and consensus gate. | SAM guides another target model (ResUNet/SegFormer); gate weights distillation, not SAM update acceptance. |
| [PEOA-CTA](https://doi.org/10.1016/j.inffus.2026.104256) — Information Fusion 133 (September 2026) | Frozen ResUNet backbone with two trainable PEOA adapters; low-entropy + feature-prototype pseudo-label mask; AdaBN; persistent 64-slot / top-5 latent memory. | Dual reliability, prototype support, uncertainty filtering, BN alignment, adapter-only online updates, and memory are prior art. No candidate-update benefit gate or per-case rollback in released code. Paper reports a brain-tumour result, but its protocol is not verifiable from the public code / accessible article preview. |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) — CVPR 2024 | Ten-dropout disagreement, entropy-corrected and EMA-smoothed **batch-level absolute accuracy**; stream reset on low / declining estimates. | Classification only (CIFAR10-C, CIFAR100-C, ImageNet-C; batch 64). Paper reset text uses <20% or lower recent-five vs previous-five means; code adds a 2-point margin. Hard reset restores model + optimizer, not scheduler or memory. Not paired update benefit. |
| [TEGDA](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) — MICCAI 2025 | ADIC (dropout agreement calibrated by confidence) guides feature-bank fusion, teacher EMA, and pseudo-label loss weighting. | Direct medical segmentation quality estimation, but not a candidate-weight-update accept/reject gate. MICCAI page says no supplement was submitted; author feedback specifies M=10, dropout 0.5, and volume-wise slice batches. |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus) — extended journal code | Adds Fisher-guided selective restoration; official code supports BraTS-GLI/PED/MEN and M&Ms, with 2D and 3D paths. | Code uses squared current-loss gradients as Fisher proxy; only EMA encoder is restored, decoder restoration is commented, and normalized layer scores are computed but unused. Not full-state rollback; journal bibliographic metadata remains open. |
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859) — MedIA 2026 | Continual single-image medical TTA with source-friendly sample selection and memory feature fusion. | Stateful per-image suitability selection is prior art. |
| [MORPHEUS](https://openreview.net/forum?id=YfyApJH1Rj) — ICLR Workshops 2026 | Predicts post-adaptation accuracy and selects TTA methods using source entropy and representation geometry. | Classification / method-level prediction, not per-case SAM model-update transaction. |
| [RALC](https://arxiv.org/abs/2611.28122) — 2026 preprint | Conformal risk control for local segmentation-label adoption under exchangeability. | Calibrated risk control is prior art; unit is local label replacement, not mutable model state. |
| [TTA action identifiability](https://arxiv.org/abs/2609.11235) — 2026 preprint | Formalizes when unlabeled evidence cannot distinguish deployments with different optimal actions. | Evidence Sufficiency must be decision-relevant; KNN/OOD distance alone is not enough. |
| [PATS](https://github.com/AIPMLab/PATS) | SAM prompt adaptation; released box protocol derives boxes from GT masks. | Prompt comparator only; not an independent Track B prompt source. |

## 3. Official-code audit snapshots

| Repo / revision | Verified observation |
|---|---|
| [SAM-TTA](https://github.com/JianghaoWu/SAM-TTA) f69bcdb | Default box prompts come from test GT boxes; point prompts are sampled from test GT masks. Stateful components include LoRA / prompt encoder, EMA anchor, optimizer + scheduler, learnable Bezier transform + optimizer, and w_max. |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) [`8a19f2d`](https://github.com/taeckyung/AETTA/commit/8a19f2dbe5c0870e270a5ecc9baf05dc6899029a) | Ten dropout passes; error estimate is PDD scaled by batch-entropy ratio (alpha=3) and EMA-smoothed (0.6 old / 0.4 new). Code resets below 20% or when recent-five mean is more than 2 pp below previous-five mean. hard_reset restores model + optimizer only; scheduler and saved memory snapshot are not restored. |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus) [`4ed09a8`](https://github.com/HiLab-git/TEGDAplus/commit/4ed09a88dd76837134257eb6588db3ed17c0fc76) | 2D/3D code computes squared current-loss gradients for encoder/decoder; only EMA encoder is restored, decoder call is commented; normalized layer scores are calculated but unused. |
| [ReGA](https://github.com/Ren-ling/ReGA) a8f7254 | Stateful optimizer / EMA / feature bank; pool capacity 1 vs paper M=10; hard-coded Windows dropout-output path and dataset-specific feature reshape. |
| [ReDi-FM](https://github.com/M4cheal/ReDi-FM) f91ad7d | Frozen SAM teacher; prompts derived from source pseudo-labels; target GT is not used in the inspected prompt-selection function. |
| [PEOA-CTA](https://github.com/lixiangcog/PEOA-CTA) [`33044be`](https://github.com/lixiangcog/PEOA-CTA/commit/33044bebf7e0a776ad355dd2e18c71c44d0f35d8) | Public tree contains OPTIC only. Two `my_module` adapters train; ResUNet weights are frozen. `BBA.py` concatenates target train/test CSVs, reads masks for metrics, updates from model-generated pseudo-labels, keeps one Adam optimizer, and commits 64-slot latent memory per case. No rollback path. |
| [TACT](https://github.com/M4cheal/TACT) 90d15bc | Stage-2 parameter changes are discarded by loading persistent Stage-1 target weights before the next case; optimizer moments and FFT memory persist. |
| [Feature-Space Consistency](https://github.com/JyFang999/Feature-Space-Consistency) 07b758a | Public repository contains README only. |
| [EviATTA](https://github.com/Jiayi-Chen-AU/EviATTA) d3ae0d1 | README says code will be released soon; no implementation in current tree. |
| [HD-TTA](https://github.com/kartikvi01091896/HD-TTA) 5b61a8f | Notebook-based release; source checkpoints / datasets not included. |
| COQR | No official code repository located in this pass. |
| ToCoTTA / RMemSafe | No official code repository located in this pass. |


### PEOA-CTA follow-up: code path and Brain Tumor protocol (2026-12-16)

- The paper's official link uses the old owner `lixiang007666`, which redirects to [`lixiangcog/PEOA-CTA`](https://github.com/lixiangcog/PEOA-CTA). Pinned `main` is `33044bebf7e0a776ad355dd2e18c71c44d0f35d8` (2026-07-30); the complete public tree has no `brats`, `brain`, or `tumor` paths. The README documents Fundus/OPTIC only.
- **Model/update path:** [`ResUnet_TTA.py`](https://github.com/lixiangcog/PEOA-CTA/blob/33044bebf7e0a776ad355dd2e18c71c44d0f35d8/OPTIC/networks/ResUnet_TTA.py) freezes all weights except the two PEOA modules (`my_module_64` in the ResNet encoder and `my_module` before the segmentation head). [`BBA.py`](https://github.com/lixiangcog/PEOA-CTA/blob/33044bebf7e0a776ad355dd2e18c71c44d0f35d8/OPTIC/BBA.py) uses a persistent Adam optimizer; default shell settings are batch 1, 2 update steps, lr 0.05, alpha 0.3, gamma 0.75, eta 0.05, and BN tau 0.01.
- **Reliability/memory:** pseudo-labels use a confidence threshold plus low entropy (`eta`) and feature-prototype agreement; the loss is reliable BCE plus weighted AdaBN loss. Each PEOA adapter has a 64-slot FIFO memory and top-5 retrieval; memory is committed after each case. AdaBN's per-sample counter persists. The code contains no per-case snapshot / accept / rollback path.
- **Label-access nuance:** the adaptation loss is generated from model logits/features; `y` is passed to metrics after the update, not to the pseudo-label loss. However, the public runner loads both image and mask paths, concatenates `<target>_train.csv` then `<target>_test.csv`, and accumulates metrics over that combined stream. Thus the update objective is label-free, but this runner is not operationally mask-blind and does not provide a separate image-only deployment path. For our Track B, retain a strict image-only loader and evaluator-side labels.
- **Brain Tumor protocol:** the [ScienceDirect article preview](https://www.sciencedirect.com/science/article/pii/S1566253526001351) reports a +6.3% Dice result and cites the Menze et al. 2015 BraTS benchmark, but the accessible preview exposes only the optic-disc/cup domain details. Exact BraTS edition, source/target split, modalities, preprocessing, stream order, architecture, metric aggregation, and the +6.3% calculation remain unverified. No supplement or Brain Tumor implementation is present in the official PEOA repository.
- **Other public repositories are not substitutes:** the same owner has a separate [STTA repository](https://github.com/lixiangcog/STTA) (MICCAI 2024); its README describes CHAOS CT-to-T2-SPIR MRI, while a BraTS-T2 config exists in its tree. It contains a different cache-driven STTA method, not PEOA dual-reliability code. Older owner BraTS repositories are standalone pre-2021 segmentation projects, not PEOA/CTA implementations. Do not infer that any of these supplies the missing PEOA Brain Tumor protocol.
- **Conclusion:** PEOA-CTA is a strong medical dual-reliability / prototype-filtering comparator, but not a like-for-like SAM update controller. Do not claim entropy-plus-prototype reliability as novel; obtain the full paper/supplement or author clarification before citing its Brain Tumor experiment as reproducible.

### AETTA / TEGDA paper-code parity follow-up (2026-12-16)

- **AETTA paper:** 10-dropout prediction disagreement is scaled by batch-aggregated entropy (alpha=3) and EMA-smoothed. It estimates the absolute accuracy of the already-adapted model on the current batch, then uses that same batch for adaptation; experiments are classification-only (CIFAR10-C, CIFAR100-C, ImageNet-C), batch size 64, 15 corruptions, 3 seeds. It is not a paired estimate of the benefit of a candidate update.
- **AETTA recovery rule:** paper text says reset below 20% estimated accuracy or when the recent five estimates are lower than the preceding five. Pinned code 8a19f2d implements a stricter recent_mean + 2 < previous_mean condition, plus the 20% threshold. hard_reset restores model and optimizer snapshots only; a memory snapshot is created but not reloaded, and scheduler / other estimator state is not transactionally restored.
- **TEGDA (MICCAI 2025):** the official page explicitly says **Supplementary Material: Not Submitted**. ADIC guides adaptive feature fusion, ADIC-aware teacher EMA, and loss weighting; it does not decide whether to accept a completed candidate weight update. Author feedback states M=10 dropout inferences, dropout rate 0.5, per-domain testing from the source model, and volume-wise batches of slices. It reports 345 publicly available M&Ms cases because 30 Canadian-center cases could not be downloaded. Reviewers raised questions about novelty, reproducibility, and the marginal (<1 Dice point) contribution of AFFR/SMU; the authors answered with their ablation and protocol details. Keep reviewer critique distinct from the authors' response.
- **TEGDA+ code:** the official extended-version repository, revision 4ed09a8, supports BraTS-GLI, BraTS-PED, BraTS-MEN, and M&Ms with separate 3D / 2D paths. The restoration code forms a one-batch squared-gradient proxy, computes normalized layer scores but does not use them, and restores low-Fisher parameters only in the EMA encoder; decoder restoration is commented out in both paths. This is partial teacher restoration, not a complete rollback of student, teacher, optimizer, scheduler, and memory state. The extended journal version's exact publication metadata remains unverified.
- **Implication:** AETTA already covers label-free absolute-accuracy estimation and stream-level model recovery; TEGDA covers medical segmentation quality estimation; TEGDA+ covers partial source restoration. The remaining candidate must be the paired effect of the actual candidate SAM-TTA update and an explicit full-state decision—not generic quality estimation or selective restoration.

## 4. Project-specific findings

- **Prompt validity:** pinned SAM-TTA default box and point prompts are GT-derived. These runs belong to Track A (oracle prompt). Track B requires an image-only loader and independent prompt source.
- **Rollback scope:** a valid SAM-TTA reject must restore LoRA / prompt-encoder weights, EMA anchor, optimizer + scheduler, learnable transform + optimizer, persistent normalizer, memory, and any state that can affect subsequent cases.
- **No test-GT leakage:** do not use test masks for Track B prompts, evidence features, calibration, or decisions.

## 5. Current gap hypothesis — not a novelty claim

The generic ingredients are prior art: evidence sufficiency / early stop (Feature-Space), source-relative gain intervention (GAIN), pre-update skip gates (Forecasting), temporary per-sample reset (TACT), evidential SAM adaptation (EviATTA), per-case rollback (COQR), and medical reliability gating (ReGA / TEGDA / PEOA / Reliability-Gated TTA).

The only candidate distinction still worth testing is:

**Predict the paired per-case incremental benefit of an actual candidate SAM-TTA model update relative to the current pre-case state, then use calibrated risk bounds to commit or restore the complete mutable state in a promptable medical segmentation stream.**

This must outperform COQR fragmentation, GAIN-style prediction correction, TACT-style temporary refinement, Feature-Space early-stop, confidence / disagreement gates, matched-random routing, and no adaptation. If not, narrow or abandon the claim. Stage 1 is optional and must demonstrate incremental value beyond simple support / coverage baselines.

## 6. Action log and next steps

- **2026-12-16:** Phase 1 source review started; this file established as the single compact record.
- **2026-12-16:** Added and audited COQR, HD-TTA, ReGA, ReDi-FM, PEOA-CTA, AETTA, TEGDA+, SAM-TTA, GAIN, Forecasting, Feature-Space Consistency, TACT, EviATTA, and Reliability-Gated TTA, ToCoTTA, and RMemSafe.
- **2026-12-16:** Corrected COQR interpretation using the ICLR 2027 review / author-response discussion; confirmed SAM-TTA oracle prompt path; recorded TACT parameter-only reset and incomplete optimizer/memory rollback.
- **2026-12-16:** Completed PEOA-CTA code/protocol follow-up: dual-reliability objective, two trainable adapters, persistent optimizer/memory, mask-read vs label-free-update distinction, and missing Brain Tumor implementation.
- **2026-12-16:** Completed AETTA paper/code reset parity and TEGDA/TEGDA+ source audit; recorded TEGDA's no-supplement status and partial EMA-only restoration.
- **Commits:** 4a0a1b9 (initial log), bd97919 (third-pass comparator map), 830acd8 (proposal / decision refresh), ca5e286 (compact log), 0f15124 (ToCoTTA / RMemSafe), ee5db77 (review-plan refresh), 3d324e4 (PEOA-CTA code and Brain Tumor protocol audit).

**Next within Phase 1:**
1. Obtain the full PEOA-CTA article/supplement or author clarification for the Brain Tumor dataset, split, modalities, stream, and +6.3% metric; do not infer these from the BraTS citation or the separate STTA repo.
2. Finish supplement/version checks for COQR, GAIN, Forecasting, ReDi-FM, ReGA, TACT, EviATTA, and HD-TTA.
3. Verify exact bibliographic record for the TEGDA+ extended journal version; the MICCAI 2025 TEGDA supplement was explicitly not submitted and AETTA paper/code reset parity is complete.
4. Freeze one falsifiable gap statement and disconfirming outcomes.

**Phase 1 exit:** source-backed comparison of all direct comparators, explicit counter-evidence, a defensible gap (or a decision to change it), and a supervisor-ready summary. No five-arm experiment or benefit-model training before this gate.
