# Mask-overlap pose fitting, round 2 (the last round)

Offline replay of the recorded `it000_baseline_refactor` run, as in [round 1](mask-overlap-fit.md). No solver
change. Parameters: `experiments/mask_fit/params_round2.json`.

## 1. Pre-registration (committed before any round-2 run)

### 1.1 What changes against round 1

Everything not named here is round 1 unchanged ([mask-overlap-fit.md](mask-overlap-fit.md) section 1.1), and
every parameter block shared with `params.json` has the same values.

**A. No exploration control.** Every track older than 6 boxes uses the `normal` mode, younger ones `wide`
(this is round 1's `comb_proj_noexplore`).

**B. The footprint size comes from the solver's box fit.** First the cause of the `back_3` loss was checked
on the cached round-1 records, since round 1 only called it "likely"
(`experiments/mask_fit/diagnose_size.py`, [table](../experiments/results/mask_fit_round2_diag_size.md); ground
truth is used there to name the object and to quote errors).

* The rebuilt round-1 objective reproduces the recorded values exactly.
* **True:** the size starts near the class prior (1.08 m), and at the recorded steps where `back_3`'s two
  footprints differ the slow-size penalty is the largest term between them (median 18 of 21 cost units on
  `identity`).
* **Not supported:** that the penalty is what makes the method lose. Taking the penalty away would make
  `it000`'s point the better one at 0 of 91 such steps of `comb_proj` on `identity` (0 of 51 `noise_s0`,
  0 of 32 `later_start_a`; 5 of 82 for `box_opt`). On `later_start_a` the method followed the footprint down
  from 1.08 to 0.85 m despite the penalty.
* **What the evidence shows instead:** the solver's own box cost has two minima for this track, a large
  footprint (about 1.12 x 1.07 m) and a small one (about 0.88 x 0.86 m), within 2.2 cost units of each other,
  and from the 63rd box on the cheaper one changes from step to step (the last: large, by 0.7, less than the
  solver's switch margin of 1.0). `it000` crept into the small one and stays there. Round 1's method takes the
  lowest value of its own objective and has its own size history, and stayed in the large one; where the mask
  was used it also favoured the large one. The small footprint gives the better position (0.07 against
  0.13 m at the end, box cost alone) although its size is further from the truth (1.02 m).

**Form of B.** The method no longer fits or remembers a size. At each fitted step length, width and height are
those of the solver's current box fit (`it000`'s estimate of that step); only x, y and yaw are optimised
(what the design asks for: 3D position and yaw, standing on the floor). The slow-size penalty is gone. The
temporal yaw prior compares with the previous yaw, turned a quarter first if that matches the previous side
lengths better to the current ones. The previous estimate is offered as a start with the current sizes.
Everything else of the search is unchanged (random starts perturb x, y, yaw only). This is a choice that
follows the solver's footprint where the box cost cannot decide; it does not make a wrong footprint right.

**C. The mask step runs only where the box fit is unsure.** Decided per box-class track at each step in which
it receives a box, from the solver's own stored boxes and current estimate `p` only. Unsure if any of:

