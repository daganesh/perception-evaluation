# it070_rt_path_selection vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: When a static track is confident, most of the fitting the default does on a new box is not needed: extra starts are 64% of optimiser runs and the previous estimate wins 99% of fits past 6 boxes. Choosing per track and image between no refit, a refit from the previous estimate and the full multi-start removes at least half of the residual evaluations at a cost of at most 5 mm of mean position error and one point of wrong-yaw share.
- Expected effect: Residual evaluations per step fall to between a third and a half of it001's. Position and yaw within the tolerances of RA2-RA6. 10 Hz is not expected to be reached by path selection alone.
- Code: f59596ca90ca; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `rt` "<absent>" -> {"enabled": true, "skip_min_hits": 20, "skip_innovation": 2.0, "skip_max_run": 4, "explore_innovation": 4.0, "explore_bearing_deg": 10.0, "explore_range_ratio": 1.25, "explore_max_boxes": 20, "settled_gap": 1.0, "same_minimum_m": 0.05, "same_minimum_deg": 10.0}

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| RA2 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.140 vs parent 0.141 |
| RA3 | True | Static position mean (all images) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.118 vs parent 0.121 |
| RA4 | True | Wrong-yaw share (all images, over 45 deg) not worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.177 vs parent 0.183 |
| RA5 | True | In-view yaw error mean (official) not worse by more than 0.02 rad on the mean over the 11 dev variants. | mean over 11: 0.327 vs parent 0.322 |
| RA6 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | later_start_a/row_5 yaw +18 pos +0.018; noise_s0/side_3 yaw +12 pos +0.006; noise_s4/back_2 yaw +37 pos +0.005 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| RR1 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.140 vs parent 0.141 |
| RR2 | False | Wrong-yaw share worse by more than 0.02 on the mean over the 11 dev variants. | mean over 11: 0.177 vs parent 0.183 |

## Guardrail regressions (detection, memory, ids)

None.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (+0.000 / +0.000) | 0.326 (-0.004 / -0.004) | 0.231 (-0.007 / -0.007) | 0.091 (-0.001 / -0.001) | 0.109 (-0.007 / -0.007) | 17 (-8 / -8) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 35.940 (-38.870 / -38.870) |
| loop | 0.099 (+0.002 / +0.002) | 0.317 (+0.001 / +0.001) | 0.228 (-0.023 / -0.023) | 0.072 (+0.001 / +0.001) | 0.110 (-0.004 / -0.004) | 17 (-8 / -8) | 163 (-6 / -6) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 65.220 (-116.160 / -116.160) |
| speed_1p5 | 0.135 (-0.006 / -0.006) | 0.432 (-0.001 / -0.001) | 0.275 (-0.010 / -0.010) | 0.117 (-0.004 / -0.004) | 0.128 (+0.003 / +0.003) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 23.000 (-24.830 / -24.830) |
| later_start_a | 0.113 (+0.002 / +0.002) | 0.290 (+0.002 / +0.002) | 0.325 (+0.033 / +0.033) | 0.116 (+0.001 / +0.001) | 0.210 (+0.023 / +0.023) | 5 (-2 / -2) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 21.480 (-28.220 / -28.220) |
| noise_s0 | 0.130 (-0.005 / -0.005) | 0.377 (-0.001 / -0.001) | 0.393 (-0.006 / -0.006) | 0.102 (-0.004 / -0.004) | 0.205 (+0.005 / +0.005) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 27.170 (-27.120 / -27.120) |
| noise_s1 | 0.127 (-0.002 / -0.002) | 0.351 (-0.004 / -0.004) | 0.296 (-0.000 / -0.000) | 0.101 (-0.002 / -0.002) | 0.138 (+0.000 / +0.000) | 7 (+2 / +2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 27.640 (-25.850 / -25.850) |
| noise_s2 | 0.143 (-0.000 / -0.000) | 0.378 (+0.007 / +0.007) | 0.322 (+0.005 / +0.005) | 0.116 (-0.001 / -0.001) | 0.183 (+0.001 / +0.001) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 26.400 (-27.210 / -27.210) |
| noise_s3 | 0.142 (-0.006 / -0.006) | 0.369 (+0.000 / +0.000) | 0.436 (-0.010 / -0.010) | 0.123 (-0.006 / -0.006) | 0.359 (-0.000 / -0.000) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 26.520 (-27.550 / -27.550) |
| noise_s4 | 0.178 (+0.001 / +0.001) | 0.564 (+0.000 / +0.000) | 0.477 (+0.061 / +0.061) | 0.148 (-0.013 / -0.013) | 0.241 (-0.092 / -0.092) | 8 (-6 / -6) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 27.520 (-24.760 / -24.760) |
| noise_s5 | 0.141 (+0.005 / +0.005) | 0.324 (-0.003 / -0.003) | 0.300 (+0.007 / +0.007) | 0.128 (+0.004 / +0.004) | 0.138 (+0.006 / +0.006) | 12 (-2 / -2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 25.650 (-25.720 / -25.720) |
| no_bottom_bias | 0.223 (-0.000 / -0.000) | 0.490 (+0.005 / +0.005) | 0.318 (+0.008 / +0.008) | 0.187 (-0.000 / -0.000) | 0.124 (-0.001 / -0.001) | 9 (= / =) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 34.060 (-46.220 / -46.220) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 2.920

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.113
- loop: off_pos_mean 0.097 -> 0.099
- loop: off_pos_p95 0.316 -> 0.317
- loop: af_pos_mean 0.071 -> 0.072
- speed_1p5: af_yaw45_share 0.124 -> 0.128
- later_start_a: off_pos_mean 0.112 -> 0.113
- later_start_a: off_pos_p95 0.288 -> 0.290
- later_start_a: off_yaw_mean 0.292 -> 0.325
- later_start_a: af_pos_mean 0.115 -> 0.116
- later_start_a: af_yaw45_share 0.188 -> 0.210
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: af_yaw45_share 0.199 -> 0.205
- noise_s1: af_yaw45_share 0.138 -> 0.138
- noise_s1: af_yaw_flips 5 -> 7
- noise_s2: off_pos_p95 0.371 -> 0.378
- noise_s2: off_yaw_mean 0.317 -> 0.322
- noise_s2: af_yaw45_share 0.182 -> 0.183
- noise_s3: off_pos_p95 0.368 -> 0.369
- noise_s4: off_pos_mean 0.176 -> 0.178
- noise_s4: off_pos_p95 0.564 -> 0.564
- noise_s4: off_yaw_mean 0.416 -> 0.477
- noise_s5: off_pos_mean 0.136 -> 0.141
- noise_s5: off_yaw_mean 0.293 -> 0.300
- noise_s5: af_pos_mean 0.124 -> 0.128
- noise_s5: af_yaw45_share 0.132 -> 0.138
- no_bottom_bias: off_pos_p95 0.485 -> 0.490
- no_bottom_bias: off_yaw_mean 0.310 -> 0.318

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 93 | 3 -> 3 | 0.210 -> 0.207 |
| identity | row_6 | 16 -> 13 | 12 -> 6 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_5 | 249 -> 243 | 3 -> 3 | 0.175 -> 0.174 |
| loop | row_6 | 16 -> 13 | 12 -> 6 | 0.113 -> 0.135 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.216 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.100 |
| noise_s0 | side_3 | 16 -> 28 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.103 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.170 |
| noise_s4 | back_2 | 84 -> 121 | 2 -> 1 | 0.083 -> 0.088 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.049 |
| noise_s4 | row_6 | 9 -> 15 | 6 -> 2 | 0.363 -> 0.364 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.073 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.068 -> 0.100 |
| noise_s5 | row_6 | 5 -> 5 | 4 -> 2 | 0.136 -> 0.136 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 93 | 3 -> 3 | 0.210 -> 0.207 |
| identity | row_6 | 16 -> 13 | 12 -> 6 | 0.173 -> 0.172 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_5 | 249 -> 243 | 3 -> 3 | 0.175 -> 0.174 |
| loop | row_6 | 16 -> 13 | 12 -> 6 | 0.113 -> 0.135 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.216 |
| noise_s0 | back_2 | 64 -> 54 | 1 -> 1 | 0.055 -> 0.056 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.100 |
| noise_s0 | side_3 | 16 -> 28 | 5 -> 5 | 0.064 -> 0.070 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.103 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.170 |
| noise_s4 | back_2 | 84 -> 121 | 2 -> 1 | 0.083 -> 0.088 |
| noise_s4 | row_2 | 6 -> 11 | 1 -> 1 | 0.046 -> 0.049 |
| noise_s4 | row_6 | 9 -> 15 | 6 -> 2 | 0.363 -> 0.364 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.045 |
| noise_s4 | side_3 | 56 -> 25 | 4 -> 4 | 0.064 -> 0.073 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 4 | 0.068 -> 0.100 |
| noise_s5 | row_6 | 5 -> 5 | 4 -> 2 | 0.136 -> 0.136 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), row_6 7.4-7.5 s (2), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.8-15.0 s (13). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), row_5 3.0-10.9 s (80), row_6 5.6-6.4 s (9), row_6 7.4-7.5 s (2), side_3 7.5-8.0 s (6), row_6 7.7-7.8 s (2), side_3 13.1-13.4 s (4), row_5 13.8-30.0 s (163). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.7 s (6), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), side_3 8.6-8.9 s (4). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.6 s (5), row_5 1.6-15.0 s (135), row_6 4.1-8.6 s (46), side_3 5.3-6.5 s (13), side_3 6.7-7.9 s (13), back_2 9.7-15.0 s (54). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), side_3 12.7-14.2 s (16). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.5 s (9). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), back_2 3.0-15.0 s (121), row_2 5.0-6.0 s (11), row_6 5.6-7.0 s (15), side_3 11.5-11.8 s (4), side_3 12.9-14.9 s (21). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.9 s (12), row_6 5.3-5.7 s (5), side_3 7.6-7.6 s (1), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 4.0-4.1 s (2), row_6 4.5-8.0 s (36), row_6 8.2-8.6 s (5). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

