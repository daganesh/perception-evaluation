# Data and conventions

Authoritative source: `submission_schema/conventions.md`. This is a digest.

## Inputs (`session_a/input/`)

| File | Content |
|---|---|
| `calibration.json` | 640x360 pinhole, no distortion (fx=fy=381.91, cx=330.4, cy=177.24); `T_robot_camera` 4x4, camera 1.26 m forward, 1.7 m up, pitched down ~20° |
| `robot_poses.jsonl` | `T_world_robot` per tick: `position_m` (z=0), `orientation_xyzw` (pure yaw), ~30 Hz |
| `detections.jsonl` | One line per image (10 Hz): list of `{class, bbox, confidence}`; **noisy** version |
| `evaluation_timestamps.json` | `timestamps_ns`: 30 instants, every 0.5 s from 500000026 to 15000000782 |
| `recording/images.jsonl`, `recording/images/*.png` | 150 frames; unused by the baseline |

Classes: `pallet`, `drum`, `case`, `container`, `person`. Detections may be
missing, have edges off by a few percent, be false, or duplicate an object.
`confidence` is lower for false boxes on average but does not separate them.
No identities, no depth.

## Time

Integer nanoseconds on the dataset clock (0 = first image). Images,
detections and poses with the same timestamp are the same instant. Values
are simulator ticks — copy, never compute or round.

## Frames

`T_a_b` maps frame b into frame a: `p_a = R_a_b p_b + t_a_b`.
`world` (z up), `base_link` (x forward, y left, z up, on the floor), camera
optical (x right, y down, z forward). Floor is flat to 3 cm. Angles in
radians, CCW about +z. Helpers: `tools/wm_frames.py`.

## Bounding boxes

`[xmin, ymin, xmax, ymax]`, whole pixels, **both ends inclusive** (width is
`xmax - xmin + 1`). Pixel centre of top-left is (0, 0). A box covers only the
visible part (occluded or image-cut objects get partial boxes).

## Output (one JSON line per evaluation timestamp)

`{timestamp_ns, frame_id: "base_link", objects: [...]}`; each object has
`object_id`, `class`, `x`, `y` (centre of footprint on the floor, robot frame
at that instant), `yaw` (to the longer side; mod π, mod π/2 if square within
10 %; `null` allowed; unread for drum/person), `last_seen_timestamp_ns`,
`status` (`observed` iff a detection at this timestamp, else `remembered`),
optional `position_uncertainty_m` (read only for out-of-view persons).

- Report everything believed present, including out-of-view objects.
- IDs must be unique per snapshot and stable across the whole recording.
- Everything except people is static; people walk ≤ 1.5 m/s in a fixed
  arms-out pose (box sides are arm tips, not the body).
