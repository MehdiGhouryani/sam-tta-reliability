# Prediction-fragmentation baseline

## Purpose

Implement a transparent signal extractor for source-versus-adapted binary masks before training a learned evaluator. This is required because prediction fragmentation is the closest existing prior-art signal for per-case TTA reliability.

Implementation: `src/samtta_reliability/fragmentation.py`; scalar online feature assembly: `src/samtta_reliability/features.py`.

## Prediction-only signals

Given source mask (M_0) and adapted mask (M_k), define disagreement (D_k = M_0 \ne M_k). The extractor reports:

- disagreement ratio `delta = |D_k| / |Omega|`;
- raw connected-component count and count after a minimum-area filter;
- mean, maximum, and total retained component area;
- optional mean binary predictive entropy over disagreement pixels;
- when a previous step is supplied, `delta_delta` and `delta_n_components`.

These signals use only the source / adapted masks and optional adapted foreground probabilities. They do not read ground truth.

## Relation to the COQR paper

The related preprint defines a per-step signal family:

`s_k = (n_k, delta_n_k, delta_k, delta_delta_k, mean_entropy_on_disagreement)`

where:
- `n_k` is the number of disagreement connected components;
- `delta_k` is the disagreement ratio;
- `delta_n_k` and `delta_delta_k` are step-to-step changes;
- mean entropy is calculated on disagreement voxels.

Its HA evaluation uses a minimum region area of 16 voxels for medical images. The main COQR router scores a case after one adaptation step, fits cut-points on a labeled holdout, and routes it to rollback / curtailed / less restricted actions. The paper's medical implementation uses fixed depths per bucket (M&Ms: depth 3 or depth 2 with 0.5 shrink; prostate: depth 1 or 1); its appendix notes that a medical stop-condition branch is vacuous due to indexing. Do not implement that branch as if it were the deployed medical router.

The paper's separate two-term z-score risk `r_k = 0.5 z(n_k) + 0.5 z(delta_k)` is used for its parameter-subset modulation, not as a universal COQR score. The case router selects a domain-specific coordinate and calibrates tertile cut-points. We must choose and document our own coordinate only on development / calibration data, not on final-test labels.

## Provisional implementation choices

- Minimum component area defaults to 16 pixels, following the medical-area threshold described in the preprint.
- Connectivity is explicit and currently defaults to 4-neighbour connectivity. The exact connectivity convention in the reference must be verified before claiming parity.
- Inputs must be thresholded binary masks containing only 0 / 1 values; probability maps are rejected rather than silently coerced. Threshold choice must be frozen in the experiment config.
- Predictive entropy is binary entropy in nats, computed from the adapted foreground probability on disagreement pixels only.
- All conventions are exposed in the output and must be stored in experiment manifests.

**Important:** this is a transparent 2-D reference implementation, not a faithful COQR reproduction yet. The published preprint spans 2-D / 3-D datasets and its exact component connectivity and entropy convention must be matched before a direct numerical comparison.

## Scalar prediction feature vector

`build_prediction_features(...)` combines disagreement geometry, component statistics, optional entropy over disagreement pixels, optional within-case trajectory deltas, and pre-update / candidate predicted-IoU scores. It has no Ground-Truth argument and returns finite scalar features accepted by the mask-blind controller contract. This is a transparent baseline feature vector, not a trained benefit predictor.

## Offline harmful accepted area (HA)

The same module now provides `harmful_accepted_area(...)`, an **offline evaluation metric** that requires ground truth:

1. Build the full disagreement set (D = {x : M_0(x) \ne M_k(x)}).
2. Extract connected components and keep regions of at least the chosen minimum area.
3. For each retained region (R_j), compare the source and adapted error rates against ground truth.
4. A region is harmful when the adapted error rate is strictly larger than the source error rate.
5. HA is the total area of harmful retained regions divided by the **full disagreement area** (|D|), including small components below the threshold. If (|D|=0), HA is zero.

HA must never enter online features, calibration decisions for final-test cases, or controller decisions. It is a label-dependent offline outcome. HA=0 can be achieved by rolling back everything, so always report it alongside Dice / HD95, edit coverage, accepted update count, and matched-quota controls.

## Evaluation

Use the extracted scores to compare:
1. simple threshold gates;
2. a COQR-style calibrated router;
3. a learned `delta_dice` / `delta_hd95` predictor.

All thresholds must be selected on the calibration partition only. Compare at matched coverage, matched update count, and matched compute. Include random matched-quota selection. Report global Dice / HD95 separately from local HA.

## Tests

Unit tests cover component connectivity, area filtering, disagreement ratio, trajectory deltas, entropy, and the offline HA denominator / harm direction. The GitHub Actions workflow runs these tests with the existing suite.
