# CVC-ColonDB — archived per-case feasibility results

> Archived evidence only. Current project status and task order are maintained in the [roadmap](ROADMAP.md).

**Status: exploratory baseline analysis complete. This is not the professor's leakage-safe five-arm evaluation.**

## 1. Input and integrity checks

Recovered archive: `samtta_v1_cvc_outputs.zip`

- SHA-256: `2923e0993fda5ee6d6d0c9784d5c084b4c281064c042fa5ff49002ae3b1e94d0`
- 77 files; includes E0 and SAM-TTA seed 0/1/2 per-case CSVs, step-loss CSVs, logs, manifest, and source mapping.
- Each of the four per-case metric files contains 266 rows.
- Case IDs and row order match exactly across E0 and all three seeds.
- All Dice and native `hd95_pool` values are finite; no rows are missing.
- Native images are 500 × 574. The official 266-row list was staged from 380 source images / masks; 114 source images and masks are outside the official list.

These are recovered historical outputs from the prior Kaggle run, not a new model execution.

## 2. Aggregate native 2-D results

| Run | Dice (%) | HD95 (pixels) |
|---|---:|---:|
| Source SAM (E0) | 86.6106 | 27.3156 |
| SAM-TTA seed 0 | 89.0373 | 20.5916 |
| SAM-TTA seed 1 | 89.0388 | 20.5552 |
| SAM-TTA seed 2 | 89.2951 | 19.9566 |
| SAM-TTA mean ± sample SD across seeds | **89.1237 ± 0.1484** | **20.3678 ± 0.3566** |
| Mean change vs Source SAM | **+2.5132** | **−6.9478** |

The 1024-padded official-code metric path is separate and must not be mixed with the native true-2-D headline metric. Its mean SAM-TTA Dice is 89.1058 ± 0.1472 and its HD95 is affected by the known singleton-depth artefact.

## 3. Per-case Dice harm / benefit

For each case, `delta_dice` is the mean of its three SAM-TTA seed Dice values minus its E0 Dice. Positive is improvement; negative is degradation. These are image-level case counts, not patient-level counts.

| Outcome across three seeds | Cases | Share |
|---|---:|---:|
| Improved on average | 209 | 78.6% |
| Worsened on average | **57** | **21.4%** |
| Exact tie | 0 | 0.0% |
| Worsened in all three seeds | **49** | **18.4%** |
| Improved in all three seeds | 202 | 75.9% |
| Mixed direction across seeds | 15 | 5.6% |

- Mean per-case Dice change: +2.5132 points; median: +1.0408.
- 11 cases lost at least 5 Dice points on average; 2 lost at least 10 points.
- Largest observed mean Dice drops: `CVC-ColonDB_67` (−30.287 points) and `CVC-ColonDB_171` (−27.594 points).

This is direct evidence that the archived SAM-TTA run improves the aggregate while degrading a material subset of cases. It supports the *existence* of the reliability problem under the archived oracle-box setup; it does not show that a controller can predict or prevent those failures.

### Sequence-cluster uncertainty

Because the 266 images come from 15 video sequences, the image-level harm fraction is not an independent-binomial estimate. A 50,000-resample cluster bootstrap (resampling the 15 sequences and retaining all frames in each selected sequence) gives:

- Harmful-case rate: 21.4%; 95% percentile interval **14.7%–32.3%**.
- Mean Dice change: +2.51 points; 95% percentile interval **+1.05 to +4.58** points.

Harm is heterogeneous across sequences: sequence 13 has 12/14 harmful cases (85.7%), sequence 10 has 3/4 (75.0%), and sequence 15 has 1/17 (5.9%). The dataset README describes sequence 13 as having poor viewpoints and sequence 10 as short with few viewpoints. This is consistent with a possible sequence / image-quality effect, but does not establish causation.

Machine-readable bootstrap output: [cvc_sequence_cluster_bootstrap.json](../results/cvc_sequence_cluster_bootstrap.json). These intervals are exploratory and do not turn the fully examined CVC cohort into a confirmatory test.

## 4. Per-case HD95

Using native `hd95_pool` (lower is better):

- 198 cases improved (74.4%).
- 64 cases worsened (24.1%).
- 4 cases tied (1.5%).
- 36 cases had both a Dice decrease and an HD95 increase.

Dice and HD95 do not always agree: some cases improve on one metric while worsening on the other. The development protocol must predefine how multi-metric harm is treated; do not invent a combined score after looking at final-test outcomes.

## 5. Duplicate-content audit

The 266-row mapping contains flat numeric filenames and no sequence / patient IDs. Hash analysis found:

- 244 unique image hashes; 9 exact-duplicate image groups covering 31 rows.
- 246 unique mask hashes; 7 exact-duplicate mask groups covering 27 rows.
- 246 unique exact image-mask pairs; 7 repeated-pair groups covering 27 rows (20 duplicate rows beyond the first copy).
- Two groups have byte-identical images but different masks: frame IDs `108/139` and `276/289`. These require visual / source annotation review before using them in a final benchmark.

As a sensitivity check, removing extra copies of exact image-mask pairs leaves 246 unique pairs: mean Dice change +2.5149 points, with 54/246 (22.0%) worsened and 192/246 improved. The observed harm is not explained solely by exact duplicate pairs.

