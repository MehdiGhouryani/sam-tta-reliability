# Data protocol

## Datasets in the existing project

| Dataset | Modality | Existing method | Current role |
|---|---|---|---|
| CVC-ColonDB | Endoscopy | SAM-TTA | Primary feasibility candidate |
| Pancreas | MRI | SAM-TTA | Prior evidence / secondary validation candidate |
| FHPsAOP | Fetal ultrasound | EviATTA | Prior experiment; protocol audit required |
| REFUGE | Fundus | EviATTA | Prior experiment; protocol audit required |

No new dataset is planned for the initial study.

## Data governance

- Do not add image data, masks, patient identifiers, clinical metadata, or model checkpoints to Git.
- Keep data roots local and out of tracked configuration files.
- Record dataset version, source URL, license / terms, file counts, split manifest hash, and preprocessing version.
- Confirm that use and redistribution of derived artifacts comply with each dataset's terms.
- Store only aggregate metrics, non-identifying run metadata, and small figures in this repository.

## Leakage rules

### Prompt provenance

The final test prompt must be generated without access to the test ground-truth mask. For each prompt type, record:
- source of the prompt;
- algorithm and parameters;
- whether any human annotation is used;
- whether the source can access a test label or a label-derived artifact.

A box computed from the target mask is a GT-derived prompt and is not permitted for the strict test defined in this project.

### Evaluator and calibration splits

Use three disjoint partitions:
1. evaluator training;
2. calibration / threshold selection;
3. final test.

Split at patient, volume, or acquisition-group level. If a dataset provides only image-level IDs, first investigate whether multiple images can come from the same subject or sequence. If that cannot be resolved, record the limitation and avoid overstating independence.

### Test isolation

Final-test labels may be used only once the controller, feature set, calibration procedure, thresholds, and analysis plan are frozen. They must not be used for:
- evaluator training;
- feature selection;
- hyperparameter tuning;
- threshold selection;
- checkpoint selection;
- prompt generation;
- online update acceptance / rejection.

## Dataset-specific audit notes

### CVC-ColonDB

The archived notebook stages 266 official pairs from a larger local mirror (380 images and 380 masks). It uses a box prompt. The box-generation path must be traced to determine whether the box is independent of the ground-truth mask. Until then, CVC is a candidate, not an approved strict-test protocol.

### Pancreas MRI

The archived notebook uses a CSV-defined stream and reports 1,000 cases. Determine whether rows correspond to independent patients / volumes or correlated slices. Split at volume / patient level if identifiers permit. The archived notebook also reports shuffled and CSV-order stream behavior; order must be frozen for paired comparison.

### FHPsAOP

The archived audit reports 2,800 / 400 / 800 train / validation / test images and duplicate-image groups, including groups crossing splits. Deduplicate or group linked images before creating evaluator / calibration / final-test partitions. The existing EviATTA code uses GT-derived boxes and annotated GT pixels; it is not directly reusable for the strict unlabeled test.

### REFUGE

The archived inventory contains 800 images across two camera domains. Confirm official train / validation / test definitions and patient-level identity constraints. Audit the existing GT-derived prompt path before reuse.

## Required manifest fields

Every experiment manifest should include:
- dataset name, release / source, license reference;
- sample IDs or a privacy-safe stable hash;
- patient / volume / acquisition group ID where permitted;
- split assignment;
- image and mask checksums where feasible;
- prompt provenance and prompt-generation version;
- preprocessing / geometry version;
- source model and checkpoint fingerprint;
- stream order and random seed.
