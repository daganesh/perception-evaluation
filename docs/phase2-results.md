# Phase 2 results: new baseline on 11 variants, a jittered fill oracle, four solution iterations

Scope: steps 1-3 of phase 2 of the [experiment plan](experiment-plan.md): `it001`, `c05`, `it030`,
`it031` (its gate fired), `it020`, `it022`. `it010`, `it040`, `it050`, `it051` were not run, `it021` is
dropped. Held-out variants were not run. Parameters and criteria were committed before each run (reading
for 11 variants: plan section 5.1); nothing was tuned or re-run. Full per-variant tables, criteria values
and episodes: `experiments/results/<name>.compare.md`.

## 0. Summary

**No solution iteration was accepted.** The latest accepted iteration is still `it001` (the baseline
settings), and `solver/settings.json` is unchanged.

| Iteration | Parent | Verdict of `compare.py` | Decision (G2) | Position m (official) | Position m (all images) | Wrong-yaw share (all images) | Extra-person images (sum) |
|---|---|---|---|---|---|---|---|
| it001 baseline, 11 variants | it000 | meets acceptance | accepted (baseline) | 0.141 | 0.120 | 0.182 | 60 |
| c05 fill missing, noisy (ceiling) | it001 | inconclusive: NA1-NA4 fail, NA5 holds | none (nothing is adopted) | 0.136 | 0.117 | 0.177 | 60 |
| it030 person reported after 3 boxes | it001 | **meets rejection** (DR1) | **rejected** | 0.141 | 0.120 | 0.182 | 0 |
| it031 suppress boxes near the tracked person | it001 | inconclusive (DA1 fails) | inconclusive | 0.141 | 0.120 | 0.182 | 60 |
| it020 view-quality sigmas | it001 | inconclusive | inconclusive | 0.133 | 0.121 | 0.186 | 60 |
| it022 online bottom shortfall | it001 | **meets rejection** (PR1) | **rejected** | 0.150 | 0.127 | 0.185 | 60 |

Means over the 11 development variants. The three findings that matter:

1. **c03's large gain was perfect edges, not more views** (`c05` keeps about 5% of it).
2. **The phantom person's cause is confirmed but neither pre-declared remedy is acceptable**: three boxes
   removes it and delays the real person; suppression near the tracked person does nothing, because the
   phantom's boxes are about 7 m from that person.
3. **Neither observation-model change helps**: view quality trades one object for another; the online
   shortfall estimate is unstable.

## 1. it001: the baseline on 11 development variants

`noise_s3..s5` added to `benchmark/variants.json` (recipe of `s0..s2`). Hypothesis: nothing changes on
the old 8.

| Criterion | Result |
|---|---|
| B1 byte-identical to `baseline/solve.py` on all 11 | holds |
| B2 identity variant reproduces `session_a` and the recorded summary | holds |
| B3 every non-time metric, object record and episode of the 8 old variants equals it000 | holds |

### Seed spread (max - min over the noise seeds)

| metric | seeds 0-2 | seeds 0-5 | min .. max, seeds 0-5 |
|---|---|---|---|
| official position mean, m | 0.014 | 0.048 | 0.129 .. 0.177 |
| official position p95, m | 0.023 | 0.237 | 0.327 .. 0.564 |
| official yaw mean, rad | 0.103 | 0.156 | 0.291 .. 0.447 |
| all-images position mean, m | 0.013 | 0.058 | 0.103 .. 0.161 |
| all-images wrong-yaw share | 0.060 | 0.228 | 0.132 .. 0.359 |
| yaw flips | 9 | 9 | 5 .. 14 |
| static missed | 4 | 7 | 8 .. 15 |
| static id switches | 0 | 1 | 0 .. 1 |

**The three phase 1 seeds understated the noise two- to ten-fold.** `noise_s3` and `noise_s4` are much
worse than any earlier variant (wrong-yaw share 0.36 and 0.33) and bring the first baseline id switches.
Means over 11 variants: position 0.141 m (0.136 over 8), wrong-yaw share 0.182 (0.148), extra-person
images 60 (53), person missing images 4 (1).

## 2. c05: the jittered fill oracle

**Question.** `c03` filled missing static boxes with perfect silhouettes and gained a lot. How much was
"more views", how much "perfect views"?

**Oracle** (`fill_missing_noisy`; evaluation tooling only, `benchmark/ceiling.py` and
`benchmark/detector_noise.py`). Exactly the boxes `c03` adds (same objects, images, confidence 0.9), with
other edges:

