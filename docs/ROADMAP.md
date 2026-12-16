# Project roadmap — supervisor meeting preparation

> **Single source of truth for the current milestone.** The immediate priority is the supervisor's latest request: related-work investigation, research-gap analysis, proposed solution, and a code demonstration prepared for an in-person meeting.

## Current snapshot

- **Research record:** [RESEARCH_LOG.md](RESEARCH_LOG.md) is the single compact record of verified findings, actions, decisions, and open checks.
- **Phase 1:** third search pass added GAIN, Forecasting, Feature-Space Consistency, TACT, EviATTA, Reliability-Gated TTA, ToCoTTA, and RMemSafe. PEOA-CTA, AETTA, and TEGDA/TEGDA+ source/code audits are now deeper. PEOA Brain Tumor protocol and TEGDA+ journal metadata remain open; TEGDA's MICCAI supplement was not submitted. The research gap is not established.

- **Branch:** `main`
- **Active milestone:** supervisor meeting preparation.
- **CI:** 129-test suite previously passed on Python 3.10, 3.11, and 3.12; check [live Actions status](https://github.com/MehdiGhouryani/sam-tta-reliability/actions/workflows/tests.yml).
- **Research state:** first-pass literature review, detailed gap analysis, proposed method, and controller foundations exist.
- **Critical boundary:** no trained benefit predictor, no project-data calibration, no frozen Track B prompt source, and no real pinned-runtime smoke run are verified.

## Current instruction

Follow [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md). Do not start the later five-arm feasibility experiment or expand the model implementation during this milestone.

## Verified foundation

- [x] Initial literature screening and a detailed related-work gap analysis exist.
- [x] Candidate two-gate method and transactional decision flow are documented.
- [x] Comparison matrix updated with COQR review caveats, GAIN, Forecasting, Feature-Space Consistency, TACT, EviATTA, Reliability-Gated TTA, ToCoTTA, RMemSafe, and previous direct comparators; matched baseline comparisons remain open.
- [x] Created [research log](RESEARCH_LOG.md) as the compact running record for findings and actions.
- [x] Controller decision interface, transaction / rollback primitives, SAM-TTA state registry, image-only Track B manifest adapter, prediction-only features, and one-case runner are implemented.
- [x] A one-device real-runtime smoke script exists with forced accept / reject branches.
- [x] CVC archived analysis exists: 266 aligned cases, three seeds, 15 documented video-sequence groups.
- [x] Unit-test suite passed: 129 tests across Python 3.10–3.12; latest docs commit CI also passed.

## Current work queue — do not reorder

### 1. Verify primary sources

Record every completed finding and action in [RESEARCH_LOG.md](RESEARCH_LOG.md); do not maintain parallel progress logs.

- Obtain the full PEOA-CTA paper/supplement or author clarification for Brain Tumor protocol and +6.3% Dice; do not infer it from the BraTS citation or separate STTA config. For TEGDA+, request author confirmation of journal DOI/citation: the official README says extended journal version but provides no bibliographic record. Primary-paper and code-parity checks for COQR, ReDi-FM, ReGA, TACT, EviATTA, and HD-TTA are now complete; next work is ReGA reproduction feasibility (missing source/adapted checkpoints, wrong README path, and M=10 vs code max=1), a scoped ReDi-FM comparator plan, then the final falsifiable gap statement. GAIN, Forecasting, ToCoTTA, and RMemSafe received a deeper paper/review pass.
- For each work, record setting, decision unit, signals, label use, calibration, statefulness, reported results, limitations, and code evidence in [RESEARCH_LOG.md](RESEARCH_LOG.md).
- Update the existing [related-work matrix](RELATED_WORK_MATRIX.md); classify direct overlap versus adjacent work and keep unverified claims visibly open.

### 2. Lock the research gap

- Compare the proposed claim clause-by-clause against direct prior art, with COQR fragmentation tested against both HA and paired per-case delta Dice/HD95.
- Do not claim novelty for per-case selection, label-free quality estimation, uncertainty, calibration, or rollback alone.
- Test whether paired per-case incremental `delta_dice` / `delta_hd95` prediction in a stateful SAM-TTA stream is materially distinct.
- Keep the Evidence Sufficiency gate optional unless its incremental value is defensible.

### 3. Prepare the proposed solution

- Align every method component with a specific gap and observable test.
- State the online feature boundary, counterfactual target, calibration roles, and complete rollback state.
- Define what would falsify the proposal and when to simplify it.
- Keep the method a proposal, not a validated result.

### 4. Prepare the in-person code demonstration

- Validate repository install and unit tests.
- Confirm the pinned upstream SAM-TTA revision and environment.
- Prepare one permitted development case with a genuinely independent prompt and image-only manifest.
- When prerequisites are available, run forced reject and forced accept separately and inspect artifacts.
- Label this strictly as a plumbing / rollback smoke test; it is not a trained reliability decision or an effectiveness experiment.

### 5. Prepare the supervisor report

- Fill [report template](MEETING_REPORT_TEMPLATE.md) from verified sources and actual run records. The template exists; the actual supervisor report is not yet complete.
- Include the comparison matrix, narrow provisional gap, proposed method, implementation status, blockers, and explicit questions.
- Do not invent results where the real runtime or data are unavailable.

## Explicitly paused until after the meeting

- Training the benefit predictor or fitting evidence / benefit thresholds.
- Full upstream `train_sam` stream-loop integration.
- Running the five required arms.
- Running or comparing all four datasets.
- Selecting a final confirmatory dataset or making a novelty claim.
- Large-scale experiments or paper-ready implementation.

The earlier five-arm feasibility requirement remains preserved in [Professor requirements](PROFESSOR_REQUIREMENTS.md) and [experiment protocol](EXPERIMENT_PROTOCOL.md). It is not cancelled; it is simply not the current task.

## Research and data guardrails

1. No final-test Ground Truth in prompts, online features, calibration decisions, thresholds, or model selection.
2. Keep Track A oracle-prompt reproduction separate from Track B prompt-independent evaluation.
3. CVC's 266 selected cases / 15 sequence groups are exploratory only; patient identity is not independently verified.
4. Do not claim that unit tests or a forced smoke decision establish research effectiveness.
5. Preserve original baseline artifacts; keep images, masks, checkpoints, identifiers, and raw runs outside Git.
6. Never mark a task complete without a committed artifact and validation evidence.

## Open technical blockers

- Real pinned-runtime smoke test not run against upstream SAM-TTA, checkpoint, and a real independent-prompt manifest.
- Upstream `train_sam` stream loop not integrated with the new adapter.
- Track B prompt source and manifest not frozen.
- Benefit predictor and project-data calibration not trained / fitted.
- REFUGE T-mask access and subject / paired-eye grouping remain unverified.
- CVC cannot serve as an untouched confirmatory test.
- Source-only metric parity and SBCT learning-rate sensitivity remain open.

## Compact action log

- **2026-12-16 — Meeting scope:** created a single milestone for the supervisor's latest request; kept the five-arm feasibility study as a later gate.
