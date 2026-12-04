# c01_ceiling_no_false_boxes vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: False boxes cause the duplicate person and the ghost tracks, and little of the position and yaw error.
- Expected effect: Extra-person images and static false positives near zero; position and yaw change within the seed band.
- Code: 7d46ac3fe47f; inputs: ceiling / no_false_boxes; held out, not run: -
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| CA1 | True | Duplicate person explained: at most 5 extra-person images over all variants (baseline 53). | sum over 8: 0 |
| CA2 | False | False boxes material for yaw: wrong-yaw share falls by 0.03 or more (mean). | mean over 8: 0.151 vs baseline 0.148 |
| CA3 | False | False boxes material for position: official position mean falls by 1 cm or more (mean). | mean over 8: 0.136 vs baseline 0.136 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity__no_false_boxes | af_static_missed | 6 | 7 |  |
| parent | loop__no_false_boxes | af_static_missed | 6 | 7 |  |
| parent | speed_1p5__no_false_boxes | af_static_missed | 7 | 8 |  |
| parent | noise_s0__no_false_boxes | af_static_missed | 8 | 9 |  |
| parent | noise_s1__no_false_boxes | af_static_missed | 11 | 14 |  |
| parent | noise_s2__no_false_boxes | af_static_missed | 12 | 13 |  |
| parent | no_bottom_bias__no_false_boxes | af_static_missed | 6 | 7 |  |
| baseline | identity__no_false_boxes | af_static_missed | 6 | 7 |  |
| baseline | loop__no_false_boxes | af_static_missed | 6 | 7 |  |
| baseline | speed_1p5__no_false_boxes | af_static_missed | 7 | 8 |  |
| baseline | noise_s0__no_false_boxes | af_static_missed | 8 | 9 |  |
| baseline | noise_s1__no_false_boxes | af_static_missed | 11 | 14 |  |
| baseline | noise_s2__no_false_boxes | af_static_missed | 12 | 13 |  |
| baseline | no_bottom_bias__no_false_boxes | af_static_missed | 6 | 7 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity__no_false_boxes | 0.112 (-0.001 / -0.001) | 0.330 (= / =) | 0.236 (-0.003 / -0.003) | 0.092 (-0.000 / -0.000) | 0.118 (+0.002 / +0.002) | 25 (= / =) | 80 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 7 (+1 / +1) | 0 (= / =) | 78.350 (-5.870 / -5.870) |
| loop__no_false_boxes | 0.098 (+0.001 / +0.001) | 0.316 (= / =) | 0.244 (-0.008 / -0.008) | 0.072 (+0.001 / +0.001) | 0.115 (+0.001 / +0.001) | 25 (= / =) | 170 (+1 / +1) | 0 (-17 / -17) | 0 (-6 / -6) | 0 (-12 / -12) | 7 (+1 / +1) | 0 (= / =) | 189.7 (-15.930 / -15.930) |
| speed_1p5__no_false_boxes | 0.142 (+0.002 / +0.002) | 0.442 (+0.008 / +0.008) | 0.281 (+0.000 / +0.000) | 0.122 (+0.002 / +0.002) | 0.124 (+0.000 / +0.000) | 9 (= / =) | 99 (= / =) | 0 (-8 / -8) | 0 (-2 / -2) | 0 (-1 / -1) | 8 (+1 / +1) | 0 (= / =) | 48.800 (-4.870 / -4.870) |
| later_start_a__no_false_boxes | 0.112 (+0.001 / +0.001) | 0.285 (-0.003 / -0.003) | 0.290 (+0.010 / +0.010) | 0.116 (+0.001 / +0.001) | 0.184 (+0.001 / +0.001) | 7 (= / =) | 63 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 49.780 (-6.510 / -6.510) |
| noise_s0__no_false_boxes | 0.132 (-0.003 / -0.003) | 0.378 (= / =) | 0.386 (-0.012 / -0.012) | 0.106 (-0.001 / -0.001) | 0.191 (-0.007 / -0.007) | 12 (-2 / -2) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 9 (+1 / +1) | 0 (= / =) | 56.250 (-6.750 / -6.750) |
| noise_s1__no_false_boxes | 0.131 (+0.001 / +0.001) | 0.361 (= / =) | 0.304 (+0.008 / +0.008) | 0.104 (+0.002 / +0.002) | 0.166 (+0.028 / +0.028) | 5 (= / =) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 14 (+3 / +3) | 0 (= / =) | 57.300 (-3.200 / -3.200) |
| noise_s2__no_false_boxes | 0.141 (-0.003 / -0.003) | 0.394 (+0.011 / +0.011) | 0.315 (-0.002 / -0.002) | 0.114 (-0.002 / -0.002) | 0.182 (+0.000 / +0.000) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 13 (+1 / +1) | 0 (= / =) | 59.430 (-1.400 / -1.400) |
| no_bottom_bias__no_false_boxes | 0.222 (-0.001 / -0.001) | 0.474 (-0.011 / -0.011) | 0.313 (+0.001 / +0.001) | 0.186 (-0.001 / -0.001) | 0.125 (+0.000 / +0.000) | 9 (= / =) | 121 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 7 (+1 / +1) | 0 (= / =) | 77.120 (-7.940 / -7.940) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- identity__no_false_boxes: af_yaw45_share 0.117 -> 0.118
- loop__no_false_boxes: off_pos_mean 0.097 -> 0.098
- loop__no_false_boxes: af_pos_mean 0.071 -> 0.072
- loop__no_false_boxes: af_yaw45_share 0.114 -> 0.115
- loop__no_false_boxes: af_wrong_yaw_longest 169 -> 170
- speed_1p5__no_false_boxes: off_pos_mean 0.140 -> 0.142
- speed_1p5__no_false_boxes: off_pos_p95 0.434 -> 0.442
- speed_1p5__no_false_boxes: off_yaw_mean 0.281 -> 0.281
- speed_1p5__no_false_boxes: af_pos_mean 0.121 -> 0.122
- speed_1p5__no_false_boxes: af_yaw45_share 0.124 -> 0.124
- later_start_a__no_false_boxes: off_pos_mean 0.111 -> 0.112
- later_start_a__no_false_boxes: off_yaw_mean 0.280 -> 0.290
- later_start_a__no_false_boxes: af_pos_mean 0.115 -> 0.116
- later_start_a__no_false_boxes: af_yaw45_share 0.183 -> 0.184
- noise_s1__no_false_boxes: off_pos_mean 0.129 -> 0.131
- noise_s1__no_false_boxes: off_yaw_mean 0.296 -> 0.304
- noise_s1__no_false_boxes: af_pos_mean 0.103 -> 0.104
- noise_s1__no_false_boxes: af_yaw45_share 0.138 -> 0.166
- noise_s2__no_false_boxes: off_pos_p95 0.384 -> 0.394
- noise_s2__no_false_boxes: af_yaw45_share 0.182 -> 0.182
- no_bottom_bias__no_false_boxes: off_yaw_mean 0.312 -> 0.313
- no_bottom_bias__no_false_boxes: af_yaw45_share 0.125 -> 0.125

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| noise_s0__no_false_boxes | side_3 | 14 -> 5 | 5 -> 3 | 0.064 -> 0.073 |
| noise_s1__no_false_boxes | side_3 | 31 -> 68 | 4 -> 4 | 0.062 -> 0.061 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| noise_s0__no_false_boxes | side_3 | 14 -> 5 | 5 -> 3 | 0.064 -> 0.073 |
| noise_s1__no_false_boxes | side_3 | 31 -> 68 | 4 -> 4 | 0.062 -> 0.061 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity__no_false_boxes**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), side_3 7.3-8.0 s (8), row_6 7.4-7.5 s (2), row_6 7.7-7.8 s (2), row_5 13.1-15.0 s (20), side_3 13.1-13.3 s (3). Extra person: none.
- **loop__no_false_boxes**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), side_3 7.3-8.0 s (8), row_6 7.4-7.5 s (2), row_6 7.7-7.8 s (2), row_5 13.1-30.0 s (170), side_3 13.1-13.3 s (3). Extra person: none.
- **speed_1p5__no_false_boxes**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: none.
- **later_start_a__no_false_boxes**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 8.5-10.5 s (21), side_3 8.6-8.8 s (3). Extra person: none.
- **noise_s0__no_false_boxes**: wrong yaw: side_3 0.0-0.2 s (3), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1__no_false_boxes**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-11.7 s (51), side_3 12.6-14.2 s (17). Extra person: none.
- **noise_s2__no_false_boxes**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **no_bottom_bias__no_false_boxes**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: none.

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [1.98, 2.09, 1.82], end [6.55, 5.06, 3.21].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity__no_false_boxes | 78.350 | 77.890 | 498.8 | 842.2 | 1183.8 | 84.220 |
| loop__no_false_boxes | 189.7 | 194.5 | 605.2 | 1160.3 | 1744.0 | 205.6 |
| speed_1p5__no_false_boxes | 48.800 | 49.240 | 429.1 | 873.0 | 1009.1 | 53.670 |
| later_start_a__no_false_boxes | 49.780 | 49.860 | 426.4 | 793.8 | 1398.9 | 56.290 |
| noise_s0__no_false_boxes | 56.250 | 56.520 | 368.6 | 664.1 | 873.7 | 63.000 |
| noise_s1__no_false_boxes | 57.300 | 57.550 | 362.3 | 697.0 | 1116.3 | 60.500 |
| noise_s2__no_false_boxes | 59.430 | 58.940 | 364.2 | 740.2 | 1143.2 | 60.830 |
| no_bottom_bias__no_false_boxes | 77.120 | 76.540 | 479.4 | 849.1 | 1349.0 | 85.060 |