| id | name | definition | threshold |
|---|---|---|---|
| U1 | young | boxes of the track | at most 6 (the solver's `multistart_hits`) |
| U2 | yaw not decided | `C_q - C_0`: `C_0` the solver's box cost (0.5 x sum of squared residuals, priors included) at `p`; `C_q` the cost reached by one bounded least-squares fit (at most 40 evaluations) from `p` turned a quarter, with the longer side held within 45 deg of the turned direction. Not applied if `\|l - w\| / max(l, w) < 0.1` (a quarter turn then changes nothing) | below 3.0 (about 20 : 1 if the cost were a clean log-likelihood; it is not, boxes are correlated) |
| U3 | poor fit | box residual cost (no priors) of the track's newest 20 boxes (or all, if fewer) at `p`, per box | above 2.0 (worse than a unit residual on all four edges) |

* Unsure: the new boxes are segmented and the mask fit runs as above (from the third box).
* Sure: no segmentation, no mask fit; the estimate is `it000`'s current box fit, which also becomes the
  "previous estimate". The skipped boxes are never segmented later and never become views.
* The thresholds were chosen by this reasoning alone. The values of U1 to U3 on any recording had not been
  computed when they were fixed, so the fraction of boxes that will get the mask step is not known.

### 1.2 Configurations and variants

| id | A | B | C | variants |
|---|---|---|---|---|
| `r1_main` (reference: round-1 main) | no | no | no | identity |
| `a` | yes | no | no | identity |
| `ab` | yes | yes | no | identity |
| **`abc` (main)** | yes | yes | yes | identity, noise_s0, later_start_a (design); noise_s1, noise_s2, speed_1p5, loop (fresh) |
| `a_freesize` (diagnostic, not a candidate) | yes | size still fitted, slow-size penalty removed; naming for the yaw prior chosen by the side lengths | no | identity |

`a_freesize` tests the reading of B above in closed loop: round 1's other proposal was only to drop the
penalty. `a` is expected to reproduce round 1's `comb_proj_noexplore`, and `r1_main` round 1's `comb_proj`.

* **Design variants** `identity`, `noise_s0`, `later_start_a`: A, B and C were motivated by results on them.
* **Fresh variants** `noise_s1`, `noise_s2`, `speed_1p5`, `loop`: not used by round 1; run with the main
  configuration only and reported separately. They are re-orderings or perturbations of the same recording,
  so everything here is exploratory.
* Held-out variants (`reversed`, `later_start_b`) are not run.

### 1.3 Success

P1, P2 and P3 are round 1's, unchanged, on the same six problem objects (`row_5`, `row_2`, `row_6`, `side_3`,
`side_1`, `back_2`), with round 1's population and metrics ([section 1.3, 1.4](mask-overlap-fit.md)).

| id | criterion (against `it000`) |
|---|---|
| P1 | position error, problem objects pooled, at least 2 cm lower |
| P2 | near band, problem objects pooled: share of yaws within 10 deg not lower; wrong-yaw object-images (any band), problem objects pooled, not higher |
| P3 | no static box object worse by more than 5 cm of mean position error or by more than 10 wrong-yaw object-images |
| **P4 (new)** | official scorer, official instants, **static objects only** (all matched in-view objects except the person): mean position error not worse by more than 5 mm, judged on **every variant** |

* **Success** (main configuration): P1, P2, P3 on `identity`, and P4 on every variant it runs on.
  **Replicated:** P1, P2, P3 also on `noise_s0` and `later_start_a`.
* Fresh variants: P1 to P4 reported for each; not part of "success".
* The official scorer's figures for all objects (person included), within 25 cm, yaw and false positives are
  reported beside P4.
* **Recommendation rule:** "use it in the final solver" only if success, replicated, no P3 failure on a fresh
  variant, and the run time is acceptable (judged in words; no run-time requirement exists).
* Ablations (`identity`): `r1_main`, `a`, `ab`, `abc`, and the diagnostic `a_freesize`; P1 to P4 for each.

### 1.4 Run time and what is counted

* Per image: the unsure test, segmentation and fitting of all box tracks (the box fit of the baseline itself is
  not included, as in round 1). No analysis-only second mask is computed in round 2.
* Share of boxed track-steps that got the mask step, with the reason; share of fits.
* All runs: at most two jobs on a shared machine, load recorded. In addition `r1_main` and `abc` are run again
  on `identity` one at a time with nothing else of this study running; that pass is the run-time comparison and
  must reproduce the estimates exactly.

### 1.5 Limits known in advance

The replay is offline: association, births, merges, confirmation, drums, the person and the box fit itself
come from the recorded baseline run. In particular B and the "sure" branch of C take `it000`'s estimate,
which in a real integration would itself be started from and altered by the new method's state.

## 2. Summary

Section 1 was committed before any round-2 run (`2cfb216`), the code before any result (`0c0e06e`). No parameter,
threshold or definition changed afterwards, and nothing was rerun because of a result.

* **The success definition is not met.** The main configuration `abc` fails P1 on all seven variants, P2 on
  five and P3 on six. P4 holds on all seven. Not replicated. On the fresh variants P3 fails on all four.
