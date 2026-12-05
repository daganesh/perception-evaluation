# it060: predicted occlusion in the box fit

One iteration of the [experiment plan](experiment-plan.md), drafted by the
[image feasibility study](image-feasibility.md). Parent and baseline: `it001_baseline_dev11`. Run once,
on the 11 development variants; held-out variants were not run; nothing was tuned or re-run for
accuracy. Run times were repeated, as rejection criterion OR3 asks.

## 0. Verdict and decision

**`compare.py`: meets rejection criteria. Decision (gate G2): rejected.** The parent stays `it001` and
`solver/settings.json` is unchanged.

* The only rejection criterion that fired is **OR3, run time**. A repeat confirmed it under the rule
  committed before the repeat (+609 ms with 6 jobs, limit +500 ms). With one job the difference is
  +412 ms, under the limit: **the rejection depends on how loaded the machine is.**
* It would not have been accepted without OR3: **OA1, OA2, OA4 and OA5 do not hold** and there are
  guardrail regressions. Had OR3 not counted, the decision would have been `inconclusive`, with the
  same effect (nothing adopted).
* Accuracy moved the right way on average, by less than the thresholds, and unevenly: `row_5` yaw is
  better on six of the eleven variants (much better on five) and unchanged on five; `side_3` gets worse
  in yaw.

## 1. What was run

* Definition rebased on `it001` and restated for 11 variants as in plan section 5.1, committed before
  implementing (`ba02c3a`); parameters `moved_edge_px` 2.0, `person_diameter_m` 0.5, `person_height_m`
  1.75, thresholds and rejection rules unchanged.
* Strategy `observation_model: predicted_occlusion` (`30a3bfc`): `solver/worldmodel/occlusion.py` and
  `observation.py`; contract change in [architecture](architecture.md), section 3. Causal; no ground
  truth; no new dependency; nothing imported from the analysis code.
* Tests: `solver/tests/test_occlusion.py` (geometry against dense boundary sampling on random scenes,
  including prisms behind the near plane; which tracks occlude; the moved edge is two-sided; the
  strategy acts, is causal on a prefix, and tracing changes nothing).
* Baseline unchanged: `REPRO_FULL=1`, 33 tests OK, byte-identical to `baseline/solve.py` on all 12
  non-held-out inputs, official instants and every image
  (`experiments/results/it060_reproduction_test.txt`).
* Run: commit `248dbde`, clean tree, 6 jobs, 966 s, no failures, identity validation passed, official
  and every-image submissions agree at every evaluation instant, inputs equal to `it001`'s.
  Python 3.13.13, numpy 2.2.6, scipy 1.15.3, 8 CPUs (4 performance, 4 efficiency), shared machine.

### Choices the definition left open (fixed before the run)

| point | choice | offline reference (`C1`) |
|---|---|---|
| "the estimate of that time" | the target's estimate when the box is stored, **before** the fit that first uses it; for a new track, its initial estimate | the estimate after that fit |
| occluders | confirmed tracks as they are at that moment; "nearer" is the floor distance from the camera to each footprint | the state after the step of that image |
| person | a 16-sided cylinder at the filter's position for that image, however long ago the person was last boxed | the same |
| nothing of the target left at storing time | no edge counts as moved | the same |
| a predicted visible box that vanishes during a fit | the fit's fixed residual of 5 on the moved edges | the same |

## 2. Pre-registered criteria