4 jobs on 4 CPUs; load average start [1.91, 3.16, 2.35], end [3.03, 3.36, 2.6].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 35.940 | 35.840 | 192.7 | 561.5 | 1171.7 | 74.810 |
| loop | 65.220 | 65.930 | 182.4 | 488.7 | 1136.2 | 181.4 |
| speed_1p5 | 23.000 | 23.420 | 162.3 | 710.0 | 1117.5 | 47.830 |
| later_start_a | 21.480 | 21.430 | 144.9 | 506.0 | 1419.0 | 49.700 |
| noise_s0 | 27.170 | 27.510 | 122.0 | 479.9 | 821.3 | 54.290 |
| noise_s1 | 27.640 | 27.670 | 138.0 | 473.7 | 1057.9 | 53.490 |
| noise_s2 | 26.400 | 26.180 | 119.3 | 617.4 | 1101.2 | 53.610 |
| noise_s3 | 26.520 | 26.460 | 132.4 | 455.1 | 764.3 | 54.070 |
| noise_s4 | 27.520 | 27.750 | 130.1 | 431.1 | 868.2 | 52.280 |
| noise_s5 | 25.650 | 24.970 | 130.7 | 383.1 | 949.2 | 51.370 |
| no_bottom_bias | 34.060 | 32.580 | 159.4 | 577.3 | 1336.9 | 80.280 |

## identity: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | +0.000 | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.113 | 0.113 | 0.113 | +0.000 | +0.000 |
| off_pos_median | lower | 0.073 | 0.073 | 0.072 | -0.001 | -0.001 |
| off_pos_p95 | lower | 0.330 | 0.330 | 0.326 | -0.004 | -0.004 |
| off_within_10cm | higher | 0.609 | 0.609 | 0.602 | -0.008 | -0.008 |
| off_within_25cm | higher | 0.867 | 0.867 | 0.871 | +0.004 | +0.004 |
| off_pos_mean_pallet | lower | 0.116 | 0.116 | 0.115 | -0.001 | -0.001 |
| off_pos_mean_container | lower | 0.094 | 0.094 | 0.095 | +0.000 | +0.000 |
| off_pos_mean_case | lower | 0.051 | 0.051 | 0.053 | +0.002 | +0.002 |
| off_pos_mean_drum | lower | 0.089 | 0.089 | 0.090 | +0.001 | +0.001 |
| off_pos_mean_person | lower | 0.232 | 0.232 | 0.232 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.239 | 0.239 | 0.231 | -0.007 | -0.007 |
| off_yaw_median | lower | 0.087 | 0.087 | 0.087 | -0.001 | -0.001 |
| off_yaw_p95 | lower | 1.408 | 1.408 | 1.406 | -0.002 | -0.002 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.055 | 0.055 | 0.053 | -0.002 | -0.002 |
| off_mem_pos_p95 | lower | 0.288 | 0.288 | 0.288 | +0.000 | +0.000 |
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
| af_pos_mean | lower | 0.092 | 0.092 | 0.091 | -0.001 | -0.001 |
| af_pos_p95 | lower | 0.316 | 0.316 | 0.309 | -0.006 | -0.006 |
| af_pos_observed_mean | lower | 0.107 | 0.107 | 0.106 | -0.000 | -0.000 |
| af_pos_remembered_mean | lower | 0.069 | 0.069 | 0.068 | -0.001 | -0.001 |
| af_yaw_mean | lower | 0.240 | 0.240 | 0.230 | -0.010 | -0.010 |
| af_yaw_p95 | lower | 1.411 | 1.411 | 1.401 | -0.010 | -0.010 |
| af_yaw45_share | lower | 0.117 | 0.117 | 0.109 | -0.007 | -0.007 |
| af_yaw30_share | lower | 0.117 | 0.117 | 0.109 | -0.007 | -0.007 |
| af_yaw_flips | lower | 25 | 25 | 17 | -8 | -8 |
| af_wrong_yaw_episodes | lower | 13 | 13 | 9 | -4 | -4 |
| af_wrong_yaw_images | lower | 158 | 158 | 148 | -10 | -10 |
| af_wrong_yaw_longest | lower | 80 | 80 | 80 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 4 | -1 | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.230 | 0.230 | 0.230 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.609 | 0.609 | 0.609 | +0.000 | +0.000 |
| time_official_s |  | 74.810 | 74.810 | 35.940 | -38.870 | -38.870 |
| time_all_frames_s |  | 75.560 | 75.560 | 35.840 | -39.720 | -39.720 |
| time_step_p50_ms |  | 496.7 | 496.7 | 192.7 | -304.040 | -304.040 |
| time_step_p95_ms |  | 806.1 | 806.1 | 561.5 | -244.630 | -244.630 |
| time_step_max_ms |  | 1311.0 | 1311.0 | 1171.7 | -139.280 | -139.280 |

