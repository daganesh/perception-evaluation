# Phase 1 results: ceilings, probes, fit-cost diagnostic, gate G1

Scope: [experiment plan](experiment-plan.md) sections 3-5. Run: `c01`-`c04`, `it011a`, `it011b`,
`it012` (the only definitions set to `ready`; status field only, nothing else changed) and the
fit-cost diagnostic. No other iteration was run, no parameter or criterion was changed, held-out
variants were not run. All comparisons are against `it000_baseline_refactor`. Full per-variant
tables, criteria values, episodes and run times: `experiments/results/<name>.compare.md`.

## 0. Summary

**The results only partly went as planned.**

- Static edge errors are the large lever (`c02`: position 0.136 -> 0.060 m, wrong-yaw share 0.148 ->
  0.070). False boxes explain the extra person entirely and essentially nothing of accuracy (`c01`).
- Withheld boxes matter far more than expected, on clean variants too (`c03`), but that oracle also
  hands the solver perfect edges, so "more views" and "better views" are not separated.
- Neither switch margin helps; removing the axis assumptions hurts badly (`it012`).
- Fit cost: when the yaw is wrong, the solver almost always holds the cheapest orientation its cost
  function offers. On 90% of 1521 wrong-yaw object-images the wrong orientation is cheaper, on 10%
  the right one is cheaper by no more than the 1.0 margin, on 0.6% (9) by more. For `row_5` the cost
  clearly prefers the wrong orientation; for `row_2`, `row_6` and most of `side_3` it is a near tie.
- **G1 is not decided by the pre-declared rules: both ordering branches fire.** Recommendation
  (a judgement, for the owner): observations first (`it020`, `it022`), then `it010`; `it030` after
  position and yaw; drop `it021`.

| Iteration | Verdict of `compare.py` | Position m (official) | Wrong-yaw share (all images) | Extra-person images |
|---|---|---|---|---|
| it000 (baseline) | - | 0.136 | 0.148 | 53 |
| c01 no false boxes | CA1 holds, CA2, CA3 fail | 0.136 | 0.151 | 0 |
| c02 true edges | CA1-CA3 hold; guardrail regression | 0.060 | 0.070 | 53 |
| c03 fill missing | CA1, CA2 hold; guardrail regression | 0.106 | 0.079 | 53 |
| c04 all three | CA1 fails, CA2 holds | 0.058 | 0.047 | 0 |
| it011a margin 0 | **meets rejection** (YR1) | 0.138 | 0.171 | 53 |
| it011b margin 3 | inconclusive | 0.136 | 0.156 | 53 |
| it012 no axis prior | **meets rejection** (XR1) | 0.147 | 0.260 | 53 |

Means over the 8 development variants (sum for the person). For the ceilings, "holds" says the lever
is material, not that anything should be adopted.

## 1. All metrics, all runs

Means over variants unless marked sum or max.

