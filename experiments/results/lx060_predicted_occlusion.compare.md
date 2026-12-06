# lx060_predicted_occlusion vs parent lx001_baseline_x86 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): accepted as a flag; not a candidate for promotion to default.**

- Hypothesis: A hidden edge that is only made one-sided leaves the fit free to turn or narrow the footprint behind the occluder (row_5 behind a drum). Predicting the occluder silhouette from the world model itself and comparing the box edge with the predicted VISIBLE box keeps that edge informative. Offline (identity, docs/image-feasibility.md): on every fifth image the cheaper candidate was right on 20/30 bad-set object-images against 5/30 for the current cost and wrong on 13/187 good ones against 14/187; row_5 position 0.214 -> 0.137 m. It did not meet the pre-declared selector thresholds.
- Expected effect: As it060.
- Code: 3fd241d208c2; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| F1 | True | The run validates (identity variant equals session_a inputs). The verdict is rule R2 (plan section 5.3) and, for a combination, experiments/combine.py. | identity_validation: True |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | loop | af_static_fp | 12 | 13 |  |
| parent | later_start_a | off_dup | 0 | 1 |  |
| parent | later_start_a | af_static_fp | 0 | 1 |  |
| parent | later_start_a | af_static_dup | 1 | 2 |  |
| parent | noise_s5 | off_dup | 0 | 1 |  |
| parent | noise_s5 | af_static_fp | 0 | 1 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | loop | af_static_fp | 12 | 13 |  |
| baseline | later_start_a | off_dup | 0 | 1 |  |
| baseline | later_start_a | af_static_fp | 0 | 1 |  |
| baseline | later_start_a | af_static_dup | 1 | 2 |  |
| baseline | noise_s5 | off_dup | 0 | 1 |  |
| baseline | noise_s5 | af_static_fp | 0 | 1 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: accepted as a flag.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.0044 | 9 / 2 / 0 | 0.065 | -0.007673 .. -0.001718 | no |
| af_pos_mean (lower) | -0.005345 | 10 / 1 / 0 | 0.012 | -0.0087 .. -0.002563 | gain |
| af_yaw45_share (lower) | -0.0063 | 6 / 4 / 1 | 0.754 | -0.03956 .. +0.02597 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: af_pos_mean.

Significant harms: none.

| promotion checklist | met |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | **no** |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | **no** |

Gain rests on one object: yaw_over_45deg: row_5; pos_mean: row_5.

