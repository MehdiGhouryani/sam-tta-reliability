# Calibration design — group-level uncertainty bounds

**Status: calibration utility implemented; no evaluator has been trained or calibrated on project data yet.**

## Why group-level calibration

CVC-ColonDB's 266 selected images come from 15 documented video sequences. Frames from one sequence are correlated; treating all 266 images as exchangeable calibration units would overstate the effective sample size.

The utility `src/samtta_reliability/group_conformal.py` therefore computes one nonconformity score per group: the maximum absolute residual among cases in that group. It then applies the finite-sample split-conformal quantile over groups.

For target (y), prediction (hat y), and group (g):

`score_g = max_{i in g} abs(y_i - prediction_i)`

The resulting interval is `prediction ± radius`. Under exchangeability of independent groups and a predictor frozen before calibration, this targets simultaneous coverage for all cases in a future group. It is more conservative than image-level calibration, particularly when group sizes differ.

## Small-sample consequence

The finite-sample rank is:

`k = ceil((G + 1) * (1 - alpha))`

If `k > G`, no finite empirical quantile exists; the correct interval radius is infinity. For a 90% target (`alpha=0.1`), three calibration groups cannot yield a finite radius. Nine groups require the maximum observed group score, which is valid but highly unstable.

This is important for CVC: it has only 15 video-sequence groups. A 9 / 3 / 3 train / support-calibration / benefit-calibration split would leave only three independent groups for benefit calibration, so a finite 90% group-conformal interval is impossible. Do not report a precise 90% risk-control claim from that design.

## Two outcomes and joint acceptance

Calibrate `delta_dice_local` and `delta_hd95_local` separately. The controller accepts only if:

- lower bound for `delta_dice_local` exceeds the frozen minimum benefit;
- upper bound for `delta_hd95_local` stays below the frozen harm margin.

If a joint coverage statement is required for both metrics, allocate the total miscoverage across the two intervals (e.g. Bonferroni) and report the resulting group count / interval width. Do not assume two separate 90% intervals imply 90% joint coverage.

## Selection by Evidence Sufficiency

The Stage 1 support rule must be frozen before benefit calibration. Calibrate the benefit predictor on separate, group-disjoint calibration groups that pass that fixed support rule. The accepted-group exchangeability assumption must be stated and checked as far as the data allow. If the group count is too small, report empirical risk–coverage only and do not claim a finite-sample guarantee.

## Implementation boundary

- Implemented: grouped maximum residuals, finite-sample quantile, interval construction, fail-closed validation.
- Tested: 3-group 90% calibration returns an infinite interval; 9 groups use the maximum score.
- Not implemented: benefit predictor, support threshold fitting, joint multi-target calibration, or calibration on an untouched dataset.
