# Image-evidence feasibility study

Offline analysis of the recorded `it000_baseline_refactor` run. No solver change. Ground truth is
read by analysis tooling only (`experiments/image_feasibility/`).

## 1. Pre-declared thresholds and definitions (committed before any measurement of (a)/(b))

Parameters: `experiments/image_feasibility/params.json`.

**Hypotheses.** At every image where an `it000` track exists, two candidate fits: the lowest cost
of the solver's own cost function over all of the track's boxes so far, with the long axis within 45
degrees of the solver's current long axis (`keep`) and of its perpendicular (`turn`). Both are
causal and use no ground truth. A candidate is *right* if its long axis is within 45 degrees of the
true one. Images where both or neither candidate is right are counted and left out.

**Objects.** Static box-shaped objects with a track. Drums have no yaw; `row_3` and `back_3` are
square by ground truth (quarter turns are equal) and cannot be wrong by more than 45 degrees.

**Image sets** (object-images; an image without a box of the object uses the latest fit):

* *bad set*: the `it000` yaw is wrong and the box-fit cost prefers or ties the wrong candidate
  (`cost_wrong - cost_right <= 1.0`);
* *good set*: the `it000` yaw is right.

**Image score** of a candidate at time t: mean over the track's boxed images up to t of the score of
the candidate rendered from that image's robot pose. The higher mean is picked.

**Thresholds.** A score is feasible as a selector if it picks the **right** candidate on at least
**60%** of the bad set and the **wrong** one on at most **5%** of the good set. Reported per object,
pooled over all objects, and pooled without `row_5`. "Passes" means both thresholds on both poolings;
"passes partly" on one pooling only. Primary variant: `identity`; other development variants are
reported separately.

**Primary scores** (one per question; everything else is secondary, and a secondary pass needs
confirmation before it is relied on):

| id | score | question |
|---|---|---|
| S1 | silhouette IoU, projected box against the segmented mask | (a), primary |
| S2 | S1 without pixels of occluders predicted from the solver's own estimate of that time | (b), primary |
| S3 | S1 without pixels of true occluders | (b), upper bound |
| S4 | share of the silhouette outline supported by image edges (with S2's don't-care) | (a), secondary |
| S5 | as S4 for all visible box edges, inner edges included | (a), secondary |
| S6 | photometric consistency of the candidate's surface across views | (a), secondary (appearance) |
| H1 | S2 where the cost difference is within 1.0, else the cheaper candidate | combined, secondary |
| C1 | box fit with predicted occluder silhouettes: an edge that a predicted occluder moves by more than 2 px is compared two-sided with the predicted *visible* box; other edges as now. Cheaper candidate wins | (b), image-free |

C1 is refitted at every fifth image only (run time); its sets are the bad and good sets restricted
to those images.

**Questions (c), (d), (e)** are descriptive; their settings (yaw grid, prominence, what counts as the
true minimum, near-square null policies) are fixed in `params.json`.

