# Notebooks

## Supervisor meeting demo

[**SAMTTA_MEETING_DEMO.ipynb**](SAMTTA_MEETING_DEMO.ipynb) is the single Kaggle GPU entry point for one authorized development case. It pins both Git revisions and the SAM ViT-B checkpoint, accepts an optional human box chosen from the image alone (default full-image box is smoke-only), runs forced reject/accept separately, verifies artifacts and exports a private ZIP. Python syntax and synthetic artifact verification passed; Kaggle run 3 verified CVC download, Python 3.12.12 and dependency installation; import failed on inherited Matplotlib backend. Fix `b2b2ac9` sets Agg for child processes; model execution remains pending. Enable GPU and Internet; after confirming data terms, set `CONFIRM_AUTHORIZED_IMAGE_AND_NO_GT=True` in the first code cell (also enables download), or attach authorized data. No dataset-wide evaluation is performed. See the [runbook](../docs/MEETING_DEMO_RUNBOOK.md).

## Baseline notebooks

The original notebooks were inspected from the supplied `BASELINE-.rar` archive, but the pristine notebook files have **not yet been committed** to this repository. Do not recreate them from summaries or edit the originals in place.

| Original filename | SHA-256 |
|---|---|
| `CVC_ColonDB_SAMTTA.ipynb` | `52d7b4242c26fdaa1320f061ff8c6237fb4a91230b412b3b5a0a4196b14f536e` |
| `FHP_REFUGE_EviATTA.ipynb` | `73fd9e6ebb9adee7d68ecda6ef09af3ba6186b6fcd16ce2be462d17436d77a55` |
| `pancreas-mri-samtta-template.ipynb` | `19833c6e77da5fcd23b9734226f96ecaac337826816b2908efec26d2c05459ec` |

The original archive SHA-256 is recorded in [the baseline audit](../docs/BASELINE_AUDIT.md).

## Recovered CVC outputs

The historical Kaggle output `samtta_v1_cvc_outputs.zip` was recovered and analyzed. Its four aligned 266-row per-case exports are represented by the derived files in `results/`. The raw ZIP, datasets, and model weights are intentionally not tracked in Git.

## Import rules

1. Copy original notebooks byte-for-byte into `notebooks/baselines/`.
2. Verify each SHA-256 above before committing.
3. Do not clear outputs, reformat JSON, or edit a pristine baseline.
4. Store new feasibility / controller notebooks outside `baselines/`.
5. Keep datasets, checkpoints, raw archives, and large runtime outputs outside Git.

See [the project roadmap](../docs/ROADMAP.md) for the current task and status.


**Run 7 / r8 (2026-12-16):** CVC, Python 3.12, CUDA imports, checkpoint SHA-256 and manifest passed. Reject stopped at dirty upstream tracked files. Pinned upstream contains tracked `.pyc` files; import rewriting is the suspected cause, not proven by the run log. r8 disables bytecode writes, logs dirty paths, checks integrity after imports and around both branches, and moves runtime/checkpoint to `/tmp` to avoid exporting the 6.94 GB environment. No integrity bypass. Real branch execution and latest CI remain pending.
