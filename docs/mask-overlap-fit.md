# Mask-overlap pose fitting: offline feasibility test

Offline replay of the recorded `it000_baseline_refactor` run. No solver change. Code:
`experiments/mask_fit/`. Parameters: `experiments/mask_fit/params.json`.

## 1. Pre-declared definitions and thresholds (committed before any measurement)

### 1.1 Method (the owner's design)

Static box-shaped tracks (pallet, container, case). Drums and the person are taken unchanged from
`it000`; they occlude. One pass in time order over the images, no image skipped.

**Taken from the recorded run (causal, not re-decided by the method):** which detection belongs to
which track, births, merges, drops, confirmation, the drum and person estimates, and `it000`'s own
box-fit estimate of the *current* step (used as one start, as the fallback and, before the third box,
as the estimate). A real integration would let the new estimates change association; this replay does
not. Ground truth is never opened by the method (`method.py` reads `input/`, the trace and the
settings only).

At every step with a box of a track:

1. **Segmentation** (OpenCV GrabCut, region of interest = detection box widened 8%, 12% below, plus
   3 px, as in the image-feasibility study).
   * `box` initialisation: the region is "probably foreground", everything else background.
   * `projected` initialisation: the method's own previous estimate of the object, projected from the
     current robot pose. Inside the region: the eroded silhouette core (erosion 0.3 of the equivalent
     radius, at least 2 px, predicted occluder pixels removed, at least 20 px) is foreground; the
     unknown band around it, out to the silhouette dilated by 0.2 of the radius plus 2 px, starts as
     "probably foreground" (as an undecided pixel does with the `box` initialisation); the rest of the
     region, and predicted occluder pixels, start as "probably background". GrabCut decides every
     pixel outside the core. Outside the region: background. Falls back
     to `box` initialisation at the first box, if fewer than 100 predicted pixels are visible in the
     region, or if the bounding box of the predicted visible silhouette overlaps the detection box
     with IoU below 0.5.
2. **Overlap.** The estimate's prism (convex silhouette) is compared with the mask over the part of
   the image that is valid: predicted occluders removed (other tracks of the method's own estimates
   as they stood after the previous step, nearer to the camera than the target's previous estimate;
   confirmed tracks only; the person as a 0.5 m x 1.75 m cylinder), dilated 2 px. Predicted area
   outside the scoring window but inside the image counts in the union; area outside the image does
   not count. IoU is computed with sub-pixel row intervals.
3. **Confidence** of a view, fixed when the box is first seen: `c = q_iou * s`, with strength
   `s = q_px * q_occ * q_cut`; `q_iou` = IoU ramped 0.3 -> 0.8, the IoU being the better of the
   previous estimate's and (combined configurations) `it000`'s current box estimate's; `q_px` = valid
   mask pixels ramped 100 -> 3000; `q_occ` = 1 - share of the previous estimate's in-image silhouette
   predicted hidden; `q_cut` = 0.5 if the box is within 3 px of the image border. Views with
   `c < 0.05` are not used.