| id | criterion (11 variants) | measured (it001 -> it060) | holds |
|---|---|---|---|
| OA1 | wrong-yaw share (all images) -0.03 or more, mean | 0.182 -> 0.164 (-0.019) | **no** |
| OA2 | static position, all images, -5 mm or more, mean | 0.1204 -> 0.1155 (-4.9 mm) | **no** (by 0.1 mm) |
| OA3 | official in-view position not worse by > 5 mm | 0.141 -> 0.137 | yes |
| OA4 | wrong-yaw share not worse by > 0.01 on any noise seed | `s1` 0.138 -> 0.186, `s5` 0.132 -> 0.196; the other four better or equal | **no** |
| OA5 | no object worse by > 10 wrong-yaw images or 5 cm, any variant | `side_3` yaw on `s1` +64, `s3` +21, `s5` +49, `no_bottom_bias` +37; `row_6` yaw on `later_start_a` +39, `s5` +74; `back_2` yaw on `s4` +19; `row_3` position on `s1` +6.2 cm | **no** |
| OR1 | wrong-yaw share worse by > 0.01, mean | -0.019 | no |
| OR2 | official position worse by > 1 cm, mean | -4 mm | no |
| OR3 | median step time up by > 500 ms, mean | 517 -> 1208 ms (+691) as recorded; repeat +609 (section 5) | **yes** |
| guardrails | detection, memory, ids vs parent (= baseline) | official duplicates 0 -> 1 on `later_start_a` and `s5`; static false positives, all images, +1 on `identity`, `loop`, `later_start_a`, `s5` | **regression** |

Full tables: `experiments/results/it060_obs_predicted_occlusion.compare.md`.

**On the false positives.** They are single-image or two-image events of an extra container track, which
`it001` has as well: over the 11 variants all-images false positives go 14 -> 18 and duplicates 7 -> 4.
On `identity` and `loop` the event at 10.1 s changes from a duplicate to a false positive. The guardrail
has no tolerance and blocks acceptance regardless.

## 3. Results

### Means and sums over the 11 variants

| metric | it001 | it060 |
|---|---|---|
| official position mean / p95, m | 0.141 / 0.385 | 0.137 / 0.359 |
| official within 25 cm | 0.810 | 0.819 |
| official yaw mean, rad | 0.321 | 0.302 |
| official out-of-view position mean / p95, m | 0.087 / 0.311 | 0.080 / 0.267 |
| official false positives / duplicates (sum) | 13 / 0 | 13 / 2 |
| all-images position mean / p95, m | 0.120 / 0.363 | 0.115 / 0.331 |
| all-images position: boxed / remembered, m | 0.135 / 0.103 | 0.130 / 0.098 |
| wrong-yaw share: 11 / the 8 old / the 6 noise seeds | 0.182 / 0.148 / 0.224 | 0.164 / 0.119 / 0.216 |
| wrong-yaw object-images (sum) | 2702 | 2347 |
| longest wrong-yaw episode, images (mean of variants) | 129 | 101 |
| yaw flips (sum) | 142 | 123 |
| static missed / false positives / duplicates, all images (sum) | 105 / 14 / 7 | 105 / 18 / 4 |
| id switches, official / all images (sum) | 2 / 2 | 2 / 2 |
| person metrics (extra, missing, position, containment) | | equal on every variant |
| official observed/remembered status agreement (mean) | 1.0000 | 0.9994 |

### Per variant (it001 -> it060)

