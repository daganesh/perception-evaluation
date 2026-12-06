# it022_obs_online_bottom_shortfall vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05, post hoc): inconclusive.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06, post hoc): not accepted as a flag: no significant gain; not a candidate for promotion to default.**

- Hypothesis: The fixed 5.5% bottom shortfall is the largest single model assumption (removing it from the data doubles position error). Estimating it online from bottom-edge residuals of well-observed, unoccluded, uncut boxes keeps accuracy here and protects against a detector without it.
- Expected effect: no_bottom_bias position mean from 0.223 m towards 0.12 m; other variants unchanged within 5 mm.
- Code: 4167621a1f75; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "online_shortfall", `algorithms.observation_model.params.min_boxes` "<absent>" -> 30, `algorithms.observation_model.params.min_tracks` "<absent>" -> 3, `algorithms.observation_model.params.prior_boxes` "<absent>" -> 50

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| PA1 | False | Other variants not worse: official position mean within 5 mm on the mean of the 10 others. | mean over 10: 0.146 vs parent 0.133 |
| PA3 | False | Not worse on any of the six noise seeds. | noise_s0 0.121 (ref 0.106); noise_s1 0.122 (ref 0.103); noise_s2 0.142 (ref 0.116); noise_s3 0.131 (ref 0.129); noise_s4 0.168 (ref 0.161); noise_s5 0.147 (ref 0.124) |
| PA4 | True | In-view p95 not worse by more than 5 mm on the mean over variants. | mean over 11: 0.386 vs parent 0.385 |
| PA5 | False | No object gains more than 5 cm of mean position error or 10 wrong-yaw images on any variant. | loop/back_3 yaw +0 pos +0.059; loop/row_6 yaw +4 pos +0.068; speed_1p5/back_2 yaw +0 pos +0.051; speed_1p5/row_4 yaw +0 pos +0.079; later_start_a/row_5 yaw +22 pos +0.023; noise_s0/row_6 yaw -4 pos +0.058; noise_s1/back_2 yaw +0 pos +0.057; noise_s1/back_3 yaw +0 pos +0.074; noise_s1/row_4 yaw +0 pos +0.075; noise_s1/row_6 yaw +11 pos +0.053; noise_s2/back_3 yaw +0 pos +0.077; noise_s2/row_6 yaw -5 pos +0.108; noise_s5/back_3 yaw +0 pos +0.079; noise_s5/row_6 yaw -4 pos +0.074 |
| PA6 | True | Wrong-yaw share not worse by more than 0.01 on the mean over variants. | mean over 11: 0.185 vs parent 0.182 |
| PA7 | False | Robust to a detector without the bottom shortfall: no_bottom_bias official position mean at most 0.15 m (baseline 0.223). | no_bottom_bias 0.192 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| PR1 | True | In-view position mean worse by more than 1.5 cm (the baseline's seed spread) on any variant. | identity 0.117 (ref 0.113); loop 0.111 (ref 0.097); speed_1p5 0.134 (ref 0.140); later_start_a 0.122 (ref 0.111); noise_s0 0.150 (ref 0.134); noise_s1 0.153 (ref 0.129); noise_s2 0.174 (ref 0.144); noise_s3 0.149 (ref 0.148); noise_s4 0.186 (ref 0.177); noise_s5 0.163 (ref 0.136); no_bottom_bias 0.192 (ref 0.223) |
| PR2 | False | Wrong-yaw share worse by more than 0.02 on the mean over variants. | mean over 11: 0.185 vs parent 0.182 |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | no_bottom_bias | af_static_fp | 0 | 1 |  |
| baseline | no_bottom_bias | af_static_fp | 0 | 1 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: not accepted as a flag: no significant gain.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

**Post hoc.** R2 was written on 2026-12-06, after this run and with its results known.

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | +0.009118 | 2 / 9 / 0 | 0.065 | -0.001137 .. +0.01796 | no |
| af_pos_mean (lower) | +0.006873 | 2 / 9 / 0 | 0.065 | -0.002027 .. +0.01477 | no |
| af_yaw45_share (lower) | +0.002409 | 4 / 7 / 0 | 0.549 | -0.002109 .. +0.008073 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: none.

Significant harms: none.

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | **no** |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | yes |
| run time judged (real-time run) | **no** |

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: inconclusive.** Pre-registered verdict: meets rejection criteria.

**Post hoc.** R1 was written on 2026-12-05, after this run and with its results known. This is a re-judgement under changed rules, not a pre-registered pass.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| PA1 | False | False | unchanged | as pre-registered |
| PA3 | False | False | each-in-spread | worst noise_s2 +0.0254; seed range of parent 0.0581; limit on one variant 0.0581; mean worsening +0.01523 (limit 0) |
| PA4 | True | True | unchanged | as pre-registered |
| PA5 | False | True | objects | no object systematically worse beyond the limits (15 object-variant pairs beyond the limit on one variant, not blocking) |
| PA6 | True | True | unchanged | as pre-registered |
| PA7 | False | False | unchanged | as pre-registered |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| PR1 | True | False | any-beyond-spread | worst noise_s2 +0.03; seed range of parent 0.0475; fires at 0.0475: no variant |
| PR2 | False | False | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s5 +0.01 | -0.0111 | 6 / 5 / 0 | 1.000 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | +0.009118 | +0.0114 | 2 / 9 / 0 | 0.065 | -0.001137 .. +0.01796 |  | 0.048 |
| off_pos_mean, noise seeds only | 6 | +0.01783 | +0.01965 | 0 / 6 / 0 | 0.031 | +0.009617 .. +0.0253 | harm | |
| off_pos_p95 (lower), all variants | 11 | +0.0008909 | +0.0076 | 5 / 6 / 0 | 1.000 | -0.01927 .. +0.02 |  | 0.237 |
| off_pos_p95, noise seeds only | 6 | +0.01603 | +0.0111 | 1 / 5 / 0 | 0.219 | +0.002067 .. +0.03393 | harm | |
| af_pos_mean (lower), all variants | 11 | +0.006873 | +0.0088 | 2 / 9 / 0 | 0.065 | -0.002027 .. +0.01477 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | +0.01523 | +0.01685 | 0 / 6 / 0 | 0.031 | +0.008533 .. +0.0215 | harm | |
| af_pos_p95 (lower), all variants | 11 | -0.004109 | +0.0098 | 4 / 7 / 0 | 0.549 | -0.02793 .. +0.0181 |  | 0.129 |
| af_pos_p95, noise seeds only | 6 | +0.01232 | +0.01645 | 1 / 5 / 0 | 0.219 | -0.01407 .. +0.03458 |  | |
| off_yaw_mean (lower), all variants | 11 | +0.003191 | -0.0019 | 6 / 5 / 0 | 1.000 | -0.005273 .. +0.01245 |  | 0.156 |
| off_yaw_mean, noise seeds only | 6 | -0.001183 | -0.00255 | 4 / 2 / 0 | 0.688 | -0.00985 .. +0.007517 |  | |
| af_yaw45_share (lower), all variants | 11 | +0.002409 | +0.0023 | 4 / 7 / 0 | 0.549 | -0.002109 .. +0.008073 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | +0.0002333 | +0.00075 | 3 / 3 / 0 | 1.000 | -0.003367 .. +0.003717 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | +2.273 | +5 | 4 / 7 / 0 | 0.549 | -2.727 .. +7.636 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | +0.3333 | +1 | 3 / 3 / 0 | 1.000 | -4.5 .. +5 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | +4 | +0 | 0 / 2 / 9 | 0.500 | +0 .. +11.64 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | +0 | +0 | 5 / 3 / 3 | 0.727 | -1.636 .. +1.727 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | +1.667 | +1 | 2 / 3 / 1 | 1.000 | -0.3333 .. +3.833 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | +0.5455 | +0 | 0 / 1 / 10 | 1.000 | +0 .. +1.636 |  | +0.1583 (-0.2893 .. +0.6639) |
| row_2 | 11 | +0.2727 | +0 | 0 / 3 / 8 | 0.250 | +0 .. +0.5455 |  | +0.1833 (-0.2727 .. +0.6891) |
| row_5 | 11 | +2.364 | +0 | 0 / 3 / 8 | 0.250 | +0 .. +6.364 |  | -0.008333 (-0.3445 .. +0.3083) |
| row_6 | 11 | -1.636 | -4 | 6 / 4 / 1 | 0.754 | -5.091 .. +2.182 |  | +0.3583 (+0.04132 .. +0.7797) |
| side_3 | 11 | +0.7273 | +0 | 5 / 3 / 3 | 0.727 | -0.9091 .. +2.909 |  | +0.1417 (-0.3223 .. +0.678) |

Pooled over 131 object-variant pairs: mean +0.1908, 95% interval -0.2273 .. +0.6512 (whole variants resampled); better on 11, worse on 14, equal on 106 pairs. Objects better on the mean: row_6; worse: back_2, row_2, row_5, side_3. 

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_1 | 11 | -0.003918 | -0.0104 | 6 / 4 / 1 | 0.754 | -0.01735 .. +0.01014 |  | +0.00703 (-0.001516 .. +0.01453) |
| back_2 | 11 | +0.01875 | +0.0143 | 1 / 10 / 0 | 0.012 | +0.003372 .. +0.03286 | harm | +0.004952 (-0.003534 .. +0.01265) |
| back_3 | 11 | +0.02601 | +0.0446 | 3 / 8 / 0 | 0.227 | -0.003436 .. +0.05212 |  | +0.004287 (-0.002725 .. +0.01057) |
| row_1 | 11 | +0.0006727 | +0 | 5 / 5 / 1 | 1.000 | -0.0004091 .. +0.002509 |  | +0.006609 (-0.002611 .. +0.01486) |
| row_2 | 11 | +0.0041 | +0.0072 | 5 / 6 / 0 | 1.000 | -0.003727 .. +0.01204 |  | +0.006295 (-0.002343 .. +0.01402) |
| row_3 | 11 | +0.002573 | +0.0074 | 3 / 8 / 0 | 0.227 | -0.007164 .. +0.01102 |  | +0.006435 (-0.002613 .. +0.01441) |
| row_4 | 11 | +0.009064 | +0.0078 | 4 / 7 / 0 | 0.549 | -0.01239 .. +0.03239 |  | +0.00584 (-0.003489 .. +0.01453) |
| row_5 | 11 | -0.002218 | -0.0028 | 6 / 5 / 0 | 1.000 | -0.02035 .. +0.01494 |  | +0.006874 (-0.001997 .. +0.01466) |
| row_6 | 11 | +0.02096 | +0.0217 | 2 / 9 / 0 | 0.065 | -0.01693 .. +0.05435 |  | +0.004749 (-0.001466 .. +0.01017) |
| side_1 | 10 | -0.00247 | -0.001 | 6 / 4 / 0 | 0.754 | -0.0055 .. -0.00025 |  | +0.00682 (-0.002162 .. +0.01489) |
| side_2 | 11 | -0.0005091 | -0.0001 | 6 / 5 / 0 | 1.000 | -0.002709 .. +0.0015 |  | +0.006717 (-0.002313 .. +0.01478) |
| side_3 | 11 | -0.0004636 | +0.0044 | 5 / 6 / 0 | 1.000 | -0.01356 .. +0.01212 |  | +0.006713 (-0.00174 .. +0.0143) |

Pooled over 131 object-variant pairs: mean +0.006111, 95% interval -0.002282 .. +0.0136 (whole variants resampled); better on 52, worse on 77, equal on 2 pairs. Objects better on the mean: back_1, row_5, side_1, side_2, side_3; worse: back_2, back_3, row_1, row_2, row_3, row_4, row_6. 

### What still argues against it (R1 does not block on these)

- yaw_over_45deg: worse on the mean over variants for row_5 (+2.36; worse on 3, better on 0 variants), side_3 (+0.727; worse on 3, better on 5 variants), back_2 (+0.545; worse on 1, better on 0 variants), row_2 (+0.273; worse on 3, better on 0 variants)
- pos_mean: worse on the mean over variants for back_3 (+0.026; worse on 8, better on 3 variants), row_6 (+0.021; worse on 9, better on 2 variants), back_2 (+0.0187; worse on 10, better on 1 variants), row_4 (+0.00906; worse on 7, better on 4 variants), row_2 (+0.0041; worse on 6, better on 5 variants), row_3 (+0.00257; worse on 8, better on 3 variants), row_1 (+0.000673; worse on 5, better on 5 variants)

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.117 (+0.005 / +0.005) | 0.322 (-0.008 / -0.008) | 0.260 (+0.021 / +0.021) | 0.094 (+0.002 / +0.002) | 0.121 (+0.004 / +0.004) | 21 (-4 / -4) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 96.720 (+1.480 / +1.480) |
| loop | 0.111 (+0.014 / +0.014) | 0.308 (-0.008 / -0.008) | 0.249 (-0.002 / -0.002) | 0.080 (+0.009 / +0.009) | 0.116 (+0.002 / +0.002) | 21 (-4 / -4) | 171 (+2 / +2) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 224.0 (-11.420 / -11.420) |
| speed_1p5 | 0.134 (-0.006 / -0.006) | 0.365 (-0.068 / -0.068) | 0.287 (+0.006 / +0.006) | 0.110 (-0.010 / -0.010) | 0.125 (+0.001 / +0.001) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 63.740 (+9.120 / +9.120) |
| later_start_a | 0.122 (+0.011 / +0.011) | 0.329 (+0.041 / +0.041) | 0.314 (+0.034 / +0.034) | 0.125 (+0.010 / +0.010) | 0.209 (+0.026 / +0.026) | 5 (-2 / -2) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 64.210 (-3.110 / -3.110) |
| noise_s0 | 0.150 (+0.016 / +0.016) | 0.388 (+0.010 / +0.010) | 0.395 (-0.003 / -0.003) | 0.121 (+0.014 / +0.014) | 0.202 (+0.004 / +0.004) | 18 (+4 / +4) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 68.670 (+2.910 / +2.910) |
| noise_s1 | 0.153 (+0.023 / +0.023) | 0.350 (-0.011 / -0.011) | 0.313 (+0.017 / +0.017) | 0.122 (+0.019 / +0.019) | 0.144 (+0.006 / +0.006) | 11 (+6 / +6) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 70.860 (+0.240 / +0.240) |
| noise_s2 | 0.174 (+0.030 / +0.030) | 0.438 (+0.054 / +0.054) | 0.315 (-0.002 / -0.002) | 0.142 (+0.025 / +0.025) | 0.179 (-0.002 / -0.002) | 9 (-1 / -1) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 69.220 (-1.220 / -1.220) |
| noise_s3 | 0.149 (+0.001 / +0.001) | 0.378 (+0.012 / +0.012) | 0.434 (-0.014 / -0.014) | 0.131 (+0.002 / +0.002) | 0.354 (-0.005 / -0.005) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 69.350 (+3.510 / +3.510) |
| noise_s4 | 0.186 (+0.009 / +0.009) | 0.572 (+0.008 / +0.008) | 0.402 (-0.014 / -0.014) | 0.168 (+0.007 / +0.007) | 0.328 (-0.005 / -0.005) | 13 (-1 / -1) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 70.290 (+4.280 / +4.280) |
| noise_s5 | 0.163 (+0.027 / +0.027) | 0.350 (+0.023 / +0.023) | 0.299 (+0.008 / +0.008) | 0.147 (+0.023 / +0.023) | 0.136 (+0.004 / +0.004) | 16 (+2 / +2) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 66.310 (-1.540 / -1.540) |
| no_bottom_bias | 0.192 (-0.031 / -0.031) | 0.442 (-0.043 / -0.043) | 0.295 (-0.016 / -0.016) | 0.161 (-0.026 / -0.026) | 0.116 (-0.009 / -0.009) | 9 (= / =) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 85.080 (-25.380 / -25.380) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- identity: off_pos_mean 0.113 -> 0.117
- identity: off_yaw_mean 0.239 -> 0.260
- identity: af_pos_mean 0.092 -> 0.094
- identity: af_yaw45_share 0.117 -> 0.121
- loop: off_pos_mean 0.097 -> 0.111
- loop: af_pos_mean 0.071 -> 0.080
- loop: af_yaw45_share 0.114 -> 0.116
- loop: af_wrong_yaw_longest 169 -> 171
- speed_1p5: off_yaw_mean 0.281 -> 0.287
- speed_1p5: af_yaw45_share 0.124 -> 0.125
- later_start_a: off_pos_mean 0.111 -> 0.122
- later_start_a: off_pos_p95 0.288 -> 0.329
- later_start_a: off_yaw_mean 0.280 -> 0.314
- later_start_a: af_pos_mean 0.115 -> 0.125
- later_start_a: af_yaw45_share 0.183 -> 0.209
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: off_pos_mean 0.134 -> 0.150
- noise_s0: off_pos_p95 0.378 -> 0.388
- noise_s0: af_pos_mean 0.106 -> 0.121
- noise_s0: af_yaw45_share 0.198 -> 0.202
- noise_s0: af_yaw_flips 14 -> 18
- noise_s1: off_pos_mean 0.129 -> 0.153
- noise_s1: off_yaw_mean 0.296 -> 0.313
- noise_s1: af_pos_mean 0.103 -> 0.122
- noise_s1: af_yaw45_share 0.138 -> 0.144
- noise_s1: af_yaw_flips 5 -> 11
- noise_s2: off_pos_mean 0.144 -> 0.174
- noise_s2: off_pos_p95 0.384 -> 0.438
- noise_s2: af_pos_mean 0.116 -> 0.142
- noise_s3: off_pos_mean 0.148 -> 0.149
- noise_s3: off_pos_p95 0.366 -> 0.378
- noise_s3: af_pos_mean 0.129 -> 0.131
- noise_s4: off_pos_mean 0.177 -> 0.186
- noise_s4: off_pos_p95 0.564 -> 0.572
- noise_s4: af_pos_mean 0.161 -> 0.168
- noise_s5: off_pos_mean 0.136 -> 0.163
- noise_s5: off_pos_p95 0.327 -> 0.350
- noise_s5: off_yaw_mean 0.291 -> 0.299
- noise_s5: af_pos_mean 0.124 -> 0.147
- noise_s5: af_yaw45_share 0.132 -> 0.136
- noise_s5: af_yaw_flips 14 -> 16

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 6 | 0.060 -> 0.053 |
| identity | row_6 | 16 -> 20 | 12 -> 6 | 0.173 -> 0.173 |
| loop | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.086 |
| loop | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.158 |
| loop | row_2 | 32 -> 33 | 4 -> 6 | 0.049 -> 0.034 |
| loop | row_5 | 249 -> 251 | 3 -> 3 | 0.175 -> 0.137 |
| loop | row_6 | 16 -> 20 | 12 -> 6 | 0.114 -> 0.182 |
| speed_1p5 | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.023 |
| speed_1p5 | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.109 |
| speed_1p5 | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.184 |
| speed_1p5 | row_5 | 99 -> 99 | 1 -> 1 | 0.262 -> 0.229 |
| speed_1p5 | row_6 | 1 -> 3 | 2 -> 2 | 0.314 -> 0.215 |
| speed_1p5 | side_3 | 6 -> 5 | 2 -> 2 | 0.114 -> 0.074 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.220 |
| noise_s0 | back_2 | 64 -> 70 | 1 -> 1 | 0.055 -> 0.064 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.204 |
| noise_s0 | row_6 | 43 -> 39 | 2 -> 4 | 0.098 -> 0.156 |
| noise_s0 | side_3 | 14 -> 17 | 5 -> 7 | 0.064 -> 0.079 |
| noise_s1 | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.025 |
| noise_s1 | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.111 |
| noise_s1 | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.169 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.151 |
| noise_s1 | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.181 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.337 -> 0.277 |
| noise_s1 | row_6 | 0 -> 11 | 0 -> 6 | 0.117 -> 0.170 |
| noise_s2 | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.100 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.286 |
| noise_s2 | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.351 |
| noise_s2 | row_6 | 8 -> 3 | 4 -> 4 | 0.205 -> 0.313 |
| noise_s2 | side_3 | 77 -> 79 | 2 -> 1 | 0.081 -> 0.064 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s3 | row_6 | 61 -> 54 | 4 -> 4 | 0.198 -> 0.217 |
| noise_s4 | back_3 | 0 -> 0 | 0 -> 0 | 0.177 -> 0.223 |
| noise_s4 | row_2 | 6 -> 7 | 1 -> 2 | 0.046 -> 0.046 |
| noise_s4 | row_6 | 9 -> 2 | 6 -> 2 | 0.363 -> 0.373 |
| noise_s4 | side_3 | 56 -> 55 | 4 -> 6 | 0.064 -> 0.073 |
| noise_s5 | back_2 | 1 -> 1 | 2 -> 2 | 0.080 -> 0.112 |
| noise_s5 | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.178 |
| noise_s5 | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.129 |
| noise_s5 | row_5 | 150 -> 150 | 0 -> 0 | 0.272 -> 0.309 |
| noise_s5 | row_6 | 5 -> 1 | 4 -> 2 | 0.136 -> 0.210 |
| noise_s5 | side_3 | 16 -> 26 | 4 -> 8 | 0.119 -> 0.151 |
| no_bottom_bias | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.263 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.300 |
| no_bottom_bias | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.311 |
| no_bottom_bias | row_6 | 44 -> 32 | 6 -> 6 | 0.383 -> 0.300 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_2 | 32 -> 33 | 4 -> 6 | 0.060 -> 0.053 |
| identity | row_6 | 16 -> 20 | 12 -> 6 | 0.173 -> 0.173 |
| loop | back_2 | 0 -> 0 | 0 -> 0 | 0.051 -> 0.086 |
| loop | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.158 |
| loop | row_2 | 32 -> 33 | 4 -> 6 | 0.049 -> 0.034 |
| loop | row_5 | 249 -> 251 | 3 -> 3 | 0.175 -> 0.137 |
| loop | row_6 | 16 -> 20 | 12 -> 6 | 0.114 -> 0.182 |
| speed_1p5 | back_1 | 0 -> 0 | 0 -> 0 | 0.061 -> 0.023 |
| speed_1p5 | back_2 | 0 -> 0 | 0 -> 0 | 0.058 -> 0.109 |
| speed_1p5 | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.184 |
| speed_1p5 | row_5 | 99 -> 99 | 1 -> 1 | 0.262 -> 0.229 |
| speed_1p5 | row_6 | 1 -> 3 | 2 -> 2 | 0.314 -> 0.215 |
| speed_1p5 | side_3 | 6 -> 5 | 2 -> 2 | 0.114 -> 0.074 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.220 |
| noise_s0 | back_2 | 64 -> 70 | 1 -> 1 | 0.055 -> 0.064 |
| noise_s0 | back_3 | 0 -> 0 | 0 -> 0 | 0.160 -> 0.204 |
| noise_s0 | row_6 | 43 -> 39 | 2 -> 4 | 0.098 -> 0.156 |
| noise_s0 | side_3 | 14 -> 17 | 5 -> 7 | 0.064 -> 0.079 |
| noise_s1 | back_1 | 0 -> 0 | 0 -> 0 | 0.060 -> 0.025 |
| noise_s1 | back_2 | 0 -> 0 | 0 -> 0 | 0.054 -> 0.111 |
| noise_s1 | back_3 | 0 -> 0 | 0 -> 0 | 0.095 -> 0.169 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.151 |
| noise_s1 | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.181 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.337 -> 0.277 |
| noise_s1 | row_6 | 0 -> 11 | 0 -> 6 | 0.117 -> 0.170 |
| noise_s2 | back_1 | 0 -> 0 | 0 -> 0 | 0.062 -> 0.100 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.286 |
| noise_s2 | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.351 |
| noise_s2 | row_6 | 8 -> 3 | 4 -> 4 | 0.205 -> 0.313 |
| noise_s2 | side_3 | 77 -> 79 | 2 -> 1 | 0.081 -> 0.064 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.171 |
| noise_s3 | row_6 | 61 -> 54 | 4 -> 4 | 0.198 -> 0.217 |
| noise_s4 | back_3 | 0 -> 0 | 0 -> 0 | 0.177 -> 0.223 |
| noise_s4 | row_2 | 6 -> 7 | 1 -> 2 | 0.046 -> 0.046 |
| noise_s4 | row_6 | 9 -> 2 | 6 -> 2 | 0.363 -> 0.373 |
| noise_s4 | side_3 | 56 -> 55 | 4 -> 6 | 0.064 -> 0.073 |
| noise_s5 | back_2 | 1 -> 1 | 2 -> 2 | 0.080 -> 0.112 |
| noise_s5 | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.178 |
| noise_s5 | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.129 |
| noise_s5 | row_5 | 150 -> 150 | 0 -> 0 | 0.272 -> 0.309 |
| noise_s5 | row_6 | 5 -> 1 | 4 -> 2 | 0.136 -> 0.210 |
| noise_s5 | side_3 | 16 -> 26 | 4 -> 8 | 0.119 -> 0.151 |
| no_bottom_bias | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.263 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.300 |
| no_bottom_bias | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.311 |
| no_bottom_bias | row_6 | 44 -> 32 | 6 -> 6 | 0.383 -> 0.300 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_2 5.1-5.1 s (1), row_6 5.4-6.7 s (14), row_6 7.2-7.5 s (4), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), row_5 13.0-15.0 s (21), side_3 13.1-13.2 s (2). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_2 5.1-5.1 s (1), row_6 5.4-6.7 s (14), row_6 7.2-7.5 s (4), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), row_5 13.0-30.0 s (171), side_3 13.1-13.2 s (2). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.0-4.2 s (3), side_3 4.8-5.2 s (5). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), side_3 8.6-8.8 s (3). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-4.1 s (1), row_6 4.5-8.2 s (38), side_3 5.2-6.4 s (13), side_3 7.9-7.9 s (1), back_2 8.1-15.0 s (70), side_3 13.3-13.3 s (1). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), row_6 5.3-5.4 s (2), row_6 5.6-6.3 s (8), side_3 6.7-8.0 s (14), row_6 6.8-6.8 s (1), side_3 12.7-14.0 s (14). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-15.0 s (79), row_6 8.2-8.3 s (2). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.5-8.2 s (38), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.2-5.8 s (7), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.3 s (15), side_3 14.5-14.8 s (4). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.4-5.4 s (1), side_3 7.6-7.9 s (4), side_3 11.8-11.8 s (1), side_3 12.6-14.5 s (20), side_3 14.7-14.7 s (1). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 4.9-5.1 s (3), row_6 5.3-8.0 s (28), row_6 8.2-8.2 s (1). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [21.37, 58.24, 41.9], end [20.09, 39.96, 38.89].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 96.720 | 95.510 | 598.7 | 1044.1 | 1528.4 | 95.240 |
| loop | 224.0 | 228.3 | 730.4 | 1285.8 | 1810.4 | 235.4 |
| speed_1p5 | 63.740 | 63.420 | 565.5 | 1052.6 | 1356.1 | 54.620 |
| later_start_a | 64.210 | 62.850 | 538.5 | 1033.7 | 1768.1 | 67.320 |
| noise_s0 | 68.670 | 69.970 | 467.6 | 814.2 | 1056.9 | 65.760 |
| noise_s1 | 70.860 | 70.610 | 465.8 | 846.6 | 1351.8 | 70.620 |
| noise_s2 | 69.220 | 68.700 | 407.6 | 835.7 | 1352.8 | 70.440 |
| noise_s3 | 69.350 | 70.040 | 427.3 | 912.3 | 1204.5 | 65.840 |
| noise_s4 | 70.290 | 69.690 | 465.9 | 803.3 | 1029.2 | 66.010 |
| noise_s5 | 66.310 | 66.320 | 402.5 | 804.1 | 1241.7 | 67.850 |
| no_bottom_bias | 85.080 | 84.220 | 528.5 | 962.9 | 1569.2 | 110.5 |

