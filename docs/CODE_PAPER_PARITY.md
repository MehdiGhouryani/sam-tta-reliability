# Code–paper parity audit

**Status: source configuration audited; one hyperparameter discrepancy and evaluation-metric ambiguity remain.**

## Checkpoint identity

The archived CVC run recorded:

- Filename: `sam_vit_b_01ec64.pth`
- Download URL: `https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth`
- Observed SHA-256: `ec2df62732614e57411cdcf32a23ffdf28910380d03139ee0f4fcbe91eb8c912`

The original notebook marked this as `verified=false` because its pin manifest did not contain a trusted expected SHA-256. A later independent cross-check found the exact same SHA-256 on multiple mirrors of the file, including Hugging Face's `andzhang01/segment_anything` and `ybelkada/segment-anything` copies. Meta's official Segment Anything README identifies `sam_vit_b_01ec64.pth` as the ViT-B checkpoint and links the same Meta download URL.

**Assessment:** the recorded file hash is strongly corroborated as the canonical SAM ViT-B checkpoint. The original notebook's `verified=false` accurately describes what it checked at run time, but should not now be interpreted as evidence of a corrupted or wrong checkpoint. Meta does not publish a checksum in the README inspected here, so retain the independent mirror corroboration note.

## Configuration used by the archived CVC runner

The notebook's helper `samtta_command` defaults to `configs/config_brats.py`; the CVC source-only command also defaults to this config. The notebook pins the pristine config hashes and the upstream repository commit.

| Setting | Pinned code / archived runner | SAM-TTA paper | Assessment |
|---|---|---|---|
| SAM backbone | ViT-B | ViT-B | Match |
| LoRA rank | 4 | 4 | Match |
| Batch size | 1 | 1 | Match |
| LoRA + prompt-encoder optimizer LR | `config_brats.py: 1e-3` | 1e-3 | Match |
| Weight decay | inherited from `base_config.py: 1e-4` | 1e-4 | Match |
| Prompt encoder | `setup_pm()` explicitly makes it trainable | Entire prompt encoder optimized | Match |
| Image encoder | frozen before LoRA insertion; LoRA added at rank 4 | LoRA module optimized | Consistent |
| Mask decoder | frozen | Not listed as trainable | Consistent |
| Teacher momentum | `momentum_update(..., 0.95)` | EMA rate 0.95 | Match |
| SBCT / Bézier optimizer LR | `optim.Adam(..., lr=0.1)` in `methods/adaptation_samtta.py` | 0.01 | **10× discrepancy** |

The archived notebook's prior warning that it could not find `model_lr = 1e-4` is not a valid reason to question the CVC run: the selected `config_brats.py` explicitly overrides the base `opt.learning_rate` to `1e-3`, which matches the paper. The default `configs/config.py` uses `1e-4`, but that is not the config selected by the archived CVC runner.

The confirmed code–paper discrepancy is the SBCT optimizer learning rate: the pinned implementation uses 0.1, while the paper's Section IV-A.5 reports 0.01. Do not silently change this in the paper-faithful code path. Preserve the official-code reproduction and add a separate controlled sensitivity run at 0.01 if the exact published setting is to be tested.

## Seed handling

The notebook patch changes the SAM-TTA seed from the upstream hard-coded 1337 to a CLI-provided seed, and adds per-step loss logging. Its stated patch purpose is logging / seed control; it does not change the loss computation or adaptation update. The archived CVC TTA run uses seeds 0, 1, and 2. The source-only run uses the unpatched source command and its default seed.

This is a deliberate multi-seed extension, but it is not a byte-identical reproduction of a single paper seed. Keep it documented.

## Metric geometry and HD95

The paper's Section IV-A.4 defines DSC and HD95 at a high level, but does not fully specify array dimensionality, pixel spacing, or the surface-distance implementation details needed to reproduce its HD95 exactly.

At the pinned upstream code commit:

- `Model.decode` returns each predicted mask with a leading singleton batch dimension, shape `(1, H, W)`.
- `utils/eval_utils.py:calculate_metrics` converts that tensor directly to NumPy and calls `medpy.metric.binary.hd95(pred_mask_np, gt_mask_np)` without squeezing the singleton dimension first.
- The official-code metric therefore treats a 2-D image as a 3-D array with depth 1. This is the depth-one surface-distance artefact identified by the archived notebook.
- The notebook separately computes a native true-2D metric after restoring the original image geometry.

This explains why the two archived HD95 paths differ so substantially. The official-code-compatible 1024-output path is closer to the paper's reported HD95, but the singleton-depth convention is geometrically questionable. The native true-2D path is more interpretable for a 2-D image, but may not match the paper's historical implementation.

**Do not select a metric implementation merely because it matches the published number.** Report both paths with explicit labels until the paper authors' exact evaluation code / metric geometry can be verified. The main comparison should use a defensible 2-D metric, while a separate official-code reproduction table may include the historical depth-1 calculation with a warning.

## Metric / result parity

The paper reports CVC-ColonDB Table III values:

- Source SAM: Dice 87.58, HD95 8.20.
- SAM-TTA: Dice 89.08, HD95 7.28.

The archived notebook reports:

- Native true-2D: Source Dice 86.6106 / HD95 27.3156; SAM-TTA Dice 89.1237 ± 0.1484 / HD95 20.3678 ± 0.3566.
- Official 1024-output path: Source Dice 86.5912 / HD95 9.1997; SAM-TTA Dice 89.1058 ± 0.1472 / HD95 7.7743 ± 0.1093.

The source-only Dice differs from the paper by about 0.97 percentage points, while SAM-TTA Dice is close (about +0.05 points). The checkpoint fingerprint is strongly corroborated and the selected LoRA / prompt LR matches the paper. The SBCT LR discrepancy affects adaptation, not the frozen source-only prediction. Therefore the source-only Dice gap remains an independent unresolved issue; investigate exact image-mask pairing, test-list ordering / content, image preprocessing, prompt tensor geometry, and source prediction selection.

The paper's reported CVC HD95 values are closer to the official depth-1 calculation than to the native 2-D calculation, but the exact paper geometry remains unconfirmed. Similar SAM-TTA Dice alone is not sufficient to claim full reproduction.

## Required follow-up

- [ ] Run a separate controlled CVC sensitivity test with SBCT LR 0.01, keeping every other setting fixed.
- [ ] Preserve the original code-path result at SBCT LR 0.1 as the pinned implementation run.
- [ ] Re-run source-only and SAM-TTA with identical prompt list, preprocessing, and evaluation code.
- [ ] Export and archive per-case CSVs and prediction masks / hashes outside Git.
- [ ] Determine the exact paper metric geometry / formula if authors' code or supplementary details permit.
- [ ] Reconcile the 0.97-point source Dice gap before calling the paper reproduced.
