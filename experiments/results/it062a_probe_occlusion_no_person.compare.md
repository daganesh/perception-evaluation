# it062a_probe_occlusion_no_person vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: Ablation for it062: if the person occluder is what makes side_3 and row_6 worse under it060, removing it altogether brings them back, and row_5 keeps its gain.
- Expected effect: side_3 and row_6 wrong-yaw images near it001's; row_5 as in it060.
- Code: c846e4c221ab; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion_person_cap", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75, `algorithms.observation_model.params.person_max_radius_m` "<absent>" -> 0.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| OA1 | True | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 11 dev variants. | mean over 11: 0.150 vs parent 0.183 |
| OA2 | False | Static position mean (all images) falls by at least 5 mm on the mean over the 11 dev variants. | mean over 11: 0.117 vs parent 0.121 |
| OA3 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.139 vs parent 0.141 |
| OA4 | True | Wrong-yaw share not worse by more than 0.01 on any of the six noise seeds. | noise_s0 0.099 (ref 0.199); noise_s1 0.139 (ref 0.138); noise_s2 0.182 (ref 0.182); noise_s3 0.357 (ref 0.359); noise_s4 0.333 (ref 0.333); noise_s5 0.135 (ref 0.132) |
| OA5 | True | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | no object worse beyond the limits |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| OR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.150 vs parent 0.183 |
| OR2 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.139 vs parent 0.141 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | loop | af_static_fp | 12 | 13 |  |
| parent | later_start_a | off_dup | 0 | 1 |  |
| parent | later_start_a | af_static_fp | 0 | 1 |  |
| parent | later_start_a | af_static_dup | 1 | 2 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | loop | af_static_fp | 12 | 13 |  |
| baseline | later_start_a | off_dup | 0 | 1 |  |
| baseline | later_start_a | af_static_fp | 0 | 1 |  |
| baseline | later_start_a | af_static_dup | 1 | 2 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.107 (-0.006 / -0.006) | 0.309 (-0.021 / -0.021) | 0.175 (-0.064 / -0.064) | 0.084 (-0.008 / -0.008) | 0.047 (-0.070 / -0.070) | 25 (= / =) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 145.4 (+57.200 / +57.200) |
| loop | 0.092 (-0.005 / -0.005) | 0.302 (-0.014 / -0.014) | 0.155 (-0.096 / -0.096) | 0.065 (-0.006 / -0.006) | 0.029 (-0.085 / -0.085) | 26 (+1 / +1) | 28 (-141 / -141) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 397.9 (+137.970 / +137.970) |
| speed_1p5 | 0.138 (-0.002 / -0.002) | 0.388 (-0.045 / -0.045) | 0.285 (+0.000 / +0.000) | 0.118 (-0.003 / -0.003) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 94.920 (+34.750 / +34.750) |
| later_start_a | 0.110 (-0.002 / -0.002) | 0.293 (+0.005 / +0.005) | 0.284 (-0.008 / -0.008) | 0.114 (-0.002 / -0.002) | 0.165 (-0.023 / -0.023) | 9 (+2 / +2) | 62 (-1 / -1) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 90.970 (+28.550 / +28.550) |
| noise_s0 | 0.120 (-0.014 / -0.014) | 0.285 (-0.092 / -0.092) | 0.277 (-0.122 / -0.122) | 0.090 (-0.016 / -0.016) | 0.099 (-0.100 / -0.100) | 13 (-1 / -1) | 64 (-71 / -71) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 92.140 (+28.940 / +28.940) |
| noise_s1 | 0.126 (-0.004 / -0.004) | 0.329 (-0.026 / -0.026) | 0.304 (+0.008 / +0.008) | 0.099 (-0.004 / -0.004) | 0.139 (+0.001 / +0.001) | 7 (+2 / +2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 112.4 (+44.270 / +44.270) |
| noise_s2 | 0.148 (+0.004 / +0.004) | 0.385 (+0.015 / +0.015) | 0.319 (+0.002 / +0.002) | 0.120 (+0.004 / +0.004) | 0.182 (+0.001 / +0.001) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 99.660 (+35.890 / +35.890) |
| noise_s3 | 0.151 (+0.003 / +0.003) | 0.353 (-0.015 / -0.015) | 0.456 (+0.010 / +0.010) | 0.132 (+0.003 / +0.003) | 0.357 (-0.002 / -0.002) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 104.3 (+39.150 / +39.150) |
| noise_s4 | 0.182 (+0.006 / +0.006) | 0.564 (= / =) | 0.414 (-0.002 / -0.002) | 0.166 (+0.005 / +0.005) | 0.333 (= / =) | 14 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 108.2 (+43.380 / +43.380) |
| noise_s5 | 0.135 (-0.001 / -0.001) | 0.325 (-0.003 / -0.003) | 0.309 (+0.016 / +0.016) | 0.122 (-0.002 / -0.002) | 0.135 (+0.003 / +0.003) | 16 (+2 / +2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 98.560 (+39.530 / +39.530) |
| no_bottom_bias | 0.218 (-0.006 / -0.006) | 0.461 (-0.024 / -0.024) | 0.208 (-0.102 / -0.102) | 0.181 (-0.007 / -0.007) | 0.037 (-0.088 / -0.088) | 8 (-1 / -1) | 36 (-85 / -85) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 168.4 (+73.410 / +73.410) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 9.060

## Accuracy worse than parent (any amount)

- loop: af_yaw_flips 25 -> 26
- speed_1p5: off_yaw_mean 0.284 -> 0.285
- later_start_a: off_pos_p95 0.288 -> 0.293
- later_start_a: af_yaw_flips 7 -> 9
- noise_s1: off_yaw_mean 0.296 -> 0.304
- noise_s1: af_yaw45_share 0.138 -> 0.139
- noise_s1: af_yaw_flips 5 -> 7
- noise_s2: off_pos_mean 0.144 -> 0.148
- noise_s2: off_pos_p95 0.371 -> 0.385
- noise_s2: off_yaw_mean 0.317 -> 0.319
- noise_s2: af_pos_mean 0.116 -> 0.120
- noise_s2: af_yaw45_share 0.182 -> 0.182
- noise_s3: off_pos_mean 0.148 -> 0.151
- noise_s3: off_yaw_mean 0.447 -> 0.456
- noise_s3: af_pos_mean 0.129 -> 0.132
- noise_s4: off_pos_mean 0.176 -> 0.182
- noise_s4: af_pos_mean 0.161 -> 0.166
- noise_s5: off_yaw_mean 0.293 -> 0.309
- noise_s5: af_yaw45_share 0.132 -> 0.135
- noise_s5: af_yaw_flips 14 -> 16

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 4 | 3 -> 3 | 0.210 -> 0.106 |
| loop | row_5 | 249 -> 19 | 3 -> 4 | 0.175 -> 0.099 |
| later_start_a | row_5 | 87 -> 68 | 2 -> 4 | 0.199 -> 0.197 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.325 -> 0.159 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.105 |
| noise_s3 | row_6 | 61 -> 58 | 4 -> 4 | 0.198 -> 0.231 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.328 |
| noise_s5 | row_6 | 5 -> 9 | 4 -> 6 | 0.136 -> 0.148 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.172 -> 0.139 |
| no_bottom_bias | row_6 | 44 -> 46 | 6 -> 6 | 0.383 -> 0.347 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 4 | 3 -> 3 | 0.210 -> 0.106 |
| loop | row_5 | 249 -> 19 | 3 -> 4 | 0.175 -> 0.099 |
| later_start_a | row_5 | 87 -> 68 | 2 -> 4 | 0.199 -> 0.197 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.325 -> 0.159 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.118 -> 0.105 |
| noise_s3 | row_6 | 61 -> 58 | 4 -> 4 | 0.198 -> 0.231 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.328 |
| noise_s5 | row_6 | 5 -> 9 | 4 -> 6 | 0.136 -> 0.148 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.172 -> 0.139 |
| no_bottom_bias | row_6 | 44 -> 46 | 6 -> 6 | 0.383 -> 0.347 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), row_5 13.0-13.1 s (2), side_3 13.1-13.3 s (3), row_5 14.9-15.0 s (2). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), row_5 13.0-13.1 s (2), side_3 13.1-13.3 s (3), row_5 14.9-16.5 s (17). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.2 s (62), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 6.9-7.2 s (4), side_3 8.6-8.8 s (3), row_5 10.4-10.5 s (2). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_6 4.1-8.3 s (43), side_3 5.3-6.4 s (12), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), side_3 12.6-14.2 s (17). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.4 s (8). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.3 s (13), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.0-5.5 s (6), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.8 s (20). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.3-5.4 s (2), row_6 6.1-6.3 s (3), side_3 7.5-7.6 s (2), side_3 12.6-13.9 s (14), row_6 14.0-14.3 s (4). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.5 s (4). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

