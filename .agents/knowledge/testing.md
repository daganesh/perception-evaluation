# Testing and evaluation

## Current state

- There is **no unit-test suite and no CI** in the kit. No test framework is
  pinned in `requirements.txt`.
- The only supplied check is end-to-end scoring with `tools/score_session.py`,
  which also validates output against `submission_schema/submission.schema.json`
  (exit code 2 on an invalid submission).
- The assignment explicitly asks for **your own tests or benchmark cases beyond
  the supplied scorer** — adding them is part of the work.

## End-to-end check (the de-facto "all tests")

```bash
python baseline/solve.py session_a/input baseline_a.jsonl
python tools/score_session.py session_a baseline_a.jsonl results_baseline_a
```

Check the exit code is 0 and compare the printed report with the baseline
numbers in `dev-environment.md`.

## Adding unit tests (recommended convention)

Use stdlib `unittest` so no new dependency is needed. Put tests in a new
top-level `tests/` directory (create it, with an empty `tests/__init__.py`).

```bash
python -m unittest discover -s tests -v          # all tests
python -m unittest tests.test_frames -v          # one module
python -m unittest tests.test_frames.TestWorldToRobot.test_identity -v  # one test
```

Import kit modules by path, e.g. `sys.path.insert(0, "tools")` then
`import wm_frames`, or `sys.path.insert(0, "baseline")` then `import solve`
(importing `solve` is cheap; only `run()` is slow).

## Good test targets

- Frame math: `tools/wm_frames.py` (`world_to_robot`, `interpolate_pose`) and
  `Camera.project_point` / `Camera.ray_floor` round-trips in `baseline/solve.py`.
- Causality: a solver's snapshot at time t must not change when detections
  after t are removed from the input.
- Schema: every output line validates against `submission.schema.json`.
- Synthetic scenes: project known prisms through `Camera` to make detections,
  run the solver, and assert positions — the original author did this for
  other layouts, a turn and two people (see `baseline/README.md`).

Keep development evidence (session_a tuning) separate from evidence used to
support conclusions (held-out synthetic or perturbed cases).
