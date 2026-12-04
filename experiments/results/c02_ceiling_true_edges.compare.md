# c02_ceiling_true_edges vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

- Hypothesis: Edge noise and hidden parts of boxes, not the fit or the selection between minima, cause most position error and the quarter-turn yaw errors.
- Expected effect: Position mean well under the baseline's 0.11 m; most wrong-yaw images gone, except where two orientations give the same silhouette.
- Code: 7ec07cd6d746; inputs: ceiling / true_edges; held out, not run: -
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| CA1 | True | Edges material for position: official position mean falls by 3 cm or more (mean). | mean over 8: 0.060 vs baseline 0.136 |
| CA2 | True | Edges material for yaw: wrong-yaw share falls by 0.05 or more (mean). | mean over 8: 0.070 vs baseline 0.148 |
| CA3 | True | Yaw errors persist with perfect edges on some variant: wrong-yaw share 0.05 or more somewhere. | identity__true_edges 0.047; loop__true_edges 0.024; speed_1p5__true_edges 0.057; later_start_a__true_edges 0.083; noise_s0__true_edges 0.191; noise_s1__true_edges 0.059; noise_s2__true_edges 0.053; no_bottom_bias__true_edges 0.047 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | loop__true_edges | off_dup | 0 | 1 |  |
| parent | loop__true_edges | af_static_dup | 1 | 3 |  |
| parent | noise_s0__true_edges | off_mem_pos_mean | 0.067 | 0.088 |  |
| baseline | loop__true_edges | off_dup | 0 | 1 |  |
| baseline | loop__true_edges | af_static_dup | 1 | 3 |  |
| baseline | noise_s0__true_edges | off_mem_pos_mean | 0.067 | 0.088 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity__true_edges | 0.061 (-0.052 / -0.052) | 0.228 (-0.102 / -0.102) | 0.144 (-0.095 / -0.095) | 0.042 (-0.050 / -0.050) | 0.047 (-0.070 / -0.070) | 5 (-20 / -20) | 62 (-18 / -18) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 55.550 (-28.670 / -28.670) |
| loop__true_edges | 0.047 (-0.050 / -0.050) | 0.264 (-0.052 / -0.052) | 0.079 (-0.173 / -0.173) | 0.027 (-0.043 / -0.043) | 0.024 (-0.090 / -0.090) | 5 (-20 / -20) | 62 (-107 / -107) | 17 (= / =) | 5 (-1 / -1) | 9 (-3 / -3) | 6 (= / =) | 0 (= / =) | 147.3 (-58.280 / -58.280) |
| speed_1p5__true_edges | 0.062 (-0.078 / -0.078) | 0.221 (-0.213 / -0.213) | 0.163 (-0.118 / -0.118) | 0.047 (-0.074 / -0.074) | 0.057 (-0.068 / -0.068) | 1 (-8 / -8) | 51 (-48 / -48) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 35.370 (-18.300 / -18.300) |
| later_start_a__true_edges | 0.053 (-0.058 / -0.058) | 0.206 (-0.082 / -0.082) | 0.126 (-0.154 / -0.154) | 0.045 (-0.069 / -0.069) | 0.083 (-0.100 / -0.100) | 2 (-5 / -5) | 69 (+6 / +6) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 39.010 (-17.280 / -17.280) |
| noise_s0__true_edges | 0.068 (-0.066 / -0.066) | 0.235 (-0.143 / -0.143) | 0.183 (-0.215 / -0.215) | 0.059 (-0.048 / -0.048) | 0.191 (-0.007 / -0.007) | 2 (-12 / -12) | 139 (+4 / +4) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 51.330 (-11.670 / -11.670) |
| noise_s1__true_edges | 0.060 (-0.069 / -0.069) | 0.197 (-0.164 / -0.164) | 0.168 (-0.128 / -0.128) | 0.042 (-0.061 / -0.061) | 0.059 (-0.079 / -0.079) | 1 (-4 / -4) | 79 (-71 / -71) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 43.710 (-16.790 / -16.790) |
| noise_s2__true_edges | 0.066 (-0.077 / -0.077) | 0.200 (-0.184 / -0.184) | 0.160 (-0.157 / -0.157) | 0.046 (-0.071 / -0.071) | 0.053 (-0.129 / -0.129) | 3 (-7 / -7) | 68 (-82 / -82) | 0 (= / =) | 0 (= / =) | 0 (-1 / -1) | 11 (-1 / -1) | 0 (= / =) | 37.190 (-23.640 / -23.640) |
| no_bottom_bias__true_edges | 0.062 (-0.161 / -0.161) | 0.202 (-0.283 / -0.283) | 0.144 (-0.168 / -0.168) | 0.043 (-0.144 / -0.144) | 0.047 (-0.078 / -0.078) | 5 (-4 / -4) | 62 (-59 / -59) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 48.180 (-36.880 / -36.880) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- later_start_a__true_edges: af_wrong_yaw_longest 63 -> 69
- noise_s0__true_edges: af_wrong_yaw_longest 135 -> 139

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.009 |
| identity__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.074 -> 0.007 |
| identity__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.045 |
| identity__true_edges | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.006 |
| identity__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.139 -> 0.084 |
| identity__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.011 |
| identity__true_edges | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.020 |
| identity__true_edges | row_6 | 16 -> 0 | 12 -> 0 | 0.173 -> 0.073 |
| identity__true_edges | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.068 |
| identity__true_edges | side_3 | 10 -> 64 | 4 -> 5 | 0.049 -> 0.084 |
| loop__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.048 -> 0.007 |
| loop__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.004 |
| loop__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.033 |
| loop__true_edges | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.003 |
| loop__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.044 |
| loop__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.053 -> 0.008 |
| loop__true_edges | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.012 |
| loop__true_edges | row_6 | 16 -> 0 | 12 -> 0 | 0.114 -> 0.040 |
| loop__true_edges | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.064 |
| loop__true_edges | side_3 | 10 -> 64 | 4 -> 5 | 0.050 -> 0.047 |
| speed_1p5__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.011 |
| speed_1p5__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.009 |
| speed_1p5__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.042 |
| speed_1p5__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.258 |
| speed_1p5__true_edges | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.006 |
| speed_1p5__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.093 |
| speed_1p5__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.007 |
| speed_1p5__true_edges | row_5 | 99 -> 0 | 1 -> 0 | 0.262 -> 0.013 |
| speed_1p5__true_edges | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.074 |
| speed_1p5__true_edges | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.067 |
| speed_1p5__true_edges | side_3 | 6 -> 51 | 2 -> 1 | 0.114 -> 0.090 |
| later_start_a__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.009 |
| later_start_a__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.035 -> 0.003 |
| later_start_a__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.051 |
| later_start_a__true_edges | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.005 |
| later_start_a__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.073 |
| later_start_a__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.056 -> 0.004 |
| later_start_a__true_edges | row_5 | 83 -> 0 | 2 -> 0 | 0.198 -> 0.007 |
| later_start_a__true_edges | row_6 | 0 -> 0 | 0 -> 0 | 0.100 -> 0.041 |
| later_start_a__true_edges | side_2 | 0 -> 1 | 0 -> 1 | 0.162 -> 0.113 |
| later_start_a__true_edges | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.088 |
| noise_s0__true_edges | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.005 |
| noise_s0__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.051 |
| noise_s0__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.133 |
| noise_s0__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.024 -> 0.007 |
| noise_s0__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.086 |
| noise_s0__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.011 |
| noise_s0__true_edges | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.019 |
| noise_s0__true_edges | row_6 | 43 -> 0 | 2 -> 0 | 0.098 -> 0.068 |
| noise_s0__true_edges | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.231 |
| noise_s0__true_edges | side_3 | 14 -> 118 | 5 -> 1 | 0.064 -> 0.096 |
| noise_s1__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.010 |
| noise_s1__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.005 |
| noise_s1__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.034 |
| noise_s1__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.147 |
| noise_s1__true_edges | row_2 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.006 |
| noise_s1__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.090 |
| noise_s1__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.013 |
| noise_s1__true_edges | row_5 | 150 -> 0 | 0 -> 0 | 0.337 -> 0.015 |
| noise_s1__true_edges | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.069 |
| noise_s1__true_edges | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.069 |
| noise_s1__true_edges | side_3 | 31 -> 79 | 4 -> 1 | 0.062 -> 0.086 |
| noise_s2__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.009 |
| noise_s2__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.043 -> 0.007 |
| noise_s2__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.064 |
| noise_s2__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.137 |
| noise_s2__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.006 |
| noise_s2__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.123 -> 0.087 |
| noise_s2__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.009 |
| noise_s2__true_edges | row_5 | 150 -> 0 | 0 -> 0 | 0.319 -> 0.020 |
| noise_s2__true_edges | row_6 | 8 -> 0 | 4 -> 0 | 0.205 -> 0.081 |
| noise_s2__true_edges | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.068 |
| noise_s2__true_edges | side_3 | 77 -> 71 | 2 -> 3 | 0.081 -> 0.090 |
| no_bottom_bias__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.009 |
| no_bottom_bias__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.008 |
| no_bottom_bias__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.051 |
| no_bottom_bias__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.006 |
| no_bottom_bias__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.084 |
| no_bottom_bias__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.011 |
| no_bottom_bias__true_edges | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.020 |
| no_bottom_bias__true_edges | row_6 | 44 -> 0 | 6 -> 0 | 0.383 -> 0.073 |
| no_bottom_bias__true_edges | side_3 | 0 -> 64 | 0 -> 5 | 0.142 -> 0.084 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.009 |
| identity__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.074 -> 0.007 |
| identity__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.045 |
| identity__true_edges | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.006 |
| identity__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.139 -> 0.084 |
| identity__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.011 |
| identity__true_edges | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.020 |
| identity__true_edges | row_6 | 16 -> 0 | 12 -> 0 | 0.173 -> 0.073 |
| identity__true_edges | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.068 |
| identity__true_edges | side_3 | 10 -> 64 | 4 -> 5 | 0.049 -> 0.084 |
| loop__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.048 -> 0.007 |
| loop__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.004 |
| loop__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.033 |
| loop__true_edges | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.003 |
| loop__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.044 |
| loop__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.053 -> 0.008 |
| loop__true_edges | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.012 |
| loop__true_edges | row_6 | 16 -> 0 | 12 -> 0 | 0.114 -> 0.040 |
| loop__true_edges | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.064 |
| loop__true_edges | side_3 | 10 -> 64 | 4 -> 5 | 0.050 -> 0.047 |
| speed_1p5__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.011 |
| speed_1p5__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.009 |
| speed_1p5__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.042 |
| speed_1p5__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.258 |
| speed_1p5__true_edges | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.006 |
| speed_1p5__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.093 |
| speed_1p5__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.007 |
| speed_1p5__true_edges | row_5 | 99 -> 0 | 1 -> 0 | 0.262 -> 0.013 |
| speed_1p5__true_edges | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.074 |
| speed_1p5__true_edges | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.067 |
| speed_1p5__true_edges | side_3 | 6 -> 51 | 2 -> 1 | 0.114 -> 0.090 |
| later_start_a__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.009 |
| later_start_a__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.035 -> 0.003 |
| later_start_a__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.051 |
| later_start_a__true_edges | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.005 |
| later_start_a__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.073 |
| later_start_a__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.056 -> 0.004 |
| later_start_a__true_edges | row_5 | 83 -> 0 | 2 -> 0 | 0.198 -> 0.007 |
| later_start_a__true_edges | row_6 | 0 -> 0 | 0 -> 0 | 0.100 -> 0.041 |
| later_start_a__true_edges | side_2 | 0 -> 1 | 0 -> 1 | 0.162 -> 0.113 |
| later_start_a__true_edges | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.088 |
| noise_s0__true_edges | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.005 |
| noise_s0__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.051 |
| noise_s0__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.133 |
| noise_s0__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.024 -> 0.007 |
| noise_s0__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.086 |
| noise_s0__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.011 |
| noise_s0__true_edges | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.019 |
| noise_s0__true_edges | row_6 | 43 -> 0 | 2 -> 0 | 0.098 -> 0.068 |
| noise_s0__true_edges | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.231 |
| noise_s0__true_edges | side_3 | 14 -> 118 | 5 -> 1 | 0.064 -> 0.096 |
| noise_s1__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.010 |
| noise_s1__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.005 |
| noise_s1__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.034 |
| noise_s1__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.147 |
| noise_s1__true_edges | row_2 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.006 |
| noise_s1__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.090 |
| noise_s1__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.013 |
| noise_s1__true_edges | row_5 | 150 -> 0 | 0 -> 0 | 0.337 -> 0.015 |
| noise_s1__true_edges | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.069 |
| noise_s1__true_edges | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.069 |
| noise_s1__true_edges | side_3 | 31 -> 79 | 4 -> 1 | 0.062 -> 0.086 |
| noise_s2__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.009 |
| noise_s2__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.043 -> 0.007 |
| noise_s2__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.064 |
| noise_s2__true_edges | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.137 |
| noise_s2__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.006 |
| noise_s2__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.123 -> 0.087 |
| noise_s2__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.009 |
| noise_s2__true_edges | row_5 | 150 -> 0 | 0 -> 0 | 0.319 -> 0.020 |
| noise_s2__true_edges | row_6 | 8 -> 0 | 4 -> 0 | 0.205 -> 0.081 |
| noise_s2__true_edges | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.068 |
| noise_s2__true_edges | side_3 | 77 -> 71 | 2 -> 3 | 0.081 -> 0.090 |
| no_bottom_bias__true_edges | back_1 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.009 |
| no_bottom_bias__true_edges | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.008 |
| no_bottom_bias__true_edges | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.051 |
| no_bottom_bias__true_edges | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.006 |
| no_bottom_bias__true_edges | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.084 |
| no_bottom_bias__true_edges | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.011 |
| no_bottom_bias__true_edges | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.020 |
| no_bottom_bias__true_edges | row_6 | 44 -> 0 | 6 -> 0 | 0.383 -> 0.073 |
| no_bottom_bias__true_edges | side_3 | 0 -> 64 | 0 -> 5 | 0.142 -> 0.084 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity__true_edges**: wrong yaw: side_3 0.0-6.1 s (62), side_3 6.5-6.5 s (1), side_3 7.3-7.3 s (1). Extra person: 9.8-10.4 s (7).
- **loop__true_edges**: wrong yaw: side_3 0.0-6.1 s (62), side_3 6.5-6.5 s (1), side_3 7.3-7.3 s (1). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5__true_edges**: wrong yaw: side_3 0.0-5.0 s (51). Extra person: 6.5-7.2 s (8).
- **later_start_a__true_edges**: wrong yaw: side_2 0.1-0.1 s (1), side_3 0.1-6.9 s (69). Extra person: 5.3-5.9 s (7).
- **noise_s0__true_edges**: wrong yaw: side_3 0.0-11.7 s (118), side_1 1.2-15.0 s (139). Extra person: none.
- **noise_s1__true_edges**: wrong yaw: side_3 0.2-8.0 s (79). Extra person: 9.8-10.4 s (7).
- **noise_s2__true_edges**: wrong yaw: side_3 0.0-6.7 s (68), side_3 7.3-7.5 s (3). Extra person: none.
- **no_bottom_bias__true_edges**: wrong yaw: side_3 0.0-6.1 s (62), side_3 6.5-6.5 s (1), side_3 7.3-7.3 s (1). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [5.52, 4.94, 3.27], end [16.16, 11.56, 6.37].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity__true_edges | 55.550 | 55.610 | 351.7 | 608.1 | 741.0 | 84.220 |
| loop__true_edges | 147.3 | 151.1 | 442.6 | 896.9 | 2247.8 | 205.6 |
| speed_1p5__true_edges | 35.370 | 35.480 | 308.3 | 566.3 | 675.1 | 53.670 |
| later_start_a__true_edges | 39.010 | 39.130 | 328.4 | 686.4 | 2062.6 | 56.290 |
| noise_s0__true_edges | 51.330 | 52.050 | 300.4 | 717.5 | 3170.3 | 63.000 |
| noise_s1__true_edges | 43.710 | 43.410 | 238.5 | 546.2 | 3418.5 | 60.500 |
| noise_s2__true_edges | 37.190 | 36.900 | 224.0 | 449.6 | 601.0 | 60.830 |
| no_bottom_bias__true_edges | 48.180 | 48.210 | 299.2 | 556.3 | 735.9 | 85.060 |

