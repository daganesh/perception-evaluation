# c03_ceiling_fill_missing vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

- Hypothesis: Withheld boxes cost little: the world model remembers static objects, so filling gaps changes accuracy only on the noise variants (30% extra drops).
- Expected effect: Clean variants within a few mm; noise variants closer to identity.
- Code: 250ae92b17da; inputs: ceiling / fill_missing; held out, not run: -
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| CA1 | True | Gaps material on the noise variants: all-images position mean falls by 1 cm or more (mean of the 3 seeds). | mean over 3: 0.069 vs baseline 0.108 |
| CA2 | True | Gaps material for yaw on the noise variants: wrong-yaw share falls by 0.03 or more (mean of seeds). | mean over 3: 0.099 vs baseline 0.173 |

## Guardrail regressions (detection, memory, ids)

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity__fill_missing | off_dup | 0 | 3 |  |
| parent | identity__fill_missing | af_static_dup | 1 | 14 |  |
| parent | loop__fill_missing | off_dup | 0 | 32 |  |
| parent | loop__fill_missing | af_static_dup | 1 | 164 |  |
| parent | later_start_a__fill_missing | off_dup | 0 | 3 |  |
| parent | later_start_a__fill_missing | af_static_dup | 1 | 15 |  |
| parent | noise_s0__fill_missing | off_dup | 0 | 3 |  |
| parent | noise_s0__fill_missing | af_static_dup | 1 | 14 |  |
| parent | noise_s1__fill_missing | off_fp | 1 | 2 |  |
| parent | noise_s1__fill_missing | af_static_fp | 0 | 4 |  |
| parent | no_bottom_bias__fill_missing | off_dup | 0 | 1 |  |
| parent | no_bottom_bias__fill_missing | af_static_dup | 1 | 4 |  |
| baseline | identity__fill_missing | off_dup | 0 | 3 |  |
| baseline | identity__fill_missing | af_static_dup | 1 | 14 |  |
| baseline | loop__fill_missing | off_dup | 0 | 32 |  |
| baseline | loop__fill_missing | af_static_dup | 1 | 164 |  |
| baseline | later_start_a__fill_missing | off_dup | 0 | 3 |  |
| baseline | later_start_a__fill_missing | af_static_dup | 1 | 15 |  |
| baseline | noise_s0__fill_missing | off_dup | 0 | 3 |  |
| baseline | noise_s0__fill_missing | af_static_dup | 1 | 14 |  |
| baseline | noise_s1__fill_missing | off_fp | 1 | 2 |  |
| baseline | noise_s1__fill_missing | af_static_fp | 0 | 4 |  |
| baseline | no_bottom_bias__fill_missing | off_dup | 0 | 1 |  |
| baseline | no_bottom_bias__fill_missing | af_static_dup | 1 | 4 |  |

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity__fill_missing | 0.094 (-0.019 / -0.019) | 0.306 (-0.024 / -0.024) | 0.140 (-0.099 / -0.099) | 0.074 (-0.018 / -0.018) | 0.038 (-0.078 / -0.078) | 12 (-13 / -13) | 32 (-48 / -48) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 5 (-1 / -1) | 0 (= / =) | 93.980 (+9.760 / +9.760) |
| loop__fill_missing | 0.084 (-0.014 / -0.014) | 0.301 (-0.015 / -0.015) | 0.098 (-0.153 / -0.153) | 0.060 (-0.011 / -0.011) | 0.019 (-0.095 / -0.095) | 12 (-13 / -13) | 32 (-137 / -137) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 5 (-1 / -1) | 0 (= / =) | 228.8 (+23.180 / +23.180) |
| speed_1p5__fill_missing | 0.106 (-0.034 / -0.034) | 0.341 (-0.092 / -0.092) | 0.206 (-0.075 / -0.075) | 0.090 (-0.031 / -0.031) | 0.090 (-0.035 / -0.035) | 10 (+1 / +1) | 32 (-67 / -67) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 5 (-2 / -2) | 0 (= / =) | 56.120 (+2.450 / +2.450) |
| later_start_a__fill_missing | 0.094 (-0.017 / -0.017) | 0.245 (-0.043 / -0.043) | 0.219 (-0.061 / -0.061) | 0.095 (-0.020 / -0.020) | 0.132 (-0.051 / -0.051) | 2 (-5 / -5) | 69 (+6 / +6) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 60.180 (+3.890 / +3.890) |
| noise_s0__fill_missing | 0.091 (-0.043 / -0.043) | 0.257 (-0.121 / -0.121) | 0.161 (-0.237 / -0.237) | 0.066 (-0.040 / -0.040) | 0.045 (-0.153 / -0.153) | 15 (+1 / +1) | 36 (-99 / -99) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 4 (-4 / -4) | 0 (= / =) | 89.200 (+26.200 / +26.200) |
| noise_s1__fill_missing | 0.086 (-0.043 / -0.043) | 0.267 (-0.094 / -0.094) | 0.292 (-0.003 / -0.003) | 0.065 (-0.038 / -0.038) | 0.120 (-0.018 / -0.018) | 16 (+11 / +11) | 62 (-88 / -88) | 7 (= / =) | 2 (+1 / +1) | 4 (+4 / +4) | 7 (-4 / -4) | 0 (= / =) | 89.250 (+28.750 / +28.750) |
| noise_s2__fill_missing | 0.096 (-0.047 / -0.047) | 0.284 (-0.099 / -0.099) | 0.267 (-0.049 / -0.049) | 0.076 (-0.041 / -0.041) | 0.132 (-0.050 / -0.050) | 27 (+17 / +17) | 79 (-71 / -71) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 6 (-6 / -6) | 0 (= / =) | 77.810 (+16.980 / +16.980) |
| no_bottom_bias__fill_missing | 0.194 (-0.029 / -0.029) | 0.419 (-0.066 / -0.066) | 0.183 (-0.128 / -0.128) | 0.158 (-0.029 / -0.029) | 0.056 (-0.069 / -0.069) | 16 (+7 / +7) | 35 (-86 / -86) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 5 (-1 / -1) | 0 (= / =) | 82.110 (-2.950 / -2.950) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- speed_1p5__fill_missing: af_yaw_flips 9 -> 10
- later_start_a__fill_missing: af_wrong_yaw_longest 63 -> 69
- noise_s0__fill_missing: af_yaw_flips 14 -> 15
- noise_s1__fill_missing: af_yaw_flips 5 -> 16
- noise_s2__fill_missing: af_yaw_flips 10 -> 27
- no_bottom_bias__fill_missing: af_yaw_flips 9 -> 16

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__fill_missing | row_2 | 32 -> 4 | 4 -> 2 | 0.060 -> 0.044 |
| identity__fill_missing | row_5 | 99 -> 32 | 3 -> 2 | 0.210 -> 0.109 |
| identity__fill_missing | row_6 | 16 -> 3 | 12 -> 2 | 0.173 -> 0.154 |
| loop__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.074 |
| loop__fill_missing | row_2 | 32 -> 4 | 4 -> 2 | 0.049 -> 0.038 |
| loop__fill_missing | row_5 | 249 -> 32 | 3 -> 2 | 0.175 -> 0.073 |
| loop__fill_missing | row_6 | 16 -> 3 | 12 -> 2 | 0.114 -> 0.128 |
| speed_1p5__fill_missing | back_2 | 0 -> 20 | 0 -> 2 | 0.058 -> 0.055 |
| speed_1p5__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.066 |
| speed_1p5__fill_missing | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.027 |
| speed_1p5__fill_missing | row_5 | 99 -> 49 | 1 -> 4 | 0.262 -> 0.154 |
| speed_1p5__fill_missing | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.244 |
| speed_1p5__fill_missing | side_3 | 6 -> 8 | 2 -> 2 | 0.114 -> 0.060 |
| later_start_a__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.118 |
| later_start_a__fill_missing | row_5 | 83 -> 42 | 2 -> 1 | 0.198 -> 0.122 |
| later_start_a__fill_missing | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.064 |
| noise_s0__fill_missing | back_2 | 64 -> 36 | 1 -> 2 | 0.055 -> 0.040 |
| noise_s0__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.128 |
| noise_s0__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.143 |
| noise_s0__fill_missing | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.134 |
| noise_s0__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.066 |
| noise_s0__fill_missing | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.092 |
| noise_s0__fill_missing | row_6 | 43 -> 2 | 2 -> 2 | 0.098 -> 0.067 |
| noise_s0__fill_missing | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.062 |
| noise_s0__fill_missing | side_3 | 14 -> 19 | 5 -> 9 | 0.064 -> 0.037 |
| noise_s1__fill_missing | back_2 | 0 -> 62 | 0 -> 1 | 0.054 -> 0.051 |
| noise_s1__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.119 |
| noise_s1__fill_missing | row_2 | 0 -> 7 | 0 -> 3 | 0.041 -> 0.022 |
| noise_s1__fill_missing | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.118 |
| noise_s1__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.055 |
| noise_s1__fill_missing | row_5 | 150 -> 61 | 0 -> 1 | 0.337 -> 0.146 |
| noise_s1__fill_missing | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.074 |
| noise_s1__fill_missing | side_3 | 31 -> 31 | 4 -> 10 | 0.062 -> 0.034 |
| noise_s2__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.137 |
| noise_s2__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.082 |
| noise_s2__fill_missing | row_2 | 4 -> 2 | 2 -> 4 | 0.062 -> 0.030 |
| noise_s2__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.044 |
| noise_s2__fill_missing | row_5 | 150 -> 103 | 0 -> 3 | 0.319 -> 0.162 |
| noise_s2__fill_missing | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.086 |
| noise_s2__fill_missing | side_3 | 77 -> 68 | 2 -> 16 | 0.081 -> 0.103 |
| no_bottom_bias__fill_missing | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.257 |
| no_bottom_bias__fill_missing | row_2 | 4 -> 6 | 2 -> 4 | 0.127 -> 0.092 |
| no_bottom_bias__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.291 |
| no_bottom_bias__fill_missing | row_5 | 121 -> 35 | 1 -> 2 | 0.171 -> 0.098 |
| no_bottom_bias__fill_missing | row_6 | 44 -> 30 | 6 -> 4 | 0.383 -> 0.321 |
| no_bottom_bias__fill_missing | side_3 | 0 -> 5 | 0 -> 6 | 0.142 -> 0.125 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__fill_missing | row_2 | 32 -> 4 | 4 -> 2 | 0.060 -> 0.044 |
| identity__fill_missing | row_5 | 99 -> 32 | 3 -> 2 | 0.210 -> 0.109 |
| identity__fill_missing | row_6 | 16 -> 3 | 12 -> 2 | 0.173 -> 0.154 |
| loop__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.074 |
| loop__fill_missing | row_2 | 32 -> 4 | 4 -> 2 | 0.049 -> 0.038 |
| loop__fill_missing | row_5 | 249 -> 32 | 3 -> 2 | 0.175 -> 0.073 |
| loop__fill_missing | row_6 | 16 -> 3 | 12 -> 2 | 0.114 -> 0.128 |
| speed_1p5__fill_missing | back_2 | 0 -> 20 | 0 -> 2 | 0.058 -> 0.055 |
| speed_1p5__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.066 |
| speed_1p5__fill_missing | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.027 |
| speed_1p5__fill_missing | row_5 | 99 -> 49 | 1 -> 4 | 0.262 -> 0.154 |
| speed_1p5__fill_missing | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.244 |
| speed_1p5__fill_missing | side_3 | 6 -> 8 | 2 -> 2 | 0.114 -> 0.060 |
| later_start_a__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.118 |
| later_start_a__fill_missing | row_5 | 83 -> 42 | 2 -> 1 | 0.198 -> 0.122 |
| later_start_a__fill_missing | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.064 |
| noise_s0__fill_missing | back_2 | 64 -> 36 | 1 -> 2 | 0.055 -> 0.040 |
| noise_s0__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.128 |
| noise_s0__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.143 |
| noise_s0__fill_missing | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.134 |
| noise_s0__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.066 |
| noise_s0__fill_missing | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.092 |
| noise_s0__fill_missing | row_6 | 43 -> 2 | 2 -> 2 | 0.098 -> 0.067 |
| noise_s0__fill_missing | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.062 |
| noise_s0__fill_missing | side_3 | 14 -> 19 | 5 -> 9 | 0.064 -> 0.037 |
| noise_s1__fill_missing | back_2 | 0 -> 62 | 0 -> 1 | 0.054 -> 0.051 |
| noise_s1__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.119 |
| noise_s1__fill_missing | row_2 | 0 -> 7 | 0 -> 3 | 0.041 -> 0.022 |
| noise_s1__fill_missing | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.118 |
| noise_s1__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.055 |
| noise_s1__fill_missing | row_5 | 150 -> 61 | 0 -> 1 | 0.337 -> 0.146 |
| noise_s1__fill_missing | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.074 |
| noise_s1__fill_missing | side_3 | 31 -> 31 | 4 -> 10 | 0.062 -> 0.034 |
| noise_s2__fill_missing | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.137 |
| noise_s2__fill_missing | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.082 |
| noise_s2__fill_missing | row_2 | 4 -> 2 | 2 -> 4 | 0.062 -> 0.030 |
| noise_s2__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.044 |
| noise_s2__fill_missing | row_5 | 150 -> 103 | 0 -> 3 | 0.319 -> 0.162 |
| noise_s2__fill_missing | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.086 |
| noise_s2__fill_missing | side_3 | 77 -> 68 | 2 -> 16 | 0.081 -> 0.103 |
| no_bottom_bias__fill_missing | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.257 |
| no_bottom_bias__fill_missing | row_2 | 4 -> 6 | 2 -> 4 | 0.127 -> 0.092 |
| no_bottom_bias__fill_missing | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.291 |
| no_bottom_bias__fill_missing | row_5 | 121 -> 35 | 1 -> 2 | 0.171 -> 0.098 |
| no_bottom_bias__fill_missing | row_6 | 44 -> 30 | 6 -> 4 | 0.383 -> 0.321 |
| no_bottom_bias__fill_missing | side_3 | 0 -> 5 | 0 -> 6 | 0.142 -> 0.125 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity__fill_missing**: wrong yaw: row_2 0.1-0.4 s (4), side_1 1.1-1.2 s (2), row_5 2.7-5.8 s (32), side_3 3.0-3.0 s (1), row_6 6.1-6.3 s (3), side_3 7.1-8.0 s (10). Extra person: 9.8-10.4 s (7).
- **loop__fill_missing**: wrong yaw: row_2 0.1-0.4 s (4), side_1 1.1-1.2 s (2), row_5 2.7-5.8 s (32), side_3 3.0-3.0 s (1), row_6 6.1-6.3 s (3), side_3 7.1-8.0 s (10). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5__fill_missing**: wrong yaw: side_1 0.5-0.8 s (4), row_5 1.9-5.0 s (32), side_3 4.6-5.3 s (8), row_5 5.3-6.9 s (17), back_2 5.9-7.8 s (20). Extra person: 6.5-7.2 s (8).
- **later_start_a__fill_missing**: wrong yaw: row_5 0.1-4.2 s (42), side_3 0.1-6.9 s (69). Extra person: 5.3-5.9 s (7).
- **noise_s0__fill_missing**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_3 1.1-1.7 s (7), side_3 2.0-2.0 s (1), side_3 2.4-3.1 s (8), row_6 7.7-7.8 s (2), side_3 7.9-7.9 s (1), back_2 8.1-11.6 s (36). Extra person: none.
- **noise_s1__fill_missing**: wrong yaw: row_5 0.1-6.1 s (61), side_1 0.1-0.1 s (1), row_2 0.2-0.4 s (3), side_3 1.0-1.8 s (9), side_3 3.0-3.0 s (1), row_2 3.8-4.1 s (4), side_3 6.8-8.0 s (13), back_2 8.9-15.0 s (62), side_3 12.7-13.3 s (7), side_3 13.6-13.6 s (1). Extra person: 9.8-10.4 s (7).
- **noise_s2__fill_missing**: wrong yaw: row_2 0.1-0.1 s (1), row_5 0.1-7.9 s (79), row_2 0.3-0.3 s (1), side_1 1.1-1.4 s (4), side_3 3.0-3.0 s (1), side_3 3.4-3.4 s (1), side_3 6.0-6.0 s (1), side_3 6.5-6.5 s (1), side_3 6.8-11.4 s (47), row_6 8.2-8.2 s (1), row_5 10.7-13.0 s (24), side_3 12.7-14.1 s (15), side_3 14.5-14.5 s (1), side_3 14.7-14.7 s (1). Extra person: none.
- **no_bottom_bias__fill_missing**: wrong yaw: row_2 0.1-0.4 s (4), row_5 2.7-6.1 s (35), row_2 5.3-5.4 s (2), row_6 5.3-8.0 s (28), side_3 7.2-7.2 s (1), side_3 7.4-7.6 s (3), side_3 7.9-7.9 s (1), row_6 8.2-8.3 s (2). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [13.0, 11.09, 6.29], end [6.06, 8.09, 6.29].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity__fill_missing | 93.980 | 95.070 | 654.0 | 1123.1 | 1384.3 | 84.220 |
| loop__fill_missing | 228.8 | 234.3 | 793.6 | 1319.9 | 1551.6 | 205.6 |
| speed_1p5__fill_missing | 56.120 | 56.470 | 555.0 | 962.5 | 1374.0 | 53.670 |
| later_start_a__fill_missing | 60.180 | 60.320 | 512.2 | 977.0 | 1518.6 | 56.290 |
| noise_s0__fill_missing | 89.200 | 89.530 | 592.5 | 922.0 | 1157.2 | 63.000 |
| noise_s1__fill_missing | 89.250 | 90.320 | 591.0 | 933.2 | 1242.5 | 60.500 |
| noise_s2__fill_missing | 77.810 | 77.130 | 513.4 | 876.9 | 1470.8 | 60.830 |
| no_bottom_bias__fill_missing | 82.110 | 81.480 | 551.5 | 959.2 | 1723.1 | 85.060 |

