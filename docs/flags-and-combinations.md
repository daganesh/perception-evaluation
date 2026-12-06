# Flags and combinations: rule R2, the earlier iterations re-judged, and how flags map onto the solver

Date: 2026-12-06. Evaluation tooling and documents only; no change to `solver/`, `baseline/`, inputs,
schema or the scorer; no solver run; no held-out variant. The rule is in the
[experiment plan](experiment-plan.md), section 5.3. **It was written after the results below were
known: every verdict here is post hoc.** The pre-registered verdicts and the R1 verdicts
([rules revision R1](rules-revision-r1.md)) are still computed and printed beside it.

## 0. Summary

| Iteration | Pre-registered | R1 (post hoc) | R2 level 1: flag (post hoc) | R2 level 2: default |
|---|---|---|---|---|
| `it020` view-quality sigmas | inconclusive | inconclusive | **not accepted**: no significant gain; significant harm (four guardrails, `row_1`, `side_3`) | not a candidate |
| `it022` online bottom shortfall | meets rejection | inconclusive | **not accepted**: no significant gain | not a candidate |
| `it030` person after three boxes | meets rejection | meets rejection | **not accepted**: significant gain (extra person 60 -> 0) but significant harm (real person later on 11 of 11 variants) | not a candidate |
| `it031` suppress near tracked | inconclusive | inconclusive | **not accepted**: no change at all | not a candidate |
| `it060` predicted occlusion | meets rejection (run time) | meets revised acceptance | **accepted as a flag**: all-images position better on 10 of 11 variants | **not a candidate**: gain rests on `row_5`; `side_3` +10.6 wrong-yaw images on the mean; run time not judged |

The phase 1 probes, judged the same way against `it000` on 8 variants: `it011a`, `it011b` and `it012`
show no significant gain, and significant harm, and are not accepted.

**Should anything be pushed to the defaults? No.** One variant qualifies as an opt-in flag (`it060`)
and it fails three of the five promotion checks. `solver/settings.json` stays the baseline's.

**No combination can be evaluated yet**: there is one accepted flag, and no combination has been run.

## 1. Level 1 in numbers

Differences to `it001` over the 11 development variants; "better / worse" counts variants.

| Iteration | official position | all-images position | wrong-yaw share | extra-person images | significant harm |
|---|---|---|---|---|---|
| `it020` | -7.9 mm, 8 / 3, p = 0.23 | +0.5 mm, 3 / 8 | +0.004, 4 / 7 | 0 | official and all-images spurious predictions (worse on 7, better on 0); out-of-view position +2.4 cm (worse on 10); id switches +2 on three seeds; `row_1` +17 cm; `side_3` +20 images |
| `it022` | +9.1 mm, 2 / 9, p = 0.065 | +6.9 mm, 2 / 9, p = 0.065 | +0.002, 4 / 7 | 0 | none reaches significance over the 11 (it does on the six seeds: worse on all six) |
| `it030` | 0 | 0 | 0 | **-5.5 per variant, 7 / 0, p = 0.016** | person missing images +2 on the mean, worse on 11 of 11 |
| `it031` | 0 | 0 | 0 | 0 | none |
| `it060` | -3.9 mm, 9 / 2, p = 0.065 | **-4.9 mm, 10 / 1, p = 0.012** | -0.019, 7 / 3, p = 0.34 | 0 | none |

Notes.

- `it022` shows how little power 11 variants have: worse on 9 of 11 is not "significant harm" here. It is
  not accepted because it shows no gain, not because the rule found it harmless.
- `it030` is the case the owner's rule was written for and it still fails: its gain is significant, and
  so is its cost. The cost is the pre-declared one (a real person reported two images, about 0.2 s,
  later). If that delay is acceptable for an opt-in flag, the way to say so is a guardrail exception
  declared in the definition (`guardrail_exceptions: ["af_person_images_missing"]`); with it, `it030`
  would be accepted as a flag. That is a judgement for the owner and was not made here.
- `it060`: the same evidence as under R1. What still argues against it is unchanged
  ([rules revision R1](rules-revision-r1.md), section 4): yaw gain not shown, both gains rest on
  `row_5`, `side_3` and `row_6` worse in yaw, two official duplicates, run time about 2.3 times the
  baseline's and not judged.

## 2. Level 2: the promotion checklist

| Check | `it060` |
|---|---|
| accepted as a flag | yes |
| no primary metric worse on the mean | yes |
| no object worse on its mean beyond 10 images / 5 cm | **no**: `side_3` +10.6 wrong-yaw images |
| the gain does not rest on one object | **no**: `row_5`, for position and for yaw |
| run time judged in real-time mode | **no**: not a real-time run |

The checklist is deliberately stricter than level 1: a flag only has to help someone who switches it on;
a default has to be safe for everyone, on recordings we have not seen, from one scene's evidence.

## 3. How flags map onto the solver (proposal; nothing in `solver/` is changed here)

The solver already selects one strategy per seam in `settings["algorithms"]` (`solver/worldmodel/seams.py`).
A flag is a named patch of those settings.

**Proposed.**

1. `solver/flags.json`: `{flag name: {"seam": ..., "strategy": ..., "params": {...}, "accepted": "<iteration>", "level": "flag"}}`.
   Only variants accepted at level 1 are listed. `solver/settings.json` is not touched.
2. `solve.py --flag NAME` (repeatable): start from `settings.json`, apply each flag's patch, refuse on
   a conflict. `run_iteration.py` records the flags in the result, next to the real-time flag.
