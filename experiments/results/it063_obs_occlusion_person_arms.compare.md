# it063_obs_occlusion_person_arms vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: it062 showed that the person occluder harms side_3 and row_6 while the person is boxed. The body column is on average 37 px short of the person's own box on each side (697 images, experiments/results/it063_person_silhouette_check.md); with an arm bar along the direction of travel the mean miss is about zero. If the harm comes from the arms being left out, adding them repairs it.
- Expected effect: Uncertain, and possibly small: a thin bar at 1.3 to 1.5 m, seen from a camera at 1.7 m, crosses only objects well behind the person (about 1.5 times farther for a 1.1 m high object, 3 times for a 0.5 m one) and moves a box edge only where it covers a whole side or the whole top. If the arms matter: side_3 and row_6 wrong-yaw images towards it001's. row_5 unchanged (its occluder is a drum). Person metrics equal. Run time about it062's.
- Code: 9636ba12236f; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion_person_arms", `algorithms.observation_model.params.arm_depth_m` "<absent>" -> 0.15, `algorithms.observation_model.params.arm_min_speed_mps` "<absent>" -> 0.2, `algorithms.observation_model.params.arm_span_m` "<absent>" -> 1.5, `algorithms.observation_model.params.arm_thickness_m` "<absent>" -> 0.2, `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75, `algorithms.observation_model.params.person_max_radius_m` "<absent>" -> 1.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| OA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OA2 | False | Static position mean (all images) falls by at least 5 mm on the mean over the 11 dev variants. | mean over 11: 0.117 vs parent 0.121 |
| OA3 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.139 vs parent 0.141 |
| OA4 | False | Wrong-yaw share not worse by more than 0.01 on any of the six noise seeds. | noise_s0 0.085 (ref 0.199); noise_s1 0.186 (ref 0.138); noise_s2 0.208 (ref 0.182); noise_s3 0.396 (ref 0.359); noise_s4 0.299 (ref 0.333); noise_s5 0.220 (ref 0.132) |
| OA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | identity/row_6 yaw +8 pos +0.070; loop/row_6 yaw +8 pos +0.063; later_start_a/row_5 yaw +18 pos +0.069; later_start_a/row_6 yaw +27 pos +0.017; noise_s1/row_3 yaw +0 pos +0.058; noise_s1/side_3 yaw +64 pos +0.003; noise_s2/side_3 yaw +42 pos -0.019; noise_s3/row_6 yaw +37 pos +0.027; noise_s3/side_3 yaw +21 pos -0.020; noise_s4/back_2 yaw +19 pos +0.011; noise_s5/row_6 yaw +31 pos +0.001; noise_s5/side_3 yaw +94 pos +0.009; no_bottom_bias/back_3 yaw +0 pos +0.090; no_bottom_bias/row_6 yaw +43 pos -0.068; no_bottom_bias/side_3 yaw +37 pos +0.008 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| OR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.176 vs parent 0.183 |
| OR2 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.139 vs parent 0.141 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | later_start_a | af_static_fp | 0 | 1 |  |
| parent | noise_s5 | af_static_fp | 0 | 1 |  |
| baseline | later_start_a | af_static_fp | 0 | 1 |  |
| baseline | noise_s5 | af_static_fp | 0 | 1 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (+0.000 / +0.000) | 0.309 (-0.021 / -0.021) | 0.205 (-0.034 / -0.034) | 0.088 (-0.004 / -0.004) | 0.053 (-0.064 / -0.064) | 14 (-11 / -11) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 269.6 (+181.330 / +181.330) |
| loop | 0.093 (-0.004 / -0.004) | 0.302 (-0.014 / -0.014) | 0.184 (-0.067 / -0.067) | 0.064 (-0.007 / -0.007) | 0.027 (-0.087 / -0.087) | 14 (-11 / -11) | 28 (-141 / -141) | 17 (= / =) | 6 (= / =) | 9 (-3 / -3) | 6 (= / =) | 0 (= / =) | 726.4 (+466.510 / +466.510) |
| speed_1p5 | 0.140 (-0.001 / -0.001) | 0.387 (-0.047 / -0.047) | 0.294 (+0.009 / +0.009) | 0.120 (-0.001 / -0.001) | 0.123 (-0.001 / -0.001) | 7 (-2 / -2) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 145.7 (+85.550 / +85.550) |
| later_start_a | 0.120 (+0.008 / +0.008) | 0.279 (-0.009 / -0.009) | 0.407 (+0.115 / +0.115) | 0.120 (+0.004 / +0.004) | 0.244 (+0.056 / +0.056) | 8 (+1 / +1) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 157.6 (+95.160 / +95.160) |
| noise_s0 | 0.106 (-0.029 / -0.029) | 0.282 (-0.095 / -0.095) | 0.216 (-0.183 / -0.183) | 0.079 (-0.027 / -0.027) | 0.085 (-0.115 / -0.115) | 15 (+1 / +1) | 64 (-71 / -71) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 138.5 (+75.290 / +75.290) |
| noise_s1 | 0.134 (+0.005 / +0.005) | 0.328 (-0.027 / -0.027) | 0.338 (+0.042 / +0.042) | 0.108 (+0.005 / +0.005) | 0.186 (+0.048 / +0.048) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 160.6 (+92.470 / +92.470) |
| noise_s2 | 0.138 (-0.006 / -0.006) | 0.385 (+0.015 / +0.015) | 0.377 (+0.059 / +0.059) | 0.110 (-0.006 / -0.006) | 0.208 (+0.026 / +0.026) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 149.4 (+85.620 / +85.620) |
| noise_s3 | 0.146 (-0.002 / -0.002) | 0.353 (-0.015 / -0.015) | 0.512 (+0.066 / +0.066) | 0.128 (-0.001 / -0.001) | 0.396 (+0.037 / +0.037) | 5 (-5 / -5) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 145.8 (+80.630 / +80.630) |
| noise_s4 | 0.176 (-0.001 / -0.001) | 0.564 (-0.001 / -0.001) | 0.382 (-0.034 / -0.034) | 0.159 (-0.002 / -0.002) | 0.299 (-0.034 / -0.034) | 4 (-10 / -10) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 161.8 (+96.930 / +96.930) |
| noise_s5 | 0.136 (+0.000 / +0.000) | 0.325 (-0.003 / -0.003) | 0.442 (+0.149 / +0.149) | 0.121 (-0.003 / -0.003) | 0.220 (+0.088 / +0.088) | 13 (-1 / -1) | 140 (-10 / -10) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 12 (= / =) | 0 (= / =) | 153.7 (+94.690 / +94.690) |
| no_bottom_bias | 0.228 (+0.005 / +0.005) | 0.502 (+0.017 / +0.017) | 0.232 (-0.078 / -0.078) | 0.188 (+0.000 / +0.000) | 0.095 (-0.030 / -0.030) | 7 (-2 / -2) | 81 (-40 / -40) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 228.0 (+132.990 / +132.990) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.047, off_pos_p95 0.237, off_yaw_mean 0.154, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 9.060

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.113
- speed_1p5: off_yaw_mean 0.284 -> 0.294
- later_start_a: off_pos_mean 0.112 -> 0.120
- later_start_a: off_yaw_mean 0.292 -> 0.407
- later_start_a: af_pos_mean 0.115 -> 0.120
- later_start_a: af_yaw45_share 0.188 -> 0.244
- later_start_a: af_yaw_flips 7 -> 8
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: af_yaw_flips 14 -> 15
- noise_s1: off_pos_mean 0.129 -> 0.134
- noise_s1: off_yaw_mean 0.296 -> 0.338
- noise_s1: af_pos_mean 0.103 -> 0.108
- noise_s1: af_yaw45_share 0.138 -> 0.186
- noise_s2: off_pos_p95 0.371 -> 0.385
- noise_s2: off_yaw_mean 0.317 -> 0.377
- noise_s2: af_yaw45_share 0.182 -> 0.208
- noise_s3: off_yaw_mean 0.447 -> 0.512
- noise_s3: af_yaw45_share 0.359 -> 0.396
- noise_s5: off_pos_mean 0.136 -> 0.136
- noise_s5: off_yaw_mean 0.293 -> 0.442
- noise_s5: af_yaw45_share 0.132 -> 0.220
- no_bottom_bias: off_pos_mean 0.223 -> 0.228
- no_bottom_bias: off_pos_p95 0.485 -> 0.502
- no_bottom_bias: af_pos_mean 0.187 -> 0.188

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.092 |
| identity | row_6 | 16 -> 24 | 12 -> 4 | 0.173 -> 0.243 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.055 |
| loop | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.064 |
| loop | row_6 | 16 -> 24 | 12 -> 4 | 0.114 -> 0.177 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| speed_1p5 | row_6 | 1 -> 0 | 2 -> 0 | 0.315 -> 0.338 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.268 |
| later_start_a | row_6 | 0 -> 27 | 0 -> 6 | 0.104 -> 0.121 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.092 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.325 -> 0.169 |
| noise_s0 | row_6 | 43 -> 33 | 2 -> 4 | 0.098 -> 0.064 |
| noise_s0 | side_3 | 16 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.241 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.336 -> 0.300 |
| noise_s1 | row_6 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.150 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.061 -> 0.065 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.210 -> 0.179 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.160 |
| noise_s2 | side_3 | 77 -> 119 | 2 -> 4 | 0.083 -> 0.064 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.186 |
| noise_s3 | row_6 | 61 -> 98 | 4 -> 1 | 0.198 -> 0.225 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.091 -> 0.071 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.141 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.362 -> 0.367 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_5 | 150 -> 143 | 0 -> 2 | 0.275 -> 0.249 |
| noise_s5 | row_6 | 5 -> 36 | 4 -> 2 | 0.136 -> 0.138 |
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.120 -> 0.129 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.368 -> 0.458 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.172 -> 0.143 |
| no_bottom_bias | row_6 | 44 -> 87 | 6 -> 3 | 0.383 -> 0.315 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.092 |
| identity | row_6 | 16 -> 24 | 12 -> 4 | 0.173 -> 0.243 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.055 |
| loop | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.064 |
| loop | row_6 | 16 -> 24 | 12 -> 4 | 0.114 -> 0.177 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.102 -> 0.062 |
| speed_1p5 | row_6 | 1 -> 0 | 2 -> 0 | 0.315 -> 0.338 |
| later_start_a | row_5 | 87 -> 105 | 2 -> 0 | 0.199 -> 0.268 |
| later_start_a | row_6 | 0 -> 27 | 0 -> 6 | 0.104 -> 0.121 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.092 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.325 -> 0.169 |
| noise_s0 | row_6 | 43 -> 33 | 2 -> 4 | 0.098 -> 0.064 |
| noise_s0 | side_3 | 16 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.183 -> 0.241 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.336 -> 0.300 |
| noise_s1 | row_6 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.150 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.061 -> 0.065 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.210 -> 0.179 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.160 |
| noise_s2 | side_3 | 77 -> 119 | 2 -> 4 | 0.083 -> 0.064 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.186 |
| noise_s3 | row_6 | 61 -> 98 | 4 -> 1 | 0.198 -> 0.225 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.091 -> 0.071 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.141 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.294 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.362 -> 0.367 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_5 | 150 -> 143 | 0 -> 2 | 0.275 -> 0.249 |
| noise_s5 | row_6 | 5 -> 36 | 4 -> 2 | 0.136 -> 0.138 |
| noise_s5 | side_3 | 16 -> 110 | 4 -> 3 | 0.120 -> 0.129 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.368 -> 0.458 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.172 -> 0.143 |
| no_bottom_bias | row_6 | 44 -> 87 | 6 -> 3 | 0.383 -> 0.315 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 6.2-6.6 s (5), row_6 7.0-8.8 s (19), side_3 11.8-12.7 s (10), side_3 13.5-13.9 s (5). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 6.2-6.6 s (5), row_6 7.0-8.8 s (19), side_3 11.8-12.7 s (10), side_3 13.5-13.9 s (5). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-7.4 s (53), row_6 2.3-4.1 s (19), row_6 4.4-4.5 s (2), row_6 6.0-6.5 s (6). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_6 3.5-5.3 s (19), row_6 6.0-7.3 s (14), side_3 7.9-7.9 s (1), back_2 8.7-15.0 s (64), side_3 13.1-13.3 s (3). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 2.2-4.9 s (28), side_3 6.8-13.4 s (67). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), side_3 1.3-1.7 s (5), side_3 2.4-13.7 s (114), row_6 6.2-6.2 s (1). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 5.3-15.0 s (98), back_2 6.8-14.1 s (74), side_3 7.9-15.0 s (72). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-13.2 s (103), row_2 5.0-5.5 s (6). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-14.0 s (140), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), side_3 0.8-4.0 s (33), row_2 4.8-5.0 s (3), row_6 7.0-10.5 s (36), side_3 7.4-15.0 s (77), row_5 14.8-15.0 s (3). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_6 3.4-3.9 s (6), row_6 7.0-15.0 s (81), side_3 8.1-11.7 s (37). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

