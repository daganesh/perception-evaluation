# it060_obs_predicted_occlusion vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05, post hoc): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06, post hoc): accepted as a flag; not a candidate for promotion to default.**

- Hypothesis: A hidden edge that is only made one-sided leaves the fit free to turn or narrow the footprint behind the occluder (row_5 behind a drum). Predicting the occluder silhouette from the world model itself and comparing the box edge with the predicted VISIBLE box keeps that edge informative. Offline (identity, docs/image-feasibility.md): on every fifth image the cheaper candidate was right on 20/30 bad-set object-images against 5/30 for the current cost and wrong on 13/187 good ones against 14/187; row_5 position 0.214 -> 0.137 m. It did not meet the pre-declared selector thresholds.
- Expected effect: row_5 wrong-yaw images and position error down; row_2, side_1, side_2 unchanged (no predicted occluder moves their edges offline); run time up (offline, unoptimised Python: seconds per fit with many occluded boxes).
- Code: 248dbde0bb1b; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "predicted_occlusion", `algorithms.observation_model.params.moved_edge_px` "<absent>" -> 2.0, `algorithms.observation_model.params.person_diameter_m` "<absent>" -> 0.5, `algorithms.observation_model.params.person_height_m` "<absent>" -> 1.75

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| OA1 | False | Wrong-yaw share (all images, over 45 deg) falls by at least 0.03 on the mean over the 11 dev variants. | mean over 11: 0.164 vs parent 0.182 |
| OA2 | False | Static position mean (all images) falls by at least 5 mm on the mean over the 11 dev variants. | mean over 11: 0.115 vs parent 0.120 |
| OA3 | True | In-view position mean (official) not worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.137 vs parent 0.141 |
| OA4 | False | Wrong-yaw share not worse by more than 0.01 on any of the six noise seeds. | noise_s0 0.087 (ref 0.198); noise_s1 0.186 (ref 0.138); noise_s2 0.175 (ref 0.182); noise_s3 0.355 (ref 0.359); noise_s4 0.299 (ref 0.333); noise_s5 0.196 (ref 0.132) |
| OA5 | False | No object gains more than 10 wrong-yaw images or 5 cm of mean position error on any of the 11 variants. | later_start_a/row_6 yaw +39 pos +0.010; noise_s1/row_3 yaw +0 pos +0.062; noise_s1/side_3 yaw +64 pos +0.002; noise_s3/side_3 yaw +21 pos -0.020; noise_s4/back_2 yaw +19 pos +0.011; noise_s5/row_6 yaw +74 pos +0.030; noise_s5/side_3 yaw +49 pos +0.022; no_bottom_bias/side_3 yaw +37 pos +0.008 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| OR1 | False | Wrong-yaw share worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.164 vs parent 0.182 |
| OR2 | False | In-view position mean worse by more than 1 cm on the mean over the 11 dev variants. | mean over 11: 0.137 vs parent 0.141 |
| OR3 | True | Median step time up by more than 500 ms on the mean over the 11 dev variants (shared machine; confirm by a repeat before rejecting on this alone). | mean over 11: 1208.0 vs parent 516.6 |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | loop | af_static_fp | 12 | 13 |  |
| parent | later_start_a | off_dup | 0 | 1 |  |
| parent | later_start_a | af_static_fp | 0 | 1 |  |
| parent | later_start_a | af_static_dup | 1 | 2 |  |
| parent | noise_s5 | off_dup | 0 | 1 |  |
| parent | noise_s5 | af_static_fp | 0 | 1 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | loop | af_static_fp | 12 | 13 |  |
| baseline | later_start_a | off_dup | 0 | 1 |  |
| baseline | later_start_a | af_static_fp | 0 | 1 |  |
| baseline | later_start_a | af_static_dup | 1 | 2 |  |
| baseline | noise_s5 | off_dup | 0 | 1 |  |
| baseline | noise_s5 | af_static_fp | 0 | 1 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: accepted as a flag.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

**Post hoc.** R2 was written on 2026-12-06, after this run and with its results known.

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.003936 | 9 / 2 / 0 | 0.065 | -0.007445 .. -0.001218 | no |
| af_pos_mean (lower) | -0.004918 | 10 / 1 / 0 | 0.012 | -0.008282 .. -0.002273 | gain |
| af_yaw45_share (lower) | -0.01856 | 7 / 3 / 1 | 0.344 | -0.04866 .. +0.01073 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: af_pos_mean.

