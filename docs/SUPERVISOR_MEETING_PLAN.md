# Supervisor meeting preparation

> **Active milestone:** prepare exactly the deliverables requested in the supervisor's latest message. This plan is the current work queue; the main roadmap links here.

## Immediate objective

Before expanding the implementation, prepare a defensible research discussion and a codebase that can be inspected and run with the supervisor:

1. Investigate whether closely related work already exists.
2. Explain how those methods work and what they do not solve.
3. State a narrow, evidence-backed research gap and a falsifiable proposal.
4. Prepare the existing prototype and its run instructions for an in-person meeting.
5. Produce a concise report that makes the proposal, evidence, limitations, and open decisions clear.

AI-assisted literature discovery is permitted, but claims must be checked against the original paper, supplement, and official implementation wherever available.

## Deliverables and acceptance criteria

### A. Related-work investigation

For every central paper, record exact title, authors, year, venue / preprint status, version, primary paper and supplement links, official code, problem setting, decision unit, method, unlabeled signals, label use, calibration, episodic versus stateful setting, reported limitations, relation to our problem, and what still needs verification.

**Priority:** COQR / *Should This Case Be Adapted?*, AETTA, TEGDA, MORPHEUS, TTA action-identifiability, RALC, EATA-C, SicTTA, CertainTTA, Monitoring Risks in TTA, PATS, and the SAM-TTA primary paper.

**Acceptance:** no novelty statement may rely on a title or abstract alone. Every central comparison must link to a primary source; implementation-specific claims must link to inspected code and a pinned revision.

### B. Research-gap argument

The broad ideas “select cases for TTA”, “estimate quality without labels”, “use uncertainty”, “calibrate risk”, and “rollback a harmful update” already have prior art. They are not standalone novelty claims.

Test the narrower candidate distinction:

> In a stateful online SAM-TTA stream, can we predict the **incremental per-case segmentation-quality change** caused by a candidate update, and use calibrated risk bounds to commit or transactionally rollback the complete update state?

Compare it explicitly with episodic routing / fragmentation (COQR), label-free quality estimation and recovery (AETTA), medical segmentation quality estimates used to guide adaptation (TEGDA), post-adaptation accuracy / TTA-method selection (MORPHEUS), evidence identifiability, calibrated local adoption (RALC), uncertainty-calibrated adaptation (EATA-C), and continual medical sample selection (SicTTA).

This distinction remains a **hypothesis**, not an established novelty claim. If direct prior art already covers it, narrow or change the question before implementing more code.

### C. Proposed solution

Prepare a method note stating the precise failure mode, decision target, test-time evidence, paired benefit target relative to the current pre-update state, calibration and group-separation assumptions, full state to commit / restore, the incremental role of Evidence Sufficiency, direct baselines, and conditions that falsify or simplify the proposal.

### D. Code and meeting demonstration

Prepare the existing implementation for inspection; do not imply that a smoke test proves research effectiveness.

Reusable code already includes transactional snapshot / restore, the two-gate decision interface, image-only Track B manifest validation / loading, prediction-only features, a one-case SAM-TTA adapter, and a one-device smoke script with forced accept / reject paths.

The real smoke script is **not yet verified** against the pinned runtime, checkpoint, and a real independent-prompt manifest. Forced accept / reject tests plumbing only; they are not a trained evaluator or scientific decision.

**Acceptance:** document dependencies, input provenance, exact commands, expected artifacts, rollback verification, and limitations. Keep private data, masks, and checkpoints outside Git.

### E. Supervisor-facing report

The report must contain: problem and motivation; closest prior work and comparison matrix; what is solved and open; candidate gap; proposed method; current code status and honest demo capability; risks and missing evidence; questions for the supervisor; and one recommended next step.

## Ordered work sequence

1. Verify central papers, supplements, official code, versions, and claims.
2. Complete the comparison matrix; distinguish direct overlap from adjacent work.
3. Freeze a narrow, falsifiable gap statement.
4. Align each proposed method component with a documented gap and measurable test.
5. Prepare the code demo; validate install / tests and run only when a legitimate Track B development case and pinned runtime are available.
6. Write the meeting report from verified sources and actual run records.

## Explicitly out of scope for this milestone

- Running the five-arm feasibility experiment.
- Running all four datasets or selecting a final confirmatory dataset.
- Training the benefit predictor or fitting calibration thresholds.
- Replacing the upstream `train_sam` stream loop.
- Claiming novelty or effectiveness.
- Full paper implementation, large-scale experiments, or Docker work.

The earlier five-arm feasibility request remains recorded in [Professor requirements](PROFESSOR_REQUIREMENTS.md) and [Experiment protocol](EXPERIMENT_PROTOCOL.md). It is a later gate, not cancelled; this latest meeting-preparation request is the immediate priority.

## Decisions to bring to the meeting

- Is the narrowed stateful-SAM-TTA contribution sufficiently distinct from COQR, AETTA, TEGDA, and MORPHEUS?
- Should Evidence Sufficiency remain a separate gate or be treated as a falsifiable ablation?
- Which prompt protocol is acceptable for the first controlled demo: independent prompt (Track B) or explicitly labelled oracle-prompt reproduction (Track A)?
- Which existing dataset has authorized labels and defensible independent grouping for the later feasibility study?
- What minimum real-model result is required before approving the five-arm experiment?

## Current status

| Deliverable | Existing state | Status |
|---|---|---|
| Literature review | First-pass screening and detailed overlap notes exist | Needs source/version completion |
| Comparison matrix | Information is distributed across two documents | To be consolidated |
| Research gap | Narrow candidate distinction documented | Provisional; not established |
| Method proposal | Two-gate design and transactional semantics documented | Draft; unvalidated |
| Prototype code | Core controller and one-case adapter implemented; 129 tests previously passed | Unit-tested; real runtime unverified |
| Meeting demo | Smoke script exists; requires external pinned runtime, checkpoint, and Track B manifest | Not yet run |
| Supervisor report | Historical brief exists | New report to be prepared from verified findings |

## Compact action log

- **2026-12-16 — Scope:** translated the supervisor's latest message into one meeting-preparation milestone and separated it from the later five-arm feasibility study.
