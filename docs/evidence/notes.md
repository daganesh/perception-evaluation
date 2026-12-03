# Session 0: evidence notes (raw material)

Notes from the first exploration session (2026-12-03). Numbers come from `outputs/` (regenerate with
`sh analysis/exploration/run_all.sh`). Timing machine: an 8-core Mac, Python 3.13.
All results are on one recording (`session_a`). Perturbations are single-seed.

## Facts about the baseline (read from code)
- Inputs used: calibration, robot poses, detections, evaluation timestamps. Images are never read.
- Static objects: 3D box/cylinder fitted (robust least squares) to up to 300 stored 2D boxes; class size priors; occluded edges one-sided.
- Detection confidence is not used as a weight in the static fit.
- Person: constant-velocity Kalman filter on a floor point; held when unseen, radius grows 1.5 m/s.
- Extra starts are tried for young/border-cut tracks and quarter turns on every 2nd hit; for tracks with >6 boxes an alternative must win by cost 1.0 (`switch_margin`).
- Track timeouts are written assuming about 10 Hz.
- No tests or scene generator in the kit. Synthetic scenes are only mentioned in `baseline/README.md` (not included).

## Measurements (files in `outputs/`)
| Topic | File |
|---|---|
| Official score, 30 snapshots | `baseline_score.txt`, `baseline_summary.json` |
| Run time | `baseline_time.txt` (62-69 s over runs, for a 15 s recording) |
| Per-step latency and profile (includes profiler overhead) | `profile.txt` |
| Errors by class/object, yaw timeline, person out of view, input detection errors, speeds | `breakdown.txt` |
| Output checked at all 151 images (static objects: presence only; person: count only) | `all_frames.txt` |
| Perturbed detections: drop30, jitter5, nobias | `perturbed_scores.txt` |
| Bottom-edge correction on person boxes | `person_correction.txt` |
| How often the previous estimate wins the fit | `starts.txt` |

Failure images are in `images/` (red = estimate, green = truth, yellow = detection). They show worst frames, not typical ones.

## Input errors versus output errors (do not mix them up)
- Input: 51 of 1152 boxes are labelled false; 40 of 257 in-view cases at the 30 snapshots have no box.
- Output at 30 snapshots: 1 missed (drum `back_1`, 8.5 s), 1 false positive (`person_006`, 10.0 s).
- Output over all 151 images: 1 static unmatched prediction (`container_013`, 10.1 s); 6 static object-instances missing
  (5 within the first 0.1 s, plus `back_1`); a second person reported in 7 images (9.8-10.4 s); person never lost after first box.
  **These count as failures even where the snapshots are correct** (decision of the repository owner).

## Visual reading of failures (hypotheses, untested)
- `row_2` yaw: footprint 1.2 x 1.0 m; both orientations fit the 2D box about equally; image edges could separate them.
- `row_5` yaw/position: about half hidden behind a drum. `row_6`: far, behind the person, length underestimated.
- `row_3`: size overestimated (1.10 x 0.94 vs 0.86 x 0.84 m), probably the pallet size prior.
- `side_3`: nearly square, partly outside the image and behind the person.
- Person 54 cm: cut by the right image edge, but the noisy box stops short of it, so `side_cut` is probably not triggered.
- `back_1` miss: only box so far is a sliver at the left edge, confidence 0.75, under the 0.8 single-box report threshold.
- Yaw switches between two orientations about a quarter turn apart rather than being constantly wrong.

## Claims that were wrong or overstated during the session
- "A missing bottom-edge correction hurts person localization": **wrong**. Radial bias is +3 cm; applying 5.5% makes it -21 cm.
- "100 ms latency target": our own assumption from the 10 Hz camera rate, not a requirement of the assignment.
- "Latency grows with recording length": not observed within 15 s.
- "Detections have many FPs/misses, so large margin": input errors are mostly absorbed by the world model (see above).
- "Better initial guess from the previous 3D estimate": the baseline already warm-starts from it.
- Edge offsets between projected truth and detections are not clean detector noise (occlusion not removed, shapes approximate).

## Not measured yet
Position/yaw errors at non-snapshot images; ceiling with corrected detections; whether image edges separate yaw;
causes of person error; any other layout, robot path or real detector; effect of several random seeds.

## Research directions raised
1. Accuracy: view weighting (occlusion, border cut, pixel size, confidence) inside the fit.
2. Yaw: two orientation hypotheses with hysteresis; larger/scaled switch margin (risk: `row_2` was wrong early and corrected).
   A plain Kalman filter on yaw is a poor fit (two-peaked answer; history already in the fit).
3. Image edges/corners near projected boxes as new measurements (test feasibility on real images first).
4. Ceiling experiments: remove false boxes; true-shape box edges; fill missing boxes.
5. Size priors; online estimate of the detector's bottom-edge offset (removing the bias doubles position error).
6. Person: border-cut margin; duplicate-person handling; uncertainty radius.
7. Test data: reversed, looped, sped-up (at most 1.75x, person peaks 0.85 m/s), later start; boxes-only scene generator
   (NumPy depth buffer); rendered images only if image edges prove useful. Ground truth must be rebuilt for variants.
8. Delay (deferred): refit only on informative boxes, fewer extra starts (64% of optimizer runs), cheaper projection,
   recursive per-object update.

## Decisions by the repository owner
- Objectives now: position and yaw accuracy first, duplicate person second; delay recorded in every run, optimized only after the algorithm results settle.
- Three sessions: (1) documentation (Haiku), (2) perturbed sequences (Sonnet), (3) experiment framework and plan (Opus).
- Per session: branch, PR, push, merge (keep history).
- Report two metric sets: official 30 snapshots, and all-frames (static: presence, position, yaw, flips; person: counts, interpolated position clearly marked approximate).
- Variants: original plus reversed, back-and-forth loop, 1.5x speed, two later starts, extra misses+jitter, bottom bias removed.
  Hold out the reversed one and one more from development.
- Run outputs are not committed; final results are. Docs in English Markdown; experiment definitions and results in YAML or JSON.
- Solver may be restructured outside `baseline/`; the first iteration must reproduce the baseline output exactly.
- Ground truth is only for evaluation tools, never the solver.
