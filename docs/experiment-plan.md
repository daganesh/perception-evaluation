# Experiment plan

Status: run so far: `it000`, phase 1 (`c01`-`c04`, `it011a/b`, `it012`; [phase 1 results](phase1-results.md))
and phase 2 steps 1-3 (`it001`, `c05`, `it030`, `it031`, `it020`, `it022`; [phase 2 results](phase2-results.md):
**no solution iteration accepted**, the latest accepted iteration is `it001`). Later, `it060` (predicted
occlusion): **rejected** on run time, acceptance not met either ([it060 results](it060-results.md)); `it062`
(its person occluder capped at 1 m) and `it062a` (no person occluder): **inconclusive** ([it062 results](it062-results.md)); `it063` (arms-out person
silhouette): **inconclusive** ([it063 results](it063-results.md)). The person-occluder line is closed for now;
future plan: [research directions](research-directions.md), section 8. Not
run: `it010`, `it040`, `it050`, `it051`, `it061`; `it021` is dropped. Sections 1-5 and 7-8 are as written before the runs, except section 5.1
(11 variants). Each planned iteration has a draft definition in `experiments/iterations/` with
`"status": "planned"`; the runner refuses it until the owner sets `"ready"`. Framework and interfaces: [architecture](architecture.md). Evidence behind the choices:
[findings](findings.md), [variants](variants.md), [research directions](research-directions.md).

## 1. Objectives and how they are measured