* **B removed the `back_3` loss and broke `side_1`.** `back_3` on `identity` 0.191 -> 0.089 m (`it000` 0.088).
  But `side_1` ends a quarter turned on `identity`, `noise_s1`, `noise_s2` and `loop`: 0.04-0.05 -> 0.22-0.23 m and
  138 to 294 more wrong-yaw images. This is worse than the loss B was meant to remove.
* **C saved nothing.** The mask step ran on 895 of 897 boxed track-steps on `identity` (98 to 100% on every
  variant). The thresholds of section 1.1 were badly placed.
* **A changes nothing**, as round 1's ablation predicted.
* **P4 passing says little here.** With `abc` the official scorer's in-view position of static objects improves by
  2 to 7 mm on every variant, although on four variants one object is turned for almost the whole run: `side_1`
  is only 3 of 200 official in-view samples on `identity`.
* **Recommendation: do not use the method in the final solver.** This was the last round.

## 3. Pass and fail

Main configuration `abc` against `it000`. P1 and P2: problem objects pooled. Full table:
[criteria](../experiments/results/mask_fit_round2_criteria.md).

| variant | P1 position, gain (needs 2 cm) | P2 near yaw share; wrong-yaw images | P3 no object worse | P4 official static position |
|---|---|---|---|---|
| `identity` | **fail**: 0.101 -> 0.119 m | **fail**: 91% -> 41%; 158 -> 275 | **fail**: `side_1` +17.4 cm, +144 images | pass: 0.101 -> 0.094 m |
| `noise_s0` | **fail**: 0.104 -> 0.096 (+0.8 cm) | pass: 95% -> 98%; 267 -> 194 | pass | pass: 0.119 -> 0.117 |
| `later_start_a` | **fail**: 0.100 -> 0.094 (+0.6 cm) | pass: 100% -> 100%; 154 -> 131 | **fail**: `row_5` +22 images | pass: 0.101 -> 0.096 |
| `noise_s1` (fresh) | **fail**: 0.110 -> 0.130 | **fail**: 95% -> 41%; 186 -> 369 | **fail**: `side_1` +17.4 cm, +145; `side_3` +38 images | pass: 0.118 -> 0.111 |
| `noise_s2` (fresh) | **fail**: 0.127 -> 0.148 | **fail**: 95% -> 43%; 245 -> 394 | **fail**: `side_1` +17.3 cm, +138; `row_6` +11 images | pass: 0.133 -> 0.125 |
| `speed_1p5` (fresh) | **fail**: 0.142 -> 0.132 (+1.0 cm) | **fail**: 93% -> 98%; 112 -> 119 | **fail**: `row_6` +13 images | pass: 0.130 -> 0.125 |
| `loop` (fresh) | **fail**: 0.080 -> 0.103 | **fail**: 95% -> 41%; 308 -> 575 | **fail**: `side_1` +17.9 cm, +294 | pass: 0.080 -> 0.077 |

Near range can only be judged on `row_2`, as in round 1: `side_1` is too thin by the pre-declared rule (9 to 29 near
boxed images), although its carried estimate fills more than half of the near object-images and drives the near-share
failures.

## 4. Before -> after per object (`abc`, all images)

Each cell: mean position error m / wrong-yaw object-images, `it000` -> `abc`. `*` problem objects.

Design variants (A, B and C were motivated by results on these):