**Added after S1-S6 had been seen (exploratory, parameters committed before running):** `F1`, the
box fit plus a silhouette-contour term, and `F2`, the contour term and priors alone, as fit losses
for the two candidates (causal don't-care; at most 30 views; every tenth image). Same image sets,
restricted to those images.

### 1.1 Yaw accuracy by range (item f): definitions, committed before computing the metric

An additional metric in analysis tooling only; the official scorer and the existing acceptance
criteria are unchanged. **The bands and tolerances are an assumption** (the owner's proposal that
closer objects need a better heading, e.g. for a forklift approach), not a requirement of the
assignment.

| band | range | yaw tolerance |
|---|---|---|
| near | below 4 m | 10 deg |
| mid | 4 to 8 m | 20 deg |
| far | above 8 m | 45 deg |

* **Range**: floor distance from the robot frame origin to the nearest point of the **true**
  footprint (the camera is 1.26 m ahead of that origin).
* **Yaw error**: against ground truth modulo its `yaw_symmetry_rad` (a quarter turn is free for the
  two square pallets). Static objects other than drums.
* **Population**: every image from the object's first box on, and the official instants. Each is
  *within*, *outside*, *yaw null* (an estimate without yaw) or *missing* (no estimate of the class
  within 1 m). Share within tolerance is given over estimates with a yaw, and over all due.
* **Yaw lock range**: for an object that gets at least 1 m closer than where it was first boxed, over
  the images up to its closest approach: the true range at the first image from which the yaw stays
  within the near tolerance (10 deg) through the closest approach; "not locked" if it is outside at
  the closest approach.
* **Selectors in a band**: the candidate a score picks, judged with the band's tolerance.

Ranges were looked at before fixing this (`experiments/image_feasibility/ranges.py`, no estimates):
nearest-point ranges run from 1.4 to 15.2 m, so the proposed bands were kept unchanged. Only three
objects ever come within 4 m (`row_2`, `side_1`, `side_2`). Overall wrong-yaw counts per object
(over 45 deg, from phase 1 and sections (a)-(b)) were already known when this was written.

## 2. Summary

Primary variant `identity` unless said otherwise. All variants re-use one recording, so they are not
independent samples.

* **No image score passes the pre-declared thresholds**, on `identity` or on any of six other
  development variants. Several often pick the right orientation on the bad set, but every one picks
  the wrong one on far more than 5% of the good set.
* **Why:** the two box-fit candidates project to almost the same silhouette (median difference 0.03 to
  2 px along the outline): refitted position and size absorb the quarter turn. At the *true* position
  and size the silhouette does separate the orientations (all non-square objects but `row_6`, on 100%
  of fits). A perfect proxy mask in place of the segmentation still does not pass (post hoc).
* **(b), image-free (`C1`)**: occluder silhouettes predicted from the solver's own estimate, used
  inside the box fit. On `identity` it misses the thresholds narrowly (bad set 67% but good set 7%
  pooled; 56% and 4% without `row_5`). **Its yaw gain did not replicate** on `noise_s0` (45% / 9%) or
  `later_start_a` (17% / 24%). Its `row_5` position gain did, on all three (cheaper candidate 0.215 ->
  0.137, 0.320 -> 0.191, 0.201 -> 0.162 m).
* **(c)** The truth is among the two cheapest yaw minima at 97% of sampled instants (99% at 45 deg).
  K = 2 is enough; K = 3 or 4 adds about 1%.
* **(d)** `row_6` cannot be resolved from the views it gets. No `yaw: null` rule pays off overall.
* **(e)** The nearest-footprint distance is **not** better estimated than the centre (absolute mean
  0.109 vs 0.108 m, all images), and it errs towards "farther than it is".
* **(f)** Share of yaws within the assumed tolerance: near 93%, mid 88%, far 77%. The recording
  supports the near band weakly (three objects).
* **Recommendation:** `it060` (predicted occlusion in the fit), for position behind occluders more
  than for yaw, with modest expectations; then `it061` (revised two-hypothesis yaw). No image-based
  iteration now.

| id (identity) | bad: right (>= 60%) | good: wrong (<= 5%) | w/o `row_5` bad: right | w/o `row_5` good: wrong | verdict |
|---|---|---|---|---|---|
| cost (reference) | 26/158 (16%) | 65/898 (7%) | 25/59 (42%) | 50/847 (6%) | fails |
| S1 silhouette | 48/158 (30%) | 364/898 (41%) | 48/59 (81%) | 331/847 (39%) | fails |
| S2 causal don't-care | 83/158 (53%) | 327/898 (36%) | 49/59 (83%) | 298/847 (35%) | fails |
| S3 true don't-care | 148/158 (94%) | 321/898 (36%) | 53/59 (90%) | 297/847 (35%) | fails |
| S4 outline edges | 99/158 (63%) | 321/898 (36%) | 26/59 (44%) | 298/847 (35%) | fails |
| S5 all visible edges | 98/158 (62%) | 290/898 (32%) | 25/59 (42%) | 287/847 (34%) | fails |
| S6 photometric | 97/158 (61%) | 289/898 (32%) | 40/59 (68%) | 261/847 (31%) | fails |
| H1 cost, S2 on ties | 57/158 (36%) | 326/898 (36%) | 48/59 (81%) | 292/847 (34%) | fails |
| C1 image-free occlusion (every 5th image) | 20/30 (67%) | 13/187 (7%) | 5/9 (56%) | 7/177 (4%) | fails, narrowly |
| C1t true occluders (every 5th) | 18/30 (60%) | 30/187 (16%) | 6/9 (67%) | 25/177 (14%) | fails |
| F1 box + contour (every 10th, exploratory) | 4/16 (25%) | 21/96 (22%) | 4/5 (80%) | 17/91 (19%) | fails |
| F2 contour only (every 10th, exploratory) | 5/16 (31%) | 29/96 (30%) | 5/5 (100%) | 24/91 (26%) | fails |

Full per-object tables are in `experiments/results/image_feasibility_selectors.md`,
`..._selectors_variants.md`, `..._refit_C1_C1t.md` and `..._refit_F1_F2.md`.

## 3. Method, segmentation quality, cost

* **Segmentation:** OpenCV GrabCut, initialised from the detection box widened by 8% (12% below),
  parameters fixed in advance. New analysis-only dependency, pinned in
  `experiments/image_feasibility/requirements.txt` (`opencv-python-headless==5.1.0.95`). No model was
  downloaded.
* **No ground-truth masks exist.** Quality is measured against a proxy: the projected true prism less
  nearer true prisms (and a cylinder for the person). The proxy overstates pallets, whose stacked loads
  do not fill the prism, and does not know the person's arms.

| object (identity) | class | boxes | IoU median / p10 | share < 0.5 | median where over 5% hidden | detection rectangle as mask, median |
|---|---|---|---|---|---|---|
| row_2 | container | 111 | 0.92 / 0.77 | 2% | - | 0.73 |
| side_2 | case | 51 | 0.85 / 0.83 | 0% | - | 0.77 |
| row_3 | pallet | 122 | 0.84 / 0.70 | 5% | 0.71 | 0.70 |
| row_5 | container | 97 | 0.84 / 0.00 | 27% | 0.84 | 0.75 |
| back_3 | pallet | 128 | 0.83 / 0.66 | 9% | 0.70 | 0.75 |
| side_1 | case | 15 | 0.82 / 0.66 | 0% | - | 0.72 |
| back_2 | container | 128 | 0.81 / 0.77 | 0% | 0.80 | 0.74 |
| side_3 | pallet | 91 | 0.81 / 0.61 | 2% | 0.65 | 0.66 |
| row_6 | pallet | 123 | 0.59 / 0.33 | 20% | 0.59 | 0.52 |

![segmentation](evidence/images/imgfeas_segmentation.png)

Mask (green), proxy outline (yellow), detection box (white). Failures seen: an empty mask on a mostly
hidden `row_5`; GrabCut taking the person who stands inside `row_6`'s box.

* **Predicted don't-care against the true one:** it covers 73% to 93% of the truly covered pixels of
  each occluded object (precision 75% to 97%); `side_3` is worst.
* **Runtime** (Python on a shared, often heavily loaded 8-core machine; indicative only): GrabCut
  71 ms per box, about 0.4 s per image for the box objects, which alone is of the order of the
  baseline's step time (p50 about 0.5 s when profiled). Don't-care 1.7 ms per box. Per candidate and
  view: silhouette 0.33 ms, edges 0.92 ms, photometric 0.10 ms; rescoring a 150-view history for two
  candidates costs about 0.1 s per object per image. `C1` refits took 14 s per fit step (both
  candidates, unoptimised polygon code), contour refits about 3 s.
* **Dependence on the simulator:** flat pale floor, saturated object colours, fixed lighting, no motion
  blur or sensor noise visible, exact poses and calibration. A real warehouse would likely segment
  worse, so the image-based results are probably optimistic.

## 4. (a) Silhouette, edge and appearance evidence

Identity results are in section 2. Six other variants (same images, different detections or timing),
pooled; no score passes on any single variant either:

| score | bad: right | good: wrong | w/o `row_5` bad: right | w/o `row_5` good: wrong |
|---|---|---|---|---|
| cost | 39/1128 (3%) | 261/4426 (6%) | 31/384 (8%) | 235/4359 (5%) |
| S1 | 283/1128 (25%) | 1446/4426 (33%) | 273/384 (71%) | 1384/4359 (32%) |
| S2 | 499/1128 (44%) | 1383/4426 (31%) | 281/384 (73%) | 1341/4359 (31%) |
| S3 | 858/1128 (76%) | 1228/4426 (28%) | 288/384 (75%) | 1193/4359 (27%) |
| S4 | 750/1128 (66%) | 1038/4426 (23%) | 263/384 (68%) | 1026/4359 (24%) |
| S5 | 827/1128 (73%) | 698/4426 (16%) | 238/384 (62%) | 680/4359 (16%) |
| S6 | 700/1128 (62%) | 1014/4426 (23%) | 242/384 (63%) | 969/4359 (22%) |

The bad set is defined by the cost preferring or tying the wrong candidate, so the cost's own "right"
share there is low by construction; what matters is each score against the two thresholds. If a score
alone chose between the candidates it would produce more wrong object-images than `it000` has
(identity: 331 to 475 against 159).

### Why it fails (post hoc, `image_feasibility_diagnostics.md`)

* **The candidates look alike.** Median pixels of silhouette difference per outline pixel: `row_6`
  0.03, `side_3` 0.08, `side_1` 0.63, `back_2` 0.70, `row_5` 0.96, `side_2` 1.45, `row_2` 1.95. A
  segmentation bias of a pixel or two decides the pick.
* **At the true position and size** the silhouette (S2) favours the correct yaw on 100% of fits for
  `row_2`, `row_5`, `back_2`, `side_1`, `side_2` and `side_3`, but on 1% for `row_6`. "The correct yaw
  scores best" holds for the geometry, not for the fitted candidates.
* **Perfect segmentation would not be enough:** with the proxy mask in place of GrabCut on the same
  candidates, bad set right 57/158 (36%; 50/59 without `row_5`), good set wrong 247/898 (28%).
* **Switching only on a clear image advantage** (keep `it000` unless the other candidate scores higher
  by delta) trades one error for the other. The best seen, S6 with delta 1 grey level: 161 wrong
  object-images against 159 (without `row_5`: 43 against 59), fixing 17% of the bad set and breaking
  3% of the good one. The delta was chosen after seeing the data and the bad-set share is far below
  60%; this is not evidence for an iteration.

![candidates](evidence/images/imgfeas_candidates.png)

Right candidate (cyan), wrong (red), mask (green), predicted don't-care (magenta).

### As a fit loss or an extra term

`F1` (box fit plus contour term) and `F2` (contour and priors only) were added after S1-S6 had been
seen. Both fail as selectors and **make position worse**: mean static position error of the cheaper
candidate, `identity`, every tenth image: box fit 0.095 m, `F1` 0.138 m, `F2` 0.209 m. The exception
is the clean, unhidden container `row_2`, where `F1` improves 0.056 to 0.032 m. A contour term could
be worth revisiting only behind a per-view quality gate and with a better segmenter; not proposed now.

### Appearance

Containers have fork openings, side ribs and lid recesses; pallet loads have carton seams. A template
of these would be specific to this simulator's assets and was not built. The generic test, photometric
consistency of the candidate's surface across views (S6), does well on `back_2` (0 of 151 good images
wrong on `identity`) but pools at 22% to 31% wrong on the good set, and at the true geometry prefers
the wrong yaw for `row_5` (a drum covers much of it) and `row_6`.

