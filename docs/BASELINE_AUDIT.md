# Archived baseline audit

> Evidence record, not an execution queue. Current priority and sequencing live in the [project roadmap](ROADMAP.md).

## Source artifact

The supplied `BASELINE-.rar` archive was extracted and inspected. It contains:

| File | Size (bytes) | Notebook cells |
|---|---:|---:|
| `CVC_ColonDB_SAMTTA.ipynb` | 210,820 | 45 |
| `FHP_REFUGE_EviATTA.ipynb` | 4,835,450 | 23 |
| `pancreas-mri-samtta-template.ipynb` | 224,738 | 22 |
| `Project_Progress_Summary.md` | 1,925 | — |

SHA-256:
- Archive: `ffa7a2b3c053111f4fe07eb08edfd2147c1302c8570de6a6a2ae3cfd33b113fa`
- CVC notebook: `52d7b4242c26fdaa1320f061ff8c6237fb4a91230b412b3b5a0a4196b14f536e`
- FHP/REFUGE notebook: `73fd9e6ebb9adee7d68ecda6ef09af3ba6186b6fcd16ce2be462d17436d77a55`
- Pancreas notebook: `19833c6e77da5fcd23b9734226f96ecaac337826816b2908efec26d2c05459ec`
- Progress summary: `7432a92caf0a7330d236425f7c9434d8a564bc518043cfde531e7f716aca1f81`

These hashes identify the exact supplied artifacts. The notebook files have not yet been committed to this repository. The original archive and a ZIP containing the extracted notebooks are retained in the working session; do not reconstruct the originals from this summary.

## CVC-ColonDB — SAM-TTA

Recorded in the notebook output:

- Official evaluation list: 266 image-mask pairs.
- Source files discovered: 380 images and 380 masks; 266 pairs were staged from the pinned official list.
- Native image shape recorded: 500 × 574.
- Prompt setting: `box`.
- SAM-TTA seeds: 0, 1, 2.
- Dataset staging and layout checks passed in the archived run.
- Native 2-D round-trip geometry control: median Dice 1.0000, minimum 1.0000.
- Upstream SAM-TTA repository commit: `f69bcdbade016dd2508352ea7e247a82aaa74c7f`.

### Checkpoint fingerprint

The archived notebook records the official SAM ViT-B checkpoint filename / Meta download URL and the downloaded file SHA-256:

`ec2df62732614e57411cdcf32a23ffdf28910380d03139ee0f4fcbe91eb8c912`

The notebook itself marked the file `verified=false` because its pin manifest had no expected checksum. A later independent cross-check found the exact same SHA-256 on multiple Hugging Face mirrors of `sam_vit_b_01ec64.pth`; Meta's official SAM README identifies that filename as the ViT-B checkpoint and links the same download URL.

**Assessment:** the archived checkpoint fingerprint is strongly corroborated as the canonical SAM ViT-B file. The notebook's original `verified=false` describes its in-run verification status, not evidence that the checkpoint was wrong. Meta's README does not publish a checksum, so record the corroboration source rather than calling it a Meta-published hash.

### Archived metrics

| Method / metric basis | Dice mean | Dice SD | HD95 mean | HD95 SD |
|---|---:|---:|---:|---:|
| Source-only, native 2-D | 86.6106 | — | 27.3156 | — |
| SAM-TTA, native 2-D, 3 seeds | 89.1237 | 0.1484 | 20.3678 | 0.3566 |
| Source-only, repository-compatible 1024-padded | 86.5912 | — | 9.1997 | — |
| SAM-TTA, repository-compatible 1024-padded, 3 seeds | 89.1058 | 0.1472 | 7.7743 | 0.1093 |

The SAM-TTA paper's arXiv v2 Table III reports CVC-ColonDB: Source SAM Dice / HD95 = 87.58 / 8.20; SAM-TTA = 89.08 / 7.28. The paper is published in IEEE Transactions on Image Processing (2026, volume 35, pages 10745–10756; DOI 10.1109/TIP.2026.3732647). These paper values are a reference, not proof that our archived run reproduces the paper.

**Per-case finding:** the recovered output bundle contains aligned E0 and three-seed per-case CSVs. Mean Dice gain is +2.5132 points, but 57/266 cases (21.4%) have a negative mean Dice change across seeds and 49/266 worsen in all three seeds. See [CVC per-case results](CVC_PER_CASE_RESULTS.md).

**Metric caution:** native true-2D HD95 and the repository-compatible padded HD95 are different calculations. The pinned upstream `Model.decode` returns each mask with shape `(1,H,W)`, and `utils/eval_utils.py:calculate_metrics` passes this directly to MedPy's `binary.hd95` without squeezing the singleton dimension. The official-code path therefore computes a depth-1 3-D surface distance for a 2-D image. The notebook flags this artefact. The paper defines HD95 only at a high level and does not specify enough geometry / implementation detail to identify the exact table calculation. The padded value is numerically closer to the paper table, but must not be selected solely because of that match.

