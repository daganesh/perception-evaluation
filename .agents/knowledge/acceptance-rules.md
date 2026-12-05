# Acceptance rules for experiment iterations

Rules: `docs/experiment-plan.md` sections 5, 5.1 (pre-registered) and 5.2
(revision R1, 2026-12-05, **made after seeing results**). Results of the
revision: `docs/rules-revision-r1.md`.

## Code

| File | Role |
|---|---|
| `experiments/compare.py` | iteration vs parent and baseline; prints **both** verdicts |
| `experiments/paired.py` | sign test, bootstrap interval, per-variant and per-object-variant summaries (stdlib, deterministic) |
| `experiments/revised_rules.py` | R1: how each criterion is re-read, guardrail tolerances (`GUARDRAILS`), `real_time()`, `post_hoc()` |
| `experiments/records.py` | `pair`, `select_variants`, `fmt` on recorded results |
| `experiments/metrics.py` | metric names and directions; `GUARDRAILS` there is the old zero-tolerance list |
| `experiments/tests/test_paired.py` | tests of the statistics and of R1 |

## Commands

```bash
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python experiments/compare.py it060_obs_predicted_occlusion      # Markdown to stdout
.venv/bin/python experiments/compare.py <name> --out OUT.md --json OUT.json  # --rt on|off overrides the record
.venv/bin/python -m unittest discover -s experiments/tests                 # 59 tests, about 30 s
```

No solver runs: `compare.py` reads `experiments/results/<name>.json`.

## The two verdicts

- `verdict` (key in the JSON, first line of the Markdown): the definition's
  criteria as written, guardrails without tolerance. Never change how it is
  computed; recorded `decision` fields refer to it.
- `verdict_r1` / `r1`: paired reading. A **consistent gain** needs sign test
  p < 0.05 **and** a bootstrap interval excluding zero; a **systematic harm**
  needs either. Per-variant limits are widened to the parent's six-seed range.
  Guardrail breach: one variant beyond max(floor, seed range), or systematic.
  Run-time criteria apply only if `revised_rules.real_time(result)` is true.
- A run finished before `revised_rules.WRITTEN_UTC` is printed as **post
  hoc**. Never present such an R1 verdict as a pre-registered pass.

## Conventions

- Re-judgement outputs go to `experiments/results/<name>.r1.md|json`; the
  original `<name>.compare.md` files are records and are not regenerated.
- Tolerances come from the reference run's seed range (recomputed, not
  stored) and two floors (1 event, 5 all-images object-images). Do not tune
  a tolerance to an iteration's margin; if a rule changes, add a dated
  revision to the plan and say which results motivated it.
- R1 lists "what still argues against" an iteration (single-object
  dependence via leave-one-object-out, objects worse on the mean). These do
  not block; plan section 6 (generated scenes) still applies.
- The solver's `--rt` flag is being added elsewhere; `real_time()` looks for
  `real_time`, `solver.real_time`, `solver.args` or `settings.params.real_time`.
  Align it with the recorded field when that lands.