- the box of the **visible** part of the true prism (a per-pixel depth test against the other static
  prisms and a 0.45 m body column for the person; walls and anything else are not modelled);
- per-edge bias and Gaussian jitter relative to box size, estimated from the 999 labelled static boxes of
  `session_a` with a visible part (5 more have none under this model):

| edge | bias | sigma | clean boxes | hidden edges: share following the visible part (n) | at the image border: share reported at the border (n) |
|---|---|---|---|---|---|
| xmin | +1.9% | 8.0% | 754 | 0.78 (152) | 0.62 (93) |
| ymin | -2.6% | 9.5% | 985 | 0.71 (14) | - (0) |
| xmax | -3.0% | 7.8% | 849 | 0.51 (59) | 0.63 (91) |
| ymax | **-5.1%** (bottom shortfall) | 7.6% | 902 | 0.35 (17) | 0.60 (80) |

- then the variant's own box perturbations (jitter on noise seeds, bottom shift on `no_bottom_bias`);
- deterministic (one random stream per variant, image and object).

Checks made: `c03`'s inputs still rebuild byte-identically; the same number of boxes is added as by the
perfect fill on every variant; relative error to the true silhouette of added and real boxes agree
(identity, median per edge 5-7% against 5-7%, p90 13-18% against 15-22%, some edge off by over 30% on 12%
against 10%). About 22% of the added identity boxes have a hidden edge; 3 have nothing visible and use
the full silhouette.

| Criterion (declared) | Measured | Holds |
|---|---|---|
| NA1 all-images position -1 cm or more (11) | 0.120 -> 0.117 | **no** |
| NA2 wrong-yaw share -0.03 or more (11) | 0.182 -> 0.177 | **no** |
| NA3 at least half of c03's position gain (8 shared; <= 0.0996) | 0.112 | **no** (5% kept) |
| NA4 at least half of c03's yaw gain (8 shared; <= 0.1133) | 0.144 | **no** (5% kept) |
| NA5 duplicates persist (>= 50 object-images, 8 shared) | 73 (baseline 5, c03 211) | yes |
| NR1 position worse by > 5 mm | -3 mm | no |

| 8 variants shared with c03 | baseline | c03 (perfect) | c05 (noisy) |
|---|---|---|---|
| official position mean / p95, m | 0.136 / 0.372 | 0.106 / 0.303 | 0.134 / 0.369 |
| official yaw mean, rad | 0.297 | 0.196 | 0.285 |
| all-images position mean / p95, m | 0.114 / 0.349 | 0.085 / 0.261 | 0.112 / 0.346 |
| wrong-yaw share | 0.148 | 0.079 | 0.144 |
| yaw flips (sum) | 104 | 110 | 131 |
| static missed (sum) | 64 | 45 | 45 |
| static false positives / duplicates, all images (sum) | 14 / 5 | 18 / 211 | 29 / 73 |
| static id switches (sum) | 0 | 0 | 4 |

| per variant (all 11) | identity | loop | speed_1p5 | later_a | s0 | s1 | s2 | s3 | s4 | s5 | no_bb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all-images position, it001 | 0.092 | 0.071 | 0.121 | 0.115 | 0.106 | 0.103 | 0.116 | 0.129 | 0.161 | 0.124 | 0.187 |
| all-images position, c05 | 0.095 | 0.067 | 0.110 | 0.108 | 0.113 | 0.103 | 0.129 | 0.095 | 0.155 | 0.136 | 0.174 |
| wrong-yaw share, it001 | 0.117 | 0.114 | 0.124 | 0.183 | 0.198 | 0.138 | 0.182 | 0.359 | 0.333 | 0.132 | 0.125 |
| wrong-yaw share, c05 | 0.137 | 0.123 | 0.112 | 0.187 | 0.161 | 0.151 | 0.170 | 0.178 | 0.326 | 0.284 | 0.112 |

Per object (11 variants): wrong-yaw images `row_2` 90 -> 12, `row_5` 1535 -> 1451, `side_3` 342 -> 294,
but `back_2` 232 -> 368; position `row_4` 0.124 -> 0.093, others within 1.5 cm.

Guardrails (not blocking anything, a ceiling): duplicates, false positives and id switches up on most
variants; static misses down (105 -> 61 over 11).

