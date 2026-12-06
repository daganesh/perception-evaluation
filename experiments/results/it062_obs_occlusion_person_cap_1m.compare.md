# it062_obs_occlusion_person_cap_1m vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: it060 uses the person track as an occluder however old it is, at the filter's coasting position, even when the track's own stated radius has grown to several metres. A cylinder predicted at a place the person has long left bends edges of the objects behind where the person walked (side_3, row_6), which it060 made worse in yaw (wrong-yaw images, 11 variants: side_3 342 -> 459, row_6 203 -> 251), while row_5's gain (1535 -> 999) comes from a drum, not the person. Not established: it060 did not isolate the person, and offline true occluders also made side_3 worse.
- Expected effect: side_3 and row_6 wrong-yaw images back towards it001's; row_5's gain kept; row_2, side_1, side_2 unchanged; person metrics equal (the person tracks are not touched); run time about it060's.
- Code: 28d34969faca; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion_person_cap", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75, `algorithms.observation_model.params.person_max_radius_m` "<absent>" -> 1.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| OA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OA2 | True | Static position mean (all images) falls by at least 5 mm on the mean over the 11 dev variants. | mean over 11: 0.115 vs parent 0.121 |
| OA3 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.136 vs parent 0.141 |
| OA4 | False | Wrong-yaw share not worse by more than 0.01 on any of the six noise seeds. | noise_s0 0.085 (ref 0.199); noise_s1 0.186 (ref 0.138); noise_s2 0.208 (ref 0.182); noise_s3 0.355 (ref 0.359); noise_s4 0.299 (ref 0.333); noise_s5 0.225 (ref 0.132) |
| OA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | later_start_a/row_6 yaw +39 pos +0.006; noise_s1/row_3 yaw +0 pos +0.058; noise_s1/side_3 yaw +64 pos +0.003; noise_s2/side_3 yaw +42 pos -0.019; noise_s3/side_3 yaw +21 pos -0.020; noise_s4/back_2 yaw +19 pos +0.011; noise_s5/row_6 yaw +69 pos +0.019; noise_s5/side_3 yaw +94 pos +0.009; no_bottom_bias/row_6 yaw +41 pos -0.104; no_bottom_bias/side_3 yaw +37 pos +0.008 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| OR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OR2 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.136 vs parent 0.141 |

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
| identity | 0.108 (-0.005 / -0.005) | 0.309 (-0.021 / -0.021) | 0.193 (-0.046 / -0.046) | 0.086 (-0.006 / -0.006) | 0.050 (-0.067 / -0.067) | 18 (-7 / -7) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 221.7 (+133.480 / +133.480) |
| loop | 0.088 (-0.009 / -0.009) | 0.302 (-0.014 / -0.014) | 0.226 (-0.025 / -0.025) | 0.062 (-0.009 / -0.009) | 0.064 (-0.050 / -0.050) | 19 (-6 / -6) | 106 (-63 / -63) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 577.5 (+317.620 / +317.620) |
| speed_1p5 | 0.137 (-0.004 / -0.004) | 0.370 (-0.064 / -0.064) | 0.286 (+0.002 / +0.002) | 0.117 (-0.004 / -0.004) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 140.7 (+80.570 / +80.570) |
| later_start_a | 0.109 (-0.003 / -0.003) | 0.281 (-0.007 / -0.007) | 0.381 (+0.089 / +0.089) | 0.111 (-0.005 / -0.005) | 0.234 (+0.046 / +0.046) | 9 (+2 / +2) | 62 (-1 / -1) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 142.6 (+80.150 / +80.150) |
| noise_s0 | 0.116 (-0.019 / -0.019) | 0.282 (-0.095 / -0.095) | 0.242 (-0.157 / -0.157) | 0.087 (-0.020 / -0.020) | 0.085 (-0.115 / -0.115) | 19 (+5 / +5) | 64 (-71 / -71) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 139.1 (+75.940 / +75.940) |
| noise_s1 | 0.131 (+0.002 / +0.002) | 0.328 (-0.027 / -0.027) | 0.341 (+0.045 / +0.045) | 0.104 (+0.001 / +0.001) | 0.186 (+0.048 / +0.048) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 169.5 (+101.430 / +101.430) |
| noise_s2 | 0.143 (-0.001 / -0.001) | 0.385 (+0.015 / +0.015) | 0.381 (+0.064 / +0.064) | 0.114 (-0.002 / -0.002) | 0.208 (+0.026 / +0.026) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 146.1 (+82.360 / +82.360) |
| noise_s3 | 0.145 (-0.003 / -0.003) | 0.355 (-0.013 / -0.013) | 0.439 (-0.007 / -0.007) | 0.127 (-0.002 / -0.002) | 0.355 (-0.005 / -0.005) | 8 (-2 / -2) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 153.4 (+88.310 / +88.310) |
| noise_s4 | 0.175 (-0.001 / -0.001) | 0.562 (-0.002 / -0.002) | 0.381 (-0.035 / -0.035) | 0.159 (-0.002 / -0.002) | 0.299 (-0.034 / -0.034) | 4 (-10 / -10) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 155.4 (+90.610 / +90.610) |
| noise_s5 | 0.133 (-0.003 / -0.003) | 0.325 (-0.003 / -0.003) | 0.396 (+0.103 / +0.103) | 0.119 (-0.005 / -0.005) | 0.225 (+0.094 / +0.094) | 13 (-1 / -1) | 107 (-43 / -43) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 12 (= / =) | 0 (= / =) | 145.8 (+86.730 / +86.730) |
| no_bottom_bias | 0.215 (-0.008 / -0.008) | 0.461 (-0.024 / -0.024) | 0.252 (-0.058 / -0.058) | 0.176 (-0.011 / -0.011) | 0.103 (-0.021 / -0.021) | 9 (= / =) | 79 (-42 / -42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 237.8 (+142.760 / +142.760) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 9.060

## Accuracy worse than parent (any amount)

- speed_1p5: off_yaw_mean 0.284 -> 0.286
- later_start_a: off_yaw_mean 0.292 -> 0.381
- later_start_a: af_yaw45_share 0.188 -> 0.234
- later_start_a: af_yaw_flips 7 -> 9
- noise_s0: af_yaw_flips 14 -> 19
- noise_s1: off_pos_mean 0.129 -> 0.131
- noise_s1: off_yaw_mean 0.296 -> 0.341
- noise_s1: af_pos_mean 0.103 -> 0.104
- noise_s1: af_yaw45_share 0.138 -> 0.186
- noise_s2: off_pos_p95 0.371 -> 0.385
- noise_s2: off_yaw_mean 0.317 -> 0.381
- noise_s2: af_yaw45_share 0.182 -> 0.208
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
| noise_s0 | row_6 | 43 -> 31 | 2 -> 6 | 0.098 -> 0.090 |
| noise_s0 | side_3 | 16 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.241 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.061 -> 0.065 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.186 |
| noise_s2 | side_3 | 77 -> 119 | 2 -> 4 | 0.083 -> 0.064 |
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
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.120 -> 0.129 |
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
| noise_s0 | row_6 | 43 -> 31 | 2 -> 6 | 0.098 -> 0.090 |
| noise_s0 | side_3 | 16 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.241 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.061 -> 0.065 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.186 |
| noise_s2 | side_3 | 77 -> 119 | 2 -> 4 | 0.083 -> 0.064 |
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
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.120 -> 0.129 |
| no_bottom_bias | row_5 | 121 -> 14 | 1 -> 2 | 0.172 -> 0.121 |
| no_bottom_bias | row_6 | 44 -> 85 | 6 -> 3 | 0.383 -> 0.279 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3), row_5 19.5-30.0 s (106). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.2 s (62), side_3 0.1-2.0 s (20), side_3 2.2-7.4 s (53), row_6 2.3-4.2 s (20), row_5 6.9-7.2 s (4), row_5 8.7-10.5 s (19), row_6 8.7-10.5 s (19). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_6 3.5-5.3 s (19), row_6 6.0-6.7 s (8), row_6 7.7-8.0 s (4), side_3 7.9-7.9 s (1), back_2 8.7-15.0 s (64), side_3 13.1-13.3 s (3), row_5 14.8-14.9 s (2). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 2.2-4.9 s (28), side_3 6.8-13.4 s (67). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), side_3 1.3-1.7 s (5), side_3 2.4-13.7 s (114), row_6 6.2-6.2 s (1). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 5.3-8.0 s (28), back_2 6.8-14.1 s (74), side_3 7.9-15.0 s (72), row_6 9.1-10.5 s (15). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-13.2 s (103), row_2 5.0-5.5 s (6). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-10.7 s (107), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), side_3 0.8-4.0 s (33), row_2 4.8-5.0 s (3), side_3 7.4-15.0 s (77), row_6 7.7-15.0 s (74), row_5 14.4-14.9 s (6). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_6 3.4-3.9 s (6), row_6 7.2-15.0 s (79), side_3 8.1-11.7 s (37), row_5 12.9-14.2 s (14). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

