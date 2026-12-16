# Pinned SAM-TTA runner integration map

**Target upstream:** `JianghaoWu/SAM-TTA`, commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f`.
**Status:** exact integration points audited; this patch map is not yet applied to or executed against the upstream runner.

## 1. Install and import

With both repositories available locally and the pinned SAM-TTA virtual environment active, install this package in editable mode:

```bash
pip install -e /path/to/sam-tta-reliability
```

Then, in `methods/adaptation_samtta.py`, add imports:

```python
from samtta_reliability import (
    CandidateEvaluation,
    StateStore,
    build_samtta_state_registry,
    run_pinned_samtta_case,
    run_samtta_prediction_trial,
    run_samtta_trial,
    TrackBManifestDataset,
    update_w_max,
)
```

Inside `train_sam`, immediately after creating `transform_auto` and `optimizer_auto`, replace the local `w_max = 0.0` with:

```python
counters = StateStore(w_max=0.0, stream_step=0)
state_registry = build_samtta_state_registry(
    student=model,
    anchor=anchor_model,
    sbct=transform_auto,
    optimizer=optimizer,
    sbct_optimizer=optimizer_auto,
    scheduler=scheduler,
    counters=counters,
)
```

This registry is created once per stream, not once per case.

## 2. Running SBCT loss weight

Replace the local tensor assignment:

```python
if w > w_max:
    w_max = w
w_i = w / w_max
```

with:

```python
w_denom = update_w_max(counters, w)
w_i = w / w_denom
```

The stored `w_max` is a Python float and is included in the transaction. The denominator is epsilon-clamped to prevent a zero-over-zero case.

## 3. Per-case transaction boundary

The pinned `train_sam` already computes a student prediction before the optimizer steps (`pred_masks`) and another prediction after the update. The first prediction is currently used for the adaptation loss but is not retained for deployment if a candidate update is rejected. Preserve both outputs explicitly.

The new `run_pinned_samtta_case(...)` adapter implements the pinned update sequence against the upstream APIs. It receives one transformed image and one prompt; it does not accept labels or evaluator state. Pass the upstream loss / EMA functions explicitly:

```python
from samtta_reliability import run_pinned_samtta_case, decide_update

