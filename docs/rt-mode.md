# Real-time mode (`--rt`): path selection per track and image

Status: **`--rt` averages 58 ms per step (about 17 images per second) with four free CPUs, and 90 ms
(about 11 per second) on one CPU; the default takes 409 ms. No loss in any mean accuracy metric**
(sections 10, 11). With four CPUs every development variant is under 100 ms on average (the original
recording: 70 ms); on one CPU four variants are above it (the original recording: 119 ms). The
95th-percentile step is about 140 ms with four CPUs and 240 ms with one, so this is 10 Hz on average,
not a hard real-time guarantee. The mode stays off unless `--rt` is given. History: path selection alone
(section 5) halved the work but was inconclusive on one per-object criterion and did not help under a
hard deadline; frozen sizes (sections 7, 8) were rejected; the push to 10 Hz (sections 9 to 11) added a
batched Jacobian, cheaper refine fits, a shorter fan phase and parallel fitting. Every definition was
committed before its measurement.

`python solver/solve.py <input_folder> <submission_file> --rt` turns the mode on. Without the flag the
program is unchanged and its output stays byte-identical to `baseline/solve.py`
(`solver/tests/test_reproduction.py`). (Since 2026-12-06 the program also applies the default flag
`person_three_boxes` in both modes; "the default" and "byte-identical" on this page refer to the program
with `--no-flag person_three_boxes`. The flag `box_refine` is off by default with `--rt` (with it, 6 fps
instead of 25: [box refinement by default](box-refine-default.md) 2.2). See [architecture](architecture.md),
"Settings".) The thresholds live in the `rt` section of `solver/settings.json`
(one program, one set of settings); an experiment turns the mode on with `"rt": {"enabled": true, ...}`
in its settings, which is what the flag does.

## 1. What is known, and what the mode does with it

| Clue (source) | Use |
|---|---|
| The step is about 0.5 s against a 10 Hz camera, 99% of it in the static fit (`docs/evidence/outputs/profile.txt`) | Only the static fit is touched |
| Extra starts are 64% of optimiser runs; past 6 boxes the previous estimate wins 99% of fits (`starts.txt`) | Extra starts only when exploration is *due* (section 2) |
| Quarter-turn starts every `flip_every`-th box however settled the track | Same rule: they are extra starts |
| The fan of ranges is run on every border-cut box at any age | Same rule |
| Past 20 boxes a fit moves the estimate by less than 4 cm in 90% of fits (default solver, `session_a`, traced) | A box the estimate already explains may be stored without refitting |

Not used: a cheaper Jacobian, fewer `max_nfev`, compiled geometry. They would reduce the cost of each
optimiser run and are independent of choosing which runs to do; the owner asked for the second.

## 2. Path rules

Every box attributed to a static track is stored as before. What changes is the work done with it. The
mode wraps the configured `start_generation` strategy and returns one of three start lists:

| Path | Starts handed to the fit | Optimiser runs |
|---|---|---|
| `skip` | none: the estimate is kept, the box waits for the next fit | 0 |
| `refine` | the previous estimate only | 1 |
| `full` | exactly what the configured strategy returns at this box (the default behaviour) | 1 or more |

So the mode only removes work: every optimiser run it does is one the default would also have started at
that box. Rules, first match wins (`hits` counts the new box):

1. `full` if `hits <= multistart_hits` (young), if the track has no exploration on record, or if the
   track just absorbed another track (merge).
2. `full` if the last exploration left the track **unsettled**.
3. `full` if the new box contradicts the estimate: innovation above `explore_innovation`.
4. `full` if the **viewpoint** moved since the last exploration: the bearing from the object to the camera
   by `explore_bearing_deg` or more, or the range by a factor `explore_range_ratio` or more.
5. `full` if `explore_max_boxes` boxes have been stored since the last exploration (backstop).
6. `skip` if `hits >= skip_min_hits`, the innovation is at most `skip_innovation`, and fewer than
   `skip_max_run` boxes in a row have been skipped.
7. `refine` otherwise.

Signals (all from quantities the solver already has; no ground truth, nothing from later images):

* **Innovation**: the largest of the four edge residuals of the new box against the box predicted from
  the current estimate, in units of the observation model's edge sigma, with the fit's own treatment of
  flagged edges (one-sided where an edge is flagged occluded) and of a missing prediction (5). One
  projection of one pose; it is not a residual evaluation of the fit and is counted separately.
* **Exploration**: a `full` fit in which the configured strategy offered at least one extra start. It
  leaves the track **settled** if the previous estimate's minimum was chosen and every extra start either
  failed, ended in the same minimum (reported position within `same_minimum_m` and reported yaw within
  `same_minimum_deg`), or ended at least `settled_gap` higher in cost. Otherwise unsettled: an extra
  start won, or a different minimum is within the gap. An unsettled track gets the default's work on
  every box until an exploration settles it.
* If rules 2 to 5 ask for exploration and the configured strategy offers no extra start on `flip_every`
  boxes in a row (a drum whose box is not cut has none), there is nothing to explore: the track is
  recorded as explored and settled at that box.
* **Cut and occluded boxes** are not a rule of their own. A cut box makes the default add the fan; here it
  does so only when exploration is due. Flagged edges enter through the innovation (one-sided).

### Thresholds (`solver/settings.json`, section `rt`)

