# Per-case analysis input schema

The initial script `scripts/analyze_per_case.py` accepts a CSV with one row per case and seed.

Required columns:

| Column | Meaning |
|---|---|
| `case_id` | Stable, non-identifying case key |
| `dice_source` | Source SAM Dice, percentage in [0, 100] |
| `dice_tta` | Post-adaptation Dice, percentage in [0, 100] |

Optional columns (both must be present on every row or omitted):

| Column | Meaning |
|---|---|
| `hd95_source` | Source SAM HD95 |
| `hd95_tta` | Post-adaptation HD95, same unit and exact metric definition |

Optional `seed` column identifies the adaptation seed. If omitted, seed `0` is assumed. A case / seed pair must be unique.

Example:

```csv
case_id,seed,dice_source,dice_tta,hd95_source,hd95_tta
case_001,0,81.2,79.4,12.0,13.8
case_001,1,81.2,80.1,12.0,12.9
case_002,0,76.5,78.0,16.2,14.7
```

Run:

```bash
PYTHONPATH=src python scripts/analyze_per_case.py \
  --input path/to/per_case_metrics.csv \
  --output-dir results/cvc_feasibility
```

Outputs:
- `case_effects.csv`: one row per case, averaging repeated seeds within that case;
- `summary.json`: descriptive case-level and case-seed-level effects.

By default, exact positive / negative Dice changes are classified as useful / harmful and exact ties as neutral. This is a descriptive convention, not a clinically meaningful threshold. Before final-test analysis, define non-zero harm / benefit bands on development data and record them in the frozen protocol. For HD95, positive change is harmful and negative change is beneficial.

Do not combine HD95 values calculated with different dimensions, padding, spacing, or surface-distance conventions.
