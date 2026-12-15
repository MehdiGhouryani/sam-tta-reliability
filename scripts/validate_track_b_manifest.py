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
        help="Optional root used to verify referenced image files",
    )
    parser.add_argument(
        "--verify-image-size",
        action="store_true",
        help="Read images with OpenCV and compare dimensions to the manifest",
    )
    args = parser.parse_args()

    if args.verify_image_size and args.image_root is None:
        parser.error("--verify-image-size requires --image-root")

    cases = load_unlabeled_manifest(args.manifest)
    root = args.image_root.resolve() if args.image_root is not None else None
    missing = []
    mismatched = []
    if root is not None:
        for case in cases:
            image_path = (root / case.image).resolve()
            try:
                image_path.relative_to(root)
            except ValueError:
                raise SystemExit(f"image path escapes image root: {case.case_id}")
            if not image_path.is_file():
                missing.append(case.case_id)
                continue
            if args.verify_image_size:
                try:
                    import cv2
                except ImportError as exc:
                    raise SystemExit("--verify-image-size requires OpenCV") from exc
                image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
                if image is None:
                    missing.append(case.case_id)
                    continue
                height, width = image.shape[:2]
                if (width, height) != case.image_size:
                    mismatched.append(case.case_id)

    if missing:
        raise SystemExit(f"missing or unreadable image files for {len(missing)} cases")
    if mismatched:
        raise SystemExit(f"image dimensions mismatch for {len(mismatched)} cases")

    report = {
        "cases": len(cases),
        "groups": len({case.group_id for case in cases}),
        "prompt_kinds": dict(Counter(case.prompt.kind for case in cases)),
        "prompt_sources": dict(Counter(case.prompt.source for case in cases)),
        "image_paths_checked": root is not None,
        "image_sizes_checked": args.verify_image_size,
        "status": "valid",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