| Key | Value | Reason |
|---|---|---|
| `skip_min_hits` | 20 | from 20 boxes on, 90% of the default's fits move the estimate < 4 cm (`session_a`) |
| `skip_innovation` | 2.0 | every edge within 2 sigma: the box is consistent with the estimate |
| `skip_max_run` | 4 | at least every fifth box (0.5 s) is fitted, so a stored box waits at most 0.4 s |
| `explore_innovation` | 4.0 | an edge 4 sigma off is not noise under the observation model |
| `explore_bearing_deg` | 10.0 | a new side of the footprint comes into view; near objects reach it in about 0.5 s |
| `explore_range_ratio` | 1.25 | the box grew or shrank by a quarter |
| `explore_max_boxes` | 20 | never more than 2 s of boxes without trying the other minima |
| `settled_gap` | 1.0 | equal to `switch_margin`: a different minimum closer than the margin that would let it win |
| `same_minimum_m`, `same_minimum_deg` | 0.05, 10.0 | below the scorer's tightest position tolerance (10 cm) and the near yaw tolerance |

How they were chosen: from the clues above and from the trace of the **default** solver on `session_a`
(which is also the `identity` development variant): on tracks older than 6 boxes, 508 of 935 fits had
extra starts; 74% of those had every extra start end within 0.01 of the incumbent's cost; 394 of 508
would count as settled under the definition above; 2 of the 8 wins of an extra start followed a fit that
would have counted as settled. No value was tried in `--rt` mode on any variant before this commit; unit
tests run the mode on 12- and 30-image prefixes to check the mechanics, not accuracy.

## 3. How it is measured

* Iteration `it070_rt_path_selection` (parent `it001_baseline_dev11`, the default settings) on the 11
  development variants with `experiments/run_iteration.py`, compared with `experiments/compare.py`.
  Held-out variants are not run. The `it001` run folder is regenerated from the same commit (its
  recorded result is not replaced; the regenerated one is checked against it).
* **Work**, deterministic, from the traces of the every-image runs: residual evaluations per step (every
  call of the fit's residual function: optimiser steps, finite-difference Jacobian columns and the fan's
  candidate costs), optimiser runs per step, fits with at least one run per step, and the number of
  innovation projections. Identical on every repeat; the report says so if two runs disagree.
* **Wall time** next to it: the recorded step times of both runs, and a paired repeat under one load
  (`experiments/repeat_step_time.py`). Reported with the load averages; it decides nothing.
* **Paths**: per variant, the count of `skip` / `refine` / `full` and the reason for each `full`; per
  image in `experiments/results/it070_rt_paths.json`.
* **Where accuracy changed**: the compare tool's per-variant and per-object tables, wrong-yaw episodes
  and guardrails, favourable or not.

## 4. Acceptance, fixed before measuring

What may be lost for what: **up to 5 mm of mean position error and one point of wrong-yaw share, for at
least half the work.**

Accepted if all hold (deltas are `--rt` minus default, mean over the 11 variants unless stated):

| Id | Criterion |
|---|---|
| RA1 | residual evaluations per step: mean of the 11 per-variant ratios rt / default at most 0.50 |
| RA2 | `off_pos_mean` (official, in view) not worse by more than 0.005 m |
| RA3 | `af_pos_mean` (static, every image) not worse by more than 0.005 m |
| RA4 | `af_yaw45_share` (wrong yaw, every image) not worse by more than 0.01 |
| RA5 | `off_yaw_mean` not worse by more than 0.02 rad |
| RA6 | no object gains more than 10 wrong-yaw images or 5 cm of mean position error on any variant |
| RA7 | no guardrail regression (found, false positives, duplicates, missed, memory, id switches) on any variant |

Rejected if any holds: RR1 `off_pos_mean` worse by more than 0.01 m; RR2 `af_yaw45_share` worse by more
than 0.02; RR3 the work ratio of RA1 above 0.67 (less than a third saved). Anything else is
**inconclusive** and reported as such. RA2 to RA6 and RR1, RR2 are in the iteration definition and
evaluated by the compare tool; RA1, RA7 and RR3 by `experiments/rt_report.py` and the compare tool's
guardrail section.

Expectation, stated in advance: work falls to between a third and a half of the default's. That is
about 0.2 s per step where the default needs 0.5 s, so **10 Hz is not expected to be reached** by path
selection alone; the share of steps under 100 ms is reported, not required.

Known limits before any result: the thresholds come from one recording; the 11 variants share one scene;
the innovation uses the unoccluded projection also when another observation model (`predicted_occlusion`)
is configured.

## 5. Results

Iteration `it070_rt_path_selection` against `it001_baseline_dev11` **regenerated on the same machine and
commit** (`f59596c`, x86-64 Linux, 4 CPUs, 4 jobs), 11 development variants, held-out variants not run.
Files: `experiments/results/it070_rt_path_selection.json`, `.compare.md`, `_rt_report.md`,
`_rt_report_paths.json` (path of every track at every image), `_timing_jobs{4,1}.json`,
`_rt_deadline.md`, `_rt_deadline_proportional.md`.

### 5.1 The default does not reproduce across machines

