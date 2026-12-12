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

## Metric / result parity

The paper reports CVC-ColonDB Table III values:

- Source SAM: Dice 87.58, HD95 8.20.
- SAM-TTA: Dice 89.08, HD95 7.28.

The archived notebook reports:

- Native true-2D: Source Dice 86.6106 / HD95 27.3156; SAM-TTA Dice 89.1276 ± 0.1557 / HD95 20.3608 ± 0.3623.
- Official 1024-output path: Source Dice 86.5912 / HD95 9.1997; SAM-TTA Dice 89.1094 ± 0.1536 / HD95 7.7712 ± 0.1162.

The notebook explicitly notes that its paper does not define the precise surface-distance formula / geometry and that the 1024-padded `(1,H,W)` path has a depth-1 surface artefact. The paper reports HD95 in pixels but does not provide enough detail in the inspected section to identify which of these two paths exactly matches the table.

**Do not select a metric implementation merely because it matches the published number.** The correct next action is to document the official preprocessing, prediction geometry, mask geometry, dimensionality, spacing, empty-mask handling, and surface-distance definition, then report both a faithful official-code path and an independently justified 2-D path.

The archived source-only Dice differs from the paper by about 0.97 percentage points, while SAM-TTA Dice is close (about +0.05 points). This is unresolved and requires an apples-to-apples run / metric audit. The similar SAM-TTA Dice alone is not sufficient to claim full reproduction.

## Required follow-up

- [ ] Run a separate controlled CVC sensitivity test with SBCT LR 0.01, keeping every other setting fixed.
- [ ] Preserve the original code-path result at SBCT LR 0.1 as the pinned implementation run.
- [ ] Re-run source-only and SAM-TTA with identical prompt list, preprocessing, and evaluation code.
- [ ] Export and archive per-case CSVs and prediction masks / hashes outside Git.
- [ ] Determine the exact paper metric geometry / formula if authors' code or supplementary details permit.
- [ ] Reconcile the 0.97-point source Dice gap before calling the paper reproduced.
