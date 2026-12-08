# it080_box_refine_grabcut vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): acceptance met but guardrail regression.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05): revised acceptance met but guardrail breach.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06): not accepted as a flag: significant harm; not a candidate for promotion to default.**

- Hypothesis: Static detection boxes refined from their own image with GrabCut fit the objects better than the detector's boxes (docs/box-refine.md: better on every edge of every class on the 83 clean snapshot boxes, spread about 3x smaller; still better on cut boxes, section 4). With unchanged solver settings the static fit then places objects better. An offline replay on the 11 dev variants (docs/box-refine-replay.md, arm gc_all) measured 0.141 -> 0.127 m official position mean, better on 11 of 11.
- Expected effect: The replay's gc_all arm exactly (the refined boxes are identical to the replay's on identity, noise_s0 and speed_1p5, 2512 boxes): off_pos_mean mean 0.127 m (it001 0.141), median 0.069, within 10 cm 0.604; p95 worse (0.385 -> 0.410); af_yaw45_share mean about -0.026; recall about -0.001. Losses on row_1 (solver side, docs/box-refine.md 4.2) and row_6. Step time up by about 120-150 ms per image (GrabCut; large near boxes dominate).
- Code: beff33b76ea4; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `box_refine` "<absent>" -> {"enabled": true, "classes": ["pallet", "container", "case", "drum"], "roi_side_rel": 0.08, "roi_top_rel": 0.08, "roi_bottom_rel": 0.12, "roi_px": 3, "context_rel": 0.5, "context_px": 12, "iterations": 5, "min_area_share_of_box": 0.25, "border_px": 1, "person_box_margin_px": 2, "workers": 4}

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| GA1 | True | Official position mean falls by at least 1 cm on the mean over the 11 dev variants. | mean over 11: 0.127 vs parent 0.141 |
| GA2 | True | Official position mean not worse on at least 8 of the 11 dev variants. | 11 of 11 hold, 8 needed; identity 0.111 (ref 0.113); loop 0.094 (ref 0.097); speed_1p5 0.126 (ref 0.140); later_start_a 0.104 (ref 0.111); noise_s0 0.122 (ref 0.134); noise_s1 0.123 (ref 0.129); noise_s2 0.115 (ref 0.144); noise_s3 0.142 (ref 0.148); noise_s4 0.158 (ref 0.177); noise_s5 0.128 (ref 0.136); no_bottom_bias 0.178 (ref 0.223) |
| GA3 | True | Official position mean on identity not worse by more than 5 mm. | identity 0.111 (ref 0.113) |
| GA4 | True | Wrong-yaw share (all images, over 45 deg) not worse by more than 0.02 on the mean over the 11 dev variants. | mean over 11: 0.156 vs parent 0.182 |
| GA5 | True | Official recall not worse by more than 0.01 on the mean over the 11 dev variants. | mean over 11: 0.994 vs parent 0.995 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| GR1 | False | Official position mean worse by more than 5 mm on the mean over the 11 dev variants. | mean over 11: 0.127 vs parent 0.141 |
| GR2 | False | Wrong-yaw share worse by more than 0.02 on the mean over the 11 dev variants. | mean over 11: 0.156 vs parent 0.182 |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | af_static_missed | 6 | 7 |  |
| parent | identity | af_static_fp | 0 | 1 |  |
| parent | identity | off_mem_pos_mean | 0.055 | 0.075 |  |
| parent | loop | off_dup | 0 | 1 |  |
| parent | loop | af_static_missed | 6 | 7 |  |
| parent | loop | af_static_dup | 1 | 4 |  |
| parent | loop | off_mem_pos_mean | 0.045 | 0.070 |  |
| parent | speed_1p5 | af_static_dup | 0 | 1 |  |
| parent | speed_1p5 | off_mem_pos_mean | 0.083 | 0.113 |  |
| parent | later_start_a | off_mem_pos_mean | 0.127 | 0.145 |  |
| parent | noise_s0 | af_static_missed | 8 | 9 |  |
| parent | noise_s0 | af_static_fp | 0 | 1 |  |
| parent | noise_s0 | off_mem_pos_mean | 0.067 | 0.112 |  |
| parent | noise_s1 | off_mem_pos_mean | 0.057 | 0.076 |  |
| parent | noise_s2 | af_static_missed | 12 | 14 |  |
| parent | noise_s2 | af_static_fp | 1 | 3 |  |
| parent | noise_s3 | af_static_missed | 14 | 17 |  |
| parent | noise_s3 | af_static_fp | 0 | 3 |  |
| parent | noise_s4 | off_in_view_found | 253 | 251 |  |
| parent | noise_s4 | off_fp | 1 | 3 |  |
| parent | noise_s4 | af_static_missed | 15 | 27 |  |
| parent | noise_s4 | af_static_fp | 0 | 12 |  |
| parent | no_bottom_bias | off_in_view_found | 255 | 254 |  |
| parent | no_bottom_bias | off_fp | 1 | 2 |  |
| parent | no_bottom_bias | af_static_missed | 6 | 11 |  |
| parent | no_bottom_bias | af_static_fp | 0 | 5 |  |
| baseline | identity | af_static_missed | 6 | 7 |  |
| baseline | identity | af_static_fp | 0 | 1 |  |
| baseline | identity | off_mem_pos_mean | 0.055 | 0.075 |  |
| baseline | loop | off_dup | 0 | 1 |  |
| baseline | loop | af_static_missed | 6 | 7 |  |
| baseline | loop | af_static_dup | 1 | 4 |  |
| baseline | loop | off_mem_pos_mean | 0.045 | 0.070 |  |
| baseline | speed_1p5 | af_static_dup | 0 | 1 |  |
| baseline | speed_1p5 | off_mem_pos_mean | 0.083 | 0.113 |  |
| baseline | later_start_a | off_mem_pos_mean | 0.127 | 0.145 |  |
| baseline | noise_s0 | af_static_missed | 8 | 9 |  |
| baseline | noise_s0 | af_static_fp | 0 | 1 |  |
| baseline | noise_s0 | off_mem_pos_mean | 0.067 | 0.112 |  |
| baseline | noise_s1 | off_mem_pos_mean | 0.057 | 0.076 |  |
| baseline | noise_s2 | af_static_missed | 12 | 14 |  |
| baseline | noise_s2 | af_static_fp | 1 | 3 |  |
| baseline | noise_s3 | af_static_missed | 14 | 17 |  |
| baseline | noise_s3 | af_static_fp | 0 | 3 |  |
| baseline | noise_s4 | off_in_view_found | 253 | 251 |  |
| baseline | noise_s4 | off_fp | 1 | 3 |  |
| baseline | noise_s4 | af_static_missed | 15 | 27 |  |
| baseline | noise_s4 | af_static_fp | 0 | 12 |  |
| baseline | no_bottom_bias | off_in_view_found | 255 | 254 |  |
| baseline | no_bottom_bias | off_fp | 1 | 2 |  |
| baseline | no_bottom_bias | af_static_missed | 6 | 11 |  |
| baseline | no_bottom_bias | af_static_fp | 0 | 5 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: not accepted as a flag: significant harm.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.0137 | 11 / 0 / 0 | 0.001 | -0.02122 .. -0.007409 | gain |
| af_pos_mean (lower) | -0.008036 | 8 / 3 / 0 | 0.227 | -0.01539 .. -0.001627 | no |
| af_yaw45_share (lower) | -0.02612 | 7 / 4 / 0 | 0.549 | -0.05479 .. +0.0001641 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: off_pos_mean.

