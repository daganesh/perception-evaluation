# c05_fill_missing_noisy vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: c03's gain is partly more views and partly perfect views. Restoring the same boxes with detector-like edges still lowers static position error and the wrong-yaw share materially, and keeps at least half of c03's gain. The duplicate tracks of c03 come from the extra boxes feeding tracks born from false boxes, not from the perfect edges, so they persist.
- Expected effect: Static position error and wrong-yaw share between the baseline's and c03's, nearer to c03's than half way; duplicate object-images far above the baseline's.
- Code: be214a0acf4d; inputs: ceiling / fill_missing_noisy; held out, not run: -
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| NA1 | False | More views are material for position: all-images static position mean falls by 1 cm or more (mean over the 11 variants). | mean over 11: 0.117 vs baseline 0.120 |
| NA2 | False | More views are material for yaw: wrong-yaw share falls by 0.03 or more (mean over the 11 variants). | mean over 11: 0.177 vs baseline 0.182 |
| NA3 | False | At least half of c03's position gain survives noisy boxes: all-images position mean over the 8 variants c03 ran at most 0.0996 m (baseline 0.1138, c03 0.0853). | mean over 8: 0.112 |
| NA4 | False | At least half of c03's wrong-yaw gain survives: share over the same 8 variants at most 0.1133 (baseline 0.1476, c03 0.0790). | mean over 8: 0.144 |
| NA5 | True | The duplicate-object problem persists: at least 50 static duplicate object-images summed over the 8 variants c03 ran (baseline 5, c03 211). | sum over 8: 73 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| NR1 | False | Restored noisy boxes make position worse: all-images position mean up by more than 5 mm (mean over the 11 variants). | mean over 11: 0.117 vs baseline 0.120 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity__fill_missing_noisy | off_dup | 0 | 3 |  |
| parent | identity__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| parent | identity__fill_missing_noisy | af_static_dup | 1 | 15 |  |
| parent | loop__fill_missing_noisy | off_dup | 0 | 2 |  |
| parent | loop__fill_missing_noisy | af_static_fp | 12 | 14 |  |
| parent | loop__fill_missing_noisy | af_static_dup | 1 | 8 |  |
| parent | loop__fill_missing_noisy | af_id_switches | 0 | 2 |  |
| parent | speed_1p5__fill_missing_noisy | off_fp | 2 | 4 |  |
| parent | speed_1p5__fill_missing_noisy | af_static_fp | 1 | 5 |  |
| parent | speed_1p5__fill_missing_noisy | af_static_dup | 0 | 1 |  |
| parent | later_start_a__fill_missing_noisy | off_dup | 0 | 3 |  |
| parent | later_start_a__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| parent | later_start_a__fill_missing_noisy | af_static_dup | 1 | 19 |  |
| parent | noise_s0__fill_missing_noisy | off_fp | 0 | 1 |  |
| parent | noise_s0__fill_missing_noisy | off_dup | 0 | 4 |  |
| parent | noise_s0__fill_missing_noisy | af_static_fp | 0 | 4 |  |
| parent | noise_s0__fill_missing_noisy | af_static_dup | 1 | 19 |  |
| parent | noise_s0__fill_missing_noisy | off_id_switches | 0 | 2 |  |
| parent | noise_s0__fill_missing_noisy | af_id_switches | 0 | 2 |  |
| parent | noise_s1__fill_missing_noisy | off_dup | 0 | 1 |  |
| parent | noise_s1__fill_missing_noisy | af_static_dup | 0 | 5 |  |
| parent | noise_s1__fill_missing_noisy | off_mem_pos_mean | 0.057 | 0.069 |  |
| parent | noise_s3__fill_missing_noisy | off_dup | 0 | 1 |  |
| parent | noise_s3__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| parent | noise_s3__fill_missing_noisy | af_static_dup | 1 | 7 |  |
| parent | noise_s4__fill_missing_noisy | off_dup | 0 | 3 |  |
| parent | noise_s4__fill_missing_noisy | af_static_dup | 0 | 15 |  |
| parent | noise_s4__fill_missing_noisy | af_id_switches | 1 | 2 |  |
| parent | noise_s5__fill_missing_noisy | off_dup | 0 | 1 |  |
| parent | noise_s5__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| parent | noise_s5__fill_missing_noisy | af_static_dup | 1 | 7 |  |
| parent | noise_s5__fill_missing_noisy | off_mem_pos_mean | 0.101 | 0.135 |  |
| parent | no_bottom_bias__fill_missing_noisy | off_fp | 1 | 2 |  |
| parent | no_bottom_bias__fill_missing_noisy | off_dup | 0 | 1 |  |
| parent | no_bottom_bias__fill_missing_noisy | af_static_fp | 0 | 3 |  |
| parent | no_bottom_bias__fill_missing_noisy | af_static_dup | 1 | 6 |  |
| baseline | identity__fill_missing_noisy | off_dup | 0 | 3 |  |
| baseline | identity__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| baseline | identity__fill_missing_noisy | af_static_dup | 1 | 15 |  |
| baseline | loop__fill_missing_noisy | off_dup | 0 | 2 |  |
| baseline | loop__fill_missing_noisy | af_static_fp | 12 | 14 |  |
| baseline | loop__fill_missing_noisy | af_static_dup | 1 | 8 |  |
| baseline | loop__fill_missing_noisy | af_id_switches | 0 | 2 |  |
| baseline | speed_1p5__fill_missing_noisy | off_fp | 2 | 4 |  |
| baseline | speed_1p5__fill_missing_noisy | af_static_fp | 1 | 5 |  |
| baseline | speed_1p5__fill_missing_noisy | af_static_dup | 0 | 1 |  |
| baseline | later_start_a__fill_missing_noisy | off_dup | 0 | 3 |  |
| baseline | later_start_a__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| baseline | later_start_a__fill_missing_noisy | af_static_dup | 1 | 19 |  |
| baseline | noise_s0__fill_missing_noisy | off_fp | 0 | 1 |  |
| baseline | noise_s0__fill_missing_noisy | off_dup | 0 | 4 |  |
| baseline | noise_s0__fill_missing_noisy | af_static_fp | 0 | 4 |  |
| baseline | noise_s0__fill_missing_noisy | af_static_dup | 1 | 19 |  |
| baseline | noise_s0__fill_missing_noisy | off_id_switches | 0 | 2 |  |
| baseline | noise_s0__fill_missing_noisy | af_id_switches | 0 | 2 |  |
| baseline | noise_s1__fill_missing_noisy | off_dup | 0 | 1 |  |
| baseline | noise_s1__fill_missing_noisy | af_static_dup | 0 | 5 |  |
| baseline | noise_s1__fill_missing_noisy | off_mem_pos_mean | 0.057 | 0.069 |  |
| baseline | noise_s3__fill_missing_noisy | off_dup | 0 | 1 |  |
| baseline | noise_s3__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| baseline | noise_s3__fill_missing_noisy | af_static_dup | 1 | 7 |  |
| baseline | noise_s4__fill_missing_noisy | off_dup | 0 | 3 |  |
| baseline | noise_s4__fill_missing_noisy | af_static_dup | 0 | 15 |  |
| baseline | noise_s4__fill_missing_noisy | af_id_switches | 1 | 2 |  |
| baseline | noise_s5__fill_missing_noisy | off_dup | 0 | 1 |  |
| baseline | noise_s5__fill_missing_noisy | af_static_fp | 0 | 1 |  |
| baseline | noise_s5__fill_missing_noisy | af_static_dup | 1 | 7 |  |
| baseline | noise_s5__fill_missing_noisy | off_mem_pos_mean | 0.101 | 0.135 |  |
| baseline | no_bottom_bias__fill_missing_noisy | off_fp | 1 | 2 |  |
| baseline | no_bottom_bias__fill_missing_noisy | off_dup | 0 | 1 |  |
| baseline | no_bottom_bias__fill_missing_noisy | af_static_fp | 0 | 3 |  |
| baseline | no_bottom_bias__fill_missing_noisy | af_static_dup | 1 | 6 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity__fill_missing_noisy | 0.116 (+0.003 / +0.003) | 0.322 (-0.007 / -0.007) | 0.300 (+0.061 / +0.061) | 0.095 (+0.003 / +0.003) | 0.137 (+0.020 / +0.020) | 14 (-11 / -11) | 124 (+44 / +44) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 5 (-1 / -1) | 0 (= / =) | 124.7 (+29.420 / +29.420) |
| loop__fill_missing_noisy | 0.091 (-0.006 / -0.006) | 0.337 (+0.021 / +0.021) | 0.222 (-0.029 / -0.029) | 0.067 (-0.003 / -0.003) | 0.123 (+0.009 / +0.009) | 13 (-12 / -12) | 196 (+27 / +27) | 17 (= / =) | 6 (= / =) | 14 (+2 / +2) | 5 (-1 / -1) | 2 (+2 / +2) | 292.8 (+57.320 / +57.320) |
| speed_1p5__fill_missing_noisy | 0.127 (-0.013 / -0.013) | 0.428 (-0.006 / -0.006) | 0.256 (-0.025 / -0.025) | 0.110 (-0.011 / -0.011) | 0.112 (-0.013 / -0.013) | 24 (+15 / +15) | 70 (-29 / -29) | 8 (= / =) | 4 (+2 / +2) | 5 (+4 / +4) | 5 (-2 / -2) | 0 (= / =) | 70.740 (+16.120 / +16.120) |
| later_start_a__fill_missing_noisy | 0.103 (-0.008 / -0.008) | 0.266 (-0.022 / -0.022) | 0.292 (+0.012 / +0.012) | 0.108 (-0.006 / -0.006) | 0.187 (+0.004 / +0.004) | 16 (+9 / +9) | 66 (+3 / +3) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 75.860 (+8.540 / +8.540) |
| noise_s0__fill_missing_noisy | 0.145 (+0.011 / +0.011) | 0.379 (+0.002 / +0.002) | 0.340 (-0.059 / -0.059) | 0.113 (+0.007 / +0.007) | 0.161 (-0.037 / -0.037) | 24 (+10 / +10) | 110 (-25 / -25) | 0 (= / =) | 1 (+1 / +1) | 4 (+4 / +4) | 4 (-4 / -4) | 2 (+2 / +2) | 126.7 (+60.910 / +60.910) |
| noise_s1__fill_missing_noisy | 0.125 (-0.004 / -0.004) | 0.336 (-0.025 / -0.025) | 0.311 (+0.016 / +0.016) | 0.103 (+0.000 / +0.000) | 0.151 (+0.013 / +0.013) | 19 (+14 / +14) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 7 (-4 / -4) | 0 (= / =) | 122.4 (+51.780 / +51.780) |
| noise_s2__fill_missing_noisy | 0.155 (+0.011 / +0.011) | 0.434 (+0.050 / +0.050) | 0.300 (-0.016 / -0.016) | 0.129 (+0.012 / +0.012) | 0.170 (-0.012 / -0.012) | 16 (+6 / +6) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 6 (-6 / -6) | 0 (= / =) | 126.1 (+55.640 / +55.640) |
| noise_s3__fill_missing_noisy | 0.120 (-0.028 / -0.028) | 0.338 (-0.028 / -0.028) | 0.329 (-0.119 / -0.119) | 0.095 (-0.034 / -0.034) | 0.178 (-0.181 / -0.181) | 21 (+11 / +11) | 88 (-61 / -61) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 5 (-9 / -9) | 0 (-1 / -1) | 119.3 (+53.450 / +53.450) |
| noise_s4__fill_missing_noisy | 0.167 (-0.010 / -0.010) | 0.556 (-0.008 / -0.008) | 0.394 (-0.021 / -0.021) | 0.155 (-0.005 / -0.005) | 0.326 (-0.007 / -0.007) | 17 (+3 / +3) | 140 (-10 / -10) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (-9 / -9) | 2 (+1 / +1) | 124.5 (+58.460 / +58.460) |
| noise_s5__fill_missing_noisy | 0.140 (+0.004 / +0.004) | 0.333 (+0.005 / +0.005) | 0.375 (+0.084 / +0.084) | 0.136 (+0.012 / +0.012) | 0.284 (+0.152 / +0.152) | 14 (= / =) | 138 (-12 / -12) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 5 (-7 / -7) | 0 (= / =) | 110.4 (+42.590 / +42.590) |
| no_bottom_bias__fill_missing_noisy | 0.209 (-0.014 / -0.014) | 0.453 (-0.032 / -0.032) | 0.258 (-0.054 / -0.054) | 0.174 (-0.013 / -0.013) | 0.112 (-0.013 / -0.013) | 5 (-4 / -4) | 124 (+3 / +3) | 7 (= / =) | 2 (+1 / +1) | 3 (+3 / +3) | 5 (-1 / -1) | 0 (= / =) | 107.3 (-3.150 / -3.150) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- identity__fill_missing_noisy: off_pos_mean 0.113 -> 0.116
- identity__fill_missing_noisy: off_yaw_mean 0.239 -> 0.300
- identity__fill_missing_noisy: af_pos_mean 0.092 -> 0.095
- identity__fill_missing_noisy: af_yaw45_share 0.117 -> 0.137
- identity__fill_missing_noisy: af_wrong_yaw_longest 80 -> 124
- loop__fill_missing_noisy: off_pos_p95 0.316 -> 0.337
- loop__fill_missing_noisy: af_yaw45_share 0.114 -> 0.123
- loop__fill_missing_noisy: af_wrong_yaw_longest 169 -> 196
- speed_1p5__fill_missing_noisy: af_yaw_flips 9 -> 24
- later_start_a__fill_missing_noisy: off_yaw_mean 0.280 -> 0.292
- later_start_a__fill_missing_noisy: af_yaw45_share 0.183 -> 0.187
- later_start_a__fill_missing_noisy: af_yaw_flips 7 -> 16
- later_start_a__fill_missing_noisy: af_wrong_yaw_longest 63 -> 66
- noise_s0__fill_missing_noisy: off_pos_mean 0.134 -> 0.145
- noise_s0__fill_missing_noisy: off_pos_p95 0.378 -> 0.379
- noise_s0__fill_missing_noisy: af_pos_mean 0.106 -> 0.113
- noise_s0__fill_missing_noisy: af_yaw_flips 14 -> 24
- noise_s1__fill_missing_noisy: off_yaw_mean 0.296 -> 0.311
- noise_s1__fill_missing_noisy: af_pos_mean 0.103 -> 0.103
- noise_s1__fill_missing_noisy: af_yaw45_share 0.138 -> 0.151
- noise_s1__fill_missing_noisy: af_yaw_flips 5 -> 19
- noise_s2__fill_missing_noisy: off_pos_mean 0.144 -> 0.155
- noise_s2__fill_missing_noisy: off_pos_p95 0.384 -> 0.434
- noise_s2__fill_missing_noisy: af_pos_mean 0.116 -> 0.129
- noise_s2__fill_missing_noisy: af_yaw_flips 10 -> 16
- noise_s3__fill_missing_noisy: af_yaw_flips 10 -> 21
- noise_s4__fill_missing_noisy: af_yaw_flips 14 -> 17
- noise_s5__fill_missing_noisy: off_pos_mean 0.136 -> 0.140
- noise_s5__fill_missing_noisy: off_pos_p95 0.327 -> 0.333
- noise_s5__fill_missing_noisy: off_yaw_mean 0.291 -> 0.375
- noise_s5__fill_missing_noisy: af_pos_mean 0.124 -> 0.136
- noise_s5__fill_missing_noisy: af_yaw45_share 0.132 -> 0.284
- no_bottom_bias__fill_missing_noisy: af_wrong_yaw_longest 121 -> 124

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__fill_missing_noisy | back_2 | 0 -> 46 | 0 -> 1 | 0.074 -> 0.077 |
| identity__fill_missing_noisy | row_2 | 32 -> 1 | 4 -> 2 | 0.060 -> 0.038 |
| identity__fill_missing_noisy | row_5 | 99 -> 124 | 3 -> 1 | 0.210 -> 0.240 |
| identity__fill_missing_noisy | row_6 | 16 -> 5 | 12 -> 6 | 0.173 -> 0.173 |
| identity__fill_missing_noisy | side_3 | 10 -> 7 | 4 -> 2 | 0.049 -> 0.040 |
| loop__fill_missing_noisy | row_2 | 32 -> 1 | 4 -> 2 | 0.049 -> 0.031 |
| loop__fill_missing_noisy | row_5 | 249 -> 273 | 3 -> 3 | 0.175 -> 0.188 |
| loop__fill_missing_noisy | row_6 | 16 -> 6 | 12 -> 2 | 0.114 -> 0.147 |
| loop__fill_missing_noisy | side_3 | 10 -> 51 | 4 -> 4 | 0.050 -> 0.035 |
| speed_1p5__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.070 |
| speed_1p5__fill_missing_noisy | row_5 | 99 -> 70 | 1 -> 2 | 0.262 -> 0.226 |
| speed_1p5__fill_missing_noisy | row_6 | 1 -> 11 | 2 -> 12 | 0.314 -> 0.311 |
| speed_1p5__fill_missing_noisy | side_3 | 6 -> 14 | 2 -> 6 | 0.114 -> 0.075 |
| later_start_a__fill_missing_noisy | back_2 | 0 -> 16 | 0 -> 2 | 0.035 -> 0.033 |
| later_start_a__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.150 |
| later_start_a__fill_missing_noisy | row_5 | 83 -> 66 | 2 -> 1 | 0.198 -> 0.169 |
| later_start_a__fill_missing_noisy | row_6 | 0 -> 10 | 0 -> 8 | 0.100 -> 0.116 |
| later_start_a__fill_missing_noisy | side_3 | 71 -> 65 | 5 -> 5 | 0.069 -> 0.074 |
| noise_s0__fill_missing_noisy | back_2 | 64 -> 30 | 1 -> 2 | 0.055 -> 0.052 |
| noise_s0__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.239 |
| noise_s0__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.153 |
| noise_s0__fill_missing_noisy | row_2 | 4 -> 3 | 2 -> 4 | 0.024 -> 0.038 |
| noise_s0__fill_missing_noisy | row_5 | 135 -> 134 | 1 -> 3 | 0.324 -> 0.312 |
| noise_s0__fill_missing_noisy | row_6 | 43 -> 41 | 2 -> 6 | 0.098 -> 0.128 |
| noise_s0__fill_missing_noisy | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.035 |
| noise_s0__fill_missing_noisy | side_3 | 14 -> 10 | 5 -> 9 | 0.064 -> 0.042 |
| noise_s1__fill_missing_noisy | back_2 | 0 -> 27 | 0 -> 2 | 0.054 -> 0.049 |
| noise_s1__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.117 |
| noise_s1__fill_missing_noisy | row_6 | 0 -> 20 | 0 -> 14 | 0.117 -> 0.109 |
| noise_s1__fill_missing_noisy | side_3 | 31 -> 6 | 4 -> 2 | 0.062 -> 0.061 |
| noise_s2__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.259 |
| noise_s2__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.104 |
| noise_s2__fill_missing_noisy | row_2 | 4 -> 1 | 2 -> 2 | 0.062 -> 0.094 |
| noise_s2__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.045 |
| noise_s2__fill_missing_noisy | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.373 |
| noise_s2__fill_missing_noisy | row_6 | 8 -> 9 | 4 -> 8 | 0.205 -> 0.219 |
| noise_s2__fill_missing_noisy | side_1 | 6 -> 12 | 2 -> 2 | 0.053 -> 0.048 |
| noise_s2__fill_missing_noisy | side_3 | 77 -> 58 | 2 -> 4 | 0.081 -> 0.078 |
| noise_s3__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.166 |
| noise_s3__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.055 |
| noise_s3__fill_missing_noisy | row_5 | 149 -> 88 | 0 -> 2 | 0.283 -> 0.168 |
| noise_s3__fill_missing_noisy | row_6 | 61 -> 51 | 4 -> 12 | 0.198 -> 0.139 |
| noise_s3__fill_missing_noisy | side_1 | 137 -> 0 | 1 -> 0 | 0.153 -> 0.036 |
| noise_s3__fill_missing_noisy | side_3 | 51 -> 16 | 4 -> 6 | 0.090 -> 0.083 |
| noise_s4__fill_missing_noisy | back_2 | 84 -> 70 | 2 -> 2 | 0.083 -> 0.032 |
| noise_s4__fill_missing_noisy | row_2 | 6 -> 0 | 1 -> 0 | 0.046 -> 0.047 |
| noise_s4__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.119 -> 0.059 |
| noise_s4__fill_missing_noisy | row_5 | 150 -> 140 | 0 -> 2 | 0.293 -> 0.306 |
| noise_s4__fill_missing_noisy | row_6 | 9 -> 34 | 6 -> 2 | 0.363 -> 0.412 |
| noise_s4__fill_missing_noisy | side_1 | 140 -> 142 | 1 -> 3 | 0.202 -> 0.218 |
| noise_s4__fill_missing_noisy | side_3 | 56 -> 52 | 4 -> 8 | 0.064 -> 0.059 |
| noise_s5__fill_missing_noisy | back_2 | 1 -> 95 | 2 -> 3 | 0.080 -> 0.091 |
| noise_s5__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.309 |
| noise_s5__fill_missing_noisy | row_2 | 5 -> 3 | 4 -> 2 | 0.069 -> 0.035 |
| noise_s5__fill_missing_noisy | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.183 |
| noise_s5__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.114 |
| noise_s5__fill_missing_noisy | row_5 | 150 -> 132 | 0 -> 4 | 0.272 -> 0.246 |
| noise_s5__fill_missing_noisy | row_6 | 5 -> 1 | 4 -> 2 | 0.136 -> 0.204 |
| noise_s5__fill_missing_noisy | side_1 | 0 -> 138 | 0 -> 1 | 0.033 -> 0.185 |
| noise_s5__fill_missing_noisy | side_3 | 16 -> 15 | 4 -> 2 | 0.119 -> 0.121 |
| no_bottom_bias__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.311 |
| no_bottom_bias__fill_missing_noisy | row_5 | 121 -> 124 | 1 -> 1 | 0.171 -> 0.140 |
| no_bottom_bias__fill_missing_noisy | row_6 | 44 -> 27 | 6 -> 2 | 0.383 -> 0.331 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__fill_missing_noisy | back_2 | 0 -> 46 | 0 -> 1 | 0.074 -> 0.077 |
| identity__fill_missing_noisy | row_2 | 32 -> 1 | 4 -> 2 | 0.060 -> 0.038 |
| identity__fill_missing_noisy | row_5 | 99 -> 124 | 3 -> 1 | 0.210 -> 0.240 |
| identity__fill_missing_noisy | row_6 | 16 -> 5 | 12 -> 6 | 0.173 -> 0.173 |
| identity__fill_missing_noisy | side_3 | 10 -> 7 | 4 -> 2 | 0.049 -> 0.040 |
| loop__fill_missing_noisy | row_2 | 32 -> 1 | 4 -> 2 | 0.049 -> 0.031 |
| loop__fill_missing_noisy | row_5 | 249 -> 273 | 3 -> 3 | 0.175 -> 0.188 |
| loop__fill_missing_noisy | row_6 | 16 -> 6 | 12 -> 2 | 0.114 -> 0.147 |
| loop__fill_missing_noisy | side_3 | 10 -> 51 | 4 -> 4 | 0.050 -> 0.035 |
| speed_1p5__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.070 |
| speed_1p5__fill_missing_noisy | row_5 | 99 -> 70 | 1 -> 2 | 0.262 -> 0.226 |
| speed_1p5__fill_missing_noisy | row_6 | 1 -> 11 | 2 -> 12 | 0.314 -> 0.311 |
| speed_1p5__fill_missing_noisy | side_3 | 6 -> 14 | 2 -> 6 | 0.114 -> 0.075 |
| later_start_a__fill_missing_noisy | back_2 | 0 -> 16 | 0 -> 2 | 0.035 -> 0.033 |
| later_start_a__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.150 |
| later_start_a__fill_missing_noisy | row_5 | 83 -> 66 | 2 -> 1 | 0.198 -> 0.169 |
| later_start_a__fill_missing_noisy | row_6 | 0 -> 10 | 0 -> 8 | 0.100 -> 0.116 |
| later_start_a__fill_missing_noisy | side_3 | 71 -> 65 | 5 -> 5 | 0.069 -> 0.074 |
| noise_s0__fill_missing_noisy | back_2 | 64 -> 30 | 1 -> 2 | 0.055 -> 0.052 |
| noise_s0__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.239 |
| noise_s0__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.153 |
| noise_s0__fill_missing_noisy | row_2 | 4 -> 3 | 2 -> 4 | 0.024 -> 0.038 |
| noise_s0__fill_missing_noisy | row_5 | 135 -> 134 | 1 -> 3 | 0.324 -> 0.312 |
| noise_s0__fill_missing_noisy | row_6 | 43 -> 41 | 2 -> 6 | 0.098 -> 0.128 |
| noise_s0__fill_missing_noisy | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.035 |
| noise_s0__fill_missing_noisy | side_3 | 14 -> 10 | 5 -> 9 | 0.064 -> 0.042 |
| noise_s1__fill_missing_noisy | back_2 | 0 -> 27 | 0 -> 2 | 0.054 -> 0.049 |
| noise_s1__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.117 |
| noise_s1__fill_missing_noisy | row_6 | 0 -> 20 | 0 -> 14 | 0.117 -> 0.109 |
| noise_s1__fill_missing_noisy | side_3 | 31 -> 6 | 4 -> 2 | 0.062 -> 0.061 |
| noise_s2__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.259 |
| noise_s2__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.104 |
| noise_s2__fill_missing_noisy | row_2 | 4 -> 1 | 2 -> 2 | 0.062 -> 0.094 |
| noise_s2__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.045 |
| noise_s2__fill_missing_noisy | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.373 |
| noise_s2__fill_missing_noisy | row_6 | 8 -> 9 | 4 -> 8 | 0.205 -> 0.219 |
| noise_s2__fill_missing_noisy | side_1 | 6 -> 12 | 2 -> 2 | 0.053 -> 0.048 |
| noise_s2__fill_missing_noisy | side_3 | 77 -> 58 | 2 -> 4 | 0.081 -> 0.078 |
| noise_s3__fill_missing_noisy | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.166 |
| noise_s3__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.055 |
| noise_s3__fill_missing_noisy | row_5 | 149 -> 88 | 0 -> 2 | 0.283 -> 0.168 |
| noise_s3__fill_missing_noisy | row_6 | 61 -> 51 | 4 -> 12 | 0.198 -> 0.139 |
| noise_s3__fill_missing_noisy | side_1 | 137 -> 0 | 1 -> 0 | 0.153 -> 0.036 |
| noise_s3__fill_missing_noisy | side_3 | 51 -> 16 | 4 -> 6 | 0.090 -> 0.083 |
| noise_s4__fill_missing_noisy | back_2 | 84 -> 70 | 2 -> 2 | 0.083 -> 0.032 |
| noise_s4__fill_missing_noisy | row_2 | 6 -> 0 | 1 -> 0 | 0.046 -> 0.047 |
| noise_s4__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.119 -> 0.059 |
| noise_s4__fill_missing_noisy | row_5 | 150 -> 140 | 0 -> 2 | 0.293 -> 0.306 |
| noise_s4__fill_missing_noisy | row_6 | 9 -> 34 | 6 -> 2 | 0.363 -> 0.412 |
| noise_s4__fill_missing_noisy | side_1 | 140 -> 142 | 1 -> 3 | 0.202 -> 0.218 |
| noise_s4__fill_missing_noisy | side_3 | 56 -> 52 | 4 -> 8 | 0.064 -> 0.059 |
| noise_s5__fill_missing_noisy | back_2 | 1 -> 95 | 2 -> 3 | 0.080 -> 0.091 |
| noise_s5__fill_missing_noisy | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.309 |
| noise_s5__fill_missing_noisy | row_2 | 5 -> 3 | 4 -> 2 | 0.069 -> 0.035 |
| noise_s5__fill_missing_noisy | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.183 |
| noise_s5__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.114 |
| noise_s5__fill_missing_noisy | row_5 | 150 -> 132 | 0 -> 4 | 0.272 -> 0.246 |
| noise_s5__fill_missing_noisy | row_6 | 5 -> 1 | 4 -> 2 | 0.136 -> 0.204 |
| noise_s5__fill_missing_noisy | side_1 | 0 -> 138 | 0 -> 1 | 0.033 -> 0.185 |
| noise_s5__fill_missing_noisy | side_3 | 16 -> 15 | 4 -> 2 | 0.119 -> 0.121 |
| no_bottom_bias__fill_missing_noisy | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.311 |
| no_bottom_bias__fill_missing_noisy | row_5 | 121 -> 124 | 1 -> 1 | 0.171 -> 0.140 |
| no_bottom_bias__fill_missing_noisy | row_6 | 44 -> 27 | 6 -> 2 | 0.383 -> 0.331 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity__fill_missing_noisy**: wrong yaw: row_2 0.1-0.1 s (1), side_1 1.1-1.2 s (2), row_5 2.7-15.0 s (124), row_6 5.6-5.6 s (1), row_6 6.1-6.3 s (3), side_3 7.4-8.0 s (7), row_6 7.8-7.8 s (1), back_2 10.5-15.0 s (46). Extra person: 9.8-10.4 s (7).
- **loop__fill_missing_noisy**: wrong yaw: row_2 0.1-0.1 s (1), side_1 1.1-1.2 s (2), row_5 2.7-10.3 s (77), row_6 5.9-6.4 s (6), side_3 6.8-11.4 s (47), row_5 10.5-30.0 s (196), side_3 13.1-13.4 s (4). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5__fill_missing_noisy**: wrong yaw: row_2 0.1-0.2 s (2), row_5 0.4-7.3 s (70), side_1 0.5-0.8 s (4), row_6 3.6-3.6 s (1), side_3 3.7-3.8 s (2), row_6 3.8-4.2 s (5), side_3 4.0-4.3 s (4), row_6 4.4-4.5 s (2), side_3 4.6-5.3 s (8), row_6 4.8-4.8 s (1), row_6 5.1-5.1 s (1), row_6 5.3-5.3 s (1). Extra person: 6.5-7.2 s (8).
- **later_start_a__fill_missing_noisy**: wrong yaw: row_5 0.1-6.6 s (66), side_3 0.1-1.9 s (19), row_6 0.5-0.9 s (5), row_6 1.1-1.2 s (2), back_2 2.1-3.6 s (16), side_3 2.3-3.4 s (12), row_6 3.2-3.3 s (2), row_6 3.5-3.5 s (1), side_3 3.6-6.9 s (34). Extra person: 5.3-5.9 s (7).
- **noise_s0__fill_missing_noisy**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.1 s (1), row_2 0.3-0.4 s (2), row_5 0.7-11.6 s (110), row_6 2.8-2.8 s (1), row_6 3.2-3.2 s (1), row_6 4.6-8.4 s (39), side_3 5.4-5.4 s (1), side_3 6.4-6.4 s (1), side_3 6.9-6.9 s (1), side_3 7.3-7.7 s (5), back_2 8.7-11.6 s (30), row_5 12.7-15.0 s (24). Extra person: none.
- **noise_s1__fill_missing_noisy**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.1 s (1), row_6 4.4-4.7 s (4), row_6 4.9-4.9 s (1), row_6 5.1-5.1 s (1), row_6 5.3-5.4 s (2), row_6 5.6-6.3 s (8), row_6 6.8-6.8 s (1), side_3 7.4-7.9 s (6), row_6 8.3-8.5 s (3), back_2 8.9-11.5 s (27). Extra person: 9.8-10.4 s (7).
- **noise_s2__fill_missing_noisy**: wrong yaw: row_2 0.1-0.1 s (1), row_5 0.1-15.0 s (150), side_1 0.3-1.4 s (12), side_3 4.1-4.1 s (1), side_3 5.8-11.4 s (57), row_6 5.9-6.0 s (2), row_6 6.2-6.2 s (1), row_6 7.5-7.9 s (5), row_6 8.2-8.2 s (1). Extra person: none.
- **noise_s3__fill_missing_noisy**: wrong yaw: row_5 2.1-10.8 s (88), side_3 2.9-3.0 s (2), row_6 5.1-8.0 s (30), side_3 5.7-5.9 s (3), back_2 6.7-15.0 s (84), side_3 7.0-8.0 s (11), row_6 8.2-8.3 s (2), row_6 8.5-8.5 s (1), row_6 8.8-8.8 s (1), row_6 9.1-10.6 s (16), row_6 10.8-10.8 s (1). Extra person: none.
- **noise_s4__fill_missing_noisy**: wrong yaw: row_5 0.1-11.5 s (115), side_1 0.3-0.4 s (2), side_1 1.1-15.0 s (140), row_6 4.6-7.9 s (34), back_2 4.8-11.7 s (70), side_3 5.2-5.5 s (4), side_3 7.6-7.6 s (1), side_3 7.9-11.4 s (36), row_5 12.6-15.0 s (25), side_3 13.0-14.0 s (11). Extra person: 9.8-10.4 s (7).
- **noise_s5__fill_missing_noisy**: wrong yaw: row_2 0.1-0.3 s (3), row_5 0.1-0.1 s (1), row_5 0.6-11.7 s (112), side_1 1.3-15.0 s (138), back_2 4.8-4.9 s (2), back_2 5.8-15.0 s (93), row_6 7.8-7.8 s (1), side_3 12.7-14.1 s (15), row_5 13.2-15.0 s (19). Extra person: none.
- **no_bottom_bias__fill_missing_noisy**: wrong yaw: row_2 0.1-0.1 s (1), row_5 2.7-15.0 s (124), row_6 5.3-7.9 s (27). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [11.46, 28.13, 21.99], end [28.66, 46.62, 35.46].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity__fill_missing_noisy | 124.7 | 126.0 | 824.7 | 1472.2 | 1752.1 | 95.240 |
| loop__fill_missing_noisy | 292.8 | 303.2 | 1034.7 | 1765.8 | 2096.1 | 235.4 |
| speed_1p5__fill_missing_noisy | 70.740 | 71.420 | 754.8 | 1160.2 | 1640.3 | 54.620 |
| later_start_a__fill_missing_noisy | 75.860 | 75.510 | 618.4 | 1286.9 | 1989.5 | 67.320 |
| noise_s0__fill_missing_noisy | 126.7 | 126.5 | 836.3 | 1449.2 | 1877.8 | 65.760 |
| noise_s1__fill_missing_noisy | 122.4 | 122.9 | 824.4 | 1249.5 | 1554.8 | 70.620 |
| noise_s2__fill_missing_noisy | 126.1 | 127.7 | 816.4 | 1488.9 | 1920.6 | 70.440 |
| noise_s3__fill_missing_noisy | 119.3 | 117.6 | 775.1 | 1241.0 | 1438.7 | 65.840 |
| noise_s4__fill_missing_noisy | 124.5 | 123.7 | 772.2 | 1274.3 | 1847.4 | 66.010 |
| noise_s5__fill_missing_noisy | 110.4 | 109.8 | 710.8 | 1054.2 | 1511.3 | 67.850 |
| no_bottom_bias__fill_missing_noisy | 107.3 | 107.5 | 672.0 | 1303.7 | 1983.3 | 110.5 |

