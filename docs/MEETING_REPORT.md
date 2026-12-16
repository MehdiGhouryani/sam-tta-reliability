# Supervisor meeting brief — 15 December 2026

> Historical meeting snapshot from 15 December 2026. The latest supervisor request and current deliverables are tracked in [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md); live execution order is in [the project roadmap](ROADMAP.md).

## Objective

Test whether a controller can reject harmful SAM-TTA updates without discarding too many useful updates. The required method remains:

1. Evidence Sufficiency.
2. Calibrated Benefit Prediction.

The five required arms are Source SAM, standard SAM-TTA, Evidence-only, Benefit-only, and Full method. The two-stage combination is a hypothesis, not an established novelty claim.

## What the archived CVC run shows

The recovered Kaggle output contains four aligned 266-case CSVs (source SAM and SAM-TTA seeds 0/1/2).

| Result | Archived CVC outcome |
|---|---:|
| Source Dice | 86.61 |
| SAM-TTA Dice, mean ± SD | 89.12 ± 0.15 |
| Mean Dice gain | +2.51 points |
| Cases with negative mean Dice change | 57 / 266 (21.4%) |
| Cases worse in all three seeds | 49 / 266 (18.4%) |

All 266 cases map to 15 documented video sequences. A sequence-cluster bootstrap gives a 95% interval of 14.7%–32.3% for the harmful-case rate. Harm is highly heterogeneous: sequence 13 has 12/14 harmful cases; sequence 15 has 1/17.

**Interpretation:** the archived run confirms that aggregate improvement coexists with per-case degradation under the paper's oracle-box protocol. This does not prove that a controller can predict or prevent harm.

## Critical limitations

- The archived CVC prompts are boxes derived from test GT masks. This is Track A reproduction, not prompt-independent inference.
- The original SAM-TTA loader also reads test masks to build prompts and derive instance counts. Track B requires a new mask-blind inference loader.
- All 15 CVC sequences have already been used in exploratory analysis. CVC is development evidence, not an untouched final test.
- With only 15 independent CVC sequences, a 9/3/3 group split leaves three benefit-calibration groups; group-conformal 90% intervals are then infinite. CVC cannot support a strong finite-sample risk-control claim with that split.
- REFUGE's prior EviATTA notebook used 400 training and 400 validation cases, not T. The official challenge page documents GT for training; authorized GT access for the 400-case T subset remains unverified.

## Implementation progress

- Two-gate decision policy interface implemented.
- Generic transactional snapshot / restore now preserves state-dict metadata, submodule train/eval modes, non-persistent buffers, parameter gradients / requires-grad flags, and Python / NumPy / PyTorch RNG state.
- SAM-TTA registry adapter implemented for student, anchor, SBCT, both optimizers, scheduler, and mutable counters; it normalizes the upstream tensor-valued `w_max` into a rollback-safe scalar and protects the zero-weight denominator.
- Package is editable-installable; exact upstream insertion points and synthetic rollback requirements are documented in `SAMTTA_RUNNER_INTEGRATION.md`.
- Group-level split-conformal calibration utility implemented; it explicitly fails closed when independent calibration groups are insufficient.
- Mask-blind inference input contract rejects nested GT / label / mask paths, oracle prompt provenance, and missing group / prompt provenance.
- Transactional prediction controller added: the trial retains both pre-update and candidate predictions, decision callbacks receive only validated scalar unlabeled features, and rejection deploys the pre-update prediction.
- Strict image-only Track B JSONL manifest loader and validation CLI added; it checks prompt geometry / provenance, unique case IDs, group IDs, forbidden GT fields, and optional image-path existence.
- Prediction-only feature builder added for pre-update / candidate disagreement, fragmentation, optional disagreement entropy, trajectory deltas, and predicted-IoU changes. Binary mask inputs are now validated explicitly.
- Track B now has strict image-size metadata, safe relative paths, original-pixel prompt coordinates, exact resize / pad conversion, and an image-only RGB dataset adapter that verifies actual image dimensions.
- A single-case runner adapter now implements the pinned SAM-TTA loss, both optimizer steps, scheduler, EMA, post-update inference, and transactional prediction selection. It moves images to the Fabric device and rejects non-finite predictions / losses. Its outcome retains pre-update / candidate masks and the validated feature vector for separate offline scoring.
- A one-device Track B smoke script was added; it can force accept / reject and compare complete state / RNG hashes after rollback. It now refuses to overwrite prior artifacts unless `--overwrite` is explicit. The script has not yet been run against the user's local checkpoint and dataset.
- The runner now validates image dtype / dimensions / finite pixels, box / point prompt shapes and labels, and callback contracts before adapting. Pre-update and candidate masks are both generated in evaluation mode; the adaptation-loss forward remains in the upstream training mode. The smoke script infers one prompt kind per manifest and rejects mixed-kind streams.
- **129 automated tests pass** on GitHub Actions (Python 3.11).
- The single-case adapter and Track B loader are implemented, but **the upstream `train_sam` loop has not yet been switched over**; real Fabric / model rollback remains unverified until the smoke script is run in the pinned environment.
- No benefit predictor has been trained; no five-arm experiment has been run.

## Research-positioning

Direct overlap exists with:
- COQR / prediction-fragmentation case routing;
- AETTA and TEGDA label-free segmentation quality estimation;
- MORPHEUS post-adaptation accuracy prediction / TTA method selection;
- TTA action-identifiability work;
- RALC calibrated local adoption of segmentation updates;
- SicTTA (MedIA 2026) single-image continual medical TTA;
- CertainTTA and uncertainty-guided longitudinal stopping (Medical Physics 2026);
- parameter-frozen multi-view inference as a strong non-adaptive reference.

A generic evidence gate plus calibrated benefit prediction is not a sufficient novelty claim. The testable distinction is incremental per-case benefit prediction for a stateful SAM-TTA update, calibrated commit / rollback, and exact restoration of the full SAM-TTA state. This must be compared against the direct baselines.

## Decisions / next actions

1. Verify a labelled, authorized, untouched evaluation set among the four existing datasets; do not assume REFUGE T masks are available.
2. Freeze a prompt-independent source shared by all five arms (train-only prompt proposer or documented user-supplied prompt).
3. Wire the implemented Track B loader and paired pre-commit feature / prediction export into the upstream `train_sam` loop.
4. Replace the pinned `train_sam` per-case loop with the Track B dataset and single-case adapter; verify exact rollback against real Fabric modules / optimizers / scheduler, including non-persistent buffers and parameter gradients.
5. Train the benefit predictor on training groups; freeze Stage 1 on support-calibration groups; calibrate Stage 2 on separate eligible groups.
6. Run the five required arms and report harm prevented, useful updates retained, coverage, Dice / HD95, calibration, and compute.
7. Remove Evidence Sufficiency if it adds no measurable value over Benefit-only and direct routing baselines.

## Key repository documents

- [Professor requirements](PROFESSOR_REQUIREMENTS.md)
- [CVC per-case results](CVC_PER_CASE_RESULTS.md)
- [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md)
- [Calibration design](CALIBRATION_DESIGN.md)
- [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md)
- [Roadmap](ROADMAP.md)
