# Archived baseline audit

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

These hashes identify the exact supplied artifacts. The notebook files have not yet been committed to this repository.

## CVC-ColonDB — SAM-TTA

Recorded in the notebook output:

- Official evaluation list: 266 image-mask pairs.
- Source files discovered: 380 images and 380 masks; 266 pairs were staged from the pinned official list.
- Native image shape recorded: 500 × 574.
- Prompt setting: `box`.
- SAM-TTA seeds: 0, 1, 2.
- Dataset staging and layout checks passed in the archived run.
- Native 2-D round-trip geometry control: median Dice 1.0000, minimum 1.0000.

### Archived metrics

| Method / metric basis | Dice mean | Dice SD | HD95 mean | HD95 SD |
|---|---:|---:|---:|---:|
| Source-only, native 2-D | 86.6106 | — | 27.3156 | — |
| SAM-TTA, native 2-D, 3 seeds | 89.1276 | 0.1557 | 20.3608 | 0.3623 |
| Source-only, repository-compatible 1024-padded | 86.5912 | — | 9.1997 | — |
| SAM-TTA, repository-compatible 1024-padded, 3 seeds | 89.1094 | 0.1536 | 7.7712 | 0.1162 |

The notebook records paper-reference values for CVC-ColonDB from arXiv:2506.05221v2, Table III: Source SAM Dice / HD95 = 87.58 / 8.20; SAM-TTA = 89.08 / 7.28. These references are transcribed from the notebook and still require independent paper verification.

**Metric caution:** native 2-D HD95 and the repository-compatible padded HD95 are different calculations. The notebook itself flags a depth-1 surface artefact in the padded calculation. Do not compare these columns interchangeably or claim paper reproduction from Dice alone.

**Critical open question:** the notebook sets `PROMPT = "box"`, but the new strict test protocol requires confirming the box source. If boxes are derived from the ground-truth mask, the existing evaluation is not a valid no-GT-prompt test for this project. Audit the upstream dataset and prompt path before using this baseline as the final feasibility protocol.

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

The notebook audit also reports a warning: its automatic check did not locate `model_lr = 1e-4` in the expected configuration locations. The notebook says this needs review before all settings are described as repository-faithful.

## FHPsAOP and REFUGE — EviATTA

The notebook records:

- FHPsAOP archive hash matches the expected MD5.
- FHPsAOP splits: train 2,800; validation 400; test 800.
- FHPsAOP audit: 3 duplicate-image groups, with 2 groups spanning splits; 439 duplicate-mask groups.
- REFUGE inventory: 800 images, split across two camera domains (400 each).
- The notebook reports 24 runs in its aggregation output and flags 4/24 runs in its descriptive health summary.

**Critical protocol issue:** the EviATTA implementation explicitly obtains `Oracle.box(i)` from masks and uses `Oracle.label_at` for annotated pixels. Therefore its existing prompt / annotation path uses ground-truth information. These runs cannot be treated as strict unlabeled-prompt test-time adaptation without redesigning the prompt and annotation protocol.

## Interpretation

1. CVC is the supervisor-preferred initial feasibility candidate, but prompt provenance must be audited first.
2. The archived CVC aggregate results show an average Dice gain; they do not provide the per-case harm distribution in the summary output inspected here.
3. The Pancreas CSV-order output already contains a per-case harm count (258/1,000), but it is a different dataset and stream.
4. The EviATTA notebook exposes split-duplicate and GT-derived-prompt/annotation concerns that must be resolved before reusing it for strict TTA claims.
5. All numbers above are archived notebook outputs, not fresh runs from this repository.

## Next audit actions

- Import the original notebooks unchanged and preserve their hashes.
- Trace CVC box generation to its source and document whether it uses masks.
- Obtain the aligned per-case CVC source / post-update metrics.
- Verify paper tables and metric definitions directly from the cited paper.
- Freeze the exact SAM checkpoint, upstream commit, configuration, and sample order.
