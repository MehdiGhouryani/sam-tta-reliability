# Contributing and repository maintenance

## Current operating mode

The active milestone is supervisor meeting preparation. Work is limited to primary-source verification, related-work synthesis, research-gap and method documentation, and packaging the existing prototype for an in-person demonstration. Do not start the five-arm feasibility experiment, train the benefit predictor, calibrate thresholds, run the four datasets, or integrate the full upstream stream before the meeting milestone is reviewed.

## Before changing anything

1. Read [README](README.md), [supervisor meeting plan](docs/SUPERVISOR_MEETING_PLAN.md), [project roadmap](docs/ROADMAP.md), and [research decisions](docs/DECISIONS.md).
2. Read the relevant specialist document before changing code, protocol, or results.
3. Check whether the requested work conflicts with an accepted decision or an unresolved research question.
4. Keep the change within one coherent scope.

## Source-of-truth rules

- `docs/ROADMAP.md` is the only execution queue and current-status record.
- `docs/SUPERVISOR_MEETING_PLAN.md` defines the immediate meeting-preparation milestone.
- `docs/DECISIONS.md` records accepted, provisional, and open research decisions.
- `docs/PROFESSOR_REQUIREMENTS.md` records fixed external requirements.
- Specialist documents hold evidence and technical detail; their follow-up lists do not override the roadmap.
- Record actions and verified findings in `docs/RESEARCH_LOG.md`; update only the live stage status in the roadmap. Keep the three-stage plan compact.
- Never mark an item complete without a committed artifact and validation evidence.

## Branches and commits

- Keep `main` as the only long-lived branch.
- Do not create additional branches or force-push unless explicitly authorized.
- Prefer small, reviewable commits with one purpose.
- Use concise prefixes such as `docs:`, `fix:`, `test:`, `refactor:`, or `chore:`.
- Never mix research-method changes with unrelated documentation cleanup.
- Do not turn a forced smoke-test decision into a claimed learned-controller result.

## Validation

Run the local checks from the repository root:

```bash
python -m pip install -e . --no-deps
python -m compileall -q src scripts tests
PYTHONPATH=src python -m unittest discover -s tests -v
```

GitHub Actions runs the same compile and unit-test checks on Python 3.10, 3.11, and 3.12. A passing unit suite validates software contracts; it does not establish research effectiveness or real SAM-TTA runtime integration.

## Research and data safeguards

- Never expose final-test masks to prompts, online features, calibration decisions, thresholds, model selection, or controller decisions.
- Keep Track A oracle-prompt results separate from Track B prompt-independent results.
- Preserve original notebooks and baseline artifacts byte-for-byte.
- Do not commit raw images, masks, patient identifiers, clinical metadata, checkpoints, private paths, credentials, or raw run archives.
- Commit only permitted derived, non-identifying results and compact manifests.
- Record dataset versions, grouping, prompt provenance, metric geometry, seeds, and environment for every future experiment.
- Do not silently change pinned upstream behavior or paper-reproduction hyperparameters; record sensitivity experiments separately.

## Documentation and configuration quality

- Keep documentation concise and link to the authoritative technical record instead of copying it.
- Distinguish verified facts, archived results, implementation status, hypotheses, and open questions.
- Keep YAML status fields synchronized with the latest audits.
- Use relative links for repository documents and verify them before committing.
- Do not add a repository license, external dependency, or new dataset without an explicit decision.
