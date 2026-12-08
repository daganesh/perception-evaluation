# Architecture: the restructured solver and the experiment framework

Status: with `solver/settings.json` the solver in `solver/` is the baseline algorithm, restructured; it
produces byte-identical output to `baseline/solve.py` on every non-held-out input
(`solver/tests/test_reproduction.py`, iterations `it000_baseline_refactor` and `it001_baseline_dev11`).
Phase 2 added alternative strategies behind three seams, and it060 one more observation model; none is
selected in `solver/settings.json`. Since 2026-12-06 the program applies **flags** on top of that file
(`solver/flags.json`, section "Settings"): `person_three_boxes` (`it030`) is on by default by the
owner's decision, `box_refine` (`it080`: static boxes refined from their own image with GrabCut,
[box refinement by default](box-refine-default.md)) is on by default by the owner's decision of 2026-12-08,
taken after its run (it is not accepted under R2), but off by default with `--rt` (6 fps instead of 25),
`predicted_occlusion` (`it060`) is opt-in. With `--no-flag person_three_boxes --no-flag box_refine`
the output is the baseline's, byte for byte. This note explains the
responsibilities, the interfaces ("seams") that the [experiment plan](experiment-plan.md) varies, and
how runs are recorded.

## 1. Layout

| Path | Responsibility | Reads ground truth? |
|---|---|---|
| `solver/solve.py` | The program: `python solver/solve.py <input_folder> <submission_file>` | never |
| `solver/settings.json` | The one set of settings the program runs with | - |
| `solver/worldmodel/` | The world model package (below) | never |
| `baseline/solve.py` | The supplied implementation, unchanged, kept for comparison | never |
| `benchmark/` | Variant builder, ceiling (oracle) transforms, all-frames metrics | yes |
| `tools/` | The supplied scorer, unchanged | yes |
| `experiments/` | Iteration definitions, runner, metrics, comparison, recorded results | yes (through the scorers) |
| `viewer/` | Debug viewer, unchanged | yes |

The solver imports nothing from `benchmark/`, `tools/`, `experiments/` or `viewer/`, and a test checks
that its source never mentions ground truth. Ground truth reaches a run only through the evaluation
tools, and in ceiling experiments only as modified *input files* (section 6).

## 2. The world model package

```
solver/worldmodel/
  geometry.py     Camera (pinhole, T_robot_camera), prism projection with near-plane and image clipping, IoU
  observation.py  occlusion flags, edge noise, detector shrink; seam observation_model
  occlusion.py    convex silhouettes and the box around a silhouette less its occluders
  static.py       StaticTrack (prism fit by robust least squares); seams start_generation, yaw_selection
  realtime.py     real-time mode (--rt): per track and image, no refit, refit from the previous estimate, or every start
  person.py       PersonTrack (constant-velocity Kalman filter); seams person_measurement, person_tracks
  world.py        WorldModel.step / snapshot; seams static_association, reporting
  seams.py        the registry: seam names, register(), build()
  settings.py     load and validate settings
  box_refine.py   optional GrabCut refinement of static detection boxes from the image of the same instant
  runner.py       reads an input folder, causal pose lookup, the loop over detections and output instants
  trace.py        optional per-step intermediate state
```

Code was moved, not rewritten: every arithmetic operation keeps the baseline's order, which is what
makes byte identity possible (floating-point results depend on it).

### One step (one image), in order

0. If `box_refine` is enabled (flag `box_refine`, on by default since it080): each pallet, container, case and drum box is
   replaced by its GrabCut refinement on this image (`box_refine.py`; person boxes are not refined).
1. Keep detections of known classes.
2. **Static association** (seam `static_association`): predicted box of every static track vs the
   detections of its class.
3. Person tracks advance to the image time; every person box gets a floor measurement
   (seam `person_measurement`); **person association** (seam `person_tracks.associate`), which also
   undoes an unconfirmed return from out of sight.
4. Matched static tracks: occlusion flags of the box (seam `observation_model.flags`), then the fit:
   edge sigmas (`observation_model.sigmas`), starting points (`start_generation`), one least-squares
   solve per start, and the choice among the minima (`yaw_selection`).
