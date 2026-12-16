# CVC-ColonDB feasibility audit — initial findings

> Technical evidence record. The [project roadmap](ROADMAP.md) controls live status and execution order.

**Status: archived output recovered; per-case harm quantified; all selected frames mapped to 15 documented video sequences. Prompt-independent evaluation and an untouched confirmatory test remain open.**

## 1. Exact archived artifacts inspected

The original notebook and its output bundle were reopened and verified:

- `BASELINE-.rar` SHA-256: `ffa7a2b3c053111f4fe07eb08edfd2147c1302c8570de6a6a2ae3cfd33b113fa`.
- `CVC_ColonDB_SAMTTA.ipynb` SHA-256: `52d7b4242c26fdaa1320f061ff8c6237fb4a91230b412b3b5a0a4196b14f536e`.
- The notebook has 45 cells, with all execution cells completed in the archived run.
- The archived execution used two Tesla T4 GPUs and reports successful completion of source-only E0, SAM-TTA seeds 0/1/2, data-layout checks, round-trip geometry checks, metric checks, and output packaging.
- Recorded model run time was approximately 2,529 seconds (about 42.2 minutes).
- The notebook reports 380 source images and 380 masks, with 266 official-list pairs staged and 114 unlisted pairs excluded.
- The staged images were 500 × 574 pixels.
- The native mask round-trip check reported median and minimum Dice of 1.0.

These are **historical outputs embedded in the notebook**, not a fresh model run performed during this audit.

## 2. Recovered output bundle and per-case exports

The output bundle `samtta_v1_cvc_outputs.zip` has now been uploaded and inspected.

- SHA-256: `2923e0993fda5ee6d6d0c9784d5c084b4c281064c042fa5ff49002ae3b1e94d0`
- 77 files, including manifest, logs, source mapping, and per-case CSVs.
- `E0_per_case.csv`, `seed0_per_case.csv`, `seed1_per_case.csv`, and `seed2_per_case.csv` each contain 266 rows.
- All four exports have exactly matching case order and membership; Dice and native `hd95_pool` values are finite.
- The archive records `keep_predictions=false`, so prediction-mask folders are absent. The step-loss CSVs are present.

The original notebook's `write_run()` and packaging code behaved as expected. No rerun was needed to recover the per-case metric outputs.

## 3. Archived aggregate baseline — native 2-D metric

| Run | Dice (%) | HD95 (pixels) |
|---|---:|---:|
| Source SAM (E0) | 86.6106 | 27.3156 |
| SAM-TTA, mean over seeds 0/1/2 | 89.1237 ± 0.1484 | 20.3678 ± 0.3566 |

The notebook also records a repository-compatible 1024-padded metric path (Source Dice 86.5912, HD95 9.1997; SAM-TTA Dice 89.1058 ± 0.1472, HD95 7.7743 ± 0.1093). The padded HD95 is affected by the singleton-depth surface-distance artefact. Do not mix it with native true-2-D HD95.

These aggregate results establish average improvement in the archived run. The recovered per-case CSVs now show that the aggregate gain coexists with substantial case-level degradation; see [CVC per-case results](CVC_PER_CASE_RESULTS.md).

## 4. Prompt provenance — important limitation

The archived notebook sets `PROMPT = "box"`. The pinned upstream loader computes the box from each ground-truth mask. The SAM-TTA paper explicitly calls these oracle prompts.

Therefore this archived run is a **Track A paper-faithful oracle-box baseline**. It measures adaptation conditional on a target-location prompt derived from the mask. It is not a prompt-independent, fully annotation-free end-to-end experiment.

This baseline remains useful for reproducing the paper and diagnosing update harm under oracle prompts. It cannot, by itself, satisfy the professor's prompt-independent final-test requirement. A separate Track B prompt source must be frozen and shared by all five methods before the primary five-arm study.

## 5. Grouping and independence — documented video groups recovered

The upstream SAM-TTA CSV has only `image,label` columns, but the CVC-ColonDB dataset README supplies a separate frame-number-to-sequence table. It states that the 380-image collection was extracted from 15 video studies and maps inclusive frame-number ranges to sequence IDs.

The archived source mapping contains numeric filenames from this 380-image release; all 266 official SAM-TTA frame IDs fall inside the published ranges. We therefore mapped all 266 cases to 15 documented video-sequence groups. The per-sequence counts range from 4 to 39 selected cases.

This is video-sequence grouping, not an independently verified patient-ID manifest. Use `sequence_id` as the split and bootstrap cluster; do not relabel it as patient ID without separate provenance. See [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).

Hash review also found 9 exact-duplicate image groups (31 rows), 7 exact-duplicate mask groups (27 rows), 7 repeated exact image-mask pair groups (27 rows), and two identical-image / different-mask pairs (108/139 and 276/289). These pairs are both within a single documented sequence (6 and 15 respectively). They require review / sensitivity analysis and must not be treated as independent observations.

## 6. Prompt-independent and confirmatory evaluation

