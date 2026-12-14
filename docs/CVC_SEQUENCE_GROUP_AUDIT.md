# CVC-ColonDB video-sequence grouping audit

**Status: all 266 selected frames mapped to documented video-sequence groups. Patient identity is not separately verified.**

## Evidence

The CVC-ColonDB dataset README states that the collection consists of frames from 15 different video studies and provides an inclusive frame-number-to-sequence table. The archived SAM-TTA source mapping contains numeric filenames from the 380-image CVC-ColonDB release; the source inventory records 380 images and 380 masks, all at 500 × 574 pixels. Every one of the 266 official SAM-TTA list frame IDs falls inside one of the published ranges.

- Dataset README with frame-to-sequence table: https://github.com/doshi-parth/Bag-of-Visual-Words-CVC_ColonDB/blob/master/README.txt.txt
- Independent dataset description: https://www.wjgnet.com/1007-9327/tables/v27/i38/6399.htm
- The README states 15 video studies and maps frame numbers 1–380 to sequence IDs 1–15 (the numeric sequence IDs are not in sorted order in the range table).

This is stronger than inferring groups from numeric proximity: the sequence assignment uses the dataset's published frame-range mapping. It is video-sequence grouping; do not silently rename it patient ID. The original dataset description calls these 15 different video studies, but we have not obtained a separate patient manifest.

## Mapping of the 266 official SAM-TTA cases

| Sequence ID | Cases in official 266-row list |
|---:|---:|
| 1 | 23 |
| 2 | 12 |
| 3 | 15 |
| 4 | 15 |
| 5 | 14 |
| 6 | 38 |
| 7 | 6 |
| 8 | 15 |
| 9 | 32 |
| 10 | 4 |
| 11 | 39 |
| 12 | 14 |
| 13 | 14 |
| 14 | 8 |
| 15 | 17 |
| **Total** | **266** |

All 15 sequence groups are represented. The smallest group has 4 selected frames and the largest has 39. The 15 sequences, not the 266 frames, are the independent grouping units for a sequence-disjoint split.

The machine-readable per-case export now includes `sequence_id`:
- [Per-case effects with sequence IDs](../results/cvc_colondb_case_effects.csv)
- [Sequence-level outcome summary](../results/cvc_sequence_group_summary.csv)
- [Grouping auditor](../scripts/audit_cvc_grouping.py)

## Why the final split is not frozen yet

The group metadata problem is resolved for this release, but the current 266-case output has already been used for exploratory analysis of per-case Dice changes and adaptation-loss signals across all 15 sequences. Therefore, no subset of these 266 cases can now be described as an untouched confirmatory test set.

Use the current CVC output as **exploratory development evidence**. A group-disjoint 9/3/3 or similar split can still support exploratory development / cross-validation, but must not be presented as an untouched final test after this full-cohort analysis. For a confirmatory five-arm result, use an untouched dataset / split (REFUGE is the next candidate, subject to its own grouping and prompt audit), or explicitly label any CVC grouped-CV result as exploratory.

## Duplicate-content findings by sequence

The exact image duplicates are all within their documented sequence groups, so a sequence-disjoint split would keep them together. The two identical-image / different-mask cases are:

- Frames 108 and 139, both sequence 6.
- Frames 276 and 289, both sequence 15.

They require visual annotation review or a pre-specified sensitivity analysis. Do not silently choose one mask. Exact duplicate pairs must remain in the same group and must not inflate the independent sample count.

## Required use in evaluation

1. Use `sequence_id` as the split / bootstrap cluster.
2. Keep all frames from one sequence in exactly one partition.
3. Keep exact duplicate images and masks together (sequence grouping already does this for the observed duplicates).
4. Report the number of sequences and per-sequence sample counts, not only image counts.
5. Do not call the groups patient IDs unless patient-level provenance is independently documented.
6. Because the full 266-case label set has been explored, use CVC for development / pilot reporting and reserve a separate untouched dataset for confirmatory claims.
