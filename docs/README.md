# Documentation index

This index explains which document owns each type of information. It is a navigation aid; it does not create a second roadmap.

## Source of truth

| Question | Authoritative document |
|---|---|
| What is the current state and what is the next approved action? | [Project roadmap](ROADMAP.md) |
| What research decisions are accepted, provisional, or open? | [Research decision log](DECISIONS.md) |
| What did the supervisor require? | [Professor requirements](PROFESSOR_REQUIREMENTS.md) |
| What is the experiment protocol? | [Experiment protocol](EXPERIMENT_PROTOCOL.md) |
| What are the dataset, split, prompt, and leakage rules? | [Data protocol](DATA_PROTOCOL.md) |
| What exactly must the transactional controller do? | [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md) |
| What is the candidate method, rather than a validated result? | [Proposed method v1](PROPOSED_METHOD_V1.md) |
| What is historical rather than current status? | [Supervisor meeting brief](MEETING_REPORT.md) |

**Priority rule:** only `ROADMAP.md` controls execution order. Checklists and follow-ups in specialist documents preserve technical work; they are not competing task queues.

## Recommended reading order

1. [Project overview](PROJECT_OVERVIEW.md) — problem, hypotheses, and evaluation goals.
2. [Professor requirements](PROFESSOR_REQUIREMENTS.md) — fixed scope and required five arms.
3. [Research decisions](DECISIONS.md) — binding constraints and unresolved questions.
4. [Data protocol](DATA_PROTOCOL.md) and [experiment protocol](EXPERIMENT_PROTOCOL.md) — leakage-safe evaluation design.
5. [Project roadmap](ROADMAP.md) — current state and approved execution sequence.

## Research design

- [Proposed method v1](PROPOSED_METHOD_V1.md) — candidate two-gate method; hypotheses remain falsifiable.
- [Calibration design](CALIBRATION_DESIGN.md) — group-level calibration and small-sample limits.
- [Controller execution specification](CONTROLLER_EXECUTION_SPEC.md) — trial, decision, commit, rollback, and state boundary.
- [Dataset readiness matrix](DATASET_READINESS_MATRIX.md) — role and readiness of the four existing datasets.

## Data and baseline evidence

- [Archived baseline audit](BASELINE_AUDIT.md) — supplied notebooks, hashes, archived metrics, and code–paper findings.
- [Code–paper parity](CODE_PAPER_PARITY.md) — checkpoint, hyperparameters, metric geometry, and reproduction gaps.
- [CVC feasibility audit](CVC_FEASIBILITY_AUDIT.md) — archived run and exploratory findings.
- [CVC per-case results](CVC_PER_CASE_RESULTS.md) — paired case-level results and limitations.
- [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md) — verified mapping to 15 video sequences; patient IDs are not established.
- [Prompt provenance audit](PROMPT_PROVENANCE_AUDIT.md) — Track A / Track B separation and GT-derived prompt findings.
- [REFUGE prior-run audit](REFUGE_PRIOR_RUN_AUDIT.md) — prior EviATTA scope and unresolved T-split authorization / grouping.
- [Data protocol](DATA_PROTOCOL.md) — governance, splits, and manifest requirements.

## Prior art and baselines

- [Literature review](LITERATURE_REVIEW.md) — screened research references.
- [Related-work gap analysis](RELATED_WORK_GAP_ANALYSIS.md) — overlap, candidate distinction, and open novelty checks.
- [Prediction-fragmentation baseline](FRAGMENTATION_BASELINE.md) — signal definitions and provisional implementation choices.

## Engineering and reproducibility

- [Pinned SAM-TTA runner integration](SAMTTA_RUNNER_INTEGRATION.md) — audited upstream insertion points and smoke-test procedure.
- [Per-case analysis schema](ANALYSIS_SCHEMA.md) — accepted CSV columns.
- [Baseline export instructions](BASELINE_EXPORT.md) — archived metric export workflow.
- [Notebook inventory](../notebooks/README.md) — original baseline notebook hashes and preservation rules.
- [Repository contribution rules](../CONTRIBUTING.md) — branch, commit, validation, and data hygiene.

## Machine-readable evidence

- `results/cvc_colondb_case_effects.csv` — aligned case / seed metrics with sequence IDs.
- `results/cvc_colondb_initial_feasibility_summary.json` — aggregate CVC feasibility summary.
- `results/cvc_sequence_group_summary.csv` — per-sequence outcome summary.
- `results/cvc_sequence_cluster_bootstrap.json` — sequence-cluster uncertainty.

## Important status notes

- CVC's 266 selected cases map to 15 documented video sequences. All 15 groups have already been explored; CVC is development evidence, not an untouched confirmatory test. Sequence IDs are not verified patient IDs.
- Track A is the paper-faithful oracle-box protocol. Track B requires an independently sourced prompt; its prompt source is not frozen yet.
- The single-case controller adapter and image-only manifest adapter are implemented and unit-tested. Real pinned-runtime execution and upstream stream integration are not verified.
- No benefit predictor has been trained and no five-arm controller experiment has been run.
- The repository currently has no `LICENSE` file. Reuse terms are not explicitly declared in this repository; do not add or assume a license without an owner decision.