4. **Fit** (from the third box; before that the estimate is `it000`'s). Up to 8 views: the current one
   and then greedily the one maximising `c * (0.1 + distance to the chosen views)` (robot position,
   1 m per radian of heading). Minimised over x, y, yaw, length, width, height:
   * combined: solver box cost (all boxes of the track, with its size and axis priors)
     `+ g * 4 * min(boxes, 40) * sum c_i (1 - IoU_i) / sum c_i`, with the gate
     `g` = mean `c` of the chosen views ramped 0.1 -> 0.4. **`g = 0`: boxes alone, the estimate is
     `it000`'s current one.**
   * pure overlap: the same mask term with `g = 1` and the solver's size and axis priors, no box
     edges. No usable view: the previous estimate is kept.
   * both: a temporal prior on the change of position and yaw from the previous estimate (width set by
     the mode below) and a slow-size penalty (0.05 m on length and width, 0.08 m on height), both
     written to be the same for the two ways of naming a footprint (yaw, l, w) and
     (yaw + 90 deg, w, l). A track with at most 6 boxes is in `wide` mode without the size penalty.
5. **Exploration.** The current view's strength `s` against the mean of the previous 5 (at least 3)
   boxed views of the track:

   | mode | when | temporal prior (position, yaw) | restart spread (position, yaw, size) | quarter-turn start |
   |---|---|---|---|---|
   | narrow | `s` below 0.7 of the mean | 0.07 m, 15 deg | 0.05 m, 5 deg, 0.02 m | no |
   | normal | otherwise | 0.2 m, 45 deg | 0.2 m, 20 deg, 0.05 m | yes |
   | wide | `s` above 1.3 of the mean and by 0.1, and the current mask's IoU with the previous estimate is 0.1 below the median of those views | 0.7 m, 180 deg | 0.5 m, 60 deg, 0.1 m | yes |

   Without exploration: always `normal` (young tracks still `wide`).
6. **Search** without gradients: 6 starts (previous estimate; `it000`'s current estimate, combined
   only; a quarter turn of the best of these where the mode allows; the rest random perturbations
   of that best one, generator seeded from the fixed seed, the image time and the track id),
   Nelder-Mead with at most 120 evaluations each, then 150 more from the best with a simplex 0.3 as
   large.

### 1.2 Configurations

| id | box term | mask term | segmentation start | exploration | variants |
|---|---|---|---|---|---|
| `it000` | reference: box fit alone, the recorded solver estimate | | | | all three |
| `box_opt` | yes | no | - | no | identity |
| `comb_boxinit` | yes | yes | box | yes | identity |
| **`comb_proj` (main)** | yes | yes | projected | yes | identity, noise_s0, later_start_a |
| `comb_proj_noexplore` | yes | yes | projected | no | identity |
| `pure_proj` | no | yes | projected | yes | identity |

`box_opt` is a control added to the owner's list: the same search and temporal priors with no mask,
so that a change can be attributed to the overlap term and not to the optimiser. Held-out variants
(`reversed`, `later_start_b`) are not used.

### 1.3 Metrics

Population: every image of the variant, every static box object from its first box on, where
`it000` has an estimate of the class within 1 m of it (matching and range bands as in
[image-feasibility.md](image-feasibility.md) section 1.1). The method's value is that of **the same
track**, without a distance gate, so both are judged on the same object-images; method estimates more
than 1 m off are counted separately. Position error: floor distance of the footprint centre. Yaw
error modulo the truth's symmetry. Wrong yaw: over 45 deg. Problem objects: `row_5`, `row_2`,
`row_6`, `side_3`, `side_1`, `back_2`.

### 1.4 Success criteria (main configuration against `it000`, `identity`)

| id | criterion |
|---|---|
| P1 | position error, mean over all object-images of the problem objects pooled, at least **2 cm lower** |
| P2 | near band (below 4 m), problem objects pooled: share of yaws within 10 deg **not lower**; and wrong-yaw object-images (any band), problem objects pooled, **not higher** |
| P3 | no static box object (problem or not) **worse by more than 5 cm** of mean position error or **more than 10** wrong-yaw object-images |

**Success** = P1, P2 and P3 on `identity`. **Replicated** = P1, P2 and P3 also on `noise_s0` and on
`later_start_a`. The same three are computed for every other configuration, for the ablation only.

**Where near range cannot be judged.** Known before this work: of the problem objects only `row_2`
and `side_1` come within 4 m; `row_5`, `row_6`, `side_3` and `back_2` never do, so close-range yaw says
nothing about them. An object with fewer than 50 near object-images or fewer than 30 near boxed
images in a variant is reported as **too thin to judge** there (`side_1` has about 100 near boxed
images over eight variants pooled, so it is expected to be thin).

### 1.5 Self-confirmation of the projected initialisation

* At every box of `comb_proj` both masks are computed (the box-initialised one for analysis only) and
  compared with the proxy mask (projected true prism less nearer true prisms and the person cylinder),
  split by whether the previous estimate was right (position error at most 0.25 m and yaw at most
  45 deg), wrong in position, or wrong in yaw.
* Pull towards the own estimate: IoU of each mask with the previous estimate's silhouette minus its IoU
  with the true silhouette, same split.
* Lock-in: for `it000` and each configuration, the share of wrong states (position over 0.25 m, or yaw
  over 45 deg) that are right 10 boxed views later, right states that are wrong 10 views later, and
  the longest wrong episode per object.

## 2. Summary

Section 1 was committed before any measurement (`eedb8a2`), the code before any result (`7417d86`).
No parameter or threshold was changed afterwards. All seven declared runs are reported; no later
variant was run.

* **The pre-declared success definition is not met**, by any configuration on any variant.
* **The main configuration helps yaw clearly and position modestly.** Wrong-yaw object-images of the
  problem objects: 158 -> 92 (`identity`), 267 -> 160 (`noise_s0`), 154 -> 135 (`later_start_a`). Their
  pooled position error: 0.101 -> 0.088, 0.104 -> 0.097, 0.100 -> 0.088 m, so 1.3 / 0.7 / 1.2 cm against
  the required 2 cm. On each variant some object also gets worse than allowed: `back_3` position
  +10.3 and +11.5 cm, or `row_5` +22 and `row_6` +19 wrong-yaw images on `later_start_a`.
* **Over all objects as the official scorer sees them**, in-view position (`identity`, `noise_s0`,
  `later_start_a`) goes 0.113 -> 0.116, 0.134 -> 0.139, 0.111 -> 0.107 m and within 25 cm
  0.871 -> 0.859, 0.875 -> 0.816, 0.891 -> 0.903; mean yaw error 0.239 -> 0.180, 0.398 -> 0.260,
  0.280 -> 0.280 rad.
* **What matters in the design:** the overlap term, its combination with the box term, and the
  projected segmentation start. **What shows no effect:** the confidence-driven exploration.
* **Self-confirmation:** no sign that the projected start pulls the mask towards a wrong estimate in a
  single view; but some wrong states last longer than with the box fit.
* **Recommendation: do not put it into the solver now.** No iteration JSON was written.

![segmentation starts](evidence/images/maskfit_segmentation_starts.png)

Each pair: box start (left) and projected start (right) of one view; the three largest losses and gains
of mask quality (distinct objects within each group), picked after the results. Mask green, predicted
occluders magenta, true prism yellow, `it000` red, method cyan, detection box white.

## 3. Criteria

Against `it000` (also in `experiments/results/mask_fit_criteria.md`).

| configuration, variant | P1 position, problem objects | P2 yaw | P3 no object worse | success |
|---|---|---|---|---|
| **`comb_proj`, identity** | **fails**: 0.101 -> 0.088 m (+1.3 cm) | holds: near 91% -> 99%; wrong yaw 158 -> 92 | **fails**: `back_3` +10.3 cm | no |
| **`comb_proj`, noise_s0** | **fails**: 0.104 -> 0.097 m (+0.7 cm) | holds: near 95% -> 98%; wrong yaw 267 -> 160 | **fails**: `back_3` +11.5 cm | no |
| **`comb_proj`, later_start_a** | **fails**: 0.100 -> 0.088 m (+1.2 cm) | holds: near 100% -> 100%; wrong yaw 154 -> 135 | **fails**: `row_5` +22 wrong-yaw images (+2.3 cm), `row_6` +19 | no |
| `box_opt`, identity | fails: -0.1 cm | fails: near 91% -> 90%; wrong yaw 158 -> 168 | fails: `back_3` +6.7 cm; `row_2`, `row_5` yaw | no |
| `comb_boxinit`, identity | fails: -1.6 cm | fails: near 91% -> 41%; wrong yaw 158 -> 240 | fails: `back_3`; `side_1` +17.8 cm, +147 yaw | no |
| `comb_proj_noexplore`, identity | fails: +1.4 cm | holds: near 91% -> 99%; wrong yaw 158 -> 92 | fails: `back_3` +10.7 cm | no |
| `pure_proj`, identity | fails: -5.3 cm | fails: near 91% -> 41%; wrong yaw 158 -> 391 | fails: five objects | no |

**Near range.** Only `row_2` can be judged (106 / 106 / 105 near object-images, 78 / 60 / 77 boxed).
`side_1` is too thin (14 and 9 near boxed images on `identity` and `noise_s0`; never near on
`later_start_a`), although its carried estimate fills 150 of the 256 pooled near object-images of
`identity`. `row_5`, `row_6`, `side_3` and `back_2` never come within 4 m. The near-range half of P2
therefore rests mainly on one object.

## 4. Ablations (`identity`, all images)

Position error mean m / wrong-yaw object-images. `*` problem objects.

| object | `it000` | `box_opt` (search, no mask) | `comb_boxinit` | `comb_proj` | `comb_proj_noexplore` | `pure_proj` |
|---|---|---|---|---|---|---|
| row_5 * | 0.210 / 99 | 0.223 / 124 | 0.206 / 88 | 0.205 / 88 | 0.205 / 88 | 0.315 / 149 |
| row_2 * | 0.060 / 32 | 0.064 / 44 | 0.030 / 4 | 0.030 / 4 | 0.030 / 4 | 0.032 / 2 |
| row_6 * | 0.173 / 16 | 0.171 / 0 | 0.146 / 0 | 0.160 / 0 | 0.158 / 0 | 0.173 / 52 |
| side_3 * | 0.049 / 10 | 0.037 / 0 | 0.063 / 0 | 0.062 / 0 | 0.060 / 0 | 0.080 / 0 |
| side_1 * | 0.044 / 1 | 0.044 / 0 | 0.222 / 148 | 0.037 / 0 | 0.038 / 0 | 0.216 / 148 |
| back_2 * | 0.074 / 0 | 0.075 / 0 | 0.040 / 0 | 0.035 / 0 | 0.035 / 0 | 0.111 / 40 |
| back_3 | 0.088 / 0 | 0.155 / 0 | 0.188 / 0 | 0.191 / 0 | 0.196 / 0 | 0.289 / 0 |
| row_3 | 0.139 / 0 | 0.151 / 0 | 0.155 / 0 | 0.154 / 0 | 0.157 / 0 | 0.150 / 0 |
| side_2 | 0.018 / 0 | 0.018 / 0 | 0.016 / 0 | 0.017 / 0 | 0.016 / 0 | 0.017 / 0 |
| **problem objects** | 0.101 / 158 | 0.102 / 168 | 0.118 / 240 | 0.088 / 92 | 0.088 / 92 | 0.154 / 391 |
| all box objects | 0.095 / 158 | 0.104 / 168 | 0.118 / 240 | 0.099 / 92 | 0.100 / 92 | 0.154 / 391 |
| official scorer: position m / yaw rad | 0.113 / 0.239 | 0.123 / 0.283 | 0.117 / 0.198 | 0.116 / 0.180 | 0.117 / 0.180 | 0.154 / 0.371 |

* **Overlap term** (`comb_proj` against `box_opt`, same search): problem objects 0.102 -> 0.088 m, wrong
  yaw 168 -> 92. The gain comes from the mask, not from the optimiser.
* **Search and time priors alone** (`box_opt` against `it000`) are slightly harmful over all objects,
  mostly through `back_3` (+6.7 cm) and the yaw of `row_5` and `row_2`.
* **Segmentation start:** with the box start `side_1` is turned a quarter and displaced for most of the
  run (148 wrong object-images); the projected start avoids this. On the other objects the two differ
  little in pose, and `row_6` position is even better with the box start (0.146 against 0.160 m) although
  its masks are much worse (section 6).
* **Exploration:** with and without give the same wrong-yaw counts and per-object positions within
  5 mm. The disagree-and-widen branch fired on only 6, 3 and 2 steps of tracks older than 6 boxes (per
  variant); narrowing fired 111, 91 and 73 times. So narrowing makes no difference here, and the test
  says little about the widening half of the idea.
* **Combined against pure overlap:** pure overlap is far worse (position 0.154 m, wrong yaw 391). The
  box edges are needed. `row_2` is the object where overlap alone does as well.

## 5. Per object and by range (`comb_proj`)

Position mean m / wrong yaw, `it000` -> method, all images.

| object | identity | noise_s0 | later_start_a |
|---|---|---|---|
| row_5 * | 0.210/99 -> 0.205/88 | 0.324/135 -> 0.322/136 | 0.198/83 -> 0.221/105 |
| row_2 * | 0.060/32 -> 0.030/4 | 0.024/4 -> 0.018/4 | 0.101/0 -> 0.062/0 |
| row_6 * | 0.173/16 -> 0.160/0 | 0.098/43 -> 0.081/14 | 0.100/0 -> 0.076/19 |
| side_3 * | 0.049/10 -> 0.062/0 | 0.063/14 -> 0.053/2 | 0.069/71 -> 0.040/11 |
| side_1 * | 0.044/1 -> 0.037/0 | 0.060/7 -> 0.038/4 | - |
| back_2 * | 0.074/0 -> 0.035/0 | 0.055/64 -> 0.069/0 | 0.035/0 -> 0.043/0 |
| back_3 | 0.088/0 -> 0.191/0 | 0.160/0 -> 0.274/0 | 0.189/0 -> 0.202/0 |
| row_3 | 0.139/0 -> 0.154/0 | 0.191/0 -> 0.164/0 | 0.166/0 -> 0.168/0 |
| side_2 | 0.018/0 -> 0.017/0 | 0.021/0 -> 0.017/0 | 0.162/0 -> 0.116/0 |

Problem objects by range: share of yaws within the band tolerance; position mean m (object-images).

| band (tolerance) | identity | noise_s0 | later_start_a |
|---|---|---|---|
| near (10 deg) | 91% -> 99%; 0.043 -> 0.033 (256) | 95% -> 98%; 0.042 -> 0.028 (254) | 100% -> 100%; 0.101 -> 0.062 (105) |
| mid (20 deg) | 80% -> 98%; 0.046 -> 0.042 (205) | 63% -> 98%; 0.044 -> 0.048 (205) | 59% -> 96%; 0.046 -> 0.038 (160) |
| far (45 deg) | 74% -> 80%; 0.161 -> 0.141 (443) | 58% -> 66%; 0.168 -> 0.159 (442) | 66% -> 51%; 0.134 -> 0.130 (260) |
| near, boxed images only | 78% -> 99%; 0.053 -> 0.030 (92) | 91% -> 97%; 0.033 -> 0.023 (69) | 100% -> 100%; 0.102 -> 0.064 (77) |

The clearest gains are mid-range yaw and near-range position of the problem objects, on all three
variants. Official instants, in view, problem objects: position 0.106 -> 0.086, 0.100 -> 0.095,
0.081 -> 0.072 m; wrong yaw 21 -> 11, 44 -> 23, 16 -> 19. All other tables:
`experiments/results/mask_fit_objects.md`.

![fits](evidence/images/maskfit_fits.png)

Per problem object, the view where the method gained (left) and lost (right) most position against
`it000` (`identity`, picked after the results). Colours as above.

## 6. Segmentation quality and self-confirmation

IoU with the proxy mask, mean, box start -> projected start, over the views where the projected start
was used (`experiments/results/mask_fit_segmentation.md`). In brackets: views; of them better / worse
by more than 0.05 with the projected start.

| state of the previous estimate | identity | noise_s0 | later_start_a |
|---|---|---|---|
| right | 0.808 -> 0.832 (691; 112 / 20) | 0.792 -> 0.819 (441; 81 / 16) | 0.810 -> 0.829 (400; 57 / 19) |
| wrong position | 0.703 -> 0.785 (64; 29 / 5) | 0.793 -> 0.809 (76; 11 / 5) | 0.752 -> 0.737 (23; 2 / 3) |
| wrong yaw | 0.795 -> 0.841 (35; 7 / 1) | 0.798 -> 0.842 (54; 7 / 1) | 0.784 -> 0.836 (64; 19 / 1) |
| all | 0.799 -> 0.829 (790) | 0.792 -> 0.820 (571) | 0.804 -> 0.826 (487) |

* Medians barely move (0.825 -> 0.834 on `identity`). The mean gain is mostly `row_6` (median
  0.59 -> 0.82, 0.59 -> 0.80, 0.60 -> 0.78), where the box start takes other things inside the box.
  `back_2` is slightly worse with the projected start on `identity` (2 better, 13 worse).
* **Pull towards the own estimate** (IoU of the mask with the previous estimate minus with the truth),
  projected against box start, when the previous estimate is wrong: position 0.040 / 0.048,
  0.060 / 0.058, 0.012 / 0.018; yaw 0.005 / 0.007, 0.000 / -0.001, 0.005 / 0.013. The projected start
  does not pull more. Right and quarter-turned silhouettes are so alike that this test has little power
  for yaw. The one cell where the projected start is worse in quality (wrong position on
  `later_start_a`, 23 views) is small.
* The projected start was used on 90% to 93% of the non-first views; the fallbacks are mostly because the
  projection disagreed with the box.
* **Lock-in over time** (`experiments/results/mask_fit_lockin.md`; `comb_proj` against `it000`). A right
  yaw turns wrong within 10 boxed views far less often (10/498 against 40/458, 16/316 against 35/267,
  5/241 against 13/254). A wrong yaw is right 10 views later less often on two variants (29% against
  44%, 18% against 18%, 24% against 35%). Long cases: `row_5` yaw on `later_start_a` (wrong for 105
  images in a row, `it000` 63), `back_3` position on `noise_s0` (over 25 cm for 102 images, `it000` 10),
  `row_5` position on `identity` (76 images, `it000` 78). These are persistence of the whole method
  (time priors, slow size, confidence taken against the own estimate); the study does not isolate the
  mask seed as their cause.

## 7. What failed, and why

* **`back_3` (square pallet, always far).** On `identity` the estimate ends with a larger footprint than
  `it000`'s (1.13 x 1.07 m against 0.86 x 0.86, truth 1.02 x 1.02; table added after the results,
  `experiments/results/mask_fit_final_sizes.md`). `box_opt` ends at nearly the same size without any
  mask, and accounts for about two thirds of the mean loss (6.7 of 10.3 cm). The likely reason, not
  tested separately: the size is set early near the class prior (1.08 m) and the slow-size penalty keeps
  it. In addition the mask prefers `it000`'s silhouette to the true one on 98% of `back_3`'s views.
