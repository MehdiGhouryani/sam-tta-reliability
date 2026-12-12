#!/usr/bin/env python3
"""Summarize paired source-SAM and SAM-TTA per-case metrics."""
from __future__ import annotations

import argparse
import json

from samtta_reliability.analysis import analyze_csv


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV with one row per case and seed")
    parser.add_argument("--output-dir", required=True, help="Directory for case_effects.csv and summary.json")
    parser.add_argument(
        "--dice-neutral-band",
        type=float,
        default=0.0,
        help="Absolute Dice-delta band treated as neutral (Dice is in percentage points)",
    )
    parser.add_argument(
        "--hd95-neutral-band",
        type=float,
        default=0.0,
        help="Absolute HD95-delta band treated as neutral (same unit as input HD95)",
    )
    args = parser.parse_args()
    summary = analyze_csv(
        args.input,
        args.output_dir,
        dice_neutral_band=args.dice_neutral_band,
        hd95_neutral_band=args.hd95_neutral_band,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
