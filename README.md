# SAM-TTA Reliability

Research prototype investigating reliability-aware, risk-controlled test-time adaptation for SAM-based medical image segmentation.

**Current milestone:** [Supervisor meeting preparation](docs/SUPERVISOR_MEETING_PLAN.md). Prepare the related-work report, research gap, proposed solution, and code demonstration for the supervisor meeting; the five-arm feasibility study remains a later gate.

## Start here

| Document | Purpose |
|---|---|
| [Project roadmap](docs/ROADMAP.md) | Current status and the single active work queue |
| [Research log](docs/RESEARCH_LOG.md) | One compact record of verified findings, actions, decisions, and open checks |
| [Supervisor meeting preparation](docs/SUPERVISOR_MEETING_PLAN.md) | Exact immediate deliverables and scope boundaries |
| [Related-work matrix](docs/RELATED_WORK_MATRIX.md) | Prior-art comparison and open verification tasks |
| [Kaggle GPU demo](notebooks/SAMTTA_MEETING_DEMO.ipynb) | Single-case forced accept/reject notebook; Kaggle setup verified, model run pending |
| [Meeting demo runbook](docs/MEETING_DEMO_RUNBOOK.md) | Existing prototype, prerequisites, commands, and limitations |
| [Supervisor report template](docs/MEETING_REPORT_TEMPLATE.md) | Structure for the meeting report |
| [Documentation index](docs/README.md) | Document ownership, reading order, and research evidence map |
| [Contribution rules](CONTRIBUTING.md) | Repository workflow, validation, and data-safety rules |
| [Professor requirements](docs/PROFESSOR_REQUIREMENTS.md) | Fixed research scope and mandatory five-arm study |
| [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) | Leakage-safe data roles, prompts, arms, and metrics |
| [Research decisions](docs/DECISIONS.md) | Accepted decisions and unresolved questions |
| [Project overview](docs/PROJECT_OVERVIEW.md) | Research question and candidate method |
| [Related-work gap analysis](docs/RELATED_WORK_GAP_ANALYSIS.md) | Prior art and provisional research gap |
| [Supervisor meeting brief](docs/MEETING_REPORT.md) | Current supervisor report (draft; real demo pending) |

## Research question

Can a controller predict the **incremental per-case effect** of a stateful SAM-TTA update and safely commit or roll it back, using only test-time information?

The candidate method has two independently testable components:

1. **Evidence Sufficiency:** reject cases outside a validated evidence region.
2. **Calibrated Benefit Prediction:** accept an update only when its predicted incremental benefit is sufficiently reliable.

The value of the first gate and the novelty of the combined method remain hypotheses.

## Existing CVC evidence — exploratory only

Recovered outputs from the archived Kaggle run (not a fresh execution):

| Measure | Result |
|---|---:|
| Cases | 266 |
| Source SAM Dice | 86.61 |
| SAM-TTA Dice, mean across 3 seeds | 89.12 |
| Mean gain | +2.51 points |
| Cases with negative mean Dice change | 57 (21.4%) |
| Cases worse in all 3 seeds | 49 (18.4%) |
| Documented video-sequence groups | 15 |

**Critical caveats:** the archived run uses Ground-Truth-derived oracle boxes (Track A); all 15 CVC sequences were used in exploratory analysis. CVC is development evidence, not an untouched confirmatory test. See [CVC results](docs/CVC_PER_CASE_RESULTS.md), [prompt audit](docs/PROMPT_PROVENANCE_AUDIT.md), and [sequence audit](docs/CVC_SEQUENCE_GROUP_AUDIT.md).

## Implementation boundary

Implemented and unit-tested foundations include transactional state capture / rollback, the two-gate decision interface, mask-blind manifest validation, Track B image loading and prompt-coordinate conversion, prediction-only features, and a single-case SAM-TTA adapter.

**Kaggle status:** CVC image download, Python 3.12.12, GPU detection and dependency installation passed in run 3. Runtime import failed on inherited Matplotlib backend; fixed in `b2b2ac9`, awaiting rerun.

**Not yet verified:** execution against the real pinned Fabric / checkpoint / dataset, replacement of the upstream `train_sam` stream loop, a trained benefit predictor, project-data calibration, and the five-arm experiment. Passing unit tests is not evidence of research effectiveness.

The current suite has 133 unit tests, with 133 passing locally on Python 3.12. CI runs across Python 3.10, 3.11, and 3.12. Check [GitHub Actions](https://github.com/MehdiGhouryani/sam-tta-reliability/actions/workflows/tests.yml) for the live status.

## Non-negotiable rules

- No test Ground Truth in prompts, online features, calibration decisions, thresholds, or model selection.
- Keep oracle-prompt reproduction (Track A) separate from prompt-independent evaluation (Track B).
- All five required arms must share cases, prompts, preprocessing, initialization, and stream order.
- Split by independent patient / volume / acquisition / video-sequence groups.
- CVC remains exploratory; verify authorized labels and grouping before choosing a confirmatory set.
- Report per-case harm, useful updates retained, coverage, calibration, Dice / HD95, and compute—not aggregate Dice alone.
- Do not claim validated risk control or novelty before the controlled experiment.

## Repository layout

- `docs/` — research specifications, audits, decisions, and reports
- `src/samtta_reliability/` — reusable controller and inference code
- `configs/` — experiment configurations
- `scripts/` — audit and execution tools
- `tests/` — automated tests
- `results/` — compact derived results only
- `notebooks/` — one meeting demo notebook and pristine baseline inventory

## Run unit tests

```bash
python -m pip install -e . --no-deps
PYTHONPATH=src python -m unittest discover -s tests -v
```

Datasets, patient images, checkpoints, raw run archives, and credentials must remain outside Git.


**Run 7 / r8 (2026-12-16):** CVC, Python 3.12, CUDA imports, checkpoint SHA-256 and manifest passed. Reject stopped at dirty upstream tracked files. Pinned upstream contains tracked `.pyc` files; import rewriting is the suspected cause, not proven by the run log. r8 disables bytecode writes, logs dirty paths, checks integrity after imports and around both branches, and moves runtime/checkpoint to `/tmp` to avoid exporting the 6.94 GB environment. No integrity bypass. Real branch execution and latest CI remain pending.