* **The mask often prefers a wrong prism to the true one.** Share of views whose mask has a higher IoU
  with the true prism than with `it000`'s box fit (`identity`): `back_3` 2%, `side_2` 8%, `side_3` 12%,
  `row_6` 16%, `back_2` 23%, `row_2` and `row_5` 66%, `side_1` 67%, `row_3` 82%. Either the assets do
  not fill their `size_m` prisms or GrabCut is biased; without ground-truth masks the two cannot be
  separated. This bounds what an overlap fit can do here.
* **`row_5`** (behind a drum and the person): position unchanged on two variants and worse on one; yaw
  better on `identity`, unchanged on `noise_s0`, worse on `later_start_a`. Little of it is visible, and
  the occluders are only as good as the estimates and the 0.5 m person cylinder.
* **The confidence gate hardly acts:** `g = 0` on 23 of 848 steps (`identity`), 10 and 0 elsewhere.
  This confidence does not protect objects whose masks mislead, such as `back_3`.
* **GrabCut** sometimes floods most of the region, with either start (first and last pair of the first
  image).

## 8. Run time

Python on a shared 8-core machine with another session's load (load average up to about 22), two jobs;
indicative only.

| configuration | s per image, mean (p95) | s per fit |
|---|---|---|
| `comb_proj` identity / noise_s0 / later_start_a | 11.4 (17.5) / 7.7 (13.3) / 8.9 (14.8) | 2.0 / 1.9 / 1.7 |
| `comb_boxinit`, `comb_proj_noexplore` (identity) | 7.3 (10.0) | 1.3 |
| `pure_proj` | 6.0 (8.7) | 1.0 |
| `box_opt` | 1.4 (1.9) | 0.24 |

