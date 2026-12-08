# Dev environment

## Prerequisites

- Python 3.10+ (verified with 3.13). No ROS, simulator, GPU or API key.
- Work from the repo root; all commands below assume it.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`.venv/` is gitignored. No environment variables are required.

## Run the baseline and score it

```bash
python baseline/solve.py session_a/input baseline_a.jsonl
python tools/score_session.py session_a baseline_a.jsonl results_baseline_a
```

- The solver takes ~110 s in a cloud container (author says ~40 s on a
  laptop); it is CPU-bound in `StaticTrack.fit`.
- The scorer takes a few seconds and prints a report; the optional third
  argument writes `summary.json` and `per_timestamp.jsonl` there.
- Score a new solver the same way: `python solver/solve.py session_a/input
  submission_a.jsonl`, then `python tools/score_session.py session_a
  submission_a.jsonl results_a`.

## Baseline reference numbers (this kit, noisy detections)

Recall in view 0.996 (255/256), precision 0.997 (1 FP), position error
mean 0.113 m / median 0.073 m / p95 0.330 m, yaw coverage 0.784 with mean
error 0.239 rad, memory 93/93 retained, person kept 7/7, 0 id switches.
Re-run before quoting; these are from a single run of the commands above.

## Gotchas

- Output files (`baseline_a.jsonl`, `results_*/`) are **not** gitignored.
  Commit them deliberately as evidence or delete them; don't commit by accident.
- `score_session.py` looks for the schema in `submission_schema/` beside the session dir,
  so session dirs must sit beside `submission_schema/`.
- `tools/evaluate_submission.py` has its own CLI (`--exercise`) expecting a
  private layout (`evaluation_private/`) not shipped here; use
  `score_session.py` instead.
- The solver must not read `session_a/ground_truth/` or depend on the
  recording's path/name; the hiring team runs it on unseen recordings.
- Timestamps are simulator ticks (e.g. `500000026`); copy them, never round.
- Results are machine-dependent: Linux x86 and macOS arm64 give slightly
  different baseline numbers and clearly different `predicted_occlusion`
  numbers (`docs/it062-results.md` s2). Compare runs made on one machine.
- `experiments/run_iteration.py` refuses a recorded iteration and a dirty tree.
  To re-run one, use a `git worktree` with `experiments/results/<name>.json`
  removed in a local commit; never push that commit.
