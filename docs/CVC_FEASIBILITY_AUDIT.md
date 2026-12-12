# CVC-ColonDB feasibility audit — initial findings

**Status: baseline artifact inspected; group-disjoint feasibility is blocked pending sequence metadata and prompt protocol.**

## 1. Exact archived artifacts inspected

The prior Library artifacts were reopened and verified:

- `BASELINE-.rar` SHA-256: `ffa7a2b3c053111f4fe07eb08edfd2147c1302c8570de6a6a2ae3cfd33b113fa`.
- `CVC_ColonDB_SAMTTA.ipynb` SHA-256: `52d7b4242c26fdaa1320f061ff8c6237fb4a91230b412b3b5a0a4196b14f536e`.
- The notebook has 45 cells, with all execution cells completed in the archived run.
- The archived execution used two Tesla T4 GPUs and reports successful completion of source-only E0, SAM-TTA seeds 0/1/2, data-layout checks, round-trip geometry checks, metric checks, and output packaging.
- Recorded model run time was approximately 2,529 seconds (about 42.2 minutes).
- The notebook reports 380 source images and 380 masks, with 266 official-list pairs staged and 114 unlisted pairs excluded.
- The staged images were 500 × 574 pixels.
- The native mask round-trip check reported median and minimum Dice of 1.0.

These are **historical outputs embedded in the notebook**, not a fresh model run performed during this audit.

## 2. Per-case results already exist in the notebook's output package

The original notebook's `write_run()` function writes per-case CSV files:

- `results/runs/E0_per_case.csv`
- `results/runs/seed0_per_case.csv`
- `results/runs/seed1_per_case.csv`
- `results/runs/seed2_per_case.csv`

The final packaging cell includes the `results/`, `logs/`, `runs/`, and `pkg/` directories in:

`/kaggle/working/samtta_v1_cvc_outputs.zip`

With `KEEP_PREDICTIONS=False`, prediction-mask folders are excluded from that ZIP, but the per-case metric CSVs in `results/runs/` are retained.

**Correction to the earlier project note:** the archived notebook does generate per-case CSVs. The missing item in the currently accessible Library is the resulting `samtta_v1_cvc_outputs.zip`, not the export code. Recover that ZIP from the original Kaggle run if it remains available; otherwise rerun the baseline notebook.

## 3. Archived aggregate baseline — native 2-D metric

| Run | Dice (%) | HD95 (pixels) |
|---|---:|---:|
| Source SAM (E0) | 86.6106 | 27.3156 |
| SAM-TTA, mean over seeds 0/1/2 | 89.1276 ± 0.1557 | 20.3608 ± 0.3623 |

The notebook also records a repository-compatible 1024-padded metric path (Source Dice 86.5912, HD95 9.1997; SAM-TTA Dice 89.1094 ± 0.1536, HD95 7.7712 ± 0.1162). The padded HD95 is affected by the singleton-depth surface-distance artefact. Do not mix it with native true-2-D HD95.

These aggregate results establish average improvement in the archived run. They do **not** establish the fraction or severity of harmful CVC cases; that requires the per-case CSVs.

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

A new helper, `scripts/audit_cvc_grouping.py`, examines `cvc_source_mapping.csv`. It reports source directory structure and exact duplicate image hashes but deliberately does not treat numeric frame IDs or unverified folder names as sequence IDs. It will keep the Train / Calibration / Test split blocked until a documented frame-to-sequence mapping is supplied and verified.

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

1. Recover `samtta_v1_cvc_outputs.zip` from the original Kaggle output if available.
2. Run `scripts/merge_cvc_runs.py` on its `results/runs/` directory.
3. Run `scripts/audit_cvc_grouping.py` on `results/cvc_source_mapping.csv`.
4. Obtain a documented sequence/patient mapping for this exact CVC release.
5. Freeze the prompt-independent Track B protocol.
6. Only after steps 4–5, freeze group-disjoint Train / Calibration / Test assignments and execute the five required arms.

## 8. External dataset evidence reviewed

- CVC-ColonDB 380 images / 15 video sequences: https://www.wjgnet.com/1007-9327/full/v27/i38/6399.htm
- CVC-ColonDB 380 images / 13 sequences / 13 patients: https://pmc.ncbi.nlm.nih.gov/articles/PMC11998341/
- Earlier CVC-ColonDB 300 images / 13 sequences / 13 patients in EndoSceneStill: https://onlinelibrary.wiley.com/doi/10.1155/2017/4037190

These sources are used to document the version / provenance discrepancy, not to assign group IDs to our 266 test-list images.