### A ground-truth oddity: `row_6`

`row_6`'s detection boxes are narrower than its projected true prism (xmin +2.5 px, xmax -2.2 px,
median signed difference) and their top is 4.3 px higher. Swapping the two sides of `size_m` fits the
boxes slightly better (mean absolute edge error 3.4 against 3.9 px), and the segmented silhouette
prefers the quarter turn at the true position. Either the asset's visible outline differs from
`size_m`, or the orientation of this asset in the ground truth is off. This study cannot decide which;
read `row_6` yaw results with that in mind. Scorer and ground truth were not changed.

![row_6](evidence/images/imgfeas_row6_truth_vs_turned.png)

True prism (green), turned a quarter (red).

### Option not taken

A promptable pretrained segmentation model (box prompt) would probably segment better than GrabCut. It
was not downloaded. Given the proxy-mask diagnostic, better masks alone would not make silhouette
selection between box-fit candidates pass.

## 5. (b) Occluders as "don't care", and the image-free variant

* **In the image score:** removing predicted occluder pixels raises the bad-set share from 30% (S1) to
  53% (S2), and with true occluders to 94% (S3); almost all of that is `row_5` (0% -> 34% -> 96%). The
  good set barely moves (41% -> 36% -> 36%). The causal version captures only part of the upper bound.
