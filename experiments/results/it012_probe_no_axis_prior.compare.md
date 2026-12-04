# it012_probe_no_axis_prior vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

- Hypothesis: The pull of every footprint towards the building axes (yaw_sigma 0.6) and the squared-up start (snap_start) encode this warehouse's layout. Three objects here are not axis-aligned (back_2 10 deg, side_1 25 deg, side_2 -20 deg); a new layout may have more.
- Expected effect: Small loss on axis-aligned objects, small gain on the three rotated ones. Measures how much accuracy rests on the layout assumption.
- Code: 02aea764b4ce; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `params.snap_start` true -> false, `params.yaw_sigma` 0.6 -> 1000.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| XA1 | False | Removing the scene-specific axis assumptions costs at most 0.01 wrong-yaw share (mean). | mean over 8: 0.260 vs parent 0.148 |
| XA2 | False | And at most 5 mm of official position mean (mean). | mean over 8: 0.147 vs parent 0.136 |
| XA3 | False | No object gains more than 10 wrong-yaw images or 5 cm on any variant. | identity/back_2 yaw +144 pos -0.019; identity/back_3 yaw +0 pos +0.089; identity/row_2 yaw +22 pos -0.002; identity/row_6 yaw +65 pos +0.068; identity/side_3 yaw +50 pos +0.003; loop/back_2 yaw +182 pos -0.004; loop/back_3 yaw +0 pos +0.051; loop/row_2 yaw +22 pos -0.001; loop/row_6 yaw +65 pos +0.033; loop/side_3 yaw +50 pos +0.001; speed_1p5/back_2 yaw +73 pos -0.002; speed_1p5/row_6 yaw +49 pos +0.065; later_start_a/back_2 yaw +35 pos -0.002; later_start_a/row_6 yaw +23 pos -0.017; noise_s0/row_2 yaw +28 pos +0.003; noise_s0/row_6 yaw +30 pos +0.054; noise_s0/side_3 yaw +24 pos +0.006; noise_s1/back_2 yaw +117 pos +0.039; noise_s1/row_2 yaw +22 pos +0.041; noise_s1/row_6 yaw +42 pos +0.099; noise_s1/side_3 yaw +90 pos +0.005; noise_s2/row_2 yaw +12 pos +0.051; noise_s2/row_6 yaw +55 pos +0.067; no_bottom_bias/back_2 yaw +75 pos -0.039; no_bottom_bias/row_6 yaw +38 pos -0.070; no_bottom_bias/side_3 yaw +21 pos -0.003 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| XR1 | True | Wrong-yaw share worse by more than 0.02 (mean): the solver leans on this layout's axes. | mean over 8: 0.260 vs parent 0.148 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | loop | af_static_fp | 12 | 13 |  |
| parent | speed_1p5 | af_static_dup | 0 | 1 |  |
| parent | later_start_a | af_static_missed | 8 | 9 |  |
| parent | later_start_a | af_static_fp | 0 | 2 |  |
| parent | noise_s0 | af_static_fp | 0 | 1 |  |
| parent | no_bottom_bias | af_static_fp | 0 | 1 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | loop | af_static_fp | 12 | 13 |  |
| baseline | speed_1p5 | af_static_dup | 0 | 1 |  |
| baseline | later_start_a | af_static_missed | 8 | 9 |  |
| baseline | later_start_a | af_static_fp | 0 | 2 |  |
| baseline | noise_s0 | af_static_fp | 0 | 1 |  |
| baseline | no_bottom_bias | af_static_fp | 0 | 1 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.133 (+0.020 / +0.020) | 0.366 (+0.036 / +0.036) | 0.584 (+0.345 / +0.345) | 0.108 (+0.015 / +0.015) | 0.310 (+0.193 / +0.193) | 27 (+2 / +2) | 139 (+59 / +59) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 76.930 (-7.290 / -7.290) |
| loop | 0.107 (+0.010 / +0.010) | 0.351 (+0.035 / +0.035) | 0.441 (+0.190 / +0.190) | 0.078 (+0.008 / +0.008) | 0.212 (+0.099 / +0.099) | 29 (+4 / +4) | 139 (-30 / -30) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 178.9 (-26.720 / -26.720) |
| speed_1p5 | 0.158 (+0.019 / +0.019) | 0.508 (+0.074 / +0.074) | 0.545 (+0.264 / +0.264) | 0.135 (+0.014 / +0.014) | 0.264 (+0.140 / +0.140) | 25 (+16 / +16) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 0 (-1 / -1) | 7 (= / =) | 0 (= / =) | 50.000 (-3.670 / -3.670) |
| later_start_a | 0.117 (+0.006 / +0.006) | 0.293 (+0.006 / +0.006) | 0.378 (+0.098 / +0.098) | 0.120 (+0.005 / +0.005) | 0.239 (+0.056 / +0.056) | 22 (+15 / +15) | 63 (= / =) | 7 (= / =) | 1 (= / =) | 2 (+2 / +2) | 9 (+1 / +1) | 0 (= / =) | 49.230 (-7.060 / -7.060) |
| noise_s0 | 0.144 (+0.010 / +0.010) | 0.377 (-0.001 / -0.001) | 0.524 (+0.126 / +0.126) | 0.112 (+0.006 / +0.006) | 0.265 (+0.067 / +0.067) | 19 (+5 / +5) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 52.880 (-10.120 / -10.120) |
| noise_s1 | 0.155 (+0.025 / +0.025) | 0.382 (+0.021 / +0.021) | 0.635 (+0.340 / +0.340) | 0.124 (+0.021 / +0.021) | 0.336 (+0.198 / +0.198) | 24 (+19 / +19) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 54.810 (-5.690 / -5.690) |
| noise_s2 | 0.162 (+0.019 / +0.019) | 0.421 (+0.037 / +0.037) | 0.444 (+0.128 / +0.128) | 0.131 (+0.014 / +0.014) | 0.239 (+0.057 / +0.057) | 24 (+14 / +14) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 53.070 (-7.760 / -7.760) |
| no_bottom_bias | 0.204 (-0.019 / -0.019) | 0.477 (-0.008 / -0.008) | 0.473 (+0.161 / +0.161) | 0.171 (-0.016 / -0.016) | 0.212 (+0.087 / +0.087) | 27 (+18 / +18) | 80 (-41 / -41) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 66.210 (-18.850 / -18.850) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.133
- identity: off_pos_p95 0.330 -> 0.366
- identity: off_yaw_mean 0.239 -> 0.584
- identity: af_pos_mean 0.092 -> 0.108
- identity: af_yaw45_share 0.117 -> 0.310
- identity: af_yaw_flips 25 -> 27
- identity: af_wrong_yaw_longest 80 -> 139
- loop: off_pos_mean 0.097 -> 0.107
- loop: off_pos_p95 0.316 -> 0.351
- loop: off_yaw_mean 0.252 -> 0.441
- loop: af_pos_mean 0.071 -> 0.078
- loop: af_yaw45_share 0.114 -> 0.212
- loop: af_yaw_flips 25 -> 29
- speed_1p5: off_pos_mean 0.140 -> 0.158
- speed_1p5: off_pos_p95 0.434 -> 0.508
- speed_1p5: off_yaw_mean 0.281 -> 0.545
- speed_1p5: af_pos_mean 0.121 -> 0.135
- speed_1p5: af_yaw45_share 0.124 -> 0.264
- speed_1p5: af_yaw_flips 9 -> 25
- later_start_a: off_pos_mean 0.111 -> 0.117
- later_start_a: off_pos_p95 0.288 -> 0.293
- later_start_a: off_yaw_mean 0.280 -> 0.378
- later_start_a: af_pos_mean 0.115 -> 0.120
- later_start_a: af_yaw45_share 0.183 -> 0.239
- later_start_a: af_yaw_flips 7 -> 22
- noise_s0: off_pos_mean 0.134 -> 0.144
- noise_s0: off_yaw_mean 0.398 -> 0.524
- noise_s0: af_pos_mean 0.106 -> 0.112
- noise_s0: af_yaw45_share 0.198 -> 0.265
- noise_s0: af_yaw_flips 14 -> 19
- noise_s1: off_pos_mean 0.129 -> 0.155
- noise_s1: off_pos_p95 0.361 -> 0.382
- noise_s1: off_yaw_mean 0.296 -> 0.635
- noise_s1: af_pos_mean 0.103 -> 0.124
- noise_s1: af_yaw45_share 0.138 -> 0.336
- noise_s1: af_yaw_flips 5 -> 24
- noise_s2: off_pos_mean 0.144 -> 0.162
- noise_s2: off_pos_p95 0.384 -> 0.421
- noise_s2: off_yaw_mean 0.317 -> 0.444
- noise_s2: af_pos_mean 0.116 -> 0.131
- noise_s2: af_yaw45_share 0.182 -> 0.239
- noise_s2: af_yaw_flips 10 -> 24
- no_bottom_bias: off_yaw_mean 0.312 -> 0.473
- no_bottom_bias: af_yaw45_share 0.125 -> 0.212
- no_bottom_bias: af_yaw_flips 9 -> 27

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_2 | 0 -> 144 | 0 -> 4 | 0.074 -> 0.056 |
| identity | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.177 |
| identity | row_2 | 32 -> 54 | 4 -> 4 | 0.060 -> 0.058 |
| identity | row_5 | 99 -> 80 | 3 -> 2 | 0.210 -> 0.203 |
| identity | row_6 | 16 -> 81 | 12 -> 3 | 0.173 -> 0.240 |
| identity | side_3 | 10 -> 60 | 4 -> 12 | 0.049 -> 0.052 |
| loop | back_2 | 0 -> 182 | 0 -> 5 | 0.051 -> 0.046 |
| loop | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.150 |
| loop | row_2 | 32 -> 54 | 4 -> 4 | 0.049 -> 0.049 |
| loop | row_5 | 249 -> 197 | 3 -> 3 | 0.175 -> 0.163 |
| loop | row_6 | 16 -> 81 | 12 -> 3 | 0.114 -> 0.147 |
| loop | side_3 | 10 -> 60 | 4 -> 12 | 0.050 -> 0.051 |
| speed_1p5 | back_2 | 0 -> 73 | 0 -> 5 | 0.058 -> 0.057 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.132 |
| speed_1p5 | row_2 | 3 -> 5 | 2 -> 3 | 0.033 -> 0.064 |
| speed_1p5 | row_6 | 1 -> 50 | 2 -> 7 | 0.314 -> 0.380 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 1 | 0.070 -> 0.060 |
| speed_1p5 | side_3 | 6 -> 11 | 2 -> 8 | 0.114 -> 0.117 |
| later_start_a | back_2 | 0 -> 35 | 0 -> 2 | 0.035 -> 0.033 |
| later_start_a | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.221 |
| later_start_a | row_6 | 0 -> 23 | 0 -> 8 | 0.100 -> 0.083 |
| later_start_a | side_3 | 71 -> 60 | 5 -> 10 | 0.069 -> 0.106 |
| noise_s0 | back_2 | 64 -> 73 | 1 -> 3 | 0.055 -> 0.051 |
| noise_s0 | row_2 | 4 -> 32 | 2 -> 2 | 0.024 -> 0.027 |
| noise_s0 | row_6 | 43 -> 73 | 2 -> 3 | 0.098 -> 0.152 |
| noise_s0 | side_3 | 14 -> 38 | 5 -> 7 | 0.064 -> 0.070 |
| noise_s1 | back_2 | 0 -> 117 | 0 -> 1 | 0.054 -> 0.093 |
| noise_s1 | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.132 |
| noise_s1 | row_2 | 0 -> 22 | 0 -> 2 | 0.041 -> 0.082 |
| noise_s1 | row_6 | 0 -> 42 | 0 -> 11 | 0.117 -> 0.216 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.040 |
| noise_s1 | side_3 | 31 -> 121 | 4 -> 10 | 0.062 -> 0.067 |
| noise_s2 | back_2 | 0 -> 1 | 0 -> 2 | 0.043 -> 0.040 |
| noise_s2 | row_2 | 4 -> 16 | 2 -> 4 | 0.062 -> 0.113 |
| noise_s2 | row_6 | 8 -> 63 | 4 -> 6 | 0.205 -> 0.272 |
| noise_s2 | side_3 | 77 -> 86 | 2 -> 10 | 0.081 -> 0.086 |
| no_bottom_bias | back_2 | 0 -> 75 | 0 -> 6 | 0.301 -> 0.262 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.335 |
| no_bottom_bias | row_2 | 4 -> 4 | 2 -> 2 | 0.127 -> 0.093 |
| no_bottom_bias | row_5 | 121 -> 105 | 1 -> 3 | 0.171 -> 0.167 |
| no_bottom_bias | row_6 | 44 -> 82 | 6 -> 8 | 0.383 -> 0.313 |
| no_bottom_bias | side_3 | 0 -> 21 | 0 -> 8 | 0.142 -> 0.139 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_2 | 0 -> 144 | 0 -> 4 | 0.074 -> 0.056 |
| identity | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.177 |
| identity | row_2 | 32 -> 54 | 4 -> 4 | 0.060 -> 0.058 |
| identity | row_5 | 99 -> 80 | 3 -> 2 | 0.210 -> 0.203 |
| identity | row_6 | 16 -> 81 | 12 -> 3 | 0.173 -> 0.240 |
| identity | side_3 | 10 -> 60 | 4 -> 12 | 0.049 -> 0.052 |
| loop | back_2 | 0 -> 182 | 0 -> 5 | 0.051 -> 0.046 |
| loop | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.150 |
| loop | row_2 | 32 -> 54 | 4 -> 4 | 0.049 -> 0.049 |
| loop | row_5 | 249 -> 197 | 3 -> 3 | 0.175 -> 0.163 |
| loop | row_6 | 16 -> 81 | 12 -> 3 | 0.114 -> 0.147 |
| loop | side_3 | 10 -> 60 | 4 -> 12 | 0.050 -> 0.051 |
| speed_1p5 | back_2 | 0 -> 73 | 0 -> 5 | 0.058 -> 0.057 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.132 |
| speed_1p5 | row_2 | 3 -> 5 | 2 -> 3 | 0.033 -> 0.064 |
| speed_1p5 | row_6 | 1 -> 50 | 2 -> 7 | 0.314 -> 0.380 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 1 | 0.070 -> 0.060 |
| speed_1p5 | side_3 | 6 -> 11 | 2 -> 8 | 0.114 -> 0.117 |
| later_start_a | back_2 | 0 -> 35 | 0 -> 2 | 0.035 -> 0.033 |
| later_start_a | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.221 |
| later_start_a | row_6 | 0 -> 23 | 0 -> 8 | 0.100 -> 0.083 |
| later_start_a | side_3 | 71 -> 60 | 5 -> 10 | 0.069 -> 0.106 |
| noise_s0 | back_2 | 64 -> 73 | 1 -> 3 | 0.055 -> 0.051 |
| noise_s0 | row_2 | 4 -> 32 | 2 -> 2 | 0.024 -> 0.027 |
| noise_s0 | row_6 | 43 -> 73 | 2 -> 3 | 0.098 -> 0.152 |
| noise_s0 | side_3 | 14 -> 38 | 5 -> 7 | 0.064 -> 0.070 |
| noise_s1 | back_2 | 0 -> 117 | 0 -> 1 | 0.054 -> 0.093 |
| noise_s1 | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.132 |
| noise_s1 | row_2 | 0 -> 22 | 0 -> 2 | 0.041 -> 0.082 |
| noise_s1 | row_6 | 0 -> 42 | 0 -> 11 | 0.117 -> 0.216 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.040 |
| noise_s1 | side_3 | 31 -> 121 | 4 -> 10 | 0.062 -> 0.067 |
| noise_s2 | back_2 | 0 -> 1 | 0 -> 2 | 0.043 -> 0.040 |
| noise_s2 | row_2 | 4 -> 16 | 2 -> 4 | 0.062 -> 0.113 |
| noise_s2 | row_6 | 8 -> 63 | 4 -> 6 | 0.205 -> 0.272 |
| noise_s2 | side_3 | 77 -> 86 | 2 -> 10 | 0.081 -> 0.086 |
| no_bottom_bias | back_2 | 0 -> 75 | 0 -> 6 | 0.301 -> 0.262 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.335 |
| no_bottom_bias | row_2 | 4 -> 4 | 2 -> 2 | 0.127 -> 0.093 |
| no_bottom_bias | row_5 | 121 -> 105 | 1 -> 3 | 0.171 -> 0.167 |
| no_bottom_bias | row_6 | 44 -> 82 | 6 -> 8 | 0.383 -> 0.313 |
| no_bottom_bias | side_3 | 0 -> 21 | 0 -> 8 | 0.142 -> 0.139 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_6 0.0-8.0 s (81), row_2 0.1-0.4 s (4), back_2 0.5-14.3 s (139), row_2 0.6-5.5 s (50), side_3 1.5-4.9 s (35), row_5 3.0-10.9 s (80), side_3 5.1-5.8 s (8), side_3 6.3-6.4 s (2), side_3 6.8-7.2 s (5), side_3 7.4-8.0 s (7), side_3 13.1-13.3 s (3), back_2 14.6-15.0 s (5). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_6 0.0-8.0 s (81), row_2 0.1-0.4 s (4), back_2 0.5-14.3 s (139), row_2 0.6-5.5 s (50), side_3 1.5-4.9 s (35), row_5 3.0-10.9 s (80), side_3 5.1-5.8 s (8), side_3 6.3-6.4 s (2), side_3 6.8-7.2 s (5), side_3 7.4-8.0 s (7), side_3 13.1-13.3 s (3), back_2 14.6-18.8 s (43), row_5 18.4-30.0 s (117). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_6 0.0-0.0 s (1), row_5 0.2-10.0 s (99), back_2 0.3-0.5 s (3), row_6 0.3-4.5 s (43), row_2 1.2-1.3 s (2), side_3 1.2-1.3 s (2), side_3 1.6-1.7 s (2), side_3 2.3-2.3 s (1), back_2 2.6-9.5 s (70), row_2 3.2-3.4 s (3), row_6 4.8-5.3 s (6), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-1.3 s (13), row_6 0.3-2.2 s (20), back_2 0.5-3.9 s (35), side_3 1.7-2.0 s (4), side_3 2.7-2.7 s (1), row_6 3.1-3.1 s (1), side_3 3.1-6.9 s (39), row_6 3.9-4.0 s (2), row_5 8.6-10.5 s (20), side_3 8.6-8.8 s (3). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: row_6 0.0-7.1 s (72), side_3 0.0-0.3 s (4), row_2 0.1-3.2 s (32), back_2 0.2-0.4 s (3), side_1 0.3-0.6 s (4), side_3 0.8-3.1 s (24), side_1 1.5-1.6 s (2), row_5 1.6-15.0 s (135), side_3 5.2-5.2 s (1), side_3 7.2-8.0 s (9), row_6 7.3-7.3 s (1), back_2 8.1-15.0 s (70). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), row_6 0.5-3.4 s (30), side_3 0.8-2.7 s (20), side_3 3.1-3.8 s (8), back_2 3.4-15.0 s (117), row_2 3.4-5.5 s (22), side_3 4.0-6.4 s (25), row_6 5.3-5.4 s (2), row_6 5.6-6.2 s (7), side_3 6.7-11.7 s (51), row_6 6.8-6.8 s (1), row_6 8.2-8.3 s (2), side_3 12.6-14.2 s (17). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.5 s (5), row_5 0.1-15.0 s (150), row_6 0.3-4.2 s (40), back_2 0.4-0.4 s (1), side_1 0.9-1.4 s (6), side_3 2.2-2.2 s (1), side_3 2.8-3.0 s (3), side_3 3.3-3.4 s (2), row_2 3.6-4.6 s (11), row_6 5.3-7.2 s (20), side_3 6.3-6.5 s (3), side_3 7.2-14.8 s (77), row_6 7.4-7.6 s (3). Extra person: none.
- **no_bottom_bias**: wrong yaw: back_2 0.0-0.0 s (1), row_6 0.0-6.9 s (70), row_2 0.1-0.4 s (4), side_3 2.1-3.1 s (11), row_5 3.0-10.9 s (80), back_2 3.3-4.8 s (16), side_3 3.3-3.3 s (1), side_3 5.4-5.5 s (2), row_6 7.1-7.1 s (1), back_2 7.2-11.6 s (45), side_3 7.2-7.8 s (7), row_6 7.3-7.6 s (4), row_6 7.9-8.5 s (7), row_5 12.6-15.0 s (25), back_2 13.8-15.0 s (13). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [4.18, 6.23, 6.4], end [5.4, 6.5, 6.52].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 76.930 | 77.700 | 483.7 | 849.1 | 1546.7 | 84.220 |
| loop | 178.9 | 184.2 | 578.3 | 1008.0 | 1430.8 | 205.6 |
| speed_1p5 | 50.000 | 49.560 | 430.9 | 862.5 | 1641.2 | 53.670 |
| later_start_a | 49.230 | 49.700 | 435.1 | 788.0 | 1612.0 | 56.290 |
| noise_s0 | 52.880 | 52.520 | 337.2 | 595.6 | 847.3 | 63.000 |
| noise_s1 | 54.810 | 55.370 | 348.9 | 660.1 | 1345.4 | 60.500 |
| noise_s2 | 53.070 | 53.170 | 331.1 | 638.9 | 1150.5 | 60.830 |
| no_bottom_bias | 66.210 | 65.400 | 392.8 | 723.7 | 1387.8 | 85.060 |

