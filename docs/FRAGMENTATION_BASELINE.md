# Prediction-fragmentation baseline

## Purpose

Implement a transparent signal extractor for source-versus-adapted binary masks before training a learned evaluator. This is required because prediction fragmentation is the closest existing prior-art signal for per-case TTA reliability.

Implementation: `src/samtta_reliability/fragmentation.py`.

## Signals

Given source mask (M_0) and adapted mask (M_k), define disagreement (D_k = M_0 \ne M_k). The extractor reports:

- disagreement ratio `delta = |D_k| / |Omega|`;
- raw connected-component count and count after a minimum-area filter;
- mean, maximum, and total retained component area;
- optional mean binary predictive entropy over disagreement pixels;
- when a previous step is supplied, `delta_delta` and `delta_n_components`.

The implementation accepts 2-D nested sequences, NumPy arrays, or torch tensors. It never reads ground truth.

## Provisional implementation choices

- Minimum component area defaults to 16 pixels, following the medical-area threshold described in the related preprint.
- Connectivity is explicit and currently defaults to 4-neighbour connectivity.
- Predictive entropy is binary entropy in nats, computed from the adapted foreground probability on disagreement pixels only.
- All conventions are exposed in the output and must be stored in experiment manifests.

**Important:** exact connectivity and entropy conventions must be checked against the paper's released implementation / supplement before calling this a faithful COQR reproduction. This is a transparent baseline implementation, not a claim of exact reproduction.

## Evaluation

Use the extracted scores to compare:
1. simple threshold gates;
2. a COQR-style calibrated router;
3. a learned `delta_dice` / `delta_hd95` predictor.

All thresholds must be selected on the calibration partition only. Compare at matched coverage, matched update count, and matched compute. Include random matched-quota selection. Report global Dice / HD95 separately from local harmful accepted area.

## Tests

Unit tests cover component connectivity, area filtering, disagreement ratio, trajectory deltas, entropy, and shape / probability validation. The GitHub Actions workflow runs these tests with the existing standard-library test suite.
