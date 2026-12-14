# Pinned SAM-TTA runner integration map

**Target upstream:** `JianghaoWu/SAM-TTA`, commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f`.
**Status:** exact integration points audited; this patch map is not yet applied to or executed against the upstream runner.

## 1. Install and import

With both repositories available locally and the pinned SAM-TTA virtual environment active, install this package in editable mode:

\`\`\`bash
pip install -e /path/to/sam-tta-reliability
\`\`\`

Then, in `methods/adaptation_samtta.py`, add imports:

```python
from samtta_reliability import (
    StateStore,
    build_samtta_state_registry,
    run_samtta_trial,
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

The following operations must be inside one `trial` callback:

1. candidate SBCT image transform;
2. student and anchor forward passes;
3. unsupervised loss construction;
4. backward and main optimizer step;
5. SBCT optimizer step;
6. scheduler step and gradient clearing;
7. EMA / anchor update;
8. post-update candidate prediction and unlabeled feature extraction.

The pre-update prediction is computed before this callback and retained separately. The callback returns both predictions plus the unlabeled feature record. The decision callback receives only those features and frozen calibration objects.

`run_samtta_trial(state_registry, trial, decide)` then:
- keeps the candidate state if accepted;
- restores student, anchor, SBCT, both optimizers, scheduler, counters, modes, buffers, gradients, and RNG if rejected or if trial / decision raises.

After the transaction returns, increment `counters.stream_step` regardless of acceptance. It represents consumed cases, not accepted updates; do not increment it inside the trial callback.

## 4. Prediction used for offline scoring

- Accepted: score the candidate prediction.
- Rejected: score the retained pre-update prediction.
- Source-SAM arm: score the frozen source prediction without creating a trial.
- Standard SAM-TTA arm: use the same transaction boundary but a decision callback that always accepts.
- Evidence-only, Benefit-only, and Full: use the corresponding frozen gate configuration.

Only after the decision and any rollback are complete may a separate evaluator read the test mask to compute Dice / HD95 / HA. The mask must never be passed to the trial, feature extractor, decision callback, or logger.

## 5. Mandatory runtime checks before any dataset run

1. Run one synthetic batch through the pinned Fabric 2.4.0 environment.
2. Force a rejection after all updates and compare hashes / tensor values for student, anchor, SBCT, optimizer states, scheduler, counters, buffers, parameter gradients, train/eval modes, and RNG.
3. Force an acceptance and verify that every candidate state change remains.
4. Force an exception after the student step and verify rollback.
5. Confirm that the next case's output is bitwise / numerically identical to a control stream in which the rejected trial never occurred.
6. Measure snapshot, candidate, rollback, and total per-case overhead.
7. Run the five-arm protocol only after these checks pass.

## 6. Known integration risks

- Fabric's optimizer wrapper exposes `state_dict` / `load_state_dict`; its model wrapper delegates them to the wrapped module. The exact runtime behavior still needs the synthetic integration test.
- Multi-device runs require a synchronized accept / reject decision across ranks. Start with a single-device integration test; do not claim DDP safety until all ranks share one decision and restore consistently.
- The upstream loader currently returns GT-derived prompts and mask-derived instance counts. This patch map does not solve Track B prompt generation; that loader must be replaced separately.
- The original per-case metric block currently uses variables left over from a loop over prediction masks. Refactor it to score each case explicitly before using it in the five-arm runner.