| object | identity | noise_s0 | later_start_a |
|---|---|---|---|
| row_5 * | 0.210/99 -> 0.216/99 | 0.324/135 -> 0.329/135 | 0.198/83 -> 0.208/105 |
| row_2 * | 0.060/32 -> 0.035/4 | 0.024/4 -> 0.019/4 | 0.101/0 -> 0.083/0 |
| row_6 * | 0.173/16 -> 0.140/25 | 0.098/43 -> 0.065/47 | 0.100/0 -> 0.090/0 |
| side_3 * | 0.049/10 -> 0.044/2 | 0.063/14 -> 0.056/4 | 0.069/71 -> 0.061/26 |
| side_1 * | 0.044/1 -> 0.217/145 | 0.060/7 -> 0.056/4 | - |
| back_2 * | 0.074/0 -> 0.060/0 | 0.055/64 -> 0.051/0 | 0.035/0 -> 0.029/0 |
| back_3 | 0.088/0 -> 0.089/0 | 0.160/0 -> 0.189/0 | 0.189/0 -> 0.175/0 |
| row_3 | 0.139/0 -> 0.145/0 | 0.191/0 -> 0.194/0 | 0.166/0 -> 0.166/0 |
| side_2 | 0.018/0 -> 0.023/0 | 0.021/0 -> 0.029/0 | 0.162/0 -> 0.190/0 |
| **problem objects** | 0.101/158 -> 0.119/275 | 0.104/267 -> 0.096/194 | 0.100/154 -> 0.094/131 |
| all box objects | 0.095/158 -> 0.108/275 | 0.111/267 -> 0.110/194 | 0.127/154 -> 0.125/131 |

Fresh variants (not used by round 1; the same recording, so not independent):

| object | noise_s1 | noise_s2 | speed_1p5 | loop |
|---|---|---|---|---|
| row_5 * | 0.337/150 -> 0.345/150 | 0.319/150 -> 0.326/150 | 0.262/99 -> 0.277/99 | 0.175/249 -> 0.179/249 |
| row_2 * | 0.041/0 -> 0.029/0 | 0.062/4 -> 0.049/2 | 0.033/3 -> 0.025/0 | 0.049/32 -> 0.037/4 |
| row_6 * | 0.117/0 -> 0.079/0 | 0.205/8 -> 0.178/19 | 0.314/1 -> 0.280/14 | 0.114/16 -> 0.098/25 |
| side_3 * | 0.062/31 -> 0.060/69 | 0.081/77 -> 0.074/79 | 0.114/6 -> 0.096/6 | 0.050/10 -> 0.049/2 |
| side_1 * | 0.046/5 -> 0.220/150 | 0.053/6 -> 0.226/144 | 0.069/3 -> 0.063/0 | 0.039/1 -> 0.218/295 |
| back_2 * | 0.054/0 -> 0.046/0 | 0.043/0 -> 0.037/0 | 0.058/0 -> 0.053/0 | 0.051/0 -> 0.040/0 |
| back_3 | 0.095/0 -> 0.087/0 | 0.209/0 -> 0.197/0 | 0.101/0 -> 0.114/0 | 0.099/0 -> 0.098/0 |
| row_3 | 0.182/0 -> 0.177/0 | 0.123/0 -> 0.121/0 | 0.128/0 -> 0.142/0 | 0.103/0 -> 0.104/0 |
| side_2 | 0.015/0 -> 0.028/0 | 0.031/0 -> 0.025/0 | 0.027/0 -> 0.025/0 | 0.012/0 -> 0.018/0 |
| **problem objects** | 0.110/186 -> 0.130/369 | 0.127/245 -> 0.148/394 | 0.142/112 -> 0.132/119 | 0.080/308 -> 0.103/575 |
| all box objects | 0.106/186 -> 0.119/369 | 0.125/245 -> 0.137/394 | 0.123/112 -> 0.119/119 | 0.077/308 -> 0.093/575 |

Added after the results, not a criterion: without `side_1`, the pooled position gain of the other five problem objects
is 1.4, 0.9 and 0.6 cm (design) and 1.0, 0.9, 1.0 and 0.8 cm (`noise_s1`, `noise_s2`, `speed_1p5`, `loop`), still
short of 2 cm. Their wrong-yaw images go 157 -> 130, 260 -> 190, 154 -> 131, 181 -> 219, 239 -> 250, 109 -> 119 and
307 -> 280, so the yaw gain is also much weaker than round 1's (`identity` there 157 -> 92).

Official scorer, official instants, in view, `it000` -> `abc`:

