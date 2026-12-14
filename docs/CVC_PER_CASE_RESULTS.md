# CVC-ColonDB — archived per-case feasibility results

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

Exact duplicates must never be split across Train / Calibration / Test. This hash audit still does not identify the underlying video or patient groups.

## 6. Exploratory unlabeled-signal screen

The archive also contains one per-case adaptation-loss record for each seed. The loss terms are computed from the anchor / student model outputs in the adaptation loop; the logging patch records the same loss tensors and does not change their computation. The current GT-derived box prompt remains a protocol limitation.

For a purely exploratory screen, each loss was averaged over the three seeds and compared with the offline label `mean delta_dice < 0`. Treating a higher loss as a higher harm score gave:

| Logged adaptation signal | AUROC for harmful Dice cases | Spearman correlation with delta Dice |
|---|---:|---:|
| IoU loss | 0.685 | −0.049 |
| Total loss | 0.671 | −0.040 |
| Dice loss | 0.531 | +0.036 |
| Entropy loss | 0.435 | +0.113 |

Interpretation: IoU / total loss are possible weak candidate signals, but their monotonic association with the size of Dice change is negligible in this cohort. This is an **exploratory same-cohort screen**, not held-out validation, calibration, or evidence of a useful gate. No threshold was selected.

## 7. Critical limitations

1. **Oracle prompt:** `PROMPT="box"`; the pinned loader derives the box from each target GT mask. This is paper-faithful Track A, not prompt-independent evaluation.
2. **No verified patient / video grouping:** all source paths are flat; the numeric frame IDs are not documented group IDs. Group-disjoint Train / Calibration / Test cannot yet be frozen.
3. **Exact duplicates / annotation discrepancy:** repeated image-mask pairs and two same-image/different-mask pairs need review and must be grouped or resolved.
4. **No prediction masks in this ZIP:** `keep_predictions=false`. We cannot reconstruct prediction-fragmentation maps, uncertainty maps, prompt perturbation sensitivity, or other mask-based features from this archive.
5. **Checkpoint manifest:** the archived manifest records `sam_checkpoint_verified=false`. The repository has a separate independent hash-corroboration audit, but the run manifest did not itself perform that verification.
6. **No five-arm controller experiment:** this archive contains Source SAM and standard SAM-TTA only. Evidence Sufficiency, Calibrated Benefit Prediction, and the full method have not been run.
7. **Dependence:** images may be adjacent frames / repeated content. The percentages above are descriptive image-level results, not patient-level inferential estimates. Do not present naive image-level p-values as final statistical evidence.

## 8. Decision and next actions

**Feasibility decision: GO for continued method development; NO-GO for claiming validated risk control or starting the final five-arm test.**

The archived run confirms that aggregate SAM-TTA improvement coexists with per-case degradation (57/266 image cases by mean Dice, 49/266 consistently across all three seeds). This is enough to justify continuing the research question.

Next:

1. Obtain a documented frame-to-video / patient mapping for this exact 380-image release; review the duplicate and same-image/different-mask cases.
2. Freeze a prompt-independent source shared by all five methods. Keep this oracle-box result as a separate paper-reproduction track.
3. Modify the runner to export per-case **pre-commit** unlabeled signals (at minimum disagreement / fragmentation, uncertainty, prompt perturbation sensitivity, and logged losses) without exposing test masks to the controller. Full prediction-mask retention is not required if these features are computed and exported online.
4. Once groups and prompts are valid, create group-disjoint Train / Calibration / Test partitions.
5. Run the professor's five arms and report harmful updates prevented, useful updates retained, acceptance rate, net improvement, calibration, and computation cost.

Machine-readable case effects are stored in `results/cvc_colondb_case_effects.csv`; aggregate details are in `results/cvc_colondb_initial_feasibility_summary.json`.
