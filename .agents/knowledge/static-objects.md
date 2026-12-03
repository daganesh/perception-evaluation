# Static objects (baseline)

Code: `StaticTrack` and the static parts of `WorldModel.step` in
`baseline/solve.py`. Design rationale: `baseline/README.md`.

## Model

- Each object is a prism on the floor in the world frame: box
  `p = [x, y, yaw, l, w, h]` or drum cylinder `p = [x, y, d, h]`
  (`footprint`, `ring_of`, `NCYL = 16` sides).
- `StaticTrack._init` seeds position from the bottom edge ray hitting the
  floor (stepped back half a footprint), else the box centre at half height,
  else 10 m ahead. Sizes start from `PRIOR[cls]` (mean, sigma).
- `StaticTrack.fit` runs `scipy.optimize.least_squares` (soft-L1) over every
  attributed box: each edge of the clipped projected prism
  (`Camera.project_prism`) vs the detection edge, sigma
  `hypot(px_sigma, rel_sigma * box_size)`, plus size priors and a weak yaw
  pull to world axes (`yaw_sigma`).
- `shrink=(0,0,0,0.055)`: the detector's bottom edge sits 5.5 % of the box
  height above the silhouette — the author's largest single accuracy gain
  and the one sharp (non-plateau) constant.
- Occlusion: `occlusion_flags` marks edges lying inside a nearer box as
  one-sided (model may extend past, never short). `occluder_box` narrows a
  person's box to the body column.
- Multistart: for the first `multistart_hits` boxes a fan of ranges is tried;
  every `flip_every` boxes the quarter-turned footprint; a new minimum must
  win by `switch_margin`. `max_obs=300` boxes kept (newest third whole).

## Association and lifecycle (`WorldModel.step`)

1. Predict each track's box; Hungarian assignment on overlap score vs same-
   class detections, gate `gate` (looser `gate_young` for < `young_hits`).
2. An unmatched box with IoU > `dup_iou` over a matched same-class box is
   taken as a second box on that object (not a birth).
3. Remaining boxes spawn tentative tracks. Confirmed at `confirm_hits=3`;
   tentative tracks expire after `tentative_ttl` frames.
4. Reported early with `report_hits=2`, or one box with confidence ≥
   `report_conf=0.8` at the snapshot's own timestamp.
5. Two tracks within `merge_dist` that never appear in the same image are
   merged into the older one (keeps IDs stable).
6. Confirmed static tracks are kept forever.

## Known weaknesses (to investigate)

- Range set mostly by priors when the bottom edge is always hidden or the
  object is first seen beyond ~20 m.
- Quarter-turn yaw ambiguity on near-square footprints; in this kit yaw p95
  is 1.4 rad and coverage 0.78.
- `PRIOR` and `shrink` were tuned on this recording's ground truth by the
  original author — risk of overfitting to the simulator's assets.
- Runtime ~110 s, dominated by repeated full refits.