Order (owner's decision): **position and yaw accuracy first, then the duplicate person**. Delay is
recorded in every run and not optimised until the accuracy results settle.

| Objective | Primary metrics (names in `experiments/metrics.py`) | Why these |
|---|---|---|
| Position | `off_pos_mean`, `off_pos_p95`, `off_within_25cm` (official, in view); `af_pos_mean`, `af_pos_p95` (every image, static) | Where a robot plans around goods. The all-images figures use 5x more instants and include the frames between snapshots. |
| Yaw | `af_yaw45_share` (share of yaw matches over 45 degrees wrong), `af_wrong_yaw_images`, `af_wrong_yaw_longest`, `af_yaw_flips`; `off_yaw_mean`, `off_yaw_p95` | Yaw errors are bimodal (right, or a quarter turn off for seconds), so a mean hides them; the share and episode length count what matters for picking or docking. |
| Duplicate person | `af_person_images_extra`, `af_person_extra_episodes`; `off_fp` | A phantom person makes a robot stop or detour. |
| Guardrails | detection: `off_in_view_found`, `off_fp`, `off_dup`, `af_static_missed/fp/dup`, `af_person_images_missing`; memory: `off_mem_found`, `off_person_ooview_found`, `off_person_contained`, `off_mem_pos_mean` (> 1 cm); ids: `off_id_switches`, `af_id_switches` | What the current baseline already does nearly perfectly must not be traded away. Any worsening is reported by `compare.py`. |
| Delay (recorded) | `time_official_s`, `time_step_p50/p95/max_ms`, `off_discovery_delay_mean_s` | On a shared machine; compared with the load average shown. |

Phase 1 results are on 8 non-held-out variants of `benchmark/variants.json`: `identity`, `loop`,
`speed_1p5`, `later_start_a`, `noise_s0`, `noise_s1`, `noise_s2`, `no_bottom_bias`. Phase 2 uses 11: these and
`noise_s3`, `noise_s4`, `noise_s5` (section 5.1). The seed spread of section 2 is that of seeds 0-2; over
seeds 0-5 it is 2 to 10 times wider ([phase 2 results](phase2-results.md), section 1).

## 2. Noise, small numbers, and how criteria account for them

- **The solver is deterministic.** Differences on the clean variants are real for this scene, but they
  are one scene.
- **Seed noise.** The only random inputs are the three noise seeds. The baseline's spread (max - min)
  over `noise_s0..s2`: official position mean 0.015 m, all-images position mean 0.013 m, official yaw
  mean 0.10 rad, `af_yaw45_share` 0.06, flips 9. A change smaller than that on one noise variant is not
  evidence. Criteria therefore use the **mean over all 8 variants** for effect size and require **no
  worsening on each of the three seeds** (sign consistency) rather than a gain on each.
- **Few failing objects.** Wrong yaw is concentrated: on `identity`, `row_5` has 99 of the 158
  wrong-yaw images; `row_2`, `row_6`, `side_3` most of the rest. Position errors over 25 cm come from
  five objects. A change can look large by fixing one object. Yaw criteria require **at least two
  objects** to improve by 10 or more images (`objects_improved`), and every criterion set includes
  **no object worse** by more than 10 wrong-yaw images or 5 cm (`object_regressions`).
- **Event counts** (false positives, duplicates, extra-person images) are small integers: a change of
  one is reported but never on its own a reason to accept.
- **Multiple comparisons.** About 15 iterations are planned. Parameters of new strategies are fixed in
  the draft before running and not tuned on the result; at most one pre-declared follow-up value per
  iteration. The held-out variants are run once, at the end (section 7).
- **Same inputs, same code** are checked: every run records commit, dirty state, settings hash and
  input hashes; the identity variant is checked against `session_a`.

## 3. Phase 1: ceiling experiments (first)

Question: how much of the error is caused by each input error, and so how much any solver change against
it can gain at most. Implemented only as **transforms in the evaluation tooling** that write modified
input files (`benchmark/ceiling.py`, `benchmark/ceilings.json`); the solver runs unchanged with it000
settings and never sees ground truth. Prepared and tested, **not run**.

| Iteration | Oracle | Hypothesis | "Material" thresholds (vs baseline, mean over variants) |
|---|---|---|---|
| `c01_ceiling_no_false_boxes` | remove every box labelled false | False boxes cause the duplicate person and the ghosts, not the accuracy errors | extra-person images <= 5 in total (53 now); yaw share -0.03; position -1 cm |
| `c02_ceiling_true_edges` | static boxes = true prism projected (+5.5% bottom shortfall, occlusion ignored) | Edge noise and hidden parts cause most position error and the quarter-turn yaw errors | position -3 cm; yaw share -0.05; yaw share still >= 0.05 on some variant |
| `c03_ceiling_fill_missing` | add missing static boxes in gaps <= 5 images and at in-view snapshots | Missing boxes matter only on the noise variants | noise variants: position -1 cm; yaw share -0.03 |
| `c04_ceiling_all_three` | all three | What remains is the model's own error | position still >= 6 cm; yaw share still >= 0.03 |

Limits: the oracles are idealised (no true person silhouette, occlusion ignored, fill only for static
objects); `true_edges` also gives hidden parts their full silhouette, so it bounds occlusion handling
too and cannot separate the two.

Phase 2 added `c05_fill_missing_noisy` (the boxes of `c03` with detector-like edges): it keeps about 5% of
c03's gain, so that gain was edge quality, not the number of views ([phase 2 results](phase2-results.md),
section 2).

## 4. Ordered experiments