| variant | static: position m | static: within 25 cm | static: yaw mean rad | static: yaw over 45 deg | all objects: position m |
|---|---|---|---|---|---|
| identity | 0.101 -> 0.094 | 0.901 -> 0.936 | 0.239 -> 0.222 | 21 -> 20 of 200 | 0.113 -> 0.106 |
| noise_s0 | 0.119 -> 0.117 | 0.909 -> 0.888 | 0.398 -> 0.297 | 44 -> 29 of 200 | 0.134 -> 0.132 |
| later_start_a | 0.101 -> 0.096 | 0.907 -> 0.907 | 0.280 -> 0.288 | 16 -> 19 of 126 | 0.111 -> 0.106 |
| noise_s1 | 0.118 -> 0.111 | 0.833 -> 0.850 | 0.296 -> 0.306 | 29 -> 32 of 200 | 0.129 -> 0.123 |
| noise_s2 | 0.133 -> 0.125 | 0.815 -> 0.828 | 0.317 -> 0.340 | 32 -> 37 of 200 | 0.144 -> 0.137 |
| speed_1p5 | 0.130 -> 0.125 | 0.858 -> 0.854 | 0.281 -> 0.291 | 26 -> 28 of 200 | 0.140 -> 0.136 |
| loop | 0.080 -> 0.077 | 0.950 -> 0.967 | 0.251 -> 0.255 | 42 -> 44 of 395 | 0.097 -> 0.094 |

False positives and missed static objects equal `it000`'s on every variant. All other tables (boxed images, official
instants per object, range bands): [objects](../experiments/results/mask_fit_round2_objects.md).

## 5. Ablations (`identity`, all images)

Mean position error m / wrong-yaw object-images.

| object | `it000` | `r1_main` | `a` | `ab` | `abc` (main) | `a_freesize` |
|---|---|---|---|---|---|---|
| row_5 * | 0.210 / 99 | 0.205 / 88 | 0.205 / 88 | 0.216 / 99 | 0.216 / 99 | 0.215 / 109 |
| row_2 * | 0.060 / 32 | 0.030 / 4 | 0.030 / 4 | 0.035 / 4 | 0.035 / 4 | 0.030 / 4 |
| row_6 * | 0.173 / 16 | 0.160 / 0 | 0.158 / 0 | 0.140 / 25 | 0.140 / 25 | 0.172 / 8 |
| side_3 * | 0.049 / 10 | 0.062 / 0 | 0.060 / 0 | 0.044 / 2 | 0.044 / 2 | 0.061 / 0 |
| side_1 * | 0.044 / 1 | 0.037 / 0 | 0.038 / 0 | 0.217 / 145 | 0.217 / 145 | 0.037 / 0 |
| back_2 * | 0.074 / 0 | 0.035 / 0 | 0.035 / 0 | 0.060 / 0 | 0.060 / 0 | 0.035 / 0 |
| back_3 | 0.088 / 0 | 0.191 / 0 | 0.196 / 0 | 0.089 / 0 | 0.089 / 0 | 0.177 / 0 |
| row_3 | 0.139 / 0 | 0.154 / 0 | 0.157 / 0 | 0.145 / 0 | 0.145 / 0 | 0.149 / 0 |
| side_2 | 0.018 / 0 | 0.017 / 0 | 0.016 / 0 | 0.023 / 0 | 0.023 / 0 | 0.017 / 0 |
| **problem objects** | 0.101 / 158 | 0.088 / 92 | 0.088 / 92 | 0.119 / 275 | 0.119 / 275 | 0.092 / 121 |
| all box objects | 0.095 / 158 | 0.099 / 92 | 0.100 / 92 | 0.108 / 275 | 0.108 / 275 | 0.099 / 121 |
| official static: position m / yaw rad | 0.101 / 0.239 | 0.105 / 0.180 | 0.105 / 0.180 | 0.094 / 0.222 | 0.094 / 0.222 | 0.104 / 0.211 |
| P1 | | fail | fail | fail | fail | fail |
| P2 | | pass | pass | fail | fail | pass |
| P3 | | fail (`back_3`) | fail (`back_3`) | fail (`side_1`) | fail (`side_1`) | fail (`back_3`) |
| P4 | | pass (+3.8 mm) | pass (+4.1 mm) | pass (-7.3 mm) | pass (-7.3 mm) | pass (+3.2 mm) |

