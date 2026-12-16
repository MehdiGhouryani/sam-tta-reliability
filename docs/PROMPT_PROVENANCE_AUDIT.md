# Prompt provenance audit

> Evidence record and protocol guardrails. Live execution priority is controlled by the [project roadmap](ROADMAP.md).

**Audit status: VERIFIED for the archived CVC protocol and PATS's shared-box protocol.**

## Executive finding

The archived CVC-ColonDB notebook uses the official SAM-TTA repository at commit `f69bcdbade016dd2508352ea7e247a82aaa74c7f` with `PROMPT = "box"`. In that implementation, the CVC test box is computed from the test ground-truth mask. The SAM-TTA paper itself explicitly calls these **oracle prompts derived from ground-truth masks**.

This is not a newly introduced bug in the local notebook. It is part of the published benchmark protocol. It does, however, mean that the CVC experiment is **not a fully annotation-free prompt-inference evaluation**.

## Source-code trace: original SAM-TTA

Pinned upstream repository: https://github.com/JianghaoWu/SAM-TTA/tree/f69bcdbade016dd2508352ea7e247a82aaa74c7f

1. `datasets/__init__.py` routes CVC (a natural 2-D dataset) to `datasets/ISIC_test.py` for TTA runs.
2. In `datasets/ISIC_test.py`, `ISICDataset.__getitem__` reads the label path from the dataset CSV, loads the corresponding ground-truth mask, and binarizes it.
3. The loader calls `decode_mask` on that ground-truth mask.
4. For each decoded mask, the loader calls `cv2.boundingRect(mask)`, then `expand_bbox(..., expand_ratio=0.0)`, and appends the resulting rectangle to `bboxes`.
5. `utils/eval_utils.py:get_prompts` returns `bboxes` whenever `cfg.prompt == "box"`. The alternative `point` path calls `get_point_prompts(gt_masks, ...)`, which is also ground-truth-derived.
6. `methods/adaptation_samtta.py:train_sam` calls `get_prompts(cfg, bboxes_test, gt_masks_test)` and passes the resulting prompt to both anchor and student model forwards.
7. The same loop derives `num_insts` from `gt_masks_test` before optional instance reduction. This is another test-mask-dependent control path, even though CVC has one foreground instance per image and the mask is not used as a direct adaptation loss target.

For the box setting, the prompt returned to SAM is therefore the bounding rectangle of the target mask. The adaptation losses are formed from model / teacher predictions and do not directly optimize against the target mask, but the model still receives a target-location prompt derived from that mask. Ground truth is also used for offline metric calculation.

## Paper confirmation

The SAM-TTA paper's arXiv v2, Section IV-A.1 “Backbone and Prompt”, states that its bounding boxes are oracle prompts derived from ground-truth masks and are applied consistently to all compared methods and to both student and teacher branches.

- Paper: https://arxiv.org/abs/2506.05221v2
- Published journal record: IEEE Transactions on Image Processing, 2026, volume 35, pages 10745–10756.
- DOI: https://doi.org/10.1109/TIP.2026.3732647

This confirms that oracle boxes are an intentional comparison protocol, not an accidental deviation in our archived notebook.

## Additional audit: PATS (Prompt-Adaptive Test-Time Segmentation)

Repository inspected: https://github.com/AIPMLab/PATS

PATS adds a prompt-adaptive loop (PAL) that refines boxes from the model's own predicted masks and ranks candidate boxes by SAM's predicted IoU. However, its current public code does **not** remove the initial oracle-box dependency:

1. `protocol/gen_boxes.py` creates the shared perturbed boxes by loading ground-truth masks, extracting instances, and computing tight bounding boxes with `cv2.boundingRect`.
2. `adaptation_token.py` first calls `get_prompts(cfg, bboxes_test, gt_masks_test)` to create `prompts_init`.
3. PAL then derives subsequent candidate boxes from its own predicted masks and re-ranks them by predicted IoU.

Thus PAL is a self-refinement / prompt-robustness method **conditioned on an initial box**. The public protocol uses perturbed GT-derived boxes, not a fully image-only prompt source. PATS is relevant as a prompt-refinement comparator under a shared-box protocol, but it does not by itself solve Track B's prompt-independence requirement.

## Consequence for this project

Keep two evaluation tracks separate.

### Track A — paper-faithful oracle-prompt reproduction

Purpose: reproduce the published SAM-TTA benchmark and measure per-case adaptation effects **conditional on a perfect target-location prompt**.

- Use the same oracle-box convention for every method in this track.
- Clearly label every result as `oracle-box`.
- Do not describe this track as fully annotation-free end-to-end inference.
- The controller may use only permitted unlabeled predictions and model-state signals; it must not read the mask behind the prompt for its features or decision. For the archived runner, GT-derived prompt generation and the `num_insts` path must be explicitly isolated as Track A.
- The PATS PAL method can be compared here using the same shared initial boxes and perturbation protocol, if its exact configuration and implementation are reproduced.

### Track B — prompt-independent / deployment-oriented evaluation

Purpose: assess reliability when the target mask is unavailable to prompt generation.

- Define a prompt-generation method independently of test masks before running comparisons.
- Candidate protocols include a documented clinician/user-supplied point or box, or a frozen image-only / SAM proposal pipeline with a deterministic target-selection rule.
- Switching from `box` to `point` in the current upstream loader is **not** sufficient: its point prompt is also derived from the ground-truth mask.
- The current PATS public code also does not satisfy Track B by itself, because its initial shared boxes are generated from ground-truth masks.
- Every baseline and controller must receive the same prompt source and target-selection policy.
- Treat results from this track as a different protocol from the oracle-box paper reproduction.

Do not mix Track A and Track B numbers in one headline comparison.

## Other datasets

The archived EviATTA notebook explicitly calls `Oracle.box(i)` for initial prompts and uses `Oracle.label_at` for annotated pixels. Its existing FHPsAOP / REFUGE runs therefore also require a separate prompt / annotation protocol before they can support a strict unlabeled-prompt claim.

## Open prompt-protocol checks (not execution order)

- [x] Map CVC-ColonDB frame IDs to 15 documented video-sequence groups; patient IDs remain unverified. See [CVC sequence-group audit](CVC_SEQUENCE_GROUP_AUDIT.md).
- [ ] Confirm the exact upstream code and paper version used for every baseline notebook.
- [ ] Choose and freeze a Track B prompt policy with the supervisor before implementing a non-oracle prompt experiment.
- [x] Implement a reusable image-only Track B manifest dataset adapter and validation contract. Upstream `train_sam` integration and a real frozen manifest remain open.
- [ ] Verify PATS's paper identifier / publication status and reproduce its prompt-refinement method before using it as a formal comparator.
