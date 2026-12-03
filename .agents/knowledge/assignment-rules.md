# Assignment rules (hard constraints)

Source: `README.md` ("Runtime and evaluation rules", "Submit"). Breaking any
of these invalidates the submission regardless of score.

## Runtime

- **Causal**: a snapshot at time t may use only inputs with timestamp ≤ t.
  Offline processing does not permit look-ahead.
- One program, one fixed set of settings:
  `python solve.py <input_folder> <submission_file>`.
- Behaviour must not depend on the recording's name or path.
- **Never read `session_a/ground_truth/`** at runtime; never embed object
  positions, identities or answers for this recording in the solver.
- Keep the output format and semantics of `submission_schema/`.
- The code will be run on recordings not in this kit, under the same
  input/output contracts — generalisation matters.

## Repository

- Keep `baseline/`, `session_a/input/`, `submission_schema/` and the
  original scorer files in `tools/` unchanged so the start is reproducible.
- New implementation goes outside `baseline/`; extra evaluation code goes
  alongside the existing tools.
- Commit meaningful increments; never squash the history or replace it with
  one snapshot. The kit was committed first (`Import supplied candidate kit,
  unmodified`).
- No credentials, virtual environments (`.venv/`) or dependency caches.

## Deliverables

- Runnable implementation, dependency versions, exact reproduction commands.
- `submission_a.jsonl` produced by the implementation.
- Benchmark code, configs and evidence for baseline vs improvement.
- A concise report: objective and why it matters, evaluation design,
  before/after results, unsuccessful attempts, tradeoffs, limitations, time
  spent, unfinished work.
- An architecture explanation file, identified in `README.md`.
- The final submission commit identified in `README.md`.

## Judgement calls left to you

- What "meaningful operational or business improvement" means (safety of
  person memory, localization accuracy, false positives, runtime, robustness
  to detector noise, ...). Pick one, justify it, measure it.
- Separate development evidence from evidence used to support conclusions,
  and report unfavourable results.