## loop: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 505 | 505 | 505 | = | = |
| off_in_view_due |  | 506 | 506 | 506 | = | = |
| off_recall | higher | 0.998 | 0.998 | 0.998 | -0.000 | -0.000 |
| off_fp | lower | 6 | 6 | 6 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.097 | 0.097 | 0.099 | +0.002 | +0.002 |
| off_pos_median | lower | 0.056 | 0.056 | 0.060 | +0.004 | +0.004 |
| off_pos_p95 | lower | 0.316 | 0.316 | 0.317 | +0.001 | +0.001 |
| off_within_10cm | higher | 0.670 | 0.670 | 0.654 | -0.016 | -0.016 |
| off_within_25cm | higher | 0.901 | 0.901 | 0.903 | +0.002 | +0.002 |
| off_pos_mean_pallet | lower | 0.095 | 0.095 | 0.098 | +0.004 | +0.004 |
| off_pos_mean_container | lower | 0.079 | 0.079 | 0.079 | +0.000 | +0.000 |
| off_pos_mean_case | lower | 0.032 | 0.032 | 0.034 | +0.003 | +0.003 |
| off_pos_mean_drum | lower | 0.058 | 0.058 | 0.059 | +0.001 | +0.001 |
| off_pos_mean_person | lower | 0.271 | 0.271 | 0.271 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.251 | 0.251 | 0.228 | -0.023 | -0.023 |
| off_yaw_median | lower | 0.113 | 0.113 | 0.088 | -0.025 | -0.025 |
| off_yaw_p95 | lower | 1.423 | 1.423 | 1.417 | -0.005 | -0.005 |
| off_yaw_coverage | higher | 0.782 | 0.782 | 0.782 | +0.000 | +0.000 |
| off_mem_found | higher | 213 | 213 | 213 | = | = |
| off_mem_due |  | 213 | 213 | 213 | = | = |
| off_mem_pos_mean | lower | 0.045 | 0.045 | 0.044 | -0.001 | -0.001 |
| off_mem_pos_p95 | lower | 0.138 | 0.138 | 0.138 | +0.000 | +0.000 |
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
| af_pos_mean | lower | 0.071 | 0.071 | 0.072 | +0.001 | +0.001 |
| af_pos_p95 | lower | 0.237 | 0.237 | 0.235 | -0.002 | -0.002 |
| af_pos_observed_mean | lower | 0.083 | 0.083 | 0.085 | +0.002 | +0.002 |
| af_pos_remembered_mean | lower | 0.053 | 0.053 | 0.053 | -0.000 | -0.000 |
| af_yaw_mean | lower | 0.246 | 0.246 | 0.225 | -0.021 | -0.021 |
| af_yaw_p95 | lower | 1.415 | 1.415 | 1.411 | -0.003 | -0.003 |
| af_yaw45_share | lower | 0.114 | 0.114 | 0.110 | -0.004 | -0.004 |
| af_yaw30_share | lower | 0.114 | 0.114 | 0.110 | -0.004 | -0.004 |
| af_yaw_flips | lower | 25 | 25 | 17 | -8 | -8 |
| af_wrong_yaw_episodes | lower | 13 | 13 | 9 | -4 | -4 |
| af_wrong_yaw_images | lower | 308 | 308 | 298 | -10 | -10 |
| af_wrong_yaw_longest | lower | 169 | 169 | 163 | -6 | -6 |
| af_wrong_yaw_objects | lower | 5 | 5 | 4 | -1 | -1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 17 | 17 | 17 | = | = |
| af_person_extra_episodes | lower | 3 | 3 | 3 | = | = |
| af_person_pos_mean_APPROX | lower | 0.262 | 0.262 | 0.263 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.475 | 0.475 | 0.475 | -0.000 | -0.000 |
| time_official_s |  | 181.4 | 181.4 | 65.220 | -116.160 | -116.160 |
| time_all_frames_s |  | 186.8 | 186.8 | 65.930 | -120.870 | -120.870 |
| time_step_p50_ms |  | 577.4 | 577.4 | 182.4 | -394.970 | -394.970 |
| time_step_p95_ms |  | 1131.7 | 1131.7 | 488.7 | -642.990 | -642.990 |
| time_step_max_ms |  | 1433.0 | 1433.0 | 1136.2 | -296.860 | -296.860 |

