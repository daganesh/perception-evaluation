# it060_obs_predicted_occlusion vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

- Hypothesis: A hidden edge that is only made one-sided leaves the fit free to turn or narrow the footprint behind the occluder (row_5 behind a drum). Predicting the occluder silhouette from the world model itself and comparing the box edge with the predicted VISIBLE box keeps that edge informative. Offline (identity, docs/image-feasibility.md): on every fifth image the cheaper candidate was right on 20/30 bad-set object-images against 5/30 for the current cost and wrong on 13/187 good ones against 14/187; row_5 position 0.214 -> 0.137 m. It did not meet the pre-declared selector thresholds.
- Expected effect: row_5 wrong-yaw images and position error down; row_2, side_1, side_2 unchanged (no predicted occluder moves their edges offline); run time up (offline, unoptimised Python: seconds per fit with many occluded boxes).
- Code: c2e8d63b694f; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| OA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OA2 | True | Static position mean (all images) falls by at least 5 mm on the mean over the 11 dev variants. | mean over 11: 0.115 vs parent 0.121 |
| OA3 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.137 vs parent 0.141 |
| OA4 | False | Wrong-yaw share not worse by more than 0.01 on any of the six noise seeds. | noise_s0 0.085 (ref 0.199); noise_s1 0.186 (ref 0.138); noise_s2 0.209 (ref 0.182); noise_s3 0.355 (ref 0.359); noise_s4 0.299 (ref 0.333); noise_s5 0.225 (ref 0.132) |
| OA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | later_start_a/row_6 yaw +39 pos +0.006; noise_s1/row_3 yaw +0 pos +0.058; noise_s1/side_3 yaw +64 pos +0.003; noise_s2/side_3 yaw +44 pos -0.017; noise_s3/side_3 yaw +21 pos -0.020; noise_s4/back_2 yaw +19 pos +0.011; noise_s5/row_6 yaw +69 pos +0.019; noise_s5/side_3 yaw +94 pos +0.008; no_bottom_bias/row_6 yaw +41 pos -0.104; no_bottom_bias/side_3 yaw +37 pos +0.008 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| OR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OR2 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.137 vs parent 0.141 |
| OR3 | True | Median step time up by more than 500 ms on the mean over the 11 dev variants (shared machine; confirm by a repeat before rejecting on this alone). | mean over 11: 1043.8 vs parent 488.8 |

## Guardrail regressions (detection, memory, ids)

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

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.108 (-0.005 / -0.005) | 0.309 (-0.021 / -0.021) | 0.193 (-0.046 / -0.046) | 0.086 (-0.006 / -0.006) | 0.050 (-0.067 / -0.067) | 18 (-7 / -7) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 216.2 (+127.940 / +127.940) |
| loop | 0.088 (-0.009 / -0.009) | 0.302 (-0.014 / -0.014) | 0.226 (-0.025 / -0.025) | 0.062 (-0.009 / -0.009) | 0.064 (-0.050 / -0.050) | 19 (-6 / -6) | 106 (-63 / -63) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 573.6 (+313.700 / +313.700) |
| speed_1p5 | 0.137 (-0.004 / -0.004) | 0.370 (-0.064 / -0.064) | 0.286 (+0.002 / +0.002) | 0.117 (-0.004 / -0.004) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 138.0 (+77.820 / +77.820) |
| later_start_a | 0.109 (-0.003 / -0.003) | 0.281 (-0.007 / -0.007) | 0.381 (+0.089 / +0.089) | 0.111 (-0.005 / -0.005) | 0.234 (+0.046 / +0.046) | 9 (+2 / +2) | 62 (-1 / -1) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 140.4 (+77.960 / +77.960) |
| noise_s0 | 0.117 (-0.017 / -0.017) | 0.282 (-0.095 / -0.095) | 0.243 (-0.156 / -0.156) | 0.088 (-0.018 / -0.018) | 0.085 (-0.114 / -0.114) | 17 (+3 / +3) | 64 (-71 / -71) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 136.2 (+72.950 / +72.950) |
| noise_s1 | 0.131 (+0.002 / +0.002) | 0.328 (-0.027 / -0.027) | 0.341 (+0.045 / +0.045) | 0.104 (+0.001 / +0.001) | 0.186 (+0.048 / +0.048) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 160.3 (+92.170 / +92.170) |
| noise_s2 | 0.144 (+0.001 / +0.001) | 0.385 (+0.015 / +0.015) | 0.381 (+0.064 / +0.064) | 0.116 (-0.000 / -0.000) | 0.209 (+0.027 / +0.027) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 144.0 (+80.200 / +80.200) |
| noise_s3 | 0.145 (-0.003 / -0.003) | 0.355 (-0.013 / -0.013) | 0.439 (-0.007 / -0.007) | 0.127 (-0.002 / -0.002) | 0.355 (-0.005 / -0.005) | 8 (-2 / -2) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 143.4 (+78.310 / +78.310) |
| noise_s4 | 0.175 (-0.001 / -0.001) | 0.562 (-0.002 / -0.002) | 0.381 (-0.035 / -0.035) | 0.159 (-0.002 / -0.002) | 0.299 (-0.034 / -0.034) | 4 (-10 / -10) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 151.4 (+86.570 / +86.570) |
| noise_s5 | 0.132 (-0.003 / -0.003) | 0.325 (-0.003 / -0.003) | 0.396 (+0.103 / +0.103) | 0.119 (-0.005 / -0.005) | 0.225 (+0.094 / +0.094) | 13 (-1 / -1) | 107 (-43 / -43) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 12 (= / =) | 0 (= / =) | 138.7 (+79.660 / +79.660) |
| no_bottom_bias | 0.215 (-0.008 / -0.008) | 0.461 (-0.024 / -0.024) | 0.252 (-0.058 / -0.058) | 0.176 (-0.011 / -0.011) | 0.103 (-0.021 / -0.021) | 9 (= / =) | 79 (-42 / -42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 232.3 (+137.320 / +137.320) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 9.060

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

4 jobs on 4 CPUs; load average start [0.59, 2.06, 2.73], end [1.61, 3.06, 3.34].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 216.2 | 218.4 | 1253.2 | 2911.0 | 3649.9 | 88.240 |
| loop | 573.6 | 594.0 | 1699.6 | 4549.7 | 6492.3 | 259.9 |
| speed_1p5 | 138.0 | 137.9 | 1159.4 | 2754.0 | 3275.3 | 60.170 |
| later_start_a | 140.4 | 144.1 | 1234.5 | 2563.4 | 3664.2 | 62.420 |
| noise_s0 | 136.2 | 135.4 | 816.9 | 1900.9 | 2684.8 | 63.200 |
| noise_s1 | 160.3 | 164.1 | 830.4 | 2649.8 | 3788.9 | 68.090 |
| noise_s2 | 144.0 | 141.2 | 820.5 | 1982.9 | 2984.0 | 63.770 |
| noise_s3 | 143.4 | 146.5 | 776.5 | 2267.6 | 3173.2 | 65.140 |
| noise_s4 | 151.4 | 147.8 | 822.1 | 2318.9 | 3278.9 | 64.830 |
| noise_s5 | 138.7 | 136.7 | 764.7 | 1922.5 | 2679.1 | 59.030 |
| no_bottom_bias | 232.3 | 227.6 | 1304.3 | 3178.8 | 4469.7 | 95.000 |