| metric | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| official: position mean m | 0.136 | 0.136 | 0.060 | 0.106 | 0.058 | 0.138 | 0.136 | 0.147 |
| official: position p95 m | 0.372 | 0.372 | 0.219 | 0.303 | 0.220 | 0.367 | 0.372 | 0.397 |
| official: within 25 cm | 0.821 | 0.820 | 0.955 | 0.894 | 0.955 | 0.821 | 0.821 | 0.796 |
| official: yaw mean rad | 0.297 | 0.296 | 0.146 | 0.196 | 0.129 | 0.321 | 0.286 | 0.503 |
| official: yaw p95 rad | 1.414 | 1.416 | 1.326 | 1.134 | 1.320 | 1.430 | 1.408 | 1.417 |
| official: in view found (sum) | 2199 | 2199 | 2199 | 2199 | 2199 | 2199 | 2199 | 2199 |
| official: false positives (sum) | 12 | 0 | 11 | 13 | 0 | 12 | 12 | 12 |
| official: duplicates (sum) | 0 | 0 | 1 | 42 | 0 | 0 | 0 | 0 |
| official: out of view kept (sum) | 835 | 835 | 835 | 835 | 835 | 835 | 835 | 835 |
| official: out of view position m | 0.074 | 0.075 | 0.046 | 0.057 | 0.039 | 0.080 | 0.080 | 0.075 |
| official: person in view position m | 0.249 | 0.249 | 0.249 | 0.249 | 0.249 | 0.249 | 0.249 | 0.249 |
| official: person inside stated radius | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| all images: position mean m | 0.114 | 0.114 | 0.044 | 0.085 | 0.040 | 0.116 | 0.115 | 0.122 |
| all images: position p95 m | 0.349 | 0.349 | 0.154 | 0.261 | 0.137 | 0.348 | 0.349 | 0.368 |
| all images: wrong-yaw share (> 45 deg) | 0.148 | 0.151 | 0.070 | 0.079 | 0.047 | 0.171 | 0.156 | 0.260 |
| all images: wrong-yaw object-images (sum) | 1599 | 1632 | 720 | 773 | 473 | 1825 | 1627 | 2850 |
| all images: longest wrong-yaw episode (max) | 169 | 170 | 139 | 79 | 69 | 150 | 150 | 150 |
| all images: yaw flips (sum) | 104 | 102 | 24 | 110 | 31 | 156 | 100 | 197 |
| all images: static missed (sum) | 64 | 73 | 63 | 45 | 50 | 64 | 64 | 65 |
| all images: static false positives (sum) | 14 | 1 | 10 | 18 | 0 | 14 | 14 | 19 |
| all images: static duplicates (sum) | 5 | 5 | 3 | 211 | 0 | 5 | 5 | 1 |
| all images: extra-person images (sum) | 53 | 0 | 53 | 53 | 0 | 53 | 53 | 53 |
| all images: person missing images (sum) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| all images: id switches (sum) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Per variant

Official position mean, m:

| variant | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| identity | 0.113 | 0.112 | 0.061 | 0.094 | 0.060 | 0.118 | 0.114 | 0.133 |
| loop | 0.097 | 0.098 | 0.047 | 0.084 | 0.047 | 0.099 | 0.098 | 0.107 |
| speed_1p5 | 0.140 | 0.142 | 0.062 | 0.106 | 0.062 | 0.141 | 0.135 | 0.158 |
| later_start_a | 0.111 | 0.112 | 0.053 | 0.094 | 0.050 | 0.113 | 0.112 | 0.117 |
| noise_s0 | 0.134 | 0.132 | 0.068 | 0.091 | 0.065 | 0.135 | 0.128 | 0.144 |
| noise_s1 | 0.129 | 0.131 | 0.060 | 0.086 | 0.060 | 0.131 | 0.130 | 0.155 |
| noise_s2 | 0.144 | 0.141 | 0.066 | 0.096 | 0.062 | 0.141 | 0.142 | 0.162 |
| no_bottom_bias | 0.223 | 0.222 | 0.062 | 0.194 | 0.061 | 0.224 | 0.226 | 0.204 |

All-images position mean, m:

| variant | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| identity | 0.092 | 0.092 | 0.042 | 0.074 | 0.041 | 0.096 | 0.093 | 0.108 |
| loop | 0.071 | 0.072 | 0.027 | 0.060 | 0.027 | 0.071 | 0.071 | 0.078 |
| speed_1p5 | 0.121 | 0.122 | 0.047 | 0.090 | 0.048 | 0.121 | 0.132 | 0.135 |
| later_start_a | 0.115 | 0.116 | 0.045 | 0.095 | 0.044 | 0.116 | 0.113 | 0.120 |
| noise_s0 | 0.106 | 0.106 | 0.059 | 0.066 | 0.041 | 0.107 | 0.100 | 0.112 |
| noise_s1 | 0.103 | 0.104 | 0.042 | 0.065 | 0.041 | 0.119 | 0.105 | 0.124 |
| noise_s2 | 0.116 | 0.114 | 0.046 | 0.076 | 0.041 | 0.114 | 0.115 | 0.131 |
| no_bottom_bias | 0.187 | 0.186 | 0.043 | 0.158 | 0.041 | 0.188 | 0.189 | 0.171 |

All-images wrong-yaw share:

| variant | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| identity | 0.117 | 0.118 | 0.047 | 0.038 | 0.044 | 0.131 | 0.113 | 0.310 |
| loop | 0.114 | 0.115 | 0.024 | 0.019 | 0.022 | 0.110 | 0.089 | 0.212 |
| speed_1p5 | 0.124 | 0.124 | 0.057 | 0.090 | 0.053 | 0.150 | 0.227 | 0.264 |
| later_start_a | 0.183 | 0.184 | 0.083 | 0.132 | 0.083 | 0.212 | 0.143 | 0.239 |
| noise_s0 | 0.198 | 0.191 | 0.191 | 0.045 | 0.044 | 0.172 | 0.210 | 0.265 |
| noise_s1 | 0.138 | 0.166 | 0.059 | 0.120 | 0.042 | 0.282 | 0.172 | 0.336 |
| noise_s2 | 0.182 | 0.182 | 0.053 | 0.132 | 0.045 | 0.182 | 0.182 | 0.239 |
| no_bottom_bias | 0.125 | 0.125 | 0.047 | 0.056 | 0.044 | 0.133 | 0.110 | 0.212 |

Yaw flips:

| variant | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| identity | 25 | 25 | 5 | 12 | 5 | 31 | 22 | 27 |
| loop | 25 | 25 | 5 | 12 | 5 | 41 | 23 | 29 |
| speed_1p5 | 9 | 9 | 1 | 10 | 3 | 11 | 8 | 25 |
| later_start_a | 7 | 7 | 2 | 2 | 2 | 13 | 7 | 22 |
| noise_s0 | 14 | 12 | 2 | 15 | 3 | 16 | 16 | 19 |
| noise_s1 | 5 | 5 | 1 | 16 | 5 | 17 | 3 | 24 |
| noise_s2 | 10 | 10 | 3 | 27 | 3 | 10 | 10 | 24 |
| no_bottom_bias | 9 | 9 | 5 | 16 | 5 | 17 | 11 | 27 |

### Per object

Wrong-yaw images, summed over the 8 variants:

| object | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| back_2 | 64 | 64 | 0 | 118 | 0 | 203 | 62 | 700 |
| row_2 | 79 | 79 | 0 | 27 | 0 | 37 | 110 | 187 |
| row_5 | 1086 | 1089 | 0 | 354 | 0 | 1078 | 966 | 999 |
| row_6 | 128 | 128 | 0 | 39 | 0 | 129 | 144 | 495 |
| side_1 | 23 | 23 | 139 | 13 | 0 | 170 | 115 | 12 |
| side_2 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| side_3 | 219 | 249 | 580 | 222 | 472 | 208 | 230 | 457 |

Position mean, m (all images, mean over variants):

| object | base | c01 | c02 | c03 | c04 | it011a | it011b | it012 |
|---|---|---|---|---|---|---|---|---|
| back_1 | 0.051 | 0.052 | 0.010 | 0.042 | 0.010 | 0.051 | 0.051 | 0.051 |
| back_2 | 0.084 | 0.077 | 0.006 | 0.073 | 0.009 | 0.087 | 0.084 | 0.080 |
| back_3 | 0.164 | 0.165 | 0.046 | 0.131 | 0.034 | 0.171 | 0.153 | 0.194 |
| row_1 | 0.094 | 0.094 | 0.141 | 0.113 | 0.138 | 0.094 | 0.094 | 0.094 |
| row_2 | 0.062 | 0.061 | 0.006 | 0.046 | 0.006 | 0.063 | 0.065 | 0.074 |
| row_3 | 0.135 | 0.135 | 0.080 | 0.106 | 0.077 | 0.136 | 0.135 | 0.149 |
| row_4 | 0.118 | 0.119 | 0.009 | 0.087 | 0.010 | 0.118 | 0.118 | 0.118 |
| row_5 | 0.250 | 0.251 | 0.016 | 0.119 | 0.018 | 0.248 | 0.246 | 0.248 |
| row_6 | 0.188 | 0.190 | 0.065 | 0.146 | 0.066 | 0.186 | 0.188 | 0.225 |
| side_1 | 0.050 | 0.050 | 0.091 | 0.050 | 0.066 | 0.074 | 0.072 | 0.047 |
| side_2 | 0.039 | 0.039 | 0.018 | 0.035 | 0.018 | 0.039 | 0.039 | 0.039 |
| side_3 | 0.079 | 0.082 | 0.083 | 0.064 | 0.078 | 0.077 | 0.080 | 0.086 |

## 2. Check of the ceiling inputs before running