Significant harms: 
- guardrail off_spurious (one variant beyond tolerance: noise_s4): mean +0.2727, median +0; better on 0, worse on 2, equal on 9 of 11 (sign test p = 0.500); 95% interval of the mean +0 .. +0.7273
- guardrail af_static_missed (one variant beyond tolerance: noise_s4, systematic): mean +2.273, median +1; better on 0, worse on 7, equal on 4 of 11 (sign test p = 0.016); 95% interval of the mean +0.6364 .. +4.545
- guardrail af_static_spurious (one variant beyond tolerance: noise_s4, systematic): mean +2.273, median +1; better on 0, worse on 7, equal on 4 of 11 (sign test p = 0.016); 95% interval of the mean +0.6364 .. +4.545
- guardrail off_mem_pos_mean (systematic): mean +0.01448, median +0.0177; better on 2, worse on 9, equal on 0 of 11 (sign test p = 0.065); 95% interval of the mean +0.005627 .. +0.02376
- object row_1 pos_mean: mean +0.1123, median +0.117; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +0.06245 .. +0.1662

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond the limits | **no** |
| the gain does not rest on one object | **no** |
| run time judged (real-time run) | **no** |

Gain rests on one object: yaw_over_45deg: row_5; pos_mean: row_4.

Objects worse on their mean beyond the limits: side_1 yaw_over_45deg +12.2 (limit 10); row_1 pos_mean +0.112 (limit 0.05).

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: revised acceptance met but guardrail breach.** Pre-registered verdict: acceptance met but guardrail regression.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| GA1 | True | True | gain | mean -0.0137, median -0.008; better on 11, worse on 0, equal on 0 of 11 (sign test p = 0.001); 95% interval of the mean -0.02122 .. -0.007409; pre-registered effect size -0.01 on the mean reached |
| GA2 | True | True | unchanged | as pre-registered |
| GA3 | True | True | each-in-spread | worst identity -0.0022; seed range of parent 0.0475; limit on one variant 0.0475; mean worsening -0.0022 (limit 0.005) |
| GA4 | True | True | unchanged | as pre-registered |
| GA5 | True | True | unchanged | as pre-registered |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| GR1 | False | False | unchanged | as pre-registered |
| GR2 | False | False | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_in_view_found | 3 (1, 3) | noise_s4 +2 | +3 | 0 / 2 / 9 | 0.500 | no |
| parent | off_spurious | 1 (1, 1) | noise_s4 +2 | +3 | 0 / 2 / 9 | 0.500 | **one variant: noise_s4** |
| parent | af_static_missed | 7 (5, 7) | noise_s4 +12 | +25 | 0 / 7 / 4 | 0.016 | **one variant: noise_s4, systematic** |
| parent | af_static_spurious | 5 (5, 1) | noise_s4 +12 | +25 | 0 / 7 / 4 | 0.016 | **one variant: noise_s4, systematic** |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s0 +0.0454 | +0.1593 | 2 / 9 / 0 | 0.065 | **systematic** |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.0137 | -0.008 | 11 / 0 / 0 | 0.001 | -0.02122 .. -0.007409 | gain | 0.048 |
| off_pos_mean, noise seeds only | 6 | -0.01337 | -0.01005 | 6 / 0 / 0 | 0.031 | -0.02043 .. -0.007483 | gain | |
| off_pos_p95 (lower), all variants | 11 | +0.02561 | +0.0286 | 2 / 9 / 0 | 0.065 | +0.008091 .. +0.0425 | harm | 0.237 |
| off_pos_p95, noise seeds only | 6 | +0.02917 | +0.0233 | 1 / 5 / 0 | 0.219 | +0.009917 .. +0.05268 | harm | |
| af_pos_mean (lower), all variants | 11 | -0.008036 | -0.0031 | 8 / 3 / 0 | 0.227 | -0.01539 .. -0.001627 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.008517 | -0.00665 | 5 / 1 / 0 | 0.219 | -0.0161 .. -0.001583 |  | |
| af_pos_p95 (lower), all variants | 11 | +0.01732 | +0.0237 | 3 / 8 / 0 | 0.227 | +0.004191 .. +0.03088 | harm | 0.129 |
| af_pos_p95, noise seeds only | 6 | +0.01065 | +0.0079 | 2 / 4 / 0 | 0.688 | -0.00685 .. +0.0295 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.05198 | -0.0652 | 7 / 4 / 0 | 0.549 | -0.09505 .. -0.008508 |  | 0.156 |
| off_yaw_mean, noise seeds only | 6 | -0.06352 | -0.05505 | 3 / 3 / 0 | 1.000 | -0.1222 .. -0.00765 |  | |
| af_yaw45_share (lower), all variants | 11 | -0.02612 | -0.0085 | 7 / 4 / 0 | 0.549 | -0.05479 .. +0.0001641 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | -0.02582 | +0.0014 | 3 / 3 / 0 | 1.000 | -0.06981 .. +0.01642 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | -44.82 | -12 | 7 / 4 / 0 | 0.549 | -92 .. -2.455 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | -35.17 | +1.5 | 3 / 3 / 0 | 1.000 | -94.5 .. +22 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | -16.18 | +0 | 5 / 2 / 4 | 0.453 | -39.73 .. +4.545 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | -6.333 | +0 | 1 / 1 / 4 | 1.000 | -21 .. +2 |  | |
| af_yaw_flips (lower), all variants | 11 | -4.364 | -4 | 9 / 2 / 0 | 0.065 | -7.909 .. -1.273 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | -2 | -3.5 | 4 / 2 / 0 | 0.688 | -4.167 .. +0.5 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_2 | 11 | -21.09 | +0 | 4 / 0 / 7 | 0.125 | -43.64 .. -0.1818 |  | -2.175 (-6.275 .. +1.319) |
| row_2 | 11 | -7.909 | -4 | 8 / 0 / 3 | 0.008 | -15.82 .. -2 | gain | -3.383 (-7.4 .. +0.2187) |
| row_5 | 11 | -27.36 | -1 | 6 / 1 / 4 | 0.125 | -63.37 .. -2 |  | -1.6 (-5.306 .. +1.562) |
| row_6 | 11 | -6.636 | -2 | 6 / 4 / 1 | 0.754 | -19.82 .. +4.273 |  | -3.5 (-7.45 .. -0.02479) |
| side_1 | 10 | +12.2 | -0.5 | 5 / 2 / 3 | 0.453 | -2.6 .. +39.4 |  | -5.083 (-9.323 .. -1.058) |
| side_2 | 11 | +0.1818 | +0 | 0 / 1 / 10 | 1.000 | +0 .. +0.5455 |  | -4.125 (-8.414 .. -0.2352) |
| side_3 | 11 | +6.909 | +18 | 5 / 6 / 0 | 1.000 | -11.73 .. +23.82 |  | -4.742 (-9.075 .. -1) |

