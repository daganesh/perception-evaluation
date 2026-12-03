# Ground truth of this session

For scoring yourself and for finding out where a solution goes wrong. It is
not an input: a solution never reads this folder.

## `ground_truth.jsonl`

One line per evaluation timestamp: every object of the scene at that instant,
in the **world** frame (`../input/robot_poses.jsonl` takes it to the robot
frame; `tools/score_session.py` does that for you).

| Field | Meaning |
|---|---|
| `gt_id` | the object's name in the scene. Never compared with your `object_id` |
| `class` | as in the detections |
| `x`, `y` | the centre of the object's base on the floor, metres, world frame |
| `yaw` | radians, world frame: the direction of the longer side of the footprint, as `conventions.md` asks it of you. For a person, the direction they walk in |
| `yaw_symmetry_rad` | the turn that leaves the object looking the same: a half turn, or a quarter turn for a square footprint. `null` where no heading is asked |
| `size_m` | the object's two horizontal sides and its height, metres. The sides are in the order of its model, not by length |
| `moving`, `max_speed_mps` | a person: `true` and 1.5. Everything else stands still |
| `eligibility` | what the detections you were given say of it at this instant: `observed` (a box of it in this image), `remembered` (not now, but earlier) or `never_observable` (no box of it yet: you are not asked for it) |
| `first_observable_timestamp_ns`, `last_observable_timestamp_ns` | the first and the newest image so far with a box of it |
| `in_view` | whether this image shows enough of it to be detected, whether or not the detections have a box of it here (some are withheld) |
| `image_evidence` | what the images so far showed of it, whatever the detections say: `visible`, `glimpsed` or `none` |

## `detection_associations.jsonl`

One line per image, in the order of `../input/detections.jsonl`: for the
detection at `detection_index` of that image's list, the `gt_id` of the object
it is a box of, or `null` for a false box.