The regenerated default is byte-identical to `baseline/solve.py` on all 11 variants on this machine, but
it is **not** equal to the recorded `it001` result, which came from an arm64 Mac: the runner's identity
validation against the recorded baseline summary fails, and metrics differ by up to 1 mm of mean
position, 0.012 rad of official yaw and 4 wrong-yaw images on a variant (means over the 11: position
+0.2 mm, wrong-yaw share +0.0006). Same Python packages; the difference is floating point. The recorded
`it001` file is left as it is, and everything below uses the regenerated run as the reference
(`compare.py it070_rt_path_selection --parent experiments/runs/it001_baseline_dev11/summary.json`).
This is the noise floor of any comparison made across machines.

### 5.2 Criteria

| Id | Criterion | Value | Holds |
|---|---|---|---|
| RA1 | residual-evaluation ratio at most 0.50 | **0.497** (per variant 0.407 to 0.535) | yes, barely |
| RA2 | `off_pos_mean` not worse by more than 0.005 m | 0.1412 -> 0.1403 (-0.0008) | yes |
| RA3 | `af_pos_mean` not worse by more than 0.005 m | 0.1206 -> 0.1183 (-0.0022) | yes |
| RA4 | `af_yaw45_share` not worse by more than 0.01 | 0.1828 -> 0.1769 (-0.0059) | yes |
| RA5 | `off_yaw_mean` not worse by more than 0.02 rad | 0.3222 -> 0.3273 (+0.0052) | yes |
| RA6 | no object gains more than 10 wrong-yaw images or 5 cm | `later_start_a` row_5 +18, `noise_s0` side_3 +12, `noise_s4` back_2 +37 | **no** |
| RA7 | no guardrail regression | none on any variant | yes |
| RR1, RR2, RR3 | rejection | not triggered | - |

**Verdict by the rules of section 4: inconclusive.** Not accepted (RA6), not rejected.

### 5.3 Work (deterministic) and wall time

| Per step, mean over the 11 variants | default | `--rt` | ratio |
|---|---|---|---|
| residual evaluations | 1303 | 643 | 0.497 |
| optimiser runs | 16.3 | 8.4 | 0.52 |
| tracks with at least one optimiser run | 5.8 | 4.4 | 0.76 |
| step time p50, recorded runs (separate loads) | 406 ms | 147 ms | 0.36 |
| step time p50, paired repeat, 4 jobs (load 1.8 to 2.3) | 412 ms | 150 ms | 0.37 |
| step time p50, paired repeat, 1 job (load 2.3 to 1.0) | 391 ms | 142 ms | 0.37 |
| step time p95, paired repeat, 1 job | 712 ms | 494 ms | 0.69 |

* The work counts were identical in the recorded run and both repeats, on every variant and both
  settings; every repeat reproduced the recorded outputs byte for byte.
* The median step falls more than the work (0.37 against 0.50) because the saving is in the many ordinary
  steps; the expensive steps are births and young tracks, which the mode leaves alone, so p95 falls
  little and the largest step is unchanged (about 1.1 to 1.4 s).
* **10 Hz is not reached**, as expected: in the one-job repeat 19% to 43% of steps finish within 100 ms (default: 0% to 7%).
* The innovation costs one single-pose projection per decision (590 to 1938 per run), not counted as
  residual evaluations; it is inside the wall times.

### 5.4 Paths

Of 9976 boxes attributed to static tracks: **skip 2371 (24%), refine 4557 (46%), full 3048 (31%)**.
Reasons for `full`: young 1126, unsettled 917, innovation 746, backstop 177, viewpoint 82. Per variant,
skip ranges from 17% (noise seeds) to 32% (`loop`); the noise variants skip less and explore more on
innovation, as they should. The viewpoint rule almost never fires on this trajectory; the backstop does
its work instead. Per variant: `_rt_report.md`; per image: `_rt_report_paths.json`.

### 5.5 Where accuracy changed

Means move by less than the seed spread, but individual objects move a lot, in both directions:

| Variant | Object | Wrong-yaw images, default -> rt | Position mean, m |
|---|---|---|---|
| `noise_s4` | side_1 | 140 -> **0** | 0.202 -> 0.045 |
| `noise_s4` | side_3 | 56 -> 25 | 0.064 -> 0.073 |
| `noise_s0` | back_2 | 64 -> 54 | 0.055 -> 0.056 |
| `identity`, `loop` | row_6 | 16 -> 13 (flips 12 -> 6) | `loop`: 0.113 -> 0.135 |
| `speed_1p5`, `noise_s0`, `noise_s3` | back_3 | 0 -> 0 | 0.102 -> 0.062, 0.160 -> 0.100, 0.215 -> 0.170 |
| `noise_s4` | back_2 | 84 -> **121** | 0.083 -> 0.088 |
| `later_start_a` | row_5 | 87 -> **105** (longest episode 63 -> 105) | 0.199 -> 0.216 |
| `noise_s0` | side_3 | 16 -> **28** | 0.064 -> 0.070 |
| `noise_s5` | row_2 | 5 -> 14 | 0.068 -> 0.100 |