Pooled over 131 object-variant pairs: mean -3.763, 95% interval -7.702 .. -0.2076 (whole variants resampled); better on 34, worse on 14, equal on 83 pairs. Objects better on the mean: back_2, row_2, row_5, row_6; worse: side_1, side_2, side_3. **The pooled gain rests on row_5.**

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_1 | 11 | -0.009264 | +0.0072 | 4 / 7 / 0 | 0.549 | -0.03081 .. +0.007464 |  | -0.001673 (-0.009103 .. +0.005183) |
| back_2 | 11 | -0.01671 | +0.0077 | 4 / 7 / 0 | 0.549 | -0.06532 .. +0.01315 |  | -0.00099 (-0.0078 .. +0.00529) |
| back_3 | 11 | -0.01661 | -0.0014 | 6 / 5 / 0 | 1.000 | -0.05217 .. +0.01587 |  | -0.0009992 (-0.009674 .. +0.006753) |
| row_1 | 11 | +0.1123 | +0.117 | 1 / 10 / 0 | 0.012 | +0.06245 .. +0.1662 | harm | -0.01281 (-0.01975 .. -0.006605) |
| row_2 | 11 | -0.01058 | -0.0085 | 6 / 5 / 0 | 1.000 | -0.02995 .. +0.006391 |  | -0.001552 (-0.008942 .. +0.005352) |
| row_3 | 11 | -0.008791 | -0.0259 | 8 / 3 / 0 | 0.227 | -0.04027 .. +0.02537 |  | -0.001716 (-0.0114 .. +0.007235) |
| row_4 | 11 | -0.0825 | -0.0747 | 10 / 1 / 0 | 0.012 | -0.126 .. -0.04804 | gain | +0.005041 (-0.001467 .. +0.01092) |
| row_5 | 11 | -0.0007818 | +0.0016 | 5 / 6 / 0 | 1.000 | -0.01973 .. +0.01681 |  | -0.00245 (-0.01082 .. +0.005307) |
| row_6 | 11 | +0.02363 | +0.0184 | 5 / 6 / 0 | 1.000 | -0.009047 .. +0.05944 |  | -0.004688 (-0.01352 .. +0.003659) |
| side_1 | 10 | +0.0116 | +0.0062 | 4 / 6 / 0 | 0.754 | -0.00503 .. +0.03614 |  | -0.00346 (-0.01141 .. +0.003964) |
| side_2 | 11 | -0.01085 | -0.0098 | 11 / 0 / 0 | 0.001 | -0.01411 .. -0.007854 | gain | -0.001527 (-0.009741 .. +0.006089) |
| side_3 | 11 | -0.01787 | -0.011 | 8 / 3 / 0 | 0.227 | -0.03656 .. +0.0006364 |  | -0.0008833 (-0.009203 .. +0.006805) |

