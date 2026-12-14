#!/usr/bin/env python3
"""Audit CVC-ColonDB pairs, exact duplicates, and documented video sequences.

Sequence IDs are assigned from the frame-number ranges published in the
CVC-ColonDB dataset README. This is video-sequence grouping, not a claim that
a sequence ID is a verified patient identifier.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import PurePosixPath
from typing import Any

REQUIRED_COLUMNS = {
    "frame_id", "kind", "source_relative_path",
    "staged_relative_path", "source_sha256",
}
SEQUENCE_RANGES = (
    (1, 38, 1), (39, 60, 2), (61, 76, 3), (77, 97, 5),
    (98, 148, 6), (149, 155, 7), (156, 203, 9), (204, 208, 10),
    (209, 263, 11), (264, 273, 14), (274, 300, 15),
    (301, 320, 4), (321, 340, 8), (341, 360, 12), (361, 380, 13),
)
SEQUENCE_SOURCE = (
    "https://github.com/doshi-parth/Bag-of-Visual-Words-CVC_ColonDB/"
    "blob/master/README.txt.txt"
)


def sequence_for_frame_id(frame_id: str | int) -> int | None:
    try:
        frame = int(frame_id)
    except (TypeError, ValueError):
        return None
    for lower, upper, sequence_id in SEQUENCE_RANGES:
        if lower <= frame <= upper:
            return sequence_id
    return None


def _read_mapping(path: str) -> list[dict[str, str]]:
    with open(path, "r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"mapping CSV is missing columns: {sorted(missing)}")
        rows = list(reader)
    if not rows:
        raise ValueError("mapping CSV contains no rows")
    return rows


def _safe_relative_path(value: str) -> str:
    path = value.strip().replace("\\", "/")
    parsed = PurePosixPath(path)
    if not path or parsed.is_absolute() or ".." in parsed.parts:
        raise ValueError(f"unsafe or empty source_relative_path: {value!r}")
    return str(parsed)


def audit_mapping(mapping_csv: str, *, expected_pairs: int = 266) -> dict[str, Any]:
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
        raise ValueError(f"expected {expected_pairs} pairs, found {len(images)}")

    def index(rows_for_kind: list[dict[str, str]], kind: str):
        result: dict[str, dict[str, str]] = {}
        for row in rows_for_kind:
            frame_id = row["frame_id"].strip()
            if not frame_id:
                raise ValueError(f"{kind} row has an empty frame_id")
            if frame_id in result:
                raise ValueError(f"duplicate {kind} frame_id: {frame_id!r}")
            row["_normalised_source_path"] = _safe_relative_path(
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
    sequence_counts: Counter[int] = Counter()
    unmapped_frame_ids: list[str] = []
    frame_to_sequence: dict[str, int] = {}

    for frame_id, image_row in image_index.items():
        parent_counts[str(PurePosixPath(image_row["_normalised_source_path"]).parent)] += 1
        image_hash = image_row["source_sha256"].strip().lower()
        mask_hash = mask_index[frame_id]["source_sha256"].strip().lower()
        if image_hash:
            image_hash_to_frames[image_hash].append(frame_id)
            image_hash_to_mask_hashes[image_hash][mask_hash].append(frame_id)
        if mask_hash:
            mask_hash_to_frames[mask_hash].append(frame_id)
        if image_hash and mask_hash:
            pair_hash_to_frames[f"{image_hash}|{mask_hash}"].append(frame_id)

        sequence_id = sequence_for_frame_id(frame_id)
        if sequence_id is None:
            unmapped_frame_ids.append(frame_id)
        else:
            frame_to_sequence[frame_id] = sequence_id
            sequence_counts[sequence_id] += 1

    duplicate_image_hashes = {
        digest: sorted(ids) for digest, ids in image_hash_to_frames.items() if len(ids) > 1
    }
    duplicate_mask_hashes = {
        digest: sorted(ids) for digest, ids in mask_hash_to_frames.items() if len(ids) > 1
    }
    duplicate_pairs = {
        digest: sorted(ids) for digest, ids in pair_hash_to_frames.items() if len(ids) > 1
    }
    same_image_different_masks = {
        image_digest: {
            mask_digest: sorted(ids) for mask_digest, ids in mask_groups.items()
        }
        for image_digest, mask_groups in image_hash_to_mask_hashes.items()
        if len(mask_groups) > 1
    }
    cross_sequence_duplicate_images = {}
    for digest, frame_ids in duplicate_image_hashes.items():
        seqs = sorted({
            frame_to_sequence[x] for x in frame_ids if x in frame_to_sequence
        })
        if len(seqs) > 1:
            cross_sequence_duplicate_images[digest] = {
                "frame_ids": frame_ids, "sequence_ids": seqs
            }

    all_mapped = not unmapped_frame_ids and len(frame_to_sequence) == len(image_index)
    return {
        "dataset": "CVC-ColonDB",
        "expected_pairs": expected_pairs,
        "n_image_rows": len(images),
        "n_mask_rows": len(masks),
        "n_unique_frame_ids": len(image_index),
        "n_candidate_parent_directories": len(parent_counts),
        "candidate_parent_directory_counts": dict(sorted(parent_counts.items())),
        "sequence_mapping_source": SEQUENCE_SOURCE,
        "sequence_mapping_method": "published inclusive frame-number ranges to 15 video studies",
        "sequence_group_ids_verified": all_mapped,
        "patient_ids_verified": False,
        "n_sequence_groups": len(sequence_counts),
        "sequence_group_counts": dict(sorted(sequence_counts.items())),
        "unmapped_frame_ids": sorted(unmapped_frame_ids, key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else x)),
        "n_unique_image_hashes": len(image_hash_to_frames),
        "n_exact_duplicate_image_hash_groups": len(duplicate_image_hashes),
        "exact_duplicate_image_hash_groups": duplicate_image_hashes,
        "n_unique_mask_hashes": len(mask_hash_to_frames),
        "n_exact_duplicate_mask_hash_groups": len(duplicate_mask_hashes),
        "exact_duplicate_mask_hash_groups": duplicate_mask_hashes,
        "n_unique_image_mask_pair_hashes": len(pair_hash_to_frames),
        "n_exact_duplicate_image_mask_pair_groups": len(duplicate_pairs),
        "exact_duplicate_image_mask_pair_groups": duplicate_pairs,
        "n_same_image_different_mask_groups": len(same_image_different_masks),
        "same_image_different_mask_groups": same_image_different_masks,
        "cross_sequence_duplicate_image_groups": cross_sequence_duplicate_images,
        "split_ready_for_video_sequence_disjoint_train_calibration_test": all_mapped,
        "interpretation": (
            "Every selected numeric frame ID maps to one documented CVC video sequence. "
            "Use sequence_id as the grouping unit; do not call it a patient ID without "
            "independent patient-level provenance. Fifteen groups are a small effective "
            "sample for three-way train/calibration/test evaluation."
            if all_mapped else
            "Some frame IDs do not map to the documented CVC sequence ranges; resolve "
            "the release/version mismatch before splitting."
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
        f"mapped={report['sequence_group_ids_verified']}; "
        f"groups={report['n_sequence_groups']}; "
        f"counts={report['sequence_group_counts']}; "
        f"video-group split ready={report['split_ready_for_video_sequence_disjoint_train_calibration_test']}"
    )


if __name__ == "__main__":
    main()