## speed_1p5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | +0.000 | +0.000 |
| off_fp | lower | 2 | 2 | 2 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.026 | 0.026 | 0.026 | -0.000 | -0.000 |
| off_pos_mean | lower | 0.140 | 0.140 | 0.135 | -0.006 | -0.006 |
| off_pos_median | lower | 0.104 | 0.104 | 0.090 | -0.015 | -0.015 |
| off_pos_p95 | lower | 0.434 | 0.434 | 0.432 | -0.001 | -0.001 |
| off_within_10cm | higher | 0.480 | 0.480 | 0.531 | +0.051 | +0.051 |
| off_within_25cm | higher | 0.836 | 0.836 | 0.836 | -0.000 | -0.000 |
| off_pos_mean_pallet | lower | 0.170 | 0.170 | 0.157 | -0.013 | -0.013 |
| off_pos_mean_container | lower | 0.097 | 0.097 | 0.097 | +0.000 | +0.000 |
| off_pos_mean_case | lower | 0.063 | 0.063 | 0.064 | +0.001 | +0.001 |
| off_pos_mean_drum | lower | 0.109 | 0.109 | 0.108 | -0.001 | -0.001 |
| off_pos_mean_person | lower | 0.238 | 0.238 | 0.238 | -0.000 | -0.000 |
| off_yaw_mean | lower | 0.285 | 0.285 | 0.275 | -0.010 | -0.010 |
| off_yaw_median | lower | 0.135 | 0.135 | 0.115 | -0.020 | -0.020 |
| off_yaw_p95 | lower | 1.395 | 1.395 | 1.394 | -0.001 | -0.001 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.081 | 0.081 | 0.080 | -0.001 | -0.001 |
| off_mem_pos_p95 | lower | 0.293 | 0.293 | 0.293 | +0.000 | +0.000 |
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
| af_pos_mean | lower | 0.121 | 0.121 | 0.117 | -0.004 | -0.004 |
| af_pos_p95 | lower | 0.393 | 0.393 | 0.396 | +0.003 | +0.003 |
| af_pos_observed_mean | lower | 0.134 | 0.134 | 0.129 | -0.005 | -0.005 |
| af_pos_remembered_mean | lower | 0.099 | 0.099 | 0.097 | -0.003 | -0.003 |
| af_yaw_mean | lower | 0.264 | 0.264 | 0.257 | -0.007 | -0.007 |
| af_yaw_p95 | lower | 1.383 | 1.383 | 1.387 | +0.003 | +0.003 |
| af_yaw45_share | lower | 0.124 | 0.124 | 0.128 | +0.003 | +0.003 |
| af_yaw30_share | lower | 0.124 | 0.124 | 0.128 | +0.003 | +0.003 |
| af_yaw_flips | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_episodes | lower | 5 | 5 | 5 | = | = |
| af_wrong_yaw_images | lower | 112 | 112 | 115 | +3 | +3 |
| af_wrong_yaw_longest | lower | 99 | 99 | 99 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 8 | 8 | 8 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.220 | 0.220 | 0.220 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.613 | 0.613 | 0.613 | -0.000 | -0.000 |
| time_official_s |  | 47.830 | 47.830 | 23.000 | -24.830 | -24.830 |
| time_all_frames_s |  | 49.560 | 49.560 | 23.420 | -26.140 | -26.140 |
| time_step_p50_ms |  | 446.2 | 446.2 | 162.3 | -283.850 | -283.850 |
| time_step_p95_ms |  | 815.8 | 815.8 | 710.0 | -105.740 | -105.740 |
| time_step_max_ms |  | 1114.2 | 1114.2 | 1117.5 | +3.210 | +3.210 |

## later_start_a: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 164 | 164 | 164 | = | = |
| off_in_view_due |  | 165 | 165 | 165 | = | = |
| off_recall | higher | 0.994 | 0.994 | 0.994 | -0.000 | -0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.042 | 0.042 | 0.042 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.112 | 0.112 | 0.113 | +0.002 | +0.002 |
| off_pos_median | lower | 0.079 | 0.079 | 0.087 | +0.009 | +0.009 |
| off_pos_p95 | lower | 0.288 | 0.288 | 0.290 | +0.002 | +0.002 |
| off_within_10cm | higher | 0.594 | 0.594 | 0.576 | -0.018 | -0.018 |
| off_within_25cm | higher | 0.891 | 0.891 | 0.891 | -0.000 | -0.000 |
| off_pos_mean_pallet | lower | 0.118 | 0.118 | 0.116 | -0.002 | -0.002 |
| off_pos_mean_container | lower | 0.091 | 0.091 | 0.098 | +0.008 | +0.008 |
| off_pos_mean_case | lower | 0.130 | 0.130 | 0.130 | -0.000 | -0.000 |
| off_pos_mean_drum | lower | 0.078 | 0.078 | 0.078 | +0.000 | +0.000 |
| off_pos_mean_person | lower | 0.216 | 0.216 | 0.216 | -0.000 | -0.000 |
| off_yaw_mean | lower | 0.292 | 0.292 | 0.325 | +0.033 | +0.033 |
| off_yaw_median | lower | 0.114 | 0.114 | 0.106 | -0.008 | -0.008 |
| off_yaw_p95 | lower | 1.481 | 1.481 | 1.445 | -0.036 | -0.036 |
| off_yaw_coverage | higher | 0.768 | 0.768 | 0.768 | +0.000 | +0.000 |
| off_mem_found | higher | 64 | 64 | 64 | = | = |
| off_mem_due |  | 64 | 64 | 64 | = | = |
| off_mem_pos_mean | lower | 0.127 | 0.127 | 0.125 | -0.002 | -0.002 |
| off_mem_pos_p95 | lower | 0.297 | 0.297 | 0.297 | +0.000 | +0.000 |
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
| af_pos_mean | lower | 0.115 | 0.115 | 0.116 | +0.001 | +0.001 |
| af_pos_p95 | lower | 0.303 | 0.303 | 0.303 | +0.000 | +0.000 |
| af_pos_observed_mean | lower | 0.114 | 0.114 | 0.116 | +0.002 | +0.002 |
| af_pos_remembered_mean | lower | 0.117 | 0.117 | 0.116 | -0.001 | -0.001 |
| af_yaw_mean | lower | 0.383 | 0.383 | 0.405 | +0.022 | +0.022 |
| af_yaw_p95 | lower | 1.455 | 1.455 | 1.439 | -0.017 | -0.017 |
| af_yaw45_share | lower | 0.188 | 0.188 | 0.210 | +0.023 | +0.023 |
| af_yaw30_share | lower | 0.191 | 0.191 | 0.214 | +0.023 | +0.023 |
| af_yaw_flips | lower | 7 | 7 | 5 | -2 | -2 |
| af_wrong_yaw_episodes | lower | 5 | 5 | 4 | -1 | -1 |
| af_wrong_yaw_images | lower | 158 | 158 | 177 | +19 | +19 |
| af_wrong_yaw_longest | lower | 63 | 63 | 105 | +42 | +42 |
| af_wrong_yaw_objects | lower | 2 | 2 | 2 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.222 | 0.222 | 0.222 | -0.000 | -0.000 |
| af_person_within25_APPROX | higher | 0.724 | 0.724 | 0.724 | -0.000 | -0.000 |
| time_official_s |  | 49.700 | 49.700 | 21.480 | -28.220 | -28.220 |
| time_all_frames_s |  | 49.470 | 49.470 | 21.430 | -28.040 | -28.040 |
| time_step_p50_ms |  | 424.7 | 424.7 | 144.9 | -279.750 | -279.750 |
| time_step_p95_ms |  | 778.9 | 778.9 | 506.0 | -272.890 | -272.890 |
| time_step_max_ms |  | 1434.2 | 1434.2 | 1419.0 | -15.210 | -15.210 |

