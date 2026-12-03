# Evaluation and scoring

Code: `tools/evaluate_submission.py` (rules in its module docstring),
wrapped by `tools/score_session.py`. Frame helpers: `tools/wm_frames.py`.

## Command

```bash
python tools/score_session.py session_a submission_a.jsonl results_a
```

Exit 0 on success, 2 on an invalid submission (schema failure or bad JSON)
or a session without `ground_truth/`.

## How matching works

- One snapshot needed per evaluation timestamp (±1 ms); a missing one counts
  every due object as missing.
- Ground truth (world frame) is moved to `base_link` using the interpolated
  robot pose at the required timestamp (`interpolate_pose`, no extrapolation,
  max gap 200 ms).
- An object is **due** from its first non-withheld box in the noisy file.
  `in_view` = the image shows enough of it, whether or not a box exists there.
- Per timestamp, predictions pair one-to-one with due objects of the same
  class, gate 1 m (person out of view: gate grows by 1.5 m/s × time unseen),
  max pairs then min total distance (`match`). IDs are never compared to gt ids.

## Report sections

- **DETECTION** — in-view recall (overall/per class), discovery delay,
  predictions split into matched / duplicate / false positive / excluded,
  precision, and "beyond the detections" (objects only the images show).
- **LOCALIZATION (in view)** — position error mean/median/p95, recall within
  10/25/50 cm (re-associated at that gate), yaw coverage and error (wrapped
  by each object's `yaw_symmetry_rad`).
- **MEMORY (out of view)** — retention, position error, recall at
  tolerance; moving (person) kept/contained/mean radius; id switches;
  status agreement.

## Output files (`RESULTS_DIR`)

- `summary.json` — keys `config`, `snapshots`, `detection`, `localization`,
  `memory`; use it for scripted before/after comparisons.
- `per_timestamp.jsonl` — per timestamp: `robot_pose`, `matches` (gt_id,
  object_id, group, `error_m`, `dx_m`, `dy_m`, `yaw_error_rad`, status),
  `missing`, `unmatched_predictions`, `id_switches`, `beyond_detections`.
  Best place to diagnose which object goes wrong and when.

## Caveats

- Only one development session with ground truth exists; scores on it
  measure fit to data the baseline was tuned on. The hiring team scores
  unseen recordings, so build held-out or synthetic evidence too.
- The scorer is "an evaluation tool, not the whole assignment": you must
  choose and justify an operational objective yourself.
- `session_a/ground_truth/detection_associations.jsonl` maps each detection
  to its gt object or `null` (false box) — useful for analysing detector
  noise, never as a solver input.
