# it063: the person's arms in the predicted occlusion

A follow-up to [it062](it062-results.md). Parent and baseline: `it001_baseline_dev11`. Development
variants only (11); held-out variants are not run.

**Status: pre-declared, not run.**

## 1. Pre-declaration (committed with the strategy, before any run)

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