* **Image-free `C1`:** an edge that a predicted occluder moves by more than 2 px is compared two-sided
  with the predicted visible box. Where no predicted occluder moves an edge (`row_2`, `side_1`,
  `side_2`) the cost is unchanged.

| identity, every 5th image | current cost | C1 | C1t |
|---|---|---|---|
| bad set: picks right | 5/30 | 20/30 | 18/30 |
| good set: picks wrong | 14/187 | 13/187 | 30/187 |
| wrong object-images if it chose (`it000`: 30) | 39 | 23 | 42 |
| position of the cheaper candidate, m (`it000`: 0.092) | 0.092 | 0.080 | 0.098 |
| `row_5` position, m (`it000`: 0.214) | 0.215 | 0.137 | 0.152 |
| `side_3` position, m (`it000`: 0.058) | 0.058 | 0.055 | 0.154 |

**Replication on two other variants** (run after `identity` had been seen and `it060` drafted;
`image_feasibility_refit_C1.md`):

| every 5th image | `identity` | `noise_s0` | `later_start_a` | pooled |
|---|---|---|---|---|
| bad set: picks right, current cost | 5/30 | 7/53 | 1/30 | 13/113 (12%) |
| bad set: picks right, C1 | 20/30 | 24/53 | 5/30 | 49/113 (43%) |
| good set: picks wrong, current cost | 14/187 | 11/162 | 10/101 | 35/450 (8%) |
| good set: picks wrong, C1 | 13/187 | 15/162 | 24/101 | 52/450 (12%) |
| wrong object-images: `it000` / cost chooses / C1 chooses | 30 / 39 / 23 | 53 / 57 / 44 | 30 / 39 / 49 | 113 / 135 / 116 |
| position, cheaper candidate: cost -> C1, m | 0.092 -> 0.080 | 0.095 -> 0.080 | 0.133 -> 0.137 | |
| `row_5` position: cost -> C1, m | 0.215 -> 0.137 | 0.320 -> 0.191 | 0.201 -> 0.162 | |