**Reading.** Hypothesis failed: restoring realistic boxes barely moves accuracy; single variants swing
both ways (`s3` -0.18, `s5` +0.15 in wrong-yaw share) and cancel. Boxes with the detector's errors do help
*detection* (fewer misses) but feed tracks born from false boxes (duplicates). So c03 is **not** evidence
for work that only adds boxes (memory, coasting, lower association thresholds), and such work would need a
guard against duplicates. Together with `c02`, what moves accuracy on this scene is edge quality.

**Limits.** The noise model is estimated from and applied to the same recording; Gaussian, independent
offsets (measured lag-1 correlation 0.04-0.23, not reproduced); how a detector boxes hidden parts rests on
few cases for the horizontal edges; which boxes are restored still uses ground truth; confidence is fixed
at 0.9 as in c03, so births from added boxes are more eager than from real ones.

## 3. it030: report a new person after three boxes within 0.5 s

Hypothesis: the phantom person is two false boxes; requiring three removes it and delays a real new person
by about one image. Strategy `reporting: person_min_boxes` (`min_boxes` 3, `window_s` 0.5); an unconfirmed
person loses both the two-box and the one-confident-box rule; static objects unchanged.

| Criterion | Measured | Holds |
|---|---|---|
| DA1 extra-person images <= 7 in total | 60 -> 0 | yes |
| DA2 real person at most 2 images later, every variant | +2 on 7 variants, +3 on `noise_s0`, +2 `s1`, +2 `s4`, +1 `s5` | **no** (`noise_s0`) |
| DA3 official position within 2 mm | 0.141 -> 0.141 | yes |
| DR1 real person missing in >= 3 more images anywhere | `noise_s0` 0 -> 3 | **yes** |
| DR2 person out of view kept less often | unchanged (84 of 84) | no |

- Official false positives 13 -> 2 (sum): the phantom. All static metrics, official and all images, equal
  it001 on every variant; person position (approx.) 0.242 -> 0.241 m.
- Person missing images 4 -> 26 (sum): all of the added ones are in the first 0.3 s of a variant, where the
  real person is already in view and the baseline reported them from the first one or two boxes.
- Guardrail: person missing images up on all 11 variants.
- **Verdict: rejected.** Expectation "about one image later" failed: two images typically, three with a
  dropped box, because the one-confident-box rule goes too.

## 4. it031: a person box near a tracked person starts no track (gate of it030: DA2 failed)

Hypothesis: the false person boxes lie near the real, tracked person. Strategy
`person_tracks: suppress_near_tracked` (`near_m` 1.5).

**Checked before the run** (recorded in the definition): in the baseline trace the phantom's two boxes
(source images 96 and 98) are 6.7-7.4 m from the real person's track, which is not matched in those images
at all; no false person birth in the variants checked is within 1.7 m of a matched person.

| Criterion | Measured | Holds |
|---|---|---|
| DA1 extra-person images <= 7 | 60 -> 60 | **no** |
| DA2 real person at most 2 images later | no change on any variant | yes |
| DA3 official position within 2 mm | unchanged | yes |
| DR1, DR2 | unchanged | no |

The rule fired on at most two images per variant (7 boxes in all over the 11), and **every submission is
byte-identical to it001's**: those boxes would have been one-box tracks that are never reported. No
guardrail change. **Verdict: inconclusive; the hypothesis is false on this recording.**

## 5. it020: down-weight border-cut and small boxes

Hypothesis: cut slivers and tiny boxes weigh too much; down-weighting lowers position error by about 1 cm.
Strategy `observation_model: view_quality`: sigma x3 for an edge within 3 px of the border, x2 under 25 px
high (both: x6). Parent it001.

| Criterion | Measured | Holds |
|---|---|---|
| PA1 official position -1 cm or more (11) | 0.141 -> 0.133 (-8 mm) | **no** |
| PA2 all-images position falls on >= 9 of 11 | 3 of 11 (`s1`, `s4`, `s5`) | **no** |
| PA3 not worse on any of 6 seeds | `s0` 0.106 -> 0.113 | **no** |
| PA4 p95 not worse by > 5 mm | 0.385 -> 0.363 | yes |
| PA5 no object worse (5 cm, 10 wrong-yaw images) | `row_1` +7 to +33 cm on 10 variants; `side_3`, `side_1`, `row_5` yaw | **no** |
| PA6 wrong-yaw share not worse by > 0.01 | 0.182 -> 0.186 | yes |
| PR1 any variant position worse by > 1.5 cm | worst +9 mm | no |
| PR2 wrong-yaw share worse by > 0.02 | +0.004 | no |

