# it020_obs_view_quality vs parent it001_baseline_dev11 and baseline it001_baseline_dev11

**Verdict (pre-registered criteria and guardrails): inconclusive.** The owner decides.

**Verdict under the revised rules R1 (2026-12-05, post hoc): inconclusive.** Details in the section "Revised rules" below.

**Under rule R2 (2026-12-06, post hoc): not accepted as a flag: significant harm; not a candidate for promotion to default.**

- Hypothesis: Boxes cut by the image border (slivers) and very small boxes (far objects) carry the largest errors relative to what the fit assumes, yet weigh as much as clean views; down-weighting them lowers position error (row_6 far, row_1 sliver start) and its p95.
- Expected effect: Position mean and p95 down by about 1 cm; largest on speed_1p5 and noise variants (fewer views each).
- Code: bdd0a239b327; inputs: dev; held out, not run: reversed, later_start_b
- **The definition file changed after this run** (criteria shown are the current ones).
- Settings changed vs parent: `algorithms.observation_model.name` "baseline" -> "view_quality", `algorithms.observation_model.params.cut_px` "<absent>" -> 3, `algorithms.observation_model.params.cut_scale` "<absent>" -> 3.0, `algorithms.observation_model.params.small_px` "<absent>" -> 25, `algorithms.observation_model.params.small_scale` "<absent>" -> 2.0

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| PA1 | False | In-view position mean (official) falls by at least 1 cm on the mean over the 11 dev variants. | mean over 11: 0.133 vs parent 0.141 |
| PA2 | False | All-images static position mean falls on at least 9 of 11 variants (6 of 8 scaled, rounded up). | 3 of 11 hold, 9 needed; identity 0.095 (ref 0.092); loop 0.084 (ref 0.071); speed_1p5 0.123 (ref 0.121); later_start_a 0.132 (ref 0.115); noise_s0 0.113 (ref 0.106); noise_s1 0.095 (ref 0.103); noise_s2 0.116 (ref 0.116); noise_s3 0.129 (ref 0.129); noise_s4 0.133 (ref 0.161); noise_s5 0.113 (ref 0.124); no_bottom_bias 0.197 (ref 0.187) |
| PA3 | False | Not worse on any of the six noise seeds. | noise_s0 0.113 (ref 0.106); noise_s1 0.095 (ref 0.103); noise_s2 0.116 (ref 0.116); noise_s3 0.129 (ref 0.129); noise_s4 0.133 (ref 0.161); noise_s5 0.113 (ref 0.124) |
| PA4 | True | In-view p95 not worse by more than 5 mm on the mean over variants. | mean over 11: 0.363 vs parent 0.385 |
| PA5 | False | No object gains more than 5 cm of mean position error or 10 wrong-yaw images on any variant. | identity/row_1 yaw +0 pos +0.221; identity/row_5 yaw +22 pos -0.049; identity/side_3 yaw +44 pos +0.007; loop/row_1 yaw +0 pos +0.189; loop/row_5 yaw +22 pos -0.037; loop/side_3 yaw +44 pos +0.016; speed_1p5/row_1 yaw +0 pos +0.328; speed_1p5/side_3 yaw +29 pos -0.025; later_start_a/row_1 yaw +0 pos +0.221; later_start_a/side_3 yaw +22 pos +0.056; noise_s0/row_1 yaw +0 pos +0.148; noise_s0/side_1 yaw +132 pos +0.183; noise_s0/side_3 yaw +39 pos -0.012; noise_s1/row_1 yaw +0 pos +0.068; noise_s1/side_3 yaw +53 pos +0.034; noise_s2/row_1 yaw +0 pos +0.222; noise_s3/row_1 yaw +0 pos +0.229; noise_s3/side_3 yaw +24 pos +0.043; noise_s5/row_1 yaw +0 pos +0.094; noise_s5/side_3 yaw +11 pos -0.029; no_bottom_bias/row_1 yaw +0 pos +0.221 |
| PA6 | True | Wrong-yaw share not worse by more than 0.01 on the mean over variants. | mean over 11: 0.186 vs parent 0.182 |

## Rejection criteria

