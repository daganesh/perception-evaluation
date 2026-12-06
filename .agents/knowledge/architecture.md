# Architecture

## Layout

| Path | Role |
|---|---|
| `baseline/solve.py` | Supplied solver (~720 lines, single file). **Keep unchanged** — it is the comparison point |
| `baseline/README.md` | Original author's design notes; their scores are from a less noisy dataset |
| `session_a/input/` | Development inputs: `calibration.json`, `robot_poses.jsonl`, `detections.jsonl`, `evaluation_timestamps.json`, `recording/` (150 PNGs at 10 Hz, 640x360) |
| `session_a/ground_truth/` | Reference answers for scoring only — never a runtime input |
| `submission_schema/` | `submission.schema.json`, `conventions.md`, `example_submission.jsonl` |
| `tools/score_session.py` | CLI wrapper: scores a submission for one session dir |
| `tools/evaluate_submission.py` | Scoring logic (matching, detection/localization/memory metrics) |
| `tools/wm_frames.py` | Frame math: quaternions, `world_to_robot`, pose interpolation |
| `requirements.txt` | numpy 2.2.6, scipy 1.15.3, jsonschema 4.23.0 |

New solver code must live **outside** `baseline/` and be callable as
`python solve.py <input_folder> <submission_file>` with one fixed config.

## Baseline data flow (`baseline/solve.py`)

1. `run(inp)` loads calibration (`Camera`), poses (yaw from quaternion,
   linear interpolation in `pose_at`), detections and evaluation timestamps.
2. Detection frames are fed in time order to `WorldModel.step(t, pose, dets)`
   until the clock reaches each evaluation timestamp — strictly causal.
3. `WorldModel.step` does, in order: static association (Hungarian on
   predicted-box overlap), person association (on the floor, Mahalanobis +
   reach gate), static updates with occlusion flags, births, track merges,
   confirm/drop.
4. `WorldModel.snapshot(t, pose)` converts world-frame tracks to `base_link`
   and writes one JSON line per evaluation timestamp.

## Core classes

- `Camera` — pinhole projection, `ray_floor`, `project_prism` (clips to image).
- `StaticTrack` — prism (box/cylinder) fitted by `scipy.optimize.least_squares`
  over all attributed boxes. See `static-objects.md`.
- `PersonTrack` — constant-velocity Kalman filter on the floor point. See
  `person-tracking.md`.
- `WorldModel` — owns tracks, IDs (`pallet_001`, `person_001`, ...), association and reporting.

## External dependencies

numpy, scipy (`least_squares`, `linear_sum_assignment`); jsonschema is used
only by the scorer. The baseline never reads the images; a new solver may.
No ROS, simulator or network access is needed.

## Solver flags (`solver/flags.json`)

- `solver/settings.json` stays the baseline. The program adds the flags marked `"default": true`
  (`settings.with_flags`), with and without `--rt`. `--flag NAME` / `--no-flag NAME` change the set.
- `person_three_boxes` (`it030`, reporting seam): **on by default** (owner, 2026-12-06).
  `predicted_occlusion` (`it060`, observation model): off, opt-in.
- `--settings FILE` is taken as written: no default flag is added (the experiment runner relies on it).
- Baseline output: `python solver/solve.py IN OUT --no-flag person_three_boxes`.
- One flag per seam; to promote a variant, add it to `flags.json` (tests: `solver/tests/test_flags.py`).
