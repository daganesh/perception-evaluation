# lx030_person_three_boxes vs parent lx001_baseline_x86 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): meets revised acceptance criteria, no guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): not accepted as a flag: significant harm; not a candidate for promotion to default.**

- Hypothesis: The second person is two false person boxes 0.2 s apart (traced, docs/variants.md section 8); reporting a new person only after three boxes within `window_s` removes it at the cost of reporting a real new person about one image later.
- Expected effect: As it030.
- Code: 9f5ae32968d6; inputs: dev; held out, not run: reversed, later_start_b
- Settings changed vs parent: `algorithms.reporting.name` "baseline" -> "person_min_boxes", `algorithms.reporting.params.min_boxes` "<absent>" -> 3, `algorithms.reporting.params.window_s` "<absent>" -> 0.5

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| F1 | True | The run validates (identity variant equals session_a inputs). The verdict is rule R2 (plan section 5.3) and, for a combination, experiments/combine.py. | identity_validation: True |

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

**Level 1, opt-in flag: not accepted as a flag: significant harm.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | +0.0002182 | 3 / 6 / 2 | 0.508 | +1.818e-05 .. +0.0004455 | harm |
| af_pos_mean (lower) | +0.0001636 | 0 / 6 / 5 | 0.031 | +4.545e-05 .. +0.0003182 | harm |
| af_yaw45_share (lower) | +0.0005727 | 0 / 2 / 9 | 0.500 | +0 .. +0.001445 | no |
| af_person_images_extra (lower) | -5.455 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain |

Significant gains: af_person_images_extra.

Significant harms: 
- off_pos_mean: mean +0.0002182, median +0.0001; better on 3, worse on 6, equal on 2 of 11 (sign test p = 0.508); 95% interval of the mean +1.818e-05 .. +0.0004455
- af_pos_mean: mean +0.0001636, median +0.0001; better on 0, worse on 6, equal on 5 of 11 (sign test p = 0.031); 95% interval of the mean +4.545e-05 .. +0.0003182