4 jobs on 4 CPUs; load average start [1.54, 2.97, 3.31], end [1.75, 3.18, 3.47].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 145.4 | 145.2 | 801.4 | 1985.0 | 2857.9 | 88.240 |
| loop | 397.9 | 408.3 | 1155.9 | 3234.1 | 4681.0 | 259.9 |
| speed_1p5 | 94.920 | 95.690 | 833.3 | 1984.5 | 2618.4 | 60.170 |
| later_start_a | 90.970 | 87.090 | 688.6 | 1732.0 | 1980.1 | 62.420 |
| noise_s0 | 92.140 | 90.530 | 538.1 | 1294.5 | 1718.6 | 63.200 |
| noise_s1 | 112.4 | 114.3 | 518.9 | 1955.0 | 2389.8 | 68.090 |
| noise_s2 | 99.660 | 97.850 | 494.7 | 1553.0 | 2036.9 | 63.770 |
| noise_s3 | 104.3 | 102.0 | 531.2 | 1863.4 | 2692.4 | 65.140 |
| noise_s4 | 108.2 | 103.9 | 556.6 | 1676.7 | 2343.2 | 64.830 |
| noise_s5 | 98.560 | 101.9 | 504.8 | 1702.8 | 2013.9 | 59.030 |
| no_bottom_bias | 168.4 | 160.4 | 916.4 | 2218.3 | 3118.4 | 95.000 |

