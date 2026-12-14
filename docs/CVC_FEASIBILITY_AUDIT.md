# CVC-ColonDB feasibility audit — initial findings

**Status: archived output recovered and per-case baseline analyzed; group-disjoint, prompt-independent feasibility remains blocked pending protocol evidence.**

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

## 5. Grouping and independence — currently blocked

The pinned upstream `data/CVC/train.csv` contains only `image,label` columns. Its 266 rows identify image/mask pairs; they do not contain patient, procedure, video, or sequence IDs. The numeric filename/frame ID is not a verified patient/video group.

Published descriptions of CVC-ColonDB are inconsistent across dataset versions / papers:
- one review describes 380 sequential images from 15 videos;
- another paper describes 380 images from 13 polyp video sequences / 13 patients;
- the 2017 EndoSceneStill benchmark describes an earlier 300-image CVC-ColonDB collection from 13 sequences / 13 patients.

These differences must be resolved against the exact 380-image release used by the archived notebook. Do not infer patient/video identity from frame-number ranges or from arbitrary directory names.

The helper `scripts/audit_cvc_grouping.py` examines `cvc_source_mapping.csv`. It reports source directory structure, duplicate image hashes, duplicate mask hashes, repeated exact image-mask pairs, and identical-image / different-mask cases. It deliberately does not treat numeric frame IDs or unverified folder names as sequence IDs. It keeps the Train / Calibration / Test split blocked until a documented frame-to-sequence mapping is supplied and verified.

## 6. Prompt-independent and group-disjoint feasibility

The professor's requested five-arm experiment remains:

1. Source SAM.
2. Standard SAM-TTA.
3. Evidence Sufficiency only.
4. Calibrated Benefit Prediction only.
5. Full method.

Before this five-arm experiment can be interpreted as a leakage-safe final evaluation, two independent protocol items remain unresolved:

- **Prompt:** a prompt-generation source independent of test masks must be frozen. The archived oracle-box track is retained only as a clearly labelled reproduction / diagnostic track.
- **Groups:** obtain and verify frame-to-video / patient group IDs for the exact dataset release. Only then assign disjoint Train / Calibration / Test groups.

The CVC collection has only a small number of underlying video / patient groups relative to its image count. Even if a verified mapping is recovered, the effective sample size for three group-disjoint partitions may be limited. Report group counts and images per group before deciding whether the evaluator can be trained and calibrated credibly.

## 7. Immediate actions

1. Review the repeated image/mask pairs and the two identical-image / different-mask pairs.
2. Obtain a documented sequence/patient mapping for this exact CVC release.
3. Freeze the prompt-independent Track B protocol.
4. Only after steps 2–3, freeze group-disjoint Train / Calibration / Test assignments.
5. Modify the runner to export pre-commit unlabeled features; the recovered ZIP does not retain prediction masks.
6. Execute the professor's five required arms only after the protocol is frozen.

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

The archive's prompt is GT-derived oracle box and its mapping has no verified patient/video IDs. Therefore these findings support the existence of per-case harm under the paper-faithful oracle-box protocol, but do not satisfy the professor's prompt-independent, group-disjoint final-test requirements. The output also has no prediction masks, so mask-fragmentation and uncertainty features cannot be reconstructed. Full details and machine-readable files: [per-case report](CVC_PER_CASE_RESULTS.md), [case effects CSV](../results/cvc_colondb_case_effects.csv), and [summary JSON](../results/cvc_colondb_initial_feasibility_summary.json).