5. Births from unmatched boxes (a box overlapping a used or more confident box of its class is a second
   box and is skipped). A new static track is fitted at once.
6. Static merge: two confirmed tracks of a class closer than `merge_dist` that never shared an image.
7. Person merge (seam `person_tracks.merge`).
8. Confirm or drop tentative tracks.
9. The observation model learns what it learns for later steps (`update`; nothing in the baseline).

A snapshot reports the tracks that seam `reporting` admits, in the robot frame at that instant.

### Causality

The runner steps the model through every detection at or before an output instant, then writes the
snapshot. Poses are looked up **causally**: the exact pose of an instant, or the newest pose before it.
The baseline interpolated with the next pose when an instant had no pose of its own, which reads ahead.
Every image and every evaluation instant of the kit's inputs and of all variants has its own pose, so
this never changes an output here (the trace footer counts `lookups_without_pose`; it is 0 on all runs).

## 3. Seams

A seam is a decision that experiments vary. A strategy is a class registered with
`@register(seam, name)`, built as `Strategy(cfg, params)` where `cfg` is the shared parameter dictionary
(`settings["params"]`) and `params` its own (`settings["algorithms"][seam]["params"]`). Implemented besides
`baseline`: `view_quality`, `online_shortfall`, `predicted_occlusion`, `predicted_occlusion_person_cap` and
`predicted_occlusion_person_arms` (observation_model), `suppress_near_tracked`
(person_tracks) and `person_min_boxes` (reporting).
Unknown strategy names are an error, so a planned iteration cannot run before its strategy exists.

| Seam | Contract | Baseline behaviour | Parameters used | Planned alternatives |
|---|---|---|---|---|
| `observation_model` | `flags(box, others) -> [bool]*4` edges that may be hidden (one-sided in the fit); `sigmas(boxes, flags, confidences, cam) -> (N,4)` pixel noise per edge; `shrink() -> [float]*4` detector model of every predicted box; `update(model) -> dict or None` called at the end of each step; `occlusion(model, track, pose, box)` and `replacement(obs, Rcw, tcw, shrink, cam)` (it060, below) | nearer box (lower bottom edge) covering most of an edge flags it; sigma = hypot(1 px, 5% of box size); shrink = `shrink`; learns nothing | `occ_*`, `px_sigma`, `rel_sigma`, `shrink` | implemented: `view_quality` (it020), `online_shortfall` (it022), `predicted_occlusion` (it060), `predicted_occlusion_person_cap` (it062), `predicted_occlusion_person_arms` (it063); `confidence` (it021, dropped) |
| `static_association` | `associate(tracks, preds, dets, boxes, classes) -> (matched {track id: det index}, log)` | per class, Hungarian on max(IoU, 0.6 x containment), x0.9 if unconfirmed; gate 0.25, 0.12 while young | `gate`, `gate_young`, `young_hits` | `border_containment` (it051) |
| `start_generation` | `starts(track, obs, res, lo, hi) -> [(kind, p0)]`, first = current estimate | current; while young or border-cut, the 2 cheapest of a fan of ranges; every 2nd box the quarter-turned footprint (two ways) and the snapped yaw | `multistart_hits`, `flip_every`, `snap_start` | `both_orientations` (it010) |
| `yaw_selection` | `select(track, fits) -> index or None`, `fits = [(kind, p0, result or None)]` | lowest cost; past `multistart_hits` boxes another start must win by `switch_margin` | `switch_margin`, `multistart_hits` | `evidence_hysteresis` (it010); margin probes (it011a/b) |
| `person_measurement` | `measure(cam, pose, box, prior_xy=None) -> (xy, R) or None` | floor point under the bottom edge, corrected for the arm tips; feet cut: bearing at the prior's range | `px_sigma`, `rel_sigma`, `person_shoulder`, `person_cut_sigma` | `relative_cut_margin` (it040) |
| `person_tracks` | `associate(model, people, dets, boxes, Dn, meas, used, matched, t, pose) -> log`; `merge(tracks, t, matched) -> (removed ids, pairs)` | fresh tracks first (Mahalanobis and reach gates), stale tracks get what is left; a return is held until 3 boxes; confirmed tracks within 1 m never boxed together lately merge | `person_*`, `dup_iou` | implemented: `suppress_near_tracked` (it031) |
| `reporting` | `include(track, t) -> bool` | confirmed, or 2 boxes, or the birth image with confidence >= 0.8 | `report_hits`, `report_conf` | implemented: `person_min_boxes` (it030); `no_instant_cut` (it050) |

