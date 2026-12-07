# it030_report_person_three_boxes vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets rejection criteria.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05, post hoc): meets rejection criteria.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06, post hoc): accepted as a flag; not a candidate for promotion to default.**

- Hypothesis: The second person is two false person boxes 0.2 s apart (traced, docs/variants.md section 8); reporting a new person only after three boxes within `window_s` removes it at the cost of reporting a real new person about one image later.
- Expected effect: Extra-person images from 53 (sum over variants) to near 0; person missing images +1 on variants that start with the person in view.
- Code: b3451582e6b9; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `algorithms.reporting.name` "baseline" -> "person_min_boxes", `algorithms.reporting.params.min_boxes` "<absent>" -> 3, `algorithms.reporting.params.window_s` "<absent>" -> 0.5

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| DA1 | True | Images with an extra person: at most 7 over the 11 dev variants together (5 over 8, scaled by 11/8 and rounded up). | sum over 11: 0 |
| DA2 | False | A real person is reported at most 2 images later than by the baseline on every variant. | identity 2 (ref 0); loop 2 (ref 0); speed_1p5 2 (ref 0); later_start_a 2 (ref 0); noise_s0 3 (ref 0); noise_s1 3 (ref 1); noise_s2 2 (ref 0); noise_s3 2 (ref 0); noise_s4 4 (ref 2); noise_s5 2 (ref 1); no_bottom_bias 2 (ref 0) |
| DA3 | True | Static accuracy untouched: official position mean within 2 mm on the mean over variants. | mean over 11: 0.141 vs parent 0.141 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| DR1 | True | A real person missing in 3 or more more images on any variant. | identity 2 (ref 0); loop 2 (ref 0); speed_1p5 2 (ref 0); later_start_a 2 (ref 0); noise_s0 3 (ref 0); noise_s1 3 (ref 1); noise_s2 2 (ref 0); noise_s3 2 (ref 0); noise_s4 4 (ref 2); noise_s5 2 (ref 1); no_bottom_bias 2 (ref 0) |
| DR2 | False | The person out of view kept at fewer instants on any variant. | identity 7 (ref 7); loop 14 (ref 14); speed_1p5 7 (ref 7); later_start_a 7 (ref 7); noise_s0 7 (ref 7); noise_s1 7 (ref 7); noise_s2 7 (ref 7); noise_s3 7 (ref 7); noise_s4 7 (ref 7); noise_s5 7 (ref 7); no_bottom_bias 7 (ref 7) |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_person_images_missing | 0 | 2 | yes |
| parent | loop | af_person_images_missing | 0 | 2 | yes |
| parent | speed_1p5 | af_person_images_missing | 0 | 2 | yes |
| parent | later_start_a | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s0 | af_person_images_missing | 0 | 3 | yes |
| parent | noise_s1 | af_person_images_missing | 1 | 3 | yes |
| parent | noise_s2 | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s3 | af_person_images_missing | 0 | 2 | yes |
| parent | noise_s4 | af_person_images_missing | 2 | 4 | yes |
| parent | noise_s5 | af_person_images_missing | 1 | 2 | yes |
| parent | no_bottom_bias | af_person_images_missing | 0 | 2 | yes |
| baseline | identity | af_person_images_missing | 0 | 2 | yes |
| baseline | loop | af_person_images_missing | 0 | 2 | yes |
| baseline | speed_1p5 | af_person_images_missing | 0 | 2 | yes |
| baseline | later_start_a | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s0 | af_person_images_missing | 0 | 3 | yes |
| baseline | noise_s1 | af_person_images_missing | 1 | 3 | yes |
| baseline | noise_s2 | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s3 | af_person_images_missing | 0 | 2 | yes |
| baseline | noise_s4 | af_person_images_missing | 2 | 4 | yes |
| baseline | noise_s5 | af_person_images_missing | 1 | 2 | yes |
| baseline | no_bottom_bias | af_person_images_missing | 0 | 2 | yes |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: accepted as a flag.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