## noise_s0: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.134 | 0.134 | 0.130 | -0.005 | -0.005 |
| off_pos_median | lower | 0.104 | 0.104 | 0.091 | -0.013 | -0.013 |
| off_pos_p95 | lower | 0.377 | 0.377 | 0.377 | -0.001 | -0.001 |
| off_within_10cm | higher | 0.490 | 0.490 | 0.514 | +0.024 | +0.024 |
| off_within_25cm | higher | 0.875 | 0.875 | 0.882 | +0.008 | +0.008 |
| off_pos_mean_pallet | lower | 0.133 | 0.133 | 0.120 | -0.013 | -0.013 |
| off_pos_mean_container | lower | 0.112 | 0.112 | 0.113 | +0.001 | +0.001 |
| off_pos_mean_case | lower | 0.066 | 0.066 | 0.077 | +0.012 | +0.012 |
| off_pos_mean_drum | lower | 0.113 | 0.113 | 0.112 | -0.001 | -0.001 |
| off_pos_mean_person | lower | 0.290 | 0.290 | 0.290 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.399 | 0.399 | 0.393 | -0.006 | -0.006 |
| off_yaw_median | lower | 0.141 | 0.141 | 0.126 | -0.015 | -0.015 |
| off_yaw_p95 | lower | 1.412 | 1.412 | 1.411 | -0.000 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.067 | 0.067 | 0.063 | -0.004 | -0.004 |
| off_mem_pos_p95 | lower | 0.359 | 0.359 | 0.357 | -0.001 | -0.001 |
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
| af_pos_mean | lower | 0.107 | 0.107 | 0.102 | -0.004 | -0.004 |
| af_pos_p95 | lower | 0.359 | 0.359 | 0.358 | -0.001 | -0.001 |
| af_pos_observed_mean | lower | 0.122 | 0.122 | 0.118 | -0.005 | -0.005 |
| af_pos_remembered_mean | lower | 0.094 | 0.094 | 0.089 | -0.004 | -0.004 |
| af_yaw_mean | lower | 0.361 | 0.361 | 0.347 | -0.014 | -0.014 |
| af_yaw_p95 | lower | 1.411 | 1.411 | 1.411 | -0.000 | -0.000 |
| af_yaw45_share | lower | 0.199 | 0.199 | 0.205 | +0.005 | +0.005 |
| af_yaw30_share | lower | 0.199 | 0.199 | 0.207 | +0.007 | +0.007 |
| af_yaw_flips | lower | 14 | 14 | 14 | = | = |
| af_wrong_yaw_episodes | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_images | lower | 269 | 269 | 276 | +7 | +7 |
| af_wrong_yaw_longest | lower | 135 | 135 | 135 | = | = |
| af_wrong_yaw_objects | lower | 6 | 6 | 6 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.266 | 0.266 | 0.266 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.540 | 0.540 | 0.540 | +0.000 | +0.000 |
| time_official_s |  | 54.290 | 54.290 | 27.170 | -27.120 | -27.120 |
| time_all_frames_s |  | 53.860 | 53.860 | 27.510 | -26.350 | -26.350 |
| time_step_p50_ms |  | 355.8 | 355.8 | 122.0 | -233.700 | -233.700 |
| time_step_p95_ms |  | 637.5 | 637.5 | 479.9 | -157.590 | -157.590 |
| time_step_max_ms |  | 787.8 | 787.8 | 821.3 | +33.460 | +33.460 |

## noise_s1: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | +0.000 | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.129 | 0.129 | 0.127 | -0.002 | -0.002 |
| off_pos_median | lower | 0.089 | 0.089 | 0.081 | -0.007 | -0.007 |
| off_pos_p95 | lower | 0.355 | 0.355 | 0.351 | -0.004 | -0.004 |
| off_within_10cm | higher | 0.543 | 0.543 | 0.551 | +0.008 | +0.008 |
| off_within_25cm | higher | 0.809 | 0.809 | 0.809 | +0.000 | +0.000 |
| off_pos_mean_pallet | lower | 0.121 | 0.121 | 0.116 | -0.004 | -0.004 |
| off_pos_mean_container | lower | 0.126 | 0.126 | 0.126 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.057 | 0.057 | 0.058 | +0.001 | +0.001 |
| off_pos_mean_drum | lower | 0.116 | 0.116 | 0.116 | +0.000 | +0.000 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.296 | 0.296 | 0.296 | -0.000 | -0.000 |
| off_yaw_median | lower | 0.111 | 0.111 | 0.110 | -0.001 | -0.001 |
| off_yaw_p95 | lower | 1.384 | 1.384 | 1.384 | -0.000 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.058 | 0.058 | 0.056 | -0.001 | -0.001 |
| off_mem_pos_p95 | lower | 0.347 | 0.347 | 0.348 | +0.001 | +0.001 |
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
| af_pos_mean | lower | 0.103 | 0.103 | 0.101 | -0.002 | -0.002 |
| af_pos_p95 | lower | 0.351 | 0.351 | 0.350 | -0.000 | -0.000 |
| af_pos_observed_mean | lower | 0.123 | 0.123 | 0.121 | -0.002 | -0.002 |
| af_pos_remembered_mean | lower | 0.087 | 0.087 | 0.086 | -0.001 | -0.001 |
| af_yaw_mean | lower | 0.281 | 0.281 | 0.281 | +0.000 | +0.000 |
| af_yaw_p95 | lower | 1.384 | 1.384 | 1.384 | +0.000 | +0.000 |
| af_yaw45_share | lower | 0.138 | 0.138 | 0.138 | +0.000 | +0.000 |
| af_yaw30_share | lower | 0.138 | 0.138 | 0.138 | +0.000 | +0.000 |
| af_yaw_flips | lower | 5 | 5 | 7 | +2 | +2 |
| af_wrong_yaw_episodes | lower | 4 | 4 | 5 | +1 | +1 |
| af_wrong_yaw_images | lower | 186 | 186 | 186 | = | = |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 3 | 3 | 4 | +1 | +1 |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 1 | 1 | 1 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.216 | 0.216 | 0.216 | -0.000 | -0.000 |
| af_person_within25_APPROX | higher | 0.681 | 0.681 | 0.681 | +0.000 | +0.000 |
| time_official_s |  | 53.490 | 53.490 | 27.640 | -25.850 | -25.850 |
| time_all_frames_s |  | 54.350 | 54.350 | 27.670 | -26.680 | -26.680 |
| time_step_p50_ms |  | 339.0 | 339.0 | 138.0 | -201.020 | -201.020 |
| time_step_p95_ms |  | 640.7 | 640.7 | 473.7 | -167.060 | -167.060 |
| time_step_max_ms |  | 1010.8 | 1010.8 | 1057.9 | +47.070 | +47.070 |

