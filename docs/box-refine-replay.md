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

## 2. Result

**Yes, by the pre-declared rule: GrabCut-refined boxes on every image improve the solver's position
error.** This holds for the primary arm and for the untuned all-classes arm. The box-shaped-only arm
does not pass. The gain is concentrated in the typical object (median error down by a third); the
worst cases get somewhat worse.

Full tables: [`experiments/results/box_refine_replay.md`](../experiments/results/box_refine_replay.md)
(`.json` beside it, per variant and arm). Runs: 11 variants x 4 GrabCut arms + SAM on `identity`,
90 solver runs, macOS arm64, all on one machine.

### 2.1 The rule (against `raw`)

| arm | position mean, mean of 11 variants | change | better on | `identity` | wrong-yaw share | verdict |
|---|---|---|---|---|---|---|
| `raw` | 0.141 m | - | - | 0.113 m | 0.182 | reference |
| `gc_box` (box classes only) | 0.135 m | -0.6 cm | 7 of 11 | +0.3 cm | -0.032 | **no** (gain < 1 cm, 7 < 8) |
| `gc_all` (+ drums, settings unchanged) | 0.127 m | -1.4 cm | 11 of 11 | -0.2 cm | -0.026 | **yes** |
| `gc_all_inset` (primary) | 0.128 m | -1.3 cm | 10 of 11 | +0.0 cm | -0.024 | **yes** |
| `sam_all_inset` (`identity` only) | - | - | - | +1.8 cm | +0.054 | not judged (one variant) |

Recall is unchanged (-0.001). False positives rise slightly (1.18 -> 1.36 per variant on average) and
one duplicate appears on one variant.

### 2.2 What moves

| mean of 11 variants | `raw` | `gc_all` | `gc_all_inset` |
|---|---|---|---|
| position median | 0.105 m | 0.069 m | **0.067 m** |
| within 10 cm | 51% | 60% | **62%** |
| within 25 cm | 81% | 84% | 83% |
| position p95 | 0.385 m | 0.410 m | **0.434 m** (worse) |
| drum position mean | 0.131 m | 0.070 m | 0.072 m |
| container / case / pallet mean | 0.118 / 0.064 / 0.147 m | 0.109 / 0.047 / 0.142 m | 0.104 / 0.053 / 0.147 m |
| wrong-yaw share (all frames) | 0.182 | 0.156 | 0.158 |

* **The typical object improves a lot; the mean moves less because the tail grows.** Median -36%,
  within 10 cm +11 points, but p95 +5 cm.
* **Drums carry much of the gain** (0.131 -> 0.070 m), against the expectation that a box-shaped
  refinement helps box-shaped objects most. Segmentation assumes no shape; the drum's mask gives
  cleaner edges, and its symmetric outline makes the fit insensitive to the remaining inset. This is
  why `gc_box` fails the rule and `gc_all` passes.
* **The per-edge inset adds nothing on the mean** (`gc_all` 0.127 against `gc_all_inset` 0.128). It is
  symmetric, so it changes fitted size more than position.

### 2.3 Per object (all frames, mean of 11 variants)

| object | class | `raw` | `gc_all_inset` | |
|---|---|---|---|---|
| row_4 | drum | 0.124 | **0.041** | gain |
| back_2 | container | 0.080 | **0.044** | gain; wrong-yaw images 21 -> 3 |
| back_1 | drum | 0.060 | 0.040 | gain |
| row_3 | pallet | 0.140 | 0.116 | gain |
| side_1 | case | 0.074 | 0.064 | wrong-yaw images 30 -> 15 |
| row_2 | container | 0.061 | 0.048 | wrong-yaw images 8 -> 2 |
| back_3, side_2 | pallet, case | 0.164, 0.033 | 0.146, 0.030 | small gains |
| side_3 | pallet | 0.082 | 0.068 | **wrong-yaw images 31 -> 86** |
| row_5 | container | 0.259 | 0.271 | mostly hidden; unchanged and bad |
| row_6 | pallet | 0.200 | **0.259** | loss; ground truth already suspect |
| row_1 | drum | 0.150 | **0.209** | loss (`gc_all` 0.262) |