| id | holds | criterion | values |
|---|---|---|---|
| PR1 | False | In-view position mean worse by more than 1.5 cm (the baseline's seed spread) on any variant. | identity 0.106 (ref 0.113); loop 0.098 (ref 0.097); speed_1p5 0.130 (ref 0.140); later_start_a 0.120 (ref 0.111); noise_s0 0.119 (ref 0.134); noise_s1 0.114 (ref 0.129); noise_s2 0.133 (ref 0.144); noise_s3 0.135 (ref 0.148); noise_s4 0.161 (ref 0.177); noise_s5 0.122 (ref 0.136); no_bottom_bias 0.225 (ref 0.223) |
| PR2 | False | Wrong-yaw share worse by more than 0.02 on the mean over variants. | mean over 11: 0.186 vs parent 0.182 |

## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance

| vs | variant | metric | before | after | excepted |
|---|---|---|---|---|---|
| parent | identity | off_dup | 0 | 1 |  |
| parent | identity | af_static_dup | 1 | 4 |  |
| parent | identity | off_mem_pos_mean | 0.055 | 0.086 |  |
| parent | loop | off_dup | 0 | 1 |  |
| parent | loop | af_static_dup | 1 | 4 |  |
| parent | loop | off_mem_pos_mean | 0.045 | 0.084 |  |
| parent | speed_1p5 | off_mem_pos_mean | 0.083 | 0.116 |  |
| parent | later_start_a | off_dup | 0 | 1 |  |
| parent | later_start_a | af_static_dup | 1 | 4 |  |
| parent | later_start_a | off_mem_pos_mean | 0.127 | 0.168 |  |
| parent | noise_s0 | off_dup | 0 | 1 |  |
| parent | noise_s0 | af_static_dup | 1 | 2 |  |
| parent | noise_s0 | off_mem_pos_mean | 0.067 | 0.135 |  |
| parent | noise_s0 | af_id_switches | 0 | 2 |  |
| parent | noise_s1 | off_mem_pos_mean | 0.057 | 0.069 |  |
| parent | noise_s2 | off_mem_pos_mean | 0.074 | 0.105 |  |
| parent | noise_s3 | off_dup | 0 | 1 |  |
| parent | noise_s3 | af_static_dup | 1 | 2 |  |
| parent | noise_s3 | off_mem_pos_mean | 0.104 | 0.139 |  |
| parent | noise_s3 | af_id_switches | 1 | 3 |  |
| parent | noise_s5 | off_dup | 0 | 1 |  |
| parent | noise_s5 | af_static_dup | 1 | 2 |  |
| parent | noise_s5 | af_id_switches | 0 | 2 |  |
| parent | no_bottom_bias | off_dup | 0 | 1 |  |
| parent | no_bottom_bias | af_static_dup | 1 | 4 |  |
| parent | no_bottom_bias | off_mem_pos_mean | 0.086 | 0.116 |  |
| baseline | identity | off_dup | 0 | 1 |  |
| baseline | identity | af_static_dup | 1 | 4 |  |
| baseline | identity | off_mem_pos_mean | 0.055 | 0.086 |  |
| baseline | loop | off_dup | 0 | 1 |  |
| baseline | loop | af_static_dup | 1 | 4 |  |
| baseline | loop | off_mem_pos_mean | 0.045 | 0.084 |  |
| baseline | speed_1p5 | off_mem_pos_mean | 0.083 | 0.116 |  |
| baseline | later_start_a | off_dup | 0 | 1 |  |
| baseline | later_start_a | af_static_dup | 1 | 4 |  |
| baseline | later_start_a | off_mem_pos_mean | 0.127 | 0.168 |  |
| baseline | noise_s0 | off_dup | 0 | 1 |  |
| baseline | noise_s0 | af_static_dup | 1 | 2 |  |
| baseline | noise_s0 | off_mem_pos_mean | 0.067 | 0.135 |  |
| baseline | noise_s0 | af_id_switches | 0 | 2 |  |
| baseline | noise_s1 | off_mem_pos_mean | 0.057 | 0.069 |  |
| baseline | noise_s2 | off_mem_pos_mean | 0.074 | 0.105 |  |
| baseline | noise_s3 | off_dup | 0 | 1 |  |
| baseline | noise_s3 | af_static_dup | 1 | 2 |  |
| baseline | noise_s3 | off_mem_pos_mean | 0.104 | 0.139 |  |
| baseline | noise_s3 | af_id_switches | 1 | 3 |  |
| baseline | noise_s5 | off_dup | 0 | 1 |  |
| baseline | noise_s5 | af_static_dup | 1 | 2 |  |
| baseline | noise_s5 | af_id_switches | 0 | 2 |  |
| baseline | no_bottom_bias | off_dup | 0 | 1 |  |
| baseline | no_bottom_bias | af_static_dup | 1 | 4 |  |
| baseline | no_bottom_bias | off_mem_pos_mean | 0.086 | 0.116 |  |

## Rule R2 (2026-12-06): accepted as a flag, promoted to default

**Level 1, opt-in flag: not accepted as a flag: significant harm.**
**Level 2, default: not a candidate for promotion** (the owner decides; the default settings stay the baseline's until then).

**Post hoc.** R2 was written on 2026-12-06, after this run and with its results known.

Against `it001_baseline_dev11`, differences per variant. Run time does not count (not a real-time run).

| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |
|---|---|---|---|---|---|
| off_pos_mean (lower) | -0.007855 | 8 / 3 / 0 | 0.227 | -0.01223 .. -0.002827 | no |
| af_pos_mean (lower) | +0.0004818 | 3 / 8 / 0 | 0.227 | -0.00691 .. +0.007018 | no |
| af_yaw45_share (lower) | +0.003564 | 4 / 7 / 0 | 0.549 | -0.03383 .. +0.03333 | no |
| af_person_images_extra (lower) | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

Significant gains: none.

Significant harms: 
- guardrail off_spurious (systematic): mean +0.6364, median +1; better on 0, worse on 7, equal on 4 of 11 (sign test p = 0.016); 95% interval of the mean +0.3636 .. +0.9091
- guardrail af_static_spurious (systematic): mean +1.364, median +1; better on 0, worse on 7, equal on 4 of 11 (sign test p = 0.016); 95% interval of the mean +0.6364 .. +2.182
- guardrail off_mem_pos_mean (systematic): mean +0.02417, median +0.0316; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +0.005227 .. +0.03937
- guardrail af_id_switches (one variant beyond tolerance: noise_s0 noise_s3 noise_s5): mean +0.5455, median +0; better on 0, worse on 3, equal on 8 of 11 (sign test p = 0.250); 95% interval of the mean +0 .. +1.091
- object side_3 yaw_over_45deg: mean +19.64, median +24; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +1.27 .. +34.55
- object row_1 pos_mean: mean +0.1739, median +0.2212; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +0.117 .. +0.2267

| promotion checklist | met |
|---|---|
| accepted as a flag | **no** |
| no primary metric worse on the mean | **no** |
| no object worse on its mean beyond the limits | **no** |
| the gain does not rest on one object | yes |
| run time judged (real-time run) | **no** |

Objects worse on their mean beyond the limits: side_3 yaw_over_45deg +19.6 (limit 10); row_1 pos_mean +0.174 (limit 0.05).

## Revised rules R1 (2026-12-05): paired statistics and tolerances

**Verdict under R1: inconclusive.** Pre-registered verdict: inconclusive.

**Post hoc.** R1 was written on 2026-12-05, after this run and with its results known. This is a re-judgement under changed rules, not a pre-registered pass.

Run-time criteria: not applied (not a real-time run). Differences are iteration - parent per variant. The variants re-use one scene and are not independent; p-values and intervals describe consistency over them, nothing more.

### Acceptance criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| PA1 | False | False | gain | mean -0.007855, median -0.0107; better on 8, worse on 3, equal on 0 of 11 (sign test p = 0.227); 95% interval of the mean -0.01223 .. -0.002827; pre-registered effect size -0.01 on the mean not reached |
| PA2 | False | False | unchanged | as pre-registered |
| PA3 | False | True | each-in-spread | worst noise_s0 +0.007; seed range of parent 0.0581; limit on one variant 0.0581; mean worsening -0.006617 (limit 0) |
| PA4 | True | True | unchanged | as pre-registered |
| PA5 | False | False | objects | side_3 yaw_over_45deg: mean +19.64, median +24; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +1.27 .. +34.55; row_1 pos_mean: mean +0.1739, median +0.2212; better on 1, worse on 10, equal on 0 of 11 (sign test p = 0.012); 95% interval of the mean +0.117 .. +0.2267 (23 object-variant pairs beyond the limit on one variant, not blocking) |
| PA6 | True | True | unchanged | as pre-registered |

### Rejection criteria

| id | pre-registered | R1 | read as | values under R1 |
|---|---|---|---|---|
| PR1 | False | False | any-beyond-spread | worst later_start_a +0.0095; seed range of parent 0.0475; fires at 0.0475: no variant |
| PR2 | False | False | unchanged | as pre-registered |

### Guardrails with tolerances

| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | better / worse / equal | sign p | breach |
|---|---|---|---|---|---|---|---|
| parent | off_spurious | 1 (1, 1) | identity +1 | +7 | 0 / 7 / 4 | 0.016 | **systematic** |
| parent | af_static_spurious | 5 (5, 1) | identity +3 | +15 | 0 / 7 / 4 | 0.016 | **systematic** |
| parent | off_mem_pos_mean | 0.095 (0.010, 0.095) | noise_s0 +0.0681 | +0.2659 | 1 / 10 / 0 | 0.012 | **systematic** |
| parent | af_id_switches | 1 (1, 1) | noise_s0 +2 | +6 | 0 / 3 / 8 | 0.250 | **one variant: noise_s0 noise_s3 noise_s5** |

"Worst variant" and "sum" are worsenings (positive = worse than the reference).

### Paired differences per variant (iteration - parent)

| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | seed range of the parent |
|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower), all variants | 11 | -0.007855 | -0.0107 | 8 / 3 / 0 | 0.227 | -0.01223 .. -0.002827 |  | 0.048 |
| off_pos_mean, noise seeds only | 6 | -0.01383 | -0.01435 | 6 / 0 / 0 | 0.031 | -0.01518 .. -0.0123 | gain | |
| off_pos_p95 (lower), all variants | 11 | -0.02158 | -0.0139 | 8 / 2 / 1 | 0.109 | -0.04012 .. -0.005927 |  | 0.237 |
| off_pos_p95, noise seeds only | 6 | -0.03668 | -0.026 | 5 / 1 / 0 | 0.219 | -0.06158 .. -0.01303 |  | |
| af_pos_mean (lower), all variants | 11 | +0.0004818 | +0.0019 | 3 / 8 / 0 | 0.227 | -0.00691 .. +0.007018 |  | 0.058 |
| af_pos_mean, noise seeds only | 6 | -0.006617 | -0.00395 | 3 / 3 / 0 | 1.000 | -0.01613 .. +0.0017 |  | |
| af_pos_p95 (lower), all variants | 11 | -0.02294 | -0.0272 | 8 / 3 / 0 | 0.227 | -0.05283 .. +0.007918 |  | 0.129 |
| af_pos_p95, noise seeds only | 6 | -0.05097 | -0.0377 | 5 / 1 / 0 | 0.219 | -0.08347 .. -0.02127 |  | |
| off_yaw_mean (lower), all variants | 11 | -0.0056 | +0.0026 | 5 / 6 / 0 | 1.000 | -0.01889 .. +0.005409 |  | 0.156 |
| off_yaw_mean, noise seeds only | 6 | -0.009817 | -0.00315 | 3 / 3 / 0 | 1.000 | -0.0327 .. +0.008483 |  | |
| af_yaw45_share (lower), all variants | 11 | +0.003564 | +0.0096 | 4 / 7 / 0 | 0.549 | -0.03383 .. +0.03333 |  | 0.228 |
| af_yaw45_share, noise seeds only | 6 | -0.0099 | -0.00745 | 4 / 2 / 0 | 0.688 | -0.07502 .. +0.04425 |  | |
| af_wrong_yaw_images (lower), all variants | 11 | +5.545 | +13 | 4 / 7 / 0 | 0.549 | -44.55 .. +45.36 |  | 304 |
| af_wrong_yaw_images, noise seeds only | 6 | -13 | -10 | 4 / 2 / 0 | 0.688 | -100.2 .. +59.67 |  | |
| af_wrong_yaw_longest (lower), all variants | 11 | +3 | +0 | 4 / 4 / 3 | 1.000 | -17.09 .. +28.18 |  | 15 |
| af_wrong_yaw_longest, noise seeds only | 6 | -20 | -23.5 | 4 / 1 / 1 | 0.375 | -33.5 .. -5.333 |  | |
| af_yaw_flips (lower), all variants | 11 | +0 | +0 | 5 / 5 / 1 | 1.000 | -1.545 .. +1.545 |  | 9 |
| af_yaw_flips, noise seeds only | 6 | +0.5 | +1.5 | 2 / 4 / 0 | 0.688 | -1.5 .. +2.5 |  | |
| af_person_images_extra (lower), all variants | 11 | +0 | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 |  | 7 |
| af_person_images_extra, noise seeds only | 6 | +0 | +0 | 0 / 0 / 6 | 1.000 | +0 .. +0 |  | |

"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and either test says so.

### Paired differences per object and variant: wrong-yaw images

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| row_2 | 11 | -1.364 | +0 | 4 / 4 / 3 | 1.000 | -7.091 .. +3.545 |  | +0.6333 (-4.118 .. +4.462) |
| row_5 | 11 | -11.36 | -7 | 6 / 2 / 3 | 0.289 | -25.09 .. +2.273 |  | +1.55 (-3.223 .. +5.661) |
| row_6 | 11 | +0.8182 | +0 | 0 / 4 / 7 | 0.125 | +0.09091 .. +1.818 | harm | +0.4333 (-4.142 .. +4.109) |
| side_1 | 10 | -2.4 | -1 | 6 / 1 / 3 | 0.125 | -43.4 .. +37.9 |  | +0.7025 (-1.124 .. +2.438) |
| side_3 | 11 | +19.64 | +24 | 1 / 10 / 0 | 0.012 | +1.27 .. +34.55 | harm | -1.292 (-4.353 .. +1.417) |

Pooled over 131 object-variant pairs: mean +0.4656, 95% interval -3.74 .. +3.808 (whole variants resampled); better on 17, worse on 21, equal on 93 pairs. Objects better on the mean: row_2, row_5, side_1; worse: row_6, side_3. 

### Paired differences per object and variant: position mean, m

| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | verdict | pooled mean without this object |
|---|---|---|---|---|---|---|---|---|
| back_1 | 11 | -0.0005 | -0.0035 | 6 / 5 / 0 | 1.000 | -0.008609 .. +0.007345 |  | +0.009609 (-0.0003106 .. +0.01794) |
| back_2 | 11 | -0.001564 | +0 | 5 / 0 / 6 | 0.062 | -0.003982 .. -0.0002 |  | +0.009707 (+0.000183 .. +0.01773) |
| back_3 | 11 | -0.004464 | +0.0026 | 5 / 6 / 0 | 1.000 | -0.01303 .. +0.002627 |  | +0.009972 (+0.0007215 .. +0.0178) |
| row_1 | 11 | +0.1739 | +0.2212 | 1 / 10 / 0 | 0.012 | +0.117 .. +0.2267 | harm | -0.006378 (-0.0115 .. -0.00162) |
| row_2 | 11 | +0.003582 | +0.0095 | 5 / 6 / 0 | 1.000 | -0.01023 .. +0.01768 |  | +0.009235 (-0.0008503 .. +0.01786) |
| row_3 | 11 | -0.01129 | -0.0086 | 9 / 2 / 0 | 0.065 | -0.01865 .. -0.004672 |  | +0.0106 (+0.001533 .. +0.0183) |
| row_4 | 11 | -0.002955 | -0.0048 | 8 / 3 / 0 | 0.227 | -0.005718 .. +5.455e-05 |  | +0.009834 (+0.0003833 .. +0.01782) |
| row_5 | 11 | -0.07781 | -0.0991 | 10 / 1 / 0 | 0.012 | -0.1045 .. -0.04786 | gain | +0.0167 (+0.007896 .. +0.02361) |
| row_6 | 11 | -0.009709 | -0.0043 | 7 / 4 / 0 | 0.549 | -0.02267 .. +0.002782 |  | +0.01045 (+0.000781 .. +0.01819) |
| side_1 | 10 | +0.02265 | +0.0239 | 1 / 9 / 0 | 0.021 | -0.02485 .. +0.0692 | harm | +0.007612 (+0.0002223 .. +0.01471) |
| side_2 | 11 | +0.003164 | +0.005 | 3 / 8 / 0 | 0.227 | -0.0001091 .. +0.006291 |  | +0.009273 (-0.0002879 .. +0.0174) |
| side_3 | 11 | +0.01138 | +0.0155 | 4 / 7 / 0 | 0.549 | -0.004409 .. +0.027 |  | +0.00852 (-0.0006803 .. +0.01621) |

Pooled over 131 object-variant pairs: mean +0.00876, 95% interval -3.394e-05 .. +0.01617 (whole variants resampled); better on 64, worse on 61, equal on 6 pairs. Objects better on the mean: back_1, back_2, back_3, row_3, row_4, row_5, row_6; worse: row_1, row_2, side_1, side_2, side_3. 

### What still argues against it (R1 does not block on these)

- PA1: no consistent gain (mean -0.007855, median -0.0107; better on 8, worse on 3, equal on 0 of 11 (sign test p = 0.227); 95% interval of the mean -0.01223 .. -0.002827; pre-registered effect size -0.01 on the mean not reached)
- yaw_over_45deg: worse on the mean over variants for side_3 (+19.6; worse on 10, better on 1 variants), row_6 (+0.818; worse on 4, better on 0 variants)
- pos_mean: worse on the mean over variants for row_1 (+0.174; worse on 10, better on 1 variants), side_1 (+0.0227; worse on 9, better on 1 variants), side_3 (+0.0114; worse on 7, better on 4 variants), row_2 (+0.00358; worse on 6, better on 5 variants), side_2 (+0.00316; worse on 8, better on 3 variants)

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.106 (-0.007 / -0.007) | 0.316 (-0.014 / -0.014) | 0.249 (+0.010 / +0.010) | 0.095 (+0.003 / +0.003) | 0.151 (+0.034 / +0.034) | 23 (-2 / -2) | 121 (+41 / +41) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 88.980 (-6.260 / -6.260) |
| loop | 0.098 (+0.000 / +0.000) | 0.304 (-0.012 / -0.012) | 0.232 (-0.020 / -0.020) | 0.084 (+0.013 / +0.013) | 0.131 (+0.017 / +0.017) | 23 (-2 / -2) | 271 (+102 / +102) | 17 (= / =) | 6 (= / =) | 12 (= / =) | 6 (= / =) | 0 (= / =) | 227.3 (-8.150 / -8.150) |
| speed_1p5 | 0.130 (-0.009 / -0.009) | 0.434 (= / =) | 0.278 (-0.003 / -0.003) | 0.123 (+0.002 / +0.002) | 0.159 (+0.034 / +0.034) | 9 (= / =) | 99 (= / =) | 8 (= / =) | 2 (= / =) | 1 (= / =) | 7 (= / =) | 0 (= / =) | 55.230 (+0.610 / +0.610) |
| later_start_a | 0.120 (+0.009 / +0.009) | 0.304 (+0.016 / +0.016) | 0.288 (+0.008 / +0.008) | 0.132 (+0.017 / +0.017) | 0.187 (+0.004 / +0.004) | 4 (-3 / -3) | 73 (+10 / +10) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 8 (= / =) | 0 (= / =) | 58.440 (-8.880 / -8.880) |
| noise_s0 | 0.119 (-0.015 / -0.015) | 0.296 (-0.082 / -0.082) | 0.373 (-0.026 / -0.026) | 0.113 (+0.007 / +0.007) | 0.291 (+0.093 / +0.093) | 15 (+1 / +1) | 139 (+4 / +4) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 8 (= / =) | 2 (+2 / +2) | 69.310 (+3.550 / +3.550) |
| noise_s1 | 0.114 (-0.015 / -0.015) | 0.288 (-0.073 / -0.073) | 0.312 (+0.016 / +0.016) | 0.095 (-0.008 / -0.008) | 0.169 (+0.031 / +0.031) | 8 (+3 / +3) | 113 (-37 / -37) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 11 (= / =) | 0 (= / =) | 67.250 (-3.370 / -3.370) |
| noise_s2 | 0.133 (-0.011 / -0.011) | 0.352 (-0.031 / -0.031) | 0.329 (+0.013 / +0.013) | 0.116 (+0.000 / +0.000) | 0.178 (-0.004 / -0.004) | 7 (-3 / -3) | 150 (= / =) | 0 (= / =) | 0 (= / =) | 1 (= / =) | 12 (= / =) | 0 (= / =) | 68.720 (-1.720 / -1.720) |
| noise_s3 | 0.135 (-0.012 / -0.012) | 0.345 (-0.021 / -0.021) | 0.458 (+0.011 / +0.011) | 0.129 (+0.000 / +0.000) | 0.344 (-0.015 / -0.015) | 13 (+3 / +3) | 137 (-12 / -12) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 14 (= / =) | 3 (+2 / +2) | 70.170 (+4.330 / +4.330) |
| noise_s4 | 0.161 (-0.016 / -0.016) | 0.571 (+0.007 / +0.007) | 0.360 (-0.055 / -0.055) | 0.133 (-0.028 / -0.028) | 0.179 (-0.154 / -0.154) | 11 (-3 / -3) | 115 (-35 / -35) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 15 (= / =) | 1 (= / =) | 65.790 (-0.220 / -0.220) |
| noise_s5 | 0.122 (-0.014 / -0.014) | 0.307 (-0.020 / -0.020) | 0.274 (-0.017 / -0.017) | 0.113 (-0.011 / -0.011) | 0.120 (-0.011 / -0.011) | 16 (+2 / +2) | 110 (-40 / -40) | 0 (= / =) | 0 (= / =) | 0 (= / =) | 12 (= / =) | 2 (+2 / +2) | 62.460 (-5.390 / -5.390) |
| no_bottom_bias | 0.225 (+0.003 / +0.003) | 0.477 (-0.008 / -0.008) | 0.314 (+0.003 / +0.003) | 0.197 (+0.010 / +0.010) | 0.135 (+0.010 / +0.010) | 13 (+4 / +4) | 121 (= / =) | 7 (= / =) | 1 (= / =) | 0 (= / =) | 6 (= / =) | 0 (= / =) | 79.460 (-31.000 / -31.000) |

Seed spread of the baseline over its 6 noise seeds (max - min), a rough noise band: off_pos_mean 0.048, off_pos_p95 0.237, off_yaw_mean 0.156, af_pos_mean 0.058, af_yaw45_share 0.228, af_yaw_flips 9, af_wrong_yaw_longest 15, af_person_images_extra 7, off_fp 1, af_static_fp 1, af_static_missed 7, af_id_switches 1, time_official_s 4.860

## Accuracy worse than parent (any amount)

- identity: off_yaw_mean 0.239 -> 0.249
- identity: af_pos_mean 0.092 -> 0.095
- identity: af_yaw45_share 0.117 -> 0.151
- identity: af_wrong_yaw_longest 80 -> 121
- loop: off_pos_mean 0.097 -> 0.098
- loop: af_pos_mean 0.071 -> 0.084
- loop: af_yaw45_share 0.114 -> 0.131
- loop: af_wrong_yaw_longest 169 -> 271
- speed_1p5: af_pos_mean 0.121 -> 0.123
- speed_1p5: af_yaw45_share 0.124 -> 0.159
- later_start_a: off_pos_mean 0.111 -> 0.120
- later_start_a: off_pos_p95 0.288 -> 0.304
- later_start_a: off_yaw_mean 0.280 -> 0.288
- later_start_a: af_pos_mean 0.115 -> 0.132
- later_start_a: af_yaw45_share 0.183 -> 0.187
- later_start_a: af_wrong_yaw_longest 63 -> 73
- noise_s0: af_pos_mean 0.106 -> 0.113
- noise_s0: af_yaw45_share 0.198 -> 0.291
- noise_s0: af_yaw_flips 14 -> 15
- noise_s0: af_wrong_yaw_longest 135 -> 139
- noise_s1: off_yaw_mean 0.296 -> 0.312
- noise_s1: af_yaw45_share 0.138 -> 0.169
- noise_s1: af_yaw_flips 5 -> 8
- noise_s2: off_yaw_mean 0.317 -> 0.329
- noise_s2: af_pos_mean 0.116 -> 0.116
- noise_s3: off_yaw_mean 0.447 -> 0.458
- noise_s3: af_pos_mean 0.129 -> 0.129
- noise_s3: af_yaw_flips 10 -> 13
- noise_s4: off_pos_p95 0.564 -> 0.571
- noise_s5: af_yaw_flips 14 -> 16
- no_bottom_bias: off_pos_mean 0.223 -> 0.225
- no_bottom_bias: off_yaw_mean 0.312 -> 0.314
- no_bottom_bias: af_pos_mean 0.187 -> 0.197
- no_bottom_bias: af_yaw45_share 0.125 -> 0.135
- no_bottom_bias: af_yaw_flips 9 -> 13

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| identity | row_2 | 32 -> 13 | 4 -> 6 | 0.060 -> 0.034 |
| identity | row_5 | 99 -> 121 | 3 -> 1 | 0.210 -> 0.161 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.076 |
| identity | side_3 | 10 -> 54 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.230 |
| loop | row_2 | 32 -> 13 | 4 -> 6 | 0.049 -> 0.024 |
| loop | row_5 | 249 -> 271 | 3 -> 1 | 0.175 -> 0.138 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.072 |
| loop | side_3 | 10 -> 54 | 4 -> 4 | 0.050 -> 0.066 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.064 |
| speed_1p5 | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.500 |
| speed_1p5 | row_2 | 3 -> 8 | 2 -> 2 | 0.033 -> 0.047 |
| speed_1p5 | row_5 | 99 -> 99 | 1 -> 1 | 0.262 -> 0.186 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.082 |
| speed_1p5 | side_3 | 6 -> 35 | 2 -> 4 | 0.114 -> 0.089 |
| later_start_a | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| later_start_a | row_5 | 83 -> 64 | 2 -> 1 | 0.198 -> 0.172 |
| later_start_a | side_3 | 71 -> 93 | 5 -> 3 | 0.069 -> 0.125 |
| noise_s0 | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.241 |
| noise_s0 | row_2 | 4 -> 3 | 2 -> 2 | 0.024 -> 0.057 |
| noise_s0 | row_5 | 135 -> 91 | 1 -> 2 | 0.324 -> 0.186 |
| noise_s0 | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.243 |
| noise_s0 | side_3 | 14 -> 53 | 5 -> 7 | 0.064 -> 0.052 |
| noise_s1 | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.144 |
| noise_s1 | row_5 | 150 -> 143 | 0 -> 2 | 0.337 -> 0.217 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.117 -> 0.069 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.061 |
| noise_s1 | side_3 | 31 -> 84 | 4 -> 4 | 0.062 -> 0.095 |
| noise_s2 | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.271 |
| noise_s2 | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.199 |
| noise_s2 | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.095 |
| noise_s2 | side_3 | 77 -> 79 | 2 -> 1 | 0.081 -> 0.098 |
| noise_s3 | row_1 | 0 -> 0 | 0 -> 0 | 0.110 -> 0.339 |
| noise_s3 | row_5 | 149 -> 103 | 0 -> 3 | 0.283 -> 0.183 |
| noise_s3 | row_6 | 61 -> 63 | 4 -> 4 | 0.198 -> 0.156 |
| noise_s3 | side_1 | 137 -> 137 | 1 -> 1 | 0.153 -> 0.190 |
| noise_s3 | side_3 | 51 -> 75 | 4 -> 4 | 0.090 -> 0.133 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.145 |
| noise_s4 | row_5 | 150 -> 137 | 0 -> 2 | 0.293 -> 0.189 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.066 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.529 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 3 | 0.069 -> 0.113 |
| noise_s5 | row_5 | 150 -> 110 | 0 -> 1 | 0.272 -> 0.163 |
| noise_s5 | row_6 | 5 -> 10 | 4 -> 6 | 0.136 -> 0.120 |
| noise_s5 | side_3 | 16 -> 27 | 4 -> 4 | 0.119 -> 0.090 |
| no_bottom_bias | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| no_bottom_bias | row_2 | 4 -> 13 | 2 -> 4 | 0.127 -> 0.107 |
| no_bottom_bias | side_3 | 0 -> 4 | 0 -> 2 | 0.142 -> 0.169 |

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

| variant | object | images yaw > 45 deg | yaw flips | position mean m |
|---|---|---|---|---|
| identity | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| identity | row_2 | 32 -> 13 | 4 -> 6 | 0.060 -> 0.034 |
| identity | row_5 | 99 -> 121 | 3 -> 1 | 0.210 -> 0.161 |
| identity | side_1 | 1 -> 0 | 2 -> 0 | 0.044 -> 0.076 |
| identity | side_3 | 10 -> 54 | 4 -> 4 | 0.049 -> 0.056 |
| loop | row_1 | 0 -> 0 | 0 -> 0 | 0.041 -> 0.230 |
| loop | row_2 | 32 -> 13 | 4 -> 6 | 0.049 -> 0.024 |
| loop | row_5 | 249 -> 271 | 3 -> 1 | 0.175 -> 0.138 |
| loop | side_1 | 1 -> 0 | 2 -> 0 | 0.039 -> 0.072 |
| loop | side_3 | 10 -> 54 | 4 -> 4 | 0.050 -> 0.066 |
| speed_1p5 | back_3 | 0 -> 0 | 0 -> 0 | 0.101 -> 0.064 |
| speed_1p5 | row_1 | 0 -> 0 | 0 -> 0 | 0.173 -> 0.500 |
| speed_1p5 | row_2 | 3 -> 8 | 2 -> 2 | 0.033 -> 0.047 |
| speed_1p5 | row_5 | 99 -> 99 | 1 -> 1 | 0.262 -> 0.186 |
| speed_1p5 | side_1 | 3 -> 0 | 2 -> 0 | 0.070 -> 0.082 |
| speed_1p5 | side_3 | 6 -> 35 | 2 -> 4 | 0.114 -> 0.089 |
| later_start_a | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| later_start_a | row_5 | 83 -> 64 | 2 -> 1 | 0.198 -> 0.172 |
| later_start_a | side_3 | 71 -> 93 | 5 -> 3 | 0.069 -> 0.125 |
| noise_s0 | row_1 | 0 -> 0 | 0 -> 0 | 0.094 -> 0.241 |
| noise_s0 | row_2 | 4 -> 3 | 2 -> 2 | 0.024 -> 0.057 |
| noise_s0 | row_5 | 135 -> 91 | 1 -> 2 | 0.324 -> 0.186 |
| noise_s0 | side_1 | 7 -> 139 | 3 -> 1 | 0.060 -> 0.243 |
| noise_s0 | side_3 | 14 -> 53 | 5 -> 7 | 0.064 -> 0.052 |
| noise_s1 | row_1 | 0 -> 0 | 0 -> 0 | 0.077 -> 0.144 |
| noise_s1 | row_5 | 150 -> 143 | 0 -> 2 | 0.337 -> 0.217 |
| noise_s1 | row_6 | 0 -> 1 | 0 -> 2 | 0.117 -> 0.069 |
| noise_s1 | side_1 | 5 -> 0 | 1 -> 0 | 0.046 -> 0.061 |
| noise_s1 | side_3 | 31 -> 84 | 4 -> 4 | 0.062 -> 0.095 |
| noise_s2 | row_1 | 0 -> 0 | 0 -> 0 | 0.049 -> 0.271 |
| noise_s2 | row_5 | 150 -> 150 | 0 -> 0 | 0.319 -> 0.199 |
| noise_s2 | side_1 | 6 -> 0 | 2 -> 0 | 0.053 -> 0.095 |
| noise_s2 | side_3 | 77 -> 79 | 2 -> 1 | 0.081 -> 0.098 |
| noise_s3 | row_1 | 0 -> 0 | 0 -> 0 | 0.110 -> 0.339 |
| noise_s3 | row_5 | 149 -> 103 | 0 -> 3 | 0.283 -> 0.183 |
| noise_s3 | row_6 | 61 -> 63 | 4 -> 4 | 0.198 -> 0.156 |
| noise_s3 | side_1 | 137 -> 137 | 1 -> 1 | 0.153 -> 0.190 |
| noise_s3 | side_3 | 51 -> 75 | 4 -> 4 | 0.090 -> 0.133 |
| noise_s4 | row_3 | 0 -> 0 | 0 -> 0 | 0.180 -> 0.145 |
| noise_s4 | row_5 | 150 -> 137 | 0 -> 2 | 0.293 -> 0.189 |
| noise_s4 | side_1 | 140 -> 0 | 1 -> 0 | 0.202 -> 0.066 |
| noise_s4 | side_3 | 56 -> 0 | 4 -> 0 | 0.064 -> 0.055 |
| noise_s5 | row_1 | 0 -> 0 | 0 -> 0 | 0.435 -> 0.529 |
| noise_s5 | row_2 | 5 -> 14 | 4 -> 3 | 0.069 -> 0.113 |
| noise_s5 | row_5 | 150 -> 110 | 0 -> 1 | 0.272 -> 0.163 |
| noise_s5 | row_6 | 5 -> 10 | 4 -> 6 | 0.136 -> 0.120 |
| noise_s5 | side_3 | 16 -> 27 | 4 -> 4 | 0.119 -> 0.090 |
| no_bottom_bias | row_1 | 0 -> 0 | 0 -> 0 | 0.106 -> 0.327 |
| no_bottom_bias | row_2 | 4 -> 13 | 2 -> 4 | 0.127 -> 0.107 |
| no_bottom_bias | side_3 | 0 -> 4 | 0 -> 2 | 0.142 -> 0.169 |

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.2 s (2), row_2 0.4-0.4 s (1), row_5 3.0-15.0 s (121), row_2 4.9-5.8 s (10), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), side_3 7.2-11.4 s (43), row_6 7.4-7.5 s (2), row_6 7.7-7.8 s (2), side_3 12.7-13.7 s (11). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.2 s (2), row_2 0.4-0.4 s (1), row_5 3.0-30.0 s (271), row_2 4.9-5.8 s (10), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), side_3 7.2-11.4 s (43), row_6 7.4-7.5 s (2), row_6 7.7-7.8 s (2), side_3 12.7-13.7 s (11). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), row_2 3.2-3.9 s (8), row_6 4.1-4.1 s (1), side_3 4.8-7.6 s (29), side_3 8.4-8.9 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.4 s (64), side_3 0.1-2.0 s (20), side_3 2.2-9.4 s (73). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.3 s (3), side_1 1.2-15.0 s (139), row_5 1.6-10.6 s (91), row_6 4.1-8.3 s (43), side_3 5.2-5.2 s (1), side_3 7.9-11.7 s (39), back_2 8.7-15.0 s (64), side_3 12.9-13.9 s (11). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-11.3 s (113), row_6 6.2-6.2 s (1), side_3 6.3-14.3 s (81), row_5 12.1-15.0 s (30), side_3 14.5-14.7 s (3). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.2 s (2), row_5 0.1-15.0 s (150), row_6 6.2-6.2 s (1), side_3 7.2-15.0 s (79), row_6 7.7-8.4 s (8). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-10.0 s (99), side_1 1.4-15.0 s (137), row_6 4.4-10.5 s (62), side_3 6.3-11.8 s (56), back_2 6.8-15.0 s (83), row_5 10.2-10.5 s (4), row_6 10.8-10.8 s (1), side_3 12.7-14.5 s (19). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-11.5 s (115), back_2 3.0-11.3 s (84), row_2 5.0-5.8 s (9), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), row_5 12.9-15.0 s (22). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-11.0 s (110), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.9 s (12), row_6 5.3-5.7 s (5), row_6 6.1-6.3 s (3), side_3 7.5-7.9 s (5), row_6 7.7-7.8 s (2), side_3 11.8-13.9 s (22). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.2 s (2), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_2 4.8-5.8 s (11), row_6 8.2-8.3 s (2), side_3 13.1-13.4 s (4). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