Segmentation is 0.3 to 0.4 s of that (including the analysis-only second mask in `comb_proj`); the rest
is the gradient-free search (up to about 870 objective evaluations per fit, unoptimised). Differences
between configurations with the same work (`comb_proj`, `comb_proj_noexplore`) are mostly machine
load. The baseline's step is of the order of 0.5 s.

## 9. Limitations

* One scene, one robot path. The variants re-use the same recording and are not independent. Held-out
  variants were not used.
* Clean rendering, flat pale floor, saturated colours, exact poses and calibration. A real camera would
  segment worse; the results are probably optimistic.
* No ground-truth masks: segmentation quality is against projected true prisms, which overstate loaded
  pallets. The same mismatch affects the objective itself.
* **Not a full closed loop:** association, births, merges, confirmation, the box term's occlusion flags,
  drums and the person come from `it000`. In a solver the new estimates would change them.
* One set of parameters, chosen by reasoning and never tuned: the mask weight, the temporal widths, the
  slow-size width and the confidence ramps are uncalibrated. The result says that this setting fails,
  not that no setting could pass.
* Near range rests mainly on `row_2`. Object-images without a box repeat the last estimate, so one
  decision can count more than a hundred times (`side_1`).
* "Size from the class prior, changing slowly" was implemented as a per-step penalty on top of the
  solver's own size prior; other readings of the design are possible.

