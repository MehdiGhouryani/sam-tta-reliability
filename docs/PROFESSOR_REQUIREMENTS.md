# Professor requirements — initial feasibility study

**Purpose:** preserve the supervisor's stated scope and distinguish it from additional research comparisons proposed during the repository audit. This document is a working transcription of the requirements shared in the project discussion; it is not a substitute for the original message.

## Proposed title

**Evidence-Sufficiency and Calibrated Risk Control for Test-Time Adaptation in Medical Foundation Segmentation Models**

## Core objective

Study whether a reliability-control method can prevent harmful SAM-TTA updates while retaining useful updates. The initial task is a feasibility study, not full controller implementation.

## Data scope

The four available dataset candidates named in the project discussion are:

- Pancreas MRI
- FHPsAOP
- REFUGE
- CVC-ColonDB

The first five-arm feasibility experiment should use **REFUGE or CVC-ColonDB**. Do not assume that all four datasets must be run in the first experiment. The selected dataset and its prompt protocol must be justified and frozen.

## Mandatory protocol constraints

1. Create independent **Train, Calibration, and Test** partitions.
2. Split at patient / volume level (or the appropriate independent acquisition group), not by randomly splitting correlated images.
3. Do not tune thresholds, choose features, or select models using final-test labels.
4. Test-time prompts must be generated / supplied independently of the test Ground Truth.
5. The controller's online features and accept/reject decision must not access the test Ground Truth.
6. Report the initial experiment before proceeding to full implementation.

If a paper-faithful benchmark uses a Ground-Truth-derived prompt, label it explicitly as an oracle-prompt reproduction. It does not satisfy the prompt-independent test requirement and must not be presented as such.

## Required initial five-arm experiment

Run and compare all five arms on the selected feasibility dataset:

1. **SAM:** source model without test-time adaptation.
2. **SAM-TTA:** standard test-time adaptation.
3. **Evidence Sufficiency only:** use the evidence-sufficiency gate without the calibrated benefit-prediction component.
4. **Calibrated Benefit Prediction only:** use calibrated benefit / risk prediction without the evidence-sufficiency gate.
5. **Full method:** combine the evidence-sufficiency and calibrated benefit-prediction components.

The two component-only arms are necessary to establish the incremental contribution of each component. Do not silently replace this five-arm experiment with a different list of baselines.

## Required evaluation

Report, at minimum:

- harmful updates prevented;
- useful updates retained;
- update acceptance rate / coverage;
- net segmentation improvement;
- risk calibration;
- computational cost / overhead.

Report the outcomes per case as well as aggregate summaries where possible. State the metric definitions and the direction of harm / benefit clearly.

## Conditional simplification

The Evidence Sufficiency component is not sacred. If its standalone arm and ablations show no meaningful incremental value, remove it and simplify the method rather than retaining it for complexity's sake.

## Required sequence

1. Audit the selected dataset, labels, grouping, and prompt provenance.
2. Freeze the leakage-safe Train / Calibration / Test protocol.
3. Run the five-arm feasibility experiment.
4. Analyze the required metrics and compare component contributions.
5. Present the results and a go / no-go recommendation before full implementation.
6. Only if the evidence supports it, proceed to the full method, additional datasets, and paper-ready experiments.

## Additional research comparisons — not replacements for the five arms

The repository also proposes comparisons with prediction-fragmentation / COQR-style routing, simple disagreement gates, PATS where the prompt protocol is compatible, no-update controls, and random matched-quota selection. These are useful to assess prior art and establish stronger baselines, but they do **not** replace the five arms explicitly requested above.


## Latest supervisor follow-up — immediate meeting-preparation request

The supervisor's latest message adds a near-term deliverable before the previously specified feasibility study:

1. First investigate whether similar work has already been done.
2. If so, explain how those methods work and how they address the problem.
3. Critically examine their weaknesses and unresolved limitations.
4. Prepare a report explaining our proposed solution and recommendations.
5. Prepare the code so it can be run, inspected, and improved collaboratively during an in-person meeting; the supervisor wants to see the code and its outputs.

AI tools may assist the investigation, but source claims must be checked against the papers, supplements, and official implementations.

**Ordering clarification:** this latest request defines the immediate milestone. It does not cancel the earlier requirement for a leakage-safe five-arm feasibility experiment. That experiment remains a later stage, after the research positioning and meeting discussion. See [Supervisor meeting preparation](SUPERVISOR_MEETING_PLAN.md) and [the roadmap](ROADMAP.md).
