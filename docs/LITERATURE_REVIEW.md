# Literature review and novelty tracking

**Status: preliminary bibliography to verify.** Do not cite an item as evidence in a manuscript until its primary paper, publication status, methods, and official implementation (if any) have been checked.

## Questions the review must answer

1. How have prior methods identified harmful test-time adaptation updates?
2. What is the unit of decision: pixel, region, image / case, batch, or model update?
3. Which signals are available without labels at test time?
4. Do methods predict actual benefit / harm, or only detect instability / disagreement?
5. Do they provide calibrated risk guarantees, conformal bounds, or heuristic thresholds?
6. Can they rollback a trial update, including optimizer and memory state?
7. Have they been evaluated on SAM or medical foundation segmentation models?
8. How are prompts generated, and do they use ground-truth-derived boxes or points?
9. What are the data-split, domain-shift, and evaluation limitations?

## Candidate works named in the project discussion

| Work / acronym | Topic to investigate | Verification status |
|---|---|---|
| “Should This Case Be Adapted?” | Per-case selective test-time adaptation / prediction fragmentation | Primary source and exact claims must be re-checked |
| MORPHEUS | Predicting suitability / performance of test-time adaptation methods | Exact paper, task, and publication details to verify |
| RALC | Risk-aware / calibrated selection of segmentation updates | Exact paper, task, and guarantees to verify |
| PATS | Prompt-adaptive test-time segmentation with SAM-related methods | Exact title, paper, and official code to verify |
| EATA / SAR / TEGDA / AETTA / GraTa | Broader TTA reliability, adaptation stability, and medical / segmentation context | Search and screen for direct relevance |

The acronym list is a search queue, not a claim that all methods solve the same problem or are direct competitors.

## Required comparison matrix

For every retained paper, record:
- full citation, DOI / arXiv ID, version, date, venue and status;
- task and model family;
- dataset and split protocol;
- adaptation granularity;
- unlabeled signals;
- target labels used in training / calibration;
- online label access (must be none for a strict TTA comparator);
- acceptance / rejection / rollback mechanism;
- calibration guarantee, if any;
- primary metrics and baselines;
- official implementation and reproducibility status;
- limitations and exact difference from this project.

## Novelty discipline

The initial two-stage combination is not itself proof of novelty. The contribution must be stated only after the comparison matrix is complete. A plausible research direction is calibrated per-case prediction of the *change* in segmentation quality for SAM-TTA, combined with an independently validated evidence-domain gate. Whether this is genuinely new, useful, and sufficiently different from prior selective-adaptation methods remains to be established.

## Source handling

Keep paper PDFs / BibTeX / official URLs in `references/` where redistribution is permitted. Cite exact versions. Separate statements taken from a paper from our interpretation and from hypotheses.
