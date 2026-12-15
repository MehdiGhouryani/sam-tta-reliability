#!/usr/bin/env python3
"""Validate a prompt-independent Track B JSONL manifest."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from samtta_reliability.inference import load_unlabeled_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="Track B JSONL manifest")
    parser.add_argument(
        "--image-root",
        type=Path,
        help="Optional root used to verify that referenced image files exist",
    )
    args = parser.parse_args()

    cases = load_unlabeled_manifest(args.manifest)
    missing = []
    if args.image_root is not None:
        for case in cases:
            image_path = Path(case.image)
            if not image_path.is_absolute():
                image_path = args.image_root / image_path
            if not image_path.is_file():
                missing.append(case.case_id)
        if missing:
            raise SystemExit(f"missing image files for {len(missing)} cases")

    report = {
        "cases": len(cases),
        "groups": len({case.group_id for case in cases}),
        "prompt_kinds": dict(Counter(case.prompt.kind for case in cases)),
        "prompt_sources": dict(Counter(case.prompt.source for case in cases)),
        "image_paths_checked": args.image_root is not None,
        "status": "valid",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