4 jobs on 4 CPUs; load average start [1.75, 3.18, 3.47], end [1.47, 2.97, 3.5].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 221.7 | 218.7 | 1239.8 | 2882.6 | 3991.2 | 88.240 |
| loop | 577.5 | 587.5 | 1712.8 | 4190.1 | 6479.6 | 259.9 |
| speed_1p5 | 140.7 | 137.0 | 1215.0 | 2747.4 | 3178.2 | 60.170 |
| later_start_a | 142.6 | 143.2 | 1218.1 | 2466.8 | 3602.8 | 62.420 |
| noise_s0 | 139.1 | 135.7 | 764.7 | 1998.4 | 2544.1 | 63.200 |
| noise_s1 | 169.5 | 164.4 | 813.1 | 2522.1 | 3550.6 | 68.090 |
| noise_s2 | 146.1 | 148.6 | 908.0 | 2207.9 | 3229.4 | 63.770 |
| noise_s3 | 153.4 | 152.8 | 803.6 | 2341.8 | 3285.0 | 65.140 |
| noise_s4 | 155.4 | 156.7 | 866.6 | 2574.5 | 4063.1 | 64.830 |
| noise_s5 | 145.8 | 142.1 | 819.0 | 1959.3 | 2791.9 | 59.030 |
| no_bottom_bias | 237.8 | 236.4 | 1372.2 | 3268.7 | 4910.4 | 95.000 |

