# Box refinement in the loop: solver replay with image-refined boxes

Follows `docs/box-refine.md`, which found that GrabCut and SAM 2.1 masks give better 2D boxes than the
detection on clean views. This experiment feeds refined boxes to the **unchanged solver**
(`solver/solve.py`) and asks whether the scored metrics improve. Evaluation tooling only
(`experiments/box_refine/replay.py`); no solver file changes. Parameters:
`experiments/box_refine/replay_params.json`.

## 1. Pre-declared definitions (committed before any replay run)

### 1.1 Mode, inputs, arms

* **Every image.** Each static detection of every image is refined from that image alone, as in
  `docs/box-refine.md` (same code, same parameters, same one-sided fallbacks; false boxes are refined
  too, because the method cannot tell them). The refined box replaces the detection's `bbox`; order,
  class and confidence stay. Person boxes are never changed. The keyframe mode (refine only at
  snapshots, raw boxes in between) is not run: it is a cost question, answered later if every-image
  refinement helps.
* **Variants:** the 11 development variants of `benchmark/variants.json`, built by
  `benchmark/build_variants.py` (held-out variants are neither built nor run). Refinement starts from
  each variant's own boxes (perturbed boxes on the noise variants, shifted bottoms on `no_bottom_bias`).
* **Arms:**

| arm | refined classes | solver `shrink` [left, top, right, bottom] | role |
|---|---|---|---|
| `raw` | none | [0, 0, 0, 0.055] (settings.json) | reference, run here on the same machine |
| `gc_box` | pallet, container, case (GrabCut) | unchanged | box-shaped only, untuned |
| `gc_all` | + drum (GrabCut) | unchanged | all static classes, untuned |
| `gc_all_inset` | all static (GrabCut) | [0.030, 0.034, 0.039, 0.050] | **primary** |
| `sam_all_inset` | all static (SAM 2.1, box prompt) | [0.028, 0.007, 0.046, 0.064] | secondary, `identity` only (CPU time) |

  The inset of `gc_all_inset` and `sam_all_inset` is the method's median signed error against the
  projected prism on the 83 clean snapshot boxes of `session_a` (`experiments/results/box_refine.json`),
  i.e. **tuned on this recording's ground truth**, as the baseline's 0.055 was. All other settings are
  those of `solver/settings.json`.

### 1.2 Metrics and the rule

Metrics are the runner's (`experiments/metrics.py`): official scorer at the 30 instants, plus the
all-frames metrics. Reported per arm and variant: position mean / median / p95, within 10 / 25 cm,
position mean per class, yaw mean and coverage, wrong-yaw share (`af_yaw45_share`), all-frames
position mean, recall, false positives, duplicates.

An arm **improves the metrics** if, against `raw` on the same machine:

1. the official position mean (`off_pos_mean`), averaged over the 11 variants, falls by at least 1.0 cm;
2. it falls on at least 8 of the 11 variants;
3. on `identity` it is not worse by more than 0.5 cm;
4. and nothing else breaks: the mean wrong-yaw share does not rise by more than 0.02, the mean recall
   does not fall by more than 0.01.

The answer to "do we see an improvement" is the primary arm's. The untuned arms show what the boxes
do before the solver's detector model is adjusted. `no_bottom_bias` is also read on its own: there the
raw solver's 0.055 is wrong for the detector, while refined boxes come from the image and should not
depend on the detector's bias.

### 1.3 Limits known in advance

One scene and its perturbations; the 11 variants are not independent. The inset is tuned on the same
ground truth that scores it. GrabCut's parameters were not tuned. Refinement does not add boxes, so
misses and false boxes are unchanged.