Guardrail breaches passed by an exception in the definition (level 1 only; they block promotion): af_person_images_missing.

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | **no** |
| no object worse on its mean beyond the limits | yes |
| the gain does not rest on one object | yes |
| run time judged (real-time run) | **no** |
| no guardrail breach passed by an exception | **no** |

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: meets revised acceptance criteria, no guardrail breach.** Pre-registered verdict: meets acceptance criteria, no guardrail regression.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| F1 | True | True | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_spurious | 1 (1, 1) | noise_s0 +0 | -11 | 7 / 0 / 4 | 0.016 | no |
| parent | af_person_images_missing | 5 (5, 2) | noise_s0 +3 | +22 | 0 / 11 / 0 | 0.001 | **systematic** (excepted) |
| baseline | off_spurious | 1 (1, 1) | noise_s0 +0 | -11 | 7 / 0 / 4 | 0.016 | no |
| baseline | af_person_images_missing | 5 (5, 2) | noise_s0 +3 | +22 | 0 / 11 / 0 | 0.001 | **systematic** (excepted) |
| baseline | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s3 +0.0008 | -0.0003 | 3 / 5 / 3 | 0.727 | no |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.047 |
| off_pos_mean, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| off_pos_p95 (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.237 |
| off_pos_p95, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_pos_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| af_pos_p95 (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.128 |
| af_pos_p95, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |
| off_yaw_mean (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 0.154 |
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
| identity | 0.113 (= / =) | 0.330 (= / =) | 0.239 (= / -0.000) | 0.092 (= / =) | 0.117 (= / =) | 25 (= / =) | 80 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 99.400 (-7.020 / +4.160) |
| loop | 0.097 (= / -0.000) | 0.316 (= / =) | 0.251 (= / -0.001) | 0.071 (= / =) | 0.114 (= / =) | 25 (= / =) | 169 (= / =) | 0 (-17 / -17) | 2 (-4 / -4) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 240.0 (-12.730 / +4.590) |
| speed_1p5 | 0.140 (= / +0.001) | 0.434 (= / =) | 0.284 (= / +0.004) | 0.121 (= / +0.000) | 0.124 (= / =) | 9 (= / =) | 99 (= / =) | 0 (-8 / -8) | 0 (-2 / -2) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 64.510 (-2.800 / +9.890) |
| later_start_a | 0.112 (= / +0.001) | 0.288 (= / +0.000) | 0.292 (= / +0.012) | 0.115 (= / +0.001) | 0.188 (= / +0.005) | 7 (= / =) | 63 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 66.910 (-2.620 / -0.410) |
| noise_s0 | 0.134 (= / +0.000) | 0.377 (= / -0.001) | 0.399 (= / +0.001) | 0.107 (= / +0.000) | 0.199 (= / +0.002) | 14 (= / =) | 135 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 73.920 (-3.300 / +8.160) |
| noise_s1 | 0.129 (= / =) | 0.355 (= / -0.006) | 0.296 (= / +0.000) | 0.103 (= / +0.000) | 0.138 (= / =) | 5 (= / =) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 74.050 (-0.700 / +3.430) |
| noise_s2 | 0.144 (= / -0.000) | 0.371 (= / -0.013) | 0.317 (= / +0.001) | 0.116 (= / =) | 0.182 (= / =) | 10 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 75.310 (+2.120 / +4.870) |
| noise_s3 | 0.148 (= / +0.000) | 0.368 (= / +0.002) | 0.447 (= / -0.001) | 0.129 (= / +0.000) | 0.359 (= / =) | 10 (= / =) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 1 (= / =) | 74.510 (+0.290 / +8.670) |
| noise_s4 | 0.176 (= / -0.000) | 0.564 (= / =) | 0.416 (= / +0.000) | 0.161 (= / =) | 0.333 (= / =) | 14 (= / =) | 150 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 75.390 (+3.790 / +9.380) |
| noise_s5 | 0.136 (= / +0.000) | 0.327 (= / =) | 0.293 (= / +0.002) | 0.124 (= / =) | 0.132 (= / =) | 14 (= / =) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 72.940 (+3.780 / +5.090) |
| no_bottom_bias | 0.223 (= / +0.001) | 0.485 (= / =) | 0.310 (= / -0.002) | 0.187 (= / +0.000) | 0.125 (= / =) | 9 (= / =) | 121 (= / =) | 0 (-7 / -7) | 0 (-1 / -1) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 108.2 (+3.360 / -2.240) |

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
- **later_start_a**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 8.2-10.5 s (24), side_3 8.6-8.8 s (3). Extra person: none.
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 5.3-6.4 s (12), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-8.0 s (14), side_3 12.6-14.2 s (17). Extra person: none.
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.0-5.5 s (6), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.8 s (20). Extra person: none.
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.3-5.4 s (2), row_6 6.1-6.3 s (3), side_3 7.5-7.6 s (2), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: none.

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

4 jobs on 4 CPUs; load average start [2.86, 3.17, 1.9], end [3.03, 3.56, 2.77].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 99.400 | 98.940 | 630.4 | 1037.0 | 1478.4 | 95.240 |
| loop | 240.0 | 242.9 | 757.9 | 1399.9 | 1748.0 | 235.4 |
| speed_1p5 | 64.510 | 62.410 | 560.9 | 1052.2 | 1268.2 | 54.620 |
| later_start_a | 66.910 | 65.030 | 558.4 | 973.3 | 1966.0 | 67.320 |
| noise_s0 | 73.920 | 72.210 | 471.7 | 842.2 | 1141.4 | 65.760 |
| noise_s1 | 74.050 | 74.810 | 472.4 | 870.5 | 1398.1 | 70.620 |
| noise_s2 | 75.310 | 74.840 | 452.9 | 906.8 | 1429.8 | 70.440 |
| noise_s3 | 74.510 | 75.260 | 452.0 | 920.6 | 1300.3 | 65.840 |
| noise_s4 | 75.390 | 76.790 | 491.0 | 985.6 | 1169.4 | 66.010 |
| noise_s5 | 72.940 | 72.840 | 445.1 | 949.4 | 1325.0 | 67.850 |
| no_bottom_bias | 108.2 | 109.6 | 703.2 | 1162.8 | 2293.8 | 110.5 |

