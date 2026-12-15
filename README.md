# SAM-TTA Reliability

Research project on reliability-aware and risk-controlled test-time adaptation (TTA) for SAM-based medical image segmentation.

**Repository status:** research setup / feasibility study. A tested transactional controller foundation exists; live runner integration, predictor training, and experimental effectiveness remain unverified.

## Research question

Can a controller for a **stateful online SAM-TTA stream** estimate the per-case change in segmentation quality and selectively commit or rollback an adaptation update, with calibrated risk–coverage behaviour?

The target outcomes under study are paired per-case `delta_dice` and `delta_hd95`. This is a hypothesis to test, not an established capability.

## Important protocol distinction

The archived CVC-ColonDB benchmark uses **oracle bounding boxes derived from the test ground-truth masks**. This is explicitly stated in the SAM-TTA paper and confirmed in its official code. The adaptation losses are unsupervised with respect to the target mask, but the prompt is not label-independent.

We therefore keep two tracks separate:

1. **Paper-faithful oracle-box reproduction:** reproduce the published benchmark and study adaptation reliability conditional on an oracle target-location prompt.
2. **Prompt-independent evaluation:** use a separately specified image-only or user-supplied prompt protocol that does not derive prompts from test masks. This is a different experiment and requires all methods to share the same prompt source.

See [Prompt provenance audit](docs/PROMPT_PROVENANCE_AUDIT.md).

## Research novelty status

