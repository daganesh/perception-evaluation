# it011b_probe_switch_margin_3p0 vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: Wrong-yaw episodes are a selection problem: the right orientation is a lower minimum but the switch margin (1.0) keeps the track in the wrong one. If so, the margin moves wrong-yaw images and flips in opposite directions.
- Expected effect: Under the hypothesis: margin 0 fewer wrong-yaw images, more flips; margin 3 the reverse. If neither moves wrong-yaw images by more than the seed band, the wrong orientation has the lower cost and selection tuning cannot fix it.
- Code: 27bad72c5604; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `params.switch_margin` 1.0 -> 3.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| YA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 8 dev variants. | mean over 8: 0.156 vs parent 0.148 |
| YA2 | False | Wrong-yaw object-images do not rise on at least 7 of 8 variants. | 5 of 8 hold, 7 needed; identity 153 (ref 158); loop 241 (ref 308); speed_1p5 205 (ref 112); later_start_a 120 (ref 154); noise_s0 283 (ref 267); noise_s1 231 (ref 186); noise_s2 245 (ref 245); no_bottom_bias 149 (ref 169) |
| YA3 | False | Not worse on any of the three noise seeds (the seed spread of the baseline is 0.06 on this metric). | noise_s0 0.210 (ref 0.198); noise_s1 0.172 (ref 0.138); noise_s2 0.182 (ref 0.182) |
| YA4 | True | The gain is not one object's: at least 2 objects lose 10 or more wrong-yaw images on some variant. | improved: row_5, side_3 |
| YA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any variant. | identity/row_2 yaw +15 pos +0.018; loop/row_2 yaw +15 pos +0.009; speed_1p5/side_1 yaw +92 pos +0.163; noise_s0/row_6 yaw +16 pos -0.002; noise_s1/side_3 yaw +45 pos +0.035 |
| YA6 | True | In-view position mean (official) not worse by more than 5 mm on the mean over variants. | mean over 8: 0.136 vs parent 0.136 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| YR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over variants. | mean over 8: 0.156 vs parent 0.148 |
| YR2 | False | A wrong-yaw episode 30 or more images longer on any variant (a wrong yaw locked in). | identity 80 (ref 80); loop 88 (ref 169); speed_1p5 99 (ref 99); later_start_a 65 (ref 63); noise_s0 135 (ref 135); noise_s1 150 (ref 150); noise_s2 150 (ref 150); no_bottom_bias 80 (ref 121) |
| YR3 | False | In-view position mean worse by more than 1 cm on the mean over variants. | mean over 8: 0.136 vs parent 0.136 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | speed_1p5 | off_mem_pos_mean | 0.083 | 0.135 |  |
| baseline | speed_1p5 | off_mem_pos_mean | 0.083 | 0.135 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.114 (+0.002 / +0.002) | 0.330 (= / =) | 0.238 (-0.001 / -0.001) | 0.093 (+0.001 / +0.001) | 0.113 (-0.004 / -0.004) | 22 (-3 / -3) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 79.920 (-4.300 / -4.300) |
| loop | 0.098 (+0.001 / +0.001) | 0.316 (= / =) | 0.204 (-0.048 / -0.048) | 0.071 (+0.000 / +0.000) | 0.089 (-0.025 / -0.025) | 23 (-2 / -2) | 88 (-81 / -81) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 187.4 (-18.200 / -18.200) |
| speed_1p5 | 0.135 (-0.004 / -0.004) | 0.434 (= / =) | 0.273 (-0.008 / -0.008) | 0.132 (+0.011 / +0.011) | 0.227 (+0.103 / +0.103) | 8 (-1 / -1) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 49.310 (-4.360 / -4.360) |
| later_start_a | 0.112 (+0.001 / +0.001) | 0.288 (= / =) | 0.287 (+0.007 / +0.007) | 0.113 (-0.002 / -0.002) | 0.143 (-0.040 / -0.040) | 7 (= / =) | 65 (+2 / +2) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 52.130 (-4.160 / -4.160) |
| noise_s0 | 0.128 (-0.006 / -0.006) | 0.378 (= / =) | 0.392 (-0.007 / -0.007) | 0.100 (-0.006 / -0.006) | 0.210 (+0.012 / +0.012) | 16 (+2 / +2) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 56.000 (-7.000 / -7.000) |
| noise_s1 | 0.130 (+0.001 / +0.001) | 0.361 (= / =) | 0.305 (+0.010 / +0.010) | 0.105 (+0.002 / +0.002) | 0.172 (+0.033 / +0.033) | 3 (-2 / -2) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 56.960 (-3.540 / -3.540) |
| noise_s2 | 0.142 (-0.001 / -0.001) | 0.384 (= / =) | 0.313 (-0.004 / -0.004) | 0.115 (-0.001 / -0.001) | 0.182 (= / =) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 56.860 (-3.970 / -3.970) |
| no_bottom_bias | 0.226 (+0.003 / +0.003) | 0.485 (= / =) | 0.279 (-0.033 / -0.033) | 0.189 (+0.002 / +0.002) | 0.110 (-0.015 / -0.015) | 11 (+2 / +2) | 80 (-41 / -41) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 75.440 (-9.620 / -9.620) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.114
- identity: af_pos_mean 0.092 -> 0.093
- loop: off_pos_mean 0.097 -> 0.098
- loop: af_pos_mean 0.071 -> 0.071
- speed_1p5: af_pos_mean 0.121 -> 0.132
- speed_1p5: af_yaw45_share 0.124 -> 0.227
- later_start_a: off_pos_mean 0.111 -> 0.112
- later_start_a: off_yaw_mean 0.280 -> 0.287
- later_start_a: af_wrong_yaw_longest 63 -> 65
- noise_s0: af_yaw45_share 0.198 -> 0.210
- noise_s0: af_yaw_flips 14 -> 16
- noise_s1: off_pos_mean 0.129 -> 0.130
- noise_s1: off_yaw_mean 0.296 -> 0.305
- noise_s1: af_pos_mean 0.103 -> 0.105
- noise_s1: af_yaw45_share 0.138 -> 0.172
- no_bottom_bias: off_pos_mean 0.223 -> 0.226
- no_bottom_bias: af_pos_mean 0.187 -> 0.189
- no_bottom_bias: af_yaw_flips 9 -> 11

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 47 | 4 -> 4 | 0.060 -> 0.077 |
| identity | row_5 | 99 -> 80 | 3 -> 2 | 0.210 -> 0.202 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 47 | 4 -> 4 | 0.049 -> 0.058 |
| loop | row_5 | 249 -> 168 | 3 -> 3 | 0.175 -> 0.152 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.063 |
| speed_1p5 | side_1 | 3 -> 95 | 2 -> 1 | 0.070 -> 0.233 |
| later_start_a | side_3 | 71 -> 37 | 5 -> 5 | 0.069 -> 0.044 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.100 |
| noise_s0 | row_6 | 43 -> 59 | 2 -> 4 | 0.098 -> 0.096 |
| noise_s1 | side_3 | 31 -> 76 | 4 -> 2 | 0.062 -> 0.096 |
| no_bottom_bias | row_5 | 121 -> 101 | 1 -> 3 | 0.171 -> 0.176 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 47 | 4 -> 4 | 0.060 -> 0.077 |
| identity | row_5 | 99 -> 80 | 3 -> 2 | 0.210 -> 0.202 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.042 |
| loop | row_2 | 32 -> 47 | 4 -> 4 | 0.049 -> 0.058 |
| loop | row_5 | 249 -> 168 | 3 -> 3 | 0.175 -> 0.152 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.038 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.063 |
| speed_1p5 | side_1 | 3 -> 95 | 2 -> 1 | 0.070 -> 0.233 |
| later_start_a | side_3 | 71 -> 37 | 5 -> 5 | 0.069 -> 0.044 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.100 |
| noise_s0 | row_6 | 43 -> 59 | 2 -> 4 | 0.098 -> 0.096 |
| noise_s1 | side_3 | 31 -> 76 | 4 -> 2 | 0.062 -> 0.096 |
| no_bottom_bias | row_5 | 121 -> 101 | 1 -> 3 | 0.171 -> 0.176 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-4.8 s (43), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-4.8 s (43), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 21.3-30.0 s (88). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-10.0 s (95), row_2 3.4-3.7 s (4), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.5 s (65), side_3 0.1-2.0 s (20), side_3 2.2-3.5 s (14), side_3 8.6-8.8 s (3), row_5 8.8-10.5 s (18). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.6 s (5), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 5.3-6.2 s (10), side_3 7.9-8.0 s (2), back_2 8.9-15.0 s (62), row_6 9.1-10.6 s (16). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-14.2 s (76). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-10.9 s (80), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2), row_5 13.0-15.0 s (21). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [3.62, 6.42, 6.4], end [4.89, 6.47, 6.48].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 79.920 | 79.640 | 509.8 | 866.8 | 1112.9 | 84.220 |
| loop | 187.4 | 191.3 | 609.9 | 1114.1 | 1368.3 | 205.6 |
| speed_1p5 | 49.310 | 49.160 | 449.2 | 834.1 | 1143.5 | 53.670 |
| later_start_a | 52.130 | 52.870 | 447.9 | 833.0 | 1656.5 | 56.290 |
| noise_s0 | 56.000 | 56.080 | 364.4 | 640.5 | 877.1 | 63.000 |
| noise_s1 | 56.960 | 56.810 | 359.5 | 651.1 | 1087.6 | 60.500 |
| noise_s2 | 56.860 | 56.840 | 346.9 | 682.0 | 1107.6 | 60.830 |
| no_bottom_bias | 75.440 | 75.610 | 473.3 | 860.4 | 1471.2 | 85.060 |