So C1 is a better chooser than the current cost on two of three variants, no better than `it000` (with
its hysteresis) on yaw overall, and consistently better on `row_5` position. On `later_start_a`,
`row_6` and `side_3` get worse (position and, for `row_6`, yaw).

* **The "upper bound" `C1t` is not one.** With true occluders `side_3` gets much worse. A possible
  reason, not verified: the visible-box rule treats a true prism as an exact hider although the real
  asset outlines differ from their prisms, and which edges count as moved is decided at the solver's
  estimate.
* **Limits:** the person is a 0.5 m body cylinder (outstretched arms are not predicted); walls,
  pillars and anything the world model does not hold are invisible to it; a wrong or duplicate track
  would act as a false occluder. The comparison is between two sector candidates at sampled instants,
  not a run of a modified solver.

## 6. (c) How many yaw hypotheses

Full sweep: yaw 0 to 175 deg in 5 deg steps, position, size and height re-optimised, every fifth
image (`identity`). Distinct minima: prominence at least 0.5 cost units.

| object | minima per instant (count: instants of 31) | truth in best 1 / 2 / 3 / 4 (22.5 deg) | cost of 2nd minus 1st minimum, median |
|---|---|---|---|
| row_5 | 2: 22, 3: 9 | 26 / 94 / 100 / 100% | 10.0 |
| row_2 | 2: 19, 3: 8, 4: 3, 5: 1 | 81 / 100 / 100 / 100% | 15.5 |
| row_6 | 2: 16, 3: 8, 4: 7 | 90 / 100 / 100 / 100% | 0.02 |
| side_3 | 2: 31 | 94 / 100 / 100 / 100% | 0.08 |
| side_1 | 2: 4, 3: 27 | 90 / 90 / 90 / 90% (45 deg: 97 / 100%) | 0.00 |
| back_2 | 2: 6, 3: 24, 5: 1 | 81 / 100 / 100 / 100% | 0.68 |
| all (186) | 2: 98, 3: 76, 4: 10, 5: 2 | 77 / 97 / 98 / 98% (45 deg: 78 / 99 / 100 / 100%) | 0.21 |

* More than two minima is common (47% of instants), but a third one almost never holds the truth.
* The pair used in sections 4 and 5 (within 45 deg of the current long axis, and of its
  perpendicular) contained exactly one right candidate on all 1057 `identity` object-images. **K = 2
  as that quarter-turn pair is sufficient**; what is missing is evidence to choose, not hypotheses.
* Near ties (`row_6`, `side_3`, `side_1`) stay ties for any K. For `side_1`, mostly cut by the image
  border, two orientations reach the same cost to two decimals; presumably position absorbs the turn
  when only two edges are free of the border.
* Image scores as the chooser among the K cheapest minima do not help overall (share of instants
  wrong: cost 22%, `it000` 16%, S2 best of 2/3/4: 24/24/26%, S6: 38/40/42%), though S2 clears `row_2`
  (19% -> 0%) and helps `row_5` (74% -> 52-58%).

## 7. (d) Near-square footprints

Ground truth marks only `row_3` and `back_3` as square. `row_6` (1.36 x 1.15, ratio 1.18) and
`side_3` (1.33 x 1.12, ratio 1.19) are not, but the pallet prior (1.08 x 1.08 for both sides) gives the
fit no preference, and their estimates are often nearly square on wrong images.

