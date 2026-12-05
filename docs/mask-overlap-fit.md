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