Each row is a draft in `experiments/iterations/<name>.json` with its full settings, criteria and
gates. The parent of every draft is `it000`; before approval a draft is rebased on the latest accepted
iteration (`new_iteration.py` copies the parent's settings), and its criteria stay as written.

| # | Name | Hypothesis (short) | Change | Interface | Depends on / gate |
|---|---|---|---|---|---|
| 0 | `it000_baseline_refactor` | Restructuring changes nothing | seams, settings, trace, causal pose lookup | all (baseline) | **done** |
| 1-4 | `c01`-`c04` | Section 3 | input transforms | none | it000 |
| 5 | `it011a_probe_switch_margin_0p0`, `it011b_probe_switch_margin_3p0` | Wrong yaw is a selection problem: the margin keeps tracks in the wrong minimum | `switch_margin` 0 and 3 | yaw_selection (parameter) | it000; cheap, parameter only |
| 6 | `it012_probe_no_axis_prior` | The axis pull and snapped start encode this layout | `yaw_sigma` 1000, `snap_start` false | fit prior, start_generation (parameters) | it000; cheap |
| - | **Gate G1** | | | | after 1-6, see section 5 |
| 7 | `it010_yaw_two_hypotheses` | Whole-history cost hides newer, informative views; keep both quarter-turn hypotheses and switch on recent evidence with hysteresis | quarter-turn start every box; switch on the newest 20 boxes' cost difference > 2, hold 5 boxes | start_generation, yaw_selection | c02, it011a/b |
| 8 | `it020_obs_view_quality` | Border slivers and tiny boxes weigh too much | sigma x3 within 3 px of the border, x2 under 25 px high | observation_model | c02 CA1; run: **inconclusive** |
| 9 | `it022_obs_online_bottom_shortfall` | The fixed 5.5% shortfall is the largest model assumption | running estimate from clean boxes, shrunk to 0.055 | observation_model | c04 CA1 raises priority; run: **rejected** |
| 10 | `it021_obs_confidence_weight` | Low-confidence boxes are poorer | sigma / confidence | observation_model | c01 CA3 failed: **dropped**, never run |
| 11 | `it030_report_person_three_boxes` | The phantom person is two false boxes (traced) | new person reported after 3 boxes in 0.5 s | reporting | c01 CA1; run: **rejected** |
| 12 | `it031_person_suppress_near_tracked` | The false person boxes lie near the tracked person | unmatched person box within 1.5 m of a matched person is a second box | person_tracks | only if it030 delays the real person (DA2); run: **inconclusive**, no effect |
| 13 | `it050_report_no_instant_cut_box` | A confident first box cut by the border is a sliver: ghost or > 1 m off | no instant report for a border box | reporting | after 11 |
| 14 | `it051_assoc_border_containment` | Slivers fail association with their own object | containment score for border boxes | static_association | only if it050 fails |
| 15 | `it040_person_cut_margin` | Noisy person boxes stop short of the border; the cut is missed | relative cut margin | person_measurement | after 11 |
| - | Delay | deferred: fewer starts, refit only on informative boxes, cheaper projection | | | after accuracy settles |

The order puts the cheap diagnostics (ceilings, probes) first, because they decide which of the costly
strategy implementations is worth building. Position and yaw iterations come before the duplicate
person; within them G1 decides.

A **fit-cost diagnostic** (evaluation tooling, not an iteration) belongs to phase 1 as well: from the
it000 trace (detections and associations per step) rebuild each track's boxes, and evaluate the fit
cost at the true pose and at the quarter-turned pose over time for `row_5`, `row_2`, `side_3`, `row_6`.
It shows directly whether the wrong orientation has the lower cost (then selection cannot fix it) or a
higher cost that the selection does not reach (then it010 can).

## 5. Acceptance, rejection and guardrails (fixed in advance)

Criteria are in each definition and evaluated by `python experiments/compare.py <name>`; the verdict is
advisory and the owner decides. "Mean" is over the 8 dev variants, deltas vs parent.

**Yaw iterations** (it010, it011a/b): accept if YA1 yaw share falls by >= 0.03 (mean); YA2 wrong-yaw
images not up on >= 7 of 8 variants; YA3 not worse on any noise seed; YA4 at least 2 objects improve by
>= 10 images; YA5 no object worse by > 10 images or 5 cm; YA6 position mean not worse by > 5 mm. Reject
if yaw share worse by > 0.01 (mean), a wrong-yaw episode >= 30 images longer anywhere, or position mean
worse by > 1 cm.

**Position iterations** (it020, it021, it022): accept if PA1 position mean falls by >= 1 cm (mean); PA2
all-images position mean falls on >= 6 of 8; PA3 not worse on any seed; PA4 p95 not worse by > 5 mm;
PA5 no object worse; PA6 yaw share not worse by > 0.01. Reject if any variant's position mean is worse
by > 1.5 cm (the seed spread) or the yaw share by > 0.02. it022 replaces PA1/PA2 by: the 7 other
variants within 5 mm, and `no_bottom_bias` position mean <= 0.15 m (0.223 now).

**Duplicate person** (it030, it031): accept if extra-person images <= 5 in total (53 now), a real
person reported at most 2 images later than by the baseline, static position within 2 mm. Reject if a
real person is missing in >= 3 more images, or the out-of-view person is kept less often.

**Ghosts and slivers** (it050, it051): static false positives -7 or more in total (14 now), duplicates
not up, missed instances +2 at most per variant; reject on any new official in-view miss.

**Person position** (it040): person in-view mean -2 cm (mean), approximate all-images error not worse
by > 1 cm anywhere, the out-of-view person always inside the stated radius; reject if > 2 cm worse
anywhere. Weak evidence by construction (one person, 23 in-view samples).

**Guardrails for every iteration** (`metrics.GUARDRAILS`, checked vs parent and vs baseline): any
increase of missed, false-positive or duplicate objects, missing person images, id switches; any
decrease of out-of-view objects or person kept or contained; out-of-view position worse by > 1 cm. A
guardrail regression blocks acceptance unless the definition lists it in `guardrail_exceptions` before
the run (none do).

### 5.1 Applying the criteria to 11 development variants (phase 2)

Fixed and committed **before any phase 2 run**. Phase 2 adds `noise_s3`, `noise_s4` and `noise_s5`
(the recipe of `noise_s0..s2`), so there are 11 development variants and 6 noise seeds. `it001_baseline_dev11`
is the baseline and first parent. Criteria keep their wording and thresholds, read as follows.

| Kind of criterion | Over 8 variants | Over 11 variants |
|---|---|---|
| "mean over the dev variants" (YA1, YA6, YR1, YR3, PA1, PA4, PA6, PR2, DA3) | mean of 8 | mean of all 11 (same threshold) |
| "each noise seed" / "any noise seed" (YA3, PA3) | 3 seeds | all 6 |
| "on >= 7 of 8" (YA2) | 7 | 10 (7 x 11/8 = 9.6, rounded up) |
| "on >= 6 of 8" (PA2) | 6 | 9 (6 x 11/8 = 8.25, rounded up) |
| `it022` PA1, "the 7 others" | 7 | the 10 variants other than `no_bottom_bias` |
| extra-person images in total (DA1) | <= 5 | <= 7 (5 x 11/8 = 6.9, rounded up) |
| static false positives in total (it050, it051) | -7 or more | -10 or more (7 x 11/8 = 9.6, rounded up) |
| per variant or per object (DA2, DR1, DR2, PA5, PR1, PA7, YA4, YA5, YR2, person and ghost per-variant limits) | each variant | each of the 11, same threshold |
| guardrails | vs parent and baseline | the same, vs the 11-variant parent and `it001` |

Known tension, noted before running and **not** resolved by changing anything: `it030` predicts that a real
person is reported about one image later (DA2 allows 2), while the guardrail on `af_person_images_missing`
has no tolerance and `it030` lists no exception. So it can meet its criteria and still be blocked.

Acceptance under gate G2 in phase 2: an iteration is `accepted` only if `compare.py` says "meets acceptance
criteria, no guardrail regression"; "meets rejection criteria" is `rejected`; anything else is
`inconclusive` and leaves the parent unchanged. `it021` is dropped (status `dropped`; the runner refuses it).
`solver/settings.json` is not changed by an acceptance (gate G3, the owner's call).

### Decision gates

- **G0** (passed): it000 byte-identical on every non-held-out input, official instants and every image.
- **G1** after the ceilings, probes and the fit-cost diagnostic:
  - c02 removes most wrong yaw (CA2) and the probes do not move it: work on observations first (it020,
    it022), then it010.
  - Wrong yaw survives true edges (c02 CA3) or the probes move it: it010 first.
  - c01 CA1: the duplicate person is false boxes; go to it030. c01 CA2/CA3 fail: false boxes are not an
    accuracy lever; it021 last or dropped.
  - c03 changes little: no memory or coasting work.
  - c04 CA1: the model limits position; it022 and the size priors move up.
- **G2** after each iteration: accepted -> it becomes the parent of the next draft (rebased);
  rejected or inconclusive -> recorded, parent unchanged, at most one pre-declared follow-up.
- **G3** before the final submission: promote the chosen iteration's settings to
  `solver/settings.json`, then run it and the baseline once on the held-out variants
  (`python benchmark/run.py --solver solver/solve.py --name final --include-held-out`), and on generated
  scenes if they exist (section 6). No change after that run.

## 6. When generated scenes are needed

The variants re-use one scene: same objects, same person, same images. They test order, timing,
history and noise, not a new place. A boxes-only scene generator (floor plan, prisms, a depth buffer for
occlusion, the detector model fitted on `session_a`: edge noise, misses, false boxes, the bottom
shortfall), validated against `session_a`'s statistics, is needed:

- before accepting any change whose gain comes from one or two objects (the yaw work is dominated by
  `row_5` and `row_2`);
- for every change that touches scene assumptions: the axis prior (it012), size priors, the online
  shortfall (it022);
- for the duplicate-person rules (it030, it031): the scene has one person, so the cost for two real
  people (merged, suppressed or reported late) cannot be measured here;
- for the person measurement (it040): one person, 23 in-view samples per variant;
- before any claim about the unseen recordings the assessment will use.

Rendered images are needed only if image edges are tried as yaw evidence (research direction 2), after
a feasibility check on the real images.

## 7. Held-out variants and their limits

`reversed` and `later_start_b` are never run during development (the runner and the benchmark skip them;
a test checks this). They are weak: the return leg of `loop` is the frame order of `reversed` with a warm
world model, and `later_start_b` is a suffix of recordings in use (see [variants](variants.md),
section 6). Conclusions from them are a consistency check of one final configuration on the same scene,
not evidence of generalisation; failures inspected on `loop`'s return leg have already informed the plan.

## 8. Overfitting risks

- **One scene.** Every variant, every ceiling and every criterion is on `session_a`'s objects. The
  baseline's constants and size priors were tuned on this recording's ground truth by the original
  author; our iterations add to that.
- **Few objects carry the effect** (section 2); mitigated by the per-object criteria, not removed.
- **Layout assumptions**: the axis prior and snapped start (it012 measures them), container size priors
  that match this simulator's assets exactly.
- **Synthetic noise**: independent drops and Gaussian jitter, no new false boxes; three seeds.
- **Our own perturbation as target**: `no_bottom_bias` assumes the same 5.5% that the solver assumes;
  it022 is judged on it, so its gain there is partly circular.
- **Contaminated hold-out** (section 7).
- **Many comparisons** (section 2): pre-registered criteria and fixed parameters limit, but do not
  remove, chance wins.

## 9. How to run (once approved)

```sh
export PYTHONDONTWRITEBYTECODE=1
# set "status": "ready" in experiments/iterations/<name>.json, commit, then
python experiments/run_iteration.py experiments/iterations/<name>.json --jobs 6
python experiments/compare.py <name> --out experiments/results/<name>.compare.md
python viewer/server.py --inputs experiments/runs/<name>/sessions --outputs experiments/runs/<name>/viewer
```

Draft a new iteration: `python experiments/new_iteration.py <name> --parent <accepted> --set
params.switch_margin=2.0 --strategy yaw_selection=evidence_hysteresis`, then write its text fields and
criteria before review.