* **Reproduction.** `r1_main` and `a` equal round 1's `comb_proj` and `comb_proj_noexplore` bit for bit (1571
  estimates each, and the committed object tables).
* **A** (no exploration): the same wrong-yaw counts, positions within 5 mm.
* **B** (`ab` against `a`): `back_3` recovers (0.196 -> 0.089 m) because it now follows `it000`'s footprint, and
  `row_3` and `side_3` improve. `side_1` turns; `back_2`, `row_2` and `row_5` lose part or all of round 1's gain;
  `row_6` gains position and loses yaw; `side_2` gets 7 mm worse. Fitting its own size carried part of what round 1
  gained.
* **C** (`abc` against `ab`): the same table, because C almost never skipped.
* **`a_freesize`** (only the slow-size penalty dropped) leaves `back_3` at 0.177 m (+8.8 cm, P3 still fails) and
  costs yaw (92 -> 121). This agrees with the check in section 1.1: the penalty was not the cause of the `back_3`
  loss.

## 6. What failed, and why

* **`side_1` under B** (explanation added after the results,
  [table](../experiments/results/mask_fit_round2_diag_height.md)). B takes length, width **and height** from the box
  fit. In the first boxes `it000`'s yaw is about 25 deg off, and its height (0.31 m, true 0.36) belongs to that wrong
  pose. Held to that height, the method's objective at the 5th box is lower a quarter turned (13.3) than at round 1's
  pose (15.8). With round 1's fitted height (0.36 m) round 1's pose, which has the right yaw, is lower than both
  (12.4). The track then stays turned. Only a small part of the object is inside the image. The mistake is in the form
  of B that was chosen: a size taken from a fit is conditional on that fit's yaw. Taking only length and width and
  fitting the height might avoid it; **this was not tested** and is not claimed.
* **`back_3`** is only "fixed" in the sense that it follows `it000` again. Its footprint stays 0.86 x 0.86 m (true
  1.02), and the box cost cannot decide between that and a large one (section 1.1).
* **C.** On `identity` U3 (poor fit) held on 797 of 897 boxed track-steps, U2 (yaw not decided) on 396 and U1 (young)
  on 85; 2 were sure. The unit-residual threshold assumed that the solver's noise model describes its residuals; on
  most tracks they are larger. Without U3 about half would still have been unsure. The thresholds were not retuned,
  since that would fit them to the results. C is therefore **not tested as an idea**; only this setting of it is shown
  to be useless.
* **`row_5`** (behind a drum and the person) is not helped by `abc` on any variant.

![fits](evidence/images/maskfit2_fits.jpg)

`abc`, `identity`: per object the boxed view with the largest position gain (left) and loss (right) against `it000`,
picked after the results. True prism yellow, `it000` red, `abc` cyan. Black: outside the image.

## 7. Run time

One 8-core machine. Method time only, per image (unsure test, segmentation, fit); the baseline's own box fit comes on
top. [Tables](../experiments/results/mask_fit_round2_runtime.md).

**Timing pass** (`identity`, one run at a time, no other run of this study; load average 1.8 to 2.7; both runs
reproduced their estimates exactly):

| configuration | s per image: mean / median / p95 | unsure test | segmentation | fit | boxed track-steps with the mask step | fits |
|---|---|---|---|---|---|---|
| `r1_main` | 6.83 / 7.03 / 9.27 | - | 0.25 | 6.58 | 897 of 897 (100%) | 825 of 848 |
| `abc` | 6.05 / 6.19 / 8.27 | 0.11 | 0.25 | 5.69 | 895 of 897 (99.8%) | 823 of 848 |

* `abc` is faster than `r1_main` because B searches 3 parameters instead of 6 (`ab` and `abc` in the two-job runs:
  6.07 and 6.23 s). C only adds the cost of its own test.
* All runs, two at a time (load 1.9 to 3.6): 4.4 to 7.0 s per image; mask step on 98 to 100% of boxed track-steps.
* The recorded baseline step on `identity` is 0.56 s mean, 0.93 s p95 (another session and load, so indicative). Adding
  the method would multiply the step time by about 12.
