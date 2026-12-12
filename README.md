# SAM-TTA Reliability

Research project on reliability-aware and risk-controlled test-time adaptation (TTA) for SAM-based medical image segmentation.

**Repository status:** research setup / feasibility study. The proposed controller is not yet implemented and no claim of novelty or effectiveness is made.

## Research question

Can an unlabeled, per-case controller reduce harmful SAM-TTA updates while retaining useful updates, compared with standard SAM-TTA and simpler selective-adaptation baselines?

The working hypothesis has two candidate components:

1. **Evidence sufficiency:** decide whether the available unlabeled signals are within a validated operating region.
2. **Calibrated benefit/risk prediction:** estimate the change in segmentation quality relative to the pre-adaptation model and accept an update only when a pre-specified calibrated criterion is met.

Both components are hypotheses to test, not fixed design commitments. The first feasibility experiments may show that one component should be simplified or removed.

## Scope

The initial feasibility study is planned on **CVC-ColonDB**, using the existing SAM-TTA baseline and its official evaluation stream where the protocol can be reproduced. The existing Pancreas MRI, FHPsAOP, and REFUGE experiments are retained as prior project context; they are not automatically valid evaluation protocols for the new controller.

No new dataset or relabeling is planned. Dataset licensing, split integrity, prompt provenance, and permitted use must be checked before experiments are treated as final.

## Non-negotiable evaluation rules

- Do not use test ground-truth masks for features, prompt generation, thresholds, model selection, calibration, or online decisions.
- Generate test prompts independently of ground truth. Any existing ground-truth-derived prompt path must be replaced or explicitly excluded from the strict test.
- Split evaluator-training, calibration, and final-test data at patient / volume / acquisition-group level whenever identifiers allow it.
- Do not tune thresholds or select models using final-test labels.
- Keep the SAM and SAM-TTA baselines, checkpoints, preprocessing, sample order, and metric definitions traceable and frozen.
- Report per-case changes as well as aggregate Dice / HD95; include uncertainty, acceptance coverage, harmful-update prevention, useful-update retention, and runtime.
- Record all deviations from the source paper and all metric-definition differences.

## Repository map

- `docs/`: research question, protocol, literature review, decisions, and reports.
- `notebooks/`: exploratory notebooks and baseline reproductions.
- `src/`: reusable implementation (to be added after protocol and feasibility checks).
- `configs/`: versioned experiment configurations.
- `scripts/`: reproducible command-line entry points.
- `tests/`: unit and protocol tests.
- `results/`: small, reproducible summaries and figures only; do not commit datasets, medical images, model checkpoints, or large raw outputs.

## Initial baseline evidence

The source archive `BASELINE-.rar` was inspected. Its recorded results are summarized in `docs/BASELINE_AUDIT.md`. These are **previous-run notebook outputs**, not fresh runs performed from this repository.

The CVC notebook records 266 official image-mask pairs and three SAM-TTA seeds (0, 1, 2). On its native 2-D headline calculation, Source-only Dice is 86.6106 and SAM-TTA Dice is 89.1276 ± 0.1557. The notebook also reports a separate repository-compatible 1024-padded metric path; these metric definitions must not be mixed.

The Pancreas notebook contains one 1,000-case CSV-order run in which 742 cases improved and 258 worsened by Dice after adaptation. This is a useful indication that aggregate improvement can hide per-case harm, but it is not the CVC feasibility result and must not be generalized across datasets.

## Current milestone

**Milestone 0 — repository and protocol setup.** Establish a reproducible audit of the existing CVC baseline, verify prompt provenance and case independence, then quantify the per-case SAM-TTA effect before implementing a controller.

See [Project roadmap](docs/ROADMAP.md), [baseline audit](docs/BASELINE_AUDIT.md), and [experiment protocol](docs/EXPERIMENT_PROTOCOL.md).

## Reproducibility and data handling

Never commit private data, patient information, dataset files, model weights, or credentials. Store local paths in ignored configuration files or environment variables. Public benchmark use must follow the dataset's own terms and the source repository's license.

## Status language

Use **observed in archived notebook output**, **reproduced**, **verified**, and **hypothesis** precisely. A result is not reproduced merely because it appears in a saved notebook.