The professor's requested five-arm experiment remains:

1. Source SAM.
2. Standard SAM-TTA.
3. Evidence Sufficiency only.
4. Calibrated Benefit Prediction only.
5. Full method.

The sequence grouping metadata is now available for a group-disjoint design, but the current 266-case labels have already been used across all 15 sequences for exploratory harm and signal analysis. Do not describe a newly selected subset of these cases as an untouched final test.

Two separate requirements remain:

- **Prompt:** freeze a prompt-generation source independent of test masks. The archived oracle-box run remains Track A reproduction / diagnostic only. A train-only prompt proposer or documented human-provided prompts are possible Track B candidates; all five arms must share identical prompts.
- **Confirmatory test:** use an untouched dataset / split for confirmatory claims. REFUGE is the next candidate, subject to its own patient/eye grouping and prompt audit. CVC can continue as exploratory development evidence and grouped-CV pilot data, with that status stated explicitly.

Fifteen sequence groups are a small effective sample for a three-way train/calibration/test design. Report sequence counts and sizes, and avoid overconfident calibration claims from only a few calibration sequences.

## 7. Open CVC / confirmatory follow-ups (not execution order)

- [ ] Visually review the two identical-image / different-mask pairs (108/139 and 276/289) using the original Kaggle input data.
- [x] Preserve the recovered CVC 266-case results as exploratory development evidence; do not claim an untouched CVC test set.
- [ ] Audit REFUGE patient/eye grouping and prompt provenance before considering it as a confirmatory evaluation.
- [ ] Freeze a prompt-independent Track B source, preferably a train-only prompt proposer or documented human prompts.
- [ ] After the separate single-case validation gate, integrate the adapter into the upstream `train_sam` loop. Extend the feature export only when the protocol requires it; the archived ZIP contains no prediction masks.
- [ ] Freeze the train/calibration/test protocol before any five-arm confirmatory study.

## 8. External dataset evidence reviewed

- CVC-ColonDB 380 images / 15 video sequences: https://www.wjgnet.com/1007-9327/full/v27/i38/6399.htm
- CVC-ColonDB 380 images / 13 sequences / 13 patients: https://pmc.ncbi.nlm.nih.gov/articles/PMC11998341/
- Earlier CVC-ColonDB 300 images / 13 sequences / 13 patients in EndoSceneStill: https://onlinelibrary.wiley.com/doi/10.1155/2017/4037190

These sources are used to document the version / provenance discrepancy, not to assign group IDs to our 266 test-list images.


## 9. Recovered per-case feasibility findings

The recovered per-case exports show:

- Native 2-D Dice improved on average in 209/266 cases (78.6%) and worsened in 57/266 (21.4%), where each case's three-seed deltas are averaged.
- 49/266 cases worsened in all three seeds; 202 improved in all three; 15 had mixed seed directions.
- 11 cases lost at least 5 Dice points on average; 2 lost at least 10.
- Native 2-D HD95 improved in 198 cases, worsened in 64, and tied in 4.
- 36 cases had both lower Dice and higher HD95 after adaptation.
- Exact image/mask hashing found 7 repeated image-mask pair groups (27 rows in those groups), plus two identical-image / different-mask pairs (IDs 108/139 and 276/289) requiring review.
- An exploratory screen of the logged adaptation losses found AUROC 0.685 for IoU loss and 0.671 for total loss when ranking Dice-harm cases, but Spearman correlations with the magnitude of Dice change were close to zero. This is same-cohort exploration, not held-out validation or calibration.

The archive's prompt is a GT-derived oracle box. The frame-to-video mapping is now recovered for all 266 cases (15 sequences), although separate patient IDs are not verified. These findings support the existence of per-case harm under the paper-faithful oracle-box protocol, but do not satisfy the professor's prompt-independent or untouched confirmatory-test requirements. The output also has no prediction masks, so mask-fragmentation and spatial uncertainty features cannot be reconstructed from this ZIP. Full details and machine-readable files: [per-case report](CVC_PER_CASE_RESULTS.md), [case effects CSV](../results/cvc_colondb_case_effects.csv), and [summary JSON](../results/cvc_colondb_initial_feasibility_summary.json).

## 10. Sequence-level grouping result

The published frame-range mapping assigns all 266 official cases to 15 video sequences. Case counts for sequence IDs 1–15 are: 23, 12, 15, 15, 14, 38, 6, 15, 32, 4, 39, 14, 14, 8, and 17. Sequence 13 contains 12 Dice-harm cases among 14 selected images, while sequence 15 contains 1 among 17. This variation reinforces that image-level percentages must not be treated as independent-patient estimates. The per-sequence table is in [sequence summary CSV](../results/cvc_sequence_group_summary.csv), and the per-case CSV now includes `sequence_id`.

All 15 groups have already appeared in the exploratory outcome / loss-signal screen. The current CVC cohort is therefore development-only for future feature selection and threshold fitting; use an untouched dataset / split for confirmatory claims.
