# it011a_probe_switch_margin_0p0 vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

- Hypothesis: Wrong-yaw episodes are a selection problem: the right orientation is a lower minimum but the switch margin (1.0) keeps the track in the wrong one. If so, the margin moves wrong-yaw images and flips in opposite directions.
- Expected effect: Under the hypothesis: margin 0 fewer wrong-yaw images, more flips; margin 3 the reverse. If neither moves wrong-yaw images by more than the seed band, the wrong orientation has the lower cost and selection tuning cannot fix it.
- Code: 72a99ba6f288; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `params.switch_margin` 1.0 -> 0.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| YA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 8 dev variants. | mean over 8: 0.171 vs parent 0.148 |
| YA2 | False | Wrong-yaw object-images do not rise on at least 7 of 8 variants. | 3 of 8 hold, 7 needed; identity 177 (ref 158); loop 298 (ref 308); speed_1p5 135 (ref 112); later_start_a 178 (ref 154); noise_s0 232 (ref 267); noise_s1 380 (ref 186); noise_s2 245 (ref 245); no_bottom_bias 180 (ref 169) |
| YA3 | False | Not worse on any of the three noise seeds (the seed spread of the baseline is 0.06 on this metric). | noise_s0 0.172 (ref 0.198); noise_s1 0.282 (ref 0.138); noise_s2 0.182 (ref 0.182) |
| YA4 | True | The gain is not one object's: at least 2 objects lose 10 or more wrong-yaw images on some variant. | improved: back_2, row_2, row_5, side_3 |
| YA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any variant. | identity/back_2 yaw +30 pos +0.007; identity/row_5 yaw +12 pos +0.001; loop/back_2 yaw +30 pos +0.004; speed_1p5/back_2 yaw +23 pos -0.001; later_start_a/row_5 yaw +11 pos +0.005; noise_s1/back_2 yaw +52 pos +0.012; noise_s1/side_1 yaw +137 pos +0.167 |
| YA6 | True | In-view position mean (official) not worse by more than 5 mm on the mean over variants. | mean over 8: 0.138 vs parent 0.136 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| YR1 | True | Wrong-yaw share worse by more than 0.01 on the mean over variants. | mean over 8: 0.171 vs parent 0.148 |
| YR2 | False | A wrong-yaw episode 30 or more images longer on any variant (a wrong yaw locked in). | identity 86 (ref 80); loop 86 (ref 169); speed_1p5 99 (ref 99); later_start_a 74 (ref 63); noise_s0 100 (ref 135); noise_s1 150 (ref 150); noise_s2 150 (ref 150); no_bottom_bias 88 (ref 121) |
| YR3 | False | In-view position mean worse by more than 1 cm on the mean over variants. | mean over 8: 0.138 vs parent 0.136 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | noise_s1 | off_mem_pos_mean | 0.057 | 0.111 |  |
| baseline | noise_s1 | off_mem_pos_mean | 0.057 | 0.111 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.118 (+0.005 / +0.005) | 0.330 (= / =) | 0.274 (+0.035 / +0.035) | 0.096 (+0.003 / +0.003) | 0.131 (+0.014 / +0.014) | 31 (+6 / +6) | 86 (+6 / +6) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 82.080 (-2.140 / -2.140) |
| loop | 0.099 (+0.002 / +0.002) | 0.316 (-0.000 / -0.000) | 0.259 (+0.008 / +0.008) | 0.071 (+0.001 / +0.001) | 0.110 (-0.004 / -0.004) | 41 (+16 / +16) | 86 (-83 / -83) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 196.5 (-9.080 / -9.080) |
| speed_1p5 | 0.141 (+0.001 / +0.001) | 0.434 (= / =) | 0.328 (+0.047 / +0.047) | 0.121 (= / =) | 0.150 (+0.025 / +0.025) | 11 (+2 / +2) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 50.740 (-2.930 / -2.930) |
| later_start_a | 0.113 (+0.002 / +0.002) | 0.288 (-0.000 / -0.000) | 0.334 (+0.054 / +0.054) | 0.116 (+0.001 / +0.001) | 0.212 (+0.029 / +0.029) | 13 (+6 / +6) | 74 (+11 / +11) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 52.500 (-3.790 / -3.790) |
| noise_s0 | 0.135 (+0.001 / +0.001) | 0.378 (= / =) | 0.351 (-0.048 / -0.048) | 0.107 (+0.001 / +0.001) | 0.172 (-0.026 / -0.026) | 16 (+2 / +2) | 100 (-35 / -35) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 57.510 (-5.490 / -5.490) |
| noise_s1 | 0.131 (+0.001 / +0.001) | 0.356 (-0.005 / -0.005) | 0.390 (+0.095 / +0.095) | 0.119 (+0.016 / +0.016) | 0.282 (+0.144 / +0.144) | 17 (+12 / +12) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 59.100 (-1.400 / -1.400) |
| noise_s2 | 0.141 (-0.002 / -0.002) | 0.353 (-0.031 / -0.031) | 0.318 (+0.001 / +0.001) | 0.114 (-0.003 / -0.003) | 0.182 (= / =) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 56.950 (-3.880 / -3.880) |
| no_bottom_bias | 0.224 (+0.002 / +0.002) | 0.486 (+0.001 / +0.001) | 0.311 (-0.001 / -0.001) | 0.188 (+0.001 / +0.001) | 0.133 (+0.008 / +0.008) | 17 (+8 / +8) | 88 (-33 / -33) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 75.720 (-9.340 / -9.340) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.118
- identity: off_yaw_mean 0.239 -> 0.274
- identity: af_pos_mean 0.092 -> 0.096
- identity: af_yaw45_share 0.117 -> 0.131
- identity: af_yaw_flips 25 -> 31
- identity: af_wrong_yaw_longest 80 -> 86
- loop: off_pos_mean 0.097 -> 0.099
- loop: off_yaw_mean 0.252 -> 0.259
- loop: af_pos_mean 0.071 -> 0.071
- loop: af_yaw_flips 25 -> 41
- speed_1p5: off_pos_mean 0.140 -> 0.141
- speed_1p5: off_yaw_mean 0.281 -> 0.328
- speed_1p5: af_yaw45_share 0.124 -> 0.150
- speed_1p5: af_yaw_flips 9 -> 11
- later_start_a: off_pos_mean 0.111 -> 0.113
- later_start_a: off_yaw_mean 0.280 -> 0.334
- later_start_a: af_pos_mean 0.115 -> 0.116
- later_start_a: af_yaw45_share 0.183 -> 0.212
- later_start_a: af_yaw_flips 7 -> 13
- later_start_a: af_wrong_yaw_longest 63 -> 74
- noise_s0: off_pos_mean 0.134 -> 0.135
- noise_s0: af_pos_mean 0.106 -> 0.107
- noise_s0: af_yaw_flips 14 -> 16
- noise_s1: off_pos_mean 0.129 -> 0.131
- noise_s1: off_yaw_mean 0.296 -> 0.390
- noise_s1: af_pos_mean 0.103 -> 0.119
- noise_s1: af_yaw45_share 0.138 -> 0.282
- noise_s1: af_yaw_flips 5 -> 17
- noise_s2: off_yaw_mean 0.317 -> 0.318
- no_bottom_bias: off_pos_mean 0.223 -> 0.224
- no_bottom_bias: off_pos_p95 0.485 -> 0.486
- no_bottom_bias: af_pos_mean 0.187 -> 0.188
- no_bottom_bias: af_yaw45_share 0.125 -> 0.133
- no_bottom_bias: af_yaw_flips 9 -> 17

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_2 | 0 -> 30 | 0 -> 4 | 0.074 -> 0.082 |
| identity | row_2 | 32 -> 6 | 4 -> 6 | 0.060 -> 0.055 |
| identity | row_5 | 99 -> 111 | 3 -> 3 | 0.210 -> 0.211 |
| loop | back_2 | 0 -> 30 | 0 -> 4 | 0.051 -> 0.054 |
| loop | row_2 | 32 -> 6 | 4 -> 6 | 0.049 -> 0.046 |
| loop | row_5 | 249 -> 232 | 3 -> 13 | 0.175 -> 0.166 |
| speed_1p5 | back_2 | 0 -> 23 | 0 -> 2 | 0.058 -> 0.058 |
| later_start_a | back_2 | 0 -> 9 | 0 -> 4 | 0.035 -> 0.034 |
| later_start_a | row_2 | 0 -> 4 | 0 -> 2 | 0.101 -> 0.105 |
| later_start_a | row_5 | 83 -> 94 | 2 -> 2 | 0.198 -> 0.203 |
| noise_s0 | back_2 | 64 -> 51 | 1 -> 3 | 0.055 -> 0.059 |
| noise_s0 | row_5 | 135 -> 124 | 1 -> 3 | 0.324 -> 0.321 |
| noise_s0 | side_3 | 14 -> 3 | 5 -> 3 | 0.064 -> 0.060 |
| noise_s1 | back_2 | 0 -> 52 | 0 -> 7 | 0.054 -> 0.066 |
| noise_s1 | row_2 | 0 -> 4 | 0 -> 2 | 0.041 -> 0.041 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.117 -> 0.091 |
| noise_s1 | side_1 | 5 -> 142 | 1 -> 2 | 0.046 -> 0.213 |
| no_bottom_bias | back_2 | 0 -> 8 | 0 -> 2 | 0.301 -> 0.300 |
| no_bottom_bias | row_2 | 4 -> 6 | 2 -> 4 | 0.127 -> 0.128 |
| no_bottom_bias | row_5 | 121 -> 118 | 1 -> 3 | 0.171 -> 0.172 |
| no_bottom_bias | side_1 | 0 -> 4 | 0 -> 2 | 0.038 -> 0.041 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_2 | 0 -> 30 | 0 -> 4 | 0.074 -> 0.082 |
| identity | row_2 | 32 -> 6 | 4 -> 6 | 0.060 -> 0.055 |
| identity | row_5 | 99 -> 111 | 3 -> 3 | 0.210 -> 0.211 |
| loop | back_2 | 0 -> 30 | 0 -> 4 | 0.051 -> 0.054 |
| loop | row_2 | 32 -> 6 | 4 -> 6 | 0.049 -> 0.046 |
| loop | row_5 | 249 -> 232 | 3 -> 13 | 0.175 -> 0.166 |
| speed_1p5 | back_2 | 0 -> 23 | 0 -> 2 | 0.058 -> 0.058 |
| later_start_a | back_2 | 0 -> 9 | 0 -> 4 | 0.035 -> 0.034 |
| later_start_a | row_2 | 0 -> 4 | 0 -> 2 | 0.101 -> 0.105 |
| later_start_a | row_5 | 83 -> 94 | 2 -> 2 | 0.198 -> 0.203 |
| noise_s0 | back_2 | 64 -> 51 | 1 -> 3 | 0.055 -> 0.059 |
| noise_s0 | row_5 | 135 -> 124 | 1 -> 3 | 0.324 -> 0.321 |
| noise_s0 | side_3 | 14 -> 3 | 5 -> 3 | 0.064 -> 0.060 |
| noise_s1 | back_2 | 0 -> 52 | 0 -> 7 | 0.054 -> 0.066 |
| noise_s1 | row_2 | 0 -> 4 | 0 -> 2 | 0.041 -> 0.041 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.117 -> 0.091 |
| noise_s1 | side_1 | 5 -> 142 | 1 -> 2 | 0.046 -> 0.213 |
| no_bottom_bias | back_2 | 0 -> 8 | 0 -> 2 | 0.301 -> 0.300 |
| no_bottom_bias | row_2 | 4 -> 6 | 2 -> 4 | 0.127 -> 0.128 |
| no_bottom_bias | row_5 | 121 -> 118 | 1 -> 3 | 0.171 -> 0.172 |
| no_bottom_bias | side_1 | 0 -> 4 | 0 -> 2 | 0.038 -> 0.041 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-0.6 s (1), side_1 0.9-1.2 s (4), row_5 3.0-11.5 s (86), row_2 4.5-4.5 s (1), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), back_2 8.1-8.3 s (3), back_2 8.8-11.4 s (27), row_5 12.6-15.0 s (25), side_3 13.1-13.3 s (3). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-0.6 s (1), side_1 0.9-1.2 s (4), row_5 3.0-11.5 s (86), row_2 4.5-4.5 s (1), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), back_2 8.1-8.3 s (3), back_2 8.8-11.4 s (27), row_5 12.6-19.1 s (66), side_3 13.1-13.3 s (3), row_5 19.4-19.8 s (5), row_5 21.3-24.0 s (28), row_5 24.8-24.9 s (2), row_5 25.2-26.8 s (17), row_5 27.3-30.0 s (28). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6), back_2 5.3-7.5 s (23). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-7.4 s (74), side_3 0.1-2.0 s (20), row_2 1.2-1.5 s (4), back_2 2.0-2.4 s (5), side_3 2.2-6.9 s (48), back_2 3.3-3.6 s (4), row_5 8.6-10.5 s (20), side_3 8.6-8.8 s (3). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-11.5 s (100), row_6 4.1-8.3 s (43), side_3 7.9-7.9 s (1), back_2 8.1-11.7 s (37), row_5 12.7-15.0 s (24), back_2 13.7-15.0 s (14). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_1 1.4-15.0 s (137), row_2 5.2-5.5 s (4), row_6 6.2-6.2 s (1), side_3 6.7-8.0 s (14), back_2 8.9-9.0 s (2), back_2 9.4-11.0 s (17), back_2 11.5-11.7 s (3), back_2 12.1-15.0 s (30), side_3 12.6-14.2 s (17). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), side_1 0.9-1.2 s (4), row_5 3.0-11.7 s (88), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_2 4.7-4.8 s (2), back_2 6.6-7.3 s (8), row_6 8.2-8.3 s (2), row_5 12.1-15.0 s (30). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [5.08, 7.39, 6.5], end [4.19, 6.62, 6.47].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 82.080 | 81.630 | 520.0 | 895.8 | 1230.8 | 84.220 |
| loop | 196.5 | 201.3 | 625.9 | 1151.2 | 1377.2 | 205.6 |
| speed_1p5 | 50.740 | 51.780 | 479.0 | 843.4 | 1073.4 | 53.670 |
| later_start_a | 52.500 | 52.140 | 430.9 | 852.1 | 1458.0 | 56.290 |
| noise_s0 | 57.510 | 57.920 | 381.4 | 695.9 | 913.4 | 63.000 |
| noise_s1 | 59.100 | 58.810 | 372.3 | 678.9 | 1081.2 | 60.500 |
| noise_s2 | 56.950 | 57.410 | 351.5 | 706.8 | 1184.0 | 60.830 |
| no_bottom_bias | 75.720 | 75.800 | 470.9 | 838.6 | 1382.3 | 85.060 |