Exact duplicates must never be split across Train / Calibration / Test. A published CVC-ColonDB README provides a frame-number-to-video-sequence table; all 266 selected frames now map to 15 sequence groups. See [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).

## 6. Exploratory unlabeled-signal screen

The archive also contains one per-case adaptation-loss record for each seed. In the pinned upstream loop (`methods/adaptation_samtta.py`, commit `f69bcdb`), `loss_iou` is computed as `1 - mean(pred_iou_predictions)` from the current student prediction before `fabric.backward` and `optimizer.step`. The logging patch writes that same tensor after the step but does not change its computation. Thus this particular signal is available before the current optimizer update and does not directly read the target mask. However, the run's box prompt is still GT-derived, and the recorded three-seed average is not available in a single deployment run.

For a purely exploratory screen, each loss was averaged over the three seeds and compared with the offline label `mean delta_dice < 0`. Treating a higher loss as a higher harm score gave:

| Logged adaptation signal | AUROC for harmful Dice cases | Spearman correlation with delta Dice |
|---|---:|---:|
| IoU loss (mean over three seeds) | 0.685 | −0.049 |
| Total loss (mean over three seeds) | 0.671 | −0.040 |
| IoU loss (single-seed AUROC: seed 0 / 1 / 2) | 0.659 / 0.660 / 0.680 | — |
| Dice loss | 0.531 | +0.036 |
| Entropy loss | 0.435 | +0.113 |

Interpretation: IoU / total loss are possible weak candidate signals, but their monotonic association with the size of Dice change is negligible in this cohort. In a single-seed setting, IoU-loss AUROC ranges from 0.659 to 0.680. A sequence-cluster bootstrap of the three-seed mean gives broad 95% intervals (IoU loss AUROC 0.536–0.791; total loss 0.546–0.759), and leave-one-sequence-out AUROC ranges are 0.651–0.720 and 0.632–0.688 respectively. This is an **exploratory same-cohort screen**, not held-out validation, calibration, or evidence of a useful gate. No threshold was selected.

## 7. Critical limitations

1. **Oracle prompt:** `PROMPT="box"`; the pinned loader derives the box from each target GT mask. This is paper-faithful Track A, not prompt-independent evaluation.
2. **Video grouping recovered:** all 266 frame IDs map to 15 documented video sequences. Sequence IDs are not separately verified patient IDs. Only 15 independent sequence groups are available, so calibration / test estimates will be imprecise.
3. **Exact duplicates / annotation discrepancy:** repeated image-mask pairs and two same-image/different-mask pairs need review and must be grouped or resolved.
4. **No prediction masks in this ZIP:** `keep_predictions=false`. We cannot reconstruct prediction-fragmentation maps, uncertainty maps, prompt perturbation sensitivity, or other mask-based features from this archive.
5. **Checkpoint manifest:** the archived manifest records `sam_checkpoint_verified=false`. The repository has a separate independent hash-corroboration audit, but the run manifest did not itself perform that verification.
6. **No five-arm controller experiment:** this archive contains Source SAM and standard SAM-TTA only. Evidence Sufficiency, Calibrated Benefit Prediction, and the full method have not been run.
7. **Dependence and test-set reuse:** images may be adjacent frames / repeated content. Use sequence-level clusters, not naive image-level inference. All 15 sequences have already been used in this exploratory outcome / loss screen, so no part of this 266-case cohort is an untouched confirmatory test.

## 8. Decision and open follow-ups

**Feasibility decision: GO for continued method development; NO-GO for claiming validated risk control or starting the final five-arm test.**

The archived run confirms that aggregate SAM-TTA improvement coexists with per-case degradation (57/266 image cases by mean Dice, 49/266 consistently across all three seeds). This is enough to justify continuing the research question.

Open items (their execution order is controlled by the roadmap):

1. Review the two identical-image / different-mask pairs (108/139 and 276/289) using the original Kaggle input data.
2. Audit REFUGE as the next untouched confirmatory dataset, including patient/eye grouping and prompt provenance.
3. Freeze a prompt-independent source shared by all five methods. Keep this oracle-box result as a separate paper-reproduction track.
4. Replace the upstream `train_sam` loop with the implemented single-case Track B adapter. Extend its current paired-prediction / fragmentation / predicted-IoU feature export with uncertainty and prompt-perturbation sensitivity, without exposing test masks to the controller.
5. Run the five required arms on an untouched, group-disjoint development/calibration/test protocol and report harmful updates prevented, useful updates retained, acceptance rate, net improvement, calibration, and computation cost.

Machine-readable case effects are stored in `results/cvc_colondb_case_effects.csv`; aggregate details are in `results/cvc_colondb_initial_feasibility_summary.json`.

## 9. Video-sequence grouping result

The documented CVC frame-number ranges map the 266 official cases to 15 video sequences, with counts 23, 12, 15, 15, 14, 38, 6, 15, 32, 4, 39, 14, 14, 8, and 17 for sequence IDs 1–15. Sequence 13 has 12/14 Dice-harm cases, whereas sequence 15 has 1/17. This highlights substantial between-sequence heterogeneity. The per-case effects CSV now includes `sequence_id`; sequence-level outcomes are in [cvc_sequence_group_summary.csv](../results/cvc_sequence_group_summary.csv).

Because the entire 266-case cohort has already been examined, CVC remains exploratory development evidence. Use a separate untouched dataset/split for confirmatory claims.