Not seams (left in place because no planned experiment varies them): the residual and robust loss of
the static fit, the class size priors (they are settings), static merging, confirm/drop, the Kalman
filter itself. Parameter-only experiments (it011a/b, it012) need no seam.

A strategy may keep state per track (e.g. two orientation hypotheses) on the track object it is given, and
state of its own (one instance per world model).

**Contract change in phase 2** (observation model). `it022` needs the detector model of the projection to
come from the strategy, so `StaticTrack.predict` and `StaticTrack.fit` take it from `shrink()`, and
`WorldModel.step` calls `update(model)` after confirm/drop; `sigmas` also gets the camera (image size,
for `view_quality`). The baseline returns the configured `shrink` and learns nothing, with the same
arithmetic, so its output stays byte-identical. `update` sees tracks and boxes up to that step only and
is never called at output instants, so what a strategy learns is causal and does not depend on the
evaluation timestamps; `solver/tests/test_strategies.py` checks that a longer input changes nothing
before.

**Contract change for it060** (observation model). `predicted_occlusion` has to replace predicted edges
per stored box, which flags and sigmas cannot express. Two methods were added; the baseline returns
`None` from both, and the fit then does the same arithmetic as before.

* `occlusion(model, track, pose, box) -> object or None`: `WorldModel.step` calls it when a box is about
  to be stored with a static track (before the fit that first uses it; for a birth, with the initial
  estimate). The result is kept on that `Observation` (`.occlusion`) for the box's lifetime, through
  thinning and track merges. `predicted_occlusion` stores the image silhouettes of the nearer confirmed
  tracks, with what follows from them alone, and the edges they moved.