outcome = run_pinned_samtta_case(
    case.image,
    case.to_sam_prompt(device=fabric.device),
    state_registry=state_registry,
    fabric=fabric,
    dice_loss=dice_loss,
    feature_alignment_loss=kl_spatial_per_channel,
    momentum_update=momentum_update,
    # Standard SAM-TTA control arm: commit every candidate update.
    decide_features=lambda _: decide_update(
        use_evidence_gate=False,
        use_benefit_gate=False,
    ),
)
deployed_prediction = outcome.prediction
pre_update_prediction = outcome.pre_update_prediction
candidate_prediction = outcome.candidate_prediction
unlabeled_features = outcome.features
```

The adapter validates the RGB tensor, box / point prompt shapes, callback contracts, and finite pixel values, then moves the image and prompt to the Fabric device. It captures the pre-update prediction in evaluation mode, restores the model's original per-module modes, then performs the original training-mode anchor / student loss forward passes, both optimizer steps, scheduler step, gradient clearing, EMA update, and an evaluation-mode candidate prediction. Both predictions therefore use evaluation mode; this adds one pre-update forward pass and its cost must be reported. It clones the evaluation-mode pre-update prediction before optimizer steps and returns the selected binary mask, both evaluation-mode paired predictions, and the validated scalar feature vector. The paired predictions and features are for post-decision offline evaluation / training export; never feed Ground Truth back into the decision callback.

For Evidence-only, Benefit-only, and Full arms, replace the always-accept callback with the frozen evidence policy and calibrated benefit predictor. Those models and calibration thresholds do not exist yet; do not use a hand-written threshold as a substitute or report a method result before calibration.

`run_pinned_samtta_case` uses `run_samtta_prediction_trial` internally. The stream counter advances once after commit or rollback, and remains unchanged if the trial or decision raises. The state registry must be created once per stream, not once per case.

## 4. Prompt and Ground-Truth separation

The pinned upstream helper `utils.eval_utils.get_prompts` has two behaviors:
- `box`: returns the loader's `bboxes`, which `datasets/ISIC_test.py` (CVC) and `datasets/NII_test.py` derive from the test mask;
- `point`: calls `get_point_prompts(gt_masks, ...)`, directly reading the test mask.

Both are oracle prompts. The current `NIIDataset` also reads each test mask and creates instance boxes before the model sees the case. Therefore, the current loader cannot be called Track B merely because the controller itself receives no mask argument.

- **Track A:** retain the official oracle-box protocol for paper-faithful reproduction; label it explicitly.
- **Track B:** use an image-only test dataset and a frozen human-provided or image-only prompt provider. The prompt provider must not load mask paths or derive coordinates from masks. All five arms receive the same prompt record.
- For Track B, do not use the current point-prompt path. Do not use the current GT-derived box path.

- A strict JSONL manifest schema is now available through `load_unlabeled_manifest(path)`. Each row contains only `case_id`, relative `image_path`, `image_size` (`width`, `height`), `group_id`, and `prompt` (`kind`, `coordinates`, `source`, `coordinate_space`). It rejects label / mask fields, unknown columns, duplicate case IDs, unsafe absolute / parent-traversal paths, invalid prompt geometry, coordinates outside the original image bounds, and missing group IDs. Prompt coordinates must be in original-image pixels. It validates manifest metadata but does not load image pixels or generate prompts.

Example row:

```json
{"case_id":"case-001","image_path":"images/case-001.png","image_size":{"width":640,"height":480},"group_id":"sequence-01","prompt":{"kind":"box","coordinates":[10,12,80,90],"source":"human_prompt","coordinate_space":"original_image_pixels"}}
```

Use a documented human-provided prompt source or a frozen image-only proposer trained without final-test labels. The string in `source` is provenance metadata, not independent proof; preserve the actual prompt-generation records separately.

Before passing a prompt to the upstream `Model`, convert its original-image coordinates to the same resized-and-centered-padded canvas used by `ResizeAndPad`:

```python
from samtta_reliability import transform_prompt_to_sam_canvas

coords = transform_prompt_to_sam_canvas(
    case.prompt,
    case.image_size,  # (width, height)
    model.model.image_encoder.img_size,
)
# box: torch.tensor([coords], dtype=torch.float32, device=fabric.device)
# point: (torch.tensor([[coords]], ...), torch.ones((1, 1), dtype=torch.int64, ...))
```

The image-only dataset adapter now performs that check and returns the transformed image plus the transformed prompt coordinates. A controlled smoke stream must use one prompt kind throughout; the script infers it from the manifest and rejects mixed box / point streams. The adapter never accepts a mask path or mask loader:

```python
import cv2
from datasets.tools import ResizeAndPad
from samtta_reliability import TrackBManifestDataset

def read_rgb(path):
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return None if image is None else cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

