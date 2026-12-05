# Code review: baseline solver, its refactoring and the scorer

An independent read of the original code for implementation bugs. I formed the findings
from the code and from small checks first, and read `docs/findings.md` and
`docs/phase1-results.md` only afterwards (section 6).

**Result in one paragraph.** I found **no significant bug**: nothing that changes a number
on `session_a` by more than rounding. The geometry, frames, pixel conventions, residuals,
output conventions, causality and determinism are correct. There are five confirmed
defects. One is active on `session_a` and has no measurable effect on the score (F1). Four
never trigger on `session_a` and matter on other recordings: a person who returns 2 to
about 10 s after leaving gets a new id (F2, the one I would fix first), the person filter's
process noise depends on the image rate (F3), the baseline reads a later robot pose when an
instant has no pose of its own (F4, already fixed in `solver/`), and the projection is wrong
for oversized prisms close to the camera (F5). The large errors on `session_a` (`row_5`
yaw, the person) are not explained by any of them.

Nothing in `baseline/` or in the solver's behaviour was changed. The default output is
still byte-identical to the baseline (compared again in this review).

## 1. Scope and method

| Part | What was done |
|---|---|
| `baseline/solve.py` (721 lines) | read in full against `submission_schema/conventions.md` and `README.md` |
| `solver/worldmodel/*.py` | default path (`geometry`, `static`, `world`, `person`, `runner`, baseline strategies in `observation`) read in full and compared with the baseline line by line; the non-default strategies and `occlusion.py` were **not** reviewed |
| `tools/score_session.py`, `evaluate_submission.py`, `wm_frames.py` | read in full; unit checks of matching, wrapping and frames |
| `experiments/metrics.py` | `flat()` and the helpers read; no defect found |
| `benchmark/` | **not reviewed** (only the header of `all_frames.py`); time ran out |

Every suspicion was checked with a runnable script before it went into this report.
The scripts are in `analysis/code_review/`; `sh analysis/code_review/run_all.sh` reproduces
every number below in about 6 minutes (they read ground truth: evaluation tooling only).
`solver/tests/test_review_findings.py` holds 13 unit tests: 8 pin what was found correct,
5 are marked `expectedFailure` and demonstrate F1 to F5 (23 s; run with
`python -m unittest discover -s solver/tests -p 'test_review*' -v`).

Facts about `session_a` that decide what can trigger: 151 images at exactly 100 ms, 451
poses at 33 ms, every image and every evaluation instant has a pose of its own, every
evaluation instant is an image, the camera is 1.7 m up and pitched 20 degrees down,
one person, 12 static objects, at most 128 boxes per track.

## 2. Summary table

Severity: **medium** = wrong output likely on recordings unlike `session_a`; **low** = wrong
but small or far from normal operation; **info** = misleading number or text, no wrong output.

| # | Severity | Location | Confirmed | On `session_a` | Effect |
|---|---|---|---|---|---|
| F1 | low | `solver/worldmodel/geometry.py:98-100` (`baseline/solve.py:142-144`) | yes | 50 of 1047 static boxes | bottom-edge shrink applied to an edge cut by the image; fixed in a patched run: position 0.113 -> 0.113 m, yaw 0.239 -> 0.238 rad, memory 0.055 -> 0.056 m |
| F2 | medium | `person.py:36-48`, `:194-199`, `:80-89` (`baseline/solve.py:372-384`, `549-554`, `416-425`) | yes | 0 times (the one return passed at 2.2 of a limit of 4.0) | a person back at the spot they left from, 2 to about 10 s later, starts a new track; the old one stays for good |
| F3 | low to medium | `person.py:39-44` (`baseline/solve.py:376-380`); related `world.py:195` | yes | none (all intervals 100 ms) | velocity variance after 1 s: 0.26 in one step, 0.035 in ten, 0.018 in thirty |
| F4 | low (baseline only) | `baseline/solve.py:689-697` | yes | 0 lookups | a snapshot changes when only later poses change; `solver/` holds the last pose instead |
| F5 | low | `geometry.py:77-97` (`baseline/solve.py:121-141`) | yes | 0 of 1477 track states | predicted box too small, or missing, for prisms larger than any class, within 3 m |
| F6 | low | `static.py:98-100` (`baseline/solve.py:277-279`) | yes, by arithmetic | not counted | penalty for an invisible prediction is 5 on xmin and ymin but 0 on a flagged xmax or ymax |
| F7 | info | `tools/evaluate_submission.py:350-353` | yes | always | yaw coverage 0.784 = 200/255 is the maximum: drums and people are in the denominator |
| F8 | info | `tools/evaluate_submission.py:309-311` | yes | always | discovery delay is counted from the first evaluation instant, in 0.5 s steps |

