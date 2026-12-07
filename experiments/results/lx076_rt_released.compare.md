# lx076_rt_released vs parent lx001_baseline_x86 and baseline lx001_baseline_x86

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): accepted as a flag; not a candidate for promotion to default.**

- Hypothesis: The released real-time settings on this machine.
- Expected effect: As it076.
- Code: 4db01d4127ff; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `rt` "<absent>" -> {"enabled": true, "skip_min_hits": 20, "skip_innovation": 2.0, "skip_max_run": 4, "explore_innovation": 4.0, "explore_bearing_deg": 10.0, "explore_range_ratio": 1.25, "explore_max_boxes": 20, "settled_gap": 1.0, "same_minimum_m": 0.05, "same_minimum_deg": 10.0, "freeze_size": false, "freeze_min_hits": 20, "freeze_size_tol_m": 0.01, "freeze_window": 3, "freeze_bearing_deg": 20.0, "freeze_max_run": 4, "batched_jacobian": true, "cheap_fits": true, "refine_tol": 0.0001, "refine_max_nfev": 15, "fan_boxes": 3, "lean": true, "explore_innovation_boxes": 1, "fit_workers": 4}

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| F1 | True | The run validates (identity variant equals session_a inputs). The verdict is rule R2 (plan section 5.3) and, for a combination, experiments/combine.py. | identity_validation: True |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

