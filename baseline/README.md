> Original author notes. Historical scores below refer to earlier, less noisy
> data, not the supplied development inputs. See ../README.md for the assignment.

# Vision world-model exercise, goods row, noisy detections

Files:

- `solve.py`: the supplied solver. Needs Python 3 with numpy and scipy.

Run from the candidate kit root:

```
python3 baseline/solve.py session_a/input baseline_a.jsonl
```

About 40 s for this recording on a laptop. The images are not read. Only the
calibration, the robot poses and the detections are used.

## How it works

At each instant the state uses detections up to that instant only. The
detections are consumed in time order and a snapshot is written when the clock
reaches an evaluation timestamp.

**Standing objects.** Each object is a prism standing on the floor in the world
frame: a box (centre, yaw, length, width, height) or, for a drum, a cylinder
(centre, diameter, height). The prism is projected into every image the object
was boxed in, cut to the image rectangle, and its bounding box is compared with
the detection, edge by edge. A robust least-squares fit over all boxes
attributed to the object so far gives position, size and yaw together. This
uses the parallax of the robot's own motion, so the estimate tightens as the
robot drives.

- Noise model: an edge is off by about 5 % of the box size, with a one pixel
  floor, and the loss is soft-L1.
- The reported bottom edge sits about 5.5 % of the box height above the
  silhouette's. This is modelled, and it is the largest single gain in
  accuracy (it removes a range bias that grows with distance).
- An edge that lies inside a nearer box (a lower bottom edge means nearer on a
  flat floor) may be hidden. It becomes one-sided: the model may reach
  further than the box, never less. A person's box counts as an occluder only
  along the body column, since the arms-out box is mostly air.
- A box cut by the image border is handled by cutting the projected prism to
  the image before taking its box, so a half-visible object still constrains
  the fit.
- Class size priors keep the range sane while only one or two boxes exist.
  There is also a weak pull of the footprint towards the world axes.
- The fit has local minima (range with one box, the footprint turned a quarter).
  Extra starts are tried and one wins only if it is clearly better.

**Association.** A track's predicted box is matched to the detections of its
class by overlap (Hungarian assignment). A track needs three boxes to be
confirmed. It is reported earlier with two boxes, or with one confident box at
the snapshot's own timestamp. An unmatched box lying over a matched one of the
same class is taken as a second box on that object. Standing objects are kept
for ever once confirmed, and keep their identifier when they return to view.

**Person.** A constant-velocity Kalman filter on the floor point. The range
comes from the bottom of the box (the feet). The bearing comes from the box
centre taken at shoulder height, because the sides of the box are the arm tips
and those sit well above the floor. When a box is missed the track coasts for
half a second. Out of view, the person is held where they were last seen with
`position_uncertainty_m = r0 + 1.5 m/s * time since last seen`. A single box
far from where a long-unseen person was does not move them: a return has to be
borne out by further boxes.

## What was tuned, and on what

The constants in `CFG` and the class size priors were chosen against the
ground truth of this recording. Each was checked to sit on a plateau: moving it
by a third changes the scores little. The exception is the bottom-edge cut,
which is sharp (4 % is clearly worse than 5 to 6 %). The solver was also run
on synthetic scenes with other layouts, a turn and two people, to check that
tracks, identifiers and the person logic hold outside this recording.

Own scoring against the ground truth of this recording, following
`conventions.md`:

| | |
|---|---|
| Detection, objects in view | 256 of 257 reported, 0 false positives, 0 duplicates |
| Position error, in view | mean 7 cm, median 5 cm, 95th percentile 21 cm |
| Within 10 / 25 / 50 cm | 83 % / 97 % / 99 % |
| Yaw error | mean 5.6 degrees, every box-like object carries a yaw |
| Memory, out of view | all kept, mean 5 cm off, no identifier change |
| Person out of view | kept at all 7 instants, always inside the stated radius |

## Known limits

- An object whose bottom edge is always hidden, or one first seen beyond about
  20 m, has its range set mostly by the class size prior until parallax
  builds up.
- Yaw of a nearly square footprint, or of one seen from one side only, can be
  off by a quarter turn.
- The size priors and the bottom-edge cut describe this simulator's assets and
  detector. Another detector would need them measured again.