Recent work, especially [Should This Case Be Adapted?](https://arxiv.org/abs/2609.20700), already studies per-case TTA routing, rollback, and label-free decision-time signals. A generic per-case accept/reject gate is therefore not a sufficient novelty claim.

The current candidate distinction is **quality-change prediction and transactional rollback in a stateful online SAM-TTA stream**, evaluated against prediction-fragmentation routing and other selective-TTA baselines. This is still unproven. See [Related-work gap analysis](docs/RELATED_WORK_GAP_ANALYSIS.md).

## Existing baseline evidence

The supplied `BASELINE-.rar` archive was inspected. Its recorded outputs are summarized in [Baseline audit](docs/BASELINE_AUDIT.md); these are **archived notebook outputs**, not fresh runs from this repository.

- CVC-ColonDB: 266 official image-mask pairs; three SAM-TTA seeds (0, 1, 2). Archived native 2-D Dice: Source 86.6106; SAM-TTA 89.1237 ± 0.1484. The recovered output shows 57/266 cases (21.4%) worsened by mean Dice across three seeds. The upstream CSV has no group column, but the published CVC README maps all 266 numeric frame IDs to 15 video sequences; sequence IDs are now attached to the per-case CSV. Patient IDs are not independently verified. The oracle-box prompt is GT-derived. See [CVC feasibility audit](docs/CVC_FEASIBILITY_AUDIT.md) and [sequence-group audit](docs/CVC_SEQUENCE_GROUP_AUDIT.md). The separate 1024-padded metric path must not be mixed with native 2-D metrics.
- Pancreas: one archived 1,000-case CSV-order run reports 742 improved and 258 worsened Dice cases after adaptation. This is motivation, not evidence of the CVC harm rate.

The archived SAM ViT-B checkpoint hash is independently corroborated against multiple copies of the official `sam_vit_b_01ec64.pth` file. A separate code–paper audit identified an SBCT learning-rate discrepancy (pinned code 0.1 versus paper 0.01); see [Code–paper parity audit](docs/CODE_PAPER_PARITY.md).

## CVC feasibility status

CVC-ColonDB sequence grouping is now mapped from the published 380-frame README to 15 video sequences. The current 266-case cohort has already been used for exploratory per-case and loss-signal analysis across all 15 groups, so it is development evidence, not an untouched confirmatory test. The paper-faithful baseline uses GT-derived oracle boxes and remains a separate Track A diagnostic; a prompt-independent Track B is still required. REFUGE T is only a conditional confirmatory candidate: the official challenge page does not establish public T-mask access, and third-party listings of Test-GT archives need provenance verification. The prior EviATTA notebook did not load T, but its labels must be verified before any scored confirmatory claim. See [CVC feasibility audit](docs/CVC_FEASIBILITY_AUDIT.md), [sequence-group audit](docs/CVC_SEQUENCE_GROUP_AUDIT.md), and [grouping tool](scripts/audit_cvc_grouping.py).

## Implemented research utilities

- [Per-case CVC export merger](docs/BASELINE_EXPORT.md): combines E0 and seed CSVs while enforcing exact case order and complete metrics.
- [Controller execution specification](docs/CONTROLLER_EXECUTION_SPEC.md): defines temporary trial updates, incremental benefit targets, two-stage decisions, and exact rollback requirements.
- [Pinned SAM-TTA runner integration map](docs/SAMTTA_RUNNER_INTEGRATION.md): records the exact upstream insertion points and mandatory synthetic rollback checks.
- [Group-level calibration design](docs/CALIBRATION_DESIGN.md): implements finite-sample group-conformal bounds and documents why the small CVC sequence count cannot support a finite 90% interval with only three calibration groups.
- **Mask-blind inference contract:** `src/samtta_reliability/inference.py` rejects GT / label fields, GT-derived prompts, and missing group / prompt provenance; scalar feature vectors are checked for GT / target / oracle aliases. `load_unlabeled_manifest()` validates the strict image-only Track B JSONL schema, including safe relative image paths, image dimensions, and original-pixel prompt coordinates; `transform_prompt_to_sam_canvas()` maps prompts to the pinned SAM resize-and-pad canvas. `TrackBManifestDataset` loads only RGB images, verifies their dimensions, and emits SAM-ready box / point prompts. The CLI can verify image existence and dimensions.
- **Transactional prediction controller:** `src/samtta_reliability/controller.py` keeps pre-update and candidate predictions inside the trial, gives the decision callback only validated unlabeled features, and deploys the correct prediction after commit / rollback.
- **Prediction-only feature builder:** `src/samtta_reliability/features.py` derives disagreement, fragmentation, entropy, and predicted-IoU deltas from prediction pairs without accepting Ground Truth.
- **SAM-TTA transaction adapter:** `src/samtta_reliability/samtta_adapter.py` enforces a complete registry for student, anchor, SBCT, both optimizers, scheduler, and mutable counters; it also normalizes the upstream running `w_max` tensor and guards its zero denominator.
- **Single-case runner adapter:** `src/samtta_reliability/runner.py` executes the pinned unsupervised loss / optimizer / EMA sequence inside the transaction and returns the selected mask plus matched evaluation-mode pre-update / candidate predictions and validated unlabeled features for separate offline scoring. `scripts/run_track_b_smoke.py` runs a one-case accept / reject check against the real upstream model and verifies rollback state hashes; it protects previous outputs unless `--overwrite` is explicit. The upstream `train_sam` loop is not yet replaced.
- **Installable package:** `pip install -e .` exposes the controller foundations to the separate pinned SAM-TTA environment.
- [Prediction-fragmentation extractor](docs/FRAGMENTATION_BASELINE.md): computes disagreement ratio, component statistics, trajectory deltas, and optional disagreement-region entropy.
- **Offline HA evaluator:** computes harmful accepted area from source / adapted masks and ground truth. HA is strictly an offline outcome, never an online feature.
- [Per-case analysis CLI](docs/ANALYSIS_SCHEMA.md): computes paired Dice / HD95 effects and case-level harmful / useful / neutral summaries.

The fragmentation extractor is a transparent reference implementation; exact parity with the COQR paper's component conventions is not yet claimed. The two-gate decision policy, expanded transaction snapshot / restore, SAM-TTA state registry adapter, single-case runner, transactional prediction selector, prediction-only feature builder, and group-conformal calibrator are implemented and unit-tested. These components are connected in the single-case adapter but the upstream `train_sam` stream loop has not yet been replaced; live Fabric rollback, predictor training, and experimental effectiveness remain unverified.

## Repository map

- `docs/`: research question, protocol, literature review, decisions, and reports.
- `notebooks/`: original baselines and new experiment notebooks.
- `src/`: reusable implementation.
- `configs/`: versioned experiment configurations.
- `scripts/`: reproducible command-line entry points.
- `tests/`: unit and protocol tests.
- `results/`: small, reproducible summaries and figures only.

## Non-negotiable evaluation rules

- No test mask may enter controller features, calibration, thresholds, model selection, or online decisions.
- Mark oracle-prompt and prompt-independent results separately; never call the oracle-box track fully annotation-free.
- Split evaluator-training, calibration, and final-test groups by patient / volume / acquisition group wherever identifiers permit.
- Keep baselines, checkpoints, preprocessing, stream order, and metric definitions traceable and frozen.
- Report per-case effects, risk–coverage, calibration, accepted harmful updates, retained useful updates, and runtime—not only aggregate Dice.
- Preserve original baseline artifacts and never commit datasets, patient images, model weights, or credentials.

## Current milestone

**M3 — CVC exploratory feasibility complete.** The archived baseline shows aggregate improvement alongside 21.4% image-level Dice degradation. All 266 cases map to 15 video sequences. The primary confirmatory experiment remains blocked by GT-derived oracle prompts, reuse of the full CVC cohort for exploration, and the need to audit an untouched dataset.

See [controller execution specification](docs/CONTROLLER_EXECUTION_SPEC.md), [dataset readiness matrix](docs/DATASET_READINESS_MATRIX.md), [REFUGE prior-run audit](docs/REFUGE_PRIOR_RUN_AUDIT.md), [proposed method v1](docs/PROPOSED_METHOD_V1.md), [related-work gap analysis](docs/RELATED_WORK_GAP_ANALYSIS.md), [CVC per-case results](docs/CVC_PER_CASE_RESULTS.md), [CVC sequence-group audit](docs/CVC_SEQUENCE_GROUP_AUDIT.md), [sequence-level outcomes](results/cvc_sequence_group_summary.csv), [Professor requirements](docs/PROFESSOR_REQUIREMENTS.md), [Project roadmap](docs/ROADMAP.md), [experiment protocol](docs/EXPERIMENT_PROTOCOL.md), and [decisions](docs/DECISIONS.md).

## Status language

Use **observed in archived notebook output**, **reproduced**, **verified**, and **hypothesis** precisely. A result is not reproduced merely because it appears in a saved notebook.