| variant | official position m | all-images position m | wrong-yaw share | wrong-yaw images | flips |
|---|---|---|---|---|---|
| identity | 0.113 -> 0.109 | 0.092 -> 0.087 | 0.117 -> 0.052 | 158 -> 71 | 25 -> 20 |
| loop | 0.097 -> 0.086 | 0.071 -> 0.060 | 0.114 -> 0.066 | 308 -> 177 | 25 -> 21 |
| speed_1p5 | 0.140 -> 0.136 | 0.121 -> 0.117 | 0.124 -> 0.124 | 112 -> 112 | 9 -> 9 |
| later_start_a | 0.111 -> 0.109 | 0.115 -> 0.110 | 0.183 -> 0.209 | 154 -> 176 | 7 -> 8 |
| noise_s0 | 0.134 -> 0.116 | 0.106 -> 0.088 | 0.198 -> 0.087 | 267 -> 118 | 14 -> 15 |
| noise_s1 | 0.129 -> 0.131 | 0.103 -> 0.104 | 0.138 -> 0.186 | 186 -> 250 | 5 -> 5 |
| noise_s2 | 0.144 -> 0.144 | 0.116 -> 0.116 | 0.182 -> 0.175 | 245 -> 236 | 10 -> 10 |
| noise_s3 | 0.148 -> 0.144 | 0.129 -> 0.127 | 0.359 -> 0.355 | 481 -> 475 | 10 -> 8 |
| noise_s4 | 0.177 -> 0.176 | 0.161 -> 0.159 | 0.333 -> 0.299 | 445 -> 399 | 14 -> 4 |
| noise_s5 | 0.136 -> 0.134 | 0.124 -> 0.122 | 0.132 -> 0.196 | 177 -> 263 | 14 -> 15 |
| no_bottom_bias | 0.223 -> 0.221 | 0.187 -> 0.181 | 0.125 -> 0.052 | 169 -> 70 | 9 -> 8 |

The gain in the mean wrong-yaw share comes from `identity`, `loop`, `noise_s0` and `no_bottom_bias`
(together more than the whole net change); `loop` contains `identity`'s path, so these are not four
independent successes.

### Per object (all images, over the 11 variants)

| object | wrong-yaw images (sum) | position mean, m (mean of variants) | position p95, m | flips (sum) | boxes with a moved edge |
|---|---|---|---|---|---|
| row_5 | **1535 -> 999** | **0.259 -> 0.222** | 0.392 -> 0.329 | 11 -> 20 | 810 of 959 (787 on `xmin`) |
| row_6 | 203 -> 251 | 0.200 -> 0.194 | 0.418 -> 0.393 | 52 -> 28 | 347 of 1159 |
| side_3 | **342 -> 459** | 0.082 -> 0.076 | 0.179 -> 0.165 | 38 -> 33 | 188 of 866 |
| back_2 | 232 -> 248 | 0.080 -> 0.084 | 0.198 -> 0.209 | 6 -> 7 | 48 of 1262 |
| back_3 | 0 -> 0 | 0.164 -> 0.157 | 0.340 -> 0.334 | 0 -> 0 | 162 of 1229 |
| row_4 | 0 -> 0 | 0.124 -> 0.116 | 0.296 -> 0.296 | 0 -> 0 | 256 of 1049 |
| row_3 | 0 -> 0 | 0.140 -> 0.146 | 0.269 -> 0.272 | 0 -> 0 | 163 of 1171 |
| row_2 | 90 -> 90 | 0.061 -> 0.061 | 0.133 -> 0.133 | 21 -> 21 | 4 of 1083 |
| side_1 | 300 -> 300 | 0.074 -> 0.074 | 0.143 -> 0.143 | 14 -> 14 | 0 of 128 |
| side_2 | 0 -> 0 | 0.033 -> 0.033 | 0.075 -> 0.075 | 0 -> 0 | 0 of 478 |
| back_1, row_1 | 0 -> 0 | unchanged | unchanged | 0 -> 0 | 0 of 304 |

