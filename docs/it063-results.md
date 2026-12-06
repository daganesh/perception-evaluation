# it063: the person's arms in the predicted occlusion

A follow-up to [it062](it062-results.md). Parent and baseline: `it001_baseline_dev11`. Development
variants only (11); held-out variants are not run.

## 0. Verdict

**`compare.py`: inconclusive. Not adopted; `solver/settings.json` unchanged.**

* **The arms do not repair `side_3` or `row_6`** (S1, S2 fail). `side_3` is identical to the column-only
  arm on every variant (548 wrong-yaw images): the arm bar never reaches it, as the geometry in 1.3
  predicted for an object 0.47 m high. So `side_3`'s harm comes from the body column itself. `row_6`
  gets worse in sum (296 -> 330).
* **The arms do matter elsewhere** (S4 holds). `row_5` improves to about the no-person level (1036 ->
  946), yaw flips fall (123 -> 102), and static false positives and duplicates fall below the column-only
  arm and, in sum, below the baseline (false positives 18 -> 13, baseline 14; duplicates 4 -> 1; no
  official duplicate).
* **Position is worse than with the column alone** (all images 0.1148 -> 0.1169 m), so OA2 now fails too,
  and there are more per-object regressions over the limits (15 against 10).
* Net: the mean wrong-yaw share is the same as the column-only arm's (0.176). The no-person arm of it062
  (0.150) is still the best on yaw.


## 1. Pre-declaration (committed with the strategy before the run, `b572b0b`; unchanged since)

### 1.1 Why

it062 found that the person occluder harms `side_3` and `row_6`, and that it does so while the person is
boxed, not while its position is stale. The person is predicted as a body column 0.5 m across; the
simulator's people hold their arms out. The owner asked for the arms-out silhouette, for more accurate
occlusion only, and noted that it needs the person's yaw.

### 1.2 The shape and where the yaw comes from

* **Shape**: the body column as before, plus an arm bar: 1.5 m long, 0.15 m deep, 0.2 m thick, centred
  at shoulder height (`person_shoulder`, 1.4 m). Two convex silhouettes, which the occlusion geometry
  already handles. No contract change; a hook `more_silhouettes` on `predicted_occlusion` that it answers
  with none.
* **Yaw**: the direction of the person filter's velocity. A bar is the same after a half turn, so only
  the axis matters. Below 0.2 m/s there is no heading and the person is the column alone.
* **The arms lie along the direction of travel.** This was read from the ground truth during analysis
  (the person's 1.5 m extent lies along its yaw, and its yaw equals its direction of travel at all 30
  samples) and is a fixed assumption in the code; nothing is read from ground truth at run time. It is a
  property of this simulator's pose, known from one recording. The person never stands still in it
  (slowest 0.26 m/s).

### 1.3 Check made before the run (solver estimates and detections only)

`experiments/results/it063_person_silhouette_check.md`, from the traces of the it062 run: at the 697
images in which a confirmed person was matched to a box not cut by the image border, the box reaches
beyond the projected **column** by a median 36.6 px on each side (box width median 134 px). With the arm
bar the median miss is -1.6 px (90th percentile 14.1 px; within 5 px on 31% of the sides); 41 further
images had no heading. So the bar is right on average and scattered; the column is far too narrow.

This does not show that the arms cause the harm. Geometry says the effect may be small: the bar is at
1.3 to 1.5 m and the camera at 1.7 m, so the bar crosses an object only if the object is well behind the
person (about 1.5 times farther for an object 1.1 m high such as `row_6`, 3 times for one 0.5 m high such
as `side_3`), and it moves an edge of the box around the visible part only where it covers a whole side
or the whole top.

### 1.4 Run and criteria

One arm, **S**: `it063_obs_occlusion_person_arms` = arm C of it062 (cap 1 m) with the arms added. Same
machine and jobs as the it062 arms, compared with them (base, A, N, C). Parameters as above, fixed; no
follow-up values. Criteria in the definition: OA1 to OA5, OR1, OR2 and the guardrails of it062, against
the re-run `it001`. Run time is recorded and is not a criterion.