* `replacement(obs, Rcw, tcw, shrink, cam) -> (two_sided (N,4), predict) or None`: `StaticTrack.fit`
  calls it once per fit. `two_sided` edges ignore their occlusion flags, and
  `predict(ring, h, pred) -> pred` puts the box around the visible part of the silhouette at those edges
  (`nan`, and so the fit's fixed residual of 5, where nothing would be left).

`predicted_occlusion_person_cap` (it062) is `predicted_occlusion` with one rule added through the hook
`person_occludes(track, person)`: a confirmed person track nearer than the target is an occluder only
while the radius the track states for its own position at that image (`PersonTrack.report_xy`) is at
most `person_max_radius_m` (0 means never). The rule reads the radius, not the person's box, so a person
cut by the image is treated alike. Each decision is traced per step under `observation_model.people` as
`[track id, person id, stated radius, used, boxed in this image]`. No contract change.

`predicted_occlusion_person_arms` (it063) adds a second convex silhouette per occluding person through
the hook `more_silhouettes(model, ids, Rcw, tcw)`: an arm bar (`observation.arm_bar`) at shoulder height
along the person filter's velocity, none below `arm_min_speed_mps`. `occlusion.silhouette` takes a
bottom height for this (default 0, the floor). The cap applies as before.

Association, births, reporting and the person filter still use the unoccluded projection. The geometry
(`occlusion.py`) is exact polygon work, vectorised over a fit's boxes because it runs inside every
residual evaluation; `solver/tests/test_occlusion.py` checks it against dense sampling of every boundary.
The strategy reads the world model's own tracks at the moment of storing, nothing newer.

**Contract change for the real-time mode** (start generation; [real-time mode](rt-mode.md)). Two
additions, neither changes the default's arithmetic:

* `starts(...)` may return an empty list. The fit then runs no optimiser, `yaw_selection` gets no fits
  and returns `None`, and the track keeps its estimate; the box is stored as always.
* `fitted(track, fits, chosen) -> dict or None` (optional): `StaticTrack.fit` calls it after the
  selection, so a start strategy can learn from the outcome of its starts. The baseline has none.

The mode itself is not a registered strategy but a wrapper, `realtime.RtPathSelection`, that
`WorldModel` puts around whichever `start_generation` strategy the settings name when `rt.enabled` is
true (`--rt`). It returns no start (`skip`), the previous estimate (`refine`) or the wrapped strategy's
starts (`full`). Its thresholds are the `rt` section of the settings, which a settings file may omit
(mode off). The fit also counts the calls of its residual function; the trace records them per fit
(`nres`) with the path taken (`rt`), which is the deterministic work measure of
`experiments/rt_report.py`.

### Settings

`solver/settings.json` holds `params` (every former `CFG` constant), `priors` (the former `PRIOR`),
`algorithms` (one strategy per seam) and `rt` (the real-time mode's thresholds; `enabled` is false).
An optional `box_refine` section (image refinement of static boxes) is absent from the file, which means
off, so older settings files reproduce their runs; the `box_refine` flag adds it. `settings.validate` rejects a missing or unknown key and a changed
type (an `int` stays an `int`, since that, too, can change results). `--settings FILE` runs another file
of the same shape; this is a development option used by the experiment runner. A settings file given this way is taken as written (no default flag is added).

**Flags.** `solver/flags.json` names the accepted variants: each is one strategy on one seam (or, for
`box_refine`, one optional settings section), with
`"default": true|false`. The submitted program runs with `solver/settings.json` plus the default flags
(`settings.with_flags`), in both modes; a flag may give a separate real-time default (`default_rt`, only
`box_refine`: off with `--rt`). `--flag NAME` turns one on, `--no-flag NAME` turns one off; an
unknown name, two flags on one seam, or a flag on a seam the settings already give to another strategy
is an error. `settings.json` itself stays the baseline, so iteration definitions, `settings.validate`
and the reproduction test keep their reference. Promoting a variant means adding it to `flags.json`
with `"default": true`.

| Flag | Seam, strategy | Default | From | Decision |
|---|---|---|---|---|
| `person_three_boxes` | `reporting`: `person_min_boxes` (3 boxes in 0.5 s) | **on**, with and without `--rt` | `it030` | owner, 2026-12-06: no false person reports on the 11 development variants (60 -> 0 images), a real person reported about two images later; no step-time cost. Decided on development evidence; the held-out run of gate G3 was not made |
| `predicted_occlusion` | `observation_model`: `predicted_occlusion` | off | `it060` | opt-in: all-images position about 5 mm better, about three times the step time, `side_3` worse in yaw; with `--rt` the fast fit path is not used and the slow steps are slower than the default's |

Checked on whole recordings (`identity`, every image; `noise_s0` for the first two): the default equals
the recorded `it030` settings run, `--no-flag person_three_boxes` the baseline settings run, `--rt` the
real-time + `it030` run, `--rt --no-flag person_three_boxes` the released real-time run, and
`--flag predicted_occlusion` the `it030` + `it060` run, byte for byte.

### Trace

`--trace FILE` writes gzip JSON lines (`worldmodel/trace.py`): per step the detections, the static
association score matrices and pairs, the person cost matrices and pairs, births, suppressed second
boxes, merges, dropped tracks, every fit (each start's kind, start point, minimum, cost, evaluations and
the start chosen), every track's state after the step, and the step's wall time; per output instant the
reported ids and time. Floats are rounded to 4 decimals. Tracing only observes: the test checks that a
traced run writes the same bytes, and it000 does so on every input. Size: about 0.1-0.4 MB per run.

## 4. Experiment framework

```
experiments/
  iterations/<name>.json   one complete definition per iteration (status planned | ready | done)
  run_iteration.py         one command: build inputs, run, score, record
  metrics.py               named scalar metrics with a direction; guardrails
  compare.py               iteration vs parent and vs baseline: the pre-registered verdict and the revised one (R1)
  paired.py                paired statistics: sign test, bootstrap interval, per variant and per object-variant
  revised_rules.py         rules revision R1 (plan section 5.2): criteria re-read, guardrail tolerances, real-time check
  records.py               helpers on recorded results
  flags.py                 rule R2 (plan section 5.3): accepted as a flag, candidate for promotion to default
  combine.py               a combination of flags: vs baseline, vs each flag, additivity; flag compatibility
  combinations.json        combinations declared before they are run
  new_iteration.py         draft a definition from a parent
  fit_cost.py              diagnostic: the solver's own fit cost at the right and quarter-turned yaw
  iterations.py            load / validate definitions, settings diff
  results/<name>.json      compact recorded result (committed)
  runs/<name>/             everything else (git-ignored, never overwritten)
```

**Definition.** Name, status, decision, parent, hypothesis, change, expected effect, interfaces, input
set (`dev` or a `ceiling` oracle), solver path, the complete settings, acceptance and rejection
criteria (machine-checkable: a metric, the variants, an aggregate, the reference and a threshold, or a
named check), dependencies, decision gate, overfitting risk, notes. Settings are complete rather than a
difference so that a definition alone reproduces a run; the difference to the parent is derived and
recorded.

**Runner.** Refuses a `planned` iteration, an unimplemented strategy, an existing run folder, an
already recorded result, and (unless `--allow-dirty`) uncommitted changes. Builds the inputs into the run
folder, runs the solver twice per variant (official instants untraced, for clean run times; every image
traced) in parallel with `OMP_NUM_THREADS=1`, scores both metric sets, and records commit, dirty state
and diff, environment and load averages, per-run logs and wall times, per-step times from the trace, and
the folder layout the viewer reads. Held-out variants are never run. `checks.byte_identical_to` also
runs a reference program on the same inputs and compares bytes.

**Comparison.** Pairs variants by name (a ceiling variant with its base variant), evaluates the
iteration's own criteria, flags guardrail regressions against parent and baseline (detection: in-view
found, false positives, duplicates, missed static instances, missing person images; memory: out-of-view
kept, person kept and contained, memory position; ids: id switches), and reports per-object changes,
wrong-yaw episodes, yaw flips, the duplicate person and run times with the machine load.

## 5. Viewer

A run folder is a viewer layout: `python viewer/server.py --inputs experiments/runs/<name>/sessions
--outputs experiments/runs/<name>/viewer`. Each variant shows `<name>` (official instants) and
`<name>.all_frames` (every image). To see two iterations together, link both runs' files into one
outputs folder (`viewer/<variant>/<a>.jsonl`, `<b>.jsonl`).

## 6. Ceiling experiments

`benchmark/ceiling.py` turns a variant into a modified input with ground truth: false boxes removed;
static boxes replaced by the projection of the true prism (with the solver's assumed bottom shortfall,
occlusion ignored); missing static boxes filled in short gaps and at snapshots where the object is in
view; or the same boxes filled with detector-like edges (`fill_missing_noisy`: visible part of the prism
from a depth test, jitter and shortfall estimated from the labelled detections,
`benchmark/detector_noise.py`). The solver runs unchanged on those files. Persons are left as detected. The transforms live in the
evaluation tooling and are built through the same variant builder (`oracle` hook), which leaves every
existing variant byte-identical (the builder's identity test still passes).

## 7. What changed relative to the baseline, and why

- **Responsibilities**: the baseline's single file mixed geometry, both track types, association,
  reporting and I/O. They are now separate modules, and the seven decisions the plan varies are
  replaceable by name. Why: experiments must change one decision at a time and be attributable to it.
- **Interactions**: unchanged. The step order, the data each part sees and the arithmetic are the
  baseline's. The only observable difference is the causal pose lookup, inactive on all inputs here.
- **Kept**: the modelling (prism fit to box edges, constant-velocity person filter), because no
  experiment has yet shown it to be the limit; the ceiling experiments are designed to find out.