| 11 variants | it001 | it020 |
|---|---|---|
| official position mean / p95, m | 0.141 / 0.385 | 0.133 / 0.363 |
| official within 25 cm | 0.810 | 0.851 |
| official yaw mean, rad | 0.321 | 0.315 |
| official duplicates (sum) | 0 | 7 |
| official out-of-view position, m | 0.087 | 0.111 |
| all-images position mean / p95, m | 0.120 / 0.363 | 0.121 / 0.340 |
| all-images position: boxed / remembered, m | 0.135 / 0.103 | 0.126 / 0.115 |
| wrong-yaw share / longest episode | 0.182 / 169 | 0.186 / 271 |
| static duplicates / id switches, all images (sum) | 7 / 2 | 22 / 8 |

| per variant | identity | loop | speed_1p5 | later_a | s0 | s1 | s2 | s3 | s4 | s5 | no_bb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| official position, it001 | 0.113 | 0.097 | 0.140 | 0.111 | 0.134 | 0.129 | 0.144 | 0.148 | 0.177 | 0.136 | 0.223 |
| official position, it020 | 0.106 | 0.098 | 0.130 | 0.120 | 0.119 | 0.114 | 0.133 | 0.135 | 0.161 | 0.122 | 0.225 |
| all-images position, it001 | 0.092 | 0.071 | 0.121 | 0.115 | 0.106 | 0.103 | 0.116 | 0.129 | 0.161 | 0.124 | 0.187 |
| all-images position, it020 | 0.095 | 0.084 | 0.123 | 0.132 | 0.113 | 0.095 | 0.116 | 0.129 | 0.133 | 0.113 | 0.197 |

Per object (mean over variants): `row_5` position 0.259 -> 0.181 m and wrong-yaw images 1535 -> 1410;
`row_1` (drum cut at the image bottom) 0.150 -> **0.324 m**; `side_3` wrong-yaw images 342 -> 558.

- Guardrails: more duplicates (a second track on `row_5`), new id switches on `row_5` (`s0`, `s3`, `s5`),
  out-of-view position worse by more than 1 cm on 9 variants.
- **Verdict: inconclusive; not adopted.** The official in-view gain (8 mm) does not carry over to the
  all-images mean, and remembered objects get worse; reading the official in-view number alone would mislead.
- Hypothesis partly failed: `row_1`, named as a beneficiary, is the biggest loser (for a drum cut by the
  bottom edge the cut views are most of what there is; hypothesis, not isolated). The expected largest gain
  on `speed_1p5` did not appear.

## 6. it022: estimate the bottom shortfall online

Hypothesis: an online estimate keeps accuracy and protects against a detector without the 5.5% shortfall.
Strategy `observation_model: online_shortfall` (`min_tracks` 3, `min_boxes` 30, `prior_boxes` 50;
definition of a clean box and the estimator fixed in the definition). Parent it001.

| Criterion | Measured | Holds |
|---|---|---|
| PA1 the 10 other variants within 5 mm (mean) | 0.133 -> 0.146 (+13 mm) | **no** |
| PA3 not worse on any of 6 seeds | worse on all 6 | **no** |
| PA4 p95 not worse by > 5 mm | 0.385 -> 0.386 | yes |
| PA5 no object worse | `back_3`, `row_6`, `row_4`, `back_2` +5 to +11 cm; `row_5`, `row_6` yaw | **no** |
| PA6 wrong-yaw share not worse by > 0.01 | 0.182 -> 0.185 | yes |
| PA7 `no_bottom_bias` official position <= 0.15 m | 0.223 -> 0.192 | **no** |
| PR1 any variant worse by > 1.5 cm | `s0` +16, `s1` +23, `s2` +30, `s5` +27 mm | **yes** |
| PR2 wrong-yaw share worse by > 0.02 | +0.003 | no |

All images: position 0.120 -> 0.127 m (p95 0.363 -> 0.358); `no_bottom_bias` 0.187 -> 0.161; `speed_1p5`
0.121 -> 0.110; every other variant worse. Detection, memory and ids unchanged except one more static false
positive on `no_bottom_bias` (guardrail).

**Why (from the traces).** The estimate does not identify the shortfall. On the same detector it ends at:

| identity | loop | speed_1p5 | later_a | s0 | s1 | s2 | s3 | s4 | s5 | no_bb (truth about 0) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.068 | 0.074 | 0.084 | 0.057 | 0.053 | 0.086 | 0.043 | 0.059 | 0.070 | 0.036 | 0.046 |

(labelled boxes of `session_a` say about 0.051). The residual is measured against fits that already use the
estimate and can absorb it by moving range and height, so the estimate wanders instead of converging, as
the definition warned. **Verdict: rejected.**

## 7. Expectations that did not hold

1. The seed spread of phase 1 was far too narrow (`s3..s5`).
2. `c05`: c03's gain does not survive realistic boxes at all (5% kept, expected at least half).
3. `it030`: the real person comes two to three images later, not one.
4. `it031`: the false person boxes are not near the tracked person.
5. `it020`: under the 1 cm threshold; `row_1` much worse; all-images and out-of-view accuracy worse; new
   duplicates and id switches.
6. `it022`: no variant group is protected enough; the estimate drifts both ways.
7. G1's recommended order (observations first) produced no accepted change.

## 8. Decisions and open points for the owner

| Item | Decision recorded | For the owner |
|---|---|---|
| it001 | accepted; parent of all drafts | - |
| it030 | rejected | The conflict noted before running (plan 5.1) did not decide it: DR1 fired by itself. A variant of the idea that keeps the one-confident-box rule would be a **new** iteration; it was not tried. |
| it031 | inconclusive | Its premise is false here; drop it. |
| it020 | inconclusive | The border and small-box factors were not separated; any follow-up needs a new pre-declared definition (none was). |
| it022 | rejected | A joint estimate inside the fit, or none. |
| it010 and later | not run | `it010` is next in the G1 order; its parent is `it001`. |
| `solver/settings.json` | unchanged (G3) | - |

## 9. Limitations, and what a scene generator would need to settle

One recording, one scene, **one real person**: the 11 variants are not independent, and `row_5` alone holds
more than half of the wrong-yaw images (1535 of 2702). Held-out variants are untouched but weak
([variants](variants.md)).

| Question left open | What a generator would need |
|---|---|
| Is "edges, not views" general (`c02`, `c05`)? | random layouts and paths, occlusion from a depth buffer, a detector model fitted elsewhere than the test scene, correlated and heavy-tailed errors as switches |
| Cost of any phantom-person rule (`it030`, `it031`) | several real people, entering view at different ranges, close pairs; recurring false person boxes near and far |
| Does view-quality weighting help where `row_1`-like cases are rare? | many objects cut at each image border, drums and boxes, varied camera heights |
| Can the shortfall be estimated at all? | detectors with known, different shortfalls; enough viewpoint variety to separate it from range and height |

## 10. Reproduction, tooling changes, problems

- Environment: Python 3.13.13, numpy 2.2.6, scipy 1.15.3 (`.venv` from `requirements.txt`), 8 CPUs,
  `--jobs 6`, one iteration at a time. Every run: clean tree, no failures; the official and every-image
  submissions agree at all evaluation instants (0 differing). Commit of each run is in its result file.
- Runs: `python experiments/run_iteration.py experiments/iterations/<name>.json --jobs 6`, then
  `python experiments/compare.py <name> --out experiments/results/<name>.compare.md` (the baseline
  defaults to `it001` for runs on 11 variants).
- Run time (recorded only; shared machine with load averages from 2 to 60): sum of official solve times
  over 11 variants 890-970 s for it001 and it030-it022, 1401 s for `c05`; too noisy to compare strategies.
- Solver changes, all behind seams and off in `settings.json`: strategies `person_min_boxes`,
  `suppress_near_tracked`, `view_quality`, `online_shortfall`; the observation-model contract gained
  `shrink()` and `update()` ([architecture](architecture.md), section 3). Baseline output byte-identical
  on all 12 non-held-out inputs after the changes (`experiments/results/phase2_reproduction_test.txt`).
  Causality: `solver/tests/test_strategies.py` checks that a longer input changes nothing before.
- Tooling changes: oracle `fill_missing_noisy` and `benchmark/detector_noise.py`; `compare.py` check
  `metrics_reproduced` and the `it001` default baseline; status `dropped`.
- Definitions were edited after their runs only in `status` and `decision`, so a `compare.py` re-run notes
  that the definition changed.
- Not examined: why `it020` hurts `row_1`; which of its two factors does what; why `back_2` gets worse
  in `c05`.