## noise_s2: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 1.000 | 1.000 | 1.000 | = | = |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.000 | 0.000 | 0.000 | = | = |
| off_pos_mean | lower | 0.144 | 0.144 | 0.143 | -0.000 | -0.000 |
| off_pos_median | lower | 0.099 | 0.099 | 0.098 | -0.001 | -0.001 |
| off_pos_p95 | lower | 0.371 | 0.371 | 0.378 | +0.007 | +0.007 |
| off_within_10cm | higher | 0.502 | 0.502 | 0.506 | +0.004 | +0.004 |
| off_within_25cm | higher | 0.796 | 0.796 | 0.796 | +0.000 | +0.000 |
| off_pos_mean_pallet | lower | 0.156 | 0.156 | 0.155 | -0.001 | -0.001 |
| off_pos_mean_container | lower | 0.122 | 0.122 | 0.122 | -0.000 | -0.000 |
| off_pos_mean_case | lower | 0.084 | 0.084 | 0.084 | -0.000 | -0.000 |
| off_pos_mean_drum | lower | 0.101 | 0.101 | 0.101 | -0.000 | -0.000 |
| off_pos_mean_person | lower | 0.256 | 0.256 | 0.256 | -0.000 | -0.000 |
| off_yaw_mean | lower | 0.317 | 0.317 | 0.322 | +0.005 | +0.005 |
| off_yaw_median | lower | 0.095 | 0.095 | 0.094 | -0.001 | -0.001 |
| off_yaw_p95 | lower | 1.401 | 1.401 | 1.401 | +0.000 | +0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.074 | 0.074 | 0.072 | -0.002 | -0.002 |
| off_mem_pos_p95 | lower | 0.327 | 0.327 | 0.322 | -0.006 | -0.006 |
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
| af_pos_mean | lower | 0.116 | 0.116 | 0.116 | -0.001 | -0.001 |
| af_pos_p95 | lower | 0.349 | 0.349 | 0.340 | -0.010 | -0.010 |
| af_pos_observed_mean | lower | 0.135 | 0.135 | 0.135 | -0.000 | -0.000 |
| af_pos_remembered_mean | lower | 0.102 | 0.102 | 0.101 | -0.001 | -0.001 |
| af_yaw_mean | lower | 0.345 | 0.345 | 0.347 | +0.002 | +0.002 |
| af_yaw_p95 | lower | 1.497 | 1.497 | 1.497 | -0.000 | -0.000 |
| af_yaw45_share | lower | 0.182 | 0.182 | 0.183 | +0.001 | +0.001 |
| af_yaw30_share | lower | 0.182 | 0.182 | 0.183 | +0.001 | +0.001 |
| af_yaw_flips | lower | 10 | 10 | 10 | = | = |
| af_wrong_yaw_episodes | lower | 6 | 6 | 6 | = | = |
| af_wrong_yaw_images | lower | 245 | 245 | 247 | +2 | +2 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.256 | 0.256 | 0.256 | -0.000 | -0.000 |
| af_person_within25_APPROX | higher | 0.644 | 0.644 | 0.644 | +0.000 | +0.000 |
| time_official_s |  | 53.610 | 53.610 | 26.400 | -27.210 | -27.210 |
| time_all_frames_s |  | 53.850 | 53.850 | 26.180 | -27.670 | -27.670 |
| time_step_p50_ms |  | 328.3 | 328.3 | 119.3 | -208.910 | -208.910 |
| time_step_p95_ms |  | 654.9 | 654.9 | 617.4 | -37.470 | -37.470 |
| time_step_max_ms |  | 1111.4 | 1111.4 | 1101.2 | -10.230 | -10.230 |

## noise_s3: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 252 | 252 | 252 | = | = |
| off_in_view_due |  | 255 | 255 | 255 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | -0.000 | -0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | -0.000 | -0.000 |
| off_pos_mean | lower | 0.148 | 0.148 | 0.142 | -0.006 | -0.006 |
| off_pos_median | lower | 0.100 | 0.100 | 0.083 | -0.017 | -0.017 |
| off_pos_p95 | lower | 0.368 | 0.368 | 0.369 | +0.000 | +0.000 |
| off_within_10cm | higher | 0.494 | 0.494 | 0.518 | +0.023 | +0.023 |
| off_within_25cm | higher | 0.749 | 0.749 | 0.765 | +0.016 | +0.016 |
| off_pos_mean_pallet | lower | 0.163 | 0.163 | 0.150 | -0.013 | -0.013 |
| off_pos_mean_container | lower | 0.114 | 0.114 | 0.112 | -0.003 | -0.003 |
| off_pos_mean_case | lower | 0.054 | 0.054 | 0.052 | -0.001 | -0.001 |
| off_pos_mean_drum | lower | 0.132 | 0.132 | 0.133 | +0.001 | +0.001 |
| off_pos_mean_person | lower | 0.267 | 0.267 | 0.267 | -0.000 | -0.000 |
| off_yaw_mean | lower | 0.447 | 0.447 | 0.436 | -0.010 | -0.010 |
| off_yaw_median | lower | 0.125 | 0.125 | 0.094 | -0.031 | -0.031 |
| off_yaw_p95 | lower | 1.426 | 1.426 | 1.426 | -0.000 | -0.000 |
| off_yaw_coverage | higher | 0.786 | 0.786 | 0.786 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.105 | 0.105 | 0.100 | -0.005 | -0.005 |
| off_mem_pos_p95 | lower | 0.295 | 0.295 | 0.288 | -0.007 | -0.007 |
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
| af_pos_mean | lower | 0.129 | 0.129 | 0.123 | -0.006 | -0.006 |
| af_pos_p95 | lower | 0.341 | 0.341 | 0.342 | +0.000 | +0.000 |
| af_pos_observed_mean | lower | 0.142 | 0.142 | 0.136 | -0.006 | -0.006 |
| af_pos_remembered_mean | lower | 0.119 | 0.119 | 0.114 | -0.006 | -0.006 |
| af_yaw_mean | lower | 0.548 | 0.548 | 0.540 | -0.008 | -0.008 |
| af_yaw_p95 | lower | 1.451 | 1.451 | 1.430 | -0.022 | -0.022 |
| af_yaw45_share | lower | 0.359 | 0.359 | 0.359 | -0.000 | -0.000 |
| af_yaw30_share | lower | 0.364 | 0.364 | 0.364 | +0.000 | +0.000 |
| af_yaw_flips | lower | 10 | 10 | 10 | = | = |
| af_wrong_yaw_episodes | lower | 7 | 7 | 7 | = | = |
| af_wrong_yaw_images | lower | 481 | 481 | 481 | = | = |
| af_wrong_yaw_longest | lower | 149 | 149 | 149 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.254 | 0.254 | 0.254 | -0.000 | -0.000 |
| af_person_within25_APPROX | higher | 0.516 | 0.516 | 0.516 | -0.000 | -0.000 |
| time_official_s |  | 54.070 | 54.070 | 26.520 | -27.550 | -27.550 |
| time_all_frames_s |  | 54.060 | 54.060 | 26.460 | -27.600 | -27.600 |
| time_step_p50_ms |  | 336.5 | 336.5 | 132.4 | -204.130 | -204.130 |
| time_step_p95_ms |  | 681.2 | 681.2 | 455.1 | -226.150 | -226.150 |
| time_step_max_ms |  | 943.2 | 943.2 | 764.3 | -178.910 | -178.910 |

