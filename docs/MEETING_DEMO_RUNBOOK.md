# Meeting demo runbook

> This runbook prepares the current code for inspection. It does not claim that the learned reliability method is implemented or validated.

## 1. What can be demonstrated today

| Layer | Current capability | What it proves |
|---|---|---|
| Unit tests | 133 local tests passed; previous CI matrix passed 133 | Software contracts and synthetic transaction behavior |
| Decision interface | Evidence / benefit policy can accept or reject supplied values | Policy plumbing only; no thresholds or evaluator have been trained |
| Transaction layer | Named state components can be snapshotted and restored | Generic rollback mechanics under tested conditions |
| SAM-TTA adapter | One-case adapter follows the pinned update sequence | Code path exists; real pinned-runtime execution is unverified |
| Track B loader | Image-only manifest and prompt provenance checks | Input contract; no real prompt source / manifest is frozen |
| Real smoke script | `scripts/run_track_b_smoke.py` | Can test forced accept / reject on a real one-case runtime once prerequisites exist |

**Critical distinction:** `--decision accept` and `--decision reject` are forced smoke-test branches. They do not invoke a trained evaluator, calibrated risk bounds, or the Evidence Sufficiency model. A successful smoke test validates integration / rollback plumbing, not the research hypothesis.

## 2. Prerequisites for a real one-case smoke test

Use [the Track B manifest example](../configs/track_b_manifest.example.jsonl) as a schema template only; replace the case ID, image path, dimensions, group ID, and prompt coordinates with verified values from a permitted development case. The file is not a real dataset manifest.

Keep these outside this repository:

- upstream `JianghaoWu/SAM-TTA` checkout pinned to commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f`;
- its pinned Python / PyTorch / Lightning Fabric environment (Fabric 2.4.0 is recorded in the integration notes);
- compatible SAM checkpoint;
- one permitted development image;
- Track B manifest with a prompt supplied independently of that image's Ground Truth;
- image-root path and a valid dataset key from the upstream config.

Do not use a test mask to create the prompt. Do not place images, masks, checkpoints, identifiers, or private paths in Git. Use a development case, not a claimed final-test case.

## 3. Install and run repository checks

From the repository root:

```bash
python -m pip install -e . --no-deps
python -m compileall -q src scripts tests
PYTHONPATH=src python -m unittest discover -s tests -v
```

The GitHub Actions matrix is the authoritative multi-version check. A passing unit suite does not validate the upstream SAM-TTA runtime.

## 4. Real SAM-TTA smoke commands

**Recommended Kaggle entry point:** [SAMTTA_MEETING_DEMO.ipynb](../notebooks/SAMTTA_MEETING_DEMO.ipynb). Enable GPU and Internet. Attach authorized CVC data (auto-discovery or `IMAGE_PATH`) or use the pinned download. After confirming applicable data and mirror terms, set `CONFIRM_AUTHORIZED_IMAGE_AND_NO_GT=True` in the first code cell and save before Run All. `BOX=None` uses a fixed full-image box for plumbing only; optionally supply a human box from image alone. The notebook downloads the pinned checkpoint or uses an attached checkpoint, creates a separate runtime environment, executes both forced branches, verifies mask selection and rejection hashes, and writes `demo_summary.json` plus a private run ZIP. The upstream's full requirements are not installed; the notebook specifies the smoke-path subset. Kaggle run 3 verified isolated Python 3.12.12 and dependency installation, but failed during runtime import; `b2b2ac9` fixes inherited MPLBACKEND by setting Agg in subprocesses. Rerun is required. The commands below remain the manual alternative.

Run from the repository root in the pinned upstream environment. First validate the real manifest with `python scripts/validate_track_b_manifest.py --manifest /absolute/path/to/track_b_manifest.jsonl --image-root /absolute/path/to/images --verify-image-size`. The example manifest tests schema only. Use a separately verified checkpoint hash; for the archived ViT-B file the recorded SHA-256 is `ec2df62732614e57411cdcf32a23ffdf28910380d03139ee0f4fcbe91eb8c912`. A Kaggle GPU session is acceptable if the same revisions/dependencies and authorized assets are available. Replace every placeholder with a verified local path / upstream dataset key. Use two distinct output directories so no run overwrites the other.

**Forced rejection — checks full state restoration:**

```bash
python scripts/run_track_b_smoke.py \
  --upstream-root /absolute/path/to/SAM-TTA \
  --cfg configs/config.py \
  --checkpoint-dir /absolute/path/to/checkpoints \
  --checkpoint-sha256 <verified-sha256> \
  --dataset <valid-upstream-dataset-key> \
  --manifest /absolute/path/to/track_b_manifest.jsonl \
  --image-root /absolute/path/to/images \
  --output /absolute/path/to/meeting-smoke-reject \
  --gpu-ids 0 --max-cases 1 --decision reject
