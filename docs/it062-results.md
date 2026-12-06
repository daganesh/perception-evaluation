# it062: the person as an occluder only while its position is known (1 m cap)

A follow-up to [it060](it060-results.md) (predicted occlusion in the box fit), with two ablation arms that
isolate the person occluder. Parent and baseline: `it001_baseline_dev11`. Development variants only (11);
held-out variants were not run. Each arm was run once; nothing was tuned or re-run for accuracy.

## 0. Verdict

**`compare.py`: inconclusive, for the candidate (1 m cap) and for the probe (no person occluder).
Nothing is adopted; the parent stays `it001` and `solver/settings.json` is unchanged.**

* **The 1 m cap changes almost nothing.** Arm C equals arm A (it060) on 8 of the 11 variants and differs
  by a few images on the other 3. `side_3` 550 -> 548 wrong-yaw images, `row_6` 297 -> 296, `row_5`
  1036 -> 1036. Readings P4 and P5 fail.
* **The person occluder is what harms `side_3` and `row_6`, but while the person is seen, not while it
  is stale.** With no person occluder at all (arm N) `side_3` is exactly the baseline's on every variant
  (344) and `row_6` nearly (208 against 203), and `row_5` is better than under it060 (939 against 1036).
  P1, P2 and P3 hold. The hypothesis this iteration was drafted on (an old, uncertain person position
  bends the edges) is **not** supported: the cap removes the old positions and the harm stays.
* **Arm N is the best of the three on yaw** (wrong-yaw share 0.183 -> 0.150, no object worse beyond the
  limits, no seed worse) and still not accepted: position improves by 3.2 mm where 5 mm is required
  (OA2), and the guardrail on false positives and duplicates regresses on three variants, as under it060.
* **Reading B would have changed nothing either**: a boxed person's stated radius never exceeded 1 m
  (0 of 870 images, 0 of 144 with the box cut by the image border).
* it060 itself, re-run on this machine, is clearly worse than its recorded run on another machine
  (section 2). The size of that difference is of the order of the effects compared here.

## 1. Pre-declaration (committed before running anything, `1d9fedd`; unchanged since)

### 1.1 The instruction and the reading implemented

The owner's instruction, verbatim: *"Person tracking. Ok, also limit the maximal radius to 1m, ignoring
the arms, even when only partial person visible."*

Reading implemented (**reading A**, the one this session was given):

1. A person track counts as an occluder only while the radius it states for its own position is at most
   1 m. The radius is `PersonTrack.report_xy`'s, the one the solver reports as `position_uncertainty_m`:
   `max(0.3 m, 2 sigma)` while the person is boxed, plus 1.5 m/s times the time since the last box.
   Beyond 1 m the person predicts no occlusion.
