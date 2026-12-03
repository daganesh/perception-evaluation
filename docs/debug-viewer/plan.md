# Debug viewer: plan

Status: implemented in `viewer/` (see `viewer/README.md`). Design and implementation go on a new
branch, tracked by a new issue and PR.

## Goal

A debugging visualization for the world model. It loads a folder of input
sessions and a folder of outputs, lists the sessions, and for the selected one
shows (1) a player with video frames and overlays and (2) a per-frame table of
detections against ground truth (GT) with totals. Outputs can be shown or
hidden, and the table's metrics can be chosen.

## Decisions

Confirmed:

- **A "video" is a session folder** in the kit's format.

Proposed, open until confirmed:

| # | Question | Proposed default | Alternative |
|---|---|---|---|
| 1 | App type | Local web app: Python server, plain HTML/JS, no build step | Qt desktop app; static HTML export |
| 2 | "Detected" in the table | Two tabs: world-model objects vs GT, and raw 2D detections vs GT associations | Only one of the two |
| 3 | Frames between snapshots | Hold the last snapshot, re-projected with the current robot pose, dimmed and labelled with its age | Show on snapshot frames only; interpolate |
| 4 | Output folder layout | `<outputs>/<session_name>/<run_name>.jsonl` | `<run_name>/<session_name>.jsonl` |
| 5 | "Create all video frames" | Render live in the browser, with an export of all frames to PNG (MP4 if `ffmpeg` is present) | Pre-render to disk on load |
| 6 | 3D world view | Top-down world map beside the video, plus coordinate labels | Rotatable 3D scene |

## Data

```
<inputs>/
  session_a/                     one entry in the video list
    input/
      recording/images.jsonl     frame list and timestamps
      recording/images/*.png
      calibration.json
      robot_poses.jsonl
      detections.jsonl
      evaluation_timestamps.json
    ground_truth/                optional
      ground_truth.jsonl
      detection_associations.jsonl

<outputs>/
  session_a/
    baseline.jsonl               one run, in the submission schema
    improved.jsonl
```

Facts about `session_a` that shape the design:

- 151 frames at about 10 Hz, 640x360.
- 30 snapshot times, all of them image times (frames 5, 10, ..., 150). Frames
  0-4 precede the first snapshot.
- Every image timestamp has a robot pose.
- World-model outputs and GT exist only at snapshot times. Detections and
  associations exist for every frame.
- GT is in the world frame. Submissions are in the robot frame at their own
  timestamp.

## Architecture

```
viewer/
  server.py      HTTP server on 127.0.0.1, JSON API and static files
  sessions.py    discovers and loads sessions and runs
  geometry.py    transforms and projection (reuses tools/wm_frames.py)
  metrics.py     per-frame rows and totals (reuses tools/evaluate_submission.py)
  static/        index.html, app.js, style.css
  tests/
```

- `baseline/`, `tools/`, `session_a/` and `submission_schema/` stay unchanged.
  The viewer only imports from `tools/`.
- No dependencies beyond `requirements.txt`; the server uses the standard
  library.
- Matching and errors come from the official scorer, so the viewer cannot
  disagree with `score_session.py`.
- The server computes all geometry; the browser only draws it.
- The viewer is a development tool that reads GT. No solver imports it.

| Endpoint | Returns |
|---|---|
| `POST /api/load` | Takes the two folder paths; returns the session list, their runs and any load errors |
| `GET /api/session/<name>` | Frames, snapshot indices, run names, per-run totals |
| `GET /api/session/<name>/frame/<i>` | Overlay geometry and table rows for one frame |
| `GET /api/session/<name>/image/<i>` | The PNG |

A browser folder picker does not reveal full paths, so folders are chosen with a
path field and a server-side folder browser, or given on the command line:
`python viewer/server.py --inputs <dir> --outputs <dir>`.

## Coordinates and overlays

- Robot to world: pose at the snapshot's own timestamp. World to current frame:
  pose at that frame. Then robot to camera with the inverse of
  `T_robot_camera`, then pinhole projection. Geometry is clipped at a near
  plane so objects behind the camera do not wrap around.
- **GT** has a size and yaw, so it is drawn as a projected 3D box (longer side
  along yaw), with its floor centre marked. A person is drawn as an upright
  cylinder, since their yaw is a walking direction.
- **Run outputs** have no size or height, so none is invented: a floor marker,
  a short vertical post, a yaw arrow where yaw is given, the uncertainty circle
  where stated, and `object_id`.
- **Input detections** are 2D boxes with class and confidence, coloured by true,
  false or duplicate when associations exist.
- Labels carry both coordinate sets: image `(u, v)` of the floor centre, world
  `(x, y)`, and robot-frame `(x, y)`. Hover shows all of them; each can be
  toggled as an always-on label.
- **World map**: top-down view with the robot, its path so far, the camera field
  of view, GT and every visible run, with a line from each prediction to its
  matched GT object.

## UI

- Left: folder fields and the session list.
- Centre: player, and the world map beside it.
- Right or top: show/hide toggles for GT, input detections and each run (one
  colour per run), and for label types.
- Bottom: the table.

Player controls: previous/next frame, previous/next snapshot, play/pause, a
slider with snapshot ticks, and keyboard shortcuts (arrows for frames,
Shift+arrows for snapshots, space for play). The header shows frame index,
timestamp and snapshot age.

Selecting a row highlights the object in the video and on the map, and the
reverse.

## Table

**World model tab.** One row per GT object per visible run, plus rows for
unmatched predictions. Selectable columns (the choice is remembered):

- identity: GT id, class, run, `object_id`
- outcome: matched, missing, false positive, duplicate, excluded
- group: in view, out of view, person out of view
- position: GT and predicted world `(x, y)`, robot `(x, y)`, image `(u, v)`
- errors: distance, dx, dy, range, yaw error
- state: status (reported and expected), time since last seen, ID switch,
  stated uncertainty and whether it contains the object

**Detections tab.** One row per input detection: class, bbox, confidence,
associated GT id, true/false/duplicate. The kit has no GT boxes, so there is no
IoU or 2D box error. Missed objects are listed on snapshot frames only, where GT
says what is in view.

**Totals line.** One per visible run: for the current snapshot, and for the
whole recording (recall, precision, false positives, duplicates, mean, median
and p95 error, recall within 10/25/50 cm, yaw error, memory retention, ID
switches). The whole-recording numbers equal the scorer's `summary.json`. The
detections tab totals true, false and duplicate boxes for the frame and the
recording.

Between snapshots the table keeps the last snapshot's rows and values, marked
with their age. Metrics are never computed against interpolated GT.

## Missing or bad data

- No `ground_truth/`: overlays and positions work; GT columns and metrics are
  disabled with a note.
- No runs for a session: GT and detections only.
- A run that fails schema validation is listed with its error and not loaded.
- A missing snapshot is shown as such, and its objects count as missing, as the
  scorer does.

## Testing

- Projection and transforms: hand-computed cases, round trips, behind-camera
  clipping.
- Metrics: totals for a baseline run equal `score_session.py` output.
- Loading: missing GT, missing runs, invalid run, several sessions.
- Visual check: projected GT boxes sit on the objects in the images and roughly
  agree with the detection boxes.

## Milestones

1. Session and run loading, CLI arguments, tests.
2. Geometry and overlay data, tests.
3. Player: frames, input detections, GT and run overlays, controls, toggles.
4. World map and coordinate labels.
5. Tables, column selection, totals, scorer parity test.
6. Frame export and `viewer/README.md`.

## Not planned

Editing or annotating data, running solvers from the app, real video files, and
serving beyond localhost.
