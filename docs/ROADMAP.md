# Project control & roadmap

> **Single source of truth for execution.** Update this file after each meaningful action. Keep the log to one line per action; keep technical detail in the linked specialist documents.

## Objective

Prove whether a leakage-safe controller can prevent harmful **incremental SAM-TTA updates** while retaining useful updates, with measurable calibration and acceptable overhead.

## Current snapshot

- **Branch:** `main`
- **CI:** 129-test suite across Python 3.10–3.12; [live GitHub Actions status](https://github.com/MehdiGhouryani/sam-tta-reliability/actions/workflows/tests.yml).
- **Research state:** CVC exploratory analysis complete; controller foundations implemented; real runtime integration and experimental effectiveness are not yet verified.
- **Current work mode:** repository audit and maintenance only; research implementation is paused.

## Current operating rule

- Do not start a smoke run, upstream integration, dataset run, model training, or new research experiment during this repository-review pass.
- Resume research execution only after the repository audit is closed and the user explicitly asks to continue.
- This file remains the only source of truth for execution order; specialist documents may contain technical follow-ups but do not set priority.

## Fixed research constraints

1. The controller and online inference path must never read test masks or GT-derived prompts.
2. Keep paper-faithful oracle-box reproduction (**Track A**) separate from prompt-independent inference (**Track B**).
3. All five arms must use the same cases, prompt source, preprocessing, initialization, and stream order.
4. Split Train / Calibration / Test by independent patient, volume, or acquisition groups. Keep support-gate and benefit calibration groups separate where required by the sequential calibration design.
5. Required arms: **SAM**, **SAM-TTA**, **Evidence-only**, **Benefit-only**, **Full method**.
6. Gate 1 is optional: remove it if it adds no measurable value over Gate 2 and direct baselines.
7. No claim of validated risk control or novelty without held-out experimental evidence.

Source of requirements: [Professor requirements](PROFESSOR_REQUIREMENTS.md) · [Experiment protocol](EXPERIMENT_PROTOCOL.md) · [Research decisions](DECISIONS.md).

## Verified work

- [x] Recovered and validated the archived CVC source + three-seed per-case exports (266 aligned cases).
- [x] Measured 57/266 cases with negative mean Dice change; 49/266 worsened in all three seeds.
- [x] Mapped all 266 cases to 15 documented video sequences; patient identity is not independently verified.
- [x] Confirmed archived CVC prompts are GT-derived oracle boxes; separated Track A from Track B.
- [x] Implemented controller, transaction / rollback primitives, SAM-TTA state registry, mask-blind input contract, Track B manifest / image adapter, prediction-only features, and single-case runner.
- [x] Added CVC analysis artifacts, audit tools, experiment specifications, and related-work review.
- [x] CI matrix passed all 129 tests on Python 3.10, 3.11, and 3.12.

## Open blockers

- [ ] Real pinned-runtime smoke test has not been run against the upstream SAM-TTA model, checkpoint, and Lightning Fabric 2.4.0.
- [ ] The upstream `train_sam` stream loop is not yet replaced by the single-case adapter / Track B loader.
- [ ] A prompt-independent Track B prompt source and real inference manifest are not frozen.
- [ ] REFUGE T-mask access and subject / paired-eye grouping remain unverified; CVC cannot be an untouched final test.
- [ ] CVC same-image / different-mask pairs 108/139 and 276/289 need review.
- [ ] Benefit predictor, project-data calibration, and the five-arm experiment have not been run.
- [ ] Source-only metric parity and the SBCT learning-rate sensitivity remain open.
- [ ] Original baseline notebooks and a reproducibility manifest are not yet committed.

## Research execution plan — paused; do not start during repository review

### Gate 1. Validate the real single-case transaction — not started

- Freeze one Track B case with an independently supplied / generated prompt (never from its mask).
- Run `scripts/run_track_b_smoke.py` in the pinned upstream environment (SAM-TTA commit `f69bcdb`, Fabric 2.4.0).
- Force **reject** and verify exact restoration of model, anchor, SBCT, optimizers, scheduler, buffers, gradients, modes, and RNG; force **accept** and verify the commit path.
- Save the manifest, environment, command, hashes, and outputs. Do not score with GT inside the runner.

### 2. Integrate the full stream

- Replace the upstream `train_sam` per-case path with the image-only Track B loader and single-case adapter.
- Remove GT-dependent prompt / instance-count paths from inference.
- Verify mask-blind execution and export paired pre-update / candidate predictions plus unlabeled features.

### 3. Freeze data and prompts

- Keep CVC as development / pilot evidence only.
- Verify authorized labels and grouping for REFUGE T; if unavailable, assess only the other already-available datasets.
- Freeze one prompt source shared by all arms and a group-disjoint Train / Calibration / Test protocol before final-test labels are inspected.

### 4. Train and calibrate

- Build targets from the incremental change relative to the **current pre-update state** (`delta_dice_local`, secondary `delta_hd95_local`).
- Train the benefit predictor on Train groups.
- Freeze Evidence Sufficiency on its designated support-calibration groups; calibrate benefit bounds on separate eligible groups.
- Confirm that the number of independent calibration groups supports the intended risk claim.

### 5. Run the required feasibility study

- Run all five arms under identical conditions.
- Compare harmful updates prevented, useful updates retained, acceptance / coverage, net Dice / HD95 change, calibration, and compute.
- Include direct selective-TTA / prediction-fragmentation baselines where a fair protocol is feasible.
- Remove Gate 1 if it has no measurable incremental value.

### 6. Report and decide

- Produce per-case tables, group-aware uncertainty, risk–coverage plots, runtime, and a concise Go / No-Go report for the supervisor.
- Only after a positive feasibility result proceed to additional datasets and paper-ready work.

## Scope guardrails

- No new datasets or relabeling; use only the four datasets already identified in the project.
- No architecture expansion or extra features unless required by a stated experiment.
- Never use CVC's explored cohort as an untouched final test.
- Never mark a task DONE without a committed artifact and validation evidence.
- Prefer small, focused commits; preserve original baseline artifacts.

## Compact action log

- **2026-12-16 — Repo:** centralized project control and entry-point documentation; 129 tests passed.
- **2026-12-16 — Audit:** added documentation index and contribution rules, corrected CVC grouping metadata, verified relative links, and passed 129 tests on Python 3.10–3.12; research remains paused.
- **2026-12-15 — Runner:** added the single-case adapter and Track B image path; real Fabric / checkpoint execution remains unverified.
- **2026-12-15 — CVC:** validated 266 archived cases, quantified per-case harm, and mapped 15 video sequences.
- **2026-12-15 — Research:** documented direct prior-art overlap; the novelty claim remains provisional.
