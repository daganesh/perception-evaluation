# it075_rt_innovation_twice vs parent it074_rt_no_redundant_work and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

- Hypothesis: A single box more than explore_innovation sigma off is usually noise; refitting once and exploring only if the next box is off too saves most of the multi-starts those boxes buy.
- Expected effect: Mean step time at least 5% below it074; accuracy within the budget against the default.
- Code: 0f1415faf769; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `rt.explore_innovation_boxes` 1 -> 2

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| B1 | True | In-view position mean (official) not worse than the default by more than 10 mm on the mean over the 11 dev variants. | mean over 11: 0.140 vs baseline 0.141 |
| B2 | True | Static position mean (all images) not worse than the default by more than 10 mm on the mean. | mean over 11: 0.121 vs baseline 0.121 |
| B3 | True | Wrong-yaw share not worse than the default by more than 0.02 on the mean. | mean over 11: 0.186 vs baseline 0.183 |
| B4 | True | In-view yaw error mean not worse than the default by more than 0.04 rad on the mean. | mean over 11: 0.318 vs baseline 0.322 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| BR1 | False | In-view position mean worse than the default by more than 10 mm on the mean. | mean over 11: 0.140 vs baseline 0.141 |
| BR2 | False | Wrong-yaw share worse than the default by more than 0.02 on the mean. | mean over 11: 0.186 vs baseline 0.183 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | noise_s0 | off_mem_pos_mean | 0.063 | 0.128 |  |
| parent | noise_s2 | off_mem_pos_mean | 0.071 | 0.122 |  |
| baseline | noise_s0 | off_mem_pos_mean | 0.067 | 0.128 |  |
| baseline | noise_s2 | off_mem_pos_mean | 0.074 | 0.122 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (= / +0.000) | 0.326 (+0.000 / -0.004) | 0.244 (+0.013 / +0.005) | 0.091 (= / -0.001) | 0.115 (+0.004 / -0.002) | 15 (+2 / -10) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 17.270 (-0.290 / -57.540) |
| loop | 0.099 (+0.000 / +0.002) | 0.318 (= / +0.002) | 0.234 (+0.007 / -0.016) | 0.072 (+0.000 / +0.001) | 0.113 (+0.002 / -0.001) | 15 (+2 / -10) | 165 (= / -4) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 34.380 (-0.400 / -147.000) |
| speed_1p5 | 0.136 (+0.000 / -0.004) | 0.434 (= / +0.000) | 0.271 (-0.009 / -0.014) | 0.117 (= / -0.003) | 0.121 (-0.007 / -0.003) | 7 (-2 / -2) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 9.780 (-0.880 / -38.050) |
| later_start_a | 0.116 (= / +0.004) | 0.289 (= / +0.001) | 0.328 (-0.000 / +0.036) | 0.115 (-0.003 / -0.001) | 0.170 (-0.040 / -0.018) | 5 (= / -2) | 105 (= / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 8.570 (-0.460 / -41.130) |
| noise_s0 | 0.130 (-0.001 / -0.005) | 0.378 (-0.003 / +0.001) | 0.395 (+0.004 / -0.004) | 0.120 (+0.018 / +0.014) | 0.298 (+0.093 / +0.099) | 17 (+3 / +3) | 139 (+4 / +4) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 11.420 (-1.500 / -42.870) |
| noise_s1 | 0.125 (-0.003 / -0.004) | 0.354 (+0.001 / -0.001) | 0.289 (-0.009 / -0.007) | 0.099 (-0.002 / -0.004) | 0.138 (= / +0.000) | 7 (= / +2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 9.880 (-3.100 / -43.610) |
| noise_s2 | 0.142 (-0.001 / -0.002) | 0.372 (= / +0.001) | 0.317 (-0.004 / +0.000) | 0.129 (+0.014 / +0.013) | 0.282 (+0.099 / +0.101) | 9 (-1 / -1) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 9.910 (-1.340 / -43.700) |
| noise_s3 | 0.141 (-0.001 / -0.006) | 0.378 (= / +0.010) | 0.449 (+0.014 / +0.002) | 0.125 (-0.001 / -0.005) | 0.369 (+0.010 / +0.010) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 11.330 (-0.280 / -42.740) |
| noise_s4 | 0.178 (-0.001 / +0.002) | 0.564 (= / +0.000) | 0.353 (-0.040 / -0.063) | 0.149 (-0.000 / -0.012) | 0.177 (-0.019 / -0.156) | 9 (-1 / -5) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 10.610 (-0.460 / -41.670) |
| noise_s5 | 0.139 (-0.002 / +0.003) | 0.322 (= / -0.005) | 0.287 (-0.011 / -0.006) | 0.126 (-0.002 / +0.003) | 0.132 (-0.006 / +0.000) | 12 (= / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 9.960 (-1.610 / -41.410) |
| no_bottom_bias | 0.223 (= / -0.000) | 0.490 (= / +0.005) | 0.326 (+0.001 / +0.015) | 0.187 (-0.000 / -0.000) | 0.127 (+0.002 / +0.002) | 7 (-2 / -2) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 15.630 (-0.570 / -64.650) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 2.920

## Accuracy worse than parent (any amount)

- identity: off_pos_p95 0.326 -> 0.326
- identity: off_yaw_mean 0.231 -> 0.244
- identity: af_yaw45_share 0.110 -> 0.115
- identity: af_yaw_flips 13 -> 15
- loop: off_pos_mean 0.099 -> 0.099
- loop: off_yaw_mean 0.228 -> 0.234
- loop: af_pos_mean 0.072 -> 0.072
- loop: af_yaw45_share 0.111 -> 0.113
- loop: af_yaw_flips 13 -> 15
- speed_1p5: off_pos_mean 0.136 -> 0.136
- noise_s0: off_yaw_mean 0.390 -> 0.395
- noise_s0: af_pos_mean 0.102 -> 0.120
- noise_s0: af_yaw45_share 0.205 -> 0.298
- noise_s0: af_yaw_flips 14 -> 17
- noise_s0: af_wrong_yaw_longest 135 -> 139
- noise_s1: off_pos_p95 0.353 -> 0.354
- noise_s2: af_pos_mean 0.115 -> 0.129
- noise_s2: af_yaw45_share 0.183 -> 0.282
- noise_s3: off_yaw_mean 0.435 -> 0.449
- noise_s3: af_yaw45_share 0.359 -> 0.369
- no_bottom_bias: off_yaw_mean 0.325 -> 0.326
- no_bottom_bias: af_yaw45_share 0.125 -> 0.127

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_6 | 11 -> 17 | 4 -> 6 | 0.172 -> 0.172 |
| loop | row_6 | 11 -> 17 | 4 -> 6 | 0.135 -> 0.135 |
| speed_1p5 | row_2 | 6 -> 0 | 2 -> 0 | 0.032 -> 0.035 |
| later_start_a | side_3 | 72 -> 38 | 5 -> 5 | 0.070 -> 0.044 |
| noise_s0 | row_5 | 135 -> 124 | 1 -> 3 | 0.328 -> 0.324 |
| noise_s0 | row_6 | 46 -> 48 | 2 -> 4 | 0.110 -> 0.104 |
| noise_s0 | side_1 | 9 -> 143 | 3 -> 2 | 0.052 -> 0.256 |
| noise_s2 | side_1 | 6 -> 142 | 2 -> 1 | 0.053 -> 0.209 |
| noise_s3 | side_3 | 51 -> 64 | 4 -> 4 | 0.089 -> 0.090 |
| noise_s4 | back_2 | 60 -> 38 | 1 -> 2 | 0.096 -> 0.092 |
| noise_s4 | side_3 | 25 -> 21 | 4 -> 2 | 0.072 -> 0.072 |
| noise_s5 | side_3 | 15 -> 9 | 4 -> 4 | 0.120 -> 0.121 |
| no_bottom_bias | row_6 | 43 -> 46 | 6 -> 4 | 0.382 -> 0.382 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 2 | 0.060 -> 0.060 |
| identity | row_6 | 16 -> 17 | 12 -> 6 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 33 | 4 -> 2 | 0.049 -> 0.049 |
| loop | row_6 | 16 -> 17 | 12 -> 6 | 0.113 -> 0.135 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| speed_1p5 | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.035 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.216 |
| later_start_a | side_3 | 71 -> 38 | 5 -> 5 | 0.069 -> 0.044 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.101 |
| noise_s0 | row_5 | 135 -> 124 | 1 -> 3 | 0.325 -> 0.324 |
| noise_s0 | row_6 | 43 -> 48 | 2 -> 4 | 0.098 -> 0.104 |
| noise_s0 | side_1 | 7 -> 143 | 3 -> 2 | 0.060 -> 0.256 |
| noise_s0 | side_3 | 16 -> 29 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.096 |
| noise_s2 | side_1 | 6 -> 142 | 2 -> 1 | 0.053 -> 0.209 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s3 | side_3 | 51 -> 64 | 4 -> 4 | 0.091 -> 0.090 |
| noise_s4 | back_2 | 84 -> 38 | 2 -> 2 | 0.083 -> 0.092 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.048 |
| noise_s4 | row_6 | 9 -> 16 | 6 -> 4 | 0.363 -> 0.366 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 21 | 4 -> 2 | 0.064 -> 0.072 |
| noise_s5 | row_2 | 5 -> 15 | 4 -> 4 | 0.068 -> 0.089 |
| noise_s5 | row_6 | 5 -> 2 | 4 -> 2 | 0.136 -> 0.138 |
| noise_s5 | side_3 | 16 -> 9 | 4 -> 4 | 0.120 -> 0.121 |
| no_bottom_bias | row_6 | 44 -> 46 | 6 -> 4 | 0.383 -> 0.382 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.8 s (13), row_6 7.4-7.5 s (2), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-15.0 s (15). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-3.3 s (33), row_5 3.0-10.9 s (80), row_6 5.6-6.8 s (13), row_6 7.4-7.5 s (2), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.6-30.0 s (165). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-3.5 s (14), side_3 8.6-8.9 s (4). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-15.0 s (139), row_5 1.6-11.5 s (100), row_6 4.1-8.6 s (46), side_3 5.3-6.5 s (13), side_3 6.7-8.0 s (14), back_2 9.7-15.0 s (54), row_6 10.5-10.6 s (2), row_5 12.7-15.0 s (24). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), side_3 12.7-14.2 s (16). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-15.0 s (142), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-12.7 s (56), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), row_2 5.0-6.0 s (11), row_6 5.6-7.0 s (15), row_6 7.3-7.3 s (1), back_2 9.1-12.8 s (38), side_3 12.9-14.9 s (21). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-6.0 s (13), row_6 5.3-5.4 s (2), side_3 7.6-7.6 s (1), side_3 13.2-13.9 s (8). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.5 s (5), row_5 3.0-15.0 s (121), row_6 4.0-8.0 s (41), row_6 8.2-8.6 s (5). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

4 jobs on 4 CPUs; load average start [0.79, 0.96, 1.09], end [2.78, 1.62, 1.31].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 17.270 | 17.630 | 93.340 | 279.7 | 493.0 | 74.810 |
| loop | 34.380 | 34.330 | 88.890 | 275.1 | 585.7 | 181.4 |
| speed_1p5 | 9.780 | 9.770 | 72.970 | 257.3 | 412.1 | 47.830 |
| later_start_a | 8.570 | 9.000 | 55.910 | 240.0 | 673.5 | 49.700 |
| noise_s0 | 11.420 | 11.480 | 48.240 | 212.2 | 331.1 | 54.290 |
| noise_s1 | 9.880 | 10.680 | 45.970 | 188.8 | 487.3 | 53.490 |
| noise_s2 | 9.910 | 10.490 | 39.920 | 227.0 | 444.8 | 53.610 |
| noise_s3 | 11.330 | 11.040 | 55.040 | 200.4 | 322.9 | 54.070 |
| noise_s4 | 10.610 | 10.730 | 49.820 | 200.7 | 375.5 | 52.280 |
| noise_s5 | 9.960 | 9.890 | 39.560 | 180.2 | 452.7 | 51.370 |
| no_bottom_bias | 15.630 | 15.370 | 66.880 | 275.7 | 572.7 | 80.280 |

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
| off_pos_median | lower | 0.073 | 0.072 | 0.072 | = | -0.001 |
| off_pos_p95 | lower | 0.330 | 0.326 | 0.326 | +0.000 | -0.004 |
| off_within_10cm | higher | 0.609 | 0.606 | 0.606 | = | -0.004 |
| off_within_25cm | higher | 0.867 | 0.871 | 0.871 | = | +0.004 |
| off_pos_mean_pallet | lower | 0.116 | 0.116 | 0.116 | -0.000 | -0.000 |
| off_pos_mean_container | lower | 0.094 | 0.094 | 0.094 | = | -0.000 |
| off_pos_mean_case | lower | 0.051 | 0.054 | 0.054 | +0.001 | +0.003 |
| off_pos_mean_drum | lower | 0.089 | 0.090 | 0.091 | +0.001 | +0.001 |
| off_pos_mean_person | lower | 0.232 | 0.232 | 0.232 | = | +0.000 |
| off_yaw_mean | lower | 0.239 | 0.231 | 0.244 | +0.013 | +0.005 |
| off_yaw_median | lower | 0.087 | 0.087 | 0.087 | = | -0.000 |
| off_yaw_p95 | lower | 1.408 | 1.406 | 1.409 | +0.004 | +0.002 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.055 | 0.053 | 0.053 | -0.000 | -0.002 |
| off_mem_pos_p95 | lower | 0.288 | 0.287 | 0.288 | +0.001 | -0.000 |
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
| af_pos_p95 | lower | 0.316 | 0.309 | 0.308 | -0.000 | -0.007 |
| af_pos_observed_mean | lower | 0.107 | 0.106 | 0.107 | +0.000 | -0.000 |
| af_pos_remembered_mean | lower | 0.069 | 0.068 | 0.068 | = | -0.001 |
| af_yaw_mean | lower | 0.240 | 0.231 | 0.237 | +0.006 | -0.003 |
| af_yaw_p95 | lower | 1.411 | 1.406 | 1.410 | +0.004 | -0.001 |
| af_yaw45_share | lower | 0.117 | 0.110 | 0.115 | +0.004 | -0.002 |
| af_yaw30_share | lower | 0.117 | 0.110 | 0.115 | +0.004 | -0.002 |
| af_yaw_flips | lower | 25 | 13 | 15 | +2 | -10 |
| af_wrong_yaw_episodes | lower | 13 | 7 | 8 | +1 | -5 |
| af_wrong_yaw_images | lower | 158 | 149 | 155 | +6 | -3 |
| af_wrong_yaw_longest | lower | 80 | 80 | 80 | = | = |
| af_wrong_yaw_objects | lower | 5 | 4 | 4 | = | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.230 | 0.230 | 0.230 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.609 | 0.609 | 0.609 | = | +0.000 |
| time_official_s |  | 74.810 | 17.560 | 17.270 | -0.290 | -57.540 |
| time_all_frames_s |  | 75.560 | 18.430 | 17.630 | -0.800 | -57.930 |
| time_step_p50_ms |  | 496.7 | 109.7 | 93.340 | -16.320 | -403.360 |
| time_step_p95_ms |  | 806.1 | 270.7 | 279.7 | +9.000 | -526.470 |
| time_step_max_ms |  | 1311.0 | 493.2 | 493.0 | -0.150 | -817.920 |

## loop: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 505 | 505 | 505 | = | = |
| off_in_view_due |  | 506 | 506 | 506 | = | = |
| off_recall | higher | 0.998 | 0.998 | 0.998 | = | -0.000 |
| off_fp | lower | 6 | 6 | 6 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.097 | 0.099 | 0.099 | +0.000 | +0.002 |
| off_pos_median | lower | 0.056 | 0.062 | 0.062 | = | +0.006 |
| off_pos_p95 | lower | 0.316 | 0.318 | 0.318 | = | +0.002 |
| off_within_10cm | higher | 0.670 | 0.656 | 0.656 | = | -0.014 |
| off_within_25cm | higher | 0.901 | 0.903 | 0.903 | = | +0.002 |
| off_pos_mean_pallet | lower | 0.095 | 0.098 | 0.098 | -0.000 | +0.004 |
| off_pos_mean_container | lower | 0.079 | 0.079 | 0.079 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.032 | 0.033 | 0.035 | +0.002 | +0.003 |
| off_pos_mean_drum | lower | 0.058 | 0.058 | 0.059 | +0.000 | +0.001 |
| off_pos_mean_person | lower | 0.271 | 0.271 | 0.271 | = | +0.000 |
| off_yaw_mean | lower | 0.251 | 0.228 | 0.234 | +0.007 | -0.016 |
| off_yaw_median | lower | 0.113 | 0.089 | 0.089 | = | -0.024 |
| off_yaw_p95 | lower | 1.423 | 1.413 | 1.423 | +0.010 | -0.000 |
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
| af_pos_mean | lower | 0.071 | 0.072 | 0.072 | +0.000 | +0.001 |
| af_pos_p95 | lower | 0.237 | 0.233 | 0.233 | = | -0.004 |
| af_pos_observed_mean | lower | 0.083 | 0.085 | 0.085 | +0.000 | +0.002 |
| af_pos_remembered_mean | lower | 0.053 | 0.053 | 0.053 | = | -0.000 |
| af_yaw_mean | lower | 0.246 | 0.225 | 0.228 | +0.003 | -0.018 |
| af_yaw_p95 | lower | 1.415 | 1.411 | 1.413 | +0.001 | -0.002 |
| af_yaw45_share | lower | 0.114 | 0.111 | 0.113 | +0.002 | -0.001 |
| af_yaw30_share | lower | 0.114 | 0.111 | 0.113 | +0.002 | -0.001 |
| af_yaw_flips | lower | 25 | 13 | 15 | +2 | -10 |
| af_wrong_yaw_episodes | lower | 13 | 7 | 8 | +1 | -5 |
| af_wrong_yaw_images | lower | 308 | 299 | 305 | +6 | -3 |
| af_wrong_yaw_longest | lower | 169 | 165 | 165 | = | -4 |
| af_wrong_yaw_objects | lower | 5 | 4 | 4 | = | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 17 | 17 | 17 | = | = |
| af_person_extra_episodes | lower | 3 | 3 | 3 | = | = |
| af_person_pos_mean_APPROX | lower | 0.262 | 0.263 | 0.263 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.475 | 0.475 | 0.475 | = | -0.000 |
| time_official_s |  | 181.4 | 34.780 | 34.380 | -0.400 | -147.000 |
| time_all_frames_s |  | 186.8 | 37.770 | 34.330 | -3.440 | -152.470 |
| time_step_p50_ms |  | 577.4 | 108.6 | 88.890 | -19.680 | -488.520 |
| time_step_p95_ms |  | 1131.7 | 302.7 | 275.1 | -27.580 | -856.620 |
| time_step_max_ms |  | 1433.0 | 511.3 | 585.7 | +74.380 | -847.340 |

## speed_1p5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 2 | 2 | 2 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.026 | 0.026 | 0.026 | = | -0.000 |
| off_pos_mean | lower | 0.140 | 0.136 | 0.136 | +0.000 | -0.004 |
| off_pos_median | lower | 0.104 | 0.094 | 0.094 | = | -0.011 |
| off_pos_p95 | lower | 0.434 | 0.434 | 0.434 | = | +0.000 |
| off_within_10cm | higher | 0.480 | 0.519 | 0.516 | -0.004 | +0.035 |
| off_within_25cm | higher | 0.836 | 0.836 | 0.836 | = | -0.000 |
| off_pos_mean_pallet | lower | 0.170 | 0.159 | 0.158 | -0.001 | -0.012 |
| off_pos_mean_container | lower | 0.097 | 0.100 | 0.101 | +0.001 | +0.004 |
| off_pos_mean_case | lower | 0.063 | 0.063 | 0.063 | = | -0.001 |
| off_pos_mean_drum | lower | 0.109 | 0.108 | 0.108 | -0.000 | -0.001 |
| off_pos_mean_person | lower | 0.238 | 0.238 | 0.238 | = | -0.000 |
| off_yaw_mean | lower | 0.285 | 0.280 | 0.271 | -0.009 | -0.014 |
| off_yaw_median | lower | 0.135 | 0.119 | 0.119 | = | -0.016 |
| off_yaw_p95 | lower | 1.395 | 1.395 | 1.395 | = | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.081 | 0.080 | 0.079 | -0.000 | -0.002 |
| off_mem_pos_p95 | lower | 0.293 | 0.292 | 0.292 | = | -0.001 |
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
| af_pos_mean | lower | 0.121 | 0.117 | 0.117 | = | -0.003 |
| af_pos_p95 | lower | 0.393 | 0.396 | 0.396 | = | +0.002 |
| af_pos_observed_mean | lower | 0.134 | 0.130 | 0.130 | -0.000 | -0.004 |
| af_pos_remembered_mean | lower | 0.099 | 0.097 | 0.097 | = | -0.003 |
| af_yaw_mean | lower | 0.264 | 0.261 | 0.255 | -0.006 | -0.009 |
| af_yaw_p95 | lower | 1.383 | 1.388 | 1.388 | -0.000 | +0.005 |
| af_yaw45_share | lower | 0.124 | 0.128 | 0.121 | -0.007 | -0.003 |
| af_yaw30_share | lower | 0.124 | 0.128 | 0.121 | -0.007 | -0.003 |
| af_yaw_flips | lower | 9 | 9 | 7 | -2 | -2 |
| af_wrong_yaw_episodes | lower | 5 | 5 | 4 | -1 | -1 |
| af_wrong_yaw_images | lower | 112 | 115 | 109 | -6 | -3 |
| af_wrong_yaw_longest | lower | 99 | 99 | 99 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 4 | -1 | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 8 | 8 | 8 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.220 | 0.220 | 0.220 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.613 | 0.613 | 0.613 | = | -0.000 |
| time_official_s |  | 47.830 | 10.660 | 9.780 | -0.880 | -38.050 |
| time_all_frames_s |  | 49.560 | 10.790 | 9.770 | -1.020 | -39.790 |
| time_step_p50_ms |  | 446.2 | 75.200 | 72.970 | -2.230 | -373.190 |
| time_step_p95_ms |  | 815.8 | 280.5 | 257.3 | -23.250 | -558.510 |
| time_step_max_ms |  | 1114.2 | 478.5 | 412.1 | -66.440 | -702.180 |

## later_start_a: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 164 | 164 | 164 | = | = |
| off_in_view_due |  | 165 | 165 | 165 | = | = |
| off_recall | higher | 0.994 | 0.994 | 0.994 | = | -0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.042 | 0.042 | 0.042 | = | +0.000 |
| off_pos_mean | lower | 0.112 | 0.116 | 0.116 | = | +0.004 |
| off_pos_median | lower | 0.079 | 0.089 | 0.089 | = | +0.011 |
| off_pos_p95 | lower | 0.288 | 0.289 | 0.289 | = | +0.001 |
| off_within_10cm | higher | 0.594 | 0.564 | 0.570 | +0.006 | -0.024 |
| off_within_25cm | higher | 0.891 | 0.891 | 0.891 | = | -0.000 |
| off_pos_mean_pallet | lower | 0.118 | 0.120 | 0.120 | = | +0.002 |
| off_pos_mean_container | lower | 0.091 | 0.099 | 0.098 | -0.000 | +0.008 |
| off_pos_mean_case | lower | 0.130 | 0.130 | 0.130 | = | -0.000 |
| off_pos_mean_drum | lower | 0.078 | 0.078 | 0.079 | +0.000 | +0.001 |
| off_pos_mean_person | lower | 0.216 | 0.216 | 0.216 | = | -0.000 |
| off_yaw_mean | lower | 0.292 | 0.328 | 0.328 | -0.000 | +0.036 |
| off_yaw_median | lower | 0.114 | 0.109 | 0.109 | -0.000 | -0.005 |
| off_yaw_p95 | lower | 1.481 | 1.445 | 1.445 | = | -0.036 |
| off_yaw_coverage | higher | 0.768 | 0.768 | 0.768 | = | +0.000 |
| off_mem_found | higher | 64 | 64 | 64 | = | = |
| off_mem_due |  | 64 | 64 | 64 | = | = |
| off_mem_pos_mean | lower | 0.127 | 0.125 | 0.118 | -0.007 | -0.009 |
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
| af_pos_mean | lower | 0.115 | 0.117 | 0.115 | -0.003 | -0.001 |
| af_pos_p95 | lower | 0.303 | 0.303 | 0.303 | = | +0.000 |
| af_pos_observed_mean | lower | 0.114 | 0.117 | 0.117 | -0.000 | +0.003 |
| af_pos_remembered_mean | lower | 0.117 | 0.116 | 0.110 | -0.006 | -0.006 |
| af_yaw_mean | lower | 0.383 | 0.406 | 0.357 | -0.050 | -0.026 |
| af_yaw_p95 | lower | 1.455 | 1.439 | 1.444 | +0.005 | -0.012 |
| af_yaw45_share | lower | 0.188 | 0.210 | 0.170 | -0.040 | -0.018 |
| af_yaw30_share | lower | 0.191 | 0.214 | 0.174 | -0.040 | -0.018 |
| af_yaw_flips | lower | 7 | 5 | 5 | = | -2 |
| af_wrong_yaw_episodes | lower | 5 | 4 | 4 | = | -1 |
| af_wrong_yaw_images | lower | 158 | 177 | 143 | -34 | -15 |
| af_wrong_yaw_longest | lower | 63 | 105 | 105 | = | +42 |
| af_wrong_yaw_objects | lower | 2 | 2 | 2 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.222 | 0.222 | 0.222 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.724 | 0.724 | 0.724 | = | -0.000 |
| time_official_s |  | 49.700 | 9.030 | 8.570 | -0.460 | -41.130 |
| time_all_frames_s |  | 49.470 | 9.400 | 9.000 | -0.400 | -40.470 |
| time_step_p50_ms |  | 424.7 | 63.660 | 55.910 | -7.750 | -368.770 |
| time_step_p95_ms |  | 778.9 | 223.5 | 240.0 | +16.490 | -538.920 |
| time_step_max_ms |  | 1434.2 | 620.1 | 673.5 | +53.340 | -760.700 |

## noise_s0: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.134 | 0.130 | 0.130 | -0.001 | -0.005 |
| off_pos_median | lower | 0.104 | 0.091 | 0.091 | = | -0.013 |
| off_pos_p95 | lower | 0.377 | 0.381 | 0.378 | -0.003 | +0.001 |
| off_within_10cm | higher | 0.490 | 0.514 | 0.514 | = | +0.024 |
| off_within_25cm | higher | 0.875 | 0.882 | 0.882 | = | +0.008 |
| off_pos_mean_pallet | lower | 0.133 | 0.120 | 0.120 | +0.000 | -0.013 |
| off_pos_mean_container | lower | 0.112 | 0.114 | 0.111 | -0.002 | -0.000 |
| off_pos_mean_case | lower | 0.066 | 0.077 | 0.077 | = | +0.012 |
| off_pos_mean_drum | lower | 0.113 | 0.112 | 0.112 | = | -0.001 |
| off_pos_mean_person | lower | 0.290 | 0.290 | 0.290 | = | +0.000 |
| off_yaw_mean | lower | 0.399 | 0.390 | 0.395 | +0.004 | -0.004 |
| off_yaw_median | lower | 0.141 | 0.126 | 0.126 | = | -0.015 |
| off_yaw_p95 | lower | 1.412 | 1.411 | 1.418 | +0.007 | +0.007 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.067 | 0.063 | 0.128 | +0.065 | +0.061 |
| off_mem_pos_p95 | lower | 0.359 | 0.357 | 0.359 | +0.001 | -0.000 |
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
| af_pos_mean | lower | 0.107 | 0.102 | 0.120 | +0.018 | +0.014 |
| af_pos_p95 | lower | 0.359 | 0.358 | 0.359 | +0.001 | +0.000 |
| af_pos_observed_mean | lower | 0.122 | 0.118 | 0.117 | -0.001 | -0.005 |
| af_pos_remembered_mean | lower | 0.094 | 0.090 | 0.122 | +0.033 | +0.029 |
| af_yaw_mean | lower | 0.361 | 0.345 | 0.490 | +0.145 | +0.129 |
| af_yaw_p95 | lower | 1.411 | 1.411 | 1.514 | +0.103 | +0.103 |
| af_yaw45_share | lower | 0.199 | 0.205 | 0.298 | +0.093 | +0.099 |
| af_yaw30_share | lower | 0.199 | 0.205 | 0.298 | +0.093 | +0.099 |
| af_yaw_flips | lower | 14 | 14 | 17 | +3 | +3 |
| af_wrong_yaw_episodes | lower | 9 | 9 | 11 | +2 | +2 |
| af_wrong_yaw_images | lower | 269 | 276 | 402 | +126 | +133 |
| af_wrong_yaw_longest | lower | 135 | 135 | 139 | +4 | +4 |
| af_wrong_yaw_objects | lower | 6 | 6 | 6 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.266 | 0.266 | 0.266 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.540 | 0.540 | 0.540 | = | +0.000 |
| time_official_s |  | 54.290 | 12.920 | 11.420 | -1.500 | -42.870 |
| time_all_frames_s |  | 53.860 | 13.200 | 11.480 | -1.720 | -42.380 |
| time_step_p50_ms |  | 355.8 | 57.090 | 48.240 | -8.850 | -307.510 |
| time_step_p95_ms |  | 637.5 | 252.6 | 212.2 | -40.350 | -425.240 |
| time_step_max_ms |  | 787.8 | 350.6 | 331.1 | -19.440 | -456.720 |

## noise_s1: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.129 | 0.128 | 0.125 | -0.003 | -0.004 |
| off_pos_median | lower | 0.089 | 0.081 | 0.080 | -0.002 | -0.009 |
| off_pos_p95 | lower | 0.355 | 0.353 | 0.354 | +0.001 | -0.001 |
| off_within_10cm | higher | 0.543 | 0.547 | 0.555 | +0.008 | +0.012 |
| off_within_25cm | higher | 0.809 | 0.812 | 0.820 | +0.008 | +0.012 |
| off_pos_mean_pallet | lower | 0.121 | 0.117 | 0.111 | -0.006 | -0.010 |
| off_pos_mean_container | lower | 0.126 | 0.126 | 0.126 | -0.000 | +0.000 |
| off_pos_mean_case | lower | 0.057 | 0.058 | 0.058 | = | +0.001 |
| off_pos_mean_drum | lower | 0.116 | 0.116 | 0.116 | = | +0.000 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | = | +0.000 |
| off_yaw_mean | lower | 0.296 | 0.297 | 0.289 | -0.009 | -0.007 |
| off_yaw_median | lower | 0.111 | 0.111 | 0.099 | -0.012 | -0.012 |
| off_yaw_p95 | lower | 1.384 | 1.383 | 1.384 | +0.001 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.058 | 0.056 | 0.055 | -0.001 | -0.002 |
| off_mem_pos_p95 | lower | 0.347 | 0.347 | 0.347 | = | -0.000 |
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
| af_pos_mean | lower | 0.103 | 0.102 | 0.099 | -0.002 | -0.004 |
| af_pos_p95 | lower | 0.351 | 0.353 | 0.353 | = | +0.002 |
| af_pos_observed_mean | lower | 0.123 | 0.121 | 0.118 | -0.003 | -0.004 |
| af_pos_remembered_mean | lower | 0.087 | 0.086 | 0.085 | -0.002 | -0.003 |
| af_yaw_mean | lower | 0.281 | 0.283 | 0.276 | -0.007 | -0.005 |
| af_yaw_p95 | lower | 1.384 | 1.383 | 1.385 | +0.001 | +0.000 |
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
| time_official_s |  | 53.490 | 12.980 | 9.880 | -3.100 | -43.610 |
| time_all_frames_s |  | 54.350 | 12.430 | 10.680 | -1.750 | -43.670 |
| time_step_p50_ms |  | 339.0 | 57.930 | 45.970 | -11.960 | -293.060 |
| time_step_p95_ms |  | 640.7 | 220.8 | 188.8 | -32.010 | -451.970 |
| time_step_max_ms |  | 1010.8 | 430.8 | 487.3 | +56.440 | -523.570 |

## noise_s2: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.144 | 0.143 | 0.142 | -0.001 | -0.002 |
| off_pos_median | lower | 0.099 | 0.096 | 0.097 | +0.001 | -0.002 |
| off_pos_p95 | lower | 0.371 | 0.372 | 0.372 | = | +0.001 |
| off_within_10cm | higher | 0.502 | 0.510 | 0.506 | -0.004 | +0.004 |
| off_within_25cm | higher | 0.796 | 0.796 | 0.800 | +0.004 | +0.004 |
| off_pos_mean_pallet | lower | 0.156 | 0.154 | 0.150 | -0.003 | -0.005 |
| off_pos_mean_container | lower | 0.122 | 0.122 | 0.122 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.084 | 0.084 | 0.096 | +0.012 | +0.012 |
| off_pos_mean_drum | lower | 0.101 | 0.101 | 0.101 | = | -0.000 |
| off_pos_mean_person | lower | 0.256 | 0.256 | 0.256 | = | -0.000 |
| off_yaw_mean | lower | 0.317 | 0.322 | 0.317 | -0.004 | +0.000 |
| off_yaw_median | lower | 0.095 | 0.094 | 0.093 | -0.001 | -0.002 |
| off_yaw_p95 | lower | 1.401 | 1.401 | 1.401 | +0.000 | +0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.074 | 0.071 | 0.122 | +0.051 | +0.048 |
| off_mem_pos_p95 | lower | 0.327 | 0.321 | 0.325 | +0.004 | -0.003 |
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
| af_pos_mean | lower | 0.116 | 0.115 | 0.129 | +0.014 | +0.013 |
| af_pos_p95 | lower | 0.349 | 0.336 | 0.338 | +0.001 | -0.012 |
| af_pos_observed_mean | lower | 0.135 | 0.135 | 0.134 | -0.001 | -0.002 |
| af_pos_remembered_mean | lower | 0.102 | 0.101 | 0.126 | +0.025 | +0.023 |
| af_yaw_mean | lower | 0.345 | 0.347 | 0.436 | +0.089 | +0.091 |
| af_yaw_p95 | lower | 1.497 | 1.497 | 1.497 | = | +0.000 |
| af_yaw45_share | lower | 0.182 | 0.183 | 0.282 | +0.099 | +0.101 |
| af_yaw30_share | lower | 0.182 | 0.183 | 0.282 | +0.099 | +0.101 |
| af_yaw_flips | lower | 10 | 10 | 9 | -1 | -1 |
| af_wrong_yaw_episodes | lower | 6 | 6 | 6 | = | = |
| af_wrong_yaw_images | lower | 245 | 247 | 381 | +134 | +136 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.256 | 0.256 | 0.256 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.644 | 0.644 | 0.644 | = | +0.000 |
| time_official_s |  | 53.610 | 11.250 | 9.910 | -1.340 | -43.700 |
| time_all_frames_s |  | 53.850 | 11.180 | 10.490 | -0.690 | -43.360 |
| time_step_p50_ms |  | 328.3 | 41.210 | 39.920 | -1.290 | -288.340 |
| time_step_p95_ms |  | 654.9 | 219.0 | 227.0 | +7.980 | -427.830 |
| time_step_max_ms |  | 1111.4 | 428.5 | 444.8 | +16.310 | -666.600 |

## noise_s3: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 252 | 252 | 252 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | = | -0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | = | -0.000 |
| off_pos_mean | lower | 0.148 | 0.142 | 0.141 | -0.001 | -0.006 |
| off_pos_median | lower | 0.100 | 0.083 | 0.083 | +0.000 | -0.017 |
| off_pos_p95 | lower | 0.368 | 0.378 | 0.378 | = | +0.010 |
| off_within_10cm | higher | 0.494 | 0.522 | 0.525 | +0.004 | +0.031 |
| off_within_25cm | higher | 0.749 | 0.765 | 0.765 | = | +0.016 |
| off_pos_mean_pallet | lower | 0.163 | 0.149 | 0.148 | -0.001 | -0.014 |
| off_pos_mean_container | lower | 0.114 | 0.113 | 0.113 | -0.000 | -0.001 |
| off_pos_mean_case | lower | 0.054 | 0.053 | 0.053 | = | -0.001 |
| off_pos_mean_drum | lower | 0.132 | 0.133 | 0.132 | -0.000 | +0.001 |
| off_pos_mean_person | lower | 0.267 | 0.267 | 0.267 | = | -0.000 |
| off_yaw_mean | lower | 0.447 | 0.435 | 0.449 | +0.014 | +0.002 |
| off_yaw_median | lower | 0.125 | 0.097 | 0.108 | +0.011 | -0.017 |
| off_yaw_p95 | lower | 1.426 | 1.426 | 1.445 | +0.019 | +0.019 |
| off_yaw_coverage | higher | 0.786 | 0.786 | 0.786 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.105 | 0.104 | 0.104 | -0.000 | -0.001 |
| off_mem_pos_p95 | lower | 0.295 | 0.290 | 0.281 | -0.009 | -0.014 |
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
| af_pos_mean | lower | 0.129 | 0.125 | 0.125 | -0.001 | -0.005 |
| af_pos_p95 | lower | 0.341 | 0.359 | 0.350 | -0.009 | +0.009 |
| af_pos_observed_mean | lower | 0.142 | 0.137 | 0.136 | -0.001 | -0.006 |
| af_pos_remembered_mean | lower | 0.119 | 0.117 | 0.116 | -0.001 | -0.003 |
| af_yaw_mean | lower | 0.548 | 0.541 | 0.553 | +0.013 | +0.005 |
| af_yaw_p95 | lower | 1.451 | 1.457 | 1.470 | +0.014 | +0.019 |
| af_yaw45_share | lower | 0.359 | 0.359 | 0.369 | +0.010 | +0.010 |
| af_yaw30_share | lower | 0.364 | 0.364 | 0.374 | +0.010 | +0.010 |
| af_yaw_flips | lower | 10 | 10 | 10 | = | = |
| af_wrong_yaw_episodes | lower | 7 | 7 | 7 | = | = |
| af_wrong_yaw_images | lower | 481 | 481 | 494 | +13 | +13 |
| af_wrong_yaw_longest | lower | 149 | 149 | 149 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.254 | 0.254 | 0.254 | = | -0.000 |
| af_person_within25_APPROX | higher | 0.516 | 0.516 | 0.516 | = | -0.000 |
| time_official_s |  | 54.070 | 11.610 | 11.330 | -0.280 | -42.740 |
| time_all_frames_s |  | 54.060 | 11.610 | 11.040 | -0.570 | -43.020 |
| time_step_p50_ms |  | 336.5 | 55.710 | 55.040 | -0.670 | -281.480 |
| time_step_p95_ms |  | 681.2 | 215.8 | 200.4 | -15.330 | -480.830 |
| time_step_max_ms |  | 943.2 | 323.6 | 322.9 | -0.660 | -620.300 |

## noise_s4: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 253 | 253 | 253 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | = | -0.000 |
| off_pos_mean | lower | 0.176 | 0.179 | 0.178 | -0.001 | +0.002 |
| off_pos_median | lower | 0.118 | 0.118 | 0.118 | = | +0.000 |
| off_pos_p95 | lower | 0.564 | 0.564 | 0.564 | = | +0.000 |
| off_within_10cm | higher | 0.469 | 0.473 | 0.473 | = | +0.004 |
| off_within_25cm | higher | 0.742 | 0.742 | 0.742 | = | +0.000 |
| off_pos_mean_pallet | lower | 0.205 | 0.206 | 0.205 | -0.001 | +0.001 |
| off_pos_mean_container | lower | 0.128 | 0.135 | 0.134 | -0.001 | +0.006 |
| off_pos_mean_case | lower | 0.068 | 0.058 | 0.058 | +0.001 | -0.009 |
| off_pos_mean_drum | lower | 0.156 | 0.157 | 0.157 | +0.000 | +0.001 |
| off_pos_mean_person | lower | 0.298 | 0.298 | 0.298 | = | +0.000 |
| off_yaw_mean | lower | 0.416 | 0.393 | 0.353 | -0.040 | -0.063 |
| off_yaw_median | lower | 0.129 | 0.113 | 0.098 | -0.016 | -0.032 |
| off_yaw_p95 | lower | 1.472 | 1.391 | 1.387 | -0.005 | -0.085 |
| off_yaw_coverage | higher | 0.783 | 0.783 | 0.783 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.153 | 0.106 | 0.106 | = | -0.046 |
| off_mem_pos_p95 | lower | 0.309 | 0.309 | 0.309 | = | +0.000 |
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
| af_pos_mean | lower | 0.161 | 0.149 | 0.149 | -0.000 | -0.012 |
| af_pos_p95 | lower | 0.470 | 0.462 | 0.462 | = | -0.008 |
| af_pos_observed_mean | lower | 0.160 | 0.162 | 0.162 | -0.001 | +0.001 |
| af_pos_remembered_mean | lower | 0.161 | 0.139 | 0.139 | -0.000 | -0.022 |
| af_yaw_mean | lower | 0.497 | 0.347 | 0.322 | -0.026 | -0.176 |
| af_yaw_p95 | lower | 1.501 | 1.386 | 1.386 | = | -0.115 |
| af_yaw45_share | lower | 0.333 | 0.196 | 0.177 | -0.019 | -0.156 |
| af_yaw30_share | lower | 0.333 | 0.196 | 0.177 | -0.019 | -0.156 |
| af_yaw_flips | lower | 14 | 10 | 9 | -1 | -5 |
| af_wrong_yaw_episodes | lower | 9 | 7 | 6 | -1 | -3 |
| af_wrong_yaw_images | lower | 445 | 262 | 236 | -26 | -209 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 6 | 5 | 5 | = | -1 |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 2 | 2 | 2 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.279 | 0.279 | 0.279 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.629 | 0.629 | 0.629 | = | +0.000 |
| time_official_s |  | 52.280 | 11.070 | 10.610 | -0.460 | -41.670 |
| time_all_frames_s |  | 53.720 | 12.190 | 10.730 | -1.460 | -42.990 |
| time_step_p50_ms |  | 343.2 | 56.330 | 49.820 | -6.510 | -293.350 |
| time_step_p95_ms |  | 682.8 | 216.0 | 200.7 | -15.340 | -482.080 |
| time_step_max_ms |  | 936.2 | 357.5 | 375.5 | +18.010 | -560.750 |

## noise_s5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.136 | 0.141 | 0.139 | -0.002 | +0.003 |
| off_pos_median | lower | 0.114 | 0.120 | 0.117 | -0.003 | +0.003 |
| off_pos_p95 | lower | 0.327 | 0.322 | 0.322 | = | -0.005 |
| off_within_10cm | higher | 0.453 | 0.406 | 0.430 | +0.024 | -0.023 |
| off_within_25cm | higher | 0.844 | 0.840 | 0.840 | = | -0.004 |
| off_pos_mean_pallet | lower | 0.120 | 0.124 | 0.121 | -0.003 | +0.001 |
| off_pos_mean_container | lower | 0.129 | 0.141 | 0.137 | -0.004 | +0.008 |
| off_pos_mean_case | lower | 0.059 | 0.060 | 0.059 | -0.001 | +0.000 |
| off_pos_mean_drum | lower | 0.177 | 0.178 | 0.178 | = | +0.000 |
| off_pos_mean_person | lower | 0.219 | 0.219 | 0.219 | = | -0.000 |
| off_yaw_mean | lower | 0.293 | 0.298 | 0.287 | -0.011 | -0.006 |
| off_yaw_median | lower | 0.121 | 0.128 | 0.126 | -0.002 | +0.005 |
| off_yaw_p95 | lower | 1.417 | 1.386 | 1.385 | -0.001 | -0.031 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.101 | 0.100 | 0.101 | +0.001 | +0.000 |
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
| af_pos_mean | lower | 0.124 | 0.128 | 0.126 | -0.002 | +0.003 |
| af_pos_p95 | lower | 0.388 | 0.388 | 0.388 | = | +0.000 |
| af_pos_observed_mean | lower | 0.134 | 0.140 | 0.137 | -0.002 | +0.003 |
| af_pos_remembered_mean | lower | 0.116 | 0.119 | 0.118 | -0.001 | +0.002 |
| af_yaw_mean | lower | 0.284 | 0.289 | 0.279 | -0.010 | -0.006 |
| af_yaw_p95 | lower | 1.415 | 1.386 | 1.385 | -0.001 | -0.030 |
| af_yaw45_share | lower | 0.132 | 0.138 | 0.132 | -0.006 | +0.000 |
| af_yaw30_share | lower | 0.139 | 0.145 | 0.139 | -0.006 | -0.000 |
| af_yaw_flips | lower | 14 | 12 | 12 | = | -2 |
| af_wrong_yaw_episodes | lower | 8 | 7 | 7 | = | -1 |
| af_wrong_yaw_images | lower | 177 | 185 | 177 | -8 | = |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 1 | 1 | 1 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.217 | 0.217 | 0.217 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.733 | 0.733 | 0.733 | = | -0.000 |
| time_official_s |  | 51.370 | 11.570 | 9.960 | -1.610 | -41.410 |
| time_all_frames_s |  | 50.550 | 11.920 | 9.890 | -2.030 | -40.660 |
| time_step_p50_ms |  | 309.4 | 57.350 | 39.560 | -17.790 | -269.820 |
| time_step_p95_ms |  | 651.8 | 216.7 | 180.2 | -36.510 | -471.630 |
| time_step_max_ms |  | 1065.6 | 408.4 | 452.7 | +44.320 | -612.840 |

## no_bottom_bias: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | = | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | = | +0.000 |
| off_pos_mean | lower | 0.223 | 0.223 | 0.223 | = | -0.000 |
| off_pos_median | lower | 0.225 | 0.226 | 0.226 | = | +0.001 |
| off_pos_p95 | lower | 0.485 | 0.490 | 0.490 | = | +0.005 |
| off_within_10cm | higher | 0.297 | 0.293 | 0.297 | +0.004 | +0.000 |
| off_within_25cm | higher | 0.582 | 0.586 | 0.586 | = | +0.004 |
| off_pos_mean_pallet | lower | 0.232 | 0.231 | 0.232 | +0.001 | +0.001 |
| off_pos_mean_container | lower | 0.201 | 0.202 | 0.200 | -0.002 | -0.001 |
| off_pos_mean_case | lower | 0.043 | 0.040 | 0.038 | -0.001 | -0.005 |
| off_pos_mean_drum | lower | 0.312 | 0.313 | 0.314 | +0.001 | +0.002 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | = | +0.000 |
| off_yaw_mean | lower | 0.310 | 0.325 | 0.326 | +0.001 | +0.015 |
| off_yaw_median | lower | 0.120 | 0.121 | 0.121 | +0.001 | +0.001 |
| off_yaw_p95 | lower | 1.475 | 1.472 | 1.475 | +0.003 | +0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | = | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.086 | 0.088 | 0.088 | -0.000 | +0.002 |
| off_mem_pos_p95 | lower | 0.376 | 0.391 | 0.386 | -0.005 | +0.010 |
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
| af_pos_mean | lower | 0.187 | 0.187 | 0.187 | -0.000 | -0.000 |
| af_pos_p95 | lower | 0.476 | 0.470 | 0.470 | = | -0.007 |
| af_pos_observed_mean | lower | 0.230 | 0.229 | 0.229 | -0.000 | -0.001 |
| af_pos_remembered_mean | lower | 0.120 | 0.121 | 0.121 | -0.000 | +0.001 |
| af_yaw_mean | lower | 0.287 | 0.288 | 0.291 | +0.003 | +0.004 |
| af_yaw_p95 | lower | 1.465 | 1.454 | 1.454 | -0.000 | -0.011 |
| af_yaw45_share | lower | 0.125 | 0.125 | 0.127 | +0.002 | +0.002 |
| af_yaw30_share | lower | 0.126 | 0.125 | 0.127 | +0.002 | +0.001 |
| af_yaw_flips | lower | 9 | 9 | 7 | -2 | -2 |
| af_wrong_yaw_episodes | lower | 5 | 5 | 4 | -1 | -1 |
| af_wrong_yaw_images | lower | 169 | 169 | 172 | +3 | +3 |
| af_wrong_yaw_longest | lower | 121 | 121 | 121 | = | = |
| af_wrong_yaw_objects | lower | 3 | 3 | 3 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.244 | 0.244 | 0.244 | = | +0.000 |
| af_person_within25_APPROX | higher | 0.533 | 0.533 | 0.533 | = | -0.000 |
| time_official_s |  | 80.280 | 16.200 | 15.630 | -0.570 | -64.650 |
| time_all_frames_s |  | 79.450 | 16.360 | 15.370 | -0.990 | -64.080 |
| time_step_p50_ms |  | 511.9 | 81.440 | 66.880 | -14.560 | -445.020 |
| time_step_p95_ms |  | 841.1 | 280.5 | 275.7 | -4.860 | -565.410 |
| time_step_max_ms |  | 1318.2 | 598.7 | 572.7 | -25.950 | -745.480 |