4 jobs on 4 CPUs; load average start [0.78, 0.91, 0.69], end [1.22, 2.69, 2.8].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 269.6 | 269.2 | 1419.9 | 3756.3 | 6396.4 | 88.240 |
| loop | 726.4 | 734.1 | 2086.6 | 5299.9 | 7910.1 | 259.9 |
| speed_1p5 | 145.7 | 148.8 | 1249.6 | 2784.8 | 4055.9 | 60.170 |
| later_start_a | 157.6 | 159.0 | 1371.0 | 2781.8 | 3363.4 | 62.420 |
| noise_s0 | 138.5 | 133.1 | 753.9 | 1878.8 | 2545.6 | 63.200 |
| noise_s1 | 160.6 | 158.7 | 878.8 | 2295.3 | 2889.2 | 68.090 |
| noise_s2 | 149.4 | 153.8 | 917.5 | 2172.2 | 3588.5 | 63.770 |
| noise_s3 | 145.8 | 148.4 | 813.6 | 2246.9 | 3192.0 | 65.140 |
| noise_s4 | 161.8 | 161.6 | 925.8 | 2569.2 | 3371.9 | 64.830 |
| noise_s5 | 153.7 | 152.3 | 810.1 | 2330.7 | 3456.2 | 59.030 |
| no_bottom_bias | 228.0 | 232.6 | 1409.3 | 2752.7 | 4047.4 | 95.000 |