Real-time run: no; under the revised rules run-time criteria apply to real-time runs only.

6 jobs on 8 CPUs; load average start [17.3, 27.31, 21.49], end [24.79, 60.14, 42.37].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 88.980 | 89.750 | 560.9 | 984.6 | 1332.0 | 95.240 |
| loop | 227.3 | 235.8 | 713.1 | 1362.5 | 1967.8 | 235.4 |
| speed_1p5 | 55.230 | 54.470 | 515.5 | 949.4 | 1334.2 | 54.620 |
| later_start_a | 58.440 | 58.320 | 513.2 | 972.2 | 1688.6 | 67.320 |
| noise_s0 | 69.310 | 69.100 | 438.4 | 868.5 | 1035.6 | 65.760 |
| noise_s1 | 67.250 | 68.490 | 431.9 | 783.1 | 1243.1 | 70.620 |
| noise_s2 | 68.720 | 68.820 | 434.0 | 846.4 | 1237.9 | 70.440 |
| noise_s3 | 70.170 | 71.040 | 437.6 | 861.4 | 1205.6 | 65.840 |
| noise_s4 | 65.790 | 66.640 | 415.6 | 880.5 | 1135.7 | 66.010 |
| noise_s5 | 62.460 | 60.130 | 377.7 | 801.8 | 1244.6 | 67.850 |
| no_bottom_bias | 79.460 | 79.240 | 463.8 | 990.2 | 1602.1 | 110.5 |