Unfavourable, per variant: `later_start_a` wrong-yaw share 0.188 -> 0.210 and official yaw 0.292 ->
0.325 rad; `noise_s4` official yaw 0.416 -> 0.477 rad although its all-image wrong-yaw share falls
0.333 -> 0.241; `noise_s5` position +5 mm (official) and +4 mm (all images). Yaw flips fall on 5
variants and rise on one (`noise_s1` 5 -> 7). The full list is in the compare file ("Accuracy worse than
parent").

**The confidence signals do not predict when the default changes its mind.** On tracks older than 6
boxes the default switched to another start's minimum 70 times over the 11 variants. At the same image
and track, the mode was on the `full` path in 29 cases, on `refine` in 28 and on `skip` in 13 (the two
runs diverge after their first difference, so this is indicative). The mode made 43 such switches in
total. So in more than half of the cases a switch the default makes arrives while the track counts as
settled with a consistent box. Some of those switches are corrections and some are the default leaving a
right yaw, which is why objects move in both directions and the means do not. What this shows is that
the mode changes *which* quarter-turn outcome a bistable object gets, not that it is as good as the
default on each object.

### 5.6 Deadline-aware replay (section 6)

Cost model from the one-job repeat (1716 default steps): `C` = 0.250 ms per residual evaluation, `F` =
99.7 ms, R^2 = 0.66. Means over 11 variants, snapshots at every image:

| Cost scale | Settings | Images processed of 151 | Static instances missed | Official recall | `af_pos_mean` m | `af_yaw45_share` | State age ms |
|---|---|---|---|---|---|---|---|
| no deadline | default | 151 | 9.5 | 0.995 | 0.121 | 0.183 | 0 |
| no deadline | rt | 151 | 9.5 | 0.995 | 0.118 | 0.177 | 0 |
| 1 | default | 25.8 | 1076 | 0.353 | 0.180 | 0.169 | 948 |
| 1 | rt | 28.2 | 1069 | 0.365 | 0.180 | 0.163 | 913 |
| 0.5 | default | 55.4 | 321 | 0.808 | 0.150 | 0.197 | 411 |
| 0.5 | rt | 76.9 | 300 | 0.818 | 0.143 | 0.210 | 327 |
| 0.25 | default | 101.0 | 92 | 0.936 | 0.139 | 0.195 | 199 |
| 0.25 | rt | 136.0 | 89 | 0.939 | 0.129 | 0.189 | 144 |

* **At today's cost the mode does not rescue a real-time run.** Both settings process about one image
  in five or six and lose most objects (recall 0.35 and 0.37). When images are dropped, a new track
  rarely collects three boxes within 0.65 s, so tracks die tentative and are born again; the model stays
  in the young phase, where the mode does the default's work. The step in the replay is 546 ms against
  586 ms, not 0.37 of it. The saving measured in 5.3 exists only once tracks are established.
* With the step four times cheaper the mode processes 136 of 151 images against 101 and position is
  1 cm better (0.129 against 0.139 m), yet about 90 object-instances are still missed against 9.5 without
  a deadline, mostly because a snapshot never shows the step its own image started.
* The intercept of the cost model is a weakness: 99.7 ms for a step with no fitting is not real (a
  single line fits poorly because the cost of a residual evaluation grows with the number of boxes in the
  fit). A second replay with a proportional model (0.326 ms per evaluation, no intercept; **added after
  seeing the first, not pre-declared**) gives the same picture: scale 1 recall 0.317 against 0.333; scale
  0.25 processed 100 against 135, position 0.144 against 0.131 m (`_rt_deadline_proportional.md`).
* False positives rise slightly with the mode in some replays (official 0.8 -> 2.2 per variant at scale
  0.25).

### 5.7 What this does and does not establish

* Established on these 11 variants: path selection halves the residual evaluations and brings the
  median step to about 0.37 of the default's with no loss in any mean and no guardrail regression.
* Not established: per-object equivalence (RA6 fails); behaviour on another scene or trajectory (one
  scene, thresholds from one recording); real-time operation. The held-out variants were not run.
* The limit for 10 Hz is not the settled tracks any more but births, young tracks and the cost of one
  optimiser run (finite-difference Jacobian, `project_prism`), which this mode leaves untouched, and
  the track lifecycle's time constants (`tentative_ttl`), which assume every image is processed.
* Not tuned after the result. Candidates if the owner wants a second iteration, each to be declared
  first: explore on the default's cadence while a track's last switch is recent; let the mode act on
  young tracks under time pressure; an analytic Jacobian (independent of path selection).

## 6. Deadline-aware replay (optional; defined before it was run)

Sections 1 to 5 treat every image as processed however long a step takes. A robot cannot: while a step
runs, new images arrive. `experiments/rt_deadline.py` replays each variant against a clock, for the
default and for `--rt`:

* an image that arrives while a step is still running is dropped;
* a step that starts at image time `t` ends at `t + F + C x (residual evaluations of the step)`;
* a snapshot shows the state after the last step that had ended by its instant (people advanced to the
  instant, robot frame of the instant). The step that an image starts is therefore never visible at that
  image's own instant.

The clock is a cost model, not the wall clock, so the replay is deterministic. `C` and `F` are the slope
and intercept of a least-squares line of step time on residual evaluations over all steps of the default
in the one-job paired repeat (measured after sections 1 to 4, before this replay is run; the values are
recorded with the result). The replay is also run with the cost scaled by 0.5 and 0.25, to show what a
proportionally cheaper step would give. Snapshots at every image are scored with both metric sets. There
is no criterion: the replay expresses the saving as accuracy and is reported whatever it shows. Expected:
the default, at about five image periods per step, loses objects that need three boxes within 0.65 s to
be confirmed; `--rt` processes more images and should lose fewer.

## 7. Frozen sizes on the refine path (`it071`; defined before it was implemented or run)

Idea (owner): when an object's geometry is known with confidence, stop fitting `l, w, h` and adjust
`x, y, yaw` only (`x, y` for a drum). With finite-difference Jacobians an optimiser iteration costs one
residual evaluation plus one per free parameter, so a box goes from 7 to 4 per iteration and a drum from
5 to 3.

Evidence looked at before defining it (the default's traces on the 11 development variants, fits won by
the previous estimate): sizes do not stop moving with age. Past 50 boxes the largest of the three size
changes is 0.4 cm at the median but above 1 cm in 29% of fits (90th percentile 2.8 cm), about as much as
the position moves. Size and range trade off in one camera, so a wrong frozen size goes into position.
Age alone is therefore not the test.

**Rule.** Only on the `refine` path of section 2 (the track is settled, the box neither contradicts the
estimate nor is skipped). The one optimiser run keeps `l, w, h` at their current values if all hold:

1. `hits >= freeze_min_hits`;
2. over the last `freeze_window` + 1 fits in which the sizes were free and a result was taken, no size
   changed by more than `freeze_size_tol_m` (largest minus smallest, each of the three);
3. the boxes of the track span at least `freeze_bearing_deg` of bearing from the object to the camera
   (size and range are separated by parallax, not by the size prior alone);
4. fewer than `freeze_max_run` frozen fits in a row: the next `refine` fits all parameters again, so the
   sizes can still drift and condition 2 is re-tested on fresh evidence.

`skip` and `full` are unchanged: every exploration fits all parameters (the quarter-turn starts work by
swapping `l` and `w`). The mode still only removes work.

| Key (section `rt`) | Value | Reason |
|---|---|---|
| `freeze_size` | `true` in `it071`; `false` in `solver/settings.json` | not part of `--rt` unless accepted |
| `freeze_min_hits` | 20 | as `skip_min_hits` |
| `freeze_size_tol_m` | 0.01 | a tenth of the tightest position tolerance; the median change of an old track is below it |
| `freeze_window` | 3 | four free fits in a row agree |
| `freeze_bearing_deg` | 20.0 | twice the exploration step: at least two explorations apart |
| `freeze_max_run` | 4 | as `skip_max_run`: sizes are refitted at least every fifth fit |

A settings file whose `rt` section lacks these keys (iteration `it070`) takes them from
`solver/settings.json`, where the feature is off, so `it070` is reproduced unchanged.

**Measurement.** Iteration `it071_rt_freeze_size`, parent `it070_rt_path_selection` (its run on this
machine), same tooling and work measure, 11 development variants, held-out not run.

**Expectation, stated in advance: a small gain.** `refine` is 46% of boxes but its fits are the cheap
ones, not all are eligible, and one in five stays free. Expected: residual evaluations at 0.90 to 0.95 of
`it070`'s. The tolerances are tightened accordingly.

Accepted if all hold (deltas `it071` minus `it070`, mean over the 11 variants unless stated):

| Id | Criterion |
|---|---|
| FA1 | residual evaluations per step: mean of the per-variant ratios `it071` / `it070` at most 0.90 |
| FA2 | `off_pos_mean` not worse by more than 0.003 m |
| FA3 | `af_pos_mean` not worse by more than 0.003 m |
| FA4 | `af_yaw45_share` not worse by more than 0.005 |
| FA5 | no object gains more than 10 wrong-yaw images or 5 cm of mean position error on any variant |
| FA6 | no guardrail regression on any variant |

Rejected if any holds: FR1 `off_pos_mean` worse by more than 0.005 m; FR2 the ratio of FA1 above 0.97
(nothing worth having). Otherwise inconclusive. Position on `no_bottom_bias`, where a size error and the
bottom-edge offset interact, is reported separately whatever it shows.

## 8. Frozen sizes: result (`it071`)

`it071_rt_freeze_size` against `it070_rt_path_selection`, both run on this machine, 11 development
variants. Files: `experiments/results/it071_rt_freeze_size.json`, `.compare.md`, `_rt_report.md`.

| Id | Criterion | Value | Holds |
|---|---|---|---|
| FA1 | residual-evaluation ratio vs `it070` at most 0.90 | **0.997** (per variant 0.987 to 1.001) | **no** |
| FA2 | `off_pos_mean` not worse by more than 0.003 m | +0.0000 (per variant -0.0001 to +0.0001) | yes |
| FA3 | `af_pos_mean` not worse by more than 0.003 m | +0.0001 (largest +0.0003) | yes |
| FA4 | `af_yaw45_share` not worse by more than 0.005 | 0.0000 on every variant | yes |
| FA5 | no object beyond 10 wrong-yaw images or 5 cm | none | yes |
| FA6 | no guardrail regression | none | yes |
| FR2 | ratio above 0.97 | 0.997 | **triggered** |

**Verdict: rejected (FR2): nothing worth having.** `freeze_size` stays `false` in `solver/settings.json`;
`--rt` is unchanged by it. `no_bottom_bias` position: -0.0001 m official, 0.0000 all images.

Why so little. Only **181 of 4556** refine fits (4%) kept the sizes. Reconstructed from the traces after
the run (an explanation, not a criterion; the bearing here is from the robot position, the mode uses the
camera's):

| Condition not met, of the 4375 refine fits that stayed free | Fits |
|---|---|
| bearing span below 20 deg | 4289 |
| last four free fits disagree on a size by more than 1 cm | 3477 |
| fewer than 20 boxes | 1110 |
| four frozen fits in a row already | 13 |

* The trajectory is close to a straight drive: few tracks are ever seen across 20 degrees of bearing (the
  largest span of any track is about 31 degrees). The parallax condition, meant to keep a size error out
  of the position, excludes almost everything here.
* Where a fit was frozen it was cheap, 22 residual evaluations against 60 for a free refine fit; part of
  that difference is which tracks qualify, not the freezing.
* **Upper bound of the idea in this mode.** Refine fits are 24.8% of `--rt`'s residual evaluations (young
  tracks 36.0%, unsettled 18.5%, innovation 14.6%, backstop and viewpoint 6.1%). Freezing every refine fit
  at the 4-of-7 cost per iteration would save about a tenth of the work, at an accuracy cost that was not
  measured because so few fits were frozen. The accuracy result above therefore says only that 181 frozen
  fits did no harm, not that freezing is safe.
* Not tuned after the result. A looser variant (no bearing condition, 2 cm tolerance) would have to be
  declared and run as its own iteration; its ceiling is the tenth above. An analytic Jacobian removes the
  per-parameter cost that freezing saves and applies to every path, including the young tracks that are
  now the largest share.

## 9. Towards an average of 10 Hz (defined before implementing or measuring)

Owner's goal: an **average** step of 100 ms or less in `--rt`, with some loss of accuracy tolerated.
Starting point (section 5, one-job paired repeat on this machine): mean step 189 ms (per variant 158 to
234 ms), median 142 ms; the default's mean is 409 ms.

**Target T.** Mean step time at most 100 ms, as the mean over the 11 development variants of each
variant's mean step time, in a one-job paired repeat on this machine (`experiments/repeat_step_time.py`,
read by `experiments/rt_report.py`). It is a wall-time target, so it is machine-dependent by nature; the
deterministic counts are reported next to it. The tail (p95, largest step) is reported, not targeted.