target_size = model.model.image_encoder.img_size
resize_and_pad = ResizeAndPad(target_size)
track_b = TrackBManifestDataset(
    "track_b.jsonl",
    "/path/to/CVC",
    image_loader=read_rgb,
    image_transform=resize_and_pad.transform_image,
    target_size=target_size,
)
case = track_b[0]
prompt = case.to_sam_prompt(device=fabric.device)
image_batch = case.image.unsqueeze(0)
# The upstream Model expects a list containing one box tensor or point tuple.
_, predictions, predicted_ious, _ = model(image_batch, [prompt])
```

All five experiment arms must consume the same `TrackBManifestDataset` case and prompt object. Do not instantiate a second prompt provider per arm.

The manifest's recorded dimensions are checked against the actual image dimensions by the adapter before inference.


Validate the manifest before loading the runner:

```bash
PYTHONPATH=src python scripts/validate_track_b_manifest.py --manifest track_b.jsonl --image-root /path/to/CVC --verify-image-size
```

Omit `--image-root` to validate only the schema and group / prompt metadata. `--verify-image-size` reads each image with OpenCV and checks its actual dimensions against the manifest. The CLI reports case, group, prompt-kind, and prompt-source counts without exposing image paths.

- Ground-truth masks belong to a separate evaluator keyed by `case_id`. The evaluator runs only after the prediction has been selected and committed / rolled back. It must not share its mask object with the trial, feature extractor, decision callback, or online logger.

The upstream batch currently also includes GT masks and weak / strong mask augmentations, plus instance counts used only for an unused reduction path in `train_sam`. Remove these unused label-dependent operations from the Track B runner rather than retaining them as hidden dependencies.

## 5. Prediction used for offline scoring

- Accepted: score the candidate prediction returned by `outcome.prediction`.
- Rejected: score the retained pre-update prediction returned by `outcome.prediction`.
- Source-SAM arm: score the frozen source prediction without creating a trial.
- Standard SAM-TTA arm: use the same transaction boundary but a decision callback that always accepts.
- Evidence-only, Benefit-only, and Full: use the corresponding frozen gate configuration.

Only after the decision and any rollback are complete may a separate evaluator read the test mask to compute Dice / HD95 / HA. The mask must never be passed to the trial, feature extractor, decision callback, or logger.

## 6. One-case Track B smoke test

With the pinned SAM-TTA environment active, run from the upstream repository root:

```bash
PYTHONPATH=/path/to/sam-tta-reliability/src python /path/to/sam-tta-reliability/scripts/run_track_b_smoke.py \
  --upstream-root . \
  --cfg configs/config.py \
  --dataset CVC \
  --checkpoint-dir /path/to/checkpoints \
  --checkpoint-sha256 <verified-sha256> \
  --manifest /path/to/track_b.jsonl \
  --image-root /path/to/CVC \
  --max-cases 1 \
  --decision reject
```

The output directory is protected by default. Use a new `--output` path for each run; pass `--overwrite` only when intentionally replacing this script's known artifacts (`selected/`, `pre_update/`, `candidate/`, and `cases.jsonl`). Unrelated files in the output directory are preserved.

The script requires the pinned revision and no tracked upstream changes, resolves config paths, and records checkpoint SHA-256 and runtime provenance. Both paths verify selected prediction and stream counter. The rejection path hashes the real student, anchor, SBCT, both optimizers, scheduler, counters (excluding only the expected stream-step increment), module modes, buffers, gradients, and RNG before / after the case. It aborts if the restored state differs. It also saves the pre-update, candidate, and selected masks plus the prediction-only feature vector under the output directory.

Repeat with `--decision accept` to verify the commit path. This is a smoke test, not a calibrated method experiment; it does not read or score Ground Truth.

## 7. Mandatory runtime checks before any dataset run

1. Run one synthetic batch through the pinned Fabric 2.4.0 environment.
2. Force a rejection after all updates and compare hashes / tensor values for student, anchor, SBCT, optimizer states, scheduler, counters, buffers, parameter gradients, train/eval modes, and RNG.
3. Force an acceptance and verify that every candidate state change remains.
4. Force an exception after the student step and verify rollback.
5. Confirm that the next case's output is bitwise / numerically identical to a control stream in which the rejected trial never occurred.
6. Measure snapshot, candidate, rollback, and total per-case overhead.
7. Run the five-arm protocol only after these checks pass.

## 8. Known integration risks

- Fabric's optimizer wrapper exposes `state_dict` / `load_state_dict`; its model wrapper delegates them to the wrapped module. The exact runtime behavior still needs the synthetic integration test.
- Multi-device runs require a synchronized accept / reject decision across ranks. Start with a single-device integration test; do not claim DDP safety until all ranks share one decision and restore consistently.
- The upstream loader currently returns GT-derived prompts and mask-derived instance counts. Track B requires the separate image-only loader and prompt provider specified above.
- The original per-case metric block currently uses variables left over from a loop over prediction masks. Refactor it to score each case explicitly before using it in the five-arm runner.
