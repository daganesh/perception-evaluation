# Debug viewer

A local web app for looking at a world model against ground truth. Python
standard library server plus plain HTML/JS; no build step and no dependencies
beyond `requirements.txt`. It reads GT, so it is a development tool: no solver
imports it.

```bash
python viewer/server.py --inputs <dir> --outputs <dir>
```

Then open <http://127.0.0.1:8765/> (localhost only). The folders can also be
typed or browsed in the page. `--port` and `--export-dir` (default
`viewer_export/`) are optional.

## Folders

```
<inputs>/<session>/input/...  and optional  ground_truth/...   (the kit's format)
<outputs>/<session>/<run>.jsonl                                (submission schema)
```

For this repo: `--inputs .` lists `session_a`. A run that fails schema
validation is listed with its error and not loaded. Without `ground_truth/`,
overlays and positions work but GT columns and metrics are disabled.

## What you see

- **Player**: frame, input detections (green true, red false, orange duplicate),
  GT as projected 3D boxes (cylinders for people and drums), each run as a floor
  marker, post, yaw arrow and uncertainty circle. Between snapshots the last
  snapshot is held, re-projected with the current pose, dimmed, and its age is
  shown. Hover for image / world / robot coordinates; toggle always-on labels.
- **World map**: top-down robot, path, camera field of view, GT, runs, and a line
  from each prediction to its matched GT object.
- **Table**: *World model* tab (one row per due GT object per run plus unmatched
  predictions; choose columns, remembered in the browser) and *Detections* tab.
  Totals are shown for the current snapshot and the whole recording; the latter
  equals the scorer's `summary.json` (tested). Click a row, video object or map
  object to highlight it everywhere.
- **Keys**: arrows step frames, Shift+arrows jump snapshots, space plays.
- **Export frames**: renders every frame (video + map) to PNGs in the export
  folder, and an MP4 if `ffmpeg` is installed.

Matching and errors come from `tools/evaluate_submission.py`. Metrics are never
computed against interpolated GT.

## Tests

```bash
python -m pytest viewer/tests
```