## noise_s4: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 253 | 253 | 253 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.988 | 0.988 | 0.988 | +0.000 | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.077 | 0.077 | 0.077 | -0.000 | -0.000 |
| off_pos_mean | lower | 0.176 | 0.176 | 0.178 | +0.001 | +0.001 |
| off_pos_median | lower | 0.118 | 0.118 | 0.114 | -0.003 | -0.003 |
| off_pos_p95 | lower | 0.564 | 0.564 | 0.564 | +0.000 | +0.000 |
| off_within_10cm | higher | 0.469 | 0.469 | 0.477 | +0.008 | +0.008 |
| off_within_25cm | higher | 0.742 | 0.742 | 0.742 | +0.000 | +0.000 |
| off_pos_mean_pallet | lower | 0.205 | 0.205 | 0.205 | +0.001 | +0.001 |
| off_pos_mean_container | lower | 0.128 | 0.128 | 0.133 | +0.005 | +0.005 |
| off_pos_mean_case | lower | 0.068 | 0.068 | 0.057 | -0.011 | -0.011 |
| off_pos_mean_drum | lower | 0.156 | 0.156 | 0.157 | +0.001 | +0.001 |
| off_pos_mean_person | lower | 0.298 | 0.298 | 0.298 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.416 | 0.416 | 0.477 | +0.061 | +0.061 |
| off_yaw_median | lower | 0.129 | 0.129 | 0.165 | +0.035 | +0.035 |
| off_yaw_p95 | lower | 1.472 | 1.472 | 1.417 | -0.055 | -0.055 |
| off_yaw_coverage | higher | 0.783 | 0.783 | 0.783 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.153 | 0.153 | 0.106 | -0.046 | -0.046 |
| off_mem_pos_p95 | lower | 0.309 | 0.309 | 0.309 | -0.000 | -0.000 |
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
| af_pos_mean | lower | 0.161 | 0.161 | 0.148 | -0.013 | -0.013 |
| af_pos_p95 | lower | 0.470 | 0.470 | 0.462 | -0.008 | -0.008 |
| af_pos_observed_mean | lower | 0.160 | 0.160 | 0.161 | +0.001 | +0.001 |
| af_pos_remembered_mean | lower | 0.161 | 0.161 | 0.139 | -0.023 | -0.023 |
| af_yaw_mean | lower | 0.497 | 0.497 | 0.406 | -0.092 | -0.092 |
| af_yaw_p95 | lower | 1.501 | 1.501 | 1.411 | -0.090 | -0.090 |
| af_yaw45_share | lower | 0.333 | 0.333 | 0.241 | -0.092 | -0.092 |
| af_yaw30_share | lower | 0.333 | 0.333 | 0.241 | -0.092 | -0.092 |
| af_yaw_flips | lower | 14 | 14 | 8 | -6 | -6 |
| af_wrong_yaw_episodes | lower | 9 | 9 | 6 | -3 | -3 |
| af_wrong_yaw_images | lower | 445 | 445 | 322 | -123 | -123 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 6 | 6 | 5 | -1 | -1 |
| af_id_switches | lower | 1 | 1 | 1 | = | = |
| af_person_images_missing | lower | 2 | 2 | 2 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.279 | 0.279 | 0.279 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.629 | 0.629 | 0.629 | +0.000 | +0.000 |
| time_official_s |  | 52.280 | 52.280 | 27.520 | -24.760 | -24.760 |
| time_all_frames_s |  | 53.720 | 53.720 | 27.750 | -25.970 | -25.970 |
| time_step_p50_ms |  | 343.2 | 343.2 | 130.1 | -213.120 | -213.120 |
| time_step_p95_ms |  | 682.8 | 682.8 | 431.1 | -251.660 | -251.660 |
| time_step_max_ms |  | 936.2 | 936.2 | 868.2 | -68.010 | -68.010 |

## noise_s5: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | +0.000 | +0.000 |
| off_fp | lower | 0 | 0 | 0 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.136 | 0.136 | 0.141 | +0.005 | +0.005 |
| off_pos_median | lower | 0.114 | 0.114 | 0.123 | +0.009 | +0.009 |
| off_pos_p95 | lower | 0.327 | 0.327 | 0.324 | -0.003 | -0.003 |
| off_within_10cm | higher | 0.453 | 0.453 | 0.414 | -0.039 | -0.039 |
| off_within_25cm | higher | 0.844 | 0.844 | 0.840 | -0.004 | -0.004 |
| off_pos_mean_pallet | lower | 0.120 | 0.120 | 0.123 | +0.003 | +0.003 |
| off_pos_mean_container | lower | 0.129 | 0.129 | 0.142 | +0.012 | +0.012 |
| off_pos_mean_case | lower | 0.059 | 0.059 | 0.059 | +0.000 | +0.000 |
| off_pos_mean_drum | lower | 0.177 | 0.177 | 0.177 | +0.000 | +0.000 |
| off_pos_mean_person | lower | 0.219 | 0.219 | 0.219 | -0.000 | -0.000 |
| off_yaw_mean | lower | 0.293 | 0.293 | 0.300 | +0.007 | +0.007 |
| off_yaw_median | lower | 0.121 | 0.121 | 0.130 | +0.010 | +0.010 |
| off_yaw_p95 | lower | 1.417 | 1.417 | 1.417 | -0.000 | -0.000 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.101 | 0.101 | 0.101 | -0.000 | -0.000 |
| off_mem_pos_p95 | lower | 0.399 | 0.399 | 0.399 | -0.000 | -0.000 |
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
| af_pos_mean | lower | 0.124 | 0.124 | 0.128 | +0.004 | +0.004 |
| af_pos_p95 | lower | 0.388 | 0.388 | 0.388 | -0.000 | -0.000 |
| af_pos_observed_mean | lower | 0.134 | 0.134 | 0.139 | +0.005 | +0.005 |
| af_pos_remembered_mean | lower | 0.116 | 0.116 | 0.119 | +0.003 | +0.003 |
| af_yaw_mean | lower | 0.284 | 0.284 | 0.290 | +0.006 | +0.006 |
| af_yaw_p95 | lower | 1.415 | 1.415 | 1.415 | +0.000 | +0.000 |
| af_yaw45_share | lower | 0.132 | 0.132 | 0.138 | +0.006 | +0.006 |
| af_yaw30_share | lower | 0.139 | 0.139 | 0.145 | +0.006 | +0.006 |
| af_yaw_flips | lower | 14 | 14 | 12 | -2 | -2 |
| af_wrong_yaw_episodes | lower | 8 | 8 | 7 | -1 | -1 |
| af_wrong_yaw_images | lower | 177 | 177 | 185 | +8 | +8 |
| af_wrong_yaw_longest | lower | 150 | 150 | 150 | = | = |
| af_wrong_yaw_objects | lower | 5 | 5 | 5 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 1 | 1 | 1 | = | = |
| af_person_images_extra | lower | 0 | 0 | 0 | = | = |
| af_person_extra_episodes | lower | 0 | 0 | 0 | = | = |
| af_person_pos_mean_APPROX | lower | 0.217 | 0.217 | 0.217 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.733 | 0.733 | 0.733 | -0.000 | -0.000 |
| time_official_s |  | 51.370 | 51.370 | 25.650 | -25.720 | -25.720 |
| time_all_frames_s |  | 50.550 | 50.550 | 24.970 | -25.580 | -25.580 |
| time_step_p50_ms |  | 309.4 | 309.4 | 130.7 | -178.720 | -178.720 |
| time_step_p95_ms |  | 651.8 | 651.8 | 383.1 | -268.760 | -268.760 |
| time_step_max_ms |  | 1065.6 | 1065.6 | 949.2 | -116.380 | -116.380 |

