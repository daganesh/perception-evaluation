# it073_rt_cheap_fits vs parent it072_rt_batched_jacobian and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

- Hypothesis: A warm start of a settled track does not need scipy's default convergence (1e-8) nor 40 steps, and a new track does not need the range fan for six boxes: the estimate moves by centimetres per fit and the range is fixed after a few boxes.
- Expected effect: Mean step time at least 10% below stage 1 (135 ms); accuracy within the budget of docs/rt-mode.md section 9 against the default.
- Code: c20772b33db7; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `rt.cheap_fits` "<absent>" -> true, `rt.fan_boxes` "<absent>" -> 3, `rt.refine_max_nfev` "<absent>" -> 15, `rt.refine_tol` "<absent>" -> 0.0001

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| B1 | True | In-view position mean (official) not worse than the default by more than 10 mm on the mean over the 11 dev variants. | mean over 11: 0.141 vs baseline 0.141 |
| B2 | True | Static position mean (all images) not worse than the default by more than 10 mm on the mean. | mean over 11: 0.119 vs baseline 0.121 |
| B3 | True | Wrong-yaw share not worse than the default by more than 0.02 on the mean. | mean over 11: 0.173 vs baseline 0.183 |
| B4 | True | In-view yaw error mean not worse than the default by more than 0.04 rad on the mean. | mean over 11: 0.321 vs baseline 0.322 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| BR1 | False | In-view position mean worse than the default by more than 10 mm on the mean. | mean over 11: 0.141 vs baseline 0.141 |
| BR2 | False | Wrong-yaw share worse than the default by more than 0.02 on the mean. | mean over 11: 0.173 vs baseline 0.183 |

## Guardrail regressions (detection, memory, ids)