**What noise-free boxes of the true prism could say** (the solver's own cost; `identity` poses):

| object | bearing from the long axis seen, deg | cost of quarter turn minus right | chance of right pick, independent noise (optimistic) | sigma of length - width, m (true difference) |
|---|---|---|---|---|
| row_6 | -81 to -79 | 0.40 | 67% | 0.22 (0.21) |
| side_3 | -22 to -8 | 1.92 | 84% | 0.07 (0.21) |
| row_2 | 26 to 56 | 11.45 | 99% | 0.04 (0.20) |
| row_5 | -79 to -76 | 2.83 | 88% | 0.07 (0.20) |
| back_2 | 12 to 22 | 3.54 | 91% | 0.06 (0.20) |

With invented views (20 boxes at 4 m): for the two pallets an end-on view, a single diagonal view or a
30 deg arc round the end give a cost gap of about zero; a 90 deg arc centred on a diagonal, or more,
gives 4 to 6. Containers, whose priors differ in length and width, resolve from any of these except a
pure diagonal view. So views from different bearings can resolve the pallets; `row_6` does not get
them on this path (about 2 deg of bearing change). `side_3` could be resolved weakly in principle, and
with real noise and a load narrower than its prism it often is not. Image evidence: at the true
geometry the silhouette separates `side_3` but not `row_6` (section 4); between fitted candidates it
is not reliable for either.

**Reporting `yaw: null`** (applied to `it000`'s estimates, all 8 development variants; scorer
unchanged):

| rule | yaw coverage | wrong share among reported | withheld: wrong / right | `row_6` coverage, wrong reported | `side_3` coverage, wrong reported |
|---|---|---|---|---|---|
| always report | 100% | 14% | - | 100%, 10% | 100%, 17% |
| null if length - width < 0.05 m | 86% | 15% | 155 / 1372 | 58%, 3% | 58%, 24% |
| null if < 0.10 m | 75% | 16% | 269 / 2488 | 49%, 0% | 39%, 16% |
| null if < 0.15 m | 68% | 17% | 319 / 3259 | 39%, 0% | 30%, 19% |
| null if ratio < 1.1 | 76% | 16% | 267 / 2431 | 48%, 0% | 40%, 16% |
| null if candidates' cost differs < 1 (`identity` only) | 31% | 22% | 67 / 869 | 0%, - | 15%, 0% |

* A withheld yaw is **not a coin flip**: only 7% to 10% of withheld estimates are wrong, less than the
  14% overall, because the axis prior and the hysteresis usually hold the right one. Much of what is
  withheld belongs to the truly square pallets, where any quarter is right.
* Null is more honest only if the consumer counts a wrong quarter turn as several times (here about
  nine) worse than a missing yaw. For `row_6` alone the size rule would remove all its wrong yaws at
  half its coverage; for `side_3` the size rules do not separate right from wrong. A threshold picked
  for `row_6` on this recording would be fitted to it. **No iteration is drafted.**

## 8. (e) Footprint centre or nearest footprint point

The required output is the footprint centre (`conventions.md`); it is what a submission is scored on.
As an additional, tooling-only metric the distance from the robot origin to the nearest point of the
estimated footprint was compared with the same distance for the true footprint (`it000`, static
objects, drums included; signed = estimate minus truth, positive = believed farther than it is):

| scope (8 variants) | n | centre position error mean / p95 | range to centre: signed, abs mean | nearest distance: signed, abs mean / p95 | position of the nearest point, mean | nearest overestimated by > 10 cm |
|---|---|---|---|---|---|---|
| official instants, in view | 2002 | 0.121 / 0.356 | +0.027, 0.113 | +0.065, 0.123 / 0.340 | 0.190 | 36% |
| official instants, out of view | 835 | 0.068 / 0.307 | +0.022, 0.052 | +0.052, 0.070 / 0.264 | 0.108 | 19% |
| all images | 13691 | 0.108 / 0.354 | +0.022, 0.097 | +0.057, 0.109 / 0.327 | 0.167 | 30% |
| all images, boxed | 7446 | 0.126 / 0.378 | +0.017, 0.117 | +0.052, 0.124 / 0.355 | 0.191 | 33% |
| all images, not boxed | 6245 | 0.087 / 0.322 | +0.029, 0.073 | +0.063, 0.091 / 0.289 | 0.139 | 27% |

| object (all images) | centre error mean | nearest abs mean | nearest signed mean |
|---|---|---|---|
| back_1 | 0.050 | 0.054 | +0.041 |
| back_2 | 0.083 | 0.081 | -0.036 |
| back_3 | 0.158 | 0.164 | +0.084 |
| row_1 | 0.078 | 0.083 | +0.080 |
| row_2 | 0.060 | 0.067 | +0.032 |
| row_3 | 0.130 | 0.116 | +0.109 |
| row_4 | 0.114 | 0.096 | -0.070 |
| row_5 | 0.242 | 0.174 | +0.154 |
| row_6 | 0.177 | 0.200 | +0.104 |
| side_1 | 0.048 | 0.036 | +0.032 |
| side_2 | 0.032 | 0.037 | +0.016 |
| side_3 | 0.074 | 0.150 | +0.142 |

* **The nearest-surface distance is not much better estimated than the centre**; overall it is no
  better. It improves for some objects (`row_5`, `row_4`, `row_3`) and is twice as bad for `side_3`.
* It carries a **bias in the unsafe direction** (+6 cm), most clearly on pallets whose footprint is
  estimated too small (final `identity` estimates: `row_6` 1.22 x 0.94 against 1.36 x 1.15, `back_3`
  0.86 against 1.02), which moves the near face away.
* It rests on the assumed 5.5% bottom shortfall: on `no_bottom_bias` the signed mean flips to -0.134 m
  (absolute 0.151 m).
* Operationally: a stop or clearance distance read off the estimated footprint would be optimistic in
  the mean and too far by more than 10 cm in about a third of in-view cases. It needs its own margin
  (p95 of the absolute error about 0.33 m) and cannot be assumed safer than the centre. From the
  camera's floor point instead of the robot origin the figures are alike (0.107, +0.057).

## 9. (f) Yaw accuracy by range

Definitions in section 1.1 (bands and tolerances are an assumption). `it000`, 8 variants pooled.

| band (tolerance) | all images: n, within, error median / p90, over 45 deg | boxed images: within | official instants: n, within |
|---|---|---|---|
| near (10 deg) | 3084, 93%, 2.1 / 7.2, 26 | 88% of 877 | 647, 93% |
| mid (20 deg) | 2900, 88%, 6.5 / 77.7, 348 | 90% of 1855 | 594, 89% |
| far (45 deg) | 5265, 77%, 8.0 / 79.7, 1225 | 82% of 3703 | 1078, 77% |

No estimate had `yaw: null`; missing estimates (no match within 1 m): near 11, mid 19, far 23
object-images.

| object (all images) | near: within of n (over 45) | mid | far |
|---|---|---|---|
| row_2 | 96% of 918 (3) | 78% of 344 (76) | - |
| side_1 | 93% of 1156 (23); boxed only 42% of 100 | - | - |
| side_2 | 90% of 1010 (0) | 100% of 253 | - |
| back_2 | - | 88% of 519 (60) | 99% of 744 (4) |
| row_3 | - | 100% of 918 | 100% of 344 |
| side_3 | - | 76% of 866 (212) | 98% of 396 (7) |
| row_5 | - | - | 13% of 1263 (1086) |
| row_6 | - | - | 90% of 1262 (128) |
| back_3 | - | - | 100% of 1256 |

**Yaw lock range** (`identity`; all variants in `image_feasibility_yaw_range.md`): `side_2` 5.0 m (from
its first box), `side_1` 3.1, `row_2` 3.3 (first boxed at 5.5), `row_3` 5.1, `side_3` 5.9, `back_2`
10.9 (from first box), `back_3` 11.8, `row_6` 12.3, `row_5` never (87 deg wrong at its closest, 8.1 m).
Over all variants 54 of 71 approaches lock. Wrong at the closest approach elsewhere: `row_5` on every
variant, `back_2` on `noise_s0` (78 deg), `side_2` on `later_start_a` (20 deg), and `row_3` / `back_3`
by 10 to 23 deg on several (their closest approach is outside the near band, where 20 or 45 deg would
be the tolerance).

**Completed phase 1 runs** (share within tolerance, all images):

| run | near | mid | far | locked / approached |
|---|---|---|---|---|
| it000 | 93% | 88% | 77% | 54 / 71 |
| c01 no false boxes | 93% | 87% | 77% | 54 / 71 |
| c02 true edges | 90% | 92% | 93% | 69 / 71 |
| c03 fill missing | 94% | 89% | 92% | 69 / 71 |
| c04 all three | 94% | 96% | 93% | 70 / 71 |
| it011a margin 0 | 88% | 87% | 76% | 52 / 71 |
| it011b margin 3 | 89% | 87% | 79% | 55 / 71 |
| it012 no axis prior | 92% | 68% | 62% | 49 / 71 |

**Do the scores help near?** (`identity`, candidate picked, judged with the band tolerance.) Near: no.
`it000` is within on 350/375 and S2 on 214/375, because the image scores flip `side_1`, which is cut
by the border; `C1` is neutral (70/77 against 71/77). Mid: S6 211/238 and H1 217/238 against 196/238,
almost all `row_2`; `C1` 42/48 against 41/48. Far: `C1` 78/92 against 69/92 (`row_5`); the image
scores are worse than `it000`.

**What the recording can support, and priorities.** Only `row_2`, `side_1` and `side_2` come within
4 m; the near band is 212 to 747 object-images per variant, of which few are boxed outside `row_2`,
and variants repeat one path. It has no deliberate approach of the forklift kind. With that caveat,
range weighting does change the picture: `row_5`, two thirds of all wrong-yaw images, is wrong only far
away (it never gets closer than 8.1 m); `row_2`'s large errors are almost all in the mid band (76
against 3 near) and it locks by 3.3 m; near-band misses are mostly early, border-cut views of `side_1`
and a stale 20 deg yaw of `side_2`. If only near yaw mattered, border handling (`it020`, `it051`) would
rank above anything about `row_5`. This metric should be reported next to the official one, not
replace it.

