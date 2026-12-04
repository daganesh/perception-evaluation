# c04_ceiling_all_three vs parent it000_baseline_refactor and baseline it000_baseline_refactor

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

- Hypothesis: With all three input errors removed, what remains is the model's own error (priors, the assumed bottom shortfall, geometry, selection).
- Expected effect: The best accuracy this solver can reach on these scenes; compared with c01-c03 it shows whether the effects add up.
- Code: 5a2d97a0fc6e; inputs: ceiling / all_three; held out, not run: -
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| CA1 | False | Model limits position: official position mean still 6 cm or more (mean) with perfect inputs. | mean over 8: 0.058 |
| CA2 | True | Model limits yaw: wrong-yaw share still 0.03 or more (mean) with perfect inputs. | mean over 8: 0.047 |

## Guardrail regressions (detection, memory, ids)

None.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity__all_three | 0.060 (-0.053 / -0.053) | 0.228 (-0.102 / -0.102) | 0.135 (-0.104 / -0.104) | 0.041 (-0.051 / -0.051) | 0.044 (-0.073 / -0.073) | 5 (-20 / -20) | 57 (-23 / -23) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 65.520 (-18.700 / -18.700) |
| loop__all_three | 0.047 (-0.050 / -0.050) | 0.264 (-0.052 / -0.052) | 0.074 (-0.178 / -0.178) | 0.027 (-0.044 / -0.044) | 0.022 (-0.092 / -0.092) | 5 (-20 / -20) | 57 (-112 / -112) | 0 (-17 / -17) | 0 (-6 / -6) | 0 (-12 / -12) | 6 (= / =) | 0 (= / =) | 181.2 (-24.430 / -24.430) |
| speed_1p5__all_three | 0.062 (-0.077 / -0.077) | 0.221 (-0.213 / -0.213) | 0.153 (-0.127 / -0.127) | 0.048 (-0.073 / -0.073) | 0.053 (-0.071 / -0.071) | 3 (-6 / -6) | 45 (-54 / -54) | 0 (-8 / -8) | 0 (-2 / -2) | 0 (-1 / -1) | 5 (-2 / -2) | 0 (= / =) | 41.060 (-12.610 / -12.610) |
| later_start_a__all_three | 0.050 (-0.060 / -0.060) | 0.212 (-0.076 / -0.076) | 0.128 (-0.153 / -0.153) | 0.044 (-0.071 / -0.071) | 0.083 (-0.100 / -0.100) | 2 (-5 / -5) | 69 (+6 / +6) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 38.480 (-17.810 / -17.810) |
| noise_s0__all_three | 0.065 (-0.069 / -0.069) | 0.240 (-0.138 / -0.138) | 0.134 (-0.264 / -0.264) | 0.041 (-0.066 / -0.066) | 0.044 (-0.153 / -0.153) | 3 (-11 / -11) | 59 (-76 / -76) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 5 (-3 / -3) | 0 (= / =) | 65.950 (+2.950 / +2.950) |
| noise_s1__all_three | 0.060 (-0.069 / -0.069) | 0.196 (-0.165 / -0.165) | 0.135 (-0.161 / -0.161) | 0.041 (-0.062 / -0.062) | 0.042 (-0.096 / -0.096) | 5 (= / =) | 55 (-95 / -95) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (-3 / -3) | 0 (= / =) | 62.910 (+2.410 / +2.410) |
| noise_s2__all_three | 0.062 (-0.082 / -0.082) | 0.196 (-0.187 / -0.187) | 0.135 (-0.182 / -0.182) | 0.041 (-0.075 / -0.075) | 0.045 (-0.136 / -0.136) | 3 (-7 / -7) | 59 (-91 / -91) | 0 (= / =) | 0 (= / =) | 0 (-1 / -1) | 6 (-6 / -6) | 0 (= / =) | 60.980 (+0.150 / +0.150) |
| no_bottom_bias__all_three | 0.061 (-0.162 / -0.162) | 0.202 (-0.283 / -0.283) | 0.135 (-0.177 / -0.177) | 0.041 (-0.146 / -0.146) | 0.044 (-0.081 / -0.081) | 5 (-4 / -4) | 57 (-64 / -64) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 59.940 (-25.120 / -25.120) |

