# Real-time mode (`--rt`)

Full description, thresholds, criteria and results: `docs/rt-mode.md`.

## What it is

- `python solver/solve.py <input_folder> <submission_file> --rt`. Off by default; without it and with
  `--no-flag person_three_boxes` the output is byte-identical to `baseline/solve.py`.
- Code: `solver/worldmodel/realtime.py`, class `RtPathSelection`. `WorldModel.__init__` wraps the
  configured `start_generation` strategy with it when `settings["rt"]["enabled"]` is true.
- Per static track and image it hands the fit one of three start lists: `skip` (none; the box is stored,
  the estimate kept), `refine` (the previous estimate only), `full` (the wrapped strategy's starts).
  It only removes optimiser runs the default would have done at that box.
- Signals: track age (`hits`), innovation of the new box against the current estimate (in edge
  sigmas), outcome of the last exploration (settled or not), viewpoint change since then, boxes since
  then. State is kept on the track (`track.rt`).

## Settings

- Thresholds are the `rt` section of `solver/settings.json` (`enabled` is false there). `--rt` sets
  `enabled`. `settings.validate` accepts a settings file without `rt` (mode off), which is why older
  iteration definitions stay valid; when present its keys and types must match.
- In an iteration definition, turn the mode on with `"rt": {"enabled": true, ...}` in `settings`
  (see `experiments/iterations/it070_rt_path_selection.json`). The runner passes no flags.

## Seam contract additions (used by the mode, harmless to others)

- `start_generation.starts(...)` may return `[]`: no optimiser run, the estimate is kept.
- Optional `start_generation.fitted(track, fits, chosen) -> dict or None`, called by
  `StaticTrack.fit` after the selection.

## Measuring

- Work is counted, not timed: `StaticTrack.fit` counts calls of its residual function; the trace has it
  per fit as `nres`, with the path as `rt: {path, reason, settled, innovation}`.
- `python experiments/rt_report.py experiments/runs/<default> experiments/runs/<rt> [--repeat DIR]`
  writes work per step, path counts and wall time (`experiments/results/<rt>_rt_report.md`).
- Paired wall time: `python experiments/repeat_step_time.py experiments/runs/<rt> <parent> --jobs N --tag T`.
- `python experiments/rt_deadline.py experiments/runs/<rt> --ms-per-residual C --fixed-ms F --scale 1 0.5`
  replays with dropped images under a cost-model clock.
- Tests: `python -m unittest discover -s solver/tests -p "test_realtime.py"` (about 90 s).

## Gotchas

- Recorded results in `experiments/results/` came from another machine (arm64 macOS). The default
  solver's output differs slightly on x86 Linux (about 1 mm, a few wrong-yaw images), although it is
  byte-identical to `baseline/solve.py` on the same machine. Compare against a default run regenerated
  on the same machine: `compare.py <it> --parent experiments/runs/<default>/summary.json`.
- The runner refuses to re-run a recorded iteration and a dirty tree. To regenerate a run folder, move
  `experiments/results/<name>.json` aside, run with `--allow-dirty`, then `git checkout` the file.
- State: `--rt` = path selection + batched Jacobian + cheap refine fits + short fan phase +
  parallel fits (`it070`, `it072`-`it074`, `it076`): mean step 58 ms with four free CPUs, 90 ms on
  one (default 409 ms), means within budget; p95 140 / 240 ms, so not hard real-time. Rejected:
  `freeze_size` (`it071`), `explore_innovation_boxes = 2` (`it075`).
- Parallel fits: `worldmodel/parallel.py` (`FitPool`); only with baseline `observation_model`,
  `start_generation`, `yaw_selection` and two or more usable CPUs; output identical to sequential.
  Time it with `repeat_step_time.py --jobs 1` only; prefix `taskset -c 0` for the one-CPU case.
- A start may be `(kind, p0, options)` with `free`, `tol`, `max_nfev`; `StaticTrack.fit` passes them
  to `static._solve`. `rt` keys an older definition lacks take `settings.RT_ADDED_LATER` (neutral).
- Step time is now driven by projection calls and array size (`ncalls` in the trace), not by `nres`.
