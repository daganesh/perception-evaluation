# Image box refinement (offline, `experiments/box_refine/`)

Evaluation tooling only: refines each static detection box on the 30 snapshot images of
`session_a` from the image, per image, no tracking. Nothing in `solver/` uses it.
Results and definitions: `docs/box-refine.md`.

## Files

| File | Role |
|---|---|
| `params.json` | Pre-declared parameters (ROI, GrabCut, SAM model + revision, corner method, verdict rule) |
| `common.py` | `Inputs`: snapshot times, detections, poses, `Camera`; never reads ground truth |
| `refine.py` | `grabcut_mask` (reuses `image_feasibility/segment.py`), `Sam` (SAM 2.1 via `transformers`), `refine_box` (mask -> box with one-sided fallbacks), `corners`, `single_view_yaw` |
| `truth.py` | ANALYSIS ONLY: visible truth box (projected prism less nearer prisms), edge states clean / cut / occluded, projected face corners |
| `run.py` | Runs all methods -> `cache/refined.json`, `cache/masks.npz` (git-ignored) |
| `analyse.py` | Per-edge tables and the pre-declared verdict -> `experiments/results/box_refine.{md,json}` |
| `overlays.py` | Best / worst overlays -> `docs/evidence/images/box_refine_*.png` |
| `edge_check.py` | Post hoc, mask-free: where the image's object edge lies against the prism |
| `replay.py` | `run`: refine every image of the 11 dev variants, unchanged solver per arm, runner scoring; `report` |
| `test_box_refine.py` | 19 synthetic tests (rendered box, fallbacks, truth, edge walk, replay plumbing, rules) |

## Run

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/box_refine/requirements.txt
.venv/bin/python -m unittest discover -s experiments/box_refine -p 'test_*.py'
.venv/bin/python experiments/box_refine/run.py        # ~4 min CPU; SAM weights ~0.9 GB downloaded once
.venv/bin/python experiments/box_refine/analyse.py [--person-diameter 0.5 --out ...]
.venv/bin/python experiments/box_refine/overlays.py
.venv/bin/python experiments/box_refine/replay.py run --jobs 6 && .venv/bin/python experiments/box_refine/replay.py report   # ~45 min
```

Needs torch, transformers and OpenCV (pinned in `experiments/box_refine/requirements.txt`).
Run scripts without `python -I`: they import their siblings.

## Facts worth knowing

- Masks beat the detection box on 3-4 of 4 edges (83 clean boxes). Edge-error IQR falls about 3x.
  The remaining 2 px inset to the prism is the yardstick's: the rendered objects end ~2 px inside
  their `size_m` prisms (`edge_check.py`, docs/box-refine.md s3).
- Replay (docs/box-refine-replay.md): GrabCut boxes on every image, all static classes, unchanged
  solver: position mean 0.141 -> 0.128 m over 11 variants, median 0.105 -> 0.067, p95 worse
  (0.385 -> 0.434). Drums gain most; box classes only fails the rule. Losses: `row_1`, `row_6`, `side_3` yaw.
  `row_1`'s image boxes are better than the detections; its loss is in the solver (cut box -> range).
- Corner cuts (`cut_check.py`, docs/box-refine.md s4): simulated cuts raise GrabCut's gross-edge share
  1.5% -> 10% on the remaining edges, but the clipped detection is worse (23%), so a "keep the
  detection edge on cut boxes" rule does not help at any threshold. Do not re-propose it.
- The venv needs the repo's `requirements.txt` too (jsonschema for the scorer).
- GrabCut ~19 ms/box; SAM 2.1 hiera-large ~0.95 s/box on CPU.
- Single-view yaw from the bottom corners picks the wrong long side on ~20% of views
  (`row_6` always, `back_2` ~22%); the footprint axis mod 90 deg has a median error of ~3 deg.
- A 1.5 m person cylinder as occluder hides far too much when the worker is near the camera; use 0.5 m
  (body) as the earlier studies do.
- The truth projection agrees with `benchmark/ceiling.py` `true_box` to rounding.
- In the solver since it080 (docs/box-refine-default.md): `solver/worldmodel/box_refine.py`, flag
  `box_refine` in solver/flags.json (on by default; adds the optional settings section `box_refine`,
  absent = off; settings.json stays the baseline), `--no-flag box_refine`. Same boxes as the
  replay. In view better (0.141 -> 0.127 m); memory position (+1.4 cm) and all-frames missed/false
  static instances worse (noise_s4 most); +120 ms per step. Under rule R2 NOT accepted even as a
  flag (significant harm; per-object gain rests on row_4). Owner kept it ON by default anyway
  (2026-12-08, after the run); it080's recorded decision stays 'rejected'.
- Baseline identity needs every default flag off (`--no-flag person_three_boxes --no-flag box_refine`).
- OFF by default with `--rt` (flags.json `default_rt: false`, owner 2026-12-08); `--rt --flag box_refine` turns it on.
- With `--rt`: 25.4 fps without box_refine, 6.3 fps with it (p95 step 100 -> 440 ms; Apple arm64, 8 CPUs;
  `experiments/box_refine_rt_fps.py`). Refinement costs ~120 ms/step, 3x the rest of the rt step.