3. Promotion to default = the owner moves a flag's patch into `settings.json` (gate G3) and the flag
   entry is marked `"level": "default"`.

`experiments/combine.py --check A B` already answers "can these be set together" from the iteration
definitions, and `combine.merged()` builds the merged settings (validated by the solver's own settings
check in the tests).

**Strategies that exist today and where they sit.**

| Seam | Strategies (iteration) | Can two be on at once? |
|---|---|---|
| `observation_model` | `view_quality` (`it020`), `online_shortfall` (`it022`), `predicted_occlusion` (`it060`) | **No.** One strategy per seam; all three variants of the box-fit observation model live here. `--check it060 it020` refuses |
| `reporting` | `person_min_boxes` (`it030`) | with any other seam, yes |
| `person_tracks` | `suppress_near_tracked` (`it031`) | with any other seam, yes |
| `static_association`, `start_generation`, `yaw_selection`, `person_measurement` | baseline only (planned: `it010`, `it061` on `yaw_selection` / `start_generation`; `it051`; `it040`) | `it010` and `it061` would collide on their seams |
| flat parameters (`params.*`, e.g. `switch_margin` of `it011a/b`, `yaw_sigma` of `it012`) | not strategies | two flags that set the same parameter to different values conflict |

**What cannot hold two variants at once, and what it would take.**

- Two observation models. To combine, say, predicted occlusion with view-quality sigmas, the seam needs
  a *composite* strategy (a list of observation models applied in order: occlusion flags from one, sigma
  scaling from the next), with a defined order. That is solver work and a new iteration with its own
  criteria; the combined behaviour is a new algorithm, not two flags.
- The same holds for any seam with one slot: two yaw selections, two start generators.
- The mask-overlap fit is not a seam strategy at all (an offline replay); it would need a seam of its
  own, or to replace the static fit, before it can be a flag.
- Real-time mode (`--rt`, another session) is orthogonal: it is a run mode, and every flag and
  combination should be judged with and without it.

## 4. Combinations: procedure and limits

```sh
python experiments/combine.py --check A B                      # compatible? prints the merged settings
# declare the combination in experiments/combinations.json, commit, write an iteration whose settings
# are the merged ones (parent: the baseline), run it with run_iteration.py, then
python experiments/combine.py COMBO --flags A B --out experiments/results/COMBO.combine.md
```

`combine.py` reports, from recorded results only:

1. each flag and the combination under rule R2 against the baseline;
2. the combination against each flag alone (paired, the four primary metrics): does adding the other
   flag help or hurt?
3. additivity per metric: `interaction = d_combination - (d_A + d_B + ...)` per variant, its mean, sign
   test and interval. "Larger / smaller than additive" only when the interaction is consistent over the
   variants; otherwise "no departure from additive shown", which is weak evidence that they add.

**Effects are not assumed to add.** Tried on recorded results (`experiments/results/c04_ceiling_all_three.combine.md`;
three input oracles, 8 variants, a demonstration of the tool and not a flag combination): all-images
position `c01` +0.2 mm, `c02` -70.0 mm, `c03` -28.5 mm, sum -98.3 mm; all three together -73.5 mm.
Interaction +24.8 mm (interval +18.4 .. +31.2, worse than the sum on all 8 variants): **smaller than
additive**. The same for official position and its p95.

**Multiple comparisons.** With k accepted flags there are 2^k - k - 1 combinations, each judged on four
primary metrics, eleven guardrails and twelve objects, on the same 11 variants of one scene. A sign test
at 0.05 will "find" a gain by chance about once in forty tries per metric and direction, and the tries
are not independent. Limits, enforced by convention and checked by `combine.py` and a test:

- a combination is **declared before it is run** in `experiments/combinations.json` (flags, baseline,
  hypothesis, date); an undeclared one is printed as "exploratory" and is not evidence;
- at most **three** declared combinations open at a time; only flags accepted individually; pairs
  before triples, and a triple only if each of its pairs was run;
- a combination is accepted as a flag only if it meets rule R2 against the baseline **and** is not
  significantly worse than any of its flags alone on a primary metric;
- every combination run is reported, including the ones that fail;
- none of this replaces a new scene: a combination that only wins here has won on `session_a`.

## 5. Limits of this page

- All verdicts are post hoc under a rule chosen with the results known, the second such change in two
  days. The first run for which R2 is pre-registered is the next one.
- R2 uses one fixed set of primary metrics. A variant aimed at something else (person position, ghosts)
  needs a primary metric added to `flags.PRIMARY` **before** its run.
- The statistics have little power on 11 dependent variants (see `it022`). "Not significantly harmed" is
  not "shown harmless"; the lists of what still argues against a variant stay in the output.

## 6. Reproduction

```sh
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m unittest discover -s experiments/tests            # 75 tests
.venv/bin/python experiments/compare.py <name> --out experiments/results/<name>.r1.md --json experiments/results/<name>.r1.json
.venv/bin/python experiments/combine.py c04_ceiling_all_three --flags c01_ceiling_no_false_boxes \
    c02_ceiling_true_edges c03_ceiling_fill_missing --baseline it000_baseline_refactor \
    --out experiments/results/c04_ceiling_all_three.combine.md
.venv/bin/python experiments/combine.py --check it060_obs_predicted_occlusion it020_obs_view_quality   # refuses
```
