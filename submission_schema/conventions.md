# Conventions

Everything a submission has to agree with. `submission.schema.json` checks the
shape; this page gives the meaning.

## Time

- Every timestamp is an integer number of nanoseconds on the **dataset
  clock**: zero is the first image of the interval.
- Images, detections, robot poses and evaluation timestamps share that clock.
  An image, the detections of it and a robot pose with the same timestamp
  describe the same instant.
- The values are the simulator's own ticks, so they are not round numbers
  (`500000026`, not `500000000`). Copy them, do not compute them.

## Frames and transforms

`T_a_b` maps coordinates expressed in frame `b` into frame `a`:
`p_a = R_a_b * p_b + t_a_b`.

| Frame | Axes | Origin |
|---|---|---|
| `world` | x, y horizontal, z up | fixed in the building |
| `base_link` (robot) | x forward, y left, z up | on the floor, under the robot |
| camera (optical) | x right, y down, z forward | the camera's projection centre |

- `robot_poses.jsonl` gives `T_world_robot`: `position_m` is the robot frame's
  origin in the world, `orientation_xyzw` the rotation as a unit quaternion
  `[x, y, z, w]`. The robot stays on the floor: `z = 0`, and the rotation is a
  pure yaw.
- `calibration.json` gives `T_robot_camera` as a 4x4 matrix. The camera is
  rigid on the robot.
- Distances are metres. Angles are radians, positive counterclockwise seen
  from above (about `+z`).
- The floor is flat: the plane `z = 0` of the robot frame, to within 3 cm.

## Camera

- Pinhole, no distortion: a camera-frame point `(X, Y, Z)` lands on
  `u = fx * X / Z + cx`, `v = fy * Y / Z + cy`.
- `u` grows to the right, `v` grows downward, and the centre of the top-left
  pixel is `(0, 0)`. Pixel `(u, v)` is column `u`, row `v` of the image.

## Detections

`detections.jsonl` has one line per image, in time order, with every object
detected in that image (the list can be empty).

- `class` is one of `pallet`, `drum`, `case`, `container`, `person`. A dataset
  holds some of them; the first one has pallets only. Below, "object" is any
  of them and "pallet" is said where only a pallet is meant.

- `bbox` is `[xmin, ymin, xmax, ymax]` in whole pixels: `xmin`, `ymin` are the
  column and row of the box's top-left pixel, `xmax`, `ymax` those of its
  bottom-right pixel, **both inclusive**. A box is `xmax - xmin + 1` pixels
  wide. It never leaves the image: `0 <= xmin <= xmax <= width - 1`, the same
  for rows.
- The box encloses the part of the object that the camera actually sees (a
  pallet with whatever is loaded on it). An object partly hidden behind
  another, or cut by the image border, has a box around its visible part
  only.
- An object has a detection whenever enough of it shows; small or mostly
  hidden objects have none.
- The detections are synthetic, and you were given one of two versions of
  the file and told which:
  - **Ideal**: no noise, no misses, no false alarms. `confidence` is always
    `1.0`.
  - **Noisy**: what a detector that errs would report. A box can be missing
    from an image although the object shows; a box's edges are off by a few
    percent of its size; and some boxes are false, either where no object is
    or a second box on an object. `confidence` is between 0 and 1 and tends
    to be lower for a false box, but does not separate the two.
- The order of the detections within a line carries no meaning, and a
  detection carries no identity: which box is which object from one image to
  the next is yours to work out.

## Submission

One file, `submission.jsonl`: one line per timestamp in
`evaluation_timestamps.json`, each a snapshot of your world model at that
instant, expressed in the robot frame **at that instant**. Use only data with
a timestamp up to and including the snapshot's.

```json
{
  "timestamp_ns": 1000000052,
  "frame_id": "base_link",
  "objects": [
    {
      "object_id": "pallet_001",
      "class": "pallet",
      "x": 3.2,
      "y": -0.7,
      "yaw": null,
      "last_seen_timestamp_ns": 1000000052,
      "status": "observed"
    }
  ]
}
```

- `class`: the object's class, as in the detections. An object reported under
  another class is not the same object.
- `x`, `y`: where the object is, metres, `x` forward and `y` left of the robot
  frame's origin. The point reported is the **centre of the object's base on
  the floor** (the centre of its footprint), not its nearest face and not the
  point where its box meets the floor. For a person it is the point on the
  floor under the middle of the body. `z` is 0 and is not reported.
- `yaw`: radians, counterclockwise, from the robot's `+x` axis to the **longer
  side of the object's footprint** (a pallet with its load, seen from above).
  A pallet, a case or a container looks the same from both ends, so `yaw` and
  `yaw + pi` are the same answer. Where the footprint is square to within
  10 %, any of its four sides is right: `yaw + pi / 2` is the same answer
  too. `null` means you did not estimate it. A drum is round and a person's
  heading is not asked: their `yaw` is not read.
- `object_id`: your own name for the object. It must be unique within a
  snapshot and should stay with the same physical object for the whole
  interval, including after it has left the view and come back.
- `status`: `observed` when the object has a detection at this timestamp,
  `remembered` when you are carrying it from earlier detections. With the
  noisy file that is your own judgement of which boxes are real.
- `last_seen_timestamp_ns`: the timestamp of the newest detection you
  attributed to this object; never later than the snapshot's.
- `position_uncertainty_m`: optional. The radius, in metres, of the circle
  around `(x, y)` in which you believe the object is. It is read only for a
  person who is out of view (below).
- Report every object you believe is there, including those now out of view.
  You are asked for an object from its first detection on. One you found in
  the images yourself, with no detection of it, counts neither for nor
  against you. One reported where no image has shown an object is a false
  positive.

### A person who has left the view

Everything but a person stands still. A person walks, at up to 1.5 m/s, so
once they are out of the image nobody can say where they are. You are still
asked to hold them in the world model: a robot that forgets a person the
moment they step out of view is not safe.

- While a person is in view, report where they are, like any object.
- Once they are out of view, keep reporting them, with `status` `remembered`
  and your best `x`, `y`. That position is not held to an accuracy. It counts
  as the person as long as it lies within the distance they can have walked
  since their last detection (1.5 m/s times the time since then, plus 1 m).
- State `position_uncertainty_m` if you can. The report then says how often
  your radius contained the person and how large it was: a radius that grows
  with the time since you saw them is what is looked for, one that covers the
  building is not.

`example_submission.jsonl` shows the format. Its timestamps and numbers are
illustrative, not the answer to this dataset.

## Scoring, in short

For each evaluation timestamp your objects are paired one to one with the true
ones of the same class by position. No pair is farther apart than 1 m; that
distance only decides which of your objects speaks for which true one, it is
not the accuracy asked of you. Three things are reported, each on its own:

- **Detection.** Of the objects you should know of that the camera sees at
  that instant, the share you report, in all and per class. Of the objects
  you report, how many are no object at all (false positives) and how many
  are a second report of one.
- **Localization.** For the objects in view: the position error (mean,
  median, 95th percentile), the share you place within 10, 25 and 50 cm, the
  yaw error and how many of your objects carry a yaw.
- **Memory.** For the objects no longer in view: the share you still report,
  how far off they are, and how often an object's `object_id` changed. A
  person out of view is counted apart, as above: kept or lost, and what your
  stated uncertainty was worth.

An object counts from the first image that has a detection of it; with the
noisy file, from the first image where its box was not withheld. A missing
snapshot counts as every object missing at that timestamp.
