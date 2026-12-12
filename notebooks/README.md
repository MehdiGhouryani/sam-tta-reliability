# Baseline notebooks

The original notebooks are preserved in the supplied archive `BASELINE-.rar`. They were extracted and inspected, but the original notebook files have **not yet been committed** to this repository. The CVC notebook was reopened and its embedded execution outputs were audited again during the feasibility phase. The extracted byte-identical CVC notebook is available in the current working session; do not recreate or edit the pristine baseline from summaries.

| Original filename | SHA-256 |
|---|---|
| `CVC_ColonDB_SAMTTA.ipynb` | `52d7b4242c26fdaa1320f061ff8c6237fb4a91230b412b3b5a0a4196b14f536e` |
| `FHP_REFUGE_EviATTA.ipynb` | `73fd9e6ebb9adee7d68ecda6ef09af3ba6186b6fcd16ce2be462d17436d77a55` |
| `pancreas-mri-samtta-template.ipynb` | `19833c6e77da5fcd23b9734226f96ecaac337826816b2908efec26d2c05459ec` |

The original archive SHA-256 is recorded in [the baseline audit](../docs/BASELINE_AUDIT.md).

When importing the notebooks:
1. Copy byte-for-byte into `notebooks/baselines/`.
2. Verify the SHA-256 values above.
3. Do not clear outputs or reformat the JSON.
4. Put new feasibility / controller notebooks outside `baselines/`.
5. Keep datasets, checkpoints, and large runtime outputs outside Git.

## CVC feasibility status

The historical CVC notebook already writes `E0_per_case.csv` and `seed0/1/2_per_case.csv` into its Kaggle output ZIP. See [CVC feasibility audit](../docs/CVC_FEASIBILITY_AUDIT.md). The current Library does not contain that output ZIP. Do not treat the per-case metrics as recovered until the ZIP is attached or regenerated.
