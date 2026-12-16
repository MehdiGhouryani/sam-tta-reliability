# Supervisor meeting preparation

> **Active milestone:** prepare exactly the deliverables requested in the supervisor's latest message. The [roadmap](ROADMAP.md) is the only execution queue. This document defines scope and acceptance criteria.

## Immediate objective

Before expanding the implementation, prepare a defensible research discussion and a codebase that can be inspected and run with the supervisor:

1. Investigate whether closely related work already exists.
2. Explain how those methods work and what they do not solve.
3. State a narrow, evidence-backed research gap and a falsifiable proposal.
4. Prepare the existing prototype and its run instructions for an in-person meeting.
5. Produce a concise report that makes the proposal, evidence, limitations, and open decisions clear.

AI-assisted literature discovery is permitted, but claims must be checked against the original paper, supplement, and official implementation wherever available.

## Running research record

Use [RESEARCH_LOG.md](RESEARCH_LOG.md) as the single compact record of source-verified findings, actions, decisions, and unresolved checks. Update it after each meaningful action; keep the roadmap as the ordered task queue.

## Deliverables and acceptance criteria

### A. Related-work investigation

For every central paper, record exact title, authors, year, venue / preprint status, version, primary paper and supplement links, official code, problem setting, decision unit, method, unlabeled signals, label use, calibration, episodic versus stateful setting, reported limitations, relation to our problem, and what still needs verification.

**Priority:** COQR, GAIN, Forecasting When TTA Will Fail, Feature-Space Consistency, TACT, EviATTA, Reliability-Gated TTA, ToCoTTA, RMemSafe, HD-TTA, ReGA, ReDi-FM, PEOA-CTA, AETTA, TEGDA/TEGDA+, MORPHEUS, TTA action-identifiability, RALC, EATA-C, SicTTA, CertainTTA, Monitoring Risks in TTA, PATS, and the SAM-TTA primary paper/code.

**Acceptance:** no novelty statement may rely on a title or abstract alone. Every central comparison must link to a primary source; implementation-specific claims must link to inspected code and a pinned revision.

### B. Research-gap argument

The broad ideas “select cases for TTA”, “estimate quality without labels”, “use uncertainty”, “calibrate risk”, and “rollback a harmful update” already have prior art. They are not standalone novelty claims.

Test the narrower candidate distinction:

> In a stateful online SAM-TTA stream, can we predict the **incremental per-case segmentation-quality change** caused by a candidate update, and use calibrated risk bounds to commit or transactionally rollback the complete update state?

Compare it explicitly with episodic routing (COQR), source-relative correction gain (GAIN), pre-update skip forecasting (Forecasting), two-stage evidence gating (Feature-Space Consistency), temporary per-sample reset (TACT), evidential active medical-SAM adaptation (EviATTA), topology prior/monitor/repair (ToCoTTA), source-reliability anchoring (RMemSafe), pixel reliability gating, safe logit refinement (HD-TTA), reliability-guided continual TTA (ReGA, TEGDA), frozen-SAM consensus distillation (ReDi-FM), prototype/uncertainty dual reliability (PEOA-CTA), label-free quality estimation and recovery (AETTA), post-adaptation accuracy / TTA-method selection (MORPHEUS), evidence identifiability, calibrated local adoption (RALC), uncertainty-calibrated adaptation (EATA-C), and continual medical sample selection (SicTTA).

This distinction remains a **hypothesis**, not an established novelty claim. If direct prior art already covers it, narrow or change the question before implementing more code.

### C. Proposed solution

Prepare a method note stating the precise failure mode, decision target, test-time evidence, paired benefit target relative to the current pre-update state, calibration and group-separation assumptions, full state to commit / restore, the incremental role of Evidence Sufficiency, direct baselines, and conditions that falsify or simplify the proposal.

### D. Code and meeting demonstration

Prepare the existing implementation for inspection; do not imply that a smoke test proves research effectiveness.

Reusable code already includes transactional snapshot / restore, the two-gate decision interface, image-only Track B manifest validation / loading, prediction-only features, a one-case SAM-TTA adapter, and a one-device smoke script with forced accept / reject paths.

The real smoke script passed the pinned Kaggle r8 runtime on one development image with a fixed full-image smoke-only prompt; a scientifically valid independent prompt protocol remains open. Forced accept / reject tests plumbing only; they are not a trained evaluator or scientific decision.

**Acceptance:** document dependencies, input provenance, exact commands, expected artifacts, rollback verification, and limitations. Keep private data, masks, and checkpoints outside Git.

### E. Supervisor-facing report

The report must contain: problem and motivation; closest prior work and comparison matrix; what is solved and open; candidate gap; proposed method; current code status and honest demo capability; risks and missing evidence; questions for the supervisor; and one recommended next step.

## Ordered work sequence

1. **Research and solution:** source verification, matched comparator analysis, falsifiable gap and method specification (deliverables A–C).
2. **Runnable prototype:** pinned-runtime prerequisites, unit checks, authorized independent-prompt case, separate forced accept/reject, output and restoration checks (D).
3. **Supervisor package:** final report, demo instructions, evidence and limitations, repository review; obtain supervisor decision before the later feasibility study (E).

See [ROADMAP.md](ROADMAP.md) for live status. Completion requires committed artifacts and validation evidence; unavailable sources/runtimes are blockers, not passed checks.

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
| Literature review | PEOA/COQR audits, AETTA parity, TEGDA/TEGDA+, ToCoTTA/RMemSafe/GAIN/Forecasting, and ReGA/ReDi-FM/TACT/HD-TTA/EviATTA source-code checks completed | PEOA Brain Tumor protocol and TEGDA+ publication identity remain open; TEGDA and ReGA/HD-TTA MICCAI supplements were not submitted; EviATTA code is forthcoming |
| Comparison matrix | Updated with COQR caveats, GAIN, Forecasting, Feature-Space Consistency, TACT, EviATTA, Reliability-Gated TTA, ToCoTTA, RMemSafe, and prior comparators | Further matched comparisons and source verification remain open |
| Research gap | Narrow candidate distinction documented | Provisional; not established |
| Method proposal | Two-gate design and transactional semantics documented | Draft; unvalidated |
| Prototype code | Core controller and one-case adapter implemented; 133 tests passed locally (prior CI: 129) | Unit-tested; real one-case runtime passed |
| Meeting demo | Smoke script exists; requires external pinned runtime, checkpoint, and Track B manifest | r8 PASS; forced branches only |
| Supervisor report | Current meeting report and reusable template exist | Report updated with supplied r8 log evidence |

## Compact action log

- **2026-12-16 — Scope:** translated the supervisor's latest message into one meeting-preparation milestone and separated it from the later five-arm feasibility study.
- **2026-12-16 — Research:** completed PEOA/COQR audits, AETTA and TEGDA/TEGDA+ checks, ToCoTTA/RMemSafe/GAIN/Forecasting follow-up, and ReGA/ReDi-FM/TACT/HD-TTA/EviATTA paper-code checks. See [RESEARCH_LOG.md](RESEARCH_LOG.md) for ReGA's M=10 vs code max=1 mismatch and missing checkpoint/path blockers, ReDi-FM's frozen-SAM teacher role, and the active-label/no-code boundary for EviATTA.
- **2026-12-16 — Repository prep:** added a consolidated comparison matrix, meeting runbook, report template, and Track B manifest example; CI passed on the updated main branch.
