# REFUGE prior-run audit and confirmatory-test opportunity

> Dataset evidence only. The [project roadmap](ROADMAP.md) controls whether and when any follow-up is started.

**Status: the archived REFUGE notebook is an EviATTA active-annotation experiment, not a SAM-TTA reliability run. Its 800 loaded cases are train + validation; the official 400-case T split is not loaded. Whether authorized T-split masks are available for a scored confirmatory experiment remains unresolved.**

## 1. Exact prior artifact inspected

The original `BASELINE-.rar` archive contains `FHP_REFUGE_EviATTA.ipynb` and `Project_Progress_Summary.md`. The notebook has 23 cells and embedded execution outputs. Its recorded REFUGE table is:

| EviATTA mode | Dice |
|---|---:|
| Zero-shot | 93.83 |
| Batch 10% | 94.07 ± 0.03 |
| Batch 20% | 94.09 ± 0.03 |
| Instance-wise | 94.46 ± 0.07 |

These are historical EviATTA outputs, not SAM-TTA results and not results of the proposed reliability controller.

## 2. Why these results are not a SAM-TTA baseline

The notebook's own code describes EviATTA as:
- SAM-Med2D, not the original SAM ViT-B backbone used by the archived SAM-TTA CVC run;
- LoRA on the output projection of each image-encoder attention block plus a variational `SigmaHead`;
- an EviATTA active-annotation method, not label-free SAM-TTA;
- an initial bounding box obtained from the ground-truth mask through `Oracle.box`;
- five queried point labels per selected image through `Oracle.label_at`.

The notebook explicitly says ground truth enters through the initial box and the annotation oracle. Consequently, its REFUGE metrics cannot be compared directly with the professor's no-label SAM-TTA reliability experiment. Do not merge these EviATTA results into the SAM-TTA baseline table.

## 3. What REFUGE subset did the notebook load?

The notebook's `eviatta.refuge` loader defines:

- Zeiss cases by filename stem matching `[gn]\d+`, expected 400;
- Canon cases by filename stem matching `V\d+`, expected 400;
- total loaded images: 800;
- image and mask source resolution: 800 × 800 ROI crops;
- resized input and binary target: 256 × 256;
- binary target: optic disc = cup + rim, derived as `mask <= 200`.

The loader does not match `T####` filenames. The official REFUGE challenge has 1,200 images split into 400 training, 400 offline validation, and 400 on-site test images. Training images are from Zeiss; validation and test images are from Canon. Therefore, the 800 images used in this notebook correspond to the 400 Zeiss training and 400 Canon validation subsets; the official 400-case `T####` test subset was not loaded by this notebook.

Official dataset description: https://refuge.grand-challenge.org/Details/ (the page specifies GT provision for the 400 training images, not public T-mask access). A third-party MMSegmentation preparation guide lists archives named `REFUGE-Test-GT.zip` and `REFUGE-Validation400-GT.zip`, but that listing alone does not establish the provenance, authorization, completeness, or exact contents of a T-GT archive: https://mmsegmentation.readthedocs.io/en/main/user_guides/2_dataset_prepare.html

The official challenge describes pixel-wise optic-disc and optic-cup annotations from seven glaucoma specialists. A published REFUGE challenge paper reports release of 1,200 images with ground-truth segmentations: https://pubmed.ncbi.nlm.nih.gov/31630011/

## 4. Split and grouping caveats

The prior notebook's manifest records `split` (Zeiss / Canon), `case`, image path, and mask path; it does not contain a patient identifier. The official 400/400/400 challenge partition is useful, but we must not claim patient-disjointness solely from camera or filename prefixes. Before a final risk-calibration claim:

1. Obtain the official `T####` 400-case test images. Separately verify whether a T-mask archive is available from an authorized source; do not assume it from third-party file listings.
2. Verify that the 400 `g/n` training, 400 `V` validation, and 400 `T` test cases are disjoint and that the source does not contain paired-eye / repeated-subject records across splits.
3. Preserve the official split; do not randomly repartition individual images across domains.
4. Use the 400 training cases for evaluator / prompt-proposer training and the 400 validation cases for calibration only if the exact official split and intended protocol permit it.
5. Keep all test masks hidden from prompt generation, feature extraction, training, calibration, threshold selection, and online decisions.

The earlier EviATTA experiment used the 800 training + validation images with oracle boxes and point-label queries. Those 800 may be considered prior development data for this project, not a fresh test set. The official 400 `T` cases are the only REFUGE subset not loaded by that notebook, but a scored confirmatory study requires verified, authorized reference masks. If those masks are unavailable, T can support unlabeled deployment only, not offline Dice / HD95 validation.

## 5. Implications for the SAM-TTA Reliability project

- REFUGE T is a possible confirmatory candidate because the prior EviATTA notebook did not load it; it becomes a scored confirmatory set only if authorized reference masks and split / subject provenance are verified.
- The SAM-TTA upstream repository pinned for CVC contains CVC and Pancreas loaders but no REFUGE loader. A new data adapter is required before SAM-TTA can be run on REFUGE.
- The archived EviATTA loader's optic-disc target (cup + rim) is a possible task definition, but the SAM-TTA target must be frozen explicitly. Do not mix optic-disc and optic-cup metrics.
- The archived EviATTA box is GT-derived and its point-query protocol uses labels. It is not a valid Track B prompt source.
- A prompt-independent prompt proposer must be frozen and shared across all five SAM-TTA arms. A train-only optic-disc detector / segmenter that outputs boxes on validation and test images is a candidate; evaluate its prompt recall and box quality offline, without exposing test masks to the model.
- Report the official oracle-box track separately if reproducing the historical SAM-TTA protocol; it is not the prompt-independent primary result.

## 6. Open verification items (not execution order)

1. Obtain the official REFUGE 400-case `T` test images and verify whether authorized T masks are available; record the source, license / terms, and checksums.
2. Audit case IDs / duplicates and whether subject identifiers or one-image-per-subject evidence are available.
3. Implement and test a REFUGE adapter for the pinned SAM-TTA code, keeping native-resolution geometry and metric conventions explicit.
4. Freeze the optic-disc target and train-only prompt-generation method.
5. Use the official 400 training / 400 validation / 400 test partition for train / calibration / final test only after split provenance is confirmed.

**Guardrail:** do not treat the prior EviATTA metrics as SAM-TTA results.