Pooled over 131 object-variant pairs: mean -0.00231, 95% interval -0.009773 .. +0.004626 (whole variants resampled); better on 72, worse on 59, equal on 0 pairs. Objects better on the mean: back_1, back_2, back_3, row_2, row_3, row_4, row_5, side_2, side_3; worse: row_1, row_6, side_1. **The pooled gain rests on row_4.**

### What still argues against it (R1 does not block on these)

- yaw_over_45deg: the pooled gain over object-variant pairs (-3.763) rests on row_5; without it -1.6 (95% interval -5.306 .. +1.562). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- yaw_over_45deg: worse on the mean over variants for side_1 (+12.2; worse on 2, better on 5 variants), side_3 (+6.91; worse on 6, better on 5 variants), side_2 (+0.182; worse on 1, better on 0 variants)
- pos_mean: the pooled gain over object-variant pairs (-0.00231) rests on row_4; without it +0.005041 (95% interval -0.001467 .. +0.01092). Plan section 6 asks for generated scenes before accepting a gain from one or two objects
- pos_mean: worse on the mean over variants for row_1 (+0.112; worse on 10, better on 1 variants), row_6 (+0.0236; worse on 6, better on 5 variants), side_1 (+0.0116; worse on 6, better on 4 variants)
- guardrail off_in_view_found vs parent: worse in sum by 3 (worst noise_s4 2), within tolerance 3

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.111 (-0.002 / -0.002) | 0.359 (+0.029 / +0.029) | 0.174 (-0.065 / -0.065) | 0.093 (+0.001 / +0.001) | 0.081 (-0.036 / -0.036) | 10 (-15 / -15) | 65 (-15 / -15) | 7 (= / =) | 1 (= / =) | 1 (+1 / +1) | 7 (+1 / +1) | 0 (= / =) | 130.3 (+35.040 / +35.040) |
| loop | 0.094 (-0.003 / -0.003) | 0.345 (+0.029 / +0.029) | 0.151 (-0.100 / -0.100) | 0.075 (+0.004 / +0.004) | 0.040 (-0.074 / -0.074) | 10 (-15 / -15) | 65 (-104 / -104) | 17 (= / =) | 5 (-1 / -1) | 10 (-2 / -2) | 7 (+1 / +1) | 0 (= / =) | 292.0 (+56.540 / +56.540) |
| speed_1p5 | 0.126 (-0.014 / -0.014) | 0.396 (-0.038 / -0.038) | 0.280 (-0.001 / -0.001) | 0.116 (-0.005 / -0.005) | 0.139 (+0.014 / +0.014) | 5 (-4 / -4) | 98 (-1 / -1) | 8 (= / =) | 2 (= / =) | 0 (-1 / -1) | 7 (= / =) | 0 (= / =) | 81.060 (+26.440 / +26.440) |
| later_start_a | 0.104 (-0.006 / -0.006) | 0.317 (+0.029 / +0.029) | 0.356 (+0.076 / +0.076) | 0.113 (-0.002 / -0.002) | 0.176 (-0.007 / -0.007) | 6 (-1 / -1) | 105 (+42 / +42) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 82.530 (+15.210 / +15.210) |
| noise_s0 | 0.122 (-0.012 / -0.012) | 0.374 (-0.003 / -0.003) | 0.255 (-0.143 / -0.143) | 0.109 (+0.003 / +0.003) | 0.209 (+0.011 / +0.011) | 17 (+3 / +3) | 139 (+4 / +4) | 0 (= / =) | 0 (= / =) | 1 (+1 / +1) | 9 (+1 / +1) | 0 (= / =) | 94.210 (+28.450 / +28.450) |
| noise_s1 | 0.123 (-0.006 / -0.006) | 0.379 (+0.018 / +0.018) | 0.299 (+0.004 / +0.004) | 0.102 (-0.001 / -0.001) | 0.160 (+0.022 / +0.022) | 6 (+1 / +1) | 150 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 82.700 (+12.080 / +12.080) |
| noise_s2 | 0.115 (-0.028 / -0.028) | 0.412 (+0.029 / +0.029) | 0.326 (+0.009 / +0.009) | 0.093 (-0.023 / -0.023) | 0.173 (-0.009 / -0.009) | 7 (-3 / -3) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 3 (+2 / +2) | 14 (+2 / +2) | 0 (= / =) | 80.120 (+9.680 / +9.680) |
| noise_s3 | 0.142 (-0.006 / -0.006) | 0.446 (+0.080 / +0.080) | 0.287 (-0.160 / -0.160) | 0.126 (-0.003 / -0.003) | 0.248 (-0.111 / -0.111) | 5 (-5 / -5) | 149 (= / =) | 0 (= / =) | 0 (= / =) | 3 (+3 / +3) | 17 (+3 / +3) | 1 (= / =) | 88.920 (+23.080 / +23.080) |
| noise_s4 | 0.158 (-0.019 / -0.019) | 0.575 (+0.011 / +0.011) | 0.302 (-0.114 / -0.114) | 0.145 (-0.016 / -0.016) | 0.233 (-0.100 / -0.100) | 10 (-4 / -4) | 150 (= / =) | 7 (= / =) | 3 (+2 / +2) | 12 (+12 / +12) | 27 (+12 / +12) | 1 (= / =) | 88.160 (+22.150 / +22.150) |
| noise_s5 | 0.128 (-0.008 / -0.008) | 0.368 (+0.040 / +0.040) | 0.314 (+0.023 / +0.023) | 0.114 (-0.010 / -0.010) | 0.163 (+0.031 / +0.031) | 10 (-4 / -4) | 108 (-42 / -42) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 0 (= / =) | 83.490 (+15.640 / +15.640) |
| no_bottom_bias | 0.178 (-0.044 / -0.044) | 0.543 (+0.058 / +0.058) | 0.211 (-0.100 / -0.100) | 0.150 (-0.037 / -0.037) | 0.095 (-0.030 / -0.030) | 8 (-1 / -1) | 59 (-62 / -62) | 7 (= / =) | 2 (+1 / +1) | 5 (+5 / +5) | 11 (+5 / +5) | 0 (= / =) | 106.4 (-4.070 / -4.070) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- identity: off_pos_p95 0.330 -> 0.359
- identity: af_pos_mean 0.092 -> 0.093
- loop: off_pos_p95 0.316 -> 0.345
- loop: af_pos_mean 0.071 -> 0.075
- speed_1p5: af_yaw45_share 0.124 -> 0.139
- later_start_a: off_pos_p95 0.288 -> 0.317
- later_start_a: off_yaw_mean 0.280 -> 0.356
- later_start_a: af_wrong_yaw_longest 63 -> 105
- noise_s0: af_pos_mean 0.106 -> 0.109
- noise_s0: af_yaw45_share 0.198 -> 0.209
- noise_s0: af_yaw_flips 14 -> 17
- noise_s0: af_wrong_yaw_longest 135 -> 139
- noise_s1: off_pos_p95 0.361 -> 0.379
- noise_s1: off_yaw_mean 0.296 -> 0.299
- noise_s1: af_yaw45_share 0.138 -> 0.160
- noise_s1: af_yaw_flips 5 -> 6
- noise_s2: off_pos_p95 0.384 -> 0.412
- noise_s2: off_yaw_mean 0.317 -> 0.326
- noise_s3: off_pos_p95 0.366 -> 0.446
- noise_s4: off_pos_p95 0.564 -> 0.575
- noise_s5: off_pos_p95 0.327 -> 0.368
- noise_s5: off_yaw_mean 0.291 -> 0.314
- noise_s5: af_yaw45_share 0.132 -> 0.163
- no_bottom_bias: off_pos_p95 0.485 -> 0.543

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.141 |
| identity | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| identity | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.060 |
| identity | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.034 |
| identity | row_5 | 99 -> 65 | 3 -> 2 | 0.210 -> 0.207 |
| identity | row_6 | 16 -> 9 | 12 -> 6 | 0.173 -> 0.167 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.049 |
| identity | side_3 | 10 -> 35 | 4 -> 2 | 0.049 -> 0.038 |
| loop | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.200 |
| loop | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.054 |
| loop | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.163 |
| loop | row_5 | 249 -> 65 | 3 -> 2 | 0.175 -> 0.120 |
| loop | row_6 | 16 -> 9 | 12 -> 6 | 0.114 -> 0.107 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.046 |
| loop | side_3 | 10 -> 35 | 4 -> 2 | 0.050 -> 0.023 |
| speed_1p5 | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.486 |
| speed_1p5 | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.060 |
| speed_1p5 | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.096 |
| speed_1p5 | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.035 |
| speed_1p5 | row_5 | 99 -> 98 | 1 -> 1 | 0.262 -> 0.304 |
| speed_1p5 | row_6 | 1 -> 3 | 2 -> 2 | 0.314 -> 0.269 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.048 |
| speed_1p5 | side_3 | 6 -> 24 | 2 -> 2 | 0.114 -> 0.058 |
| later_start_a | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.155 |
| later_start_a | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| later_start_a | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.022 |
| later_start_a | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.104 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.224 |
| later_start_a | row_6 | 0 -> 6 | 0 -> 4 | 0.100 -> 0.126 |
| later_start_a | side_2 | 0 -> 2 | 0 -> 1 | 0.162 -> 0.143 |
| later_start_a | side_3 | 71 -> 35 | 5 -> 1 | 0.069 -> 0.095 |
| noise_s0 | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.067 |
| noise_s0 | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.168 |
| noise_s0 | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.093 |
| noise_s0 | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.026 |
| noise_s0 | row_5 | 135 -> 120 | 1 -> 1 | 0.324 -> 0.270 |
| noise_s0 | row_6 | 43 -> 15 | 2 -> 8 | 0.098 -> 0.218 |
| noise_s0 | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.173 |
| noise_s0 | side_3 | 14 -> 5 | 5 -> 5 | 0.064 -> 0.046 |
| noise_s1 | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.154 |
| noise_s1 | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.032 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.046 |
| noise_s1 | side_3 | 31 -> 65 | 4 -> 6 | 0.062 -> 0.067 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.092 |
| noise_s2 | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.166 |
| noise_s2 | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.045 |
| noise_s2 | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.031 |
| noise_s2 | row_6 | 8 -> 14 | 4 -> 3 | 0.205 -> 0.164 |
| noise_s2 | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.037 |
| noise_s2 | side_3 | 77 -> 69 | 2 -> 4 | 0.081 -> 0.079 |
| noise_s3 | back_2 | 83 -> 0 | 1 -> 0 | 0.046 -> 0.082 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.088 |
| noise_s3 | row_1 | 0 -> 0 | 0 -> 0 | 0.110 -> 0.207 |
| noise_s3 | row_4 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.037 |
| noise_s3 | row_6 | 61 -> 3 | 4 -> 2 | 0.198 -> 0.286 |
| noise_s3 | side_3 | 51 -> 43 | 4 -> 2 | 0.090 -> 0.085 |
| noise_s4 | back_1 | 0 -> 0 | 0 -> 0 | 0.122 -> 0.025 |
| noise_s4 | back_2 | 84 -> 0 | 2 -> 0 | 0.083 -> 0.066 |
| noise_s4 | back_3 | 0 -> 0 | 0 -> 0 | 0.177 -> 0.232 |
| noise_s4 | row_1 | 0 -> 0 | 0 -> 0 | 0.352 -> 0.285 |
| noise_s4 | row_2 | 6 -> 0 | 1 -> 0 | 0.046 -> 0.035 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.135 |
| noise_s4 | row_4 | 0 -> 0 | 0 -> 0 | 0.119 -> 0.035 |
| noise_s4 | row_6 | 9 -> 7 | 6 -> 6 | 0.363 -> 0.325 |
| noise_s4 | side_1 | 140 -> 146 | 1 -> 2 | 0.202 -> 0.200 |
| noise_s4 | side_3 | 56 -> 6 | 4 -> 2 | 0.064 -> 0.086 |
| noise_s5 | back_1 | 0 -> 0 | 0 -> 0 | 0.073 -> 0.024 |
| noise_s5 | back_2 | 1 -> 0 | 2 -> 0 | 0.080 -> 0.088 |
| noise_s5 | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.137 |
| noise_s5 | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.494 |
| noise_s5 | row_2 | 5 -> 0 | 4 -> 0 | 0.069 -> 0.052 |
| noise_s5 | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.161 |
| noise_s5 | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.057 |
| noise_s5 | row_5 | 150 -> 123 | 0 -> 2 | 0.272 -> 0.274 |
| noise_s5 | row_6 | 5 -> 31 | 4 -> 4 | 0.136 -> 0.157 |
| noise_s5 | side_3 | 16 -> 65 | 4 -> 4 | 0.119 -> 0.049 |
| no_bottom_bias | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.058 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.335 |
| no_bottom_bias | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| no_bottom_bias | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.070 |
| no_bottom_bias | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.157 |
| no_bottom_bias | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.082 |
| no_bottom_bias | row_5 | 121 -> 59 | 1 -> 2 | 0.171 -> 0.160 |
| no_bottom_bias | row_6 | 44 -> 33 | 6 -> 4 | 0.383 -> 0.505 |
| no_bottom_bias | side_3 | 0 -> 36 | 0 -> 2 | 0.142 -> 0.080 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | back_3 | 0 -> 0 | 0 -> 0 | 0.088 -> 0.141 |
| identity | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| identity | row_2 | 32 -> 0 | 4 -> 0 | 0.060 -> 0.060 |
| identity | row_4 | 0 -> 0 | 0 -> 0 | 0.081 -> 0.034 |
| identity | row_5 | 99 -> 65 | 3 -> 2 | 0.210 -> 0.207 |
| identity | row_6 | 16 -> 9 | 12 -> 6 | 0.173 -> 0.167 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.049 |
| identity | side_3 | 10 -> 35 | 4 -> 2 | 0.049 -> 0.038 |
| loop | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.200 |
| loop | row_2 | 32 -> 0 | 4 -> 0 | 0.049 -> 0.054 |
| loop | row_3 | 0 -> 0 | 0 -> 0 | 0.103 -> 0.163 |
| loop | row_5 | 249 -> 65 | 3 -> 2 | 0.175 -> 0.120 |
| loop | row_6 | 16 -> 9 | 12 -> 6 | 0.114 -> 0.107 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.046 |
| loop | side_3 | 10 -> 35 | 4 -> 2 | 0.050 -> 0.023 |
| speed_1p5 | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.486 |
| speed_1p5 | row_2 | 3 -> 0 | 2 -> 0 | 0.033 -> 0.060 |
| speed_1p5 | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.096 |
| speed_1p5 | row_4 | 0 -> 0 | 0 -> 0 | 0.104 -> 0.035 |
| speed_1p5 | row_5 | 99 -> 98 | 1 -> 1 | 0.262 -> 0.304 |
| speed_1p5 | row_6 | 1 -> 3 | 2 -> 2 | 0.314 -> 0.269 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.048 |
| speed_1p5 | side_3 | 6 -> 24 | 2 -> 2 | 0.114 -> 0.058 |
| later_start_a | back_3 | 0 -> 0 | 0 -> 0 | 0.189 -> 0.155 |
| later_start_a | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| later_start_a | row_2 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.022 |
| later_start_a | row_3 | 0 -> 0 | 0 -> 0 | 0.166 -> 0.104 |
| later_start_a | row_5 | 83 -> 105 | 2 -> 0 | 0.198 -> 0.224 |
| later_start_a | row_6 | 0 -> 6 | 0 -> 4 | 0.100 -> 0.126 |
| later_start_a | side_2 | 0 -> 2 | 0 -> 1 | 0.162 -> 0.143 |
| later_start_a | side_3 | 71 -> 35 | 5 -> 1 | 0.069 -> 0.095 |
| noise_s0 | back_2 | 64 -> 0 | 1 -> 0 | 0.055 -> 0.067 |
| noise_s0 | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.168 |
| noise_s0 | row_3 | 0 -> 0 | 0 -> 0 | 0.191 -> 0.093 |
| noise_s0 | row_4 | 0 -> 0 | 0 -> 0 | 0.105 -> 0.026 |
| noise_s0 | row_5 | 135 -> 120 | 1 -> 1 | 0.324 -> 0.270 |
| noise_s0 | row_6 | 43 -> 15 | 2 -> 8 | 0.098 -> 0.218 |
| noise_s0 | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.173 |
| noise_s0 | side_3 | 14 -> 5 | 5 -> 5 | 0.064 -> 0.046 |
| noise_s1 | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.154 |
| noise_s1 | row_4 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.032 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.046 |
| noise_s1 | side_3 | 31 -> 65 | 4 -> 6 | 0.062 -> 0.067 |
| noise_s2 | back_3 | 0 -> 0 | 0 -> 0 | 0.209 -> 0.092 |
| noise_s2 | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.166 |
| noise_s2 | row_2 | 4 -> 0 | 2 -> 0 | 0.062 -> 0.045 |
| noise_s2 | row_4 | 0 -> 0 | 0 -> 0 | 0.085 -> 0.031 |
| noise_s2 | row_6 | 8 -> 14 | 4 -> 3 | 0.205 -> 0.164 |
| noise_s2 | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.037 |
| noise_s2 | side_3 | 77 -> 69 | 2 -> 4 | 0.081 -> 0.079 |
| noise_s3 | back_2 | 83 -> 0 | 1 -> 0 | 0.046 -> 0.082 |
| noise_s3 | back_3 | 0 -> 0 | 0 -> 0 | 0.215 -> 0.088 |
| noise_s3 | row_1 | 0 -> 0 | 0 -> 0 | 0.110 -> 0.207 |
| noise_s3 | row_4 | 0 -> 0 | 0 -> 0 | 0.118 -> 0.037 |
| noise_s3 | row_6 | 61 -> 3 | 4 -> 2 | 0.198 -> 0.286 |
| noise_s3 | side_3 | 51 -> 43 | 4 -> 2 | 0.090 -> 0.085 |
| noise_s4 | back_1 | 0 -> 0 | 0 -> 0 | 0.122 -> 0.025 |
| noise_s4 | back_2 | 84 -> 0 | 2 -> 0 | 0.083 -> 0.066 |
| noise_s4 | back_3 | 0 -> 0 | 0 -> 0 | 0.177 -> 0.232 |
| noise_s4 | row_1 | 0 -> 0 | 0 -> 0 | 0.352 -> 0.285 |
| noise_s4 | row_2 | 6 -> 0 | 1 -> 0 | 0.046 -> 0.035 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.135 |
| noise_s4 | row_4 | 0 -> 0 | 0 -> 0 | 0.119 -> 0.035 |
| noise_s4 | row_6 | 9 -> 7 | 6 -> 6 | 0.363 -> 0.325 |
| noise_s4 | side_1 | 140 -> 146 | 1 -> 2 | 0.202 -> 0.200 |
| noise_s4 | side_3 | 56 -> 6 | 4 -> 2 | 0.064 -> 0.086 |
| noise_s5 | back_1 | 0 -> 0 | 0 -> 0 | 0.073 -> 0.024 |
| noise_s5 | back_2 | 1 -> 0 | 2 -> 0 | 0.080 -> 0.088 |
| noise_s5 | back_3 | 0 -> 0 | 0 -> 0 | 0.099 -> 0.137 |
| noise_s5 | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.494 |
| noise_s5 | row_2 | 5 -> 0 | 4 -> 0 | 0.069 -> 0.052 |
| noise_s5 | row_3 | 0 -> 0 | 0 -> 0 | 0.128 -> 0.161 |
| noise_s5 | row_4 | 0 -> 0 | 0 -> 0 | 0.178 -> 0.057 |
| noise_s5 | row_5 | 150 -> 123 | 0 -> 2 | 0.272 -> 0.274 |
| noise_s5 | row_6 | 5 -> 31 | 4 -> 4 | 0.136 -> 0.157 |
| noise_s5 | side_3 | 16 -> 65 | 4 -> 4 | 0.119 -> 0.049 |
| no_bottom_bias | back_2 | 0 -> 0 | 0 -> 0 | 0.301 -> 0.058 |
| no_bottom_bias | back_3 | 0 -> 0 | 0 -> 0 | 0.367 -> 0.335 |
| no_bottom_bias | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.241 |
| no_bottom_bias | row_2 | 4 -> 0 | 2 -> 0 | 0.127 -> 0.070 |
| no_bottom_bias | row_3 | 0 -> 0 | 0 -> 0 | 0.046 -> 0.157 |
| no_bottom_bias | row_4 | 0 -> 0 | 0 -> 0 | 0.356 -> 0.082 |
| no_bottom_bias | row_5 | 121 -> 59 | 1 -> 2 | 0.171 -> 0.160 |
| no_bottom_bias | row_6 | 44 -> 33 | 6 -> 4 | 0.383 -> 0.505 |
| no_bottom_bias | side_3 | 0 -> 36 | 0 -> 2 | 0.142 -> 0.080 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_5 4.9-11.3 s (65), row_6 6.2-6.2 s (1), row_6 7.2-7.5 s (4), row_6 7.7-8.0 s (4), side_3 8.0-11.4 s (35). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_5 4.9-11.3 s (65), row_6 6.2-6.2 s (1), row_6 7.2-7.5 s (4), row_6 7.7-8.0 s (4), side_3 8.0-11.4 s (35). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.3-10.0 s (98), row_6 5.1-5.3 s (3), side_3 5.3-7.6 s (24). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-10.5 s (105), side_2 0.1-0.2 s (2), side_3 0.1-3.5 s (35), row_6 2.9-3.0 s (2), row_6 3.2-3.5 s (4). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.3 s (3), side_1 1.2-15.0 s (139), row_5 3.1-15.0 s (120), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.7-8.0 s (4), side_3 7.9-8.0 s (2), side_3 13.3-13.3 s (1). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_3 7.2-7.2 s (1), side_3 7.4-7.6 s (3), side_3 8.0-14.0 s (61). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_5 0.1-15.0 s (150), row_6 0.3-0.6 s (4), side_3 7.2-7.6 s (5), row_6 7.4-8.3 s (10), side_3 8.0-14.3 s (64). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 6.2-6.4 s (3), side_3 7.2-11.4 s (43). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.6 s (6), side_1 1.1-15.0 s (140), row_6 5.6-5.7 s (2), row_6 6.7-7.0 s (4), row_6 7.3-7.3 s (1), side_3 13.1-13.6 s (6). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-10.8 s (108), row_6 5.1-6.9 s (19), row_6 7.1-8.2 s (12), side_3 8.0-11.8 s (39), side_3 12.0-14.5 s (26), row_5 13.6-15.0 s (15). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_5 4.9-10.7 s (59), row_6 5.1-8.0 s (30), side_3 7.9-11.4 s (36), row_6 8.2-8.4 s (3). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [2.58, 3.13, 2.7], end [6.24, 8.92, 6.5].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 130.3 | 132.7 | 823.7 | 1578.8 | 2547.0 | 95.240 |
| loop | 292.0 | 306.1 | 977.0 | 1782.8 | 3734.7 | 235.4 |
| speed_1p5 | 81.060 | 81.420 | 740.6 | 1335.0 | 1874.9 | 54.620 |
| later_start_a | 82.530 | 82.460 | 733.0 | 1449.7 | 3619.5 | 67.320 |
| noise_s0 | 94.210 | 93.040 | 588.6 | 1247.0 | 1842.5 | 65.760 |
| noise_s1 | 82.700 | 83.100 | 500.2 | 1034.6 | 1608.2 | 70.620 |
| noise_s2 | 80.120 | 80.690 | 456.1 | 1057.8 | 1838.5 | 70.440 |
| noise_s3 | 88.920 | 88.140 | 537.0 | 1087.1 | 1553.8 | 65.840 |
| noise_s4 | 88.160 | 86.760 | 504.2 | 1125.6 | 1599.2 | 66.010 |
| noise_s5 | 83.490 | 81.760 | 510.1 | 1040.1 | 1188.4 | 67.850 |
| no_bottom_bias | 106.4 | 106.6 | 646.9 | 1304.6 | 2098.6 | 110.5 |