* Round 1 reported 11.4 s for `r1_main`'s configuration; that was on a loaded machine and included a second mask for
  analysis. The two figures must not be compared.

## 8. Limitations

* **Offline replay.** Association, births, merges, confirmation, drums, the person and the box fit come from the
  recorded run. B, and the "sure" branch of C, take `it000`'s estimate; in a solver that estimate would be started
  from and changed by the method's own state. Nothing was wired into the solver.
* One scene, one path. The four fresh variants are perturbations or re-orderings of the same recording. Everything is
  exploratory. Held-out variants were not run.
* One parameter set, chosen by reasoning. Round 2's new choices (the form of B, the thresholds of C) both turned out
  badly. The result does not say that no setting could work.
* Clean rendering, exact poses and calibration, no ground-truth masks, as in round 1.
* Near range rests on `row_2`. Object-images without a box repeat the last estimate, so an early decision on
  `side_1` counts about 150 times, while the official instants hardly sample it.

## 9. Recommendation

**Do not put mask-overlap fitting into the final solver.** Neither round meets its pre-declared test. Round 2's main
configuration is worse than `it000` on the pooled problem objects on four of seven variants, costs about 6 s per image
on top of a 0.6 s step, would add OpenCV to the solver, and passes the official-scorer guard while turning an object
that the scorer barely samples. Round 1's configuration remains the better one for yaw (`identity` 158 -> 92 wrong
images) but loses 10 cm on `back_3` and is no faster. No iteration file was written.

What can be said in the write-up: overlap with a seeded segmentation carries yaw information on this recording; it was
not turned into the required position gain in two pre-declared rounds. The obstacles seen are masks that prefer wrong
prisms for some objects (round 1), footprints that the box cost cannot decide (`back_3`), and sizes that depend on the
yaw they were fitted with (`side_1`).

## 10. Deviations and post-result additions

* No parameter, threshold, configuration or method code changed after the pre-registration and code commits. No bug
  fix and no rerun because of results.
* Before the pre-registration: the check of section 1.1 used the cached round-1 records and masks (read from the
  round-1 worktree; `r1_main` and `a` later reproduced those runs bit for bit) and optimised the solver's box cost on
  the recorded boxes. No round-2 configuration had been run.
* `params_round2.json` has no `evaluation` block: P1 to P3, the population and the bands are computed by round 1's
  code from `params.json`.
* `analyse_round2.py` was written after the runs were started and before any round-2 estimate had been scored. Its
  [descriptive tables](../experiments/results/mask_fit_round2_descriptive.md) (reproduction, final sizes, turns,
  lock-in, C against `it000`'s errors) were not pre-declared.
* Added after the results: the `side_1` height check, the figures without `side_1`, the overlay image and its choice
  of views.

## 11. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/image_feasibility/requirements.txt
export PYTHONPATH=
RUN=<path to experiments/runs/it000_baseline_refactor>
.venv/bin/python -m unittest discover -s experiments/mask_fit          # 22 tests, no recording needed
P=experiments/mask_fit/params_round2.json
.venv/bin/python experiments/mask_fit/method.py $RUN --params $P --jobs 2           # about 1.5 h
for c in r1_main abc; do .venv/bin/python experiments/mask_fit/method.py $RUN --params $P --configs $c \
  --variants identity --cache experiments/mask_fit/cache/round2_timing --jobs 1; done
.venv/bin/python experiments/mask_fit/analyse_round2.py $RUN           # [--round1-cache <round-1 cache folder>]
.venv/bin/python experiments/mask_fit/diagnose_height.py $RUN
.venv/bin/python experiments/mask_fit/overlays_round2.py $RUN
# the check of section 1.1; needs a round-1 cache made by method.py with the default params.json
.venv/bin/python experiments/mask_fit/diagnose_size.py $RUN --cache experiments/mask_fit/cache
```

Environment: Python 3.13.13, numpy 2.2.6, scipy 1.15.3, opencv-python-headless 5.1.0.95. Run outputs
(`experiments/mask_fit/cache/`) are git-ignored; result tables are in `experiments/results/mask_fit_round2_*`.