Significant harms: none.

| promotion checklist | met |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | **no** |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | **no** |

Gain rests on one object: yaw_over_45deg: row_5; pos_mean: row_5.

Objects worse on their mean beyond the limits: side_3 yaw_over_45deg +10.6 (limit 10).

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets revised acceptance criteria, no guardrail breach.** Pre-registered verdict: meets rejection criteria.

**Post hoc.** R1 was written on 2026-12-05, after this run and with its results known. This is a re-judgement under changed rules, not a pre-registered pass.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| OA1 | False | False | gain | mean -0.01856, median -0.0067; better on 7, worse on 3, equal on 1 of 11 (sign test p = 0.344); 95% interval of the mean -0.04866 .. +0.01073; pre-registered effect size -0.03 on the mean not reached |
| OA2 | False | True | gain | mean -0.004918, median -0.0036; better on 10, worse on 1, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean -0.008282 .. -0.002273; pre-registered effect size -0.005 on the mean not reached |
| OA3 | True | True | unchanged | as pre-registered |
| OA4 | False | True | each-in-spread | worst noise_s5 +0.064; seed range of parent 0.2275; limit on one variant 0.2275; mean worsening -0.007417 (limit 0.01) |
| OA5 | False | True | objects | no object systematically worse beyond the limits (8 object-variant pairs beyond the limit on one variant, not blocking) |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| OR1 | False | False | unchanged | as pre-registered |
| OR2 | False | False | unchanged | as pre-registered |
| OR3 | True | n/a | real-time only | not applicable: not a real-time run |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_spurious | 1 (1, 1) | later_start_a +1 | +2 | 0 / 2 / 9 | 0.500 | no |
| parent | af_static_spurious | 5 (5, 1) | later_start_a +2 | +1 | 2 / 2 / 7 | 1.000 | no |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s4 -0.0014 | -0.0721 | 11 / 0 / 0 | 0.001 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.003936 | -0.0019 | 9 / 2 / 0 | 0.065 | -0.007445 .. -0.001218 |  | 0.048 |
| off_pos_mean, noise seeds only | 6 | -0.00355 | -0.0011 | 4 / 2 / 0 | 0.688 | -0.009667 .. +0.0004667 |  | |
| off_pos_p95 (lower), all variants | 11 | -0.0256 | -0.0123 | 11 / 0 / 0 | 0.001 | -0.0436 .. -0.0114 | gain | 0.237 |
| off_pos_p95, noise seeds only | 6 | -0.02492 | -0.00785 | 6 / 0 / 0 | 0.031 | -0.0543 .. -0.004417 | gain | |
| af_pos_mean (lower), all variants | 11 | -0.004918 | -0.0036 | 10 / 1 / 0 | 0.012 | -0.008282 .. -0.002273 | gain | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.004067 | -0.00195 | 5 / 1 / 0 | 0.219 | -0.01018 .. -0.0003333 |  | |
| af_pos_p95 (lower), all variants | 11 | -0.03129 | -0.0291 | 7 / 3 / 1 | 0.344 | -0.05316 .. -0.01208 |  | 0.129 |
| af_pos_p95, noise seeds only | 6 | -0.0276 | -0.01455 | 3 / 2 / 1 | 1.000 | -0.06502 .. -0.0028 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.01866 | -0.0174 | 7 / 4 / 0 | 0.549 | -0.06344 .. +0.02324 |  | 0.156 |
| off_yaw_mean, noise seeds only | 6 | -0.01303 | -0.01165 | 4 / 2 / 0 | 0.688 | -0.0776 .. +0.04353 |  | |
| af_yaw45_share (lower), all variants | 11 | -0.01856 | -0.0067 | 7 / 3 / 1 | 0.344 | -0.04866 .. +0.01073 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | -0.007417 | -0.0056 | 4 / 2 / 0 | 0.688 | -0.05502 .. +0.0353 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | -32.27 | -9 | 7 / 3 / 1 | 0.344 | -75.55 .. +10.09 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | -10 | -7.5 | 4 / 2 / 0 | 0.688 | -74.17 .. +47.5 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | -28 | -1 | 6 / 0 / 5 | 0.031 | -47.64 .. -9.909 | gain | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | -18 | +0 | 2 / 0 / 4 | 0.500 | -39.67 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | -1.727 | +0 | 5 / 3 / 3 | 0.727 | -3.818 .. -0.08864 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | -1.667 | +0 | 2 / 2 / 2 | 1.000 | -5.167 .. +0.6667 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | +1.455 | +0 | 1 / 2 / 8 | 1.000 | -1.641 .. +5.727 |  | -3.092 (-7.107 .. +0.8824) |
| row_5 | 11 | -48.73 | -19 | 6 / 0 / 5 | 0.031 | -83.27 .. -17.36 | gain | +1.508 (-0.6118 .. +3.992) |
| row_6 | 11 | +4.364 | -2 | 7 / 2 / 2 | 0.180 | -8.636 .. +21.73 |  | -3.358 (-6.678 .. -0.1864) |
| side_3 | 11 | +10.64 | +5 | 3 / 7 / 1 | 0.344 | -7.545 .. +27.82 |  | -3.933 (-7.6 .. -0.4832) |