Seed spread of the baseline over noise_s0-s2 (max - min), a rough noise band: off_pos_mean 0.014, off_pos_p95 0.023, off_yaw_mean 0.103, af_pos_mean 0.013, af_yaw45_share 0.060, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 4, af_id_switches 0, time_official_s 2.500

## Accuracy worse than parent (any amount)

- later_start_a__all_three: af_wrong_yaw_longest 63 -> 69

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.010 |
| identity__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.074 -> 0.010 |
| identity__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.035 |
| identity__all_three | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.006 |
| identity__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.139 -> 0.083 |
| identity__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.011 |
| identity__all_three | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.022 |
| identity__all_three | row_6 | 16 -> 0 | 12 -> 0 | 0.173 -> 0.073 |
| identity__all_three | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.067 |
| identity__all_three | side_3 | 10 -> 59 | 4 -> 5 | 0.049 -> 0.080 |
| loop__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.048 -> 0.007 |
| loop__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.006 |
| loop__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.025 |
| loop__all_three | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.003 |
| loop__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.044 |
| loop__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.053 -> 0.008 |
| loop__all_three | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.014 |
| loop__all_three | row_6 | 16 -> 0 | 12 -> 0 | 0.114 -> 0.041 |
| loop__all_three | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.063 |
| loop__all_three | side_3 | 10 -> 59 | 4 -> 5 | 0.050 -> 0.044 |
| speed_1p5__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.011 |
| speed_1p5__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.012 |
| speed_1p5__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.041 |
| speed_1p5__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.258 |
| speed_1p5__all_three | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.006 |
| speed_1p5__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.092 |
| speed_1p5__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.009 |
| speed_1p5__all_three | row_5 | 99 -> 0 | 1 -> 0 | 0.262 -> 0.012 |
| speed_1p5__all_three | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.077 |
| speed_1p5__all_three | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.067 |
| speed_1p5__all_three | side_3 | 6 -> 48 | 2 -> 3 | 0.114 -> 0.087 |
| later_start_a__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.010 |
| later_start_a__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.035 -> 0.004 |
| later_start_a__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.035 |
| later_start_a__all_three | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.005 |
| later_start_a__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.070 |
| later_start_a__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.056 -> 0.004 |
| later_start_a__all_three | row_5 | 83 -> 0 | 2 -> 0 | 0.198 -> 0.008 |
| later_start_a__all_three | row_6 | 0 -> 0 | 0 -> 0 | 0.100 -> 0.043 |
| later_start_a__all_three | side_2 | 0 -> 1 | 0 -> 1 | 0.162 -> 0.113 |
| later_start_a__all_three | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.086 |
| noise_s0__all_three | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.010 |
| noise_s0__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.034 |
| noise_s0__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.129 |
| noise_s0__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.024 -> 0.006 |
| noise_s0__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.080 |
| noise_s0__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.012 |
| noise_s0__all_three | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.022 |
| noise_s0__all_three | row_6 | 43 -> 0 | 2 -> 0 | 0.098 -> 0.073 |
| noise_s0__all_three | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.067 |
| noise_s0__all_three | side_3 | 14 -> 60 | 5 -> 3 | 0.064 -> 0.082 |
| noise_s1__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.010 |
| noise_s1__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.008 |
| noise_s1__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.033 |
| noise_s1__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.129 |
| noise_s1__all_three | row_2 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.006 |
| noise_s1__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.082 |
| noise_s1__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.011 |
| noise_s1__all_three | row_5 | 150 -> 0 | 0 -> 0 | 0.337 -> 0.022 |
| noise_s1__all_three | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.073 |
| noise_s1__all_three | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.067 |
| noise_s1__all_three | side_3 | 31 -> 57 | 4 -> 5 | 0.062 -> 0.080 |
| noise_s2__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.010 |
| noise_s2__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.043 -> 0.010 |
| noise_s2__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.034 |
| noise_s2__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.129 |
| noise_s2__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.006 |
| noise_s2__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.123 -> 0.081 |
| noise_s2__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.011 |
| noise_s2__all_three | row_5 | 150 -> 0 | 0 -> 0 | 0.319 -> 0.022 |
| noise_s2__all_three | row_6 | 8 -> 0 | 4 -> 0 | 0.205 -> 0.072 |
| noise_s2__all_three | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.067 |
| noise_s2__all_three | side_3 | 77 -> 61 | 2 -> 3 | 0.081 -> 0.082 |
| no_bottom_bias__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.010 |
| no_bottom_bias__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.010 |
| no_bottom_bias__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.035 |
| no_bottom_bias__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.006 |
| no_bottom_bias__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.083 |
| no_bottom_bias__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.011 |
| no_bottom_bias__all_three | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.022 |
| no_bottom_bias__all_three | row_6 | 44 -> 0 | 6 -> 0 | 0.383 -> 0.073 |
| no_bottom_bias__all_three | side_3 | 0 -> 59 | 0 -> 5 | 0.142 -> 0.080 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.010 |
| identity__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.074 -> 0.010 |
| identity__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.035 |
| identity__all_three | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.006 |
| identity__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.139 -> 0.083 |
| identity__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.011 |
| identity__all_three | row_5 | 99 -> 0 | 3 -> 0 | 0.210 -> 0.022 |
| identity__all_three | row_6 | 16 -> 0 | 12 -> 0 | 0.173 -> 0.073 |
| identity__all_three | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.067 |
| identity__all_three | side_3 | 10 -> 59 | 4 -> 5 | 0.049 -> 0.080 |
| loop__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.048 -> 0.007 |
| loop__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.006 |
| loop__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.025 |
| loop__all_three | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.003 |
| loop__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.044 |
| loop__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.053 -> 0.008 |
| loop__all_three | row_5 | 249 -> 0 | 3 -> 0 | 0.175 -> 0.014 |
| loop__all_three | row_6 | 16 -> 0 | 12 -> 0 | 0.114 -> 0.041 |
| loop__all_three | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.063 |
| loop__all_three | side_3 | 10 -> 59 | 4 -> 5 | 0.050 -> 0.044 |
| speed_1p5__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.011 |
| speed_1p5__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.012 |
| speed_1p5__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.041 |
| speed_1p5__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.258 |
| speed_1p5__all_three | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.006 |
| speed_1p5__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.092 |
| speed_1p5__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.009 |
| speed_1p5__all_three | row_5 | 99 -> 0 | 1 -> 0 | 0.262 -> 0.012 |
| speed_1p5__all_three | row_6 | 1 -> 0 | 2 -> 0 | 0.314 -> 0.077 |
| speed_1p5__all_three | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.067 |
| speed_1p5__all_three | side_3 | 6 -> 48 | 2 -> 3 | 0.114 -> 0.087 |
| later_start_a__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.010 |
| later_start_a__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.035 -> 0.004 |
| later_start_a__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.035 |
| later_start_a__all_three | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.005 |
| later_start_a__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.070 |
| later_start_a__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.056 -> 0.004 |
| later_start_a__all_three | row_5 | 83 -> 0 | 2 -> 0 | 0.198 -> 0.008 |
| later_start_a__all_three | row_6 | 0 -> 0 | 0 -> 0 | 0.100 -> 0.043 |
| later_start_a__all_three | side_2 | 0 -> 1 | 0 -> 1 | 0.162 -> 0.113 |
| later_start_a__all_three | side_3 | 71 -> 69 | 5 -> 1 | 0.069 -> 0.086 |
| noise_s0__all_three | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.010 |
| noise_s0__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.034 |
| noise_s0__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.129 |
| noise_s0__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.024 -> 0.006 |
| noise_s0__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.080 |
| noise_s0__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.012 |
| noise_s0__all_three | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.022 |
| noise_s0__all_three | row_6 | 43 -> 0 | 2 -> 0 | 0.098 -> 0.073 |
| noise_s0__all_three | side_1 | 7 -> 0 | 3 -> 0 | 0.060 -> 0.067 |
| noise_s0__all_three | side_3 | 14 -> 60 | 5 -> 3 | 0.064 -> 0.082 |
| noise_s1__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.010 |
| noise_s1__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.008 |
| noise_s1__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.033 |
| noise_s1__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.129 |
| noise_s1__all_three | row_2 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.006 |
| noise_s1__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.082 |
| noise_s1__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.011 |
| noise_s1__all_three | row_5 | 150 -> 0 | 0 -> 0 | 0.337 -> 0.022 |
| noise_s1__all_three | row_6 | 0 -> 0 | 0 -> 0 | 0.117 -> 0.073 |
| noise_s1__all_three | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.067 |
| noise_s1__all_three | side_3 | 31 -> 57 | 4 -> 5 | 0.062 -> 0.080 |
| noise_s2__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.010 |
| noise_s2__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.043 -> 0.010 |
| noise_s2__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.034 |
| noise_s2__all_three | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.129 |
| noise_s2__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.006 |
| noise_s2__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.123 -> 0.081 |
| noise_s2__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.011 |
| noise_s2__all_three | row_5 | 150 -> 0 | 0 -> 0 | 0.319 -> 0.022 |
| noise_s2__all_three | row_6 | 8 -> 0 | 4 -> 0 | 0.205 -> 0.072 |
| noise_s2__all_three | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.067 |
| noise_s2__all_three | side_3 | 77 -> 61 | 2 -> 3 | 0.081 -> 0.082 |
| no_bottom_bias__all_three | back_1 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.010 |
| no_bottom_bias__all_three | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.010 |
| no_bottom_bias__all_three | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.035 |
| no_bottom_bias__all_three | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.006 |
| no_bottom_bias__all_three | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.083 |
| no_bottom_bias__all_three | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.011 |
| no_bottom_bias__all_three | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.022 |
| no_bottom_bias__all_three | row_6 | 44 -> 0 | 6 -> 0 | 0.383 -> 0.073 |
| no_bottom_bias__all_three | side_3 | 0 -> 59 | 0 -> 5 | 0.142 -> 0.080 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity__all_three**: wrong yaw: side_3 0.0-5.6 s (57), side_3 5.8-5.8 s (1), side_3 6.0-6.0 s (1). Extra person: none.
- **loop__all_three**: wrong yaw: side_3 0.0-5.6 s (57), side_3 5.8-5.8 s (1), side_3 6.0-6.0 s (1). Extra person: none.
- **speed_1p5__all_three**: wrong yaw: side_3 0.0-4.4 s (45), side_3 4.7-4.9 s (3). Extra person: none.
- **later_start_a__all_three**: wrong yaw: side_2 0.1-0.1 s (1), side_3 0.1-6.9 s (69). Extra person: none.
- **noise_s0__all_three**: wrong yaw: side_3 0.0-5.8 s (59), side_3 6.0-6.0 s (1). Extra person: none.
- **noise_s1__all_three**: wrong yaw: side_3 0.2-5.6 s (55), side_3 5.8-5.8 s (1), side_3 6.0-6.0 s (1). Extra person: none.
- **noise_s2__all_three**: wrong yaw: side_3 0.0-5.8 s (59), side_3 6.0-6.1 s (2). Extra person: none.
- **no_bottom_bias__all_three**: wrong yaw: side_3 0.0-5.6 s (57), side_3 5.8-5.8 s (1), side_3 6.0-6.0 s (1). Extra person: none.

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [4.04, 7.36, 6.1], end [6.03, 7.69, 6.59].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity__all_three | 65.520 | 65.970 | 443.0 | 714.9 | 807.2 | 84.220 |
| loop__all_three | 181.2 | 185.5 | 604.9 | 1024.3 | 1344.0 | 205.6 |
| speed_1p5__all_three | 41.060 | 40.750 | 409.2 | 634.7 | 816.4 | 53.670 |
| later_start_a__all_three | 38.480 | 38.340 | 341.4 | 599.6 | 764.8 | 56.290 |
| noise_s0__all_three | 65.950 | 65.740 | 428.2 | 690.7 | 825.2 | 63.000 |
| noise_s1__all_three | 62.910 | 62.860 | 405.9 | 637.2 | 817.4 | 60.500 |
| noise_s2__all_three | 60.980 | 60.880 | 371.1 | 683.6 | 798.2 | 60.830 |
| no_bottom_bias__all_three | 59.940 | 59.980 | 388.1 | 673.7 | 821.4 | 85.060 |

