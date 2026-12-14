# Dataset readiness matrix for SAM-TTA Reliability

**Purpose:** distinguish prior SAM-TTA baselines from EviATTA experiments and identify which data can support the professor's no-label, group-disjoint reliability evaluation.

| Dataset | Prior experiment in archived materials | Prior method / model | Prompt and test-label protocol | Grouping / current role |
|---|---|---|---|---|
| Pancreas MRI | 1,000-slice run; 5 seeds; Source Dice 63.81; SAM-TTA 74.04 ± 0.64 | SAM-TTA reimplementation with SAM ViT-B, LoRA Q/V, SBCT, EMA teacher | Boxes are derived from GT masks in preprocessing. | CSV has only image/mask columns; current loader reads each NIfTI row as a 2-D sample. Volume / patient grouping must be reconstructed before any split. Candidate SAM-TTA development dataset. |
| CVC-ColonDB | 266 official pairs; 3 seeds; Source Dice 86.61; SAM-TTA 89.12 ± 0.15 | SAM-TTA official-code reproduction, SAM ViT-B | Oracle box derived from GT mask. | All 266 cases map to 15 documented video sequences. All 15 groups have been explored; development / exploratory only. |
| FHPsAOP | 4,000 images; zero-shot Dice 73.86; EviATTA batch-20 Dice 82.80 ± 0.32 | EviATTA with SAM-Med2D, LoRA + sigma head | Initial GT-derived box and active oracle point labels. Notebook concatenates train, validation, and test splits into one adaptation stream. | Not a no-label SAM-TTA baseline and no untouched FHP test split remains in that prior run. Requires a SAM-TTA adapter if retained for broader evaluation. |
| REFUGE | 800 images (400 Zeiss + 400 Canon); zero-shot Dice 93.83; EviATTA instance-wise Dice 94.46 ± 0.07 | EviATTA with SAM-Med2D, LoRA + sigma head | Initial GT-derived box and active oracle point labels. | Prior notebook loads 400 Zeiss `g/n` + 400 Canon `V` cases; it does not load `T` filenames. The official REFUGE 400-case T subset is a candidate only if authorized T masks can be verified; the challenge page explicitly documents GT provision for training, while third-party listings of a Test-GT archive are not sufficient provenance. Requires a SAM-TTA adapter. |

## Important scope clarification

The four datasets are not four equivalent SAM-TTA baselines:

- Existing SAM-TTA runs are available for CVC-ColonDB and Pancreas MRI.
- Existing FHPsAOP and REFUGE runs are EviATTA experiments. EviATTA uses SAM-Med2D and active annotation-oracle point queries; these results cannot be merged into the no-label SAM-TTA comparison.
- The pinned upstream SAM-TTA repository contains CVC and Pancreas loaders, but no REFUGE or FHPsAOP loader. New adapters and protocol tests are required for those datasets.
- All archived SAM-TTA runs inspected so far use GT-derived box prompts. A prompt-independent Track B is still required.

## Recommended dataset roles

1. **CVC-ColonDB:** exploratory development and signal discovery only; preserve its oracle-box reproduction results and video-sequence mapping.
2. **Pancreas MRI:** potential second SAM-TTA development / replication dataset after reconstructing patient / volume groups and auditing the exact 1,000-slice CSV.
3. **REFUGE official 400-case `T` split:** the prior EviATTA notebook's filename filters loaded only `g/n` and `V` cases, not `T`. However, the official challenge page explicitly says the 400 training images are provided with pixel-wise GT and describes the remaining 800 as test images. Third-party dataset-preparation pages list a `REFUGE-Test-GT.zip`, but authorized provenance / contents are not verified. Do not call T a scored confirmatory set until its masks are verified; if unavailable, it can only be an unlabeled deployment set.
4. **FHPsAOP:** broader cross-modality evaluation only after a SAM-TTA data adapter and leakage-safe split are designed; the previous EviATTA run concatenated all three provided splits and queried labels.

## Non-negotiable

- Do not call EviATTA results SAM-TTA results.
- Do not treat GT-derived boxes or active point queries as label-free test-time operation.
- Keep all methods on identical prompts and stream orders.
- Split by patient / volume / video where identifiers exist.
- Use the official REFUGE test split only after its provenance and access are verified.