None.

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: accepted as a flag.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `lx001_baseline_x86`, differences per variant. Run time counts (real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.0004 | 6 / 5 / 0 | 1.000 | -0.002373 .. +0.001537 | no |
| af_pos_mean (lower) | -0.001764 | 7 / 4 / 0 | 0.549 | -0.004182 .. +0.0003455 | no |
| af_yaw45_share (lower) | -0.009864 | 3 / 5 / 3 | 0.727 | -0.03695 .. +0.006227 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| time_step_p50_ms (lower) | -442.8 | 11 / 0 / 0 | 0.001 | -502.6 .. -390.6 | gain |
| time_step_p95_ms (lower) | -715.3 | 11 / 0 / 0 | 0.001 | -814.5 .. -627 | gain |

Significant gains: time_step_p50_ms, time_step_p95_ms.

Step time counts as a gain by the amendment of 2026-12-06, made after the first real-time runs had been read: for runs before it this is a post hoc reading.

Significant harms: none.

| promotion checklist | met |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | yes |

Gain rests on one object: yaw_over_45deg: side_1; pos_mean: side_1.

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets revised acceptance criteria, no guardrail breach.** Pre-registered verdict: meets acceptance criteria, no guardrail regression.

Run-time criteria: applied (real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| F1 | True | True | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | no_bottom_bias +0.002 | -0.0611 | 10 / 1 / 0 | 0.012 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.0004 | -0.0003 | 6 / 5 / 0 | 1.000 | -0.002373 .. +0.001537 |  | 0.047 |
| off_pos_mean, noise seeds only | 6 | -0.0009 | -0.0012 | 4 / 2 / 0 | 0.688 | -0.003867 .. +0.002117 |  | |
| off_pos_p95 (lower), all variants | 11 | +0.001182 | +0.0011 | 3 / 7 / 1 | 0.344 | -0.001082 .. +0.003645 |  | 0.237 |
| off_pos_p95, noise seeds only | 6 | +0.0014 | +0.00055 | 2 / 3 / 1 | 1.000 | -0.001983 .. +0.005433 |  | |
| af_pos_mean (lower), all variants | 11 | -0.001764 | -0.0012 | 7 / 4 / 0 | 0.549 | -0.004182 .. +0.0003455 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.003 | -0.00255 | 5 / 1 / 0 | 0.219 | -0.006917 .. +0.0006 |  | |
| af_pos_p95 (lower), all variants | 11 | -0.001609 | -0.0005 | 6 / 4 / 1 | 0.754 | -0.005755 .. +0.003155 |  | 0.128 |
| af_pos_p95, noise seeds only | 6 | -0.0003833 | -0.0002 | 3 / 3 / 0 | 1.000 | -0.007335 .. +0.007633 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.001473 | -0.0047 | 6 / 5 / 0 | 1.000 | -0.01043 .. +0.008573 |  | 0.154 |
| off_yaw_mean, noise seeds only | 6 | -0.005317 | -0.00365 | 3 / 3 / 0 | 1.000 | -0.01387 .. +0.001983 |  | |
| af_yaw45_share (lower), all variants | 11 | -0.009864 | +0 | 3 / 5 / 3 | 0.727 | -0.03695 .. +0.006227 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | -0.02073 | +0.00075 | 1 / 3 / 2 | 0.625 | -0.06752 .. +0.004067 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | -14.73 | +0 | 3 / 5 / 3 | 0.727 | -50 .. +5.364 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | -27.67 | +1 | 1 / 3 / 2 | 0.625 | -90.17 .. +5.5 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | +3.455 | +0 | 1 / 1 / 9 | 1.000 | -1.091 .. +11.45 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | -2.727 | +0 | 5 / 1 / 5 | 0.219 | -5.636 .. -0.3636 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | -0.6667 | +0 | 2 / 1 / 3 | 1.000 | -2.333 .. +0.6667 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| time_step_p50_ms (lower), all variants | 11 | -442.8 | -401.5 | 11 / 0 / 0 | 0.001 | -502.6 .. -390.6 | gain | 95.930 |
| time_step_p50_ms, noise seeds only | 6 | -369.1 | -375.6 | 6 / 0 / 0 | 0.031 | -387.5 .. -347.3 | gain | |
| time_step_p95_ms (lower), all variants | 11 | -715.3 | -679.1 | 11 / 0 / 0 | 0.001 | -814.5 .. -627 | gain | 153.8 |
| time_step_p95_ms, noise seeds only | 6 | -591.7 | -568.4 | 6 / 0 / 0 | 0.031 | -637.5 .. -550.8 | gain | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | -3.091 | +0 | 2 / 0 / 9 | 0.500 | -7.455 .. +0 |  | -1.067 (-3.926 .. +0.6525) |
| row_2 | 11 | +1.818 | +1 | 0 / 6 / 5 | 0.031 | +0.4545 .. +3.636 | harm | -1.517 (-4.785 .. +0.3814) |
| row_5 | 11 | +0.9091 | +0 | 2 / 1 / 8 | 1.000 | -1.455 .. +4.545 |  | -1.433 (-4.572 .. +0.2645) |
| row_6 | 11 | +0.1818 | +0 | 3 / 4 / 4 | 1.000 | -1.727 .. +2.091 |  | -1.367 (-4.669 .. +0.5085) |
| side_1 | 10 | -14 | +0 | 3 / 1 / 6 | 0.625 | -42.2 .. +0.4 |  | -0.1818 (-1.066 .. +0.4793) |
| side_3 | 11 | -1.818 | +0 | 3 / 2 / 6 | 1.000 | -8.545 .. +3.091 |  | -1.183 (-3.86 .. +0.4034) |

Pooled over 131 object-variant pairs: mean -1.237, 95% interval -4.182 .. +0.4574 (whole variants resampled); better on 13, worse on 14, equal on 104 pairs. Objects better on the mean: back_2, side_1, side_3; worse: row_2, row_5, row_6. **The pooled gain rests on side_1.**

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_1 | 11 | -0.001618 | -0.0001 | 6 / 1 / 4 | 0.125 | -0.005118 .. +0.002191 |  | -0.001633 (-0.004023 .. +0.0005059) |
| back_2 | 11 | +0.001118 | +0 | 3 / 5 / 3 | 0.727 | -0.0003182 .. +0.003609 |  | -0.001883 (-0.004417 .. +0.0002975) |
| back_3 | 11 | -0.01446 | -0.0023 | 9 / 2 / 0 | 0.065 | -0.02773 .. -0.003009 |  | -0.000455 (-0.002867 .. +0.001217) |
| row_1 | 11 | -2.727e-05 | +0 | 2 / 2 / 7 | 1.000 | -0.0001455 .. +7.273e-05 |  | -0.001778 (-0.004129 .. +0.0002967) |
| row_2 | 11 | +0.002418 | +0 | 5 / 4 / 2 | 1.000 | -0.0014 .. +0.008655 |  | -0.002003 (-0.004231 .. -0.0002116) |
| row_3 | 11 | +0.001773 | +0.0009 | 3 / 8 / 0 | 0.227 | -0.0004911 .. +0.004655 |  | -0.001943 (-0.004272 .. +5.38e-05) |
| row_4 | 11 | +0.0004182 | +0.0006 | 2 / 8 / 1 | 0.109 | +3.636e-05 .. +0.0007727 | harm | -0.001819 (-0.004173 .. +0.0002538) |
| row_5 | 11 | +0.002936 | -0.0001 | 6 / 5 / 0 | 1.000 | +8.182e-05 .. +0.006727 | harm | -0.00205 (-0.004481 .. +9.58e-05) |
| row_6 | 11 | +0.002855 | +0.001 | 5 / 6 / 0 | 1.000 | -0.002337 .. +0.008109 |  | -0.002043 (-0.004458 .. +5.669e-05) |
| side_1 | 10 | -0.0168 | -0.00025 | 5 / 0 / 5 | 0.062 | -0.04823 .. -0.0002 |  | -0.0003777 (-0.001832 .. +0.001107) |
| side_2 | 11 | -0.0006273 | -0.0001 | 6 / 4 / 1 | 0.754 | -0.001482 .. +0.0001364 |  | -0.001723 (-0.004103 .. +0.0003819) |
| side_3 | 11 | +0.001064 | +0 | 4 / 4 / 3 | 1.000 | -0.0004818 .. +0.003082 |  | -0.001878 (-0.004363 .. +0.0002891) |

Pooled over 131 object-variant pairs: mean -0.001631, 95% interval -0.003786 .. +0.0002695 (whole variants resampled); better on 56, worse on 49, equal on 26 pairs. Objects better on the mean: back_1, back_3, row_1, side_1, side_2; worse: back_2, row_2, row_3, row_4, row_5, row_6, side_3. **The pooled gain rests on side_1.**

### What still argues against it (R1 does not block on these)

- yaw_over_45deg: the pooled gain over object-variant pairs (-1.237) rests on side_1; without it -0.1818 (95% interval -1.066 .. +0.4793). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- yaw_over_45deg: worse on the mean over variants for row_2 (+1.82; worse on 6, better on 0 variants), row_5 (+0.909; worse on 1, better on 2 variants), row_6 (+0.182; worse on 4, better on 3 variants)
- pos_mean: the pooled gain over object-variant pairs (-0.001631) rests on side_1; without it -0.0003777 (95% interval -0.001832 .. +0.001107). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- pos_mean: worse on the mean over variants for row_5 (+0.00294; worse on 5, better on 6 variants), row_6 (+0.00285; worse on 6, better on 5 variants), row_2 (+0.00242; worse on 4, better on 5 variants), row_3 (+0.00177; worse on 8, better on 3 variants), back_2 (+0.00112; worse on 5, better on 3 variants), side_3 (+0.00106; worse on 4, better on 4 variants), row_4 (+0.000418; worse on 8, better on 2 variants)

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (+0.000 / +0.000) | 0.326 (-0.004 / -0.004) | 0.231 (-0.008 / -0.008) | 0.091 (-0.001 / -0.001) | 0.110 (-0.007 / -0.007) | 13 (-12 / -12) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 28.630 (-77.790 / -77.790) |
| loop | 0.099 (+0.002 / +0.002) | 0.318 (+0.002 / +0.002) | 0.228 (-0.023 / -0.023) | 0.072 (+0.001 / +0.001) | 0.111 (-0.003 / -0.003) | 13 (-12 / -12) | 165 (-4 / -4) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 59.340 (-193.420 / -193.420) |
| speed_1p5 | 0.136 (-0.004 / -0.004) | 0.434 (+0.000 / +0.000) | 0.280 (-0.005 / -0.005) | 0.117 (-0.003 / -0.003) | 0.128 (+0.003 / +0.003) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 18.000 (-49.310 / -49.310) |
| later_start_a | 0.116 (+0.004 / +0.004) | 0.289 (+0.001 / +0.001) | 0.328 (+0.036 / +0.036) | 0.117 (+0.002 / +0.002) | 0.210 (+0.023 / +0.023) | 5 (-2 / -2) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 16.860 (-52.670 / -52.670) |
| noise_s0 | 0.130 (-0.004 / -0.004) | 0.381 (+0.004 / +0.004) | 0.390 (-0.008 / -0.008) | 0.102 (-0.004 / -0.004) | 0.205 (+0.005 / +0.005) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 20.950 (-56.270 / -56.270) |
| noise_s1 | 0.128 (-0.002 / -0.002) | 0.353 (-0.002 / -0.002) | 0.297 (+0.001 / +0.001) | 0.102 (-0.001 / -0.001) | 0.138 (= / =) | 7 (+2 / +2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 20.110 (-54.640 / -54.640) |
| noise_s2 | 0.143 (-0.001 / -0.001) | 0.372 (+0.001 / +0.001) | 0.322 (+0.004 / +0.004) | 0.115 (-0.001 / -0.001) | 0.183 (+0.002 / +0.002) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 17.960 (-55.230 / -55.230) |
| noise_s3 | 0.142 (-0.006 / -0.006) | 0.378 (+0.010 / +0.010) | 0.435 (-0.011 / -0.011) | 0.125 (-0.004 / -0.004) | 0.359 (= / =) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 19.380 (-54.840 / -54.840) |
| noise_s4 | 0.179 (+0.002 / +0.002) | 0.564 (= / =) | 0.393 (-0.023 / -0.023) | 0.149 (-0.012 / -0.012) | 0.196 (-0.137 / -0.137) | 10 (-4 / -4) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 19.600 (-52.000 / -52.000) |
| noise_s5 | 0.141 (+0.005 / +0.005) | 0.322 (-0.005 / -0.005) | 0.298 (+0.005 / +0.005) | 0.128 (+0.004 / +0.004) | 0.138 (+0.006 / +0.006) | 12 (-2 / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 18.460 (-50.700 / -50.700) |
| no_bottom_bias | 0.223 (-0.000 / -0.000) | 0.490 (+0.005 / +0.005) | 0.325 (+0.015 / +0.015) | 0.187 (+0.000 / +0.000) | 0.125 (= / =) | 9 (= / =) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 21.540 (-83.320 / -83.320) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 8.060

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.113
- loop: off_pos_mean 0.097 -> 0.099
- loop: off_pos_p95 0.316 -> 0.318
- loop: af_pos_mean 0.071 -> 0.072
- speed_1p5: off_pos_p95 0.434 -> 0.434
- speed_1p5: af_yaw45_share 0.124 -> 0.128
- later_start_a: off_pos_mean 0.112 -> 0.116
- later_start_a: off_pos_p95 0.288 -> 0.289
- later_start_a: off_yaw_mean 0.292 -> 0.328
- later_start_a: af_pos_mean 0.115 -> 0.117
- later_start_a: af_yaw45_share 0.188 -> 0.210
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: off_pos_p95 0.377 -> 0.381
- noise_s0: af_yaw45_share 0.199 -> 0.205
- noise_s1: off_yaw_mean 0.296 -> 0.297
- noise_s1: af_yaw_flips 5 -> 7
- noise_s2: off_pos_p95 0.371 -> 0.372
- noise_s2: off_yaw_mean 0.317 -> 0.322
- noise_s2: af_yaw45_share 0.182 -> 0.183
- noise_s3: off_pos_p95 0.368 -> 0.378
- noise_s4: off_pos_mean 0.176 -> 0.179
- noise_s5: off_pos_mean 0.136 -> 0.141
- noise_s5: off_yaw_mean 0.293 -> 0.298
- noise_s5: af_pos_mean 0.124 -> 0.128
- noise_s5: af_yaw45_share 0.132 -> 0.138
- no_bottom_bias: off_pos_p95 0.485 -> 0.490
- no_bottom_bias: off_yaw_mean 0.310 -> 0.325
- no_bottom_bias: af_pos_mean 0.187 -> 0.187

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_6 | 16 -> 11 | 12 -> 4 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.050 |
| loop | row_6 | 16 -> 11 | 12 -> 4 | 0.114 -> 0.135 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.217 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.101 |
| noise_s0 | side_3 | 16 -> 28 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.102 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s4 | back_2 | 84 -> 60 | 2 -> 1 | 0.083 -> 0.096 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_6 | 9 -> 16 | 6 -> 4 | 0.362 -> 0.366 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.072 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.069 -> 0.100 |
| noise_s5 | row_6 | 5 -> 5 | 4 -> 2 | 0.136 -> 0.137 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_6 | 16 -> 11 | 12 -> 4 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.050 |
| loop | row_6 | 16 -> 11 | 12 -> 4 | 0.114 -> 0.135 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.217 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.101 |
| noise_s0 | side_3 | 16 -> 28 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.102 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s4 | back_2 | 84 -> 60 | 2 -> 1 | 0.083 -> 0.096 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_6 | 9 -> 16 | 6 -> 4 | 0.362 -> 0.366 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.072 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.069 -> 0.100 |
| noise_s5 | row_6 | 5 -> 5 | 4 -> 2 | 0.136 -> 0.137 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-15.0 s (15). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-30.0 s (165). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.7 s (6), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), side_3 8.6-8.9 s (4). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.6 s (5), row_5 1.6-15.0 s (135), row_6 4.1-8.6 s (46), side_3 5.3-6.5 s (13), side_3 6.7-7.9 s (13), back_2 9.7-15.0 s (54). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), side_3 12.7-14.2 s (16). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.5 s (9). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), row_2 5.0-6.0 s (11), row_6 5.6-7.0 s (15), row_6 7.3-7.3 s (1), back_2 9.1-15.0 s (60), side_3 11.5-11.8 s (4), side_3 12.9-14.9 s (21). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.9 s (12), row_6 5.3-5.7 s (5), side_3 7.6-7.6 s (1), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.5 s (5), row_5 3.0-15.0 s (121), row_6 4.0-4.1 s (2), row_6 4.5-8.0 s (36), row_6 8.2-8.6 s (5). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: yes; run-time criteria apply.

4 jobs on 4 CPUs; load average start [3.03, 3.56, 2.77], end [7.11, 5.16, 3.49].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 28.630 | 28.760 | 154.8 | 399.7 | 907.4 | 106.4 |
| loop | 59.340 | 58.100 | 153.1 | 435.4 | 855.8 | 252.8 |
| speed_1p5 | 18.000 | 17.340 | 137.4 | 345.1 | 561.3 | 67.310 |
| later_start_a | 16.860 | 17.520 | 125.8 | 341.6 | 881.0 | 69.530 |
| noise_s0 | 20.950 | 21.280 | 100.6 | 315.9 | 482.7 | 77.220 |
| noise_s1 | 20.110 | 19.470 | 85.310 | 321.7 | 553.4 | 74.750 |
| noise_s2 | 17.960 | 18.190 | 69.590 | 280.9 | 484.7 | 73.190 |
| noise_s3 | 19.380 | 18.600 | 89.890 | 289.9 | 367.3 | 74.220 |
| noise_s4 | 19.600 | 18.790 | 90.460 | 255.8 | 421.0 | 71.600 |
| noise_s5 | 18.460 | 20.170 | 86.520 | 311.9 | 521.1 | 69.160 |
| no_bottom_bias | 21.540 | 21.270 | 104.3 | 278.3 | 710.5 | 104.9 |