## 10. Recommendation

| order | what | why | status |
|---|---|---|---|
| 1 | `it060_obs_predicted_occlusion` | image-free, deterministic geometry, no new dependency; consistent offline position gain behind an occluder (`row_5`); yaw gain on `identity` only, so its yaw criterion (OA1) may well fail | drafted, `planned` |
| 2 | `it061_yaw_k_hypotheses` (revision of `it010`, which is left unchanged) | K = 2 is enough; best run after `it060` makes the cost favour the right side more often | drafted, `planned` |
| - | report the (e) and (f) metrics alongside the official ones | tooling only, no solver change | available |
| not now | image silhouette / edge / photometric selector or fit loss (S1-S6, H1, F1, F2) | fails the pre-declared thresholds; needs candidates that differ in the image, a quality gate and a better segmenter; costs about 0.4 s per image for segmentation alone | - |
| not now | K = 3 or more hypotheses | third minimum almost never the truth | - |
| not now | `yaw: null` rules | withheld estimates are mostly right | - |

None of the owner's ideas met a pre-declared threshold offline, so neither draft is backed by a pass.
`it060`'s criteria were written after the `identity` result and before the two replication variants, and
were not changed afterwards.

Relative to phase 1's suggested order (observations first: `it020`, `it022`, then `it010`): `it060` is
another observation change and can sit beside `it020` / `it022`; the evidence here does not rank it
above them. (e) strengthens the case for `it022`.