Boxes are counted over all static tracks that matched the object (nearest true object of the class
within 1 m of the track's final estimate); another 62 of 290 boxes of tracks near no object had a moved
edge.

### row_5, row_6, side_3 per variant

| variant | row_5 wrong-yaw images | row_5 position m | row_6 wrong-yaw images | row_6 position m | side_3 wrong-yaw images | side_3 position m |
|---|---|---|---|---|---|---|
| identity | 99 -> 9 | 0.210 -> 0.108 | 16 -> 14 | 0.173 -> 0.195 | 10 -> 15 | 0.049 -> 0.056 |
| loop | 249 -> 115 | 0.175 -> 0.099 | 16 -> 14 | 0.114 -> 0.104 | 10 -> 15 | 0.050 -> 0.041 |
| speed_1p5 | 99 -> 99 | 0.262 -> 0.271 | 1 -> 1 | 0.314 -> 0.274 | 6 -> 6 | 0.114 -> 0.126 |
| later_start_a | 83 -> 64 | 0.198 -> 0.194 | 0 -> 39 | 0.100 -> 0.110 | 71 -> 73 | 0.069 -> 0.039 |
| noise_s0 | 135 -> 0 | 0.324 -> 0.168 | 43 -> 31 | 0.098 -> 0.099 | 14 -> 6 | 0.064 -> 0.039 |
| noise_s1 | 150 -> 150 | 0.337 -> 0.303 | 0 -> 0 | 0.117 -> 0.097 | 31 -> 95 | 0.062 -> 0.064 |
| noise_s2 | 150 -> 150 | 0.319 -> 0.337 | 8 -> 1 | 0.205 -> 0.202 | 77 -> 75 | 0.081 -> 0.059 |
| noise_s3 | 149 -> 149 | 0.283 -> 0.291 | 61 -> 43 | 0.198 -> 0.213 | 51 -> 72 | 0.090 -> 0.070 |
| noise_s4 | 150 -> 150 | 0.293 -> 0.327 | 9 -> 0 | 0.363 -> 0.363 | 56 -> 0 | 0.064 -> 0.056 |
| noise_s5 | 150 -> 113 | 0.272 -> 0.211 | 5 -> 79 | 0.136 -> 0.167 | 16 -> 65 | 0.119 -> 0.142 |
| no_bottom_bias | 121 -> 0 | 0.171 -> 0.130 | 44 -> 29 | 0.383 -> 0.308 | 0 -> 37 | 0.142 -> 0.150 |

**Post hoc, from the traces** (not a criterion): why `row_5` stays wrong on some variants although most
of its boxes have a moved edge. Among the fits whose starts ended in both orientations, the wrong
orientation still had the lower cost on 97% (`speed_1p5`, 35 fits), 100% (`s1`, 37; `s2`, 4; `s3`, 13;
`s4`, 2) and 64% (`s5`, 36), against 4% to 46% on the other five. So on those variants the changed cost
itself still prefers the wrong turn; it is not only the selection rule holding on. The fit counts on
`s2` and `s4` are very small, and why the cost differs between seeds was not examined.

## 4. Did the offline result carry over?

Offline (`C1`) compared two candidate fits at every fifth image of an `it000` run; this is a run of the
modified solver on every image, so the numbers are comparable in direction, not in size.

| offline finding | online | carried over? |
|---|---|---|
| `row_5` position better on `identity` (0.215 -> 0.137), `noise_s0` (0.320 -> 0.191), `later_start_a` (0.201 -> 0.162) | 0.210 -> 0.108, 0.324 -> 0.168, 0.198 -> 0.194; mean of 11: 0.259 -> 0.222 | on two of the three; barely on `later_start_a`; worse on `speed_1p5`, `s2`, `s3`, `s4` |
| yaw better on `identity` (wrong object-images if the candidate chose: 30 -> 23), `noise_s0` (53 -> 44), worse on `later_start_a` (30 -> 49) | wrong-yaw images 158 -> 71, 267 -> 118, 154 -> 176 | same signs, larger gains on the two good ones |
| `row_6` worse on `later_start_a` | yaw 0 -> 39 images, position +1 cm | yes |
| `side_3` position worse on `later_start_a` | position 0.069 -> 0.039 there; yaw worse on four other variants | no (different variants, different quantity) |
| `row_2`, `side_1`, `side_2` untouched | metrics equal on every variant; 4 boxes of `row_2` got a moved edge over the 11 | yes |
| run time up, seconds per fit offline | median step 2.3 times `it001`'s as recorded | yes |

## 5. Run time

| measurement | it001 mean median step | it060 | difference |
|---|---|---|---|
| recorded, separate runs under different loads (it060: load 5 to 20) | 517 ms | 1208 ms | +691 ms |
| **repeat, paired, 6 jobs** (decides OR3; load 6 to 31) | 563 ms | 1171 ms | **+609 ms** |
| repeat, paired, 1 job (information; 1-minute load 7.8 at the start, 3.0 at the end) | 331 ms | 744 ms | +412 ms |

* Mean p95 step time, recorded: 1.02 -> 3.05 s; largest step 7.6 s (`loop`). Sum of official solve times
  over the 11 variants: 970 -> 2536 s recorded; in the one-job repeat (every image) 623 -> 1595 s.
* Per variant, one job, the median differences range from +276 to +840 ms (`loop`).
* Every `it060` output of both repeats is byte-identical to the recorded run's.
* Repeat protocol and rule: `experiments/repeat_step_time.py` (committed before measuring, `3ecdebb`);
  data: `experiments/results/it060_obs_predicted_occlusion_timing_jobs{6,1}.json`. Another session's
  processes shared the machine during the run and the six-job repeat.
* The implementation is exact polygon geometry vectorised over a fit's boxes, in numpy. The overhead is
  mostly many small array calls inside the optimiser, so compiled geometry or an analytic Jacobian would
  probably reduce it a lot; neither was tried (no new dependency, no work after seeing the result).

## 6. Range-banded yaw and nearest-footprint distance (recorded only, not criteria)

Definitions: [image feasibility](image-feasibility.md), sections 1.1, 8 and 9; the bands and tolerances
are an assumption. Computed with that study's tooling on both runs, 11 variants
(`experiments/results/it060_yaw_range.md`, `it060_surface_distance_it001.md`, `..._it060.md`).

| band (tolerance), all images | n | yaw within tolerance | over 45 deg | error median / p90, deg |
|---|---|---|---|---|
| near < 4 m (10 deg) | 4202 | 86.7% -> 86.7% | 312 -> 312 | 2.6 / 20.0 -> 2.6 / 20.0 |
| mid 4-8 m (20 deg) | 3918 | 85.7% -> **83.4%** | 556 -> 616 | 6.6 / 77.7 -> 7.0 / 81.7 |
| far > 8 m (45 deg) | 7175 | 74.3% -> **80.1%** | 1834 -> 1419 | 8.5 / 80.2 -> 9.2 / 79.2 |

Official instants: near 87.1% -> 87.1%, mid 86.9% -> 84.7%, far 74.4% -> 79.9%. By object (all images):
far `row_5` 10% -> 41%, far `side_3` 99% -> 86%, mid `side_3` 71% -> 64%, far `row_6` 88% -> 85%; near
objects (`row_2`, `side_1`, `side_2`) unchanged.

**Yaw lock** (objects approached by at least 1 m, within 10 deg through the closest approach): 74 -> 70
of 98 variant-objects. `row_5` now locks on five variants where it never did; locks are lost for `row_6`
(`later_start_a`, `s0`, `s1`, `s2`, `s5`), `side_3` (`s3`, `s5`), `back_3` and `row_3` (`identity`,
`loop`); `row_3` and `back_2` gain one each (`s0`, `s3`).

| static objects, all images | it001 | it060 |
|---|---|---|
| centre error mean / p95, m | 0.116 / 0.358 | 0.110 / 0.346 |
| nearest-footprint distance, absolute mean / p95, m | 0.117 / 0.341 | 0.114 / 0.325 |
| nearest-footprint distance, signed mean (positive: believed farther) | +0.070 | +0.069 |
| share overestimated by > 10 cm | 34.4% | 34.8% |
| position of the nearest point, mean, m | 0.175 | **0.189** |

The nearest distance barely improves, and where the nearest point *is* gets worse on average: `row_5`
0.335 -> 0.277 m, but `row_6` 0.299 -> 0.439 m and `back_3` 0.272 -> 0.336 m. `row_6` and `back_3`
changed in ways the centre metrics do not show.

Read without the declared criteria, this says the gain is far away (where the tolerance is loose) and
the mid band got worse; nothing changes near.

## 7. Expectations that failed

1. **`row_5` better**: only on average. Yaw is unchanged on `speed_1p5` and `s1` to `s4`; position is
   worse on `speed_1p5`, `s2`, `s3`, `s4`.
2. **Others not harmed**: not stated as an expectation for them, but `side_3` yaw gets clearly worse
   (342 -> 459 images) and `row_6` swings both ways (`s5` +74).
3. **OA4 (seeds)**: two of six seeds clearly worse. OA1 was expected to be at risk and failed.
4. **Fewer flips on the target**: `row_5` flips 11 -> 20, although flips in total fall (142 -> 123,
   mostly `row_6`).
5. Held: `row_2`, `side_1`, `side_2` unchanged; run time up.

## 8. Limitations

* One recording, one scene. The variants are not independent; `row_5` behind one drum carries most of
  any gain, as before.
* Occluders are the world model's own estimates, fixed per box at storing time, often early and poor.
  A box stored before the occluder was confirmed never gets it. A second track of the target itself was
  among the stored nearer tracks on 19 of 2040 moved boxes on tracks of all kinds; the trace records
  which tracks were stored, not which one moved which edge, so how often that bent an edge is unknown.
* The person track was among the stored occluders on almost every moved box (it is usually nearer);
  its coasting position is used however old. Its effect was not isolated, nor was any single choice of
  section 1.
* No ablation says why `side_3` and `row_6` get worse. A wrong occluder estimate is a plausible cause
  and is not established; offline, true occluders also made `side_3` worse.
* Arms, walls and anything not tracked are not predicted.
* `experiments/fit_cost.py` and the image-feasibility replay rebuild boxes from a trace **without**
  stored occluders; their costs on an `it060` run would be the baseline's, so they were not used on it.
* Run times come from one shared laptop-class machine. The OR3 outcome flips between six jobs and one.
* A rejected iteration's criteria say nothing about unseen recordings either way; no scene generator
  exists.

## 9. For the owner

| item | state |
|---|---|
| it060 | rejected (OR3, confirmed with six jobs; acceptance fails independently) |
| parent of further drafts | `it001`; `solver/settings.json` unchanged (gate G3) |
| it061 (`planned`, parent `it060`) | its gate says: rebase on `it001`, with the baseline observation model, before approval. Not done, not run |
| a follow-up on predicted occlusion | the definition allows no follow-up values. A cheaper or more selective version would be a **new** iteration with new criteria; its evidence would again rest on one object |

## 10. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export PYTHONDONTWRITEBYTECODE=1        # and no PYTHONPATH from the shell
REPRO_FULL=1 REPRO_JOBS=6 .venv/bin/python -m unittest discover -s solver/tests -v
# at 248dbde (definition "ready"):
.venv/bin/python experiments/run_iteration.py experiments/iterations/it060_obs_predicted_occlusion.json --jobs 6
.venv/bin/python experiments/compare.py it060_obs_predicted_occlusion \
    --out experiments/results/it060_obs_predicted_occlusion.compare.md
.venv/bin/python experiments/repeat_step_time.py experiments/runs/it060_obs_predicted_occlusion \
    it001_baseline_dev11 --jobs 6 --tag jobs6        # then --jobs 1 --tag jobs1
# section 6: RUNS holds both run folders
.venv/bin/python experiments/image_feasibility/yaw_range.py RUNS --base it001_baseline_dev11 \
    --runs it060_obs_predicted_occlusion --out it060_yaw_range
.venv/bin/python experiments/image_feasibility/surface_distance.py RUNS/<name> --out it060_surface_distance_<it001|it060>
```

The definition file changed after the run only in `status` and `decision`, so a `compare.py` re-run
notes that it changed.
