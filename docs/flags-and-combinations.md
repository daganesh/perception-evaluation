# Flags and combinations: rule R2, the earlier iterations re-judged, and how flags map onto the solver

Date: 2026-12-06. Evaluation tooling and documents only; no change to `solver/`, `baseline/`, inputs,
schema or the scorer; no held-out variant. Sections 0 to 2 re-read recorded results; section 5 reports
seven new runs of the unchanged solver (new iteration definitions only), made the same day. The rule is in the
[experiment plan](experiment-plan.md), section 5.3. **It was written after the results below were
known: every verdict here is post hoc.** The pre-registered verdicts and the R1 verdicts
([rules revision R1](rules-revision-r1.md)) are still computed and printed beside it.

## 0. Summary

| Iteration | Pre-registered | R1 (post hoc) | R2 level 1: flag (post hoc) | R2 level 2: default |
|---|---|---|---|---|
| `it020` view-quality sigmas | inconclusive | inconclusive | **not accepted**: no significant gain; significant harm (four guardrails, `row_1`, `side_3`) | not a candidate |
| `it022` online bottom shortfall | meets rejection | inconclusive | **not accepted**: no significant gain | not a candidate |
| `it030` person after three boxes | meets rejection | meets rejection | **accepted as a flag, by the owner's exception** for `af_person_images_missing` (decided 2026-12-06, after the run, with the cost known): extra person 60 -> 0; a real person is reported two images later on 11 of 11 variants. Without the exception: not accepted | not a candidate: run time not judged; the exception was given for an opt-in flag, not for the default |
| `it031` suppress near tracked | inconclusive | inconclusive | **not accepted**: no change at all | not a candidate |
| `it060` predicted occlusion | meets rejection (run time) | meets revised acceptance | **accepted as a flag**: all-images position better on 10 of 11 variants | **not a candidate**: gain rests on `row_5`; `side_3` +10.6 wrong-yaw images on the mean; run time not judged |
| `it080` GrabCut-refined boxes (run 2026-12-06, after R2) | own criteria met; recorded **rejected** (guardrails) | - | **not accepted**: significant harm (all-frames missed and false static instances, memory position, `row_1`) | **not a candidate**; nevertheless **on by default by the owner's decision of 2026-12-08** (after the run), and off by default with `--rt` (6 fps instead of 25). [box refinement by default](box-refine-default.md) |

The phase 1 probes, judged the same way against `it000` on 8 variants: `it011a`, `it011b` and `it012`
show no significant gain, and significant harm, and are not accepted.