## 11. Limits and deviations

* One recording. `row_5` dominates the counts; `C1`'s case rests largely on it. `C1` was run on three
  of the eight variants, `C1t`, `F1`, `F2`, the sweep and the post-hoc diagnostics on `identity` only.
* The candidates are the best fits of two sectors; none of this simulates a modified solver (no change
  of association, occlusion flags or track history).
* Object-images without a box repeat the latest fit's pick, as in phase 1, so long remembered
  stretches weigh heavily (e.g. `side_1`: one 15-box decision repeated 150 times).
* `C1` / `C1t` were evaluated at every fifth image and `F1` / `F2` at every tenth, with at most 60
  optimiser evaluations.
* `F1` / `F2`, the post-hoc diagnostics and the band view of the selectors were added after results
  had been seen. No pre-declared parameter or threshold was changed.
* The person's true position is interpolated between snapshots; the proxy masks and true don't-care
  inherit that.
* Held-out variants (`reversed`, `later_start_b`) were not used. `loop` was not used for the image
  scores (run time).
* Run times were taken while a second session loaded the same machine (load up to about 95).

## 12. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/image_feasibility/requirements.txt
RUN=<path to experiments/runs/it000_baseline_refactor>
cd experiments/image_feasibility
../../.venv/bin/python -m unittest discover -s .
../../.venv/bin/python hypotheses.py $RUN --variants identity --jobs 2
../../.venv/bin/python scores.py $RUN --variants identity --jobs 2
../../.venv/bin/python evaluate.py $RUN --variants identity
../../.venv/bin/python diagnostics.py $RUN --variants identity --jobs 2
../../.venv/bin/python refit.py $RUN --modes C1 C1t --jobs 2          # about an hour
../../.venv/bin/python refit.py $RUN --modes F1 F2 --jobs 2
../../.venv/bin/python sweep.py $RUN --variants identity --jobs 2
../../.venv/bin/python nearsquare.py $RUN
../../.venv/bin/python surface_distance.py $RUN
../../.venv/bin/python yaw_range.py $RUN/..
# other variants: hypotheses.py and scores.py with --variants noise_s0 noise_s1 noise_s2
# later_start_a speed_1p5 no_bottom_bias, then evaluate.py ... --name image_feasibility_selectors_variants
../../.venv/bin/python refit.py $RUN --variants noise_s0 later_start_a --modes C1 --jobs 2
```

Environment: Python 3.13, numpy 2.2.6, scipy 1.15.3, opencv-python-headless 5.1.0.95. The cache under
`experiments/image_feasibility/cache/` is git-ignored.
