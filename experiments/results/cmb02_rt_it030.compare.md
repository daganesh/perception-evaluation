# cmb02_rt_it030 vs parent lx001_baseline_x86 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): accepted as a flag; not a candidate for promotion to default.**

- Hypothesis: Real-time mode changes only static fits and it030 only person reporting, so the effects add.
- Expected effect: Extra-person images 0; static metrics as lx076; interaction zero.
- Code: 4b708d9c21b4; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.reporting.name` "baseline" -> "person_min_boxes", `algorithms.reporting.params.min_boxes` "<absent>" -> 3, `algorithms.reporting.params.window_s` "<absent>" -> 0.5, `rt` "<absent>" -> {"enabled": true, "skip_min_hits": 20, "skip_innovation": 2.0, "skip_max_run": 4, "explore_innovation": 4.0, "explore_bearing_deg": 10.0, "explore_range_ratio": 1.25, "explore_max_boxes": 20, "settled_gap": 1.0, "same_minimum_m": 0.05, "same_minimum_deg": 10.0, "freeze_size": false, "freeze_min_hits": 20, "freeze_size_tol_m": 0.01, "freeze_window": 3, "freeze_bearing_deg": 20.0, "freeze_max_run": 4, "batched_jacobian": true, "cheap_fits": true, "refine_tol": 0.0001, "refine_max_nfev": 15, "fan_boxes": 3, "lean": true, "explore_innovation_boxes": 1, "fit_workers": 4}

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| F1 | True | The run validates (identity variant equals session_a inputs). The verdict is rule R2 (plan section 5.3) and, for a combination, experiments/combine.py. | identity_validation: True |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_person_images_missing | 0 | 2 | yes |
| parent | loop | af_person_images_missing | 0 | 2 | yes |
| parent | speed_1p5 | af_person_images_missing | 0 | 2 | yes |
| parent | later_start_a | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s0 | af_person_images_missing | 0 | 3 | yes |
| parent | noise_s1 | af_person_images_missing | 1 | 3 | yes |
| parent | noise_s2 | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s3 | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s4 | af_person_images_missing | 2 | 4 | yes |
| parent | noise_s5 | af_person_images_missing | 1 | 2 | yes |
| parent | no_bottom_bias | af_person_images_missing | 0 | 2 | yes |
| baseline | identity | af_person_images_missing | 0 | 2 | yes |
| baseline | loop | af_person_images_missing | 0 | 2 | yes |
| baseline | speed_1p5 | af_person_images_missing | 0 | 2 | yes |
| baseline | later_start_a | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s0 | af_person_images_missing | 0 | 3 | yes |
| baseline | noise_s1 | af_person_images_missing | 1 | 3 | yes |
| baseline | noise_s2 | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s3 | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s4 | af_person_images_missing | 2 | 4 | yes |
| baseline | noise_s5 | af_person_images_missing | 1 | 2 | yes |
| baseline | no_bottom_bias | af_person_images_missing | 0 | 2 | yes |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: accepted as a flag.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `it001_baseline_dev11`, differences per variant. Run time counts (real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.0001818 | 5 / 6 / 0 | 1.000 | -0.002127 .. +0.001764 | no |
| af_pos_mean (lower) | -0.0016 | 7 / 4 / 0 | 0.549 | -0.004046 .. +0.0005364 | no |
| af_yaw45_share (lower) | -0.009291 | 3 / 5 / 3 | 0.727 | -0.03683 .. +0.007509 | no |
| af_person_images_extra (lower) | -5.455 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain |
| time_step_p50_ms (lower) | -406.9 | 11 / 0 / 0 | 0.001 | -471.2 .. -351.9 | gain |
| time_step_p95_ms (lower) | -682.9 | 11 / 0 / 0 | 0.001 | -822.4 .. -571 | gain |

Significant gains: af_person_images_extra.

Significant harms: none.

Guardrail breaches passed by an exception in the definition (level 1 only; they block promotion): af_person_images_missing.

| promotion checklist | met |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | yes |
| no guardrail breach passed by an exception | **no** |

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
| parent | off_spurious | 1 (1, 1) | noise_s0 +0 | -11 | 7 / 0 / 4 | 0.016 | no |
| parent | af_person_images_missing | 5 (5, 2) | noise_s0 +3 | +22 | 0 / 11 / 0 | 0.001 | **systematic** (excepted) |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | no_bottom_bias +0.002 | -0.0611 | 10 / 1 / 0 | 0.012 | no |
| baseline | off_spurious | 1 (1, 1) | noise_s0 +0 | -11 | 7 / 0 / 4 | 0.016 | no |
| baseline | af_person_images_missing | 5 (5, 2) | noise_s0 +3 | +22 | 0 / 11 / 0 | 0.001 | **systematic** (excepted) |
| baseline | off_mem_pos_mean | 0.095 (0.010, 0.095) | no_bottom_bias +0.0019 | -0.0614 | 9 / 1 / 1 | 0.021 | no |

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
| af_person_images_extra (lower), all variants | 11 | -5.455 | -7 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain | 7 |
| af_person_images_extra, noise seeds only | 6 | -2.333 | +0 | 2 / 0 / 4 | 0.500 | -4.667 .. +0 |  | |
| time_step_p50_ms (lower), all variants | 11 | -442 | -398.8 | 11 / 0 / 0 | 0.001 | -503.3 .. -387.9 | gain | 95.930 |
| time_step_p50_ms, noise seeds only | 6 | -363.5 | -366.1 | 6 / 0 / 0 | 0.031 | -381.9 .. -342.1 | gain | |
| time_step_p95_ms (lower), all variants | 11 | -704.6 | -687.4 | 11 / 0 / 0 | 0.001 | -812.1 .. -609.6 | gain | 153.8 |
| time_step_p95_ms, noise seeds only | 6 | -569.8 | -547.9 | 6 / 0 / 0 | 0.031 | -620.6 .. -536 | gain | |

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
| identity | 0.113 (+0.000 / +0.000) | 0.326 (-0.004 / -0.004) | 0.231 (-0.008 / -0.008) | 0.091 (-0.001 / -0.001) | 0.110 (-0.007 / -0.007) | 13 (-12 / -12) | 80 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 29.050 (-77.370 / -66.190) |
| loop | 0.099 (+0.002 / +0.002) | 0.318 (+0.002 / +0.002) | 0.228 (-0.023 / -0.024) | 0.072 (+0.001 / +0.001) | 0.111 (-0.003 / -0.003) | 13 (-12 / -12) | 165 (-4 / -4) | 0 (-17 / -17) | 2 (-4 / -4) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 56.640 (-196.120 / -178.800) |
| speed_1p5 | 0.136 (-0.004 / -0.004) | 0.434 (+0.000 / +0.000) | 0.280 (-0.005 / -0.001) | 0.117 (-0.003 / -0.003) | 0.128 (+0.003 / +0.003) | 9 (= / =) | 99 (= / =) | 0 (-8 / -8) | 0 (-2 / -2) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 15.690 (-51.620 / -38.930) |
| later_start_a | 0.116 (+0.004 / +0.005) | 0.289 (+0.001 / +0.001) | 0.328 (+0.036 / +0.048) | 0.117 (+0.002 / +0.003) | 0.210 (+0.023 / +0.027) | 5 (-2 / -2) | 105 (+42 / +42) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 15.970 (-53.560 / -51.350) |
| noise_s0 | 0.130 (-0.004 / -0.004) | 0.381 (+0.004 / +0.003) | 0.390 (-0.008 / -0.008) | 0.102 (-0.004 / -0.004) | 0.205 (+0.005 / +0.007) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 22.010 (-55.210 / -43.750) |
| noise_s1 | 0.128 (-0.002 / -0.002) | 0.353 (-0.002 / -0.008) | 0.297 (+0.001 / +0.002) | 0.102 (-0.001 / -0.001) | 0.138 (= / =) | 7 (+2 / +2) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 21.940 (-52.810 / -48.680) |
| noise_s2 | 0.143 (-0.001 / -0.001) | 0.372 (+0.001 / -0.012) | 0.322 (+0.004 / +0.005) | 0.115 (-0.001 / -0.001) | 0.183 (+0.002 / +0.002) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 19.130 (-54.060 / -51.310) |
| noise_s3 | 0.142 (-0.006 / -0.006) | 0.378 (+0.010 / +0.013) | 0.435 (-0.011 / -0.012) | 0.125 (-0.004 / -0.004) | 0.359 (= / =) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 20.010 (-54.210 / -45.830) |
| noise_s4 | 0.179 (+0.002 / +0.002) | 0.564 (= / =) | 0.393 (-0.023 / -0.023) | 0.149 (-0.012 / -0.012) | 0.196 (-0.137 / -0.137) | 10 (-4 / -4) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 19.920 (-51.680 / -46.090) |
| noise_s5 | 0.141 (+0.005 / +0.005) | 0.322 (-0.005 / -0.005) | 0.298 (+0.005 / +0.007) | 0.128 (+0.004 / +0.004) | 0.138 (+0.006 / +0.006) | 12 (-2 / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 20.790 (-48.370 / -47.060) |
| no_bottom_bias | 0.223 (-0.000 / +0.000) | 0.490 (+0.005 / +0.005) | 0.325 (+0.015 / +0.013) | 0.187 (+0.000 / +0.000) | 0.125 (= / =) | 9 (= / =) | 121 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 23.250 (-81.610 / -87.210) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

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
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.062 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.217 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.101 |
| noise_s0 | side_3 | 14 -> 28 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.117 -> 0.102 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s4 | back_2 | 84 -> 60 | 2 -> 1 | 0.083 -> 0.096 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_6 | 9 -> 16 | 6 -> 4 | 0.363 -> 0.366 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.072 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.069 -> 0.100 |
| noise_s5 | row_6 | 5 -> 5 | 4 -> 2 | 0.136 -> 0.137 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-15.0 s (15). Extra person: none.
- **loop**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-30.0 s (165). Extra person: none.
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.7 s (6), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: none.
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), side_3 8.6-8.9 s (4). Extra person: none.
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.6 s (5), row_5 1.6-15.0 s (135), row_6 4.1-8.6 s (46), side_3 5.3-6.5 s (13), side_3 6.7-7.9 s (13), back_2 9.7-15.0 s (54). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), side_3 12.7-14.2 s (16). Extra person: none.
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.5 s (9). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), row_2 5.0-6.0 s (11), row_6 5.6-7.0 s (15), row_6 7.3-7.3 s (1), back_2 9.1-15.0 s (60), side_3 11.5-11.8 s (4), side_3 12.9-14.9 s (21). Extra person: none.
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.9 s (12), row_6 5.3-5.7 s (5), side_3 7.6-7.6 s (1), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.5 s (5), row_5 3.0-15.0 s (121), row_6 4.0-4.1 s (2), row_6 4.5-8.0 s (36), row_6 8.2-8.6 s (5). Extra person: none.

## Run time (recorded, not optimised; shared machine)

Real-time run: yes; run-time criteria apply.

4 jobs on 4 CPUs; load average start [7.11, 5.16, 3.49], end [7.38, 6.33, 4.2].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 29.050 | 29.290 | 162.6 | 447.1 | 857.2 | 95.240 |
| loop | 56.640 | 56.670 | 150.5 | 418.7 | 792.4 | 235.4 |
| speed_1p5 | 15.690 | 15.930 | 122.0 | 334.7 | 561.4 | 54.620 |
| later_start_a | 15.970 | 15.910 | 102.0 | 287.6 | 762.9 | 67.320 |
| noise_s0 | 22.010 | 21.630 | 103.3 | 307.6 | 672.7 | 65.760 |
| noise_s1 | 21.940 | 21.730 | 95.810 | 341.6 | 598.3 | 70.620 |
| noise_s2 | 19.130 | 19.560 | 71.450 | 301.0 | 437.3 | 70.440 |
| noise_s3 | 20.010 | 20.680 | 89.460 | 310.7 | 611.0 | 65.840 |
| noise_s4 | 19.920 | 21.700 | 105.3 | 331.5 | 485.5 | 66.010 |
| noise_s5 | 20.790 | 20.730 | 90.900 | 315.2 | 483.2 | 67.850 |
| no_bottom_bias | 23.250 | 22.900 | 113.2 | 297.7 | 621.6 | 110.5 |