**Post hoc.** R2 was written on 2026-12-06, after this run and with its results known.

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_pos_mean (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_yaw45_share (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_person_images_extra (lower) | -5.455 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain |

Significant gains: af_person_images_extra.

Significant harms: none.

Guardrail breaches passed by an exception in the definition (level 1 only; they block promotion): af_person_images_missing.

| promotion checklist | met |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | yes |
| run time judged (real-time run) | **no** |
| no guardrail breach passed by an exception | **no** |

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets rejection criteria.** Pre-registered verdict: meets rejection criteria.

**Post hoc.** R1 was written on 2026-12-05, after this run and with its results known. This is a re-judgement under changed rules, not a pre-registered pass.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| DA1 | True | True | unchanged | as pre-registered |
| DA2 | False | False | each-in-spread | worst noise_s0 +3; seed range of baseline 2; limit on one variant 2; mean worsening +2 (limit 2) |
| DA3 | True | True | unchanged | as pre-registered |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| DR1 | True | True | any-beyond-spread | worst noise_s0 +3; seed range of parent 2; fires at 3: noise_s0 |
| DR2 | False | False | any-beyond-spread | worst identity +0; seed range of parent 0; fires at 1: no variant |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_spurious | 1 (1, 1) | noise_s0 +0 | -11 | 7 / 0 / 4 | 0.016 | no |
| parent | af_person_images_missing | 5 (5, 2) | noise_s0 +3 | +22 | 0 / 11 / 0 | 0.001 | **systematic** (excepted) |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.048 |
| off_pos_mean, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| off_pos_p95 (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.237 |
| off_pos_p95, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_pos_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_pos_p95 (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.129 |
| af_pos_p95, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| off_yaw_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.156 |
| off_yaw_mean, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_yaw45_share (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_yaw_flips (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_person_images_extra (lower), all variants | 11 | -5.455 | -7 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain | 7 |
| af_person_images_extra, noise seeds only | 6 | -2.333 | +0 | 2 / 0 / 4 | 0.500 | -4.667 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|

Pooled over 131 object-variant pairs: mean +0, 95% interval +0 .. +0 (whole variants resampled); better on 0, worse on 0, equal on 131 pairs. Objects better on the mean: none; worse: none. 

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|

Pooled over 131 object-variant pairs: mean +0, 95% interval +0 .. +0 (whole variants resampled); better on 0, worse on 0, equal on 131 pairs. Objects better on the mean: none; worse: none. 

### What still argues against it (R1 does not block on these)

Nothing recorded.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (= / =) | 0.330 (= / =) | 0.239 (= / =) | 0.092 (= / =) | 0.117 (= / =) | 25 (= / =) | 80 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 93.630 (-1.610 / -1.610) |
| loop | 0.097 (= / =) | 0.316 (= / =) | 0.252 (= / =) | 0.071 (= / =) | 0.114 (= / =) | 25 (= / =) | 169 (= / =) | 0 (-17 / -17) | 2 (-4 / -4) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 220.1 (-15.380 / -15.380) |
| speed_1p5 | 0.140 (= / =) | 0.434 (= / =) | 0.281 (= / =) | 0.121 (= / =) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 0 (-8 / -8) | 0 (-2 / -2) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 60.960 (+6.340 / +6.340) |
| later_start_a | 0.111 (= / =) | 0.288 (= / =) | 0.280 (= / =) | 0.115 (= / =) | 0.183 (= / =) | 7 (= / =) | 63 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 58.610 (-8.710 / -8.710) |
| noise_s0 | 0.134 (= / =) | 0.378 (= / =) | 0.398 (= / =) | 0.106 (= / =) | 0.198 (= / =) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 62.630 (-3.130 / -3.130) |
| noise_s1 | 0.129 (= / =) | 0.361 (= / =) | 0.296 (= / =) | 0.103 (= / =) | 0.138 (= / =) | 5 (= / =) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 63.300 (-7.320 / -7.320) |
| noise_s2 | 0.144 (= / =) | 0.384 (= / =) | 0.317 (= / =) | 0.116 (= / =) | 0.182 (= / =) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 64.290 (-6.150 / -6.150) |
| noise_s3 | 0.148 (= / =) | 0.366 (= / =) | 0.447 (= / =) | 0.129 (= / =) | 0.359 (= / =) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 63.050 (-2.790 / -2.790) |
| noise_s4 | 0.177 (= / =) | 0.564 (= / =) | 0.416 (= / =) | 0.161 (= / =) | 0.333 (= / =) | 14 (= / =) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 63.620 (-2.390 / -2.390) |
| noise_s5 | 0.136 (= / =) | 0.327 (= / =) | 0.291 (= / =) | 0.124 (= / =) | 0.132 (= / =) | 14 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 60.260 (-7.590 / -7.590) |
| no_bottom_bias | 0.223 (= / =) | 0.485 (= / =) | 0.312 (= / =) | 0.187 (= / =) | 0.125 (= / =) | 9 (= / =) | 121 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 79.250 (-31.210 / -31.210) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

None.

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-15.0 s (19). Extra person: none.
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-30.0 s (169). Extra person: none.
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: none.
- **later_start_a**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 8.6-10.5 s (20), side_3 8.6-8.8 s (3). Extra person: none.
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 5.3-6.2 s (10), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-8.0 s (14), side_3 12.6-14.2 s (17). Extra person: none.
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.0-5.5 s (6), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.8 s (20). Extra person: none.
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.3-5.4 s (2), row_6 6.1-6.3 s (3), side_3 7.5-7.6 s (2), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: none.

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [5.71, 18.02, 26.01], end [7.56, 15.12, 22.41].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 93.630 | 94.220 | 602.9 | 1004.9 | 1459.2 | 95.240 |
| loop | 220.1 | 225.8 | 701.6 | 1293.8 | 1500.5 | 235.4 |
| speed_1p5 | 60.960 | 61.760 | 563.4 | 1066.6 | 1287.5 | 54.620 |
| later_start_a | 58.610 | 58.310 | 484.9 | 960.6 | 1819.2 | 67.320 |
| noise_s0 | 62.630 | 63.770 | 410.9 | 754.0 | 1024.7 | 65.760 |
| noise_s1 | 63.300 | 63.160 | 402.2 | 747.3 | 1283.4 | 70.620 |
| noise_s2 | 64.290 | 63.990 | 391.7 | 746.5 | 1278.2 | 70.440 |
| noise_s3 | 63.050 | 63.780 | 401.9 | 804.6 | 1227.7 | 65.840 |
| noise_s4 | 63.620 | 63.490 | 411.8 | 816.1 | 1069.0 | 66.010 |
| noise_s5 | 60.260 | 59.990 | 370.1 | 799.8 | 1109.0 | 67.850 |
| no_bottom_bias | 79.250 | 78.980 | 487.7 | 915.2 | 1537.3 | 110.5 |