## no_bottom_bias: every metric

| metric | better | baseline | parent | this | vs parent | vs baseline |
|---|---|---|---|---|---|---|
| off_in_view_found | higher | 255 | 255 | 255 | = | = |
| off_in_view_due |  | 256 | 256 | 256 | = | = |
| off_recall | higher | 0.996 | 0.996 | 0.996 | +0.000 | +0.000 |
| off_fp | lower | 1 | 1 | 1 | = | = |
| off_dup | lower | 0 | 0 | 0 | = | = |
| off_discovery_delay_mean_s | lower | 0.038 | 0.038 | 0.038 | +0.000 | +0.000 |
| off_pos_mean | lower | 0.223 | 0.223 | 0.223 | -0.000 | -0.000 |
| off_pos_median | lower | 0.225 | 0.225 | 0.225 | +0.000 | +0.000 |
| off_pos_p95 | lower | 0.485 | 0.485 | 0.490 | +0.005 | +0.005 |
| off_within_10cm | higher | 0.297 | 0.297 | 0.293 | -0.004 | -0.004 |
| off_within_25cm | higher | 0.582 | 0.582 | 0.582 | -0.000 | -0.000 |
| off_pos_mean_pallet | lower | 0.232 | 0.232 | 0.230 | -0.001 | -0.001 |
| off_pos_mean_container | lower | 0.201 | 0.201 | 0.202 | +0.000 | +0.000 |
| off_pos_mean_case | lower | 0.043 | 0.043 | 0.041 | -0.002 | -0.002 |
| off_pos_mean_drum | lower | 0.312 | 0.312 | 0.314 | +0.002 | +0.002 |
| off_pos_mean_person | lower | 0.243 | 0.243 | 0.243 | +0.000 | +0.000 |
| off_yaw_mean | lower | 0.310 | 0.310 | 0.318 | +0.008 | +0.008 |
| off_yaw_median | lower | 0.120 | 0.120 | 0.121 | +0.001 | +0.001 |
| off_yaw_p95 | lower | 1.475 | 1.475 | 1.472 | -0.003 | -0.003 |
| off_yaw_coverage | higher | 0.784 | 0.784 | 0.784 | -0.000 | -0.000 |
| off_mem_found | higher | 93 | 93 | 93 | = | = |
| off_mem_due |  | 93 | 93 | 93 | = | = |
| off_mem_pos_mean | lower | 0.086 | 0.086 | 0.088 | +0.002 | +0.002 |
| off_mem_pos_p95 | lower | 0.376 | 0.376 | 0.386 | +0.010 | +0.010 |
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
| af_pos_p95 | lower | 0.476 | 0.476 | 0.469 | -0.007 | -0.007 |
| af_pos_observed_mean | lower | 0.230 | 0.230 | 0.229 | -0.001 | -0.001 |
| af_pos_remembered_mean | lower | 0.120 | 0.120 | 0.121 | +0.001 | +0.001 |
| af_yaw_mean | lower | 0.287 | 0.287 | 0.287 | +0.000 | +0.000 |
| af_yaw_p95 | lower | 1.465 | 1.465 | 1.454 | -0.011 | -0.011 |
| af_yaw45_share | lower | 0.125 | 0.125 | 0.124 | -0.001 | -0.001 |
| af_yaw30_share | lower | 0.126 | 0.126 | 0.126 | -0.001 | -0.001 |
| af_yaw_flips | lower | 9 | 9 | 9 | = | = |
| af_wrong_yaw_episodes | lower | 5 | 5 | 5 | = | = |
| af_wrong_yaw_images | lower | 169 | 169 | 168 | -1 | -1 |
| af_wrong_yaw_longest | lower | 121 | 121 | 121 | = | = |
| af_wrong_yaw_objects | lower | 3 | 3 | 3 | = | = |
| af_id_switches | lower | 0 | 0 | 0 | = | = |
| af_person_images_missing | lower | 0 | 0 | 0 | = | = |
| af_person_images_extra | lower | 7 | 7 | 7 | = | = |
| af_person_extra_episodes | lower | 1 | 1 | 1 | = | = |
| af_person_pos_mean_APPROX | lower | 0.244 | 0.244 | 0.244 | +0.000 | +0.000 |
| af_person_within25_APPROX | higher | 0.533 | 0.533 | 0.533 | -0.000 | -0.000 |
| time_official_s |  | 80.280 | 80.280 | 34.060 | -46.220 | -46.220 |
| time_all_frames_s |  | 79.450 | 79.450 | 32.580 | -46.870 | -46.870 |
| time_step_p50_ms |  | 511.9 | 511.9 | 159.4 | -352.470 | -352.470 |
| time_step_p95_ms |  | 841.1 | 841.1 | 577.3 | -263.730 | -263.730 |
| time_step_max_ms |  | 1318.2 | 1318.2 | 1336.9 | +18.730 | +18.730 |