None.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (= / +0.000) | 0.326 (= / -0.004) | 0.231 (-0.000 / -0.008) | 0.091 (= / -0.001) | 0.110 (+0.001 / -0.007) | 13 (-4 / -12) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 20.330 (-4.560 / -54.480) |
| loop | 0.099 (-0.000 / +0.002) | 0.318 (+0.001 / +0.002) | 0.228 (-0.000 / -0.023) | 0.072 (-0.000 / +0.001) | 0.111 (+0.000 / -0.003) | 13 (-4 / -12) | 165 (+2 / -4) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 40.830 (-11.150 / -140.550) |
| speed_1p5 | 0.136 (+0.002 / -0.004) | 0.434 (+0.001 / +0.000) | 0.280 (+0.005 / -0.005) | 0.117 (+0.001 / -0.003) | 0.128 (= / +0.003) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 11.660 (-2.810 / -36.170) |
| later_start_a | 0.116 (+0.002 / +0.004) | 0.289 (-0.001 / +0.001) | 0.328 (+0.004 / +0.036) | 0.117 (+0.001 / +0.002) | 0.210 (= / +0.023) | 5 (= / -2) | 105 (= / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 10.830 (-2.600 / -38.870) |
| noise_s0 | 0.130 (+0.000 / -0.004) | 0.381 (+0.004 / +0.004) | 0.390 (-0.002 / -0.009) | 0.102 (+0.000 / -0.004) | 0.205 (= / +0.005) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 14.450 (-3.220 / -39.840) |
| noise_s1 | 0.128 (+0.000 / -0.002) | 0.353 (+0.002 / -0.002) | 0.297 (+0.001 / +0.001) | 0.102 (+0.000 / -0.001) | 0.138 (= / +0.000) | 7 (= / +2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 14.460 (-3.530 / -39.030) |
| noise_s2 | 0.143 (-0.001 / -0.001) | 0.372 (-0.006 / +0.001) | 0.322 (-0.000 / +0.004) | 0.115 (-0.000 / -0.001) | 0.183 (= / +0.001) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 13.220 (-3.320 / -40.390) |
| noise_s3 | 0.142 (+0.000 / -0.006) | 0.378 (+0.010 / +0.010) | 0.435 (-0.001 / -0.011) | 0.125 (+0.002 / -0.004) | 0.359 (= / -0.000) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 12.790 (-4.140 / -41.280) |
| noise_s4 | 0.179 (+0.001 / +0.002) | 0.564 (= / +0.000) | 0.393 (-0.084 / -0.023) | 0.149 (+0.001 / -0.012) | 0.196 (-0.045 / -0.137) | 10 (+2 / -4) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 13.950 (-3.790 / -38.330) |
| noise_s5 | 0.141 (+0.000 / +0.005) | 0.322 (-0.002 / -0.005) | 0.298 (-0.002 / +0.005) | 0.128 (+0.000 / +0.004) | 0.138 (= / +0.006) | 12 (= / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 13.110 (-3.500 / -38.260) |
| no_bottom_bias | 0.223 (+0.000 / -0.000) | 0.490 (= / +0.005) | 0.325 (+0.007 / +0.015) | 0.187 (+0.000 / +0.000) | 0.125 (+0.001 / -0.000) | 9 (= / =) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 17.740 (-4.910 / -62.540) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 2.920

## Accuracy worse than parent (any amount)

- identity: af_yaw45_share 0.109 -> 0.110
- loop: off_pos_p95 0.317 -> 0.318
- loop: af_yaw45_share 0.110 -> 0.111
- loop: af_wrong_yaw_longest 163 -> 165
- speed_1p5: off_pos_mean 0.135 -> 0.136
- speed_1p5: off_pos_p95 0.432 -> 0.434
- speed_1p5: off_yaw_mean 0.275 -> 0.280
- speed_1p5: af_pos_mean 0.117 -> 0.117
- later_start_a: off_pos_mean 0.113 -> 0.116
- later_start_a: off_yaw_mean 0.325 -> 0.328
- later_start_a: af_pos_mean 0.116 -> 0.117
- noise_s0: off_pos_mean 0.130 -> 0.130
- noise_s0: off_pos_p95 0.377 -> 0.381
- noise_s0: af_pos_mean 0.102 -> 0.102
- noise_s1: off_pos_mean 0.127 -> 0.128
- noise_s1: off_pos_p95 0.351 -> 0.353
- noise_s1: off_yaw_mean 0.296 -> 0.297
- noise_s1: af_pos_mean 0.101 -> 0.102
- noise_s3: off_pos_mean 0.142 -> 0.142
- noise_s3: off_pos_p95 0.369 -> 0.378
- noise_s3: af_pos_mean 0.123 -> 0.125
- noise_s4: off_pos_mean 0.178 -> 0.179
- noise_s4: af_pos_mean 0.148 -> 0.149
- noise_s4: af_yaw_flips 8 -> 10
- noise_s5: off_pos_mean 0.141 -> 0.141
- noise_s5: af_pos_mean 0.128 -> 0.128
- no_bottom_bias: off_pos_mean 0.223 -> 0.223
- no_bottom_bias: off_yaw_mean 0.318 -> 0.325
- no_bottom_bias: af_pos_mean 0.187 -> 0.187
- no_bottom_bias: af_yaw45_share 0.124 -> 0.125

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_6 | 13 -> 11 | 6 -> 4 | 0.172 -> 0.172 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.050 -> 0.050 |
| loop | row_6 | 13 -> 11 | 6 -> 4 | 0.135 -> 0.135 |
| noise_s4 | back_2 | 121 -> 60 | 1 -> 1 | 0.088 -> 0.096 |
| noise_s4 | row_6 | 15 -> 16 | 2 -> 4 | 0.364 -> 0.366 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_6 | 16 -> 11 | 12 -> 4 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.050 |
| loop | row_6 | 16 -> 11 | 12 -> 4 | 0.113 -> 0.135 |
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
| noise_s4 | row_6 | 9 -> 16 | 6 -> 4 | 0.363 -> 0.366 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.072 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.068 -> 0.100 |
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

4 jobs on 4 CPUs; load average start [0.71, 0.97, 1.02], end [2.95, 1.79, 1.32].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 20.330 | 20.610 | 121.9 | 310.5 | 557.5 | 74.810 |
| loop | 40.830 | 40.670 | 116.1 | 329.1 | 546.9 | 181.4 |
| speed_1p5 | 11.660 | 12.050 | 84.840 | 310.3 | 536.6 | 47.830 |
| later_start_a | 10.830 | 11.300 | 71.290 | 278.2 | 743.0 | 49.700 |
| noise_s0 | 14.450 | 15.440 | 67.860 | 290.7 | 437.5 | 54.290 |
| noise_s1 | 14.460 | 14.500 | 64.450 | 279.6 | 528.9 | 53.490 |
| noise_s2 | 13.220 | 13.280 | 50.440 | 258.9 | 528.7 | 53.610 |
| noise_s3 | 12.790 | 12.880 | 59.660 | 229.5 | 328.6 | 54.070 |
| noise_s4 | 13.950 | 13.770 | 65.440 | 255.6 | 436.8 | 52.280 |
| noise_s5 | 13.110 | 13.270 | 61.640 | 247.3 | 464.2 | 51.370 |
| no_bottom_bias | 17.740 | 17.290 | 94.800 | 288.5 | 679.5 | 80.280 |

## identity: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.113 | 0.113 | 0.113 | = | +0.000 |
| off_pos_median | lower | 0.073 | 0.072 | 0.072 | +0.000 | -0.001 |
| off_pos_p95 | lower | 0.330 | 0.326 | 0.326 | = | -0.004 |
| off_within_10cm | higher | 0.609 | 0.602 | 0.606 | +0.004 | -0.004 |
| off_within_25cm | higher | 0.867 | 0.871 | 0.871 | = | +0.004 |
| off_pos_mean_pallet | lower | 0.116 | 0.115 | 0.116 | +0.001 | -0.000 |
| off_pos_mean_container | lower | 0.094 | 0.095 | 0.094 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.051 | 0.053 | 0.054 | +0.000 | +0.002 |
| off_pos_mean_drum | lower | 0.089 | 0.090 | 0.090 | -0.001 | +0.001 |
| off_pos_mean_person | lower | 0.232 | 0.232 | 0.232 | = | +0.000 |
| off_yaw_mean | lower | 0.239 | 0.231 | 0.231 | -0.000 | -0.008 |
| off_yaw_median | lower | 0.087 | 0.087 | 0.087 | +0.001 | -0.000 |
| off_yaw_p95 | lower | 1.408 | 1.406 | 1.406 | = | -0.002 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.055 | 0.053 | 0.053 | -0.000 | -0.002 |
| off_mem_pos_p95 | lower | 0.288 | 0.288 | 0.287 | -0.001 | -0.001 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1633 | 1633 | 1633 | = | = |
| af_static_missed | lower | 6 | 6 | 6 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.092 | 0.091 | 0.091 | = | -0.001 |
| af_pos_p95 | lower | 0.316 | 0.309 | 0.309 | -0.001 | -0.007 |
| af_pos_observed_mean | lower | 0.107 | 0.106 | 0.106 | +0.000 | -0.000 |
| af_pos_remembered_mean | lower | 0.069 | 0.068 | 0.068 | -0.000 | -0.001 |
| af_yaw_mean | lower | 0.240 | 0.230 | 0.231 | +0.001 | -0.009 |
| af_yaw_p95 | lower | 1.411 | 1.401 | 1.406 | +0.005 | -0.005 |
| af_yaw45_share | lower | 0.117 | 0.109 | 0.110 | +0.001 | -0.007 |
| af_yaw30_share | lower | 0.117 | 0.109 | 0.110 | +0.001 | -0.007 |
| af_yaw_flips | lower | 25 | 17 | 13 | -4 | -12 |
| af_wrong_yaw_episodes | lower | 13 | 9 | 7 | -2 | -6 |
| af_wrong_yaw_images | lower | 158 | 148 | 149 | +1 | -9 |
| af_wrong_yaw_longest | lower | 80 | 80 | 80 | = | = |
| af_wrong_yaw_objects | lower | 5 | 4 | 4 | = | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.230 | 0.230 | 0.230 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.609 | 0.609 | 0.609 | = | +0.000 |
| time_official_s |  | 74.810 | 24.890 | 20.330 | -4.560 | -54.480 |
| time_all_frames_s |  | 75.560 | 24.870 | 20.610 | -4.260 | -54.950 |
| time_step_p50_ms |  | 496.7 | 141.2 | 121.9 | -19.330 | -374.790 |
| time_step_p95_ms |  | 806.1 | 333.1 | 310.5 | -22.560 | -495.650 |
| time_step_max_ms |  | 1311.0 | 542.2 | 557.5 | +15.230 | -753.500 |

## loop: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 505 | 505 | 505 | = | = |
| off_in_view_due |  | 506 | 506 | 506 | = | = |
| off_recall | higher | 0.998 | 0.998 | 0.998 | = | -0.000 |
| off_fp | lower | 6 | 6 | 6 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.097 | 0.099 | 0.099 | -0.000 | +0.002 |
| off_pos_median | lower | 0.056 | 0.060 | 0.062 | +0.002 | +0.006 |
| off_pos_p95 | lower | 0.316 | 0.317 | 0.318 | +0.001 | +0.002 |
| off_within_10cm | higher | 0.670 | 0.654 | 0.656 | +0.002 | -0.014 |
| off_within_25cm | higher | 0.901 | 0.903 | 0.903 | = | +0.002 |
| off_pos_mean_pallet | lower | 0.095 | 0.098 | 0.098 | +0.000 | +0.004 |
| off_pos_mean_container | lower | 0.079 | 0.079 | 0.079 | -0.000 | +0.000 |
| off_pos_mean_case | lower | 0.032 | 0.034 | 0.033 | -0.001 | +0.002 |
| off_pos_mean_drum | lower | 0.058 | 0.059 | 0.058 | -0.000 | +0.000 |
| off_pos_mean_person | lower | 0.271 | 0.271 | 0.271 | = | +0.000 |
| off_yaw_mean | lower | 0.251 | 0.228 | 0.228 | -0.000 | -0.023 |
| off_yaw_median | lower | 0.113 | 0.088 | 0.089 | +0.001 | -0.024 |
| off_yaw_p95 | lower | 1.423 | 1.417 | 1.413 | -0.005 | -0.010 |
| off_yaw_coverage | higher | 0.782 | 0.782 | 0.782 | = | +0.000 |
| off_mem_found | higher | 213 | 213 | 213 | = | = |
| off_mem_due |  | 213 | 213 | 213 | = | = |
| off_mem_pos_mean | lower | 0.045 | 0.044 | 0.044 | -0.000 | -0.001 |
| off_mem_pos_p95 | lower | 0.138 | 0.138 | 0.138 | = | +0.000 |
| off_person_ooview_found | higher | 14 | 14 | 14 | = | = |
| off_person_ooview_due |  | 14 | 14 | 14 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 3433 | 3433 | 3433 | = | = |
| af_static_missed | lower | 6 | 6 | 6 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 12 | 12 | 12 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.071 | 0.072 | 0.072 | -0.000 | +0.001 |
| af_pos_p95 | lower | 0.237 | 0.235 | 0.233 | -0.002 | -0.004 |
| af_pos_observed_mean | lower | 0.083 | 0.085 | 0.085 | -0.000 | +0.002 |
| af_pos_remembered_mean | lower | 0.053 | 0.053 | 0.053 | -0.000 | -0.000 |
| af_yaw_mean | lower | 0.246 | 0.225 | 0.225 | +0.000 | -0.021 |
| af_yaw_p95 | lower | 1.415 | 1.411 | 1.411 | = | -0.003 |
| af_yaw45_share | lower | 0.114 | 0.110 | 0.111 | +0.000 | -0.003 |
| af_yaw30_share | lower | 0.114 | 0.110 | 0.111 | +0.000 | -0.003 |
| af_yaw_flips | lower | 25 | 17 | 13 | -4 | -12 |
| af_wrong_yaw_episodes | lower | 13 | 9 | 7 | -2 | -6 |
| af_wrong_yaw_images | lower | 308 | 298 | 299 | +1 | -9 |
| af_wrong_yaw_longest | lower | 169 | 163 | 165 | +2 | -4 |
| af_wrong_yaw_objects | lower | 5 | 4 | 4 | = | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 17 | 17 | 17 | = | = |
| af_person_extra_episodes | lower | 3 | 3 | 3 | = | = |
| af_person_pos_mean_APPROX | lower | 0.262 | 0.263 | 0.263 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.475 | 0.475 | 0.475 | = | -0.000 |
| time_official_s |  | 181.4 | 51.980 | 40.830 | -11.150 | -140.550 |
| time_all_frames_s |  | 186.8 | 51.860 | 40.670 | -11.190 | -146.130 |
| time_step_p50_ms |  | 577.4 | 149.7 | 116.1 | -33.530 | -461.280 |
| time_step_p95_ms |  | 1131.7 | 348.6 | 329.1 | -19.420 | -802.570 |
| time_step_max_ms |  | 1433.0 | 632.5 | 546.9 | -85.600 | -886.110 |

## speed_1p5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 2 | 2 | 2 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.026 | 0.026 | 0.026 | = | -0.000 |
| off_pos_mean | lower | 0.140 | 0.135 | 0.136 | +0.002 | -0.004 |
| off_pos_median | lower | 0.104 | 0.090 | 0.094 | +0.004 | -0.011 |
| off_pos_p95 | lower | 0.434 | 0.432 | 0.434 | +0.001 | +0.000 |
| off_within_10cm | higher | 0.480 | 0.531 | 0.519 | -0.012 | +0.039 |
| off_within_25cm | higher | 0.836 | 0.836 | 0.836 | = | -0.000 |
| off_pos_mean_pallet | lower | 0.170 | 0.157 | 0.159 | +0.002 | -0.011 |
| off_pos_mean_container | lower | 0.097 | 0.097 | 0.100 | +0.003 | +0.003 |
| off_pos_mean_case | lower | 0.063 | 0.064 | 0.063 | -0.001 | -0.001 |
| off_pos_mean_drum | lower | 0.109 | 0.108 | 0.108 | = | -0.001 |
| off_pos_mean_person | lower | 0.238 | 0.238 | 0.238 | = | -0.000 |
| off_yaw_mean | lower | 0.285 | 0.275 | 0.280 | +0.005 | -0.005 |
| off_yaw_median | lower | 0.135 | 0.115 | 0.119 | +0.004 | -0.016 |
| off_yaw_p95 | lower | 1.395 | 1.394 | 1.395 | +0.001 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.081 | 0.080 | 0.080 | -0.001 | -0.002 |
| off_mem_pos_p95 | lower | 0.293 | 0.293 | 0.292 | -0.001 | -0.001 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 2.200 | 2.200 | 2.200 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1092 | 1092 | 1092 | = | = |
| af_static_missed | lower | 7 | 7 | 7 | = | = |
| af_static_dup | lower | 0 | 0 | 0 | = | = |
| af_static_fp | lower | 1 | 1 | 1 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.121 | 0.117 | 0.117 | +0.001 | -0.003 |
| af_pos_p95 | lower | 0.393 | 0.396 | 0.396 | -0.000 | +0.002 |
| af_pos_observed_mean | lower | 0.134 | 0.129 | 0.130 | +0.001 | -0.004 |
| af_pos_remembered_mean | lower | 0.099 | 0.097 | 0.097 | +0.000 | -0.003 |
| af_yaw_mean | lower | 0.264 | 0.257 | 0.261 | +0.004 | -0.003 |
| af_yaw_p95 | lower | 1.383 | 1.387 | 1.388 | +0.001 | +0.005 |
| af_yaw45_share | lower | 0.124 | 0.128 | 0.128 | = | +0.003 |
| af_yaw30_share | lower | 0.124 | 0.128 | 0.128 | = | +0.003 |
| af_yaw_flips | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_episodes | lower | 5 | 5 | 5 | = | = |
| af_wrong_yaw_images | lower | 112 | 115 | 115 | = | +3 |
| af_wrong_yaw_longest | lower | 99 | 99 | 99 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 8 | 8 | 8 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.220 | 0.220 | 0.220 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.613 | 0.613 | 0.613 | = | -0.000 |
| time_official_s |  | 47.830 | 14.470 | 11.660 | -2.810 | -36.170 |
| time_all_frames_s |  | 49.560 | 14.980 | 12.050 | -2.930 | -37.510 |
| time_step_p50_ms |  | 446.2 | 116.4 | 84.840 | -31.570 | -361.320 |
| time_step_p95_ms |  | 815.8 | 365.0 | 310.3 | -54.670 | -505.500 |
| time_step_max_ms |  | 1114.2 | 477.0 | 536.6 | +59.590 | -577.670 |

## later_start_a: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 164 | 164 | 164 | = | = |
| off_in_view_due |  | 165 | 165 | 165 | = | = |
| off_recall | higher | 0.994 | 0.994 | 0.994 | = | -0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.042 | 0.042 | 0.042 | = | +0.000 |
| off_pos_mean | lower | 0.112 | 0.113 | 0.116 | +0.002 | +0.004 |
| off_pos_median | lower | 0.079 | 0.087 | 0.089 | +0.002 | +0.011 |
| off_pos_p95 | lower | 0.288 | 0.290 | 0.289 | -0.001 | +0.001 |
| off_within_10cm | higher | 0.594 | 0.576 | 0.564 | -0.012 | -0.030 |
| off_within_25cm | higher | 0.891 | 0.891 | 0.891 | = | -0.000 |
| off_pos_mean_pallet | lower | 0.118 | 0.116 | 0.120 | +0.004 | +0.002 |
| off_pos_mean_container | lower | 0.091 | 0.098 | 0.099 | +0.001 | +0.008 |
| off_pos_mean_case | lower | 0.130 | 0.130 | 0.130 | -0.000 | -0.000 |
| off_pos_mean_drum | lower | 0.078 | 0.078 | 0.078 | +0.000 | +0.001 |
| off_pos_mean_person | lower | 0.216 | 0.216 | 0.216 | = | -0.000 |
| off_yaw_mean | lower | 0.292 | 0.325 | 0.328 | +0.004 | +0.036 |
| off_yaw_median | lower | 0.114 | 0.106 | 0.109 | +0.003 | -0.005 |
| off_yaw_p95 | lower | 1.481 | 1.445 | 1.445 | -0.000 | -0.036 |
| off_yaw_coverage | higher | 0.768 | 0.768 | 0.768 | = | +0.000 |
| off_mem_found | higher | 64 | 64 | 64 | = | = |
| off_mem_due |  | 64 | 64 | 64 | = | = |
| off_mem_pos_mean | lower | 0.127 | 0.125 | 0.125 | -0.000 | -0.002 |
| off_mem_pos_p95 | lower | 0.297 | 0.297 | 0.297 | = | +0.000 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1076 | 1076 | 1076 | = | = |
| af_static_missed | lower | 8 | 8 | 8 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.115 | 0.116 | 0.117 | +0.001 | +0.002 |
| af_pos_p95 | lower | 0.303 | 0.303 | 0.303 | = | +0.000 |
| af_pos_observed_mean | lower | 0.114 | 0.116 | 0.117 | +0.001 | +0.003 |
| af_pos_remembered_mean | lower | 0.117 | 0.116 | 0.116 | +0.001 | -0.000 |
| af_yaw_mean | lower | 0.383 | 0.405 | 0.406 | +0.002 | +0.024 |
| af_yaw_p95 | lower | 1.455 | 1.439 | 1.439 | = | -0.017 |
| af_yaw45_share | lower | 0.188 | 0.210 | 0.210 | = | +0.023 |
| af_yaw30_share | lower | 0.191 | 0.214 | 0.214 | = | +0.023 |
| af_yaw_flips | lower | 7 | 5 | 5 | = | -2 |
| af_wrong_yaw_episodes | lower | 5 | 4 | 4 | = | -1 |
| af_wrong_yaw_images | lower | 158 | 177 | 177 | = | +19 |
| af_wrong_yaw_longest | lower | 63 | 105 | 105 | = | +42 |
| af_wrong_yaw_objects | lower | 2 | 2 | 2 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.222 | 0.222 | 0.222 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.724 | 0.724 | 0.724 | = | -0.000 |
| time_official_s |  | 49.700 | 13.430 | 10.830 | -2.600 | -38.870 |
| time_all_frames_s |  | 49.470 | 13.420 | 11.300 | -2.120 | -38.170 |
| time_step_p50_ms |  | 424.7 | 94.910 | 71.290 | -23.620 | -353.390 |
| time_step_p95_ms |  | 778.9 | 293.9 | 278.2 | -15.640 | -500.670 |
| time_step_max_ms |  | 1434.2 | 681.2 | 743.0 | +61.870 | -691.120 |

## noise_s0: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.134 | 0.130 | 0.130 | +0.000 | -0.004 |
| off_pos_median | lower | 0.104 | 0.091 | 0.091 | -0.000 | -0.013 |
| off_pos_p95 | lower | 0.377 | 0.377 | 0.381 | +0.004 | +0.004 |
| off_within_10cm | higher | 0.490 | 0.514 | 0.514 | = | +0.024 |
| off_within_25cm | higher | 0.875 | 0.882 | 0.882 | = | +0.008 |
| off_pos_mean_pallet | lower | 0.133 | 0.120 | 0.120 | -0.001 | -0.013 |
| off_pos_mean_container | lower | 0.112 | 0.113 | 0.114 | +0.001 | +0.002 |
| off_pos_mean_case | lower | 0.066 | 0.077 | 0.077 | +0.000 | +0.012 |
| off_pos_mean_drum | lower | 0.113 | 0.112 | 0.112 | = | -0.001 |
| off_pos_mean_person | lower | 0.290 | 0.290 | 0.290 | = | +0.000 |
| off_yaw_mean | lower | 0.399 | 0.393 | 0.390 | -0.002 | -0.009 |
| off_yaw_median | lower | 0.141 | 0.126 | 0.126 | = | -0.015 |
| off_yaw_p95 | lower | 1.412 | 1.411 | 1.411 | = | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.067 | 0.063 | 0.063 | -0.000 | -0.004 |
| off_mem_pos_p95 | lower | 0.359 | 0.357 | 0.357 | = | -0.001 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1630 | 1630 | 1630 | = | = |
| af_static_missed | lower | 8 | 8 | 8 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.107 | 0.102 | 0.102 | +0.000 | -0.004 |
| af_pos_p95 | lower | 0.359 | 0.358 | 0.358 | +0.000 | -0.001 |
| af_pos_observed_mean | lower | 0.122 | 0.118 | 0.118 | +0.000 | -0.004 |
| af_pos_remembered_mean | lower | 0.094 | 0.089 | 0.090 | +0.000 | -0.004 |
| af_yaw_mean | lower | 0.361 | 0.347 | 0.345 | -0.002 | -0.016 |
| af_yaw_p95 | lower | 1.411 | 1.411 | 1.411 | = | -0.000 |
| af_yaw45_share | lower | 0.199 | 0.205 | 0.205 | = | +0.005 |
| af_yaw30_share | lower | 0.199 | 0.207 | 0.205 | -0.002 | +0.005 |
| af_yaw_flips | lower | 14 | 14 | 14 | = | = |
| af_wrong_yaw_episodes | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_images | lower | 269 | 276 | 276 | = | +7 |
| af_wrong_yaw_longest | lower | 135 | 135 | 135 | = | = |
| af_wrong_yaw_objects | lower | 6 | 6 | 6 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.266 | 0.266 | 0.266 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.540 | 0.540 | 0.540 | = | +0.000 |
| time_official_s |  | 54.290 | 17.670 | 14.450 | -3.220 | -39.840 |
| time_all_frames_s |  | 53.860 | 18.660 | 15.440 | -3.220 | -38.420 |
| time_step_p50_ms |  | 355.8 | 89.700 | 67.860 | -21.840 | -287.890 |
| time_step_p95_ms |  | 637.5 | 309.4 | 290.7 | -18.670 | -346.740 |
| time_step_max_ms |  | 787.8 | 381.0 | 437.5 | +56.500 | -350.350 |

## noise_s1: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.129 | 0.127 | 0.128 | +0.000 | -0.002 |
| off_pos_median | lower | 0.089 | 0.081 | 0.081 | = | -0.007 |
| off_pos_p95 | lower | 0.355 | 0.351 | 0.353 | +0.002 | -0.002 |
| off_within_10cm | higher | 0.543 | 0.551 | 0.547 | -0.004 | +0.004 |
| off_within_25cm | higher | 0.809 | 0.809 | 0.812 | +0.004 | +0.004 |
| off_pos_mean_pallet | lower | 0.121 | 0.116 | 0.117 | +0.001 | -0.004 |
| off_pos_mean_container | lower | 0.126 | 0.126 | 0.126 | +0.000 | +0.000 |
| off_pos_mean_case | lower | 0.057 | 0.058 | 0.058 | +0.000 | +0.001 |
| off_pos_mean_drum | lower | 0.116 | 0.116 | 0.116 | = | +0.000 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | = | +0.000 |
| off_yaw_mean | lower | 0.296 | 0.296 | 0.297 | +0.001 | +0.001 |
| off_yaw_median | lower | 0.111 | 0.110 | 0.111 | +0.001 | +0.000 |
| off_yaw_p95 | lower | 1.384 | 1.384 | 1.383 | -0.001 | -0.001 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.058 | 0.056 | 0.056 | -0.000 | -0.001 |
| off_mem_pos_p95 | lower | 0.347 | 0.348 | 0.347 | -0.001 | -0.000 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.300 | 3.300 | 3.300 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1629 | 1629 | 1629 | = | = |
| af_static_missed | lower | 11 | 11 | 11 | = | = |
| af_static_dup | lower | 0 | 0 | 0 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.103 | 0.101 | 0.102 | +0.000 | -0.001 |
| af_pos_p95 | lower | 0.351 | 0.350 | 0.353 | +0.003 | +0.002 |
| af_pos_observed_mean | lower | 0.123 | 0.121 | 0.121 | +0.001 | -0.001 |
| af_pos_remembered_mean | lower | 0.087 | 0.086 | 0.086 | +0.000 | -0.001 |
| af_yaw_mean | lower | 0.281 | 0.281 | 0.283 | +0.002 | +0.002 |
| af_yaw_p95 | lower | 1.384 | 1.384 | 1.383 | -0.001 | -0.001 |
| af_yaw45_share | lower | 0.138 | 0.138 | 0.138 | = | +0.000 |
| af_yaw30_share | lower | 0.138 | 0.138 | 0.138 | = | +0.000 |
| af_yaw_flips | lower | 5 | 7 | 7 | = | +2 |
| af_wrong_yaw_episodes | lower | 4 | 5 | 5 | = | +1 |
| af_wrong_yaw_images | lower | 186 | 186 | 186 | = | = |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 3 | 4 | 4 | = | +1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 1 | 1 | 1 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.216 | 0.216 | 0.216 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.681 | 0.681 | 0.681 | = | +0.000 |
| time_official_s |  | 53.490 | 17.990 | 14.460 | -3.530 | -39.030 |
| time_all_frames_s |  | 54.350 | 17.650 | 14.500 | -3.150 | -39.850 |
| time_step_p50_ms |  | 339.0 | 87.250 | 64.450 | -22.800 | -274.580 |
| time_step_p95_ms |  | 640.7 | 294.1 | 279.6 | -14.600 | -361.170 |
| time_step_max_ms |  | 1010.8 | 486.3 | 528.9 | +42.580 | -481.940 |

## noise_s2: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.144 | 0.143 | 0.143 | -0.001 | -0.001 |
| off_pos_median | lower | 0.099 | 0.098 | 0.096 | -0.002 | -0.003 |
| off_pos_p95 | lower | 0.371 | 0.378 | 0.372 | -0.006 | +0.001 |
| off_within_10cm | higher | 0.502 | 0.506 | 0.510 | +0.004 | +0.008 |
| off_within_25cm | higher | 0.796 | 0.796 | 0.796 | = | +0.000 |
| off_pos_mean_pallet | lower | 0.156 | 0.155 | 0.154 | -0.001 | -0.002 |
| off_pos_mean_container | lower | 0.122 | 0.122 | 0.122 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.084 | 0.084 | 0.084 | -0.000 | -0.000 |
| off_pos_mean_drum | lower | 0.101 | 0.101 | 0.101 | = | -0.000 |
| off_pos_mean_person | lower | 0.256 | 0.256 | 0.256 | = | -0.000 |
| off_yaw_mean | lower | 0.317 | 0.322 | 0.322 | -0.000 | +0.004 |
| off_yaw_median | lower | 0.095 | 0.094 | 0.094 | +0.000 | -0.001 |
| off_yaw_p95 | lower | 1.401 | 1.401 | 1.401 | -0.000 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.074 | 0.072 | 0.071 | -0.001 | -0.003 |
| off_mem_pos_p95 | lower | 0.327 | 0.322 | 0.321 | -0.001 | -0.007 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.300 | 3.300 | 3.300 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1629 | 1629 | 1629 | = | = |
| af_static_missed | lower | 12 | 12 | 12 | = | = |
| af_static_dup | lower | 0 | 0 | 0 | = | = |
| af_static_fp | lower | 1 | 1 | 1 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.116 | 0.116 | 0.115 | -0.000 | -0.001 |
| af_pos_p95 | lower | 0.349 | 0.340 | 0.336 | -0.003 | -0.013 |
| af_pos_observed_mean | lower | 0.135 | 0.135 | 0.135 | -0.000 | -0.001 |
| af_pos_remembered_mean | lower | 0.102 | 0.101 | 0.101 | -0.000 | -0.001 |
| af_yaw_mean | lower | 0.345 | 0.347 | 0.347 | -0.000 | +0.002 |
| af_yaw_p95 | lower | 1.497 | 1.497 | 1.497 | +0.000 | +0.000 |
| af_yaw45_share | lower | 0.182 | 0.183 | 0.183 | = | +0.001 |
| af_yaw30_share | lower | 0.182 | 0.183 | 0.183 | = | +0.001 |
| af_yaw_flips | lower | 10 | 10 | 10 | = | = |
| af_wrong_yaw_episodes | lower | 6 | 6 | 6 | = | = |
| af_wrong_yaw_images | lower | 245 | 247 | 247 | = | +2 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.256 | 0.256 | 0.256 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.644 | 0.644 | 0.644 | = | +0.000 |
| time_official_s |  | 53.610 | 16.540 | 13.220 | -3.320 | -40.390 |
| time_all_frames_s |  | 53.850 | 16.520 | 13.280 | -3.240 | -40.570 |
| time_step_p50_ms |  | 328.3 | 77.820 | 50.440 | -27.380 | -277.820 |
| time_step_p95_ms |  | 654.9 | 304.7 | 258.9 | -45.830 | -395.960 |
| time_step_max_ms |  | 1111.4 | 475.5 | 528.7 | +53.210 | -582.680 |

## noise_s3: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 252 | 252 | 252 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | = | -0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | = | -0.000 |
| off_pos_mean | lower | 0.148 | 0.142 | 0.142 | +0.000 | -0.006 |
| off_pos_median | lower | 0.100 | 0.083 | 0.083 | -0.001 | -0.018 |
| off_pos_p95 | lower | 0.368 | 0.369 | 0.378 | +0.010 | +0.010 |
| off_within_10cm | higher | 0.494 | 0.518 | 0.522 | +0.004 | +0.027 |
| off_within_25cm | higher | 0.749 | 0.765 | 0.765 | = | +0.016 |
| off_pos_mean_pallet | lower | 0.163 | 0.150 | 0.149 | -0.001 | -0.014 |
| off_pos_mean_container | lower | 0.114 | 0.112 | 0.113 | +0.002 | -0.001 |
| off_pos_mean_case | lower | 0.054 | 0.052 | 0.053 | +0.001 | -0.001 |
| off_pos_mean_drum | lower | 0.132 | 0.133 | 0.133 | = | +0.001 |
| off_pos_mean_person | lower | 0.267 | 0.267 | 0.267 | = | -0.000 |
| off_yaw_mean | lower | 0.447 | 0.436 | 0.435 | -0.001 | -0.011 |
| off_yaw_median | lower | 0.125 | 0.094 | 0.097 | +0.002 | -0.028 |
| off_yaw_p95 | lower | 1.426 | 1.426 | 1.426 | +0.000 | +0.000 |
| off_yaw_coverage | higher | 0.786 | 0.786 | 0.786 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.105 | 0.100 | 0.104 | +0.005 | -0.001 |
| off_mem_pos_p95 | lower | 0.295 | 0.288 | 0.290 | +0.003 | -0.005 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 1 | 1 | 1 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1618 | 1618 | 1618 | = | = |
| af_static_missed | lower | 14 | 14 | 14 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.129 | 0.123 | 0.125 | +0.002 | -0.004 |
| af_pos_p95 | lower | 0.341 | 0.342 | 0.359 | +0.017 | +0.018 |
| af_pos_observed_mean | lower | 0.142 | 0.136 | 0.137 | +0.001 | -0.005 |
| af_pos_remembered_mean | lower | 0.119 | 0.114 | 0.117 | +0.003 | -0.003 |
| af_yaw_mean | lower | 0.548 | 0.540 | 0.541 | +0.000 | -0.008 |
| af_yaw_p95 | lower | 1.451 | 1.430 | 1.457 | +0.027 | +0.005 |
| af_yaw45_share | lower | 0.359 | 0.359 | 0.359 | = | -0.000 |
| af_yaw30_share | lower | 0.364 | 0.364 | 0.364 | = | +0.000 |
| af_yaw_flips | lower | 10 | 10 | 10 | = | = |
| af_wrong_yaw_episodes | lower | 7 | 7 | 7 | = | = |
| af_wrong_yaw_images | lower | 481 | 481 | 481 | = | = |
| af_wrong_yaw_longest | lower | 149 | 149 | 149 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.254 | 0.254 | 0.254 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.516 | 0.516 | 0.516 | = | -0.000 |
| time_official_s |  | 54.070 | 16.930 | 12.790 | -4.140 | -41.280 |
| time_all_frames_s |  | 54.060 | 17.340 | 12.880 | -4.460 | -41.180 |
| time_step_p50_ms |  | 336.5 | 87.330 | 59.660 | -27.670 | -276.860 |
| time_step_p95_ms |  | 681.2 | 251.0 | 229.5 | -21.480 | -451.720 |
| time_step_max_ms |  | 943.2 | 389.7 | 328.6 | -61.150 | -614.640 |

## noise_s4: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 253 | 253 | 253 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | = | -0.000 |
| off_pos_mean | lower | 0.176 | 0.178 | 0.179 | +0.001 | +0.002 |
| off_pos_median | lower | 0.118 | 0.114 | 0.118 | +0.004 | +0.000 |
| off_pos_p95 | lower | 0.564 | 0.564 | 0.564 | = | +0.000 |
| off_within_10cm | higher | 0.469 | 0.477 | 0.473 | -0.004 | +0.004 |
| off_within_25cm | higher | 0.742 | 0.742 | 0.742 | = | +0.000 |
| off_pos_mean_pallet | lower | 0.205 | 0.205 | 0.206 | +0.000 | +0.001 |
| off_pos_mean_container | lower | 0.128 | 0.133 | 0.135 | +0.002 | +0.007 |
| off_pos_mean_case | lower | 0.068 | 0.057 | 0.058 | +0.001 | -0.010 |
| off_pos_mean_drum | lower | 0.156 | 0.157 | 0.157 | -0.000 | +0.001 |
| off_pos_mean_person | lower | 0.298 | 0.298 | 0.298 | = | +0.000 |
| off_yaw_mean | lower | 0.416 | 0.477 | 0.393 | -0.084 | -0.023 |
| off_yaw_median | lower | 0.129 | 0.165 | 0.113 | -0.051 | -0.016 |
| off_yaw_p95 | lower | 1.472 | 1.417 | 1.391 | -0.026 | -0.080 |
| off_yaw_coverage | higher | 0.783 | 0.783 | 0.783 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.153 | 0.106 | 0.106 | = | -0.046 |
| off_mem_pos_p95 | lower | 0.309 | 0.309 | 0.309 | +0.000 | +0.000 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 1 | 1 | 1 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1620 | 1620 | 1620 | = | = |
| af_static_missed | lower | 15 | 15 | 15 | = | = |
| af_static_dup | lower | 0 | 0 | 0 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.161 | 0.148 | 0.149 | +0.001 | -0.012 |
| af_pos_p95 | lower | 0.470 | 0.462 | 0.462 | = | -0.008 |
| af_pos_observed_mean | lower | 0.160 | 0.161 | 0.162 | +0.001 | +0.002 |
| af_pos_remembered_mean | lower | 0.161 | 0.139 | 0.139 | +0.001 | -0.022 |
| af_yaw_mean | lower | 0.497 | 0.406 | 0.347 | -0.058 | -0.150 |
| af_yaw_p95 | lower | 1.501 | 1.411 | 1.386 | -0.025 | -0.115 |
| af_yaw45_share | lower | 0.333 | 0.241 | 0.196 | -0.045 | -0.137 |
| af_yaw30_share | lower | 0.333 | 0.241 | 0.196 | -0.045 | -0.137 |
| af_yaw_flips | lower | 14 | 8 | 10 | +2 | -4 |
| af_wrong_yaw_episodes | lower | 9 | 6 | 7 | +1 | -2 |
| af_wrong_yaw_images | lower | 445 | 322 | 262 | -60 | -183 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 6 | 5 | 5 | = | -1 |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 2 | 2 | 2 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.279 | 0.279 | 0.279 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.629 | 0.629 | 0.629 | = | +0.000 |
| time_official_s |  | 52.280 | 17.740 | 13.950 | -3.790 | -38.330 |
| time_all_frames_s |  | 53.720 | 17.610 | 13.770 | -3.840 | -39.950 |
| time_step_p50_ms |  | 343.2 | 91.010 | 65.440 | -25.570 | -277.730 |
| time_step_p95_ms |  | 682.8 | 272.5 | 255.6 | -16.930 | -427.140 |
| time_step_max_ms |  | 936.2 | 448.2 | 436.8 | -11.470 | -499.480 |

## noise_s5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.136 | 0.141 | 0.141 | +0.000 | +0.005 |
| off_pos_median | lower | 0.114 | 0.123 | 0.120 | -0.003 | +0.006 |
| off_pos_p95 | lower | 0.327 | 0.324 | 0.322 | -0.002 | -0.005 |
| off_within_10cm | higher | 0.453 | 0.414 | 0.406 | -0.008 | -0.047 |
| off_within_25cm | higher | 0.844 | 0.840 | 0.840 | = | -0.004 |
| off_pos_mean_pallet | lower | 0.120 | 0.123 | 0.124 | +0.001 | +0.004 |
| off_pos_mean_container | lower | 0.129 | 0.142 | 0.141 | -0.000 | +0.012 |
| off_pos_mean_case | lower | 0.059 | 0.059 | 0.060 | +0.001 | +0.001 |
| off_pos_mean_drum | lower | 0.177 | 0.177 | 0.178 | +0.000 | +0.000 |
| off_pos_mean_person | lower | 0.219 | 0.219 | 0.219 | = | -0.000 |
| off_yaw_mean | lower | 0.293 | 0.300 | 0.298 | -0.002 | +0.005 |
| off_yaw_median | lower | 0.121 | 0.130 | 0.128 | -0.002 | +0.008 |
| off_yaw_p95 | lower | 1.417 | 1.417 | 1.386 | -0.031 | -0.031 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.101 | 0.101 | 0.100 | -0.001 | -0.001 |
| off_mem_pos_p95 | lower | 0.399 | 0.399 | 0.399 | = | -0.000 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1630 | 1630 | 1630 | = | = |
| af_static_missed | lower | 12 | 12 | 12 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.124 | 0.128 | 0.128 | +0.000 | +0.004 |
| af_pos_p95 | lower | 0.388 | 0.388 | 0.388 | +0.000 | +0.000 |
| af_pos_observed_mean | lower | 0.134 | 0.139 | 0.140 | +0.001 | +0.006 |
| af_pos_remembered_mean | lower | 0.116 | 0.119 | 0.119 | -0.000 | +0.003 |
| af_yaw_mean | lower | 0.284 | 0.290 | 0.289 | -0.002 | +0.004 |
| af_yaw_p95 | lower | 1.415 | 1.415 | 1.386 | -0.029 | -0.029 |
| af_yaw45_share | lower | 0.132 | 0.138 | 0.138 | = | +0.006 |
| af_yaw30_share | lower | 0.139 | 0.145 | 0.145 | = | +0.006 |
| af_yaw_flips | lower | 14 | 12 | 12 | = | -2 |
| af_wrong_yaw_episodes | lower | 8 | 7 | 7 | = | -1 |
| af_wrong_yaw_images | lower | 177 | 185 | 185 | = | +8 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 1 | 1 | 1 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.217 | 0.217 | 0.217 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.733 | 0.733 | 0.733 | = | -0.000 |
| time_official_s |  | 51.370 | 16.610 | 13.110 | -3.500 | -38.260 |
| time_all_frames_s |  | 50.550 | 16.170 | 13.270 | -2.900 | -37.280 |
| time_step_p50_ms |  | 309.4 | 88.180 | 61.640 | -26.540 | -247.740 |
| time_step_p95_ms |  | 651.8 | 254.4 | 247.3 | -7.060 | -404.520 |
| time_step_max_ms |  | 1065.6 | 414.3 | 464.2 | +49.910 | -601.380 |

## no_bottom_bias: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.223 | 0.223 | 0.223 | +0.000 | -0.000 |
| off_pos_median | lower | 0.225 | 0.225 | 0.226 | +0.001 | +0.001 |
| off_pos_p95 | lower | 0.485 | 0.490 | 0.490 | = | +0.005 |
| off_within_10cm | higher | 0.297 | 0.293 | 0.293 | = | -0.004 |
| off_within_25cm | higher | 0.582 | 0.582 | 0.586 | +0.004 | +0.004 |
| off_pos_mean_pallet | lower | 0.232 | 0.230 | 0.231 | +0.001 | -0.000 |
| off_pos_mean_container | lower | 0.201 | 0.202 | 0.202 | = | +0.000 |
| off_pos_mean_case | lower | 0.043 | 0.041 | 0.040 | -0.002 | -0.003 |
| off_pos_mean_drum | lower | 0.312 | 0.314 | 0.313 | -0.001 | +0.001 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | = | +0.000 |
| off_yaw_mean | lower | 0.310 | 0.318 | 0.325 | +0.007 | +0.015 |
| off_yaw_median | lower | 0.120 | 0.121 | 0.121 | -0.000 | +0.000 |
| off_yaw_p95 | lower | 1.475 | 1.472 | 1.472 | -0.000 | -0.003 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.086 | 0.088 | 0.088 | +0.000 | +0.002 |
| off_mem_pos_p95 | lower | 0.376 | 0.386 | 0.391 | +0.005 | +0.015 |
| off_person_ooview_found | higher | 7 | 7 | 7 | = | = |
| off_person_ooview_due |  | 7 | 7 | 7 | = | = |
| off_person_contained | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_person_radius_mean | lower | 3.150 | 3.150 | 3.150 | = | = |
| off_id_switches | lower | 0 | 0 | 0 | = | = |
| off_status_agreement | higher | 1.000 | 1.000 | 1.000 | = | = |
| af_static_due |  | 1633 | 1633 | 1633 | = | = |
| af_static_missed | lower | 6 | 6 | 6 | = | = |
| af_static_dup | lower | 1 | 1 | 1 | = | = |
| af_static_fp | lower | 0 | 0 | 0 | = | = |
| af_static_early |  | 0 | 0 | 0 | = | = |
| af_pos_mean | lower | 0.187 | 0.187 | 0.187 | +0.000 | +0.000 |
| af_pos_p95 | lower | 0.476 | 0.469 | 0.470 | +0.000 | -0.007 |
| af_pos_observed_mean | lower | 0.230 | 0.229 | 0.229 | +0.000 | -0.001 |
| af_pos_remembered_mean | lower | 0.120 | 0.121 | 0.121 | +0.000 | +0.001 |
| af_yaw_mean | lower | 0.287 | 0.287 | 0.288 | +0.001 | +0.001 |
| af_yaw_p95 | lower | 1.465 | 1.454 | 1.454 | = | -0.011 |
| af_yaw45_share | lower | 0.125 | 0.124 | 0.125 | +0.001 | -0.000 |
| af_yaw30_share | lower | 0.126 | 0.126 | 0.125 | -0.001 | -0.001 |
| af_yaw_flips | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_episodes | lower | 5 | 5 | 5 | = | = |
| af_wrong_yaw_images | lower | 169 | 168 | 169 | +1 | = |
| af_wrong_yaw_longest | lower | 121 | 121 | 121 | = | = |
| af_wrong_yaw_objects | lower | 3 | 3 | 3 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.244 | 0.244 | 0.244 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.533 | 0.533 | 0.533 | = | -0.000 |
| time_official_s |  | 80.280 | 22.650 | 17.740 | -4.910 | -62.540 |
| time_all_frames_s |  | 79.450 | 23.530 | 17.290 | -6.240 | -62.160 |
| time_step_p50_ms |  | 511.9 | 114.7 | 94.800 | -19.860 | -417.100 |
| time_step_p95_ms |  | 841.1 | 357.7 | 288.5 | -69.230 | -552.590 |
| time_step_max_ms |  | 1318.2 | 665.1 | 679.5 | +14.440 | -638.700 |

