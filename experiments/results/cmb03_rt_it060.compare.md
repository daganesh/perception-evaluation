# cmb03_rt_it060 vs parent lx001_baseline_x86 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): not accepted as a flag: significant harm; not a candidate for promotion to default.**

- Hypothesis: Real-time path selection removes most of the fits that make predicted occlusion slow, while keeping its position gain.
- Expected effect: Position gain of lx060 largely kept; step time well below lx060. Interaction unknown: --rt skips refits and predicted occlusion changes what a refit would find.
- Code: 8bed7a8ddc06; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75, `rt` "<absent>" -> {"enabled": true, "skip_min_hits": 20, "skip_innovation": 2.0, "skip_max_run": 4, "explore_innovation": 4.0, "explore_bearing_deg": 10.0, "explore_range_ratio": 1.25, "explore_max_boxes": 20, "settled_gap": 1.0, "same_minimum_m": 0.05, "same_minimum_deg": 10.0, "freeze_size": false, "freeze_min_hits": 20, "freeze_size_tol_m": 0.01, "freeze_window": 3, "freeze_bearing_deg": 20.0, "freeze_max_run": 4, "batched_jacobian": true, "cheap_fits": true, "refine_tol": 0.0001, "refine_max_nfev": 15, "fan_boxes": 3, "lean": true, "explore_innovation_boxes": 1, "fit_workers": 4}

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| F1 | True | The run validates (identity variant equals session_a inputs). The verdict is rule R2 (plan section 5.3) and, for a combination, experiments/combine.py. | identity_validation: True |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | loop | af_static_fp | 12 | 13 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | loop | af_static_fp | 12 | 13 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: not accepted as a flag: significant harm.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `it001_baseline_dev11`, differences per variant. Run time counts (real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.003355 | 7 / 4 / 0 | 0.549 | -0.008664 .. +0.001918 | no |
| af_pos_mean (lower) | -0.005527 | 9 / 2 / 0 | 0.065 | -0.009991 .. -0.001109 | no |
| af_yaw45_share (lower) | -0.01519 | 6 / 5 / 0 | 1.000 | -0.05761 .. +0.02411 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| time_step_p50_ms (lower) | -222.9 | 11 / 0 / 0 | 0.001 | -269.6 .. -180.7 | gain |
| time_step_p95_ms (lower) | +496 | 0 / 11 / 0 | 0.001 | +342.8 .. +668.3 | harm |

Significant gains: none.

Significant harms: 
- time_step_p95_ms: mean +496, median +427.8; better on 0, worse on 11, equal on 0 of 11 (sign test p = 0.001); 95% interval of the mean +342.8 .. +668.3

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | yes |

Gain rests on one object: yaw_over_45deg: row_5; pos_mean: row_5.

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets revised acceptance criteria, no guardrail breach.** Pre-registered verdict: acceptance met but guardrail regression.

Run-time criteria: applied (real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| F1 | True | True | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | af_static_spurious | 5 (5, 1) | identity +0 | -2 | 2 / 0 / 9 | 0.500 | no |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s1 -0.0027 | -0.1212 | 11 / 0 / 0 | 0.001 | no |
| baseline | af_static_spurious | 5 (5, 1) | identity +0 | -2 | 2 / 0 / 9 | 0.500 | no |
| baseline | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s1 -0.0025 | -0.1215 | 11 / 0 / 0 | 0.001 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.003573 | -0.0014 | 7 / 4 / 0 | 0.549 | -0.0089 .. +0.0016 |  | 0.047 |
| off_pos_mean, noise seeds only | 6 | -0.005433 | -0.00055 | 3 / 3 / 0 | 1.000 | -0.01302 .. +0.00045 |  | |
| off_pos_p95 (lower), all variants | 11 | -0.02211 | -0.0145 | 10 / 1 / 0 | 0.012 | -0.04009 .. -0.006754 | gain | 0.237 |
| off_pos_p95, noise seeds only | 6 | -0.0202 | -0.01055 | 5 / 1 / 0 | 0.219 | -0.04982 .. +0.003717 |  | |
| af_pos_mean (lower), all variants | 11 | -0.005691 | -0.0048 | 9 / 2 / 0 | 0.065 | -0.01011 .. -0.001355 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.0077 | -0.0055 | 5 / 1 / 0 | 0.219 | -0.01433 .. -0.002133 |  | |
| af_pos_p95 (lower), all variants | 11 | -0.03728 | -0.0355 | 10 / 1 / 0 | 0.012 | -0.05749 .. -0.01956 | gain | 0.128 |
| af_pos_p95, noise seeds only | 6 | -0.03268 | -0.02275 | 5 / 1 / 0 | 0.219 | -0.06823 .. -0.007733 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.008718 | -0.0124 | 7 / 4 / 0 | 0.549 | -0.05573 .. +0.04316 |  | 0.154 |
| off_yaw_mean, noise seeds only | 6 | -0.0104 | -0.0061 | 3 / 3 / 0 | 1.000 | -0.07207 .. +0.0582 |  | |
| af_yaw45_share (lower), all variants | 11 | -0.01576 | -0.0089 | 6 / 5 / 0 | 1.000 | -0.05802 .. +0.02324 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | -0.02023 | -0.00145 | 3 / 3 / 0 | 1.000 | -0.08703 .. +0.03568 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | -35.55 | -12 | 6 / 5 / 0 | 1.000 | -98.37 .. +20.18 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | -27 | -2 | 3 / 3 / 0 | 1.000 | -116.7 .. +48 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | -24.64 | +0 | 4 / 1 / 6 | 0.375 | -54.36 .. +1.364 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | -10.17 | +0 | 1 / 0 / 5 | 1.000 | -30.5 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | -4.091 | -1 | 6 / 1 / 4 | 0.125 | -8.182 .. -0.5455 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | -2 | -0.5 | 3 / 1 / 2 | 0.625 | -6.333 .. +1 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| time_step_p50_ms (lower), all variants | 11 | -258 | -255.5 | 11 / 0 / 0 | 0.001 | -300.1 .. -223.3 | gain | 95.930 |
| time_step_p50_ms, noise seeds only | 6 | -234.6 | -235.2 | 6 / 0 / 0 | 0.031 | -251.1 .. -217.3 | gain | |
| time_step_p95_ms (lower), all variants | 11 | +474.3 | +477.7 | 0 / 11 / 0 | 0.001 | +348.5 .. +608.9 | harm | 153.8 |
| time_step_p95_ms, noise seeds only | 6 | +559.2 | +488.4 | 0 / 6 / 0 | 0.031 | +474.4 .. +701.4 | harm | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | -2.182 | +0 | 1 / 0 / 10 | 1.000 | -6.545 .. +0 |  | -3.058 (-8.488 .. +1.892) |
| row_2 | 11 | +1.818 | +1 | 0 / 6 / 5 | 0.031 | +0.4545 .. +3.636 | harm | -3.425 (-9.157 .. +1.645) |
| row_5 | 11 | -33.55 | +0 | 4 / 1 / 6 | 0.375 | -75.27 .. -2.636 |  | -0.1833 (-4.9 .. +3.412) |
| row_6 | 11 | +8.182 | -1 | 6 / 3 / 2 | 0.508 | -6.091 .. +25.64 |  | -4.008 (-9.092 .. +0.2522) |
| side_1 | 10 | -14 | +0 | 3 / 1 / 6 | 0.625 | -42.2 .. +0.4 |  | -2.074 (-6.851 .. +2.231) |
| side_3 | 11 | +2.909 | +0 | 3 / 4 / 4 | 1.000 | -11.73 .. +15.27 |  | -3.525 (-8.334 .. +0.7983) |

Pooled over 131 object-variant pairs: mean -2.985, 95% interval -8.237 .. +1.708 (whole variants resampled); better on 17, worse on 15, equal on 99 pairs. Objects better on the mean: back_2, row_5, side_1; worse: row_2, row_6, side_3. **The pooled gain rests on row_5.**

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_1 | 11 | -0.001618 | -0.0001 | 6 / 1 / 4 | 0.125 | -0.005118 .. +0.002191 |  | -0.005602 (-0.009924 .. -0.001292) |
| back_2 | 11 | +0.003727 | +0.0001 | 4 / 6 / 1 | 0.754 | +0.0008636 .. +0.006918 | harm | -0.006092 (-0.01046 .. -0.001827) |
| back_3 | 11 | -0.01107 | -0.0049 | 7 / 4 / 0 | 0.549 | -0.02747 .. +0.005327 |  | -0.004735 (-0.008379 .. -0.0009205) |
| row_1 | 11 | -2.727e-05 | +0 | 2 / 2 / 7 | 1.000 | -0.0001455 .. +7.273e-05 |  | -0.005748 (-0.01002 .. -0.001595) |
| row_2 | 11 | +0.002418 | +0 | 5 / 4 / 2 | 1.000 | -0.0014 .. +0.008655 |  | -0.005972 (-0.01019 .. -0.001823) |
| row_3 | 11 | -0.001427 | -0.0087 | 7 / 4 / 0 | 0.549 | -0.01325 .. +0.01392 |  | -0.005619 (-0.009624 .. -0.001426) |
| row_4 | 11 | -0.006882 | -0.0082 | 8 / 3 / 0 | 0.227 | -0.012 .. -0.0017 |  | -0.005119 (-0.009303 .. -0.001171) |
| row_5 | 11 | -0.02599 | -0.0292 | 6 / 5 / 0 | 1.000 | -0.06036 .. +0.007437 |  | -0.003368 (-0.007147 .. +0.0001496) |
| row_6 | 11 | +0.001273 | +0.0005 | 5 / 6 / 0 | 1.000 | -0.01874 .. +0.02422 |  | -0.005867 (-0.01012 .. -0.002202) |
| side_1 | 10 | -0.0168 | -0.00025 | 5 / 0 / 5 | 0.062 | -0.04823 .. -0.0002 |  | -0.004314 (-0.008519 .. -0.000381) |
| side_2 | 11 | -0.0006273 | -0.0001 | 6 / 4 / 1 | 0.754 | -0.001482 .. +0.0001364 |  | -0.005693 (-0.009936 .. -0.001551) |
| side_3 | 11 | -0.007227 | -0.0046 | 7 / 4 / 0 | 0.549 | -0.01675 .. +0.002073 |  | -0.005088 (-0.009275 .. -0.0006629) |

Pooled over 131 object-variant pairs: mean -0.005267, 95% interval -0.009184 .. -0.001458 (whole variants resampled); better on 68, worse on 43, equal on 20 pairs. Objects better on the mean: back_1, back_3, row_1, row_3, row_4, row_5, side_1, side_2, side_3; worse: back_2, row_2, row_6. **The pooled gain rests on row_5.**

### What still argues against it (R1 does not block on these)

- yaw_over_45deg: the pooled gain over object-variant pairs (-2.985) rests on row_5; without it -0.1833 (95% interval -4.9 .. +3.412). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- yaw_over_45deg: worse on the mean over variants for row_6 (+8.18; worse on 3, better on 6 variants), side_3 (+2.91; worse on 4, better on 3 variants), row_2 (+1.82; worse on 6, better on 0 variants)
- pos_mean: the pooled gain over object-variant pairs (-0.005267) rests on row_5; without it -0.003368 (95% interval -0.007147 .. +0.0001496). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- pos_mean: worse on the mean over variants for back_2 (+0.00373; worse on 6, better on 4 variants), row_2 (+0.00242; worse on 4, better on 5 variants), row_6 (+0.00127; worse on 6, better on 5 variants)

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.112 (-0.001 / -0.001) | 0.306 (-0.024 / -0.024) | 0.200 (-0.039 / -0.039) | 0.089 (-0.003 / -0.003) | 0.068 (-0.049 / -0.049) | 9 (-16 / -16) | 33 (-47 / -47) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 105.8 (-0.570 / +10.610) |
| loop | 0.090 (-0.007 / -0.007) | 0.301 (-0.015 / -0.015) | 0.139 (-0.112 / -0.112) | 0.063 (-0.008 / -0.008) | 0.034 (-0.080 / -0.080) | 10 (-15 / -15) | 33 (-136 / -136) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 186.3 (-66.420 / -49.100) |
| speed_1p5 | 0.129 (-0.011 / -0.011) | 0.373 (-0.060 / -0.060) | 0.277 (-0.007 / -0.004) | 0.111 (-0.009 / -0.009) | 0.128 (+0.003 / +0.003) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 47.340 (-19.970 / -7.280) |
| later_start_a | 0.126 (+0.014 / +0.015) | 0.287 (-0.001 / -0.001) | 0.446 (+0.154 / +0.166) | 0.124 (+0.009 / +0.010) | 0.284 (+0.096 / +0.101) | 5 (-2 / -2) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 49.830 (-19.700 / -17.490) |
| noise_s0 | 0.113 (-0.022 / -0.022) | 0.289 (-0.088 / -0.089) | 0.283 (-0.116 / -0.116) | 0.086 (-0.021 / -0.021) | 0.140 (-0.059 / -0.058) | 17 (+3 / +3) | 74 (-61 / -61) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 69.950 (-7.270 / +4.190) |
| noise_s1 | 0.130 (+0.000 / +0.000) | 0.324 (-0.031 / -0.037) | 0.296 (+0.000 / +0.001) | 0.103 (+0.000 / +0.000) | 0.165 (+0.027 / +0.027) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 74.270 (-0.480 / +3.650) |
| noise_s2 | 0.144 (+0.001 / +0.000) | 0.391 (+0.021 / +0.008) | 0.305 (-0.012 / -0.012) | 0.115 (-0.001 / -0.001) | 0.173 (-0.009 / -0.009) | 8 (-2 / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 62.780 (-10.410 / -7.660) |
| noise_s3 | 0.136 (-0.012 / -0.011) | 0.361 (-0.008 / -0.005) | 0.449 (+0.002 / +0.002) | 0.120 (-0.009 / -0.009) | 0.365 (+0.006 / +0.006) | 9 (-1 / -1) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 53.490 (-20.730 / -12.350) |
| noise_s4 | 0.178 (+0.001 / +0.001) | 0.563 (-0.001 / -0.001) | 0.332 (-0.084 / -0.084) | 0.147 (-0.013 / -0.013) | 0.165 (-0.168 / -0.168) | 2 (-12 / -12) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 56.060 (-15.540 / -9.950) |
| noise_s5 | 0.134 (-0.001 / -0.001) | 0.314 (-0.014 / -0.014) | 0.441 (+0.148 / +0.150) | 0.122 (-0.002 / -0.002) | 0.213 (+0.082 / +0.082) | 14 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 54.410 (-14.750 / -13.440) |
| no_bottom_bias | 0.221 (-0.002 / -0.002) | 0.462 (-0.023 / -0.023) | 0.280 (-0.030 / -0.031) | 0.182 (-0.005 / -0.005) | 0.102 (-0.023 / -0.023) | 9 (= / =) | 52 (-69 / -69) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 78.830 (-26.030 / -31.630) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- speed_1p5: af_yaw45_share 0.124 -> 0.128
- later_start_a: off_pos_mean 0.112 -> 0.126
- later_start_a: off_yaw_mean 0.292 -> 0.446
- later_start_a: af_pos_mean 0.115 -> 0.124
- later_start_a: af_yaw45_share 0.188 -> 0.284
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: af_yaw_flips 14 -> 17
- noise_s1: off_pos_mean 0.129 -> 0.130
- noise_s1: off_yaw_mean 0.296 -> 0.296
- noise_s1: af_pos_mean 0.103 -> 0.103
- noise_s1: af_yaw45_share 0.138 -> 0.165
- noise_s2: off_pos_mean 0.144 -> 0.144
- noise_s2: off_pos_p95 0.371 -> 0.391
- noise_s3: off_yaw_mean 0.447 -> 0.449
- noise_s3: af_yaw45_share 0.359 -> 0.365
- noise_s4: off_pos_mean 0.176 -> 0.178
- noise_s5: off_yaw_mean 0.293 -> 0.441
- noise_s5: af_yaw45_share 0.132 -> 0.213

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_5 | 99 -> 34 | 3 -> 3 | 0.210 -> 0.129 |
| identity | row_6 | 16 -> 15 | 12 -> 2 | 0.173 -> 0.208 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| identity | side_3 | 10 -> 10 | 4 -> 2 | 0.049 -> 0.057 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.050 |
| loop | row_5 | 249 -> 34 | 3 -> 4 | 0.175 -> 0.089 |
| loop | row_6 | 16 -> 15 | 12 -> 2 | 0.114 -> 0.114 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| loop | side_3 | 10 -> 10 | 4 -> 2 | 0.050 -> 0.045 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.058 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.315 -> 0.276 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.270 |
| later_start_a | row_6 | 0 -> 54 | 0 -> 2 | 0.104 -> 0.192 |
| later_start_a | side_3 | 71 -> 80 | 5 -> 3 | 0.069 -> 0.041 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.099 |
| noise_s0 | row_5 | 135 -> 74 | 1 -> 2 | 0.325 -> 0.195 |
| noise_s0 | row_6 | 43 -> 29 | 2 -> 4 | 0.098 -> 0.107 |
| noise_s0 | side_3 | 16 -> 9 | 5 -> 5 | 0.064 -> 0.040 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.245 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.336 -> 0.296 |
| noise_s1 | side_3 | 31 -> 67 | 4 -> 4 | 0.061 -> 0.061 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.219 |
| noise_s2 | side_3 | 77 -> 72 | 2 -> 2 | 0.083 -> 0.053 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.172 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.194 |
| noise_s3 | side_3 | 51 -> 77 | 4 -> 3 | 0.091 -> 0.068 |
| noise_s4 | back_2 | 84 -> 60 | 2 -> 1 | 0.083 -> 0.095 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.328 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.362 -> 0.368 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.069 -> 0.100 |
| noise_s5 | row_6 | 5 -> 77 | 4 -> 1 | 0.136 -> 0.120 |
| noise_s5 | side_3 | 16 -> 45 | 4 -> 7 | 0.120 -> 0.125 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.368 -> 0.410 |
| no_bottom_bias | row_5 | 121 -> 75 | 1 -> 3 | 0.172 -> 0.116 |
| no_bottom_bias | row_6 | 44 -> 58 | 6 -> 4 | 0.383 -> 0.324 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_5 | 99 -> 34 | 3 -> 3 | 0.210 -> 0.129 |
| identity | row_6 | 16 -> 15 | 12 -> 2 | 0.173 -> 0.208 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| identity | side_3 | 10 -> 10 | 4 -> 2 | 0.049 -> 0.057 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.050 |
| loop | row_5 | 249 -> 34 | 3 -> 4 | 0.175 -> 0.089 |
| loop | row_6 | 16 -> 15 | 12 -> 2 | 0.114 -> 0.114 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| loop | side_3 | 10 -> 10 | 4 -> 2 | 0.050 -> 0.045 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.058 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.314 -> 0.276 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.270 |
| later_start_a | row_6 | 0 -> 54 | 0 -> 2 | 0.100 -> 0.192 |
| later_start_a | side_3 | 71 -> 80 | 5 -> 3 | 0.069 -> 0.041 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.099 |
| noise_s0 | row_5 | 135 -> 74 | 1 -> 2 | 0.324 -> 0.195 |
| noise_s0 | row_6 | 43 -> 29 | 2 -> 4 | 0.098 -> 0.107 |
| noise_s0 | side_3 | 14 -> 9 | 5 -> 5 | 0.064 -> 0.040 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.245 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.337 -> 0.296 |
| noise_s1 | side_3 | 31 -> 67 | 4 -> 4 | 0.062 -> 0.061 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.219 |
| noise_s2 | side_3 | 77 -> 72 | 2 -> 2 | 0.081 -> 0.053 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.172 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.194 |
| noise_s3 | side_3 | 51 -> 77 | 4 -> 3 | 0.090 -> 0.068 |
| noise_s4 | back_2 | 84 -> 60 | 2 -> 1 | 0.083 -> 0.095 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.293 -> 0.328 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.363 -> 0.368 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.069 -> 0.100 |
| noise_s5 | row_6 | 5 -> 77 | 4 -> 1 | 0.136 -> 0.120 |
| noise_s5 | side_3 | 16 -> 45 | 4 -> 7 | 0.119 -> 0.125 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.410 |
| no_bottom_bias | row_5 | 121 -> 75 | 1 -> 3 | 0.171 -> 0.116 |
| no_bottom_bias | row_6 | 44 -> 58 | 6 -> 4 | 0.383 -> 0.324 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-3.3 s (33), row_6 5.6-7.0 s (15), row_5 10.6-12.9 s (24), side_3 11.8-12.7 s (10), row_5 14.1-15.0 s (10). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-3.3 s (33), row_6 5.6-7.0 s (15), row_5 10.6-12.9 s (24), side_3 11.8-12.7 s (10), row_5 14.1-15.0 s (10). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.7 s (6), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-8.1 s (60), row_6 2.9-8.2 s (54). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.6 s (5), row_5 3.1-10.4 s (74), row_6 3.5-4.4 s (10), row_6 5.5-7.3 s (19), side_3 7.9-7.9 s (1), back_2 8.7-15.0 s (64), side_3 13.1-13.6 s (6). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 4.6-5.8 s (13), side_3 8.1-13.4 s (54). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 6.8-13.9 s (72). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 5.3-8.0 s (28), side_3 5.4-6.0 s (7), back_2 6.8-15.0 s (83), side_3 8.1-15.0 s (70), row_6 9.1-10.5 s (15). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), row_2 5.0-6.0 s (11), back_2 9.1-15.0 s (60). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), side_3 2.8-3.8 s (11), side_3 4.1-4.2 s (2), row_2 4.8-5.9 s (12), row_6 7.4-15.0 s (77), side_3 7.6-7.6 s (1), side_3 12.0-15.0 s (31). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.5 s (5), row_6 3.4-3.9 s (6), row_5 3.5-8.5 s (51), row_6 7.7-12.8 s (52), row_5 12.7-15.0 s (24). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: yes; run-time criteria apply.

4 jobs on 4 CPUs; load average start [7.38, 6.33, 4.2], end [2.2, 3.89, 3.91].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 105.8 | 106.9 | 484.9 | 2080.3 | 3187.2 | 95.240 |
| loop | 186.3 | 183.4 | 378.6 | 1838.6 | 3192.5 | 235.4 |
| speed_1p5 | 47.340 | 45.110 | 339.6 | 1280.5 | 3366.2 | 54.620 |
| later_start_a | 49.830 | 52.140 | 363.7 | 1350.3 | 1936.6 | 67.320 |
| noise_s0 | 69.950 | 70.980 | 294.9 | 1478.6 | 3081.1 | 65.760 |
| noise_s1 | 74.270 | 73.330 | 209.7 | 1782.8 | 2931.8 | 70.620 |
| noise_s2 | 62.780 | 63.180 | 237.4 | 1354.1 | 1894.5 | 70.440 |
| noise_s3 | 53.490 | 53.470 | 189.8 | 1304.4 | 2636.3 | 65.840 |
| noise_s4 | 56.060 | 55.580 | 206.4 | 1442.9 | 3074.4 | 66.010 |
| noise_s5 | 54.410 | 56.080 | 191.4 | 1319.0 | 2301.0 | 67.850 |
| no_bottom_bias | 78.830 | 76.850 | 334.5 | 1429.8 | 2963.8 | 110.5 |