The source-only native Dice is about 0.97 percentage points below the paper value; SAM-TTA native Dice is about 0.05 points above it. This gap remains unresolved. The source checkpoint is now strongly corroborated and the selected LoRA / prompt-encoder learning rate matches the paper; the SBCT LR differs (pinned code 0.1, paper 0.01). Investigate image-mask pairing, test-list ordering / content, image preprocessing, prompt tensor geometry, and source prediction selection. See [Code–paper parity audit](CODE_PAPER_PARITY.md).

### Verified prompt provenance

The prompt source is no longer an open question. The CVC notebook sets `PROMPT = "box"`. At the pinned upstream commit:

1. `datasets/__init__.py` routes CVC TTA to `datasets/ISIC_test.py`.
2. `ISIC_test.py` reads the ground-truth mask, decodes it, and computes `cv2.boundingRect(mask)` for each target mask.
3. `utils/eval_utils.py:get_prompts` returns those boxes for the `box` prompt.
4. `methods/adaptation_samtta.py` passes the prompt to both the anchor and student branches.

The paper's Section IV-A.1 explicitly states that the bounding boxes are oracle prompts derived from ground-truth masks and are shared by all compared methods and both teacher / student branches.

**Interpretation:** the TTA loss is unsupervised with respect to the target mask, but the model receives a target-location prompt derived from that mask. The paper-faithful CVC benchmark is therefore an **oracle-box protocol**, not fully annotation-free end-to-end inference. This is intentional and consistent with the paper. See [Prompt provenance audit](PROMPT_PROVENANCE_AUDIT.md).

The upstream `point` prompt is not a non-oracle alternative: `get_prompts` derives its point prompts from `gt_masks` as well.

### Code–paper hyperparameter parity

The archived runner defaults to `configs/config_brats.py`, not `configs/config.py`. The selected config sets the LoRA / prompt-encoder optimizer learning rate to `1e-3`, matching the paper; weight decay is inherited as `1e-4`. The prior audit warning about not finding a literal `model_lr = 1e-4` was misleading and is superseded.

One actual discrepancy remains: the pinned source code uses SBCT / Bézier optimizer LR `0.1`, while the paper's implementation details report `0.01`. The notebook patch adds seed control and loss logging; it does not change this optimizer LR or the loss calculation. See [Code–paper parity audit](CODE_PAPER_PARITY.md).

## Pancreas MRI — SAM-TTA

The notebook records a five-seed run summary:

- Source-only Dice: 63.81 (mean reported as 63.808 in the CSV-order run).
- SAM-TTA: 74.04 ± 0.64 Dice across five seeds.
- SAM-TTA HD95: 13.63 ± 0.68 across five seeds.
- Paper reference recorded in the notebook: Dice 74.41, HD95 14.26.

A separate single CSV-order run over 1,000 cases records:
- Source-only Dice: 63.808.
- SAM-TTA Dice: 73.7899.
- Mean paired Dice gain: +9.9814.
- Cases improved: 742.
- Cases worsened: 258.
- Sign-test p-value: 7.55e-55.
- Wilcoxon p-value: 2.16e-78.

This is direct archived evidence that aggregate improvement can coexist with per-case degradation. It motivates the research question but does **not** establish the harmful-update rate on CVC-ColonDB or on other datasets.

## FHPsAOP and REFUGE — EviATTA

The notebook records:

- FHPsAOP archive hash matches the expected MD5.
- FHPsAOP splits: train 2,800; validation 400; test 800.
- FHPsAOP audit: 3 duplicate-image groups, with 2 groups spanning splits; 439 duplicate-mask groups.
- REFUGE inventory: 800 images, split across two camera domains (400 each).
- The notebook reports 24 runs in its aggregation output and flags 4/24 runs in its descriptive health summary.

**Critical protocol issue:** the EviATTA implementation explicitly obtains `Oracle.box(i)` from masks and uses `Oracle.label_at` for annotated pixels. Its existing FHPsAOP / REFUGE runs therefore use ground-truth information in the prompt / annotation path. They cannot be described as strict unlabeled-prompt TTA without redesigning that protocol.

## Interpretation

1. CVC is a valid candidate for **paper-faithful oracle-box reproduction**, but not for a strict prompt-independent test.
2. The notebook's aggregate summary alone did not provide the per-case harm distribution; the separately recovered aligned exports now do. See [CVC per-case results](CVC_PER_CASE_RESULTS.md).
3. The Pancreas CSV-order output contains a per-case harm count (258/1,000), but it is a different dataset and stream.
4. The EviATTA notebook exposes split-duplicate and GT-derived-prompt / annotation concerns that must be resolved before strict unlabeled-TTA claims.
5. All numbers above are archived notebook outputs, not fresh runs from this repository.

## Open baseline-audit items (not execution order)

- [ ] Import the original notebooks byte-for-byte and verify the recorded hashes before committing them.
- [x] Recover aligned per-case CVC source / SAM-TTA metric exports; prediction masks were not retained in the archive.
- [ ] Run the SBCT LR 0.01 sensitivity separately; preserve the pinned-code LR 0.1 result.
- [ ] Reconcile the source-only Dice gap and exact paper metric geometry.
- [x] Map all 266 selected CVC frames to 15 documented video sequences; patient / procedure identity remains unverified.
- [x] Separate Track A oracle-box reproduction from Track B prompt-independent evaluation; the Track B prompt source is still not frozen.