```

The runner checks the pinned Git revision and clean tracked files, normalizes absolute or upstream-relative config paths, resolves caller inputs before switching to the upstream working directory, checks the checkpoint identity and CUDA availability, and records runtime provenance. The script hashes the captured SAM-TTA state before and after rejection (normalizing only the expected stream-step increment for the comparison) and raises an error if rollback differs.

**Forced acceptance — checks the candidate commit path:**

```bash
python scripts/run_track_b_smoke.py \
  --upstream-root /absolute/path/to/SAM-TTA \
  --cfg configs/config.py \
  --checkpoint-dir /absolute/path/to/checkpoints \
  --checkpoint-sha256 <verified-sha256> \
  --dataset <valid-upstream-dataset-key> \
  --manifest /absolute/path/to/track_b_manifest.jsonl \
  --image-root /absolute/path/to/images \
  --output /absolute/path/to/meeting-smoke-accept \
  --gpu-ids 0 --max-cases 1 --decision accept
```

The forced-accept path disables both gates and commits the trial. Both paths verify that the selected prediction matches the expected branch and the stream counter advances exactly once. This does not establish next-case equivalence or every real-state change on accept. It is a transaction test, not a prediction of benefit.

## 5. Expected artifacts

Each output directory contains:

- `pre_update/` — prediction before the temporary update;
- `candidate/` — prediction after the temporary update;
- `selected/` — prediction selected by the forced smoke decision;
- `cases.jsonl` — case / group IDs, prompt provenance, decision reason, rollback flag, stream step, and unlabeled features;
- TensorBoard log files created by the smoke run; case records also include checkpoint SHA-256, upstream revision, forced decision mode, elapsed time, rollback digests (reject only), and selected-prediction match.

Keep output directories outside Git. Inspect the three masks side by side and verify the JSONL prompt provenance and decision reason. Do not score with Ground Truth inside the smoke script.

## 6. Suggested in-person demonstration sequence

1. Show the decision / transaction unit tests.
2. Show the Track B manifest contract and explain how it prevents GT from entering inference.
3. Run one forced-reject case and show the exact rollback check.
4. Run one forced-accept case and compare pre-update, candidate, and selected outputs.
5. Show what is missing: trained benefit predictor, calibrated thresholds, validated evidence support, and upstream full-stream integration.
6. Discuss which direct baseline and prompt protocol should be implemented next with the supervisor.

## 7. Do not present as research results

- Forced accept / reject is not a learned controller decision.
- A one-case smoke test is not an accuracy evaluation.
- Unit tests are not evidence of risk calibration.
- Track A oracle prompts are not prompt-independent inference.
- Existing CVC archive results are exploratory and used GT-derived oracle boxes; they are not a fresh Track B experiment or untouched final test.

If the pinned environment, checkpoint, or independent-prompt manifest is unavailable, do not improvise with test labels. Present the code path and report the blocker explicitly.

## 8. Current verification (2026-12-16)

Local Python 3.12.16: editable install, compile, 133/133 unit tests, CLI help and example manifest schema passed. Upstream source inspection established that its config loader imports a relative Python module and its checkpoint is relative to the working directory; the runner now handles those semantics. The current execution workspace lacks PyTorch/CUDA, checkpoint and independent development image/manifest; no real trial was attempted locally. Subsequent Kaggle run 3 downloaded frame 1 (574 × 500, SHA-256 `856823f31461deb429b47db31d5f394b9500271df21767ffb54e2bf82985d4b7`), detected T4 GPUs and installed torch 2.5.1+cu124 / torchvision 0.20.1+cu124. Runtime import failed before checkpoint download or adaptation. No masks or rollback hashes were produced.


**Run 7 / r8 (2026-12-16):** CVC, Python 3.12, CUDA imports, checkpoint SHA-256 and manifest passed. Reject stopped at dirty upstream tracked files. Pinned upstream contains tracked `.pyc` files; import rewriting is the suspected cause, not proven by the run log. r8 disables bytecode writes, logs dirty paths, checks integrity after imports and around both branches, and moves runtime/checkpoint to `/tmp` to avoid exporting the 6.94 GB environment. No integrity bypass. Real branch execution and latest CI remain pending.
