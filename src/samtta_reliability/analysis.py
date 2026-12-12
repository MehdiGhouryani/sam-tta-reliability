"""Per-case paired analysis for source SAM versus SAM-TTA.

Input Dice values are percentages in [0, 100]. HD95 values must use the same
unit and metric definition for source and adapted predictions.
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, pstdev
from typing import Iterable, Mapping


_REQUIRED = ("case_id", "dice_source", "dice_tta")


def _number(value: object, field: str, *, allow_empty: bool = False) -> float | None:
    if value is None or str(value).strip() == "":
        if allow_empty:
            return None
        raise ValueError(f"Missing numeric value for {field}")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value for {field}: {value!r}") from exc
    if not math.isfinite(number):
        raise ValueError(f"Non-finite numeric value for {field}: {value!r}")
    return number


def _mean_or_none(values: list[float]) -> float | None:
    return mean(values) if values else None


def _std_or_none(values: list[float]) -> float | None:
    return pstdev(values) if len(values) > 1 else (0.0 if values else None)


def _classify_dice(delta: float, neutral_band: float) -> str:
    if delta < -neutral_band:
        return "harmful"
    if delta > neutral_band:
        return "useful"
    return "neutral"


def _classify_hd95(delta: float, neutral_band: float) -> str:
    # For HD95, an increase is harmful and a decrease is beneficial.
    if delta > neutral_band:
        return "harmful"
    if delta < -neutral_band:
        return "useful"
    return "neutral"


def _rates(labels: list[str]) -> dict[str, float | int]:
    n = len(labels)
    return {
        "n": n,
        "harmful": sum(x == "harmful" for x in labels),
        "useful": sum(x == "useful" for x in labels),
        "neutral": sum(x == "neutral" for x in labels),
        "harmful_rate": (sum(x == "harmful" for x in labels) / n) if n else None,
        "useful_rate": (sum(x == "useful" for x in labels) / n) if n else None,
        "neutral_rate": (sum(x == "neutral" for x in labels) / n) if n else None,
    }


def analyze_rows(
    rows: Iterable[Mapping[str, object]],
    *,
    dice_neutral_band: float = 0.0,
    hd95_neutral_band: float = 0.0,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Aggregate case/seed rows without treating repeated seeds as new cases.

    Required columns: case_id, dice_source, dice_tta.
    Optional columns: seed, hd95_source, hd95_tta.

    Dice values must be percentages (0..100). If HD95 is supplied, both
    source and TTA values must be present for every row and share one
    explicitly documented metric definition / unit.
    """
    if dice_neutral_band < 0 or hd95_neutral_band < 0:
        raise ValueError("Neutral bands must be non-negative")

    grouped: dict[str, list[dict[str, object]]] = defaultdict(list)
    seen: set[tuple[str, str]] = set()
    all_rows: list[dict[str, object]] = []
    hd95_presence: list[bool] = []
    metric_bases: set[str] = set()
    metric_basis_presence: list[bool] = []

    for line_number, row in enumerate(rows, start=2):
        missing = [key for key in _REQUIRED if key not in row]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        case_id = str(row.get("case_id", "")).strip()
        if not case_id:
            raise ValueError(f"Empty case_id at input row {line_number}")
        seed = str(row.get("seed", "0")).strip() or "0"
        metric_basis = str(row.get("metric_basis", "")).strip()
        metric_basis_presence.append(bool(metric_basis))
        if metric_basis:
            metric_bases.add(metric_basis)
        key = (case_id, seed)
        if key in seen:
            raise ValueError(f"Duplicate case_id/seed pair: {case_id!r}/{seed!r}")
        seen.add(key)

        dice_source = _number(row.get("dice_source"), "dice_source")
        dice_tta = _number(row.get("dice_tta"), "dice_tta")
        assert dice_source is not None and dice_tta is not None
        if not (0.0 <= dice_source <= 100.0 and 0.0 <= dice_tta <= 100.0):
            raise ValueError(
                "Dice values must be percentages in [0, 100]; "
                "convert fractions to percentages explicitly before analysis"
            )

        hd95_source = _number(row.get("hd95_source"), "hd95_source", allow_empty=True)
        hd95_tta = _number(row.get("hd95_tta"), "hd95_tta", allow_empty=True)
        if (hd95_source is None) != (hd95_tta is None):
            raise ValueError("hd95_source and hd95_tta must both be present or both be empty")
        if hd95_source is not None and (hd95_source < 0 or hd95_tta < 0):
            raise ValueError("HD95 values must be non-negative")
        hd95_presence.append(hd95_source is not None)

        item: dict[str, object] = {
            "case_id": case_id,
            "seed": seed,
            "dice_source": dice_source,
            "dice_tta": dice_tta,
            "delta_dice": dice_tta - dice_source,
            "hd95_source": hd95_source,
            "hd95_tta": hd95_tta,
            "delta_hd95": (hd95_tta - hd95_source) if hd95_source is not None else None,
        }
        all_rows.append(item)
        grouped[case_id].append(item)

    if not all_rows:
        raise ValueError("No per-case rows were supplied")
    if any(hd95_presence) and not all(hd95_presence):
        raise ValueError("HD95 must be supplied for every row or omitted for every row")
    if any(metric_basis_presence) and not all(metric_basis_presence):
        raise ValueError("metric_basis must be supplied for every row or omitted for every row")
    if len(metric_bases) > 1:
        raise ValueError(
            f"Cannot mix metric_basis values in one analysis: {sorted(metric_bases)}"
        )

    case_effects: list[dict[str, object]] = []
    for case_id in sorted(grouped):
        items = grouped[case_id]
        dice_source_values = [float(x["dice_source"]) for x in items]
        if any(
            not math.isclose(value, dice_source_values[0], rel_tol=1e-9, abs_tol=1e-9)
            for value in dice_source_values[1:]
        ):
            raise ValueError(
                f"Source-only Dice must be identical across seeds for case {case_id!r}"
            )
        dice_tta_values = [float(x["dice_tta"]) for x in items]
        delta_dice_values = [float(x["delta_dice"]) for x in items]
        effect: dict[str, object] = {
            "case_id": case_id,
            "n_seeds": len(items),
            "dice_source_mean": mean(dice_source_values),
            "dice_tta_mean": mean(dice_tta_values),
            "delta_dice_mean": mean(delta_dice_values),
            "dice_effect": _classify_dice(mean(delta_dice_values), dice_neutral_band),
        }
        if hd95_presence and hd95_presence[0]:
            hs = [float(x["hd95_source"]) for x in items]
            if any(
                not math.isclose(value, hs[0], rel_tol=1e-9, abs_tol=1e-9)
                for value in hs[1:]
            ):
                raise ValueError(
                    f"Source-only HD95 must be identical across seeds for case {case_id!r}"
                )
            ht = [float(x["hd95_tta"]) for x in items]
            dh = [float(x["delta_hd95"]) for x in items]
            effect.update({
                "hd95_source_mean": mean(hs),
                "hd95_tta_mean": mean(ht),
                "delta_hd95_mean": mean(dh),
                "hd95_effect": _classify_hd95(mean(dh), hd95_neutral_band),
            })
        case_effects.append(effect)

    row_dice_deltas = [float(x["delta_dice"]) for x in all_rows]
    case_dice_deltas = [float(x["delta_dice_mean"]) for x in case_effects]
    summary: dict[str, object] = {
        "n_case_seed_rows": len(all_rows),
        "n_cases": len(case_effects),
        "seeds": sorted({str(x["seed"]) for x in all_rows}),
        "dice_scale": "percent",
        "metric_basis": next(iter(metric_bases)) if metric_bases else "unspecified",
        "dice_neutral_band": dice_neutral_band,
        "case_level": {
            "source_dice_mean": mean(float(x["dice_source_mean"]) for x in case_effects),
            "tta_dice_mean": mean(float(x["dice_tta_mean"]) for x in case_effects),
            "delta_dice_mean": mean(case_dice_deltas),
            "delta_dice_sd_population": _std_or_none(case_dice_deltas),
            "classification": _rates([str(x["dice_effect"]) for x in case_effects]),
        },
        "case_seed_level": {
            "delta_dice_mean": mean(row_dice_deltas),
            "delta_dice_sd_population": _std_or_none(row_dice_deltas),
            "classification": _rates([
                _classify_dice(float(x["delta_dice"]), dice_neutral_band) for x in all_rows
            ]),
        },
        "hd95_metric_definition": "caller-supplied; must be identical for source and TTA",
    }
    if hd95_presence and hd95_presence[0]:
        case_hd95_deltas = [float(x["delta_hd95_mean"]) for x in case_effects]
        summary["hd95_neutral_band"] = hd95_neutral_band
        summary["case_level"]["source_hd95_mean"] = mean(float(x["hd95_source_mean"]) for x in case_effects)
        summary["case_level"]["tta_hd95_mean"] = mean(float(x["hd95_tta_mean"]) for x in case_effects)
        summary["case_level"]["delta_hd95_mean"] = mean(case_hd95_deltas)
        summary["case_level"]["hd95_classification"] = _rates([
            str(x["hd95_effect"]) for x in case_effects
        ])
    return case_effects, summary


def analyze_csv(
    input_csv: str | Path,
    output_dir: str | Path,
    *,
    dice_neutral_band: float = 0.0,
    hd95_neutral_band: float = 0.0,
) -> dict[str, object]:
    input_path = Path(input_csv)
    output_path = Path(output_dir)
    with input_path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Input CSV has no header")
        effects, summary = analyze_rows(
            reader,
            dice_neutral_band=dice_neutral_band,
            hd95_neutral_band=hd95_neutral_band,
        )

    output_path.mkdir(parents=True, exist_ok=True)
    case_csv = output_path / "case_effects.csv"
    fields = list(effects[0].keys())
    with case_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(effects)
    (output_path / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return summary