* **`row_1`** is a near drum seen in 9 images, always cut by the bottom-left image corner; its top and
  right edges are its only clean ones. *Corrected after a frame-by-frame check against its (static)
  truth* (`docs/box-refine.md` section 4): GrabCut moves the top 18-27 px down on 4 of the 9 boxes, but on
  3 of those 4 it is correcting a detection top that is 15-24 px too high; only frame 9.3 s is a GrabCut
  failure (top 22 px too low). Over its clean edges GrabCut is better than the detection (median abs
  error 3.7 against 6.7 px on the 7 non-snapshot frames). So the image boxes do not explain this loss;
  its sensitivity to the inset (`gc_all` 0.262, `gc_all_inset` 0.209) points to how the solver turns a
  cut box into a range, which is not investigated here.
* **`row_6`**: its detection boxes already fit the quarter-turned prism better (`docs/image-feasibility.md`).
  Tighter boxes follow the image even more closely, so they agree less with this ground truth.
* **`side_3`**: position slightly better but yaw worse. Pallets with loads give masks that follow the
  load, not the pallet; not investigated further.

### 2.4 Robustness to the detector's bias (`no_bottom_bias`)

Raw solver 0.223 m (its 0.055 bottom model is wrong for this detector), `gc_all` 0.178 m,
`gc_all_inset` **0.164 m**. Refined boxes take the bottom from the image, so the solver depends less
on the detector's bias, but only partly: many edges still fall back to the detector's (below).

### 2.5 SAM on `identity` (secondary)

Position mean 0.131 m against 0.113 m raw (worse), median 0.070 against 0.073, within 10 cm 65% against
61%, wrong-yaw share 0.171 against 0.117 (worse). One variant; SAM's bottom edge was its weak edge in
`docs/box-refine.md` too. Not pursued.

### 2.6 Refinement on every image

About 1,050 static boxes per 150-image variant. GrabCut median 31-38 ms per box with six processes in
parallel; SAM 0.64 s on CPU. Fallbacks on `identity` (GrabCut): the whole box on 58 of 1,047 boxes (6%),
an edge kept because a person box covers it on 526 edges, because the mask reached the region limit on
376, at the image border on 171. These raw edges are part of why the gain is modest and why
`no_bottom_bias` recovers only partly.

### 2.7 Limits

* One scene and its perturbations; the 11 variants share the scene and are not independent. The noise
  variants' edge jitter is synthetic, and image refinement is naturally immune to it, which flatters
  those variants.
* The inset of the primary arm is tuned on the same ground truth; the untuned `gc_all` gives the same
  answer, so the verdict does not depend on that tuning.
* The ground truth's prisms are about 2 px larger than the rendered objects (`docs/box-refine.md`
  section 3); scored positions are footprint centres, which a symmetric offset does not move.

### 2.8 Next steps

1. ~~Protect cut boxes~~ **checked and rejected** (`docs/box-refine.md` section 4): corner cuts do
   degrade GrabCut in general, but the detection edges on the same cut boxes are worse, so falling back
   to them does not help at any threshold. The `row_1` loss is a solver question (how a cut box becomes
   a range), not an image-box one.
2. **Relax the person fallback:** it keeps raw edges on about half of the boxes near the person. Use
   the person's predicted depth to drop the rule when the person is behind the object.
3. **Keyframe mode** (refine at snapshots only): now worth measuring as the cheaper option, since
   every-image refinement helps.
4. **Fix the ground truth for image work** (`docs/box-refine.md` 2.8): true masks or asset dimensions,
   so that the remaining inset and the pallet loads can be measured rather than inferred.
5. Pallet loads (`side_3`, `row_6`): a mask of a loaded pallet follows the load; a lower-part-only fit
   or a load-aware model is a separate question.

### 2.9 Reproduction

```sh
.venv/bin/pip install -r experiments/box_refine/requirements.txt
.venv/bin/python -m unittest discover -s experiments/box_refine -p 'test_*.py'      # 19 tests
.venv/bin/python experiments/box_refine/replay.py run --jobs 6   # ~45 min on 8 cores; output in experiments/runs/ (git-ignored)
.venv/bin/python experiments/box_refine/replay.py report        # -> experiments/results/box_refine_replay.{md,json}
```

New files only; no solver file, setting, existing tool or result was changed.