**Should anything be pushed to the defaults? No.** Two variants qualify as opt-in flags (`it060`, and
`it030` by the owner's exception); neither passes the promotion checklist, and neither does any
combination. `solver/settings.json` stays the baseline's.

**Combinations (section 5).** Three were declared and then run. `it030` + `it060`: accepted, the two
effects add exactly. Real-time + `it030`: accepted, exactly additive, at real-time speed. Real-time +
`it060`: **not accepted**; the position gain mostly survives but the step time does not stay real-time.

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
- `it030`: its gain is significant, and so is its cost. The cost is the pre-declared one (a real person
  reported two images, about 0.2 s, later). Under the rule alone it is not accepted. The owner decided
  on 2026-12-06 that the delay is acceptable for an opt-in flag ("may be useful in some scenarios, e.g.
  a slow moving robot, especially with `--rt`"); the definition now carries
  `guardrail_exceptions: ["af_person_images_missing"]` and `it030` reads **accepted as a flag**. This
  is a decision taken after the run with its result known, not a pre-registered pass, and the harm is
  still printed.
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
- Real-time mode (`--rt`, `settings["rt"]`) is a run mode, not a seam strategy, and can be set with any
  flag. It is not neutral for every flag, though: its batched Jacobian and parallel fits apply only
  with the baseline `observation_model`, `start_generation` and `yaw_selection` (section 5).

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

## 5. Combinations run on 2026-12-06

Declared in `experiments/combinations.json` and committed (`5b62bce`) **before** any of them was run.
What is and is not pre-registered here: rule R2 and the three hypotheses were written before these
runs; the `it030` exception was not (it was decided after `it030`'s own run), and real-time mode is not
an accepted flag under R2 as it stood when they were declared (it is under the amendment in 5.3 item 4).

### 5.1 Same-machine references

The recorded `it001` to `it060` results came from another machine (arm64 macOS); here (x86 Linux) the
default solver's output differs by up to 1 mm and 0.005 in wrong-yaw share per variant. Every
comparison below is therefore against runs made here, with unchanged settings:

| Run | Settings | Against `lx001` here | On the other machine (recorded) |
|---|---|---|---|
| `lx001_baseline_x86` | `it001` | reference | - |
| `lx030_person_three_boxes` | `it030` | extra-person images -5.5 per variant (7 better, 0 worse, p = 0.016); person missing +2 on 11 of 11; everything static identical | the same |
| `lx060_predicted_occlusion` | `it060` | all-images position -5.5 mm (10 / 1, p = 0.012); official -4.6 mm (9 / 2, p = 0.065); wrong-yaw share -0.007 (6 / 4); `side_3` **+18.7** wrong-yaw images | -4.9 mm (10 / 1); -3.9 mm; -0.019 (7 / 3); `side_3` +10.6 |
| `lx076_rt_released` | released `--rt` (`it076`) | position and yaw not significantly different (-1.8 mm, 7 / 4); step p50 -443 ms, p95 -715 ms, better on 11 of 11 | - |

`lx001` and `lx060` equal the other session's re-runs on this machine type
(`it062_rerun_it001_baseline_dev11`, `it062_rerun_it060_obs_predicted_occlusion`, PR #15) on all four
primary metrics on all 11 variants: two independent re-runs agree. `it060`'s yaw result is the
machine-dependent part: its position gain carries over, its yaw gain shrinks and `side_3` gets worse.

### 5.2 Results

| Combination | Hypothesis (declared) | R2 against `lx001` | Against each flag alone | Additivity | Reading |
|---|---|---|---|---|---|
| `cmb01` = `it030` + `it060` | different seams, different objects: effects add | **accepted**: all-images position -5.5 mm (10 / 1, p = 0.012) and extra-person images -5.5 (7 / 0, p = 0.016); no significant harm with the `it030` exception | better than `it030` alone on position, better than `it060` alone on extra-person images, worse than neither | interaction **exactly 0** on every variant and metric | hypothesis held. Carries both costs: person two images later, `side_3` +18.7, step time of `it060` (about 3 times the default) |
| `cmb02` = real-time + `it030` | `--rt` touches static fits, `it030` person reporting: effects add | **accepted**: extra-person images -5.5 (7 / 0, p = 0.016); step p95 336 ms against 1040 ms | equal to real-time alone on statics and time; equal to `it030` alone on persons | interaction **exactly 0** | hypothesis held. `it030` costs nothing in real-time mode |
| `cmb03` = real-time + `it060` | `--rt` keeps the position gain at a fraction of the step time; interaction unknown | **not accepted**: no significant gain (all-images position -5.7 mm, 9 / 2, p = 0.065, interval -10.1 .. -1.4 mm); significant harm: step p95 +474 ms against the default on 11 of 11 | not significantly different from either flag on any primary metric | no departure from additive shown (interaction +1.6 mm, interval -0.5 .. +4.1) | **hypothesis not supported.** Position gain about kept; step p95 1515 ms: 0.46 of `it060`'s, 4.7 times real-time's |

**Step times.** All runs of this page were made four at a time on four CPUs (`--jobs 4`), so the
absolute step times are inflated (default p95 1040 ms here; `docs/rt-mode.md` measures with one job)
and real-time mode's four fit workers compete with the other runs. Mean over the 11 variants of step
p95: default 1040 ms, `it030` 1009, real-time 325, real-time + `it030` 336, `it060` 3279,
`it030` + `it060` 3188, real-time + `it060` 1515.

A one-job repeat of real-time + `it060` next to the default (`repeat_step_time.py`,
`experiments/results/cmb03_rt_it060_timing_jobs1.json`; output identical to the recorded run on all 11
variants) gives the same reading: step p50 318 ms against 626 ms (better on 11 of 11), step p95
1611 ms against 1230 ms (**worse on 11 of 11**). The typical step is faster than the default's, the
slow steps are slower; the step-time harm does not depend on the load. (The first two variants of the
repeat ran while the test suite was running on another CPU.)

Promotion checklist: `cmb01` fails the three checks `it060` fails; `cmb02` fails "the gain does not
rest on one object", which here looks at the small, non-significant static differences that real-time
mode makes (`side_1`), not at the person gain; both also fail "no guardrail breach passed by an
exception" (the `it030` exception is for the opt-in flag only); `cmb03` is not accepted.
**Nothing is a candidate for the default.**

Full tables: `experiments/results/cmb0*.combine.md`; each run under all three rules:
`experiments/results/{lx,cmb}*.compare.md`.

### 5.3 What the runs say about combining

1. **`it030` is independent of every static-object change.** In both pairs the interaction is zero on
   every variant, not just on the mean: the reporting seam changes person output only, and nothing
   else reads it. Any `X + it030` where `X` does not touch person tracking can be read off without a
   run: `X`'s static result plus `it030`'s person result. Running more such pairs would spend
   comparisons and learn nothing. It needs a run only together with a person-tracking change
   (`it031`, `it040`).
2. **Real-time mode does not combine for free with a non-baseline observation model.** Path selection
   still applies (most fits skipped or refined), but the batched Jacobian and the parallel fits are
   only used with the baseline `observation_model` (`docs/rt-mode.md`), so each remaining fit costs
   what `it060`'s costs. The same will hold for any flag on `start_generation` or `yaw_selection`
   (`it010`, `it061`).
3. **A combination cannot be better than its seams allow.** The accepted flags sit on two seams
   (`observation_model`, `reporting`) plus the run mode. The three observation models and their
   person-occluder variants (`it062`, `it062a`, `it063`) are alternatives, not combinable.
4. **Speed is a gain (owner's amendment, 2026-12-06, made after these runs were read).** As first
   written, R2 counted step time only as a harm, and every real-time stage read "no significant gain".
   With the amendment (plan section 5.3), read after the fact: real-time mode is **accepted as a flag**
   (step p50 and p95 better on 11 of 11, position and yaw not significantly changed); `cmb02` is
   accepted on three criteria (person, step p50, step p95); `cmb03` is still **not accepted**: its
   step p50 is a gain, its step p95 a harm.

### 5.4 The other variants now on main, read under R2 (post hoc; against `lx001`, same machine type)

| Variant (PR #15) | Seam | R2 level 1 | Note |
|---|---|---|---|
| `it062` person occluder capped at 1 m | `observation_model` | accepted as a flag: official position -4.9 mm and all-images position -5.8 mm, both 10 / 1, p = 0.012 | equal to `it060` on 8 of 11 variants; an alternative to it, not an addition; `side_3` +18.5 |
| `it062a` no person occluder (ablation) | `observation_model` | **not accepted: no significant gain**; no harm; no object beyond the limits | wrong-yaw share -0.033 (6 / 3, p = 0.51, interval -0.058 .. -0.010); position -3.2 mm (8 / 3). The only occlusion variant without the `side_3` / `row_6` cost; short on consistency, not harmed |
| `it063` arms-out silhouette | `observation_model` | not accepted: significant harm (`row_6` +11.6 wrong-yaw images) | line closed by the owner |

Their own pre-registered verdicts (all inconclusive) are in their results pages and are not replaced.

### 5.5 Proposed next combinations

No combination is declared now (0 of 3 open). With the flags that exist, the remaining eligible
combination is the triple real-time + `it030` + `it060`; by 5.3 item 1 its result is `cmb03` plus
`it030`'s person change, and it inherits `cmb03`'s step-time harm, so it is **not proposed**. What would
be informative needs solver work first, each as a new iteration with its own pre-registered criteria:

| Proposal | What it combines | Needs | Hypothesis to declare |
|---|---|---|---|
| P1. Predicted occlusion inside the real-time fit path | real-time + `it060` properly | the occlusion residual in the batched Jacobian and the fit pool (or occlusion only on `full` fits, baseline model on `refine`) | all-images position gain of `it060` kept (significant against `lx001`) at a step time close to `lx076`'s (limit to be set before the run) |
| P2. Yaw selection on top of predicted occlusion | `it060` + `it010` / `it061` (different seams) | `it010` or `it061` implemented | `it060`'s gains rest on `row_5`, a yaw-choice failure; a yaw-selection flag should add where `it060` does not reach. Interaction unknown: declare "no smaller than additive" |
| P3. `it062a` with more evidence | none: a single variant | more development variants (an inputs decision for the owner) | its yaw gain is not consistent over 11 variants; if it became a flag it would replace `it060` in every combination above without the `side_3` cost |
| P4. Person-track change + `it030` | `it031` or `it040` + `it030` | a person-track variant that changes something (`it031` changes nothing on these recordings) | the only kind of pair in which `it030` could interact |

Each of P1, P2, P4 would then be declared in `experiments/combinations.json` before its run, together
with its `+ it030` reading taken from the single runs rather than run again.

## 6. Limits of this page

- All verdicts are post hoc under a rule chosen with the results known, the second such change in two
  days. The runs of section 5 are the first made with R2 already written.
- R2 uses one fixed set of primary metrics. A variant aimed at something else (person position, ghosts)
  needs a primary metric added to `flags.PRIMARY` **before** its run.
- The statistics have little power on 11 dependent variants (see `it022`). "Not significantly harmed" is
  not "shown harmless"; the lists of what still argues against a variant stay in the output.

## 7. Reproduction

```sh
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m unittest discover -s experiments/tests            # 77 tests
.venv/bin/python experiments/compare.py <name> --out experiments/results/<name>.r1.md --json experiments/results/<name>.r1.json
.venv/bin/python experiments/combine.py c04_ceiling_all_three --flags c01_ceiling_no_false_boxes \
    c02_ceiling_true_edges c03_ceiling_fill_missing --baseline it000_baseline_refactor \
    --out experiments/results/c04_ceiling_all_three.combine.md
.venv/bin/python experiments/combine.py --check it060_obs_predicted_occlusion it020_obs_view_quality   # refuses
# section 5: each definition was run with run_iteration.py <name> --jobs 4, then
.venv/bin/python experiments/combine.py cmb01_it030_it060 --flags lx030_person_three_boxes lx060_predicted_occlusion \
    --baseline lx001_baseline_x86 --out experiments/results/cmb01_it030_it060.combine.md
.venv/bin/python experiments/combine.py cmb02_rt_it030 --flags lx076_rt_released lx030_person_three_boxes \
    --baseline lx001_baseline_x86 --out experiments/results/cmb02_rt_it030.combine.md
.venv/bin/python experiments/combine.py cmb03_rt_it060 --flags lx076_rt_released lx060_predicted_occlusion \
    --baseline lx001_baseline_x86 --out experiments/results/cmb03_rt_it060.combine.md
```
