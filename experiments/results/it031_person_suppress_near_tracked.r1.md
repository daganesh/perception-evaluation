# it031_person_suppress_near_tracked vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05, post hoc): inconclusive.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06, post hoc): not accepted as a flag: no significant gain; not a candidate for promotion to default.**

- Hypothesis: The false person boxes lie near the real, tracked person; a person box left unmatched within `near_m` of a person matched in the same image is a second box on that person, not a new one.
- Expected effect: Extra-person images near 0 with no delay for a lone new person.
- Code: 6ec17c1cbe89; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `algorithms.person_tracks.name` "baseline" -> "suppress_near_tracked", `algorithms.person_tracks.params.near_m` "<absent>" -> 1.5

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| DA1 | False | Images with an extra person: at most 7 over the 11 dev variants together (5 over 8, scaled by 11/8 and rounded up). | sum over 11: 60 |
| DA2 | True | A real person is reported at most 2 images later than by the baseline on every variant. | identity 0 (ref 0); loop 0 (ref 0); speed_1p5 0 (ref 0); later_start_a 0 (ref 0); noise_s0 0 (ref 0); noise_s1 1 (ref 1); noise_s2 0 (ref 0); noise_s3 0 (ref 0); noise_s4 2 (ref 2); noise_s5 1 (ref 1); no_bottom_bias 0 (ref 0) |
| DA3 | True | Static accuracy untouched: official position mean within 2 mm on the mean over variants. | mean over 11: 0.141 vs parent 0.141 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| DR1 | False | A real person missing in 3 or more more images on any variant. | identity 0 (ref 0); loop 0 (ref 0); speed_1p5 0 (ref 0); later_start_a 0 (ref 0); noise_s0 0 (ref 0); noise_s1 1 (ref 1); noise_s2 0 (ref 0); noise_s3 0 (ref 0); noise_s4 2 (ref 2); noise_s5 1 (ref 1); no_bottom_bias 0 (ref 0) |
| DR2 | False | The person out of view kept at fewer instants on any variant. | identity 7 (ref 7); loop 14 (ref 14); speed_1p5 7 (ref 7); later_start_a 7 (ref 7); noise_s0 7 (ref 7); noise_s1 7 (ref 7); noise_s2 7 (ref 7); noise_s3 7 (ref 7); noise_s4 7 (ref 7); noise_s5 7 (ref 7); no_bottom_bias 7 (ref 7) |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

None.

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: not accepted as a flag: no significant gain.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

**Post hoc.** R2 was written on 2026-12-06, after this run and with its results known.

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_pos_mean (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_yaw45_share (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: none.

Significant harms: none.

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | yes |
| run time judged (real-time run) | **no** |

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: inconclusive.** Pre-registered verdict: inconclusive.

**Post hoc.** R1 was written on 2026-12-05, after this run and with its results known. This is a re-judgement under changed rules, not a pre-registered pass.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| DA1 | False | False | unchanged | as pre-registered |
| DA2 | True | True | each-in-spread | worst identity +0; seed range of baseline 2; limit on one variant 2; mean worsening +0 (limit 2) |
| DA3 | True | True | unchanged | as pre-registered |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| DR1 | False | False | any-beyond-spread | worst identity +0; seed range of parent 2; fires at 3: no variant |
| DR2 | False | False | any-beyond-spread | worst identity +0; seed range of parent 0; fires at 1: no variant |

### Guardrails with tolerances

No guardrail metric changed.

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
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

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
| identity | 0.113 (= / =) | 0.330 (= / =) | 0.239 (= / =) | 0.092 (= / =) | 0.117 (= / =) | 25 (= / =) | 80 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 88.000 (-7.240 / -7.240) |
| loop | 0.097 (= / =) | 0.316 (= / =) | 0.252 (= / =) | 0.071 (= / =) | 0.114 (= / =) | 25 (= / =) | 169 (= / =) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 217.2 (-18.230 / -18.230) |
| speed_1p5 | 0.140 (= / =) | 0.434 (= / =) | 0.281 (= / =) | 0.121 (= / =) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 55.800 (+1.180 / +1.180) |
| later_start_a | 0.111 (= / =) | 0.288 (= / =) | 0.280 (= / =) | 0.115 (= / =) | 0.183 (= / =) | 7 (= / =) | 63 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 56.900 (-10.420 / -10.420) |
| noise_s0 | 0.134 (= / =) | 0.378 (= / =) | 0.398 (= / =) | 0.106 (= / =) | 0.198 (= / =) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 61.950 (-3.810 / -3.810) |
| noise_s1 | 0.129 (= / =) | 0.361 (= / =) | 0.296 (= / =) | 0.103 (= / =) | 0.138 (= / =) | 5 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 62.350 (-8.270 / -8.270) |
| noise_s2 | 0.144 (= / =) | 0.384 (= / =) | 0.317 (= / =) | 0.116 (= / =) | 0.182 (= / =) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 67.310 (-3.130 / -3.130) |
| noise_s3 | 0.148 (= / =) | 0.366 (= / =) | 0.447 (= / =) | 0.129 (= / =) | 0.359 (= / =) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 70.450 (+4.610 / +4.610) |
| noise_s4 | 0.177 (= / =) | 0.564 (= / =) | 0.416 (= / =) | 0.161 (= / =) | 0.333 (= / =) | 14 (= / =) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 69.670 (+3.660 / +3.660) |
| noise_s5 | 0.136 (= / =) | 0.327 (= / =) | 0.291 (= / =) | 0.124 (= / =) | 0.132 (= / =) | 14 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 67.230 (-0.620 / -0.620) |
| no_bottom_bias | 0.223 (= / =) | 0.485 (= / =) | 0.312 (= / =) | 0.187 (= / =) | 0.125 (= / =) | 9 (= / =) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 89.130 (-21.330 / -21.330) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

None.

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-15.0 s (19). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-30.0 s (169). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 8.6-10.5 s (20), side_3 8.6-8.8 s (3). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 5.3-6.2 s (10), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-8.0 s (14), side_3 12.6-14.2 s (17). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.0-5.5 s (6), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.8 s (20). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.3-5.4 s (2), row_6 6.1-6.3 s (3), side_3 7.5-7.6 s (2), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [2.97, 7.59, 13.54], end [21.65, 28.61, 21.84].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 88.000 | 88.920 | 571.4 | 965.8 | 1377.4 | 95.240 |
| loop | 217.2 | 222.5 | 682.2 | 1367.5 | 1780.2 | 235.4 |
| speed_1p5 | 55.800 | 56.460 | 538.1 | 979.4 | 1207.0 | 54.620 |
| later_start_a | 56.900 | 57.150 | 474.9 | 901.2 | 1698.6 | 67.320 |
| noise_s0 | 61.950 | 61.900 | 413.0 | 760.6 | 1081.4 | 65.760 |
| noise_s1 | 62.350 | 62.250 | 391.1 | 733.1 | 1257.2 | 70.620 |
| noise_s2 | 67.310 | 68.510 | 433.4 | 767.8 | 1050.5 | 70.440 |
| noise_s3 | 70.450 | 69.200 | 419.8 | 838.6 | 1051.6 | 65.840 |
| noise_s4 | 69.670 | 69.200 | 447.5 | 876.1 | 1229.8 | 66.010 |
| noise_s5 | 67.230 | 65.940 | 402.2 | 862.0 | 1149.9 | 67.850 |
| no_bottom_bias | 89.130 | 89.210 | 558.4 | 1051.1 | 1683.0 | 110.5 |

