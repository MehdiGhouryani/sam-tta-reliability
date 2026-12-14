#!/usr/bin/env python3
"""Audit whether the archived CVC source mapping contains usable sequence groups.

This tool deliberately does NOT infer patient/video IDs from numeric frame IDs
or arbitrary directory names. It reports candidate path structure for manual
verification against the dataset's source documentation.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import PurePosixPath
from typing import Any


REQUIRED_COLUMNS = {
    "frame_id",
    "kind",
    "source_relative_path",
    "staged_relative_path",
    "source_sha256",
}


def _read_mapping(path: str) -> list[dict[str, str]]:
    with open(path, "r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - fields
        if missing:
            raise ValueError(f"mapping CSV is missing columns: {sorted(missing)}")
        rows = list(reader)
    if not rows:
        raise ValueError("mapping CSV contains no rows")
    return rows


def _normalise_relative_path(value: str) -> str:
    path = value.strip().replace("\\", "/")
    parsed = PurePosixPath(path)
    if not path or parsed.is_absolute() or ".." in parsed.parts:
        raise ValueError(f"unsafe or empty source_relative_path: {value!r}")
    return str(parsed)


def audit_mapping(
    mapping_csv: str,
    *,
    expected_pairs: int = 266,
) -> dict[str, Any]:
    rows = _read_mapping(mapping_csv)
    by_kind: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        kind = row["kind"].strip().lower()
        if kind not in {"image", "mask"}:
            raise ValueError(f"unexpected kind value: {row['kind']!r}")
        by_kind[kind].append(row)

    images, masks = by_kind["image"], by_kind["mask"]
    if len(images) != len(masks):
        raise ValueError(
            f"image/mask row counts differ: {len(images)} images vs {len(masks)} masks"
        )
    if expected_pairs and len(images) != expected_pairs:
        raise ValueError(
            f"expected {expected_pairs} pairs, found {len(images)}"
        )

    def index(rows_for_kind: list[dict[str, str]], kind: str):
        result: dict[str, dict[str, str]] = {}
        for row in rows_for_kind:
            frame_id = row["frame_id"].strip()
            if not frame_id:
                raise ValueError(f"{kind} row has an empty frame_id")
            if frame_id in result:
                raise ValueError(f"duplicate {kind} frame_id: {frame_id!r}")
            row["_normalised_source_path"] = _normalise_relative_path(
                row["source_relative_path"]
            )
            result[frame_id] = row
        return result

    image_index = index(images, "image")
    mask_index = index(masks, "mask")
    if set(image_index) != set(mask_index):
        missing_masks = sorted(set(image_index) - set(mask_index))
        missing_images = sorted(set(mask_index) - set(image_index))
        raise ValueError(
            "image/mask frame IDs do not align: "
            f"missing_masks={missing_masks[:8]}, missing_images={missing_images[:8]}"
        )

    parent_counts = Counter()
    image_hash_to_frames: dict[str, list[str]] = defaultdict(list)
    mask_hash_to_frames: dict[str, list[str]] = defaultdict(list)
    pair_hash_to_frames: dict[str, list[str]] = defaultdict(list)
    image_hash_to_mask_hashes: dict[str, dict[str, list[str]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for frame_id, row in image_index.items():
        parent = str(PurePosixPath(row["_normalised_source_path"]).parent)
        parent_counts[parent] += 1
        image_digest = row["source_sha256"].strip().lower()
        mask_digest = mask_index[frame_id]["source_sha256"].strip().lower()
        if image_digest:
            image_hash_to_frames[image_digest].append(frame_id)
            image_hash_to_mask_hashes[image_digest][mask_digest].append(frame_id)
        if mask_digest:
            mask_hash_to_frames[mask_digest].append(frame_id)
        if image_digest and mask_digest:
            pair_hash_to_frames[f"{image_digest}|{mask_digest}"].append(frame_id)

    duplicate_image_hashes = {
        digest: sorted(frame_ids)
        for digest, frame_ids in image_hash_to_frames.items()
        if len(frame_ids) > 1
    }
    duplicate_mask_hashes = {
        digest: sorted(frame_ids)
        for digest, frame_ids in mask_hash_to_frames.items()
        if len(frame_ids) > 1
    }
    duplicate_image_mask_pairs = {
        digest: sorted(frame_ids)
        for digest, frame_ids in pair_hash_to_frames.items()
        if len(frame_ids) > 1
    }
    same_image_different_masks = {
        image_digest: {
            mask_digest: sorted(frame_ids)
            for mask_digest, frame_ids in mask_groups.items()
        }
        for image_digest, mask_groups in image_hash_to_mask_hashes.items()
        if len(mask_groups) > 1
    }

    if len(parent_counts) == 1 and next(iter(parent_counts)) == ".":
        grouping_status = "no_sequence_metadata_in_source_paths"
        interpretation = (
            "All source images are in one flat directory. Numeric frame IDs "
            "are identifiers only; they are not verified patient/video groups."
        )
    elif len(parent_counts) == 1:
        grouping_status = "single_directory_requires_source_metadata"
        interpretation = (
            "A single parent directory is present. Its name is not sufficient "
            "evidence of patient/video grouping."
        )
    else:
        grouping_status = "candidate_directories_require_verification"
        interpretation = (
            "Multiple parent directories are present. They are candidate "
            "grouping hints only and must be verified against dataset provenance."
        )

    return {
        "dataset": "CVC-ColonDB",
        "expected_pairs": expected_pairs,
        "n_image_rows": len(images),
        "n_mask_rows": len(masks),
        "n_unique_frame_ids": len(image_index),
        "n_unique_image_source_paths": len({
            row["_normalised_source_path"] for row in images
        }),
        "n_candidate_parent_directories": len(parent_counts),
        "candidate_parent_directory_counts": dict(sorted(parent_counts.items())),
        "n_unique_image_hashes": len(image_hash_to_frames),
        "n_exact_duplicate_image_hash_groups": len(duplicate_image_hashes),
        "exact_duplicate_image_hash_groups": duplicate_image_hashes,
        "n_unique_mask_hashes": len(mask_hash_to_frames),
        "n_exact_duplicate_mask_hash_groups": len(duplicate_mask_hashes),
        "exact_duplicate_mask_hash_groups": duplicate_mask_hashes,
        "n_unique_image_mask_pair_hashes": len(pair_hash_to_frames),
        "n_exact_duplicate_image_mask_pair_groups": len(duplicate_image_mask_pairs),
        "exact_duplicate_image_mask_pair_groups": duplicate_image_mask_pairs,
        "n_same_image_different_mask_groups": len(same_image_different_masks),
        "same_image_different_mask_groups": same_image_different_masks,
        "frame_id_is_patient_or_video_id": False,
        "sequence_group_ids_verified": False,
        "grouping_status": grouping_status,
        "interpretation": interpretation,
        "split_ready_for_patient_or_video_disjoint_train_calibration_test": False,
        "required_next_step": (
            "Obtain a documented frame-to-sequence/patient mapping for this exact "
            "CVC-ColonDB release, verify it manually, then freeze group-disjoint "
            "Train/Calibration/Test assignments."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping", required=True, help="cvc_source_mapping.csv")
    parser.add_argument("--output", required=True, help="JSON audit report path")
    parser.add_argument("--expected-pairs", type=int, default=266)
    args = parser.parse_args()

    report = audit_mapping(args.mapping, expected_pairs=args.expected_pairs)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(
        f"{report['grouping_status']}: "
        f"{report['n_unique_frame_ids']} frame IDs, "
        f"{report['n_candidate_parent_directories']} candidate directories; "
        f"group-disjoint split ready={report['split_ready_for_patient_or_video_disjoint_train_calibration_test']}"
    )


if __name__ == "__main__":
    main()
