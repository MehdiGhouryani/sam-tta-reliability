# Documentation index

This index defines document ownership and the recommended reading path. Only [ROADMAP.md](ROADMAP.md) controls execution order.

## Start here — current supervisor milestone

1. [Research log](RESEARCH_LOG.md) — single compact record of source-verified findings, actions, decisions, and open checks.
2. [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md) — immediate request, deliverables, acceptance criteria, and scope boundaries.
3. [Related-work comparison matrix](RELATED_WORK_MATRIX.md) — compact map of direct overlap, adjacent work, and open source checks.
4. [Literature review](LITERATURE_REVIEW.md) — first-pass research screening and source links.
5. [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md) — detailed overlap, limitations, and provisional contribution.
6. [Proposed method v1](PROPOSED_METHOD_V1.md) — candidate technical design; not validated.
7. [Meeting demo runbook](MEETING_DEMO_RUNBOOK.md) — existing code, prerequisites, exact smoke commands, outputs, and limitations.
8. [Supervisor meeting report](MEETING_REPORT.md) — current report; real one-case smoke passed. [Template](MEETING_REPORT_TEMPLATE.md) — reusable report structure.

## Source of truth

| Question | Authoritative document |
|---|---|
| What is the current status and next action? | [Roadmap](ROADMAP.md) |
| What did research establish and what actions were completed? | [Research log](RESEARCH_LOG.md) |
| What exactly is the current supervisor milestone? | [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md) |
| What did the supervisor require, including the earlier feasibility study? | [Professor requirements](PROFESSOR_REQUIREMENTS.md) |
| What decisions are accepted, provisional, or open? | [Research decision log](DECISIONS.md) |
| What is the later five-arm experiment protocol? | [Experiment protocol](EXPERIMENT_PROTOCOL.md) |
| What are the data, split, prompt, and leakage rules? | [Data protocol](DATA_PROTOCOL.md) |
| What must the transactional controller do? | [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md) |

## Research design

- [Project overview](PROJECT_OVERVIEW.md)
- [Proposed method v1](PROPOSED_METHOD_V1.md)
- [Calibration design](CALIBRATION_DESIGN.md)
- [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md)
- [Dataset readiness matrix](DATASET_READINESS_MATRIX.md)

## Data and baseline evidence

- [Archived baseline audit](BASELINE_AUDIT.md)
- [Code–paper parity](CODE_PAPER_PARITY.md)
- [CVC feasibility audit](CVC_FEASIBILITY_AUDIT.md)
- [CVC per-case results](CVC_PER_CASE_RESULTS.md)
- [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md)
- [Prompt provenance audit](PROMPT_PROVENANCE_AUDIT.md)
- [REFUGE prior-run audit](REFUGE_PRIOR_RUN_AUDIT.md)
- [Data protocol](DATA_PROTOCOL.md)

## Prior art and baselines

- [Related-work matrix](RELATED_WORK_MATRIX.md)
- [Literature review](LITERATURE_REVIEW.md)
- [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md)
- [Prediction-fragmentation baseline](FRAGMENTATION_BASELINE.md)

## Engineering and reproducibility

- [Meeting demo runbook](MEETING_DEMO_RUNBOOK.md)
- [Pinned SAM-TTA runner integration](SAMTTA_RUNNER_INTEGRATION.md)
- [Notebook inventory](../notebooks/README.md)
- [Contribution rules](../CONTRIBUTING.md)

## Historical records

- [Supervisor meeting brief — 15 December 2026](https://github.com/MehdiGhouryani/sam-tta-reliability/blob/11f1cdc4dcaa9d415d2bbcc133ebbc9cd712b3e8/docs/MEETING_REPORT.md)

## Machine-readable evidence

- [Meeting demo r8 summary](../results/meeting_demo_r8_summary.json) (supplied log, not raw artifact audit)

- `results/cvc_colondb_case_effects.csv`
- `results/cvc_colondb_initial_feasibility_summary.json`
- `results/cvc_sequence_group_summary.csv`
- `results/cvc_sequence_cluster_bootstrap.json`

## Current evidence boundaries

- The current literature set is a first-pass screening, not a completed systematic review.
- The novelty claim remains provisional; generic per-case routing, uncertainty, calibration, and rollback are prior art.
- CVC's 266 cases map to 15 explored video sequences and are development evidence only.
- Track A uses oracle prompts; Track B needs a genuinely independent prompt source.
- The single-case pinned-runtime smoke passed in Kaggle r8; full stream integration and scientific validation remain open.
- No benefit predictor has been trained, no project-data calibration has been performed, and no five-arm experiment has been run.
- No repository license is declared; do not infer reuse rights.