Readings fixed now (wrong-yaw images, sum of 11 variants; the limits are it062's):

| id | statement | holds if |
|---|---|---|
| S1 | the arms repair `side_3` | arm S: `side_3` at most 447 (C: 548, base 344) |
| S2 | the arms repair `row_6` | arm S: `row_6` at most 250 (C: 296, base 203) |
| S3 | the arms do not cost `row_5` its gain | arm S: `row_5` at most 1287.5 (C: 1036) |
| S4 | the arms matter at all | arm S differs from arm C by more than 10 wrong-yaw images on `side_3` or `row_6` |

Also reported: per object and per variant against all four it062 arms; per criterion what improved and
what was harmed (for the owner's relaxed acceptance rule, which is not applied here); every per-object
regression over OA5's limits; how many stored boxes have a moved edge. Unfavourable results included.

### 1.5 What this cannot show

One recording, one person in one pose. If S1 and S2 fail, the arms as modelled are not the cause; that
does not say what is.

## 2. What was run

* Strategy `observation_model: predicted_occlusion_person_arms` (`b572b0b`); tests
  `solver/tests/test_person_arms.py` (12: the bar's geometry, no heading no arms, a silhouette from a
  height, an arm hides what the column does not, the cap still decides, causality and tracing on prefixes
  of 40 and 50 images, since on `session_a` the arms first change a stored box at image 35).
* Run: Linux x86_64, 4 CPUs, 4 jobs, the machine of the it062 arms; 1414 s, no failures, identity
  validation passed, official and every-image submissions agree at every evaluation instant. As for the
  it062 arms, the result file names a local commit that differs from `b572b0b` only in a file under
  `experiments/results/` (the `it001` result re-run on this machine).
* Baseline byte-identity: see `experiments/results/it063_reproduction_test.txt`.
* Arms compared: base (`it001` re-run), N (no person occluder), C (1 m cap, column), **S** (1 m cap,
  column and arm bar). All numbers: `experiments/results/it063_arms.md`.

## 3. Criteria (against the re-run `it001`)

| id | criterion (11 variants) | C: column | S: column + arms |
|---|---|---|---|
| OA1 | wrong-yaw share -0.03 or more, mean (0.183) | 0.176, **no** | 0.176, **no** |
| OA2 | static position, all images, -5 mm or more, mean (0.1206) | 0.1148, yes | 0.1169, **no** (-3.7 mm) |
| OA3 | official in-view position not worse by > 5 mm (0.141) | 0.136, yes | 0.139, yes |
| OA4 | wrong-yaw share not worse by > 0.01 on any noise seed | **no** (`s1`, `s2`, `s5`) | **no** (`s1`, `s2`, `s3`, `s5`) |
| OA5 | no object worse by > 10 wrong-yaw images or 5 cm, any variant | **no** (10 cases) | **no** (15 cases) |
| OR1, OR2 | rejection | no | no |
| guardrails | detection, memory, ids | **regression** (7 entries) | **regression** (2 entries) |
| `compare.py` | | inconclusive | **inconclusive** |

Guardrail entries of S: all-images static false positive 0 -> 1 on `later_start_a` and on `noise_s5`. The
entries C has on `identity`, `loop`, and the duplicates on `later_start_a` and `noise_s5`, are gone.

OA5 cases of S: `side_3` as C (`noise_s1` +64, `s2` +42, `s3` +21, `s5` +94, `no_bottom_bias` +37);
`row_6` yaw on `later_start_a` +27, `noise_s3` +37, `noise_s5` +31, `no_bottom_bias` +43, and position on
`identity` +7.0 cm and `loop` +6.3 cm; `row_5` on `later_start_a` (+18 images, +6.9 cm); `back_3` position
on `no_bottom_bias` +9.0 cm; `back_2` on `noise_s4` +19; `row_3` position on `noise_s1` +5.8 cm.

### 3.1 Per criterion: improved, harmed, unchanged (for the relaxed acceptance rule; not applied here)

| quantity | S against the baseline | S against C (what the arms add) |
|---|---|---|
| wrong-yaw share, mean | improved, 0.183 -> 0.176 | unchanged (0.176) |
| wrong-yaw object-images, sum | improved, 2708 -> 2456 | improved, 2512 -> 2456 |
| all-images position, mean | improved, -3.7 mm | **harmed**, +2.1 mm |
| official in-view position, mean | improved, -2.2 mm | **harmed**, +2.7 mm |
| wrong-yaw share per noise seed | **harmed** on `s1` +0.048, `s2` +0.026, `s3` +0.037, `s5` +0.088; improved on `s0`, `s4` | **harmed** on `s3` (+0.041); improved on `s5` (-0.006); others equal |
| objects over the limits | **harmed**: 15 cases | **harmed**: 5 more (`row_6` position twice, `row_5`, `back_3`, `row_6` on `s3`) |
| yaw flips, sum | improved, 142 -> 102 | improved, 123 -> 102 |
| static false positives, all images, sum | improved in sum, 14 -> 13; +1 on two variants | improved, 18 -> 13 |
| static duplicates, all images, sum | improved, 7 -> 1 | improved, 4 -> 1 |
| official duplicates, sum | unchanged, 0 | improved, 2 -> 0 |
| missed objects, id switches, person metrics | unchanged | unchanged |
| median step time (recorded only) | +660 ms | +82 ms |

## 4. Pre-declared readings

| id | statement | numbers (wrong-yaw images, sum of 11) | holds |
|---|---|---|---|
| S1 | the arms repair `side_3` | C 548, S **548**, limit 447 | **no** |
| S2 | the arms repair `row_6` | C 296, S **330**, limit 250 | **no** |
| S3 | the arms do not cost `row_5` its gain | C 1036, S 946, limit 1287.5 | yes |
| S4 | the arms matter at all | S - C: `side_3` 0, `row_6` +34 | yes |

## 5. Results

### Per object (sums and means over the 11 variants; base / N / C / S)

| object | wrong-yaw images | position mean, m | flips |
|---|---|---|---|
| `row_5` | 1539 / 939 / 1036 / **946** | 0.259 / 0.226 / 0.221 / 0.227 | 11 / 12 / 25 / 3 |
| `side_3` | 344 / 344 / 548 / **548** | 0.082 / 0.082 / 0.077 / 0.077 | 38 / 38 / 31 / 31 |
| `row_6` | 203 / 208 / 296 / **330** | 0.201 / 0.202 / 0.188 / 0.209 | 52 / 56 / 25 / 26 |
| `back_2` | 232 / 232 / 242 / 242 | 0.080 / 0.083 / 0.084 / 0.084 | 6 / 6 / 7 / 7 |
| `back_3` | 0 in all | 0.164 / 0.163 / 0.157 / 0.152 | 0 |
| `side_1`, `row_2` | 300 and 90 in all | unchanged | unchanged |
| `row_3`, `row_4`, `back_1`, `row_1`, `side_2` | 0 in all | as C (within 1 mm) | 0 |

### Per variant (base / N / C / S)

| variant | wrong-yaw images | all-images position, m |
|---|---|---|
| identity | 158 / 63 / 68 / 72 | 0.092 / 0.084 / 0.086 / 0.088 |
| loop | 308 / 78 / 174 / **72** | 0.071 / 0.065 / 0.062 / 0.064 |
| speed_1p5 | 112 / 112 / 112 / 111 | 0.121 / 0.118 / 0.117 / 0.120 |
| later_start_a | 158 / 139 / 197 / 205 | 0.115 / 0.114 / 0.111 / 0.120 |
| noise_s0 | 269 / 134 / 114 / 114 | 0.107 / 0.090 / 0.087 / **0.079** |
| noise_s1 | 186 / 187 / 250 / 250 | 0.103 / 0.099 / 0.104 / 0.108 |
| noise_s2 | 245 / 246 / 280 / 280 | 0.116 / 0.120 / 0.114 / 0.110 |
| noise_s3 | 481 / 478 / 475 / **530** | 0.129 / 0.132 / 0.127 / 0.128 |
| noise_s4 | 445 / 445 / 399 / 399 | 0.161 / 0.166 / 0.159 / 0.159 |
| noise_s5 | 177 / 181 / 303 / 295 | 0.124 / 0.122 / 0.119 / 0.121 |
| no_bottom_bias | 169 / 50 / 140 / 128 | 0.187 / 0.181 / 0.176 / 0.188 |
| mean | 246 / 192 / 228 / 223 | 0.1206 / 0.1174 / 0.1148 / 0.1169 |

### `row_6` and `row_5` where the arms change them (wrong-yaw images, C -> S)

* `row_6`: worse on `identity` and `loop` (11 -> 24), `noise_s3` (43 -> 98), slightly on `noise_s0` and
  `no_bottom_bias`; better on `later_start_a` (39 -> 27) and `noise_s5` (74 -> 36).
* `row_5`: better on `identity` (9 -> 0), `loop` (115 -> 0), `noise_s0` (2 -> 0), `no_bottom_bias`
  (14 -> 0); worse on `later_start_a` (85 -> 105) and `noise_s5` (113 -> 143).
* `side_3`: no variant changes.

Boxes stored with a moved edge, all tracks: 2034 (C) -> 2303 (S); with a person among the stored
occluders 1599 -> 1856. The arms add about 270 moved boxes.

Median step, mean of variants: 489 / 685 / 1067 / 1149 ms (base / N / C / S); one run each, not a
criterion.

## 6. What this does and does not establish

Established, on this recording and machine:

1. A more accurate person silhouette (arms along the heading) does not remove the harm the person
   occluder does to `side_3` and `row_6`. For `side_3` the arms are irrelevant; the column alone does it.
2. The arms change other things in both directions: fewer false positives, duplicates and flips and a
   better `row_5`, against worse position and a worse `row_6`.

Not established:

* Why the body column harms `side_3`. The remaining candidates from it062 are the person's position
  error and the silhouette being fixed when the box is stored; neither was tested.
* That the bar is the right shape. It matches the person's own box on average and is within 5 px on
  only 31% of the sides; the heading comes from a velocity estimate.
* Anything beyond this recording: one person, one pose, one path.

## 7. For the owner

**Closed by the owner (2026-12-06)**: not pursued further now; nothing adopted. A better model of the body
shape and its occlusions is recorded as a future plan in [research directions](research-directions.md),
section 8. The table below is as written before that decision.

| item | state |
|---|---|
| it063 (arms silhouette) | inconclusive; an option, off by default (`predicted_occlusion_person_arms`). Under the relaxed rule: improves flips, false positives, duplicates and `row_5`; harms position and `row_6` against the column-only option |
| the yaw | taken from the person filter's velocity; not reported in the output (the scorer does not read a person's yaw) |
| options now switchable | predicted occlusion from static tracks (person off: `person_max_radius_m` 0); person as column (cap 1.0 or large); person as column with arms. Each one strategy name and its parameters; combinations with other seams are free |
| what would address `side_3` | not the silhouette's width. Either leave the person out (it062a) or look at how a boxed person's column moves `side_3`'s edges; the latter needs a trace of which occluder moved which edge, which does not exist yet |

## 8. Reproduction

As [it062](it062-results.md) section 10, with `it063_obs_occlusion_person_arms`, then

```sh
.venv/bin/python experiments/person_silhouette_check.py experiments/runs/it062_obs_occlusion_person_cap_1m
.venv/bin/python experiments/person_occluder_arms.py --with-arms --runs experiments/runs --out it063_arms
```

The definition file changed after the run only in `status` and `decision`.