Not bugs, but choices a reader should know (section 4): absolute switch margin, redundant
quarter-turn start, unconverged fits accepted, world-axis prior, immortal confirmed
tracks, 10 Hz assumed in the tentative lifetime, bare `except`, a docstring that says
image-cut edges are one-sided.

## 3. Findings

### F1. The bottom-edge shrink is applied to an edge that the image cuts (low, confirmed)

`project_prism` clips the prism's edges to the image, takes the box and then moves the
bottom edge up by 5.5 % of the box height, whether or not that edge lies on the last image
row. Against ground truth (true prisms projected at every image, `gt_edges2.py`):

| Static boxes | n | Bottom edge, detected minus true, share of height |
|---|---|---|
| clear of the border | 789 | median -0.060 (the model's 0.055 is right) |
| true bottom on the last row | 79 | median 0.000; 46 of the 79 boxes end on row 359 |

So for a cut bottom edge the model predicts row `359 - 0.055 h` where the detector reports
359: a constant residual of about one sigma on those boxes.

- Reproduction: `test_bottom_edge_cut_by_the_image_is_not_shrunk` (predicted 346.8, silhouette 359.0).
- Frequency: 50 of 1047 static boxes have `ymax >= 358`.
- Effect: `run_patched.py shrink_unclipped` (shrink only on edges not on the border):
  in-view position mean 0.113 -> 0.113 m, median 0.073 -> 0.073, p95 0.330 -> 0.330; yaw mean
  0.239 -> 0.238 rad; memory position 0.055 -> 0.056 m; detection and identity unchanged. No
  measurable effect on one recording.
- Suggested fix: apply each edge's shrink only where the clipped edge is inside the image.
  Worth doing with any change to the detector model, not on its own.

### F2. A person out of sight is searched for where they would have walked to (medium, confirmed, latent)

While a person is not boxed, `advance` keeps moving the filter position at the last
velocity, without limit. `report_xy` does something else: it carries the reported position on
for 0.5 s and then holds it ("hold near where they were last seen"). The association gate
(`d2 < person_chi2`) is centred on the moving filter position, so the two disagree more
every second, and the covariance at first grows more slowly than the drift.

Synthetic case (`synth.py` T3): seen for 2 s walking at 1.2 m/s, then out of sight, then a
box exactly at the last seen spot.

| Out of sight | Filter drift | Reported drift | d2 (limit 16) | Outcome |
|---|---|---|---|---|
| 1 s | 1.2 m | 0.6 m | 9.4 | accepted |
| 2 s | 2.4 m | 0.6 m | 20.8 | rejected, new track |
| 3 s | 3.6 m | 0.6 m | 24.2 | rejected |
| 5 s | 6.0 m | 0.6 m | 21.7 | rejected |
| 8 s | 9.6 m | 0.6 m | 16.5 | rejected |
| 12 s | 14.4 m | 0.6 m | 12.1 | accepted |

The same through the whole world model (`test_return_after_three_seconds_keeps_the_track`):
returns after 2, 3 and 5 s are matched to `person_002`, after 1 s to `person_001`. The old
track is never removed (a confirmed track is never dropped) and the two are never merged
(the merge needs the two filter positions within 1 m), so the result is an id switch plus a
remembered person who is not there.

- On `session_a`: does not trigger. The worker is out of sight from 8.1 to 11.9 s, keeps
  walking the same way for 2.4 s and then turns back, so at the return the filter position
  is 2.2 m off and the box passes at sqrt(d2) = 2.23 against a limit of 4.0. That is
  where the 7/7 kept and 0 id switches come from; it is one event, and not a comfortable one.
- Suggested fix (a new iteration): past `person_coast`, stop moving the filter mean (or
  gate a stale track on `last_xy` with a radius of `PERSON_VMAX * dt`, which the reach test on
  the next line already computes). A synthetic leave-and-return case belongs in its evaluation.

### F3. The person filter's process noise depends on how time is cut (low to medium, confirmed, latent)

`advance` adds `q * G G^T` per call with `G = [dt^2/2, dt]`. That is the noise of one
constant acceleration over the whole step, so the total over an interval depends on the
number of calls. One second from the same state (`synth.py` T2):

| Steps in 1 s | Position variance | Velocity variance |
|---|---|---|
| 1 | 0.0825 | 0.260 |
| 3 | 0.0470 | 0.093 |
| 10 (this kit) | 0.0283 | 0.035 |
| 30 | 0.0228 | 0.018 |

`person_acc = 0.5` therefore means something only at 10 Hz. `advance` is also called at every
snapshot instant (`runner.py`, `baseline/solve.py:709-711`), so asking for a snapshot between two
images changes the covariance that later images see. The tentative-track lifetime has the same
assumption in another form: `tentative_ttl * 0.1 + 0.05` seconds (`world.py:195`) is "6 frames"
only at 10 Hz.

- On `session_a`: no effect; every interval is 100 ms and every evaluation instant is an image.
- Reproduction: `test_process_noise_does_not_depend_on_how_an_interval_is_cut`.
- Suggested fix: the continuous white-acceleration form (`q_c * [[dt^3/3, dt^2/2], [dt^2/2, dt]]`
  per axis) with `q_c` chosen to match today's 10 Hz behaviour, and the lifetime in seconds.
  With `q_c = person_acc^2 * 0.1` the output at 10 Hz changes only slightly, but it does
  change: it is an iteration, not a refactoring.

### F4. The baseline interpolates the robot pose with the next pose (low, confirmed, baseline only)

`pose_at` interpolates between the poses around an instant that has no pose of its own; the
later one is from the future. `test_baseline_ignores_later_poses`: with the pose at one
image removed and every later pose moved by 1 m, the baseline's snapshot at that image
changes (first object x 5.550 -> 5.161). `solver/` holds the newest earlier pose instead and
does not change (`test_solver_ignores_later_poses`); `docs/architecture.md` already says so.

- On `session_a`: 0 lookups without a pose (trace footer), which is why the outputs are identical.
- Nothing to do in `solver/`. The price there is a pose up to one pose interval old
  (33 ms; at 1 m/s 3 cm) when a recording's poses and images are not synchronised.

### F5. Edge-wise clipping misses a face that covers an image border (low, confirmed, latent)

The predicted box is the box of the prism's 12 edges, each clipped to the image. That is
the box of the visible surface only if every image border the surface touches is crossed
by an edge. A face that covers a border, or a corner, with all its edges outside the image
is missed. Compared with dense sampling of the surface (`t1_big.py`, `t1_session.py`):

| Prisms | Centre 0.3-1.5 m from the camera | 1.5-3 m | 3-12 m |
|---|---|---|---|
| class-sized (sides <= 1.5 m, height <= 1.3 m) | 0 of 326 wrong | 0 of 400 | 0 of 393 |
| anything inside the fit bounds (up to 2.5 m) | 113 of 386 | 13 of 400 | 0 of 396 |
| fitted track states of `session_a` at their image poses | 0 of 1477 | | |
| true prisms of `session_a` at every image | 0 of 1004 | | |

Example: a 1.95 x 1.35 x 2.08 m prism 1.6 m ahead gives `[0, 0, 454, 359]`; the visible
surface is `[0, 0, 639, 359]`. Some cases return no box at all although the prism fills the image.

- It needs an object taller than the camera or wider than the view, so real objects of
  these classes do not reach it. The optimiser can (bounds 2.5 m; fan starts at 0.7 and
  1.0 m), where it distorts the cost of candidates that are wrong anyway.
- Suggested fix, if objects larger than these classes are ever to be handled: add the image
  corners that lie inside the convex silhouette to the box (`occlusion.silhouette` already
  builds that hull).

### F6. The penalty for an invisible prediction depends on which edge is flagged (low, confirmed by arithmetic)

A prediction with no visible part gives `nan`, replaced by `+5.0` on all four edges. The
next line makes flagged edges one-sided with `max(0, r * sign)`, `sign = [1, 1, -1, -1]`: a
flagged xmin or ymin keeps 5, a flagged xmax or ymax becomes 0
(`np.maximum(0, 5 * sign) -> [5, 5, 0, 0]`). The intent ("a box the model cannot see costs
5 sigma per edge") holds for two edges only. I did not count how often a fit evaluates an
invisible prediction for a box with flagged edges; the penalty has zero gradient either
way, so the effect is on comparisons between starts. Suggested fix: apply the `nan`
replacement after the one-sided step.

### F7. Yaw coverage cannot exceed the share of box-shaped objects (info, confirmed)

`coverage = len(yaw_errors) / len(errors)` over all matched in-view objects. A drum or a
person has no yaw error by definition (`yaw_symmetry_rad` is null), but stays in the
denominator. On `session_a`: 200 pallets, containers and cases of 255 matches = 0.7843, the
reported coverage; the solver reports a yaw for every one of the 200. The number can only
fall. `off_yaw_coverage` in `experiments/metrics.py` inherits this; it is useful only as a
check that no yaw was withheld. The scorer is supplied and stays as it is.

### F8. Discovery delay is measured on the evaluation grid (info, confirmed)

`first_due` is the first *evaluation instant* at which an object is due, not
`first_observable_timestamp_ns`, and `first_found` is also an evaluation instant. A delay
shorter than the 0.5 s grid reads as 0, and objects first boxed before 0.5 s are counted
from 0.5 s. The reported mean of 0.038 s is one object one grid step late, not a
measurement of reaction time. The all-frames metrics are the place to measure that.

## 4. Questionable choices that are not bugs

| # | Choice | Where | What was measured |
|---|---|---|---|
| D1 | The switch margin is an absolute cost (1.0) while the cost grows with the number of boxes; the rule is also applied start by start, so the order of the starts matters | `static.py:206-218` | `row_5`: costs of 282.6 against 280.7 at 84 boxes decide a quarter turn. In 136 of 508 late fits another start was cheaper, in 8 by more than the margin. Order mattered in 1 of 1043 fits |
| D2 | The `quarter_swap` start (`yaw + pi/2` with the sides swapped) is the same prism as the current estimate; only the size prior tells them apart | `static.py:189` | ends on the incumbent's geometry in 230 of 430 runs, median cost difference 0.0; 430 of 2929 optimiser runs (15 %). For a pallet (equal priors) it can never win |
| D3 | A fit that stops at `max_nfev=40` is taken like a converged one | `static.py:115` | 43 of 2929 runs stopped at the cap; 6 of them were chosen |
| D4 | `sin(2 yaw)` prior, the `snap` start and the fan's `yaw = 0` start are in the **world** frame: they assume the world axes are the building's | `static.py:106`, `:192`, `:154` | not a frame error (the prior has period 90 degrees, as intended). On a recording whose world frame is turned against the racks it pulls to the wrong angles; no such case was run here |
| D5 | A confirmed track is never removed, whatever later images show; a tentative one lives 0.65 s from birth; a track with one box is reported only in the image of its birth and only at confidence >= 0.8 | `world.py:189-198`, `:68` | 55 tracks born for 13 objects, 38 dropped while tentative, 0 merges |
| D6 | The association gate is applied after the Hungarian assignment, so a pair under the gate can block a pair over it | `world.py:47-52` | not counted |
| D7 | Every other box in the image is a possible occluder, including false and second boxes | `world.py:129-131` | not counted |
| D8 | `except Exception` around `least_squares` hides any error, including one raised by a strategy's own code | `static.py:116` | 0 exceptions in 2929 runs on `session_a`. Suggest counting them in the trace |
| D9 | Module docstrings say "occluded and image-cut edges one-sided". Image-cut edges are not flagged: the *prediction* is clipped and compared two-sided | `static.py:1-3`, `baseline/solve.py:4-6` | text only |
| D10 | The shoulder correction of the person measurement needs a camera above `person_shoulder` (1.4 m): `ray_floor` returns `None` for a ray that does not descend and the loop gives up silently | `person.py:114-132` | camera at 1.7 m here; on a lower camera the correction is skipped without notice |
| D11 | Only the bottom edge has a detector shrink. Against projected true prisms the side edges also sit inside: xmin +0.039, xmax -0.038 of the width (median, 789 uncut boxes); the top edge differs by class (pallet -0.063, container +0.025) | `settings.json` `shrink` | this is the shortfall the project already studies (`it022`); the numbers mix detector and shape (the true prism is a bounding box of the load) |

Cosmetic: three different "near the border" thresholds for one idea (`H - 2`, `H - 3`,
`W - 4`; `static.py:43`, `person.py:109`, `static.py:137-139`); `h` is reused for the box height
inside `project_prism` after it was the prism height; a drum is a 16-gon inscribed in its
circle, so its silhouette is up to 1.9 % narrow (0.3 px at 5 m).

## 5. Checked and found correct

Each line was checked by the test or script named.

- **Frames and camera.** `cam_from_world` composes `T_world_robot` and `T_robot_camera` as
  the conventions define them; no transposed rotation. `project_point` and `ray_floor`
  invert each other (`test_camera_and_floor_ray_round_trip`). True prisms projected with this
  camera land on the detection boxes (median edge difference 3.3-3.8 px over 1004 boxes,
  the detector's own noise), which would not hold with a wrong frame, sign or pixel origin.
- **Yaw from the quaternion.** `2 * atan2(qz, qw)` equals the scorer's `quat_yaw` modulo
  2 pi, including for `qw < 0` (`misc.py`).
- **Footprint.** `ring_of` turns counterclockwise; `l` is along `yaw`
  (`test_footprint_rotation_is_counterclockwise`).
- **Projection and near-plane clipping** for every class-sized prism: 0 of 1119 random
  prisms, 0 of 1004 true prisms and 0 of 1477 fitted states differ from the sampled surface
  by more than the sampling step.
- **Pixel conventions.** Widths and overlaps use `+ 1` consistently (`iou`, sigmas, flags).
  The image rectangle is `[0, W-1] x [0, H-1]`; the half-pixel to the true border is below the
  1 px noise floor. A left edge cut by the image is reported at column 0 (median 0.0, 93
  boxes), as the clipped prediction says.
- **Bottom-edge shrink value.** Measured -0.060 of the height on uncut boxes; modelled 0.055.
- **Residuals.** Edge order, the one-sided sign ("the model may reach further out"), sigma =
  pixel floor and share of the box size. The hand-written soft-l1 gives exactly scipy's
  `soft_l1` cost (`test_hand_written_soft_l1_equals_scipy`).
- **Priors.** Size priors on the right parameters for boxes and drums; the axis prior has
  period 90 degrees and is in the world frame by design (D4).
- **Bounds and starts.** All starts lie inside the bounds; `least_squares` raised nothing in
  2929 runs.
- **Thinning.** For 301 to 2999 stored boxes the kept indices are distinct, ordered, start at
  the oldest and keep the newest 100 (`test_thinning_keeps_distinct_ordered_boxes`). Never
  reached on `session_a` (128 boxes at most), so no result there depends on it.
- **Output.** Position is the prism centre in the robot frame at the snapshot instant; yaw is
  the longer fitted side, in the robot frame, wrapped to `[-pi/2, pi/2)`
  (`test_reported_yaw_is_the_longer_side_in_the_robot_frame`). In the 30 snapshots: no
  `last_seen` after the snapshot, `observed` exactly when `last_seen` equals the instant, a
  yaw on every box-shaped object and on no drum or person, no repeated id.
- **Person measurement.** The feet row of a person box is not shrunk like a static bottom
  edge: box bottom minus projected feet is -0.5 px on average (-1.5 % of the height, 57
  boxes); range error of the raw measurement +0.14 m mean, 0.49 m rms.
- **Kalman update, uncertainty radius, coasting.** Standard update; the reported radius is
  `max(0.3, 2 sigma) + 1.5 dt` and contained the person 7 of 7 times; time is converted from
  ns once, in `advance` and `report_xy`.
- **Causality.** The baseline on the first 41 images gives the first 8 snapshots of the full
  run exactly (`misc.py`); apart from F4 nothing after an instant is read.
- **Determinism.** Baseline and `solver/` outputs of two separate runs are byte-identical;
  no iteration order depends on a set or on hashing.
- **Ground truth.** `eligibility` and `first_observable_timestamp_ns` agree with
  `detection_associations.jsonl` for every object and instant. `yaw_symmetry_rad` follows the
  10 % rule for all 12 static objects. `row_6` is the one object whose `size_m` is not listed
  longer side first; its `yaw` does point along the longer side, as documented (width error
  of the projected prism 0.0 +- 0.5 px that way, 5.3 +- 0.5 px the other way, 117 boxes).
- **Scorer.** The assignment takes as many pairs as possible and then the smallest total
  distance; yaw is wrapped by the object's symmetry; `world_to_robot` is right; the growing
  gate of a person out of view uses `last_observable_timestamp_ns` (`misc.py`).

Suspected and **not** confirmed (no reproduction built): a person merge while the older
track holds a pending return (`backup`) could later roll back to the state before the
merge; `last_v` is not capped at 1.5 m/s in `report_xy`; track ids compare as strings in the
merge order, which breaks above 999 tracks of a class.

## 6. Against `docs/findings.md` and `docs/phase1-results.md`

Read after the sections above were written.

| Their observation | This review |
|---|---|
| `row_5` yaw about 80-88 degrees for long periods (G1); margin 0 and 3 do not help (`it011a/b`) | No implementation bug found behind it. The trace shows two orientations within about 2 of a cost of 280 (D1), which fits their "cost difference within the margin" diagnosis. Nothing here contradicts the occlusion explanation |
| "Missing bottom-edge correction hurts person localization: wrong" (section 7) | Agrees, by another route: the person box bottom sits on the projected feet (-1.5 % of the height) |
| "200 of 255 matches carry yaw (drums and people are not scored)" | Same count; F7 adds that 0.784 is therefore a constant, not a result |
| `it012`: removing the axis pull and the snapped start hurts badly, "why ... was not examined" | No bug found in the prior (period, frame and weight are as intended). The review does not explain the size of the loss |
| "100 ms per step: our assumption" | F3 and `world.py:195` show the code holds the same assumption in two places |
| Discovery delay mean 0.038 s, p95 0.2 s | F8: these are on the 0.5 s evaluation grid |
| Person kept 7/7, 0 id switches | True, and F2 shows it rests on one return that passed the gate at 2.2 of 4.0 |
| G6: person cut by the image but the noisy box stops short | Consistent with the hard `box[3] >= H - 3` test read here; not examined further |
| Detected-minus-projected edge offsets "not clean" | D11 gives the per-edge medians; same conclusion |

Nothing in the two reports is contradicted by a finding here.

## 7. What this review does not establish

- `benchmark/`, the non-default strategies and `solver/worldmodel/occlusion.py` were not reviewed.
  Conclusions that rest on variant building or the all-frames metrics are not covered.
- Frequencies and effects are from `session_a` only; no held-out variant was run.
- F2 and F3 are shown on synthetic inputs. How often real recordings reach them is unknown.
- The static merge and the thinning never run on `session_a`; they were read, and the
  thinning unit-checked, but no recording exercised them here.
- Each suggested fix would be its own iteration with its own evaluation; only F1's was
  measured, in a patched run that leaves the repository code as it is.