**Accuracy budget for the whole push, against the default (`it001` on this machine):** `off_pos_mean`
not worse by more than 0.010 m, `af_pos_mean` by 0.010 m, `af_yaw45_share` by 0.02, `off_yaw_mean` by
0.04 rad, each as the mean over the 11 variants, and no guardrail regression on any variant. Per-object
changes are reported, not gated: section 5 showed that bistable yaw outcomes move in both directions
under any change. A stage that exceeds the budget is rejected.

Stages, each its own iteration with the previous accepted stage as parent, so that a loss can be
attributed. A later stage is run only if T is not yet met.

### Stage 1, `it072_rt_batched_jacobian`: the same optimiser, fewer Python calls

No change of method, so no accuracy should be lost.

* **Batched finite-difference Jacobian** (`rt.batched_jacobian`). The optimiser's Jacobian is still a
  forward difference with scipy's step rule, but all perturbed parameter vectors of one Jacobian (7 for a
  box, 5 for a drum) are projected in **one** call instead of one call each. A projection call is about
  60 small numpy operations and its cost is mostly interpreter overhead, so one call on a 7 times larger
  array should cost far less than 7 calls. Not used when the observation model replaces predicted edges
  (`predicted_occlusion`): that path keeps scipy's Jacobian.
* **Vertex and edge tables** of the prism built without `np.c_` and the edge table cached per polygon
  size, in every mode. Same values, so the default must stay byte-identical (checked).

