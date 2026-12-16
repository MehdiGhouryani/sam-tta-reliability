# Roadmap — supervisor meeting preparation

**Active scope:** complete the latest supervisor request, not the later five-arm study.
**Execution queue:** this document only. Evidence/actions: [RESEARCH_LOG.md](RESEARCH_LOG.md).
**Verified demo:** r8 (`a8ed505`); CI passed at `c076c8c` before final documentation changes.

## Three delivery stages (ordered)

| Stage | Acceptance evidence | Status |
|---|---|---|
| 1. Research and solution | Source-backed comparison, explicitly unresolved references, falsifiable gap and method / rejection criteria | Provisional research positioning ready for discussion; unresolved sources are documented, not verified |
| 2. Runnable prototype | Install/compile/tests; pinned upstream, checkpoint and independent development prompt; separate forced accept/reject and artifact checks | 133/133 previously reported local tests; real Kaggle r8 PASS, both branches verified in supplied log |
| 3. Supervisor package | Concise report, reproducible demo instructions, actual outputs or transparent blockers; repo/CI review | Report and runbook updated with real demo evidence; supervisor approval pending |

## 1 → Research and solution

- Follow [comparison matrix](RELATED_WORK_MATRIX.md), [gap analysis](RELATED_WORK_GAP_ANALYSIS.md), and [method proposal](PROPOSED_METHOD_V1.md).
- PEOA brain tumor full protocol and TEGDA+ journal citation remain author/full-text follow-ups; do not invent values. ReGA reproduction remains blocked on assets/parity; ReDi-FM is a scoped teacher-consensus comparator.
- The candidate is prediction of **paired incremental quality change** from the current state plus calibrated full-state commit/rollback. Prior art covers generic selective TTA, reliability, calibration, and restoration.
- Freeze the hypothesis for discussion only; no novelty or calibrated risk claim. Further sources that directly cover the candidate invalidate or narrow the hypothesis.

## 2 → Runnable prototype

- Preserve existing architecture; make only run-readiness changes.
- Use [demo runbook](MEETING_DEMO_RUNBOOK.md) with pinned SAM-TTA, compatible checkpoint, CUDA runtime, one authorized image, and independent Track B prompt.
- Run [the single Kaggle demo notebook](../notebooks/SAMTTA_MEETING_DEMO.ipynb) with authorized data and a human box or smoke-only fixed full-image box; verify forced accept/reject outputs and restoration evidence. Unit tests cannot replace actual runtime.
- If ingredients are absent, record the blocker; never substitute test GT.

## 3 → Supervisor package

- Use [meeting report](MEETING_REPORT.md), [report template](MEETING_REPORT_TEMPLATE.md), and the runbook.
- Repository structure reviewed; CI passed at c076c8c. CI passed at e38aac5 (run 49878500050); raw demo artifacts not independently inspected. Supervisor approval is the next gate.
- At the meeting request a decision on the research gap, optional Evidence Sufficiency, prompt protocol and later five-arm study.

## Guardrails / paused work

- No five-arm runs, four-dataset execution, predictor training, threshold fitting, full upstream stream replacement, or Docker work before the meeting gate.
- Keep Track A oracle prompts distinct from Track B; no test masks in online paths, tuning, or calibration.
- CVC (266 cases / 15 video groups) is explored development evidence. REFUGE labels and grouping still require authorization checks.
- Preserve baseline artifacts; no raw images, masks, checkpoints, identifiers, or credentials in Git.
- No task labelled validated without evidence. The research log is the single compact record of work.
