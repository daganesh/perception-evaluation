# Acceptance rules for experiment iterations

Rules: `docs/experiment-plan.md` sections 5, 5.1 (pre-registered) and 5.2
(revision R1, 2026-12-05) and 5.3 (rule R2, 2026-12-06), both **made after
seeing results**. Results: `docs/rules-revision-r1.md`,
`docs/flags-and-combinations.md`.

## Code

| File | Role |
|---|---|
| `experiments/compare.py` | iteration vs parent and baseline; prints **both** verdicts |
| `experiments/paired.py` | sign test, bootstrap interval, per-variant and per-object-variant summaries (stdlib, deterministic) |
| `experiments/revised_rules.py` | R1: how each criterion is re-read, guardrail tolerances (`GUARDRAILS`), `real_time()`, `post_hoc()` |
| `experiments/flags.py` | R2: `judge()` gives level 1 (accepted as a flag) and the level 2 promotion checklist; `PRIMARY` metrics |
| `experiments/combine.py`, `combinations.json` | a combination of flags vs baseline and each flag, additivity; `--check` flag compatibility; pre-declared combinations |
| `experiments/records.py` | `pair`, `select_variants`, `fmt` on recorded results |
| `experiments/metrics.py` | metric names and directions; `GUARDRAILS` there is the old zero-tolerance list |
| `experiments/tests/test_paired.py`, `test_flags.py` | tests of the statistics, R1, R2 and combinations |

## Commands

```bash
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python experiments/compare.py it060_obs_predicted_occlusion      # Markdown to stdout
.venv/bin/python experiments/compare.py <name> --out OUT.md --json OUT.json  # --rt on|off overrides the record
.venv/bin/python -m unittest discover -s experiments/tests                 # 75 tests, about a minute
```

No solver runs: `compare.py` reads `experiments/results/<name>.json`.

## The three readings

- `verdict_flag` / `flag` (R2, plan section 5.3, the owner's rule of 2026-12-06):
  **accepted as a flag** = one primary metric significantly better and nothing
  significantly harmed. `promotion_candidate` is a separate, stricter
  checklist. An acceptance never changes `solver/settings.json`; promotion
  to default is the owner's decision. Never write "accepted" without the level.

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
- Combinations: `python experiments/combine.py --check A B`, declare in
  `combinations.json` (at most three open), run the merged settings as an
  iteration, then `combine.py COMBO --flags A B`. Do not assume effects add.
  One strategy per seam: two observation models cannot both be on
  (`docs/flags-and-combinations.md`, section 3).
- The solver's `--rt` flag is being added elsewhere; `real_time()` looks for
  `real_time`, `solver.real_time`, `solver.args` or `settings.params.real_time`.
  Align it with the recorded field when that lands.