Objects worse on their mean beyond the limits: side_3 yaw_over_45deg +18.9 (limit 10).

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets revised acceptance criteria, no guardrail breach.** Pre-registered verdict: acceptance met but guardrail regression.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| F1 | True | True | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_spurious | 1 (1, 1) | later_start_a +1 | +2 | 0 / 2 / 9 | 0.500 | no |
| parent | af_static_spurious | 5 (5, 1) | later_start_a +2 | +1 | 2 / 2 / 7 | 1.000 | no |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s4 -0.0014 | -0.075 | 11 / 0 / 0 | 0.001 | no |
| baseline | off_spurious | 1 (1, 1) | later_start_a +1 | +2 | 0 / 2 / 9 | 0.500 | no |
| baseline | af_static_spurious | 5 (5, 1) | later_start_a +2 | +1 | 2 / 2 / 7 | 1.000 | no |
| baseline | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s2 -0.0011 | -0.0753 | 11 / 0 / 0 | 0.001 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.004618 | -0.0035 | 9 / 2 / 0 | 0.065 | -0.007891 .. -0.001873 |  | 0.047 |
| off_pos_mean, noise seeds only | 6 | -0.003717 | -0.0021 | 4 / 2 / 0 | 0.688 | -0.009617 .. +0.0003333 |  | |
| off_pos_p95 (lower), all variants | 11 | -0.02318 | -0.0139 | 10 / 1 / 0 | 0.012 | -0.04196 .. -0.007945 | gain | 0.237 |
| off_pos_p95, noise seeds only | 6 | -0.0209 | -0.008 | 5 / 1 / 0 | 0.219 | -0.05241 .. +0.002 |  | |
| af_pos_mean (lower), all variants | 11 | -0.005509 | -0.0046 | 10 / 1 / 0 | 0.012 | -0.008846 .. -0.0027 | gain | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.004367 | -0.00205 | 5 / 1 / 0 | 0.219 | -0.01025 .. -0.00035 |  | |
| af_pos_p95 (lower), all variants | 11 | -0.03322 | -0.026 | 9 / 1 / 1 | 0.021 | -0.05417 .. -0.01523 | gain | 0.128 |
| af_pos_p95, noise seeds only | 6 | -0.02947 | -0.0167 | 5 / 0 / 1 | 0.062 | -0.06518 .. -0.00595 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.002245 | -0.0073 | 6 / 5 / 0 | 1.000 | -0.0452 .. +0.03751 |  | 0.154 |
| off_yaw_mean, noise seeds only | 6 | +0.002183 | +0.0188 | 3 / 3 / 0 | 1.000 | -0.07073 .. +0.0618 |  | |
| af_yaw45_share (lower), all variants | 11 | -0.006873 | -0.0045 | 6 / 4 / 1 | 0.754 | -0.04017 .. +0.02525 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | +0.002583 | +0.01145 | 3 / 3 / 0 | 1.000 | -0.05295 .. +0.05088 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | -17.55 | -6 | 6 / 4 / 1 | 0.754 | -65.27 .. +28.91 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | +3.5 | +15.5 | 3 / 3 / 0 | 1.000 | -71.33 .. +68.5 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | -24.73 | -1 | 6 / 0 / 5 | 0.031 | -41.73 .. -8.727 | gain | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | -19 | +0 | 2 / 0 / 4 | 0.500 | -42.67 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | -1.909 | +0 | 5 / 2 / 4 | 0.453 | -4.273 .. +0.1818 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | -1.667 | -0.5 | 3 / 1 / 2 | 0.625 | -5.333 .. +1 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | +0.9091 | +0 | 1 / 1 / 9 | 1.000 | -2.455 .. +5.182 |  | -1.692 (-6.099 .. +2.614) |
| row_5 | 11 | -45.73 | -2 | 6 / 0 / 5 | 0.031 | -80.18 .. -15.27 | gain | +2.583 (-0.1322 .. +5.744) |
| row_6 | 11 | +8.545 | -5 | 6 / 3 / 2 | 0.508 | -5.636 .. +25.18 |  | -2.392 (-6.142 .. +1.193) |
| side_3 | 11 | +18.73 | +5 | 2 / 8 / 1 | 0.109 | -3.364 .. +40.91 |  | -3.325 (-6.825 .. -0.1652) |

Pooled over 131 object-variant pairs: mean -1.473, 95% interval -5.47 .. +2.428 (whole variants resampled); better on 15, worse on 12, equal on 104 pairs. Objects better on the mean: row_5; worse: back_2, row_6, side_3. **The pooled gain rests on row_5.**

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | +0.003755 | +0 | 5 / 5 / 1 | 1.000 | +0.0007818 .. +0.007037 | harm | -0.005795 (-0.009215 .. -0.002861) |
| back_3 | 11 | -0.007436 | -0.0059 | 9 / 2 / 0 | 0.065 | -0.0174 .. +0.002 |  | -0.004769 (-0.008307 .. -0.001665) |
| row_3 | 11 | +0.004227 | +0.0044 | 4 / 7 / 0 | 0.549 | -0.01 .. +0.01968 |  | -0.005838 (-0.008952 .. -0.003031) |
| row_4 | 11 | -0.007973 | -0.0093 | 8 / 3 / 0 | 0.227 | -0.01286 .. -0.002945 |  | -0.00472 (-0.008062 .. -0.001928) |
| row_5 | 11 | -0.0376 | -0.0285 | 6 / 5 / 0 | 1.000 | -0.0725 .. -0.006982 |  | -0.002004 (-0.00375 .. -5.535e-05) |
| row_6 | 11 | -0.009345 | +0.0009 | 5 / 6 / 0 | 1.000 | -0.03157 .. +0.007437 |  | -0.004594 (-0.008133 .. -0.001586) |
| side_3 | 11 | -0.005091 | -0.0083 | 6 / 5 / 0 | 1.000 | -0.01473 .. +0.004555 |  | -0.004984 (-0.008189 .. -0.00208) |

