# Real-time mode (`--rt`): path selection per track and image

Status: **definition only**. Sections 1 to 4 were committed before the mode was run on any variant;
section 5 (results) is added afterwards and does not change them.

`python solver/solve.py <input_folder> <submission_file> --rt` turns the mode on. Without the flag the
program is unchanged and its output stays byte-identical to `baseline/solve.py`
(`solver/tests/test_reproduction.py`). The thresholds live in the `rt` section of `solver/settings.json`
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