2. The occluding shape is the body column only: it060's cylinder, 0.5 m across and 1.75 m high. Arms are
   not modelled (the simulator's people hold a fixed arms-out pose). This is unchanged from it060.
3. The same rule when the person is only partly visible (box cut by the image border, or partly hidden):
   still an occluder, subject to the same 1 m cap. The rule looks at the stated radius, not at the box.

A consequence of 1 and 3 together, stated now: a person whose feet are cut by the image is measured by
bearing only, with 1.5 m of doubt along the ray (`person_cut_sigma`), so its stated radius can exceed 1 m
**while it is in the image**. Under reading A such a person is then *not* an occluder. How often that
happens is counted in the run (section 1.4).

**Another reading the code suggests (reading B), not implemented.** "Person tracking ... limit the maximal
radius to 1 m" may be about the *reported* radius (`position_uncertainty_m`), not about occlusion: while a
person is seen, even partly, state a radius of at most 1 m, measured to the body and not to the arm tips.
The code makes this reading natural: the only place where a visible person gets a radius over 1 m is the
partly visible case just described, which the instruction names. Reading B would be a change to the
`reporting` or person seam with person criteria, and would not touch the static fit at all. The two
readings do not conflict and could both be meant. This is flagged for the owner; nothing of reading B is
changed here. Section 1.4 records how often a seen person's stated radius exceeds 1 m, which is the
number reading B would act on.

### 1.2 Arms (three runs, same machine, same commit of the solver code)

| arm | definition | person as occluder |
|---|---|---|
| A | `it060_obs_predicted_occlusion`, re-run as it is | always, however old (it060) |
| N | `it062a_probe_occlusion_no_person` (`person_max_radius_m` 0.0) | never |
| C | `it062_obs_occlusion_person_cap_1m` (`person_max_radius_m` 1.0) | while the stated radius is at most 1 m |

All three against a regenerated `it001_baseline_dev11`. Everything but the person rule is it060's:
`moved_edge_px` 2.0, `person_diameter_m` 0.5, `person_height_m` 1.75, the cylinder at the filter's position
(`x`), the same static occluders, the same choices as in it060 section 1. No value is tuned and no arm is
re-run for accuracy. The cap has one value, the owner's.

### 1.3 Criteria

For C (the candidate) and N (a probe), in the definitions and evaluated by `experiments/compare.py`:
it060's OA1 to OA5, OR1 and OR2 and the guardrails, unchanged, against `it001`.

**Run time is recorded and is not a criterion**: the owner decided that run time counts only when the
real-time mode is enabled. it060's OR3 is therefore not carried over.

### 1.4 Ablation readings (fixed now; sums of wrong-yaw images over the 11 variants)

Reference, from the recorded it060 run (`it001` -> `it060`): `row_5` 1535 -> 999, `side_3` 342 -> 459,
`row_6` 203 -> 251. If the regenerated runs give other numbers on this machine, the limits below are
recomputed from the regenerated `it001` and arm A by the same rule (half of the excess, half of the gain).

| id | statement | holds if |
|---|---|---|
| P1 | the person occluder accounts for the harm to `side_3` | arm N: `side_3` at most 400 (half of it060's excess of 117 removed) |
| P2 | ... and to `row_6` | arm N: `row_6` at most 227 (half of the excess of 48 removed) |
| P3 | `row_5`'s gain does not depend on the person | arm N: `row_5` at most 1267 (half of the gain of 536 kept) |
| P4 | the 1 m cap is enough to get that | arm C meets the limits of P1, P2 and P3 |
| P5 | a recently seen person is a useful occluder | arm C better than arm N by more than 10 wrong-yaw images on `side_3` or `row_6` (sum), and not worse by more than 10 on the other |

Also reported, without a threshold: every object and every variant for the three arms; `side_3`, `row_6`
and `row_5` per variant; every per-object regression against `it001` over OA5's limits (10 wrong-yaw
images or 5 cm on a variant); how often a nearer confirmed person was offered as an occluder and how
often the cap refused it, split by whether the person was boxed in that image and whether that box was
cut by the image border; and how often a boxed person's stated radius is over 1 m (for reading B).
Unfavourable results are reported with the favourable ones.

### 1.5 What this cannot show

One recording, one person, one path past two objects. The limits in 1.4 were chosen after seeing it060's
per-object results. An ablation says which occluder mattered in this scene.

## 2. What was run

* Strategy `observation_model: predicted_occlusion_person_cap` (`d2d8fa7`), a subclass of it060's with one
  hook; it060's own class answers the hook with "always". No contract change; `solver/settings.json`
  untouched.
* Tests: `solver/tests/test_person_occluder_cap.py`, 14 tests: the cap against the stated radius as it grows
  out of sight; exactly at the cap and just over; cap 0 and it060; static occluders untouched; a person cut
  by the image side (used), a person back from 4 s out of sight with the feet cut (boxed, radius over 1 m:
  refused; it060 uses it), a person walking in until the feet are cut (used), a person only ever seen with
  the feet cut (stays over 1 m: refused); on prefixes of `session_a`, with a cap of 0.4 m so that both
  outcomes occur: a longer input changes nothing before, tracing changes nothing.
* Baseline unchanged: `REPRO_FULL=1`, 47 tests OK, byte-identical to `baseline/solve.py` on all 12
  non-held-out inputs, official instants and every image
  (`experiments/results/it062_reproduction_test.txt`).
* Runs: Linux x86_64, 4 CPUs, 4 jobs, Python 3.13.18, numpy 2.2.6, scipy 1.15.3; one arm at a time,
  nothing else running. No failures, identity validation passed for the three arms, official and
  every-image submissions agree at every evaluation instant.

| arm | definition | solver code | wall | result |
|---|---|---|---|---|
| base | `it001_baseline_dev11`, re-run | `37fbdaa` (main) | 1035 s | `experiments/results/it062_rerun_it001_baseline_dev11.json` |
| A | `it060_obs_predicted_occlusion`, re-run | `cb7ee86` | 1233 s | `experiments/results/it062_rerun_it060_obs_predicted_occlusion.json` |
| N | `it062a_probe_occlusion_no_person` | `cb7ee86` | 859 s | `experiments/results/it062a_probe_occlusion_no_person.json` |
| C | `it062_obs_occlusion_person_cap_1m` | `cb7ee86` | 1272 s | `experiments/results/it062_obs_occlusion_person_cap_1m.json` |

**The commits recorded in the result files are not in the repository.** The runner refuses to run an
iteration whose result is recorded and refuses a dirty tree, so the runs were made in a separate worktree
at local commits that differ from the commits above only in files under `experiments/results/` (the
recorded `it001` and `it060` results removed or replaced by the re-runs, and the results of earlier arms
added). The solver, the definitions and the tooling are those of the commits in the table.

**Machines differ.** The recorded `it001` and `it060` runs were made on macOS arm64. On this machine the
solver is still byte-identical to `baseline/solve.py`, but both give slightly different numbers than on
the other machine, and it060 amplifies the difference:

| wrong-yaw images, 11 variants | `it001` recorded / here | `it060` recorded / here |
|---|---|---|
| `row_5` | 1535 / 1539 | 999 / 1036 |
| `side_3` | 342 / 344 | 459 / 550 |
| `row_6` | 203 / 203 | 251 / 297 |
| all objects | 2702 / 2708 | 2347 / 2515 |
| wrong-yaw share, mean | 0.182 / 0.183 | 0.164 / 0.176 |

The recorded files of `it001` and `it060` are left as they were. All comparisons below are between runs
of this machine. As declared in 1.4, the limits of P1 to P3 were recomputed from the re-runs by the same
rule: `side_3` 447, `row_6` 250, `row_5` 1287.5. The identity check of the `it001` re-run against the
summary recorded on the other machine fails for the same reason (inputs and submission bytes agree with
the source session; the stored summary does not match).

## 3. Criteria (against the re-run `it001`)

| id | criterion (11 variants) | A: it060 | N: no person | C: 1 m cap |
|---|---|---|---|---|
| OA1 | wrong-yaw share -0.03 or more, mean (0.183) | 0.176, **no** | 0.150, yes | 0.176, **no** |
| OA2 | static position, all images, -5 mm or more, mean (0.1206) | 0.1151, yes | 0.1174, **no** (-3.2 mm) | 0.1148, yes |
| OA3 | official in-view position not worse by > 5 mm (0.141) | 0.137, yes | 0.139, yes | 0.136, yes |
| OA4 | wrong-yaw share not worse by > 0.01 on any noise seed | **no** (`s1`, `s2`, `s5`) | yes | **no** (`s1`, `s2`, `s5`) |
| OA5 | no object worse by > 10 wrong-yaw images or 5 cm, any variant | **no** (10 cases) | yes (none) | **no** (10 cases) |
| OR1 | wrong-yaw share worse by > 0.01, mean | no | no | no |
| OR2 | official position worse by > 1 cm, mean | no | no | no |
| guardrails | detection, memory, ids | **regression** | **regression** | **regression** |
| `compare.py` | | (it060's own definition still has OR3) | **inconclusive** | **inconclusive** |

Guardrail regressions, all three arms: all-images static false positives +1 on `identity`, `loop` and
`later_start_a`; on `later_start_a` one official duplicate (0 -> 1) and all-images duplicates 1 -> 2. Arms
A and C also: `noise_s5` official duplicate 0 -> 1 and false positive +1. Over the 11 variants all-images
false positives go 14 -> 18 (A, C) or 17 (N) and duplicates 7 -> 4 (all three). So these events do not
come from the person occluder. The guardrail has no tolerance.

OA5 cases, arms A and C alike: `side_3` on `noise_s1` (+64), `noise_s2` (+44 A, +42 C), `noise_s3` (+21),
`noise_s5` (+94), `no_bottom_bias` (+37); `row_6` on `later_start_a` (+39), `noise_s5` (+69),
`no_bottom_bias` (+41); `back_2` on `noise_s4` (+19); `row_3` position on `noise_s1` (+5.8 cm). Arm N has
none of them.

Full tables: `experiments/results/it062_obs_occlusion_person_cap_1m.compare.md`,
`it062a_probe_occlusion_no_person.compare.md`, `it062_rerun_it060_obs_predicted_occlusion.compare.md`.

### 3.1 Per criterion: improved, harmed, unchanged (for the relaxed acceptance rule)

The owner has since relaxed the acceptance rule: a variant may be accepted when one criterion improves
and the others are not significantly harmed, and accepted variants become opt-in options, off by
default, so that combinations can be tested. What "significantly" means is being defined by another
session and is **not** applied here; the pre-declared criteria above stand as written. This table only
states, per criterion, which way each arm moved against the re-run `it001` (11 variants, one machine).

| quantity (criterion) | A: it060 | N: no person occluder | C: 1 m cap |
|---|---|---|---|
| wrong-yaw share, mean (OA1, OR1) | improved, 0.183 -> 0.176 | **improved, 0.183 -> 0.150** | improved, 0.183 -> 0.176 |
| all-images position, mean (OA2) | improved, -5.5 mm | improved, -3.2 mm | improved, -5.8 mm |
| official in-view position, mean (OA3, OR2) | improved, -4.6 mm | improved, -2.3 mm | improved, -4.9 mm |
| wrong-yaw share per noise seed (OA4) | **harmed** on `s1` +0.048, `s2` +0.027, `s5` +0.094; improved on `s0`, `s3`, `s4` | unchanged within 0.003 on `s1` to `s5`; improved on `s0` (-0.100) | as A |
| any object on any variant (OA5) | **harmed**: 10 cases over the limits (`side_3` 5, `row_6` 3, `back_2` 1, `row_3` 1) | none over the limits | **harmed**: the same 10 |
| position per noise seed (not a criterion) | all images: better on 5 of 6, `s1` +1.3 mm | **harmed** on `s2`, `s3`, `s4` by 3 to 6 mm; improved on `s0`, `s1`, `s5` | all images: better on 5 of 6, `s1` +1.3 mm |
| yaw flips, sum (not a criterion) | improved, 142 -> 121 | harmed, 142 -> 147 | improved, 142 -> 123 |
| static false positives, all images, sum (guardrail) | **harmed**, 14 -> 18 | **harmed**, 14 -> 17 | **harmed**, 14 -> 18 |
| static duplicates, all images, sum (guardrail) | improved in sum, 7 -> 4; +1 on `later_start_a` | the same | the same |
| official duplicates, sum (guardrail) | **harmed**, 0 -> 2 | **harmed**, 0 -> 1 | **harmed**, 0 -> 2 |
| missed objects, id switches, person metrics (guardrails) | unchanged | unchanged | unchanged |
| median step time (recorded only) | +555 ms | +197 ms | +578 ms |

**As options.** The person rule is its own switch, off by default: strategy
`predicted_occlusion_person_cap` with the one parameter `person_max_radius_m` (0 = no person occluder,
1.0 = the owner's cap, a large value = it060). It cannot be independent of predicted occlusion, because
without predicted silhouettes there is nothing for the rule to act on; it is independent of every other
seam. Read as two options: "predicted occlusion from static tracks" is arm N, and "the person as an
occluder on top of it" is the step from N to A or C, which improves position by about 2.5 mm and yaw
flips, and harms `side_3`, `row_6` and three noise seeds in yaw.

## 4. Pre-declared readings

| id | statement | numbers (wrong-yaw images, sum of 11) | holds |
|---|---|---|---|
| P1 | the person occluder accounts for the harm to `side_3` | base 344, A 550, limit 447, N **344** | yes |
| P2 | ... and to `row_6` | base 203, A 297, limit 250, N **208** | yes |
| P3 | `row_5`'s gain does not depend on the person | base 1539, A 1036, limit 1287.5, N **939** | yes |
| P4 | the 1 m cap is enough to get that | C: `side_3` 548, `row_6` 296, `row_5` 1036 | **no** |
| P5 | a recently seen person is a useful occluder | C - N: `side_3` +204, `row_6` +88 | **no**: it is the harmful one |

## 5. Results

All numbers: `experiments/results/it062_arms.md` (generated by `experiments/person_occluder_arms.py`).

### Means and sums over the 11 variants

| metric | base | A: it060 | N: no person | C: 1 m cap |
|---|---|---|---|---|
| wrong-yaw share (mean) | 0.183 | 0.176 | **0.150** | 0.176 |
| wrong-yaw object-images (sum) | 2708 | 2515 | **2113** | 2512 |
| longest wrong-yaw episode, images (mean) | 129 | 104 | 97 | 104 |
| yaw flips (sum) | 142 | 121 | 147 | 123 |
| all-images position mean, m | 0.1206 | 0.1151 | 0.1174 | 0.1148 |
| official position mean / p95, m | 0.141 / 0.383 | 0.137 / 0.360 | 0.139 / 0.363 | 0.136 / 0.360 |
| static missed / false positives / duplicates, all images (sum) | 105 / 14 / 7 | 105 / 18 / 4 | 105 / 17 / 4 | 105 / 18 / 4 |
| official false positives / duplicates (sum) | 13 / 0 | 13 / 2 | 13 / 1 | 13 / 2 |
| id switches, all images (sum) | 2 | 2 | 2 | 2 |
| person metrics | | equal | equal | equal |

Unfavourable for arm N: position gains are smaller than it060's (all images -3.2 mm against -5.5 mm;
`row_6` position mean 0.202 against 0.191 m, `back_3` 0.163 against 0.157), yaw flips are not reduced
(147 against 121; `row_6` 56 against 23), and on `noise_s0` it has more wrong-yaw images than it060
(134 against 115) and on `noise_s4` (445 against 399; `side_3` 56 against 0) and `noise_s5` `row_5` loses
it060's gain (150 against 113).

### Per object (all images, sums and means over the 11 variants)

| object | wrong-yaw images base / A / N / C | position mean, m base / A / N / C | flips base / A / N / C |
|---|---|---|---|
| `row_5` | 1539 / 1036 / **939** / 1036 | 0.259 / 0.221 / 0.226 / 0.221 | 11 / 25 / 12 / 25 |
| `side_3` | 344 / 550 / **344** / 548 | 0.082 / 0.077 / 0.082 / 0.077 | 38 / 31 / 38 / 31 |
| `row_6` | 203 / 297 / **208** / 296 | 0.201 / 0.191 / 0.202 / 0.188 | 52 / 23 / 56 / 25 |
| `side_1` | 300 / 300 / 300 / 300 | 0.073 in all | 14 in all |
| `back_2` | 232 / 242 / 232 / 242 | 0.080 / 0.084 / 0.083 / 0.084 | 6 / 7 / 6 / 7 |
| `row_2` | 90 in all | 0.061 in all | 21 in all |
| `back_3` | 0 in all | 0.164 / 0.157 / 0.163 / 0.157 | 0 |
| `row_3` | 0 in all | 0.141 / 0.145 / 0.141 / 0.145 | 0 |
| `row_4` | 0 in all | 0.124 / 0.116 / 0.117 / 0.116 | 0 |
| `back_1`, `row_1`, `side_2` | 0 in all | unchanged | 0 |

`side_3`, `back_2`, `back_3` and `row_3` under arm N are the baseline's: everything it060 did to them, good
(position of `side_3`, `back_3`) and bad (yaw of `side_3`, `back_2`; position of `row_3`), came through the
person.

### Per variant (base / A / N / C)

| variant | wrong-yaw images | wrong-yaw share | all-images position, m | official position, m |
|---|---|---|---|---|
| identity | 158 / 68 / 63 / 68 | 0.117 / 0.050 / 0.047 / 0.050 | 0.092 / 0.086 / 0.084 / 0.086 | 0.113 / 0.108 / 0.107 / 0.108 |
| loop | 308 / 174 / **78** / 174 | 0.114 / 0.064 / 0.029 / 0.064 | 0.071 / 0.062 / 0.065 / 0.062 | 0.097 / 0.088 / 0.092 / 0.088 |
| speed_1p5 | 112 / 112 / 112 / 112 | 0.124 in all | 0.121 / 0.117 / 0.118 / 0.117 | 0.140 / 0.137 / 0.138 / 0.137 |
| later_start_a | 158 / 197 / 139 / 197 | 0.188 / 0.234 / 0.165 / 0.234 | 0.115 / 0.111 / 0.114 / 0.111 | 0.112 / 0.109 / 0.110 / 0.109 |
| noise_s0 | 269 / 115 / 134 / 114 | 0.199 / 0.085 / 0.099 / 0.085 | 0.107 / 0.088 / 0.090 / 0.087 | 0.134 / 0.117 / 0.120 / 0.116 |
| noise_s1 | 186 / 250 / 187 / 250 | 0.138 / 0.186 / 0.139 / 0.186 | 0.103 / 0.104 / 0.099 / 0.104 | 0.129 / 0.131 / 0.126 / 0.131 |
| noise_s2 | 245 / 282 / 246 / 280 | 0.182 / 0.209 / 0.182 / 0.208 | 0.116 / 0.116 / 0.120 / 0.114 | 0.144 / 0.144 / 0.148 / 0.143 |
| noise_s3 | 481 / 475 / 478 / 475 | 0.359 / 0.355 / 0.357 / 0.355 | 0.129 / 0.127 / 0.132 / 0.127 | 0.148 / 0.145 / 0.151 / 0.145 |
| noise_s4 | 445 / 399 / 445 / 399 | 0.333 / 0.299 / 0.333 / 0.299 | 0.161 / 0.159 / 0.166 / 0.159 | 0.176 / 0.175 / 0.182 / 0.175 |
| noise_s5 | 177 / 303 / 181 / 303 | 0.132 / 0.225 / 0.135 / 0.225 | 0.124 / 0.119 / 0.122 / 0.119 | 0.136 / 0.132 / 0.135 / 0.133 |
| no_bottom_bias | 169 / 140 / **50** / 140 | 0.125 / 0.103 / 0.037 / 0.103 | 0.187 / 0.176 / 0.181 / 0.176 | 0.223 / 0.215 / 0.218 / 0.215 |

Arm N's gain over the baseline in wrong-yaw images comes from `identity`, `loop`, `noise_s0` and
`no_bottom_bias` (`loop` contains `identity`'s path), all of it on `row_5`. On the noise seeds `s1` to `s5`
it is the baseline within a few images, and on `s2`, `s3` and `s4` its position is 3 to 6 mm worse than
the baseline's (all images and official).

### `side_3`, `row_6`, `row_5` per variant: wrong-yaw images, base / A / N / C

| variant | `side_3` | `row_6` | `row_5` |
|---|---|---|---|
| identity | 10 / 15 / 10 / 15 | 16 / 11 / 16 / 11 | 99 / 9 / 4 / 9 |
| loop | 10 / 15 / 10 / 15 | 16 / 11 / 16 / 11 | 249 / 115 / 19 / 115 |
| speed_1p5 | 6 / 6 / 6 / 6 | 1 / 1 / 1 / 1 | 99 / 99 / 99 / 99 |
| later_start_a | 71 / 73 / 71 / 73 | 0 / 39 / 0 / 39 | 87 / 85 / 68 / 85 |
| noise_s0 | 16 / 6 / 16 / 6 | 43 / 32 / 43 / 31 | 135 / 2 / 0 / 2 |
| noise_s1 | 31 / 95 / 31 / 95 | 0 / 0 / 1 / 0 | 150 / 150 / 150 / 150 |
| noise_s2 | 77 / 121 / 77 / 119 | 8 / 1 / 9 / 1 | 150 / 150 / 150 / 150 |
| noise_s3 | 51 / 72 / 51 / 72 | 61 / 43 / 58 / 43 | 149 / 149 / 149 / 149 |
| noise_s4 | 56 / 0 / 56 / 0 | 9 / 0 / 9 / 0 | 150 / 150 / 150 / 150 |
| noise_s5 | 16 / 110 / 16 / 110 | 5 / 74 / 9 / 74 | 150 / 113 / 150 / 113 |
| no_bottom_bias | 0 / 37 / 0 / 37 | 44 / 85 / 46 / 85 | 121 / 14 / 0 / 14 |
| sum | 344 / 550 / 344 / 548 | 203 / 297 / 208 / 296 | 1539 / 1036 / 939 / 1036 |

The person occluder is not only harmful: it removes `side_3`'s wrong yaw on `noise_s0` and `noise_s4`
(56 -> 0), reduces `row_6`'s on six variants, and gives `row_5` its gain on `noise_s5`. Summed, the
harm is larger. Position means per variant are in `it062_arms.md`.

## 6. How often the cap acted

A person is "offered" once for every box stored while a confirmed person track is nearer to the camera
than that box's track (11 variants, arm C; arm N offers the same 7631 and refuses all).

| | offered | refused by the 1 m cap |
|---|---|---|
| all | 7631 | 1526 (20%) |
| person boxed in that image | 4320 | 0 |
| of those, the person's box cut by the image border | 753 | 0 |
| person not boxed in that image | 3311 | 1526; refused radius median 3 to 4.2 m per variant, largest 6.3 m |

| arm | boxes stored with a moved edge | of them with a person among the stored occluders |
|---|---|---|
| A | 2041 | 2021 |
| N | 1244 | 0 |
| C | 2034 | 1599 |

* The cap refuses a fifth of the offers and takes the person out of the occluder set of about 420 of
  2021 moved boxes; almost none of those boxes loses its moved edge (2041 -> 2034). An old person
  position was mostly *listed* among the occluders without being what moved the edge. This is the
  limitation it060 section 8 noted: the trace says which tracks were stored, not which moved an edge.
* Removing the person altogether removes about 800 of the 2041 moved boxes, and those carry the harm.
* **Partly visible persons**: 753 offers in 144 images had the person's box cut by the image border. The
  stated radius was within 1 m in every one, so the cap never treated a partly visible person
  differently from a whole one in these runs. The case the unit tests construct (boxed with the feet cut,
  radius over 1 m) did not occur.
* **For reading B**: in the 870 images in which a confirmed, boxed person was nearer than some stored
  box, the stated radius was never over 1 m. Images where the person is boxed but nearer than no stored
  box are not in this count; the official scorer's mean out-of-view radius (3.09 m) is equal in all arms.

## 7. Run time (recorded; not a criterion)

| | base | A | N | C |
|---|---|---|---|---|
| median step, mean of variants, ms | 489 | 1044 | 685 | 1067 |
| p95 step, mean of variants, ms | 958 | 2636 | 1927 | 2651 |
| official solve time, sum of 11, s | 950 | 2174 | 1513 | 2230 |

One run each, 4 jobs on 4 CPUs, not repeated. The baseline run shared the machine with the reference
solver's runs of its byte-identity check (45 solver runs against 23), at the same number of jobs. Without
the person, predicted occlusion costs about +200 ms on the median step instead of +555 ms.

## 8. What this does and does not establish

Established, on this recording and machine:

1. Limiting the person occluder to a stated radius of 1 m does not repair it060. The instruction as read
   (reading A) is implemented, tested and without effect on the result.
2. it060's harm to `side_3` and `row_6` comes from the person occluder (P1, P2), specifically from a
   person that is currently or very recently boxed.
3. `row_5`'s gain needs no person (P3) and is larger without it.

Not established:

* **Why a seen person's predicted silhouette harms.** Candidates, none tested: the body column leaves
  out the arms, so the real box is cut further than predicted and the two-sided edge pulls the fit; the
  person's floor position is off by tens of centimetres, which is many pixels at 3 to 5 m; the silhouette
  is fixed per box at storing time. A wider cylinder or a person-shaped occluder would be a new iteration
  with new criteria. "Ignoring the arms" in the instruction is the opposite direction from the first
  candidate.
* **That arm N would be accepted elsewhere.** It was a probe; it misses OA2 and the guardrail; its gain is
  `row_5` on four variants that share one path, one object behind one drum, as before.
* Anything about unseen recordings. One scene, one person, one path. The limits of P1 to P3 were chosen
  after seeing it060's per-object results.
* Reproducibility across machines: it060-style results moved by up to 91 wrong-yaw images on one object
  (`side_3`) between two machines, with the baseline moving by 2. Any threshold near that size is not
  safe across machines; the arms here were compared on one machine only.

## 9. For the owner

**Closed by the owner (2026-12-06)**: not pursued further now; nothing adopted. The question of the reading
was closed without choosing: reading A stays as implemented, reading B is not built. What remains is
recorded as a future plan in [research directions](research-directions.md), section 8. The table below is
as written before that decision.

| item | state |
|---|---|
| it062 (1 m cap) | inconclusive; equal to it060 in effect. Not adopted |
| it062a (no person occluder) | inconclusive: OA1, OA3, OA4, OA5 hold; OA2 misses by 1.8 mm; guardrail regressions (false positive +1 on three variants, one official duplicate). Not adopted |
| reading of the instruction | reading A implemented. Reading B (cap the *reported* radius of a seen person at 1 m) is flagged in 1.1 and not implemented; in these runs a boxed person's stated radius never exceeded 1 m, so it would not have acted either. Please confirm which was meant |
| a follow-up | the definitions allow none. If predicted occlusion is pursued, "static occluders only" is the variant with evidence; it would need its own definition and criteria, and the guardrail events (which do not come from the person) looked at first |
| parent of further drafts | `it001`; `solver/settings.json` unchanged |

## 10. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export PYTHONDONTWRITEBYTECODE=1
REPRO_FULL=1 REPRO_JOBS=4 .venv/bin/python -m unittest discover -s solver/tests -v
# the runner refuses an iteration whose result is recorded: for it001 and it060, work in a copy of
# the repository with experiments/results/<name>.json removed (see section 2)
for n in it001_baseline_dev11 it060_obs_predicted_occlusion it062a_probe_occlusion_no_person \
         it062_obs_occlusion_person_cap_1m; do
  .venv/bin/python experiments/run_iteration.py experiments/iterations/$n.json --jobs 4
done
P=experiments/results/it062_rerun_it001_baseline_dev11.json     # the it001 re-run, copied under that name
.venv/bin/python experiments/compare.py it062_obs_occlusion_person_cap_1m --parent $P --baseline $P \
    --out experiments/results/it062_obs_occlusion_person_cap_1m.compare.md
.venv/bin/python experiments/person_occluder_arms.py --runs experiments/runs --out it062_arms
```

The definition files changed after the run only in `status` and `decision`.
