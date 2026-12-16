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
| [PEOA-CTA](https://doi.org/10.1016/j.inffus.2026.104256) — Information Fusion 133 (2026) | Frozen backbone with adapter-only updates; entropy + prototype-distance pseudo-label reliability, AdaBN, and latent memory. | Dual reliability, prototype support, uncertainty, and memory are prior art; no calibrated global benefit gate or transaction rollback identified. Public code only covers OPTIC, not the paper's brain-tumour task. |
| [AETTA](https://openaccess.thecvf.com/content/CVPR2024/papers/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test-Time_Adaptation_CVPR_2024_paper.pdf) — CVPR 2024 | Dropout agreement / entropy-normalized absolute-accuracy estimate and reset on low or declining estimate. | Model/optimizer recovery is prior art; code reset does not restore scheduler or saved memory snapshot. Not paired per-case benefit. |
| [TEGDA / TEGDA+](https://papers.miccai.org/miccai-2025/0906-Paper2263.html) — MICCAI 2025 / extended code | ADIC dropout agreement + confidence; TEGDA+ Fisher-guided source restoration. | Quality estimation and partial restoration are prior art; code restores only EMA encoder, not student / full state. |
| [SicTTA](https://doi.org/10.1016/j.media.2025.103859) — MedIA 2026 | Continual single-image medical TTA with source-friendly sample selection and memory feature fusion. | Stateful per-image suitability selection is prior art. |
| [MORPHEUS](https://openreview.net/forum?id=YfyApJH1Rj) — ICLR Workshops 2026 | Predicts post-adaptation accuracy and selects TTA methods using source entropy and representation geometry. | Classification / method-level prediction, not per-case SAM model-update transaction. |
| [RALC](https://arxiv.org/abs/2611.28122) — 2026 preprint | Conformal risk control for local segmentation-label adoption under exchangeability. | Calibrated risk control is prior art; unit is local label replacement, not mutable model state. |
| [TTA action identifiability](https://arxiv.org/abs/2609.11235) — 2026 preprint | Formalizes when unlabeled evidence cannot distinguish deployments with different optimal actions. | Evidence Sufficiency must be decision-relevant; KNN/OOD distance alone is not enough. |
| [PATS](https://github.com/AIPMLab/PATS) | SAM prompt adaptation; released box protocol derives boxes from GT masks. | Prompt comparator only; not an independent Track B prompt source. |

## 3. Official-code audit snapshots

| Repo / revision | Verified observation |
|---|---|
| [SAM-TTA](https://github.com/JianghaoWu/SAM-TTA) f69bcdb | Default box prompts come from test GT boxes; point prompts are sampled from test GT masks. Stateful components include LoRA / prompt encoder, EMA anchor, optimizer + scheduler, learnable Bezier transform + optimizer, and w_max. |
| [AETTA](https://github.com/taeckyung/AETTA) 8a19f2d | Ten-pass dropout agreement; entropy-normalized EMA accuracy estimate. Hard reset restores model + optimizer, not scheduler or saved memory snapshot. |
| [TEGDA+](https://github.com/HiLab-git/TEGDAplus) 4ed09a8 | Squared current-loss gradients act as Fisher proxy; only EMA encoder restoration is active; decoder restore is commented; normalized layer scores are computed but unused. |
| [ReGA](https://github.com/Ren-ling/ReGA) a8f7254 | Stateful optimizer / EMA / feature bank; pool capacity 1 vs paper M=10; hard-coded Windows dropout-output path and dataset-specific feature reshape. |
| [ReDi-FM](https://github.com/M4cheal/ReDi-FM) f91ad7d | Frozen SAM teacher; prompts derived from source pseudo-labels; target GT is not used in the inspected prompt-selection function. |
| [PEOA-CTA](https://github.com/lixiangcog/PEOA-CTA) 33044be | OPTIC path: adapter-only training; entropy + prototype-distance reliability; AdaBN; per-case memory commit; no case-level rollback. Public tree has no brain-tumour code. |
| [TACT](https://github.com/M4cheal/TACT) 90d15bc | Stage-2 parameter changes are discarded by loading persistent Stage-1 target weights before the next case; optimizer moments and FFT memory persist. |
| [Feature-Space Consistency](https://github.com/JyFang999/Feature-Space-Consistency) 07b758a | Public repository contains README only. |
| [EviATTA](https://github.com/Jiayi-Chen-AU/EviATTA) d3ae0d1 | README says code will be released soon; no implementation in current tree. |
| [HD-TTA](https://github.com/kartikvi01091896/HD-TTA) 5b61a8f | Notebook-based release; source checkpoints / datasets not included. |
| COQR | No official code repository located in this pass. |
| ToCoTTA / RMemSafe | No official code repository located in this pass. |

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
- **Commits:** 4a0a1b9 (initial log), bd97919 (third-pass comparator map), 830acd8 (proposal / decision refresh), ca5e286 (compact log), 0f15124 (ToCoTTA / RMemSafe), ee5db77 (review-plan refresh).

**Next within Phase 1:**
1. Verify PEOA-CTA brain-tumour paper protocol / supplement; public code only covers OPTIC.
2. Finish supplement/version checks for COQR, GAIN, Forecasting, ReDi-FM, ReGA, TACT, EviATTA, and HD-TTA.
3. Cross-check TEGDA+ and AETTA code findings against paper supplements.
4. Freeze one falsifiable gap statement and disconfirming outcomes.

**Phase 1 exit:** source-backed comparison of all direct comparators, explicit counter-evidence, a defensible gap (or a decision to change it), and a supervisor-ready summary. No five-arm experiment or benefit-model training before this gate.