Pooled over 131 object-variant pairs: mean -0.004993, 95% interval -0.008039 .. -0.002412 (whole variants resampled); better on 43, worse on 33, equal on 55 pairs. Objects better on the mean: back_3, row_4, row_5, row_6, side_3; worse: back_2, row_3. 

### What still argues against it (R1 does not block on these)

- yaw_over_45deg: the pooled gain over object-variant pairs (-1.473) rests on row_5; without it +2.583 (95% interval -0.1322 .. +5.744). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- yaw_over_45deg: worse on the mean over variants for side_3 (+18.7; worse on 8, better on 2 variants), row_6 (+8.55; worse on 3, better on 6 variants), back_2 (+0.909; worse on 1, better on 1 variants)
- pos_mean: worse on the mean over variants for row_3 (+0.00423; worse on 7, better on 4 variants), back_2 (+0.00375; worse on 5, better on 5 variants)
- guardrail off_spurious vs parent: worse in sum by 2 (worst later_start_a 1), within tolerance 1
- guardrail af_static_spurious vs parent: worse in sum by 1 (worst later_start_a 2), within tolerance 5
- guardrail off_spurious vs baseline: worse in sum by 2 (worst later_start_a 1), within tolerance 1
- guardrail af_static_spurious vs baseline: worse in sum by 1 (worst later_start_a 2), within tolerance 5

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.108 (-0.005 / -0.005) | 0.309 (-0.021 / -0.021) | 0.193 (-0.046 / -0.046) | 0.086 (-0.006 / -0.006) | 0.050 (-0.067 / -0.067) | 18 (-7 / -7) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 289.6 (+183.150 / +194.330) |
| loop | 0.088 (-0.009 / -0.009) | 0.302 (-0.014 / -0.014) | 0.226 (-0.025 / -0.026) | 0.062 (-0.009 / -0.009) | 0.064 (-0.050 / -0.050) | 19 (-6 / -6) | 106 (-63 / -63) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 714.8 (+462.070 / +479.390) |
| speed_1p5 | 0.137 (-0.004 / -0.003) | 0.370 (-0.064 / -0.064) | 0.286 (+0.002 / +0.006) | 0.117 (-0.004 / -0.004) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 171.3 (+104.010 / +116.700) |
| later_start_a | 0.109 (-0.003 / -0.002) | 0.281 (-0.007 / -0.007) | 0.381 (+0.089 / +0.101) | 0.111 (-0.005 / -0.004) | 0.234 (+0.046 / +0.051) | 9 (+2 / +2) | 62 (-1 / -1) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 186.7 (+117.140 / +119.350) |
| noise_s0 | 0.117 (-0.017 / -0.017) | 0.282 (-0.095 / -0.095) | 0.243 (-0.156 / -0.156) | 0.088 (-0.018 / -0.018) | 0.085 (-0.114 / -0.113) | 17 (+3 / +3) | 64 (-71 / -71) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 170.3 (+93.050 / +104.510) |
| noise_s1 | 0.131 (+0.002 / +0.002) | 0.328 (-0.027 / -0.033) | 0.341 (+0.045 / +0.045) | 0.104 (+0.001 / +0.001) | 0.186 (+0.048 / +0.048) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 199.3 (+124.530 / +128.660) |
| noise_s2 | 0.144 (+0.001 / +0.001) | 0.385 (+0.015 / +0.002) | 0.381 (+0.064 / +0.065) | 0.116 (-0.000 / -0.000) | 0.209 (+0.027 / +0.027) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 179.6 (+106.420 / +109.170) |
| noise_s3 | 0.145 (-0.003 / -0.003) | 0.355 (-0.013 / -0.011) | 0.439 (-0.007 / -0.008) | 0.127 (-0.002 / -0.002) | 0.355 (-0.005 / -0.005) | 8 (-2 / -2) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 180.1 (+105.900 / +114.280) |
| noise_s4 | 0.175 (-0.001 / -0.001) | 0.562 (-0.002 / -0.002) | 0.381 (-0.035 / -0.035) | 0.159 (-0.002 / -0.002) | 0.299 (-0.034 / -0.034) | 4 (-10 / -10) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 184.7 (+113.100 / +118.690) |
| noise_s5 | 0.132 (-0.003 / -0.003) | 0.325 (-0.003 / -0.003) | 0.396 (+0.103 / +0.105) | 0.119 (-0.005 / -0.005) | 0.225 (+0.094 / +0.094) | 13 (-1 / -1) | 107 (-43 / -43) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 12 (= / =) | 0 (= / =) | 174.1 (+104.950 / +106.260) |
| no_bottom_bias | 0.215 (-0.008 / -0.008) | 0.461 (-0.024 / -0.024) | 0.252 (-0.058 / -0.059) | 0.176 (-0.011 / -0.011) | 0.103 (-0.021 / -0.021) | 9 (= / =) | 79 (-42 / -42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 293.4 (+188.500 / +182.900) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- speed_1p5: off_yaw_mean 0.284 -> 0.286
- later_start_a: off_yaw_mean 0.292 -> 0.381
- later_start_a: af_yaw45_share 0.188 -> 0.234
- later_start_a: af_yaw_flips 7 -> 9
- noise_s0: af_yaw_flips 14 -> 17
- noise_s1: off_pos_mean 0.129 -> 0.131
- noise_s1: off_yaw_mean 0.296 -> 0.341
- noise_s1: af_pos_mean 0.103 -> 0.104
- noise_s1: af_yaw45_share 0.138 -> 0.186
- noise_s2: off_pos_mean 0.144 -> 0.144
- noise_s2: off_pos_p95 0.371 -> 0.385
- noise_s2: off_yaw_mean 0.317 -> 0.381
- noise_s2: af_yaw45_share 0.182 -> 0.209
- noise_s5: off_yaw_mean 0.293 -> 0.396
- noise_s5: af_yaw45_share 0.132 -> 0.225

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 9 | 3 -> 6 | 0.210 -> 0.108 |
| identity | row_6 | 16 -> 11 | 12 -> 2 | 0.173 -> 0.190 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_5 | 249 -> 115 | 3 -> 7 | 0.175 -> 0.099 |
| loop | row_6 | 16 -> 11 | 12 -> 2 | 0.114 -> 0.111 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.041 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.315 -> 0.274 |
| later_start_a | row_5 | 87 -> 85 | 2 -> 4 | 0.199 -> 0.202 |
| later_start_a | row_6 | 0 -> 39 | 0 -> 3 | 0.104 -> 0.110 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | row_5 | 135 -> 2 | 1 -> 2 | 0.325 -> 0.170 |
| noise_s0 | row_6 | 43 -> 32 | 2 -> 4 | 0.098 -> 0.103 |
| noise_s0 | side_3 | 16 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.241 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.061 -> 0.065 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.202 |
| noise_s2 | side_3 | 77 -> 121 | 2 -> 4 | 0.083 -> 0.066 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.186 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.217 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.091 -> 0.072 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.141 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.362 -> 0.363 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_5 | 150 -> 113 | 0 -> 3 | 0.275 -> 0.211 |
| noise_s5 | row_6 | 5 -> 74 | 4 -> 1 | 0.136 -> 0.155 |
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.120 -> 0.128 |
| no_bottom_bias | row_5 | 121 -> 14 | 1 -> 2 | 0.172 -> 0.121 |
| no_bottom_bias | row_6 | 44 -> 85 | 6 -> 3 | 0.383 -> 0.279 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 9 | 3 -> 6 | 0.210 -> 0.108 |
| identity | row_6 | 16 -> 11 | 12 -> 2 | 0.173 -> 0.190 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_5 | 249 -> 115 | 3 -> 7 | 0.175 -> 0.099 |
| loop | row_6 | 16 -> 11 | 12 -> 2 | 0.114 -> 0.111 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.041 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.314 -> 0.274 |
| later_start_a | row_5 | 83 -> 85 | 2 -> 4 | 0.198 -> 0.202 |
| later_start_a | row_6 | 0 -> 39 | 0 -> 3 | 0.100 -> 0.110 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | row_5 | 135 -> 2 | 1 -> 2 | 0.324 -> 0.170 |
| noise_s0 | row_6 | 43 -> 32 | 2 -> 4 | 0.098 -> 0.103 |
| noise_s0 | side_3 | 14 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.241 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.062 -> 0.065 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.202 |
| noise_s2 | side_3 | 77 -> 121 | 2 -> 4 | 0.081 -> 0.066 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.186 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.217 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.090 -> 0.072 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.141 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.293 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.363 -> 0.363 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_5 | 150 -> 113 | 0 -> 3 | 0.272 -> 0.211 |
| noise_s5 | row_6 | 5 -> 74 | 4 -> 1 | 0.136 -> 0.155 |
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.119 -> 0.128 |
| no_bottom_bias | row_5 | 121 -> 14 | 1 -> 2 | 0.171 -> 0.121 |
| no_bottom_bias | row_6 | 44 -> 85 | 6 -> 3 | 0.383 -> 0.279 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3), row_5 19.5-30.0 s (106). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.2 s (62), side_3 0.1-2.0 s (20), side_3 2.2-7.4 s (53), row_6 2.3-4.2 s (20), row_5 6.9-7.2 s (4), row_5 8.7-10.5 s (19), row_6 8.7-10.5 s (19). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_6 3.5-4.4 s (10), row_6 5.5-7.6 s (22), side_3 7.9-7.9 s (1), back_2 8.7-15.0 s (64), side_3 13.1-13.3 s (3), row_5 14.8-14.9 s (2). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 2.2-4.9 s (28), side_3 6.8-13.4 s (67). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), side_3 1.3-1.7 s (5), side_3 2.4-13.9 s (116), row_6 6.2-6.2 s (1). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 5.3-8.0 s (28), back_2 6.8-14.1 s (74), side_3 7.9-15.0 s (72), row_6 9.1-10.5 s (15). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-13.2 s (103), row_2 5.0-5.5 s (6). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-10.7 s (107), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), side_3 0.8-4.0 s (33), row_2 4.8-5.0 s (3), side_3 7.4-15.0 s (77), row_6 7.7-15.0 s (74), row_5 14.4-14.9 s (6). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_6 3.4-3.9 s (6), row_6 7.2-15.0 s (79), side_3 8.1-11.7 s (37), row_5 12.9-14.2 s (14). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