The transforms in `benchmark/ceiling.py` had been tested but never run. Checked on all 8 variants and
by overlaying boxes on sample images; they do what plan section 3 says.

- `no_false_boxes`: output equals the labelled subset of the base input; second boxes on an object are
  unlabelled and removed (no image keeps two boxes of one object).
- `true_edges`: every labelled static box replaced, person boxes untouched. The oracle box agrees with
  an independent projection of the true prism through the solver's camera code (median 0.4 px, one of
  1004 above 2 px, from the different near clip).
- `fill_missing`: only static boxes, only after the first box, confidence 0.9, no second box created.
  On `identity` it adds 196 boxes (about 16% of the resulting static boxes), 440-460 on the noise seeds.

Two fidelity limits found (neither changed; they are how the oracle was defined):

1. `true_edges` overwrites the `no_bottom_bias` perturbation on static boxes, so `c02`/`c04` static
   inputs of that variant equal `identity`'s, and its large "gain" is partly undoing the perturbation.
2. The bottom edge is moved up 5.5% even where the image cuts the object. On `identity` 80 of 1004
   static boxes reach the image bottom; the detector reports the border on 60% of them (median 359
   against the oracle's 349.5 px). This matches the solver's projection, which flatters the oracle in
   general but may be why the drum `row_1`, cut at the bottom, gets worse (hypothesis, not tested).

Without `no_bottom_bias` (7 variants; baseline position 0.124, yaw share 0.151): `c02` 0.060 and 0.073,
`c03` 0.093 and 0.082, `c04` 0.058 and 0.048. No criterion verdict changes.

## 3. Experiments

"vs" values are baseline -> run.

### c01: no false boxes

Hypothesis: false boxes cause the duplicate person and the ghosts, little of position and yaw error.

| Criterion (declared) | Measured | Holds |
|---|---|---|
| CA1 extra-person images <= 5 in total | 53 -> 0 | yes |
| CA2 yaw share -0.03 or more (mean) | 0.148 -> 0.151 | no |
| CA3 official position -1 cm or more (mean) | 0.136 -> 0.136 | no |

- Matches the hypothesis: false positives 12 -> 0 (official), static false positives 14 -> 1.
- Surprise: static missed images rise 64 -> 73 (guardrail, 7 of 8 variants). Traced for `back_3` on
  `identity`: its box in image 1 (confidence 0.78, under the 0.8 single-box threshold) is reported by
  the baseline only because a false box in image 0 had started a track there. The baseline borrows
  evidence from a false box; a stricter reporting rule would show the same.
- Per object: only `side_3` moves (31 -> 68 wrong-yaw images on `noise_s1`, 14 -> 5 on `noise_s0`), a
  sign of how sensitive that object is.

### c02: true static edges

Hypothesis: edge noise and hidden parts, not the fit or selection, cause most position and quarter-turn
yaw error.

| Criterion | Measured | Holds |
|---|---|---|
| CA1 position -3 cm or more | 0.136 -> 0.060 | yes |
| CA2 yaw share -0.05 or more | 0.148 -> 0.070 | yes |
| CA3 yaw share >= 0.05 on some variant | `noise_s0` 0.191, `later_start_a` 0.083, three more >= 0.05 | yes |

- `row_5`, `row_2`, `row_6`, `back_2`: no wrong-yaw image left; flips 104 -> 24.
- Worse with perfect edges: `side_3` 219 -> 580 wrong-yaw images, `side_1` 23 -> 139 (all of it on
  `noise_s0`, position there 0.06 -> 0.23 m). `noise_s0`'s share barely moves (0.198 -> 0.191).
  Official yaw p95 rises on 6 of 8 variants.
- Guardrails: `loop` duplicates (official 0 -> 1, all images 1 -> 3); `noise_s0` out-of-view position
  0.067 -> 0.088 m.
- `row_1` position worse (0.094 -> 0.141 m; limit 2 of section 2).
- So the hypothesis holds for position and for the containers and `row_6`, not for all yaw: what is
  left on `side_3` and `side_1` is in the model (section 4).

### c03: missing static boxes filled

Hypothesis: withheld boxes cost little; filling matters only on the noise variants.

| Criterion | Measured | Holds |
|---|---|---|
| CA1 noise seeds, all-images position -1 cm or more | 0.108 -> 0.069 | yes |
| CA2 noise seeds, yaw share -0.03 or more | 0.173 -> 0.099 | yes |

- **Hypothesis and expected effect failed.** Clean variants gain too: `identity` position -1.9 cm
  (official), yaw share 0.117 -> 0.038; `speed_1p5` -3.4 cm. The noise variants end with lower
  position error than the baseline `identity`, not just closer to it.
- `row_5` 1086 -> 354 wrong-yaw images (22 of its 119 boxes on `identity` are filled ones); but
  `back_2` 64 -> 118 and flips up on `side_3` (26 -> 52) and on the noise seeds.
- Guardrails: static duplicates 5 -> 211 object-images (164 of them in `loop`), official duplicates
  0 -> 42. Traced: a track started by two false boxes near `back_2` (images 134, 137) later captures
  `back_2`'s detected boxes and lives to the end. `noise_s1` gains 4 static false positives.
- Trust: the added boxes are true silhouettes with occlusion ignored. The experiment cannot say how
  much of the gain comes from having more boxes and how much from some of them being perfect. It must
  not be read as the gain available from better coasting or memory.

### c04: all three

Hypothesis: what remains is the model's own error.

| Criterion | Measured | Holds |
|---|---|---|
| CA1 position still >= 0.06 m | 0.058 | **no** (by 2 mm; the baseline's seed spread is 14 mm) |
| CA2 yaw share still >= 0.03 | 0.047 | yes |

- Effects do not add: position is barely below `c02` (0.060), so false and missing boxes contribute
  almost nothing once edges are true.
- All remaining wrong yaw is `side_3` (472 images, mostly the first 6 s), plus one `side_2` image. CA2
  therefore rests on one object, and section 4 shows it is a cost tie.
- No guardrail regression. `row_1` position worse as in `c02`.

### it011a / it011b: switch margin 0 and 3 (baseline 1)

Hypothesis: wrong yaw is a selection problem; margin 0 gives fewer wrong-yaw images and more flips,
margin 3 the reverse.

| Criterion | it011a (margin 0) | it011b (margin 3) |
|---|---|---|
| YA1 yaw share -0.03 | 0.148 -> 0.171: no | -> 0.156: no |
| YA2 wrong-yaw images not up on >= 7 of 8 | 3 of 8: no | 5 of 8: no |
| YA3 not worse on any noise seed | `noise_s1` 0.138 -> 0.282: no | `noise_s0`, `noise_s1` worse: no |
| YA4 >= 2 objects improve by >= 10 images | yes (`back_2`, `row_2`, `row_5`, `side_3`) | yes (`row_5`, `side_3`) |
| YA5 no object worse beyond limits | no (`back_2`, `row_5`, `side_1`) | no (`row_2`, `side_1`, `row_6`, `side_3`) |
| YA6 position not worse by > 5 mm | +1.3 mm: yes | -0.5 mm: yes |
| YR1 yaw share worse by > 0.01 | +0.023: **rejection** | +0.008: no |
| YR2 episode >= 30 images longer | no | no |
| YR3 position worse by > 1 cm | no | no |

- Margin 0: more flips (104 -> 156) as predicted, but **more** wrong yaw, not less. Margin 3: slightly
  more wrong yaw, flips about unchanged (100).
- YA4 holding in both shows how little "some objects improved" means here: others got worse by more.
- Guardrails: `noise_s1` out-of-view position 0.057 -> 0.111 m (a); `speed_1p5` 0.083 -> 0.135 m (b).
- The mean change of both is inside the baseline's seed spread of the share (0.06); single variants
  move more (`noise_s1` +0.144 under a, `speed_1p5` +0.103 under b). Neither is adopted.

### it012: no axis pull, no snapped start

Hypothesis: both encode the layout. Expected: small loss on aligned objects, small gain on the three
rotated ones.

| Criterion | Measured | Holds |
|---|---|---|
| XA1 yaw share costs <= 0.01 | 0.148 -> 0.260 | no |
| XA2 position costs <= 5 mm | 0.136 -> 0.147 (+11 mm) | no |
| XA3 no object worse beyond limits | many (`back_2`, `row_2`, `row_6`, `side_3`, `back_3`) | no |
| XR1 yaw share worse by > 0.02 | +0.112 | **rejection** |

- **Expectation failed.** The loss is large, and the rotated container `back_2` (10 deg) is the biggest
  loser (64 -> 700 wrong-yaw images, flips 1 -> 28). Only `side_1` (25 deg) gains a little (23 -> 12);
  `side_2` is unchanged. Flips 104 -> 197.
- `no_bottom_bias` position improves (0.223 -> 0.204) while every other variant gets worse.
- Guardrails: a few more static false positives (14 -> 19), one more miss on `later_start_a`, one
  duplicate on `speed_1p5`.
- Trust: two parameters changed together, so their shares are unknown. The prior (period 90 deg) costs
  the same for both quarter-turn orientations, so it does not choose between them; why removing it
  makes the choice so much worse was not examined.

### Run time (recorded only)

Sum of official solve times over variants: baseline 669 s; `c01` 617, `c02` 458, `c03` 777, `c04` 576,
`it011a` 631, `it011b` 614, `it012` 582 s. The machine was shared and load averages ranged from 2 to 16,
so these say nothing reliable about speed.

## 4. Fit-cost diagnostic

Tool: `experiments/fit_cost.py` (evaluation tooling, reads ground truth; tests in
`experiments/tests/test_fit_cost.py`). Input: the recorded `it000` run's trace and inputs (read only).
Full output: `experiments/results/it000_fit_cost.md` and `.json`.

**Method.** Each track's boxes are rebuilt step by step from the trace; the cost function is captured
from `StaticTrack.fit` itself (whole history, soft-l1 edges, occluded edges one-sided, priors). The
rebuild reproduces the traced costs to at most 0.0046 over all 3156 fits. "Right"/"wrong" is the long
side of the footprint within 45 deg of the true direction or of its perpendicular; length >= width is
enforced, so a quarter turn cannot be undone by swapping the two.

**The answer depends on how the cost is evaluated**, so all three ways are given. Shares of 1521
wrong-yaw object-images (4 objects, 8 variants):

| Evaluation at each time | wrong cheaper | right cheaper by <= 1.0 | right cheaper by > 1.0 |
|---|---|---|---|
| `fixed`: true position, size, height; footprint as is or turned. Nothing re-optimised | 51% | 2% | 47% |
| `yaw_fixed`: yaw held at true / true + 90; position, size, height re-optimised | 77% | 12% | 11% |
| `half`: everything re-optimised, yaw within +-45 deg of each direction | **90%** | **10%** | **0.6% (9 images)** |

Only `half` says what choosing between minima could achieve: selection picks among optimised fits, not
at the true pose. None of the sector minima sits on a sector edge on the wrong-yaw images, and all
converged.

Per object (`half`, cost wrong minus right):

| object | wrong images | median difference | near tie (abs <= 1) | wrong cheaper by > 1 | right cheaper by > 1 |
|---|---|---|---|---|---|
| row_5 | 1094 | -11.6 | 17% | 83% | 0 |
| row_2 | 79 | +0.14 | 95% | 4% | 1 image |
| side_3 | 220 | -0.10 | 73% | 24% | 6 images |
| row_6 | 128 | 0.00 | 98% | 0% | 2 images |

**Statement.** In the main the wrong orientation has the lower cost (or the two are tied); selection
failing to reach a clearly cheaper right orientation is rare. The solver's own cost exceeds the better
sector minimum by more than the margin on 17 of 1521 images (1%). Of the 9 images with the right one
cheaper by more than the margin, one of the solver's starts had ended in the right sector on only 1
(so most of these few are search misses).

- `row_5` (68% of all baseline wrong-yaw images): on `identity` right is cheaper by about 0.1 in the
  first 2 s, wrong by 9-26 from about 3 s to 10 s, about even at 11-13 s (when the solver is right),
  and wrong by 1-2 at the end. Its left edge lies more than 3 sigma inside the true silhouette in 84
  of 96 `identity` boxes (behind a drum); the solver flags 81 of those as occluded, so this is not a
  missed flag. With the edge one-sided and the others noisy, the data favour the turn; the fit even
  narrows the width on wrong images to a median 0.87 m (all variants) against a 1.00 +- 0.05 prior. `c02` removes the error, but it
  removes noise and occlusion together, so which of the two is responsible is not separated.
- `row_6`, `side_3` (pallets, identical length and width priors): ties. The wrong-yaw footprint of
  `row_6` is nearly square (|l - w| < 5 cm on 85% of its wrong images; `side_3` 21% in `it000`, 87% in
  `c02`), where "long side direction" is close to undetermined.
- `row_2`: ties within the margin, early in the track.

**Additional (not pre-declared): the same diagnostic on the ceiling runs** for the errors that survive
perfect edges (`c02_fit_cost_side.md`, `c04_fit_cost_side_3.md`). `c02`: all 582 `side_3` and 139
`side_1` wrong-yaw images are ties (difference at most 0.16, `side_3` at most 0.04), although at the
true pose and size the right footprint is far cheaper: another position and size explain the same boxes
equally well. `c04`: all 474 `side_3` images likewise (median -0.01).

**Supplementary, for `it010`.** Data cost of the newest 20 boxes at the two sector minima favours right
by more than 2 on 263 of the 1521 wrong images (17%; 258 are `row_5`), favours wrong by more than 2 on
569 (37%), and favours wrong by more than 2 on 77 of 3528 right-yaw images. This is **not** a
simulation of `it010` (its hypotheses come from solver starts, and it has hysteresis and a hold); it
suggests limited headroom, none on the ties.

**Limits of the diagnostic.** Minima are found by local optimisation from the truth, the solver's
estimate and the previous minimum (ground-truth seeded; a lower minimum could be missed). A remembered
image takes the costs of the latest fit. Tracks are assigned to objects by detection labels; the count
(1521) differs slightly from the scorer's for these objects (1512), which matches by distance.

## 5. Gate G1

Pre-declared rules (plan section 5 and the definitions' `decision_gate`) applied literally:

| Rule | Condition met? | Consequence |
|---|---|---|
| c02 removes most wrong yaw (CA2) and the probes do not move it: `it020`, `it022`, then `it010` | CA2 holds. Neither margin reduces wrong yaw; their mean change is inside the seed spread | fires |
| Wrong yaw survives true edges (CA3) or the probes move it: `it010` first | CA3 holds. `it012` moves it (for the worse) | **also fires** |
| c01 CA1: the duplicate person is false boxes: go to `it030` | holds | `it030` targets the right cause |
| c01 CA2/CA3 fail: `it021` last or dropped | both fail (`it021`'s own gate: skipped) | drop `it021` |
| c03 changes little: no memory or coasting work | not met: c03 changes much | rule does not fire; confounded (section 3) |
| c03 CA2: favour `it010` over margin tuning | holds | margin tuning dropped |
| c04 CA1: model limits position, `it022` and size priors move up | fails (0.058 < 0.06) | no promotion |
| c04 CA2: `it010` needed whatever the detector | holds | see below: rests on a tie `it010` cannot break |
| `it011a/b` adopted only if they meet the yaw criteria | neither does | margin stays 1.0 |
| `it012` accepted only if XA1-XA3 hold | none / rejection | keep the axis prior; list the layout dependence as a limitation |

**The two ordering rules are not exclusive and both fire**: G1 as written does not choose the order.

**Recommended phase 2 order (my judgement, the owner decides):**

1. `it020` (view quality), then `it022` (online shortfall).
2. `it010` (two hypotheses), rebased on whatever step 1 accepts.
3. `it030`, then `it031` only if DA2 says so; `it050`, `it051` if needed; `it040`.
4. Drop `it021`. No further margin tuning.

Why observations before `it010`: edges are the largest measured lever; on the current cost, there is
almost never a clearly cheaper right orientation to switch to; the survivors of CA3 are ties
(differences of 0.01-0.16, and the newest 20 boxes never favour the right one by `it010`'s switch
evidence of 2), so CA3 holding does not show that selection can fix them. Against: CA3 and the `c03`/`c04` gates literally point to `it010`, and on 17%
of wrong images (almost all `row_5`) recent boxes do favour the right orientation.

Expect modest results from step 1. `it020` down-weights border-cut and small boxes: on `identity`
`row_5` has no border-cut box and 32 of 96 small ones, and its hidden left edge is not what `it020`
changes (`row_2`, with 70 of 110 boxes at the border, is more in its scope). `it022` was not promoted
by `c04` and is partly circular on `no_bottom_bias` (plan section 8). Two mechanisms found here have
**no planned iteration**, and the owner may want drafts: the weight or modelling of edges next to an
occluder (`row_5`), and the undetermined orientation of near-square footprints under equal priors
(`row_6`, `side_3`: a prior change, or reporting the ambiguity).

## 6. Expectations that did not hold

1. `c03`: withheld boxes do not "cost little", and the effect is not limited to the noise variants.
2. `c03`: filling gaps was not harmless: 211 duplicate object-images against 5.
3. `c04`: position does not stay at 6 cm or more (0.058, CA1 fails narrowly).
4. `c02`: "most wrong yaw gone except where two orientations give the same silhouette" holds in total
   (55% fewer), but `side_3` and `side_1` get **worse** with perfect edges, and `noise_s0` barely moves.
5. `c01`: removing false boxes increases static misses (64 -> 73).
6. `it011a`: margin 0 gives more wrong yaw, not fewer; the selection hypothesis is not supported.
7. `it011b`: margin 3 does not reduce flips noticeably (104 -> 100).
8. `it012`: not a small loss with a gain on rotated objects, but a large loss, largest on a rotated one.
9. G1: the gate was meant to choose the order and does not.

`row_5`'s drum occlusion (findings G1) is consistent with these results, with one addition: the hidden
edge is flagged as intended, and the flag is not enough.

As expected: `c01` CA1 and near-zero false positives with position and yaw unchanged; `c02` CA1-CA3;
`c03` CA1-CA2 as thresholds; `c04` CA2; the ties on `row_2` and `side_3` that the findings suspected.

## 7. What one scene cannot settle, and what a generator would need

Every variant re-uses one recording: the 8 variants are not independent (`loop` starts with `identity`;
the noise seeds only drop and jitter), and `row_5` alone is 68% of the baseline's wrong-yaw images.

| Phase 1 conclusion limited by one scene | What a generator would need to resolve it |
|---|---|
| Yaw errors are cost-preferred (mostly one occluded container) | many containers behind occluders, with random relative pose, occluder size and approach path; measure how often the cost prefers the turn |
| Edge errors are the main lever; noise and occlusion not separated | boxes of the visible part from a depth buffer, with and without detector noise, as separate switches |
| Near-square ties on pallets | pallets with varied aspect ratios and sizes (equal and unequal), random yaw, and paths that do or do not give an oblique view |
| The axis prior is needed (`it012`) | floor plans with objects at arbitrary yaw; here only three are rotated |
| Missing boxes matter (`c03`) | longer and clustered dropouts with noisy (not true) boxes restored. A jittered fill oracle on this recording would already separate "more views" from "perfect views" |
| The duplicate person is false boxes (`c01`) | two or more real people, close together, plus recurring false person boxes, to price `it030`/`it031` |
| False boxes lend evidence to real tracks (`back_3`) | many cold starts with a fitted false-box process, to price stricter reporting |

The generator was out of scope and was not built.

## 8. Reproduction, tooling changes, problems

- Environment: Python 3.13.13, numpy 2.2.6, scipy 1.15.3 (a local `.venv` from `requirements.txt`),
  8 CPUs, `--jobs 6`, one iteration at a time. All seven runs: clean tree, no failures, solver code
  identical to `it000`'s. Commit of each run is in its result file.
- Runs: `python experiments/run_iteration.py experiments/iterations/<name>.json --jobs 6`, then
  `python experiments/compare.py <name> --out experiments/results/<name>.compare.md`.
- Diagnostic: `python experiments/fit_cost.py experiments/runs/it000_baseline_refactor --jobs 6
  --json experiments/results/it000_fit_cost.json --out experiments/results/it000_fit_cost.md`;
  for the ceiling runs add `--objects side_3 side_1` (`c02`) or `--objects side_3` (`c04`).
- New tooling: `experiments/fit_cost.py` and its tests. No existing tool, solver file, criterion or
  parameter was changed; no bug in the existing tools blocked or distorted a run; nothing was re-run.
- Ceiling runs have no byte-identity or reference check (the definitions ask for none).
- Not examined: why `it012` hurts `back_2`; the cause of `row_1`'s loss in `c02`; a global search
  for lower minima in the diagnostic.
