# Acceptance rules for experiment iterations

Rules: `docs/experiment-plan.md` 5, 5.1 (pre-registered), 5.2 (R1) and 5.3 (R2),
the last two **made after seeing results**. Results: `docs/rules-revision-r1.md`,
`docs/flags-and-combinations.md`.

## Code

| File | Role |
|---|---|
| `experiments/compare.py` | iteration vs parent and baseline; prints all three readings |
| `experiments/paired.py` | sign test, bootstrap interval, per-variant and per-object-variant summaries (stdlib, deterministic) |
| `experiments/revised_rules.py` | R1: how each criterion is re-read, guardrail tolerances (`GUARDRAILS`), `real_time()`, `post_hoc()` |
| `experiments/flags.py` | R2: `judge()` gives level 1 (accepted as a flag) and the level 2 promotion checklist; `PRIMARY` metrics |
| `experiments/combine.py`, `combinations.json` | a combination of flags vs baseline and each flag, additivity; `--check` flag compatibility; pre-declared combinations |
| `experiments/records.py` | `pair`, `select_variants`, `fmt` on recorded results |
| `experiments/tests/test_paired.py`, `test_flags.py` | tests of the statistics, R1, R2 and combinations |

## Commands

```bash
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python experiments/compare.py it060_obs_predicted_occlusion      # Markdown to stdout
.venv/bin/python experiments/compare.py <name> --out OUT.md --json OUT.json  # --rt on|off overrides the record
.venv/bin/python -m unittest discover -s experiments/tests                 # 75 tests, about a minute
```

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
  Guardrails: one variant beyond max(floor, seed range), or systematic.
  Run time counts only if `revised_rules.real_time(result)`.
- A run finished before `revised_rules.WRITTEN_UTC` is printed as **post
  hoc**. Never present such an R1 verdict as a pre-registered pass.

## Conventions

- Re-judgement outputs: `experiments/results/<name>.r1.md|json`; original `<name>.compare.md` files are records, not regenerated.
- Tolerances: the reference run's seed range and two floors (1 event, 5
  object-images). Never tune one to an iteration; a rule change is a dated plan revision.
- Both rules list what still argues against a variant (single-object
  dependence, objects worse on the mean); plan section 6 still applies.
- Combinations: `python experiments/combine.py --check A B`, declare in
  `combinations.json` (at most three open), run the merged settings as an
  iteration, then `combine.py COMBO --flags A B`. Do not assume effects add.
  One strategy per seam (`docs/flags-and-combinations.md`, sections 3, 5).
- `real_time()` reads `settings["rt"]["enabled"]`. In real-time runs step time is a gain or a harm under R2 (owner, 2026-12-06); outside them it does not count.
- `guardrail_exceptions` in a definition pass level 1 only, block promotion.
- Compare with same-machine runs (`lx*` definitions): recorded `it001`-`it060` came from another machine.
