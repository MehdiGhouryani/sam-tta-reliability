# Controller execution specification — trial, decide, commit or rollback

**Status: controller foundation implemented and unit-tested; learned evaluator training, Track B prompt pipeline, and runtime SAM-TTA integration remain open.**

## 1. Confirmed upstream execution semantics

At pinned SAM-TTA commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f`, `methods/adaptation_samtta.py` creates the learnable Bezier transform, its optimizer, and `w_max` before the single pass through the test DataLoader. The student model, anchor model, main optimizer, and scheduler are also created outside the case loop. Each case updates the student, Bezier transform, scheduler, and EMA anchor; therefore state persists across cases.

This is a **stateful stream**, not an independent per-image reset. A rejected case must restore the pre-case state exactly or it will alter every later case.

## 2. Per-case trial protocol

For case (i), let (S_i^{-}) be the complete accepted state before processing the case.

1. Receive the image and a prompt from the frozen prompt source. The inference path must not receive the test mask.
2. Snapshot (S_i^{-}), including every mutable component and RNG state.
3. Produce the pre-update prediction (P_i^{-}) from (S_i^{-}).
4. Run the ordinary SAM-TTA update on the temporary trial state, using only the image, prompt, and SAM-TTA's unsupervised objective.
5. Produce candidate prediction (P_i^{+}) and extract all permitted unlabeled features before deciding.
6. **Evidence Sufficiency:** test whether the feature vector lies inside the support region fixed from the permitted training / support-calibration groups.
7. If Stage 1 passes, **Calibrated Benefit Prediction:** estimate intervals for the incremental change in Dice and HD95. Accept only when the calibrated lower bound on Dice benefit exceeds the frozen minimum and the calibrated upper bound on HD95 change stays within its frozen harm margin.
8. If accepted, keep the trial state as (S_i^{+}). If rejected, restore the exact snapshot (S_i^{-}), including optimizer, scheduler, teacher, Bezier transform, running variables, and RNG state.
9. Log features, bounds, decision, reason, state hashes, and timings. Ground-truth metrics are computed only by a separate offline evaluator.

The trial update is intentionally executed on a temporary state before commitment, as required by the supervisor's proposal. A future preflight-only support check may be added as a compute-saving ablation, but it must not replace the required trial-and-verify protocol.

## 3. Correct counterfactual targets

The action gate must predict the value of **this candidate update relative to the state it would replace**:

`delta_dice_local = Dice(P_i_plus, GT_i) - Dice(P_i_minus, GT_i)`

`delta_hd95_local = HD95(P_i_plus, GT_i) - HD95(P_i_minus, GT_i)`

Positive `delta_dice_local` and negative `delta_hd95_local` are beneficial. These labels are calculated offline for evaluator training / calibration only.

Also report the cumulative stream outcome relative to frozen source SAM:

`delta_dice_source = Dice(P_i_plus, GT_i) - Dice(P_i_source, GT_i)`

`delta_hd95_source = HD95(P_i_plus, GT_i) - HD95(P_i_source, GT_i)`

Do not use the source-relative quantity as the per-update rollback target after earlier updates have already been committed. For the first case, the pre-case state may equal source SAM; later in a stateful stream, it need not.

The archived CVC result (57/266 cases with negative mean source-relative Dice change) is a valid exploratory description of that archived stream. It is not the local counterfactual label for a future transactional controller.

## 4. Feature boundary

Allowed online features include:
- image / embedding distance to a frozen training reference bank;
- SAM predicted-IoU and entropy / uncertainty summaries;
- source-versus-candidate disagreement ratio and connected-component geometry;
- candidate trajectory and prompt-perturbation stability;
- adaptation losses, gradient norm, and update magnitude, if captured before the decision.

Forbidden online inputs include:
- test masks or any test-label-derived bounding boxes / points;
- offline Dice, HD95, HA, or any metric computed against test masks;
- thresholds or feature selection chosen after inspecting final-test labels.

The same prompt source and prompt instance must be supplied to all five arms. Oracle boxes are a separate Track A reproduction only.

## 5. Five required arms

| Arm | Trial update | Evidence gate | Benefit gate | State action |
|---|---|---|---|---|
| 1. Source SAM | No | — | — | Keep frozen source |
| 2. Standard SAM-TTA | Yes | Off | Off | Always commit |
| 3. Evidence only | Yes | On | Off | Commit if evidence passes |
| 4. Benefit only | Yes | Off | On | Commit if benefit is certified |
| 5. Full method | Yes | On | On | Commit only if both pass |

Each arm starts from the same checkpoint and seed, receives the same prompt and stream order, and is run independently. Report the standard SAM-TTA trajectory separately from each controller trajectory because accepted / rejected updates cause later states to diverge.

## 6. Calibration protocol

Keep the following roles disjoint at the patient / volume / video-sequence level:

- **Train:** fit the benefit predictor, feature scaling, and any reference bank.
- **Support calibration:** fix Evidence Sufficiency limits.
- **Benefit calibration:** with the support rule already frozen, calibrate prediction residuals / intervals on eligible calibration groups.
- **Final test:** one untouched evaluation, with labels unavailable to the inference and decision code.

Do not tune the support threshold and benefit interval on the same cases without a pre-specified joint calibration argument. If calibration is conditional on passing Stage 1, freeze Stage 1 first and calibrate Stage 2 on separate groups drawn from the accepted population. Group-level exchangeability and the number of independent groups must be reported. With very few groups, do not claim precise nominal risk control.

## 7. Exact state that must be transactional

At minimum, the snapshot registry for the pinned upstream code must include:

- student SAM / LoRA and prompt-encoder parameters and buffers;
- EMA anchor / teacher parameters and buffers;
- learnable Bezier transform parameters;
- main optimizer state and learning rate;
- Bezier optimizer state;
- scheduler state;
- `w_max` and every mutable adaptation counter / running statistic;
- Python, NumPy, PyTorch CPU, and CUDA RNG states when used.

The `samtta_reliability.transaction` module provides `capture_state` / `restore_state`, a `StateStore` wrapper for scalar state such as `w_max`, and `run_trial` to execute a candidate update, commit it on acceptance, and restore on rejection or exception. The new single-case `runner.py` adapter uses these primitives for the pinned update sequence. The upstream `train_sam` loop has not yet been replaced, so live Fabric integration remains unverified. Every mutable scalar / counter must be included in the snapshot registry; it must never be left outside.

## 8. SAM-TTA state registry adapter

The repository now provides `src/samtta_reliability/samtta_adapter.py` to require an explicit registry of the mutable upstream components:

| Registry key | Pinned upstream object |
|---|---|
| `student` | `model` |
| `anchor` | `anchor_model` |
| `sbct` | `transform_auto` |
| `optimizer` | Fabric-wrapped main optimizer |
| `sbct_optimizer` | `optimizer_auto` |
| `scheduler` | main scheduler |
| `counters` | `StateStore(w_max=0.0, stream_step=0)` |

The adapter rejects missing components, duplicate object aliases, and incomplete registries. Use `run_samtta_trial(...)` around the complete update / teacher-update / candidate-inference callback. The decision callback must receive only unlabeled features and return an object with a boolean `accepted` field.

The pinned upstream requirements specify Lightning Fabric 2.4.0. Its `_FabricOptimizer` exposes `state_dict()` and `load_state_dict()`, while `_FabricModule` delegates those calls to its wrapped model. Source checked: [Fabric 2.4.0 wrappers.py](https://github.com/Lightning-AI/pytorch-lightning/blob/2.4.0/src/lightning/fabric/wrappers.py). This confirms the wrapper interfaces, but does not replace a runtime integration test with the exact SAM-TTA environment.

For the upstream `w_max`, use `update_w_max(counters, w)` inside the trial callback and divide the detached IoU weight by its returned denominator. The upstream currently stores a scalar tensor in the local `w_max`; the adapter normalizes this to a Python float so it is explicitly snapshotted. It also applies an epsilon denominator when all observed weights are zero, avoiding a possible (0/0). Keep `stream_step` as the processed-case counter and increment it **after** the trial decision, so a rejected update does not rewind the data stream.

The transaction layer now snapshots:
- every registered component's `state_dict`, preserving PyTorch-style state-dict metadata;
- every submodule's individual train / eval mode (not just the root module);
- named module buffers, including non-persistent buffers;
- parameter `requires_grad` flags and existing gradients;
- Python, NumPy, PyTorch CPU, and CUDA RNG state where available.

It validates component and module topology before restoring. This is a stronger generic foundation, but it is **not yet a verified integration with the actual Fabric-wrapped SAM-TTA objects**. The next integration test must run against the pinned upstream environment and compare exact hashes / values before and after a deliberately rejected update.

The trial callback must retain both pre-update and candidate predictions. If accepted, deploy the candidate prediction; if rejected, deploy the pre-update prediction after restoring the state. Never compute either the decision or candidate features from the test mask.

## 9. Test-time data-loader separation

The pinned upstream test loader constructs boxes from the GT mask in `datasets/ISIC_test.py` and `datasets/NII_test.py`. `get_prompts()` uses those boxes for box prompts and the GT masks for point prompts. The SAM-TTA loop also reads `gt_masks_test` to derive `num_insts`. Therefore the upstream test loader is not a valid Track B inference interface.

For Track B, build a separate inference dataset / loader that yields only:
- image;
- independently generated / supplied prompt with recorded provenance;
- stable case ID and verified sequence / patient / volume group ID.

The new `samtta_reliability.inference` contract validates this shape and rejects GT / label fields recursively, GT-derived prompts, missing prompt provenance, and missing group IDs. It is a guard at the Python record boundary, not a replacement for auditing the underlying loader.

Keep GT masks in a separate offline evaluator that cannot be imported or called by the controller. For CVC's single-polyp task, the target count must be fixed by the task protocol, not inferred from the test mask. For multi-instance tasks, the prompt proposer must determine candidate instances without reading GT.

## 10. Current implementation boundary

Implemented and unit-tested:
- deterministic Evidence Sufficiency and calibrated-benefit decision interfaces;
- group-level split-conformal interval utility (not fitted on project data);
- named-component transactional snapshot / rollback, including submodule modes, non-persistent buffers, parameter gradients / requires-grad flags, state-dict metadata, and RNG state;
- SAM-TTA-specific registry adapter for student, anchor, SBCT, both optimizers, scheduler, and scalar counters;
- transactional prediction selection: retain pre-update and candidate predictions, expose only validated scalar unlabeled features to the decision callback, and deploy the correct prediction after commit / rollback;
- per-case SAM-TTA wrapper that advances `stream_step` exactly once after commit / rollback, but not after an exception;
- Track B manifest image-size metadata and exact original-pixel to SAM resized / padded prompt coordinate conversion;
- image-only RGB dataset adapter that verifies actual dimensions and emits SAM-compatible box / point prompts without a mask reader;
- single-case adapter that runs the pinned unsupervised loss, optimizer, scheduler, EMA, post-update inference, and prediction feature sequence inside the transaction;
- mask-blind inference record contract and prompt-provenance checks;
- prediction-only scalar feature builder for disagreement geometry, fragmentation, entropy, and predicted-IoU deltas.

Not implemented / not verified:
- benefit-predictor training and project-data calibration;
- wiring the single-case adapter into the upstream `train_sam` stream loop and validating live feature distributions;
- Track B prompt proposer and real inference DataLoader;
- wiring the adapter into the pinned Fabric runner and verifying rollback against real SAM-TTA objects;
- complete five-arm experiment.

The implemented code is a tested controller foundation, not evidence that the proposed method improves segmentation or controls risk.