Pooled over 131 object-variant pairs: mean -2.71, 95% interval -6.311 .. +0.8529 (whole variants resampled); better on 17, worse on 11, equal on 103 pairs. Objects better on the mean: row_5; worse: back_2, row_6, side_3. **The pooled gain rests on row_5.**

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | +0.003909 | +0 | 5 / 5 / 1 | 1.000 | +0.0008907 .. +0.007255 | harm | -0.005254 (-0.008711 .. -0.002462) |
| back_3 | 11 | -0.006555 | -0.0057 | 9 / 2 / 0 | 0.065 | -0.01766 .. +0.005073 |  | -0.004295 (-0.007693 .. -0.001432) |
| row_3 | 11 | +0.005945 | +0.0051 | 4 / 7 / 0 | 0.549 | -0.00851 .. +0.02154 |  | -0.005441 (-0.008521 .. -0.002764) |
| row_4 | 11 | -0.007973 | -0.0093 | 8 / 3 / 0 | 0.227 | -0.01287 .. -0.002936 |  | -0.004165 (-0.007622 .. -0.001445) |
| row_5 | 11 | -0.03691 | -0.0345 | 7 / 4 / 0 | 0.549 | -0.07175 .. -0.006081 |  | -0.001513 (-0.003356 .. +0.0005545) |
| row_6 | 11 | -0.006218 | +0.0006 | 5 / 6 / 0 | 1.000 | -0.02378 .. +0.009064 |  | -0.004326 (-0.007971 .. -0.001234) |
| side_3 | 11 | -0.005609 | -0.0079 | 6 / 5 / 0 | 1.000 | -0.0153 .. +0.004009 |  | -0.004382 (-0.007568 .. -0.001697) |

Pooled over 131 object-variant pairs: mean -0.004485, 95% interval -0.007565 .. -0.002044 (whole variants resampled); better on 44, worse on 32, equal on 55 pairs. Objects better on the mean: back_3, row_4, row_5, row_6, side_3; worse: back_2, row_3. **The pooled gain rests on row_5.**

### What still argues against it (R1 does not block on these)