4 jobs on 4 CPUs; load average start [2.2, 3.89, 3.91], end [1.67, 3.04, 3.63].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 289.6 | 290.8 | 1639.0 | 4058.9 | 5080.1 | 95.240 |
| loop | 714.8 | 743.2 | 2240.9 | 5383.8 | 7448.2 | 235.4 |
| speed_1p5 | 171.3 | 172.6 | 1433.4 | 3420.1 | 4076.7 | 54.620 |
| later_start_a | 186.7 | 185.6 | 1633.0 | 3230.4 | 4792.7 | 67.320 |
| noise_s0 | 170.3 | 168.9 | 996.6 | 2378.1 | 2970.5 | 65.760 |
| noise_s1 | 199.3 | 204.9 | 1026.3 | 3145.0 | 4306.6 | 70.620 |
| noise_s2 | 179.6 | 182.9 | 1055.4 | 2687.4 | 3791.3 | 70.440 |
| noise_s3 | 180.1 | 178.4 | 932.7 | 2697.8 | 3886.3 | 65.840 |
| noise_s4 | 184.7 | 180.6 | 1006.6 | 2700.8 | 4896.4 | 66.010 |
| noise_s5 | 174.1 | 178.5 | 1012.3 | 2517.9 | 3570.9 | 67.850 |
| no_bottom_bias | 293.4 | 289.1 | 1751.8 | 3849.3 | 5678.3 | 110.5 |