Work measure. "Residual evaluations" (parameter vectors evaluated) no longer track time once several are
done per call, so the report adds **projection calls** per step, also deterministic.

Accepted if: (S1a) the default is still byte-identical to `baseline/solve.py`; (S1b) against `it070`,
`off_pos_mean` and `af_pos_mean` within 0.002 m and `af_yaw45_share` within 0.005 on the mean, no
guardrail regression (differences can only come from rounding in the batched arithmetic steering a
bistable fit); (S1c) mean step time at most 0.70 of `it070`'s in the one-job paired repeat. Rejected if
`off_pos_mean` is worse by more than 0.005 m or the time ratio is above 0.90. Expectation: mean step
between 80 and 120 ms.

### Stage 2, only if T is not met after stage 1: `it073`, cheaper fits

Declared now, thresholds fixed now, run only if needed:

* **Looser convergence on the refine path**: `ftol = xtol = 1e-4` (scipy's default 1e-8) and at most 15
  optimiser steps, for the one warm start of a settled track. The estimate moves by centimetres per fit;
  eight digits of the cost are not needed. Explorations keep the default tolerances, because the
  selection compares costs across minima.
* **The range fan only while a track is young, not on every cut box of an old track**: already the case
  on the refine path; unchanged.
* **Young tracks**: quarter-turn and snap starts stay; the fan (two extra starts and up to 72 candidate
  costs per box) is run on the first `fan_boxes = 3` boxes instead of the first 6.

Accepted if the accuracy budget above holds and the mean step time falls by at least 10% against stage
1. Stage 3 (parallel fitting of independent tracks; a per-step budget) is not defined yet.

### Stage 3 (defined after stage 2 was measured at 102 ms, before implementing)

Where stage 2's work sits (`it073` traces; share of parameter vectors x boxes, the array volume):
contradicting boxes (`full/innovation`) 30%, unsettled tracks 30%, refine 19%, backstop 11%, viewpoint
6%, young 3% (but 38% of the parameter vectors: many calls on tiny arrays).

**Stage 3a, `it074_rt_no_redundant_work`: nothing that can change a result.**

* The batched Jacobian reuses the residual the optimiser has just computed at the same point instead of
  projecting the base point again (one row fewer per Jacobian).
* The costs of the range fan's candidates (up to 72 single projections per box of a young or cut track)
  come from one batched projection (`rt.lean`).

Accepted if the outputs are byte-identical to `it073` on all 11 variants and the mean step time is not
higher. Expectation: 3% to 6% less time.

**Stage 3b, `it075_rt_innovation_twice`, only if T is still not met.** A single box more than
`explore_innovation` sigma off is usually a noisy box (the six noise variants have about 80 such boxes
each, the clean ones about 50), yet it buys a full multi-start. New rule 3: the first such box of a run
gets one fit of all parameters from the previous estimate at the default tolerances (reason
`contradicted`; never skipped, never frozen, never cheap); only the second in a row
(`explore_innovation_boxes = 2`) explores. Accuracy budget as for the whole push; accepted if within it
and the mean step time falls by at least 5% against stage 3a.

## 10. Result of the push to 10 Hz

All on this machine (x86-64 Linux, 4 CPUs), 11 development variants, held-out not run. Times are mean
step times from one-job paired repeats (each stage next to its parent under one load); the parent's
figure is repeated in every pair, which shows the run-to-run spread (stage 1 measured 135 and 130 ms,
stage 2 102 and 99 ms).

| Stage | Iteration | What | Output | Mean step, parent -> stage | p50 | p95 | Verdict |
|---|---|---|---|---|---|---|---|
| start | `it070` | path selection | - | 409 (default) -> 189 ms | 142 | 494 | inconclusive (section 5) |
| 1 | `it072` | batched Jacobian, prism tables | byte-identical to `it070` | 199 -> 135 ms | 107 | 322 | accepted |
| 2 | `it073` | refine fits at 1e-4 and 15 steps; fan on 3 boxes | changes | 130 -> 102 ms | 77 | 273 | accepted (budget held) |
| 3a | `it074` | no redundant base row; fan costs in one call | byte-identical to `it073` | 99 -> **90 ms** | 69 | 242 | accepted |

**Target T (mean step at most 100 ms over the 11 variants): met, 90 ms.** Projection calls per step:
1303 (default) -> 643 -> 233 -> 184 -> 159. `--rt` now runs this configuration (`batched_jacobian`,
`cheap_fits`, `lean` are true in the `rt` section of `solver/settings.json`); `--rt` on `noise_s0`
reproduces the `it074` output byte for byte.

Not met everywhere. Per variant, mean / p50 / p95 step in ms and steps within 100 ms (stage 3a, paired):

| Variant | mean | p50 | p95 | within 100 ms |
|---|---|---|---|---|
| `identity` (the original recording) | **119** | 104 | 280 | 73/151 |
| `loop` | **121** | 109 | 289 | 143/301 |
| `no_bottom_bias` | **105** | 85 | 277 | 89/151 |
| `speed_1p5` | **104** | 77 | 283 | 67/101 |
| `later_start_a` | 86 | 63 | 231 | 74/106 |
| `noise_s0` .. `noise_s5` | 71 to 85 | 40 to 60 | 202 to 242 | 101 to 113 of 151 |

The noise variants are faster because the noisy detector reports fewer boxes (4.8 static boxes per image
against 6.9). The largest step fell from 1.1-1.4 s to 0.3-0.6 s.

### Stage 3b (`it075`, explore only on the second contradicting box): rejected

Run although T was already met on the mean, because the original recording was still at 119 ms; that
departs from the stage's declared trigger and is the only reason it was run.

* Time: mean step 89 -> 83 ms (ratio 0.92; `identity` 118 -> 114 ms). Multi-starts bought by a
  contradicting box fall from 740 to 145.
* Means stay inside the budget (position 0.140 m, wrong-yaw share 0.186 against the default's 0.183).
* **Guardrail regression, so rejected:** remembered position (`off_mem_pos_mean`) on `noise_s0` 0.067 ->
  0.128 m and on `noise_s2` 0.074 -> 0.122 m. In both, `side_1` settles on the wrong quarter turn for
  about 143 of 151 images (9 and 6 before) and its position error goes from 5 cm to 21-26 cm. The first
  box that contradicts the estimate is, at least there, exactly the evidence that corrects an early wrong
  lock; waiting for a second one loses it. Other objects moved both ways (`later_start_a` side_3 72 ->
  38 wrong-yaw images).
* `explore_innovation_boxes` stays 1. It also would not have brought `identity` under 100 ms.

### Accuracy of the final configuration against the default

| Metric, mean over 11 variants | default | `--rt` final | Budget | Worst variant |
|---|---|---|---|---|
| `off_pos_mean` | 0.1412 m | 0.1408 m | +0.010 | +0.0053 |
| `af_pos_mean` | 0.1206 m | 0.1188 m | +0.010 | +0.0042 |
| `af_yaw45_share` | 0.183 | 0.173 | +0.02 | +0.023 |
| `off_yaw_mean` | 0.322 rad | 0.321 rad | +0.04 | +0.036 |
| yaw flips per variant | 12.9 | 10.2 | - | +2 |
| recall, missed instances, false positives, id switches | equal on every variant | | none allowed | - |

Within the budget on every mean; no guardrail regression. Per object the picture of section 5.5 is
unchanged in kind: outcomes of bistable objects move both ways. Worse: `later_start_a` row_5 87 -> 105
wrong-yaw images (position 0.199 -> 0.217 m), `noise_s0` side_3 16 -> 28, `noise_s5` row_2 5 -> 14
(position 0.068 -> 0.100 m), `noise_s4` row_6 9 -> 16, `loop` row_6 position 0.113 -> 0.135 m. Better:
`noise_s4` side_1 140 -> 0 (0.202 -> 0.045 m), side_3 56 -> 25 and back_2 84 -> 60, `noise_s0` back_2
64 -> 54, back_3 position on three variants (by 4 to 6 cm). Full lists:
`experiments/results/it073_rt_cheap_fits.compare.md` (stage 3a has the same outputs).

### What this does not show

* **Not a hard-deadline result.** The mean is under one image period; one step in two or three is not,
  and p95 is about 2.4 periods. The deadline replay of section 5.6 was **not** repeated: its cost model
  (time per residual evaluation) no longer holds with batched projections. With images dropped whenever a
  step overruns, the lifecycle problem found there (tracks need three boxes within 0.65 s) remains.
* **Machine-dependent.** One 2.3 GHz Xeon core; no claim for another machine.
* **One scene**, thresholds from the same recordings, held-out variants not run.
* The default's byte identity with `baseline/solve.py` after the projection refactor: the full check on
  `session_a` and the 11 variants, official instants and every image, is recorded in
  `experiments/results/rt_ten_hz_reproduction_test.txt`.

### What would get the original recording under 100 ms

It needs about another 20%. Not done; each would be declared first.

* Fit independent tracks in parallel processes: no change of result, about 2 to 3 times on four cores,
  but nothing when the cores are busy with other runs.
* An analytic Jacobian: removes most of what is left of the Jacobian cost (now one batched projection of
  6 parameter vectors per optimiser step).
* Fewer boxes per fit: the arithmetic now scales with the number of stored boxes (mean 55, 90th
  percentile about 110 per fit). It changes the cost scale that the yaw selection's margins assume.
* A per-step budget that defers the least urgent fits: bounds the tail rather than the mean.

## 11. Stage 4: fit independent tracks in parallel (`it076`; defined before implementing)

Owner's decision: do it; it should cost nothing where there are no spare CPUs.

Within one image the fits of different static tracks do not depend on each other with the baseline
observation model: each reads its own boxes and estimate. In `--rt` they are handed to a pool of worker
processes (`rt.fit_workers`, at most the CPUs this process may use) and their results applied in the
order the sequential code would have produced them. Each fit is a pure function of what it is sent, so
**the output must be byte-identical** to stage 3a whatever the scheduling. Fits of matched tracks and of
tracks born in the image go into one batch; the fit after a merge stays in the main process.

Falls back to the sequential path, unchanged, when fewer than two CPUs are usable, when an image has
fewer than two fits, or when a seam that reads other tracks or keeps state of its own is configured
(anything but the baseline `observation_model`, `start_generation` and `yaw_selection`).

Accepted if all hold: (P1) outputs byte-identical to `it074` on all 11 variants; (P2) mean step time in
the one-job paired repeat lower than `it074`'s; (P3) with the process restricted to one CPU, outputs
identical and the mean step time within 5% of `it074`'s under the same restriction (no harm without
spare CPUs). Expectation: 1.5 to 2.5 times faster on four free CPUs, less than the CPU count because one
expensive fit often dominates a step. Under the experiment runner's four parallel jobs the workers
compete for the same four CPUs, so only the one-job repeat says anything about time.

### Result of stage 4 (`it076`): accepted

| Criterion | Result |
|---|---|
| P1 outputs byte-identical to `it074` | yes, all 11 variants, official instants and every image; traces equal on `identity` |
| P2 mean step, one-job paired repeat, four CPUs | 90 -> **58 ms** (ratio 0.64; per variant 0.58 to 0.72) |
| P3 restricted to one CPU (`taskset -c 0`) | 91 -> 91 ms (ratio 1.00), outputs identical: the sequential path is taken |

With four CPUs: median step 67 -> 46 ms, 95th percentile 241 -> 139 ms. Mean per variant: `identity` 70,
`loop` 76, `no_bottom_bias` 75, `speed_1p5` 61, `later_start_a` 52, noise seeds 46 to 54 ms; steps within
100 ms: 78% on `identity` (118 of 151), 85% to 88% on the noise seeds. The gain is 1.6 times, not 4,
because one expensive fit often dominates a step and the association, births and merging stay in the
main process.

`fit_workers` is 4 in the released `rt` section, so `--rt` uses the pool when CPUs are free. The
accuracy is that of section 10 (same outputs). The default's byte identity with `baseline/solve.py`
after all of this: `experiments/results/rt_ten_hz_reproduction_test.txt` (24 of 24 identical).

Caveats specific to this stage: the timing was taken with nothing else running; the experiment runner's
parallel jobs share the same CPUs, so its recorded step times for `it076` are not a measure. Worker
start-up (once per run) is outside the step times. On a platform without `fork` the workers are spawned,
which was not tested here.
