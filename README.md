# SAM-TTA Reliability

Research project on reliability-aware and risk-controlled test-time adaptation (TTA) for SAM-based medical image segmentation.

**Repository status:** research setup / feasibility study. The controller is not yet implemented and no claim of novelty or effectiveness is made.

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

- CVC-ColonDB: 266 official image-mask pairs; three SAM-TTA seeds (0, 1, 2). Archived native 2-D Dice: Source 86.6106; SAM-TTA 89.1237 ± 0.1484. The recovered output shows 57/266 cases (21.4%) worsened by mean Dice across three seeds. The official list has no patient / video IDs, and the oracle-box prompt is GT-derived. See [CVC feasibility audit](docs/CVC_FEASIBILITY_AUDIT.md). The separate 1024-padded metric path must not be mixed with native 2-D metrics.
- Pancreas: one archived 1,000-case CSV-order run reports 742 improved and 258 worsened Dice cases after adaptation. This is motivation, not evidence of the CVC harm rate.

The archived SAM ViT-B checkpoint hash is independently corroborated against multiple copies of the official `sam_vit_b_01ec64.pth` file. A separate code–paper audit identified an SBCT learning-rate discrepancy (pinned code 0.1 versus paper 0.01); see [Code–paper parity audit](docs/CODE_PAPER_PARITY.md).

## CVC feasibility status

CVC-ColonDB is the selected first feasibility candidate, but the group-disjoint Train / Calibration / Test design is blocked until a documented frame-to-video / patient mapping is obtained for the exact 380-image release. The paper-faithful baseline uses GT-derived oracle boxes and is retained as a separate diagnostic track; it is not the prompt-independent primary evaluation. The historical output ZIP has been recovered; per-case harm is quantified. The remaining blockers are patient/video grouping, a prompt-independent evaluation track, and pre-commit feature export. See [CVC feasibility audit](docs/CVC_FEASIBILITY_AUDIT.md) and [CVC grouping audit tool](scripts/audit_cvc_grouping.py).

## Implemented research utilities

- [Per-case CVC export merger](docs/BASELINE_EXPORT.md): combines E0 and seed CSVs while enforcing exact case order and complete metrics.
- [Prediction-fragmentation extractor](docs/FRAGMENTATION_BASELINE.md): computes disagreement ratio, component statistics, trajectory deltas, and optional disagreement-region entropy.
- **Offline HA evaluator:** computes harmful accepted area from source / adapted masks and ground truth. HA is strictly an offline outcome, never an online feature.
- [Per-case analysis CLI](docs/ANALYSIS_SCHEMA.md): computes paired Dice / HD95 effects and case-level harmful / useful / neutral summaries.

The fragmentation extractor is a transparent reference implementation; exact parity with the COQR paper's component conventions is not yet claimed.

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

**M3 — CVC initial feasibility, exploratory stage.** The archived per-case baseline is recovered and analyzed. It shows aggregate improvement alongside 21.4% image-level Dice degradation. The primary experiment remains blocked by GT-derived oracle prompts and missing verified patient/video groups.

See [CVC per-case results](docs/CVC_PER_CASE_RESULTS.md), [Professor requirements](docs/PROFESSOR_REQUIREMENTS.md), [Project roadmap](docs/ROADMAP.md), [experiment protocol](docs/EXPERIMENT_PROTOCOL.md), and [decisions](docs/DECISIONS.md).

## Status language

Use **observed in archived notebook output**, **reproduced**, **verified**, and **hypothesis** precisely. A result is not reproduced merely because it appears in a saved notebook.
