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
| `test_box_refine.py` | 14 synthetic tests (rendered box, fallbacks, truth states, verdict) |

## Run

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/box_refine/requirements.txt
.venv/bin/python -m unittest discover -s experiments/box_refine -p 'test_*.py'
.venv/bin/python experiments/box_refine/run.py        # ~4 min CPU; SAM weights ~0.9 GB downloaded once
.venv/bin/python experiments/box_refine/analyse.py [--person-diameter 0.5 --out ...]
.venv/bin/python experiments/box_refine/overlays.py
```

Needs torch, transformers and OpenCV (pinned in `experiments/box_refine/requirements.txt`).
Run scripts without `python -I`: they import their siblings.

## Facts worth knowing

- Masks beat the detection box on 3-4 of 4 edges (83 clean boxes). Edge-error IQR falls about 3x;
  the median inset to the prism stays at 2-3 px per edge for every method. That inset is most likely
  the asset not filling its `size_m` prism, not the segmenter.
- GrabCut ~19 ms/box; SAM 2.1 hiera-large ~0.95 s/box on CPU.
- Single-view yaw from the bottom corners picks the wrong long side on ~20% of views
  (`row_6` always, `back_2` ~22%); the footprint axis mod 90 deg has a median error of ~3 deg.
- A 1.5 m person cylinder as occluder hides far too much when the worker is near the camera; use 0.5 m
  (body) as the earlier studies do.
- The truth projection agrees with `benchmark/ceiling.py` `true_box` to rounding.