## 10. Recommendation

**Do not put it into the solver now; no planned iteration JSON was written.** The pre-declared test fails
on all three variants, official in-view position gets slightly worse on two of them, the method is more
than ten times slower than the baseline step, it would add OpenCV to the solver, and one ingredient
(exploration) showed no effect.

The yaw result is nevertheless the first image-based gain in this project that appears on all three
variants (pooled wrong-yaw 158 -> 92, 267 -> 160, 154 -> 135), unlike the earlier selector and contour
tests. A further **offline** round looks worthwhile, each step newly pre-declared and, on these variants,
labelled exploratory:

1. keep the overlap term and the projected start, drop the exploration modes, and replace the per-step
   size penalty by the solver's own size handling (aimed at `back_3`);
2. a confidence that does not depend on the own estimate, so that the gate can actually fall back;
3. a better segmenter, or object shapes that match the visible assets, before expecting more from
   overlap on pallets;
4. use the held-out variants only once, for a configuration that passes on the development ones.

## 11. Deviations and post-result additions

* No parameter, threshold or configuration changed after commit `eedb8a2`. The control `box_opt` was
  part of that pre-declaration.
* Added after the results: the final-size table, the choice of views in the two images, the count of
  exploration modes on mature tracks, and the reading of `box_opt` against `back_3`.
* Before the full run, one timing run over the first 51 images of `identity` was made (only run time was
  read). The analysis code was first exercised on the finished main `identity` run while the ablations
  were still running; the method was not changed.

## 12. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/image_feasibility/requirements.txt
RUN=<path to experiments/runs/it000_baseline_refactor>
.venv/bin/python -m unittest discover -s experiments/mask_fit      # 10 tests, no recording needed
.venv/bin/python experiments/mask_fit/method.py $RUN --jobs 2      # about 1.5 h on a loaded machine
.venv/bin/python experiments/mask_fit/analyse.py $RUN              # experiments/results/mask_fit_*
.venv/bin/python experiments/mask_fit/overlays.py $RUN             # docs/evidence/images/maskfit_*
```

Environment: Python 3.13, numpy 2.2.6, scipy 1.15.3, opencv-python-headless 5.1.0.95. Seeds are fixed;
re-running the first 20 images of `identity` reproduced all 203 estimates bit for bit. Tests cover the
sub-pixel IoU against a fine raster, determinism, causality (changing every later image, pose and trace
row leaves earlier estimates unchanged), running without a ground-truth directory, and the refusal of
held-out variants. The cache under `experiments/mask_fit/cache/` is git-ignored.
