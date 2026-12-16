# Data protocol

> Protocol reference only. Live status and execution order are maintained in the [project roadmap](ROADMAP.md).

## Datasets in the existing project

| Dataset | Modality | Existing method | Current role |
|---|---|---|---|
| CVC-ColonDB | Endoscopy | SAM-TTA | Track A oracle-box exploratory baseline; 15 video groups mapped and explored; Track B prompt source not frozen |
| Pancreas | MRI | SAM-TTA | Prior evidence / secondary validation candidate |
| FHPsAOP | Fetal ultrasound | EviATTA | Prior experiment; prompt / annotation protocol audit required |
| REFUGE | Fundus | EviATTA | Prior experiment; prompt / annotation protocol audit required |

No new dataset is planned for the initial study.

## Data governance

- Do not add image data, masks, patient identifiers, clinical metadata, or model checkpoints to Git.
- Keep data roots local and out of tracked configuration files.
- Record dataset version, source URL, license / terms, file counts, split manifest hash, and preprocessing version.
- Confirm that use and redistribution of derived artifacts comply with each dataset's terms.
- Store only aggregate metrics, non-identifying run metadata, and small figures in this repository.

## Two distinct prompt tracks

### Track A — paper-faithful oracle-box protocol

The official SAM-TTA paper and its pinned CVC loader derive bounding boxes from ground-truth masks. The archived CVC notebook reproduces this protocol. It is useful for controlled comparison with the published table and for measuring reliability conditional on a perfect target-location prompt.

- Label every result `oracle_box`.
- Do not describe this track as fully annotation-free end-to-end inference.
- All compared methods must receive the same oracle boxes.
- The controller's online features and accept / reject decision must not inspect the mask behind the box.
- Ground truth may be used for offline metric scoring and for permitted evaluator / calibration development under disjoint splits.

### Track B — prompt-independent / deployment-oriented protocol

This track must generate prompts without the test ground-truth mask. The prompt source must be frozen and documented before final testing.

Potential sources include:
- a clinician / user-supplied point or box, if the intended application explicitly assumes human prompting;
- an image-only proposal / SAM self-prompt pipeline with a deterministic target-selection policy.

The current upstream `point` mode is not prompt-independent: it derives points from `gt_masks`. Changing `box` to `point` therefore does not fix the leakage. PATS (Prompt-Adaptive Test-Time Segmentation) is a relevant SAM-based prompt-generation direction to inspect before selecting this protocol.

All methods in Track B must use the same prompt source, target-selection rule, and prompt-generation version. Do not compare Track A and Track B scores as if they were one benchmark.

## Leakage rules

### Controller features and decisions

For both tracks, the controller must not read the target mask for:
- feature extraction;
- adaptation acceptance / rejection;
- calibration at deployment;
- threshold selection on the final test;
- checkpoint / model selection;
- online updates or rollback decisions.

For Track A only, the oracle box is an explicit experimental input shared by all methods. It must be recorded as such and must not be silently represented as a non-oracle prompt.

### Evaluator and calibration splits

Use three logically disjoint partitions:
1. evaluator training;
2. calibration / threshold selection;
3. final test.

Split at patient, volume, procedure, video, or acquisition-group level wherever identifiers permit. Image-level random splits are not sufficient when multiple frames may come from one patient or procedure.

If a dataset lacks usable grouping identifiers, document the limitation and avoid overstating statistical independence.

### Test isolation

Final-test labels may be used only for the final offline evaluation. They must not be used for evaluator training, feature selection, hyperparameter tuning, threshold selection, checkpoint selection, prompt generation in Track B, or online accept / reject decisions.

## Dataset-specific audit notes

### CVC-ColonDB

The archived notebook stages 266 official pairs from a larger local mirror (380 images and 380 masks). Its `box` prompts are derived from the ground-truth masks by the official `ISIC_test.py` loader at commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f`. The paper explicitly specifies oracle boxes. Thus CVC is approved for the paper-faithful oracle-box track, not yet for Track B.

All 266 selected frames are mapped to 15 documented video sequences. Use `sequence_id` as the strongest verified grouping unit; patient / procedure identity is not independently verified. All 15 groups have already been explored, so CVC is development-only, not an untouched confirmatory set. See [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).

### Pancreas MRI

The archived notebook uses a CSV-defined stream and reports 1,000 cases. Determine whether rows correspond to independent patients / volumes or correlated slices. Split at volume / patient level if identifiers permit. Freeze the stream order for paired comparisons.

### FHPsAOP

The archived audit reports 2,800 / 400 / 800 train / validation / test images and duplicate-image groups, including groups crossing splits. Deduplicate or group linked images before new evaluator / calibration / final-test partitions. Existing EviATTA uses GT-derived boxes and annotated GT pixels; it is not directly reusable for strict unlabeled-prompt TTA.

### REFUGE

The archived inventory contains 800 images across two camera domains. Confirm official train / validation / test definitions and patient-level identity constraints. Audit the existing GT-derived prompt path before reuse.

## Required manifest fields

Every experiment manifest should include:
- dataset name, release / source, license reference;
- sample IDs or a privacy-safe stable hash;
- patient / volume / procedure / acquisition group ID where permitted;
- split assignment;
- image and mask checksums where feasible;
- prompt source, prompt provenance, and prompt-generation version;
- oracle-prompt flag;
- preprocessing / geometry version;
- source model and checkpoint fingerprint;
- stream order and random seed.