- OA1: no consistent gain (mean -0.01856, median -0.0067; better on 7, worse on 3, equal on 1 of 11 (sign test p = 0.344); 95% interval of the mean -0.04866 .. +0.01073; pre-registered effect size -0.03 on the mean not reached)
- yaw_over_45deg: the pooled gain over object-variant pairs (-2.71) rests on row_5; without it +1.508 (95% interval -0.6118 .. +3.992). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- yaw_over_45deg: worse on the mean over variants for side_3 (+10.6; worse on 7, better on 3 variants), row_6 (+4.36; worse on 2, better on 7 variants), back_2 (+1.45; worse on 2, better on 1 variants)
- pos_mean: the pooled gain over object-variant pairs (-0.004485) rests on row_5; without it -0.001513 (95% interval -0.003356 .. +0.0005545). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- pos_mean: worse on the mean over variants for row_3 (+0.00595; worse on 7, better on 4 variants), back_2 (+0.00391; worse on 5, better on 5 variants)
- guardrail off_spurious vs parent: worse in sum by 2 (worst later_start_a 1), within tolerance 1
- guardrail af_static_spurious vs parent: worse in sum by 1 (worst later_start_a 2), within tolerance 5
- not evaluated (run time, not a real-time run): OR3

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.109 (-0.004 / -0.004) | 0.309 (-0.021 / -0.021) | 0.201 (-0.038 / -0.038) | 0.087 (-0.006 / -0.006) | 0.052 (-0.064 / -0.064) | 20 (-5 / -5) | 28 (-52 / -52) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 6 (= / =) | 0 (= / =) | 259.4 (+164.190 / +164.190) |
| loop | 0.086 (-0.011 / -0.011) | 0.304 (-0.012 / -0.012) | 0.225 (-0.027 / -0.027) | 0.060 (-0.010 / -0.010) | 0.066 (-0.048 / -0.048) | 21 (-4 / -4) | 106 (-63 / -63) | 17 (= / =) | 6 (= / =) | 13 (+1 / +1) | 6 (= / =) | 0 (= / =) | 697.4 (+461.930 / +461.930) |
| speed_1p5 | 0.136 (-0.004 / -0.004) | 0.370 (-0.064 / -0.064) | 0.286 (+0.006 / +0.006) | 0.117 (-0.004 / -0.004) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 154.8 (+100.150 / +100.150) |
| later_start_a | 0.109 (-0.002 / -0.002) | 0.276 (-0.012 / -0.012) | 0.357 (+0.076 / +0.076) | 0.110 (-0.005 / -0.005) | 0.209 (+0.026 / +0.026) | 8 (+1 / +1) | 62 (-1 / -1) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 8 (= / =) | 0 (= / =) | 161.3 (+94.020 / +94.020) |
| noise_s0 | 0.116 (-0.018 / -0.018) | 0.282 (-0.095 / -0.095) | 0.241 (-0.157 / -0.157) | 0.088 (-0.019 / -0.019) | 0.087 (-0.110 / -0.110) | 15 (+1 / +1) | 70 (-65 / -65) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 158.7 (+92.960 / +92.960) |
| noise_s1 | 0.131 (+0.002 / +0.002) | 0.328 (-0.033 / -0.033) | 0.341 (+0.045 / +0.045) | 0.104 (+0.001 / +0.001) | 0.186 (+0.048 / +0.048) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 190.8 (+120.230 / +120.230) |
| noise_s2 | 0.144 (+0.000 / +0.000) | 0.371 (-0.012 / -0.012) | 0.311 (-0.006 / -0.006) | 0.116 (-0.001 / -0.001) | 0.175 (-0.007 / -0.007) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 168.5 (+98.070 / +98.070) |
| noise_s3 | 0.144 (-0.004 / -0.004) | 0.363 (-0.003 / -0.003) | 0.430 (-0.017 / -0.017) | 0.127 (-0.003 / -0.003) | 0.355 (-0.005 / -0.005) | 8 (-2 / -2) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 186.6 (+120.760 / +120.760) |
| noise_s4 | 0.176 (-0.001 / -0.001) | 0.562 (-0.002 / -0.002) | 0.381 (-0.035 / -0.035) | 0.159 (-0.002 / -0.002) | 0.299 (-0.034 / -0.034) | 4 (-10 / -10) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 179.4 (+113.360 / +113.360) |
| noise_s5 | 0.134 (-0.001 / -0.001) | 0.324 (-0.003 / -0.003) | 0.382 (+0.091 / +0.091) | 0.122 (-0.002 / -0.002) | 0.196 (+0.064 / +0.064) | 15 (+1 / +1) | 107 (-43 / -43) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 12 (= / =) | 0 (= / =) | 150.0 (+82.120 / +82.120) |
| no_bottom_bias | 0.221 (-0.002 / -0.002) | 0.461 (-0.024 / -0.024) | 0.168 (-0.144 / -0.144) | 0.181 (-0.006 / -0.006) | 0.052 (-0.073 / -0.073) | 8 (-1 / -1) | 37 (-84 / -84) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 229.2 (+118.770 / +118.770) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- speed_1p5: off_yaw_mean 0.281 -> 0.286
- later_start_a: off_yaw_mean 0.280 -> 0.357
- later_start_a: af_yaw45_share 0.183 -> 0.209
- later_start_a: af_yaw_flips 7 -> 8
- noise_s0: af_yaw_flips 14 -> 15
- noise_s1: off_pos_mean 0.129 -> 0.131
- noise_s1: off_yaw_mean 0.296 -> 0.341
- noise_s1: af_pos_mean 0.103 -> 0.104
- noise_s1: af_yaw45_share 0.138 -> 0.186
- noise_s2: off_pos_mean 0.144 -> 0.144
- noise_s5: off_yaw_mean 0.291 -> 0.382
- noise_s5: af_yaw45_share 0.132 -> 0.196
- noise_s5: af_yaw_flips 14 -> 15

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 9 | 3 -> 6 | 0.210 -> 0.108 |
| identity | row_6 | 16 -> 14 | 12 -> 4 | 0.173 -> 0.195 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_5 | 249 -> 115 | 3 -> 7 | 0.175 -> 0.099 |
| loop | row_6 | 16 -> 14 | 12 -> 4 | 0.114 -> 0.104 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.041 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.314 -> 0.274 |
| later_start_a | row_5 | 83 -> 64 | 2 -> 3 | 0.198 -> 0.194 |
| later_start_a | row_6 | 0 -> 39 | 0 -> 3 | 0.100 -> 0.110 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | back_2 | 64 -> 70 | 1 -> 1 | 0.055 -> 0.062 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.168 |
| noise_s0 | row_6 | 43 -> 31 | 2 -> 4 | 0.098 -> 0.099 |
| noise_s0 | side_3 | 14 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.243 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.337 -> 0.303 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.062 -> 0.064 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.202 |
| noise_s2 | side_3 | 77 -> 75 | 2 -> 4 | 0.081 -> 0.059 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.187 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.213 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.090 -> 0.070 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.142 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.293 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.363 -> 0.363 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.056 |
| noise_s5 | row_5 | 150 -> 113 | 0 -> 3 | 0.272 -> 0.211 |
| noise_s5 | row_6 | 5 -> 79 | 4 -> 1 | 0.136 -> 0.167 |
| noise_s5 | side_3 | 16 -> 65 | 4 -> 5 | 0.119 -> 0.142 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.406 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.130 |
| no_bottom_bias | row_6 | 44 -> 29 | 6 -> 4 | 0.383 -> 0.308 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_5 | 99 -> 9 | 3 -> 6 | 0.210 -> 0.108 |
| identity | row_6 | 16 -> 14 | 12 -> 4 | 0.173 -> 0.195 |
| identity | side_3 | 10 -> 15 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_5 | 249 -> 115 | 3 -> 7 | 0.175 -> 0.099 |
| loop | row_6 | 16 -> 14 | 12 -> 4 | 0.114 -> 0.104 |
| loop | side_3 | 10 -> 15 | 4 -> 4 | 0.050 -> 0.041 |
| speed_1p5 | row_6 | 1 -> 1 | 2 -> 2 | 0.314 -> 0.274 |
| later_start_a | row_5 | 83 -> 64 | 2 -> 3 | 0.198 -> 0.194 |
| later_start_a | row_6 | 0 -> 39 | 0 -> 3 | 0.100 -> 0.110 |
| later_start_a | side_3 | 71 -> 73 | 5 -> 2 | 0.069 -> 0.039 |
| noise_s0 | back_2 | 64 -> 70 | 1 -> 1 | 0.055 -> 0.062 |
| noise_s0 | row_5 | 135 -> 0 | 1 -> 0 | 0.324 -> 0.168 |
| noise_s0 | row_6 | 43 -> 31 | 2 -> 4 | 0.098 -> 0.099 |
| noise_s0 | side_3 | 14 -> 6 | 5 -> 5 | 0.064 -> 0.039 |
| noise_s1 | row_3 | 0 -> 0 | 0 -> 0 | 0.182 -> 0.243 |
| noise_s1 | row_5 | 150 -> 150 | 0 -> 0 | 0.337 -> 0.303 |
| noise_s1 | side_3 | 31 -> 95 | 4 -> 4 | 0.062 -> 0.064 |
| noise_s2 | row_6 | 8 -> 1 | 4 -> 2 | 0.205 -> 0.202 |
| noise_s2 | side_3 | 77 -> 75 | 2 -> 4 | 0.081 -> 0.059 |
| noise_s3 | back_2 | 83 -> 74 | 1 -> 2 | 0.046 -> 0.044 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.169 |
| noise_s3 | row_3 | 0 -> 0 | 0 -> 0 | 0.153 -> 0.187 |
| noise_s3 | row_6 | 61 -> 43 | 4 -> 4 | 0.198 -> 0.213 |
| noise_s3 | side_3 | 51 -> 72 | 4 -> 1 | 0.090 -> 0.070 |
| noise_s4 | back_2 | 84 -> 103 | 2 -> 2 | 0.083 -> 0.094 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.142 |
| noise_s4 | row_5 | 150 -> 150 | 0 -> 0 | 0.293 -> 0.327 |
| noise_s4 | row_6 | 9 -> 0 | 6 -> 0 | 0.363 -> 0.363 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.056 |
| noise_s5 | row_5 | 150 -> 113 | 0 -> 3 | 0.272 -> 0.211 |
| noise_s5 | row_6 | 5 -> 79 | 4 -> 1 | 0.136 -> 0.167 |
| noise_s5 | side_3 | 16 -> 65 | 4 -> 5 | 0.119 -> 0.142 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.406 |
| no_bottom_bias | row_5 | 121 -> 0 | 1 -> 0 | 0.171 -> 0.130 |
| no_bottom_bias | row_6 | 44 -> 29 | 6 -> 4 | 0.383 -> 0.308 |
| no_bottom_bias | side_3 | 0 -> 37 | 0 -> 2 | 0.142 -> 0.150 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_6 7.4-7.6 s (3), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_6 5.6-6.6 s (11), row_6 7.4-7.6 s (3), row_5 10.6-10.7 s (2), side_3 11.8-12.7 s (10), row_5 13.0-13.3 s (4), side_3 13.5-13.9 s (5), row_5 14.1-14.3 s (3), row_5 19.5-30.0 s (106). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.2 s (62), side_3 0.1-2.0 s (20), side_3 2.2-7.4 s (53), row_6 2.3-4.2 s (20), row_5 6.9-7.0 s (2), row_6 8.7-10.5 s (19). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_6 3.5-4.4 s (10), row_6 5.6-7.6 s (21), side_3 7.9-7.9 s (1), back_2 8.1-15.0 s (70), side_3 13.1-13.3 s (3). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 2.2-4.9 s (28), side_3 6.8-13.4 s (67). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), side_3 2.2-2.7 s (6), row_6 6.2-6.2 s (1), side_3 8.0-14.8 s (69). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 5.3-8.0 s (28), back_2 6.8-14.1 s (74), side_3 7.9-15.0 s (72), row_6 9.1-10.5 s (15). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-13.2 s (103), row_2 5.0-5.5 s (6). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-10.7 s (107), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), side_3 0.8-4.0 s (33), row_2 4.8-5.0 s (3), row_6 7.2-15.0 s (79), side_3 7.6-7.6 s (1), side_3 12.0-15.0 s (31), row_5 14.4-14.9 s (6). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_6 3.4-3.9 s (6), side_3 8.1-11.7 s (37), row_6 9.0-11.2 s (23). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [4.68, 8.64, 8.58], end [9.34, 19.75, 18.32].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 259.4 | 260.6 | 1512.4 | 3771.2 | 4834.4 | 95.240 |
| loop | 697.4 | 720.4 | 2098.6 | 5381.8 | 7585.7 | 235.4 |
| speed_1p5 | 154.8 | 156.0 | 1248.5 | 3332.0 | 4187.8 | 54.620 |
| later_start_a | 161.3 | 160.9 | 1366.1 | 2867.1 | 4175.7 | 67.320 |
| noise_s0 | 158.7 | 158.6 | 936.2 | 2238.6 | 3246.7 | 65.760 |
| noise_s1 | 190.8 | 193.6 | 1017.7 | 2964.7 | 4470.9 | 70.620 |
| noise_s2 | 168.5 | 167.7 | 1016.8 | 2571.8 | 3084.8 | 70.440 |
| noise_s3 | 186.6 | 185.2 | 959.9 | 2836.0 | 4417.7 | 65.840 |
| noise_s4 | 179.4 | 178.7 | 996.8 | 2830.7 | 4544.9 | 66.010 |
| noise_s5 | 150.0 | 149.5 | 822.7 | 2109.2 | 3258.7 | 67.850 |
| no_bottom_bias | 229.2 | 222.2 | 1312.0 | 2663.4 | 3686.0 | 110.5 |

