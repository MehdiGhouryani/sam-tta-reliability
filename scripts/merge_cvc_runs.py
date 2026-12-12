#!/usr/bin/env python3
"""Merge CVC per-case exports from the archived SAM-TTA notebook."""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def _read_run(path: Path) -> tuple[list[str], dict[str, dict[str, str]]]:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: CSV has no header")
        required = {"basename", "dice", "hd95_pool"}
        missing = required - set(reader.fieldnames)
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        ordered: list[str] = []
        rows: dict[str, dict[str, str]] = {}
        for row in reader:
            case_id = str(row["basename"]).strip()
            if not case_id or case_id == "Average":
                continue
            if case_id in rows:
                raise ValueError(f"{path}: duplicate case basename {case_id!r}")
            rows[case_id] = row
            ordered.append(case_id)
    if not ordered:
        raise ValueError(f"{path}: no per-case rows found")
    return ordered, rows


def _finite_metric(row: dict[str, str], key: str, path: Path, case_id: str) -> float:
    raw = str(row.get(key, "")).strip()
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{path}: invalid {key} for {case_id}: {raw!r}") from exc
    if not math.isfinite(value):
        raise ValueError(f"{path}: non-finite {key} for {case_id}: {raw!r}")
    return value


def merge_runs(
    runs_dir: str | Path,
    output_csv: str | Path,
    seeds: tuple[int, ...] = (0, 1, 2),
) -> int:
    root = Path(runs_dir)
    source_path = root / "E0_per_case.csv"
    source_order, source = _read_run(source_path)

    source_metrics: dict[str, tuple[float, float]] = {}
    for case_id in source_order:
        row = source[case_id]
        dice = _finite_metric(row, "dice", source_path, case_id)
        hd95 = _finite_metric(row, "hd95_pool", source_path, case_id)
        if not 0.0 <= dice <= 100.0:
            raise ValueError(f"{source_path}: Dice for {case_id} must be in [0, 100]")
        if hd95 < 0.0:
            raise ValueError(f"{source_path}: HD95 for {case_id} must be non-negative")
        source_metrics[case_id] = (dice, hd95)

    output_rows: list[dict[str, object]] = []
    for seed in seeds:
        run_path = root / f"seed{seed}_per_case.csv"
        run_order, run = _read_run(run_path)
        if run_order != source_order:
            missing = sorted(set(source_order) - set(run_order))
            extra = sorted(set(run_order) - set(source_order))
            raise ValueError(
                f"{run_path}: case order / membership differs from E0; "
                f"missing={missing[:5]}, extra={extra[:5]}, order_equal={run_order == source_order}"
            )
        for case_id in source_order:
            dice_tta = _finite_metric(run[case_id], "dice", run_path, case_id)
            hd95_tta = _finite_metric(run[case_id], "hd95_pool", run_path, case_id)
            if not 0.0 <= dice_tta <= 100.0:
                raise ValueError(f"{run_path}: Dice for {case_id} must be in [0, 100]")
            if hd95_tta < 0.0:
                raise ValueError(f"{run_path}: HD95 for {case_id} must be non-negative")
            dice_source, hd95_source = source_metrics[case_id]
            output_rows.append({
                "case_id": case_id,
                "seed": str(seed),
                "dice_source": dice_source,
                "dice_tta": dice_tta,
                "hd95_source": hd95_source,
                "hd95_tta": hd95_tta,
                "metric_basis": "native_2d_hd95_pool",
            })

    destination = Path(output_csv)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "case_id", "seed", "dice_source", "dice_tta",
        "hd95_source", "hd95_tta", "metric_basis",
    ]
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    return len(output_rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", required=True, help="Notebook results/runs directory")
    parser.add_argument("--output", required=True, help="Merged per-case metrics CSV")
    parser.add_argument(
        "--seeds",
        default="0,1,2",
        help="Comma-separated SAM-TTA seeds (default: 0,1,2)",
    )
    args = parser.parse_args()
    seeds = tuple(int(x.strip()) for x in args.seeds.split(",") if x.strip())
    if not seeds or len(set(seeds)) != len(seeds):
        parser.error("--seeds must contain unique integer seed IDs")
    count = merge_runs(args.runs_dir, args.output, seeds)
    print(f"Wrote {count} case-seed rows to {args.output}")


if __name__ == "__main__":
    main()
