# Record of experiments, measurements and results

State of the project at commit `02ffff9` (pull requests #1 to #11 merged), plus the second mask-overlap
round (section 4.10, pull request #18). This document only collects what is committed. No
experiment was run to write it. Where a number is not quoted from
a document, it was added up from committed per-variant result files, and the text says so. Disagreements
between sources are listed in [section 10](#10-disagreements-between-sources-and-numbers-not-traced).

**Reading the numbers: bases.** Figures from different bases must not be compared directly.

| Tag | Basis |
|---|---|
| [ID] | one variant, `identity` (equal to the supplied recording `session_a`) |
| [D8] | 8 development variants (phase 1): `identity`, `loop`, `speed_1p5`, `later_start_a`, `noise_s0..s2`, `no_bottom_bias` |
| [D11] | 11 development variants (phase 2 onwards): D8 plus `noise_s3..s5` |
| [OFF] | official scorer, at the evaluation instants only |
| [ALL] | all-images metrics (every image; person position between snapshots is approximate) |
| [P6] | pooled "problem objects" `row_5`, `row_2`, `row_6`, `side_3`, `side_1`, `back_2` (mask-overlap study) |

"Mean" is the mean over variants. "Sum" is a total over variants (object-images or events).

## 1. Summary

### Where we stand

- The supplied baseline already detects and remembers almost everything. The measured weaknesses are
  static position (mean 0.141 m [D11 OFF]), yaw errors of about a quarter turn that last for seconds
  (18% of yaw matches over 45 degrees wrong [D11 ALL]), a phantom second person, and run time that is
  recorded but has no stated requirement.
- The solver was restructured behind named seams and reproduces the baseline byte for byte.
- Ceiling experiments show that **edge quality of static boxes** is the largest measured lever on this
  scene. More boxes alone, or removing false boxes, barely moves accuracy.
- Yaw errors are mostly **not a selection problem**: in the wrong cases the solver's own cost usually
  prefers or ties the wrong orientation.

### What is accepted

- **No solution improvement has been accepted.** The only iteration with decision `accepted` is
  `it001_baseline_dev11`, which is the unchanged baseline re-run on 11 variants (the current parent).
  `it000_baseline_refactor` met its criterion (byte identity) and changes no behaviour.
- **`solver/settings.json` is unchanged.** Confirmed: its only commit is the one that created it
  (`f1e2a19`, the refactor), and it selects the `baseline` strategy at all seven seams. Strategies added
  later are present in the code but not selected.
- **Held-out variants (`reversed`, `later_start_b`) have never been run or scored.** Confirmed from the
  committed records: no result file in `experiments/results/` lists either variant,
  `results/baseline/summary.json` has `held_out_included: false`, and in the main checkout's git-ignored
  outputs only their built input sessions were found, no run folder. Their data are built and
  structurally tested. This cannot rule out a run whose output was deleted. The hold-out is weak anyway
  ([section 8](#8-limitations-of-the-evidence)).

### What is open

- No accepted fix for position, yaw, the phantom person, slivers and ghosts, or person position.
- Planned and never run: `it010`, `it040`, `it050`, `it051`, `it061` (`it021` is dropped).
- The mask-overlap pose fit did not meet its success definition in either of its two offline rounds. The
  second was the last; **no further mask-overlap round is planned** and the method is not recommended for
  the final solver.
- Gate G3 (promote settings, run baseline and final once on the held-out variants) has not happened.
- No scene generator exists, so nothing is shown beyond this one recording.

## 2. Baseline and evaluation setup

### 2.1 Task and system

A causal world model from one camera: 2D detections (noisy, with misses and false boxes), calibration
and robot poses in; robot-frame objects out. Static objects are pallets, containers, cases and drums;
one person walks. One development recording, `session_a`: 151 images, about 15 s, 30 evaluation
snapshots, 1152 input boxes of which 51 are labelled false ([findings](findings.md)). The baseline
(`baseline/solve.py`) never reads images: a robust least-squares prism fit per static object with class
size priors, a Kalman filter for the person ([evidence notes](evidence/notes.md),
[architecture](architecture.md)).

### 2.2 Metrics

Scorer rules are in `submission_schema/conventions.md`; metric names are in `experiments/metrics.py`.

| Group | Metric | Definition |
|---|---|---|
| Matching | | same class, one to one by position, no pair farther apart than 1 m |
| Detection [OFF] | in view found, false positives, duplicates, discovery delay | share of due in-view objects reported; reports that are no object; second reports; time from due to first report |
| Position [OFF] | `off_pos_mean`, `off_pos_p95`, `off_within_25cm` | floor distance of the footprint centre, in-view objects |
| Yaw [OFF] | `off_yaw_mean`, `off_yaw_p95` | error of the long side's heading, modulo the truth's symmetry: a half turn is free for pallets, cases and containers; a quarter turn too where the footprint is square within 10%. Drums and the person are not scored |
| Memory [OFF] | out of view kept, position, id switches, person kept and "contained" | contained: the stated uncertainty radius held the person |
| All images [ALL] | `af_pos_mean`, `af_pos_p95`, `af_static_missed/fp/dup`, `af_id_switches` | static objects at every image, due from their first labelled box |
| All images yaw | `af_yaw45_share` ("wrong-yaw share"), wrong-yaw images and episodes, `af_yaw_flips` | share of yaw matches over 45 degrees wrong; a flip is the estimate itself turning more than 45 degrees between consecutive matches |
| All images person | `af_person_images_extra`, `af_person_images_missing`, `af_person_pos_mean_APPROX` | images with more or fewer people than due; position truth interpolated (that interpolation alone errs 0.04 m mean, 0.32 m worst, [variants](variants.md) s4) |
| Time (recorded) | `time_official_s`, `time_step_p50/p95/max_ms` | shared machine; not an optimisation target yet |
| Extra, tooling only | yaw by range band; distance to the nearest footprint point | [image feasibility](image-feasibility.md) s1.1, s8, s9. Bands (near below 4 m: 10 deg; mid 4-8 m: 20 deg; far: 45 deg) are an **assumption**, not a requirement. Not part of any iteration's criteria |

### 2.3 Variants

All are re-orderings or perturbations of `session_a`, with ground truth rebuilt
([variants](variants.md), `benchmark/variants.json`).

| Variant | What | Images / instants | Use |
|---|---|---|---|
| `identity` | rebuilt source | 151 / 30 | dev |
| `loop` | forwards then backwards | 301 / 59 | dev |
| `speed_1p5` | 1.5x speed | 101 / 30 | dev |
| `later_start_a` | starts at 4.5 s | 106 / 21 | dev |
| `noise_s0..s2` | boxes dropped (p 0.3) and edge jitter 5% | 151 / 30 | dev |
| `noise_s3..s5` | same recipe, added in phase 2 | 151 / 30 | dev (D11 only) |
| `no_bottom_bias` | removes the assumed 5.5% bottom-edge shortfall | 151 / 30 | dev |
| `reversed` | frames 150-0 | 151 / 29 | **held out, never run** |
| `later_start_b` | starts at 9.0 s | 61 / 12 | **held out, never run** |

Ceiling variants (`<base>__<oracle>`) modify **inputs** with ground truth to bound what a change could
gain. The solver never reads ground truth.

### 2.4 Rules: criteria, guardrails, gates

([experiment plan](experiment-plan.md) s2, s5, s5.1; `experiments/compare.py`.)

- Each iteration declares machine-checkable acceptance and rejection criteria before it runs.
- `compare.py` returns "meets rejection criteria", "meets acceptance criteria, no guardrail
  regression", "acceptance met but guardrail regression" or "inconclusive". The verdict is advisory;
  the owner decides.
- Guardrails (any worsening is a regression, checked against parent and baseline): missed,
  false-positive and duplicate objects, missing person images, id switches, out-of-view objects or
  person kept or contained, out-of-view position worse by more than 1 cm. A regression blocks
  acceptance unless listed as an exception before the run (none was).

| Family | Accept if all | Reject if any |
|---|---|---|
| Yaw (`it010`, `it011a/b`) | wrong-yaw share -0.03; wrong-yaw images not up on 7 of 8 (10 of 11); no noise seed worse; at least 2 objects improve by 10 images; no object worse by 10 images or 5 cm; position not worse by 5 mm | share worse by 0.01; an episode 30 images longer; position worse by 1 cm |
| Position (`it020`, `it021`, `it022`) | position -1 cm; all-images position falls on 6 of 8 (9 of 11); no seed worse; p95 not worse by 5 mm; no object worse; yaw share not worse by 0.01. `it022` replaces the first two by: others within 5 mm and `no_bottom_bias` at most 0.15 m | any variant's position worse by 1.5 cm; yaw share worse by 0.02 |
| Duplicate person (`it030`, `it031`) | extra-person images at most 5 over 8 (7 over 11); real person at most 2 images later; position within 2 mm | real person missing in 3 or more extra images; out-of-view person kept less often |
| Ghosts and slivers (`it050`, `it051`) | static false positives -7 over 8 (-10 over 11); duplicates not up; misses +2 at most per variant | a new official in-view miss |
| Person position (`it040`) | person in-view mean -2 cm; approximate all-images error not worse by 1 cm; out-of-view person always contained | worse by 2 cm anywhere |

- **Gates.** G0: the refactor is byte-identical (passed). G1: after ceilings, probes and fit-cost,
  choose the order. G2: accepted becomes the next parent; rejected or inconclusive leaves the parent;
  at most one pre-declared follow-up. In phase 2 only "meets acceptance criteria, no guardrail
  regression" counts as accepted. G3: before submission, promote settings, then run baseline and final
  **once** on the held-out variants; no change afterwards.
- A planned iteration runs only after the owner sets it `ready`. Offline studies declared their own
  thresholds before measurement (sections 4.8 and 4.10).

### 2.5 Seed noise

The solver is deterministic; the only random inputs are the noise seeds. Baseline max minus min
([phase 2 results](phase2-results.md) s1):

| Metric | seeds 0-2 | seeds 0-5 |
|---|---|---|
| position mean [OFF], m | 0.014 | 0.048 |
| position p95 [OFF], m | 0.023 | 0.237 |
| yaw mean [OFF], rad | 0.103 | 0.156 |
| position mean [ALL], m | 0.013 | 0.058 |
| wrong-yaw share [ALL] | 0.060 | 0.228 |
| yaw flips | 9 | 9 |

Phase 1 thresholds were set against the narrower three-seed spread.

## 3. Index of every experiment, counterfactual, iteration and study

"Not adopted" means nothing changed in `solver/settings.json`. Planned items have no result.

### 3.1 Exploration and test data (sessions 0-2)

| Name | Question | Changed | Data | Key result | Verdict | Detail |
|---|---|---|---|---|---|---|
| E1 official score | How good is the baseline? | nothing | [ID OFF] | 255/256 in view, 1 FP, position 0.113 m, yaw 0.239 rad | measurement | [findings](findings.md) s2, `evidence/outputs/baseline_score.txt`, #2, #3 |
| E2 run time and profile | Where does time go? | profiler | `session_a` | 62 s and 69 s for 15 s (69 s only in prose, section 10); step p50 508 ms (profiled); fitting 99% of step time | measurement | `evidence/outputs/profile.txt`, `baseline_time.txt` |
| E3 error breakdown | Which classes, objects, inputs? | nothing | [ID OFF] | over 25 cm in 32 matches (`worker_1` 10, `row_6` 9, `row_5` 9); yaw switches on `row_5`, `row_2`, `row_6` | measurement | `evidence/outputs/breakdown.txt` |
| E4 output at all images | Failures between snapshots? | snapshot at every image | [ID ALL] | 6 of 1633 static instances missing, `container_013` once, second person 7 images | gaps found | `evidence/outputs/all_frames.txt` |
| E5 perturbed inputs | Sensitivity to misses, jitter, bias | `drop30`, `jitter5`, `nobias` (seed 0) | `session_a` [OFF] | position 0.113 -> 0.135 / 0.129 / 0.223 m | bias removal doubles error | [findings](findings.md) s4 |
| E6 person bottom correction | Does adding the 5.5% correction help the person? | fraction 0 / 0.03 / 0.055 / 0.08 | [ID] person | in-view mean 0.232 / 0.216 / 0.241 / 0.327 m; radial bias +0.029 -> -0.207 at 0.055 | claim disproved | `evidence/outputs/person_correction.txt` |
| E7 fit starts | How often does the previous estimate win? | counting | [ID] | wins 78% of young-track fits, 99% of older; extra starts 64% of optimizer runs | warm start exists | `evidence/outputs/starts.txt` |
| E8 failure images | What do worst frames look like? | rendering | [ID] | `row_5`, `row_2`, `side_3`, `row_6`, person, `back_1` | hypotheses | `evidence/images/` |
| V1 variant builder validation | Is the rebuild faithful? | builder | `identity` | inputs, truth and submission byte-identical | passed | [variants](variants.md) s5, #5 |
| V2 baseline on 8 variants | Sensitivity to order, time, noise | variants | [D8] | in-view position 0.097 to 0.223 m; no official id switch | baseline | [variants](variants.md) s7, `../results/baseline/summary.json` |
| V3 track tracing | What is behind new failures? | `trace_baseline_tracks.py` | [D8] | second person is two false boxes; `container_013` is a sliver of `row_5` | verified | [variants](variants.md) s8 |

### 3.2 Iterations and ceilings

| Name | Hypothesis | Changed | Data | Key result (before -> after) | Verdict / decision | Detail |
|---|---|---|---|---|---|---|
| [`it000_baseline_refactor`](../experiments/iterations/it000_baseline_refactor.json) | Restructuring changes nothing | seams, settings, trace, causal pose lookup | [D8] | byte-identical | met A1 | [compare](../experiments/results/it000_baseline_refactor.compare.md), #6 |
| [`c01_ceiling_no_false_boxes`](../experiments/iterations/c01_ceiling_no_false_boxes.json) | False boxes cause the phantom person, little accuracy error | false boxes removed from input | [D8] | extra-person 53 -> 0; position 0.136 -> 0.136 | inconclusive (ceiling) | [phase 1](phase1-results.md) s3, #7 |
| [`c02_ceiling_true_edges`](../experiments/iterations/c02_ceiling_true_edges.json) | Edges cause most error | true projected static boxes | [D8] | position 0.136 -> 0.060 m; yaw share 0.148 -> 0.070 | criteria met, guardrail regression (ceiling) | same |
| [`c03_ceiling_fill_missing`](../experiments/iterations/c03_ceiling_fill_missing.json) | Missing boxes cost little | missing static boxes filled, perfect edges | [D8] | position 0.136 -> 0.106; yaw share 0.148 -> 0.079; duplicates 5 -> 211 | criteria met, guardrail regression (ceiling); hypothesis failed | same |
| [`c04_ceiling_all_three`](../experiments/iterations/c04_ceiling_all_three.json) | What remains is the model's own error | all three oracles | [D8] | position -> 0.058; yaw share -> 0.047 | inconclusive (CA1 fails by 2 mm) | same |
| [`it011a`](../experiments/iterations/it011a_probe_switch_margin_0p0.json) probe | Wrong yaw is a selection problem | `switch_margin` 1 -> 0 | [D8] | yaw share 0.148 -> 0.171 | **meets rejection**; not adopted | same |
| [`it011b`](../experiments/iterations/it011b_probe_switch_margin_3p0.json) probe | same | `switch_margin` 1 -> 3 | [D8] | yaw share -> 0.156 | inconclusive; not adopted | same |
| [`it012`](../experiments/iterations/it012_probe_no_axis_prior.json) probe | Axis prior and snapped start encode this layout | both removed | [D8] | yaw share 0.148 -> 0.260; position 0.136 -> 0.147 | **meets rejection** | same |
| Ceiling input check | Do the oracles do what the plan says? | nothing | [D8] inputs | yes; two fidelity limits found | passed with limits | [phase 1](phase1-results.md) s2 |
| Fit-cost diagnostic | Does the cost prefer the right orientation? | analysis of `it000` trace | [D8], 4 objects | on 1521 wrong object-images: wrong cheaper 90%, right cheaper within margin 10%, beyond it 0.6% (9) | selection cannot fix most | [phase 1](phase1-results.md) s4, [table](../experiments/results/it000_fit_cost.md) |
| Fit cost on ceiling runs (not pre-declared) | What are the errors that survive perfect edges? | same | `c02`, `c04` | remaining `side_3` / `side_1` errors are cost ties | finding | [c02](../experiments/results/c02_fit_cost_side.md), [c04](../experiments/results/c04_fit_cost_side_3.md) |
| Newest-20-boxes cost (supplementary) | Headroom for recent evidence? | same | 1521 wrong, 3528 right images | favours right by > 2 on 17%, wrong by > 2 on 37% | limited headroom; not a simulation | [phase 1](phase1-results.md) s4 |
| Gate G1 | Which order next? | - | phase 1 | both ordering rules fire | gate does not decide | [phase 1](phase1-results.md) s5 |
| [`it001_baseline_dev11`](../experiments/iterations/it001_baseline_dev11.json) | Baseline unchanged on 11 variants | three more seeds | [D11] | B1-B3 hold; position 0.141, yaw share 0.182 | **accepted (baseline, no change)** | [phase 2](phase2-results.md) s1, #8 |
| [`c05_fill_missing_noisy`](../experiments/iterations/c05_fill_missing_noisy.json) | c03's gain survives realistic edges | same boxes, detector-like edges | [D11], [D8] | position 0.120 -> 0.117 [D11]; about 5% of c03's gain kept | inconclusive (ceiling); hypothesis failed | [phase 2](phase2-results.md) s2 |
| [`it030`](../experiments/iterations/it030_report_person_three_boxes.json) | Three boxes before reporting a person removes the phantom | `person_min_boxes` | [D11] | extra-person 60 -> 0; person missing 4 -> 26 | **rejected** | [phase 2](phase2-results.md) s3 |
| [`it031`](../experiments/iterations/it031_person_suppress_near_tracked.json) | False person boxes are near the tracked person | `suppress_near_tracked` 1.5 m | [D11] | extra-person 60 -> 60; output byte-identical | inconclusive; premise false | [phase 2](phase2-results.md) s4 |
| [`it020`](../experiments/iterations/it020_obs_view_quality.json) | Down-weight border-cut and small boxes | `view_quality` | [D11] | position 0.141 -> 0.133 [OFF], 0.120 -> 0.121 [ALL] | inconclusive; not adopted | [phase 2](phase2-results.md) s5 |
| [`it021`](../experiments/iterations/it021_obs_confidence_weight.json) | Weight boxes by confidence | (`confidence`, not implemented) | - | none | **dropped**, never run (c01 CA2, CA3 failed) | definition |
| [`it022`](../experiments/iterations/it022_obs_online_bottom_shortfall.json) | Estimate the bottom shortfall online | `online_shortfall` | [D11] | position 0.141 -> 0.150; `no_bottom_bias` 0.223 -> 0.192 | **rejected** | [phase 2](phase2-results.md) s6 |
| [`it060`](../experiments/iterations/it060_obs_predicted_occlusion.json) | Predicted occluder silhouettes inside the fit | `predicted_occlusion` | [D11] | yaw share 0.182 -> 0.164; position [ALL] -4.9 mm; step p50 +691 ms | **rejected** | [it060](it060-results.md), #10 |
| it060 timing repeats | Is the run-time rejection real? | paired repeats | [D11] | +609 ms (6 jobs), +412 ms (1 job); limit +500 ms | confirmed at 6 jobs; load-dependent | [it060](it060-results.md) s5 |
| it060 post hoc and extra metrics | Why is `row_5` still wrong; range and nearest distance | analysis | [D11] | on 5 variants the new cost still prefers the wrong turn; mid-range yaw worse, far better | recorded only | [it060](it060-results.md) s3, s6 |
| Rules revision R1 (after this record's commit; a rule change made after seeing results) | Do the earlier verdicts hold with paired statistics, guardrail tolerances and no run-time criterion outside real-time mode? | `compare.py` re-reading of the recorded results, no run | [D11] | `it060`: all-images position better on 10 of 11 variants (sign test p = 0.012), yaw gain not shown (7 against 3), both gains rest on `row_5` | **post hoc, not pre-registered**: `it060` meets the revised criteria; `it020`, `it022`, `it031` inconclusive; `it030` rejected; nothing adopted | [rules revision R1](rules-revision-r1.md), [plan](experiment-plan.md) s5.2 |
| Rule R2 (owner's decision, 2026-12-06; again after seeing results) | Which variants may be offered as opt-in flags, which are candidates for the default? | `compare.py` re-reading, no run | [D11] | `it060` accepted as a flag; `it030` accepted by the owner's exception for the later person report, decided after its run | **post hoc**: two flags, no candidate for the default | [flags and combinations](flags-and-combinations.md), [plan](experiment-plan.md) s5.3 |
| [`cmb01`](../experiments/iterations/cmb01_it030_it060.json) `it030` + `it060` | Do the two flags add? (declared before the run) | merged settings | [D11], Linux x86, against `lx001` | all-images position -5.5 mm (10 of 11) and extra-person images 60 -> 0; interaction 0 on every variant | **accepted as a flag combination**; not a candidate for the default | [flags and combinations](flags-and-combinations.md) s5 |
| [`cmb02`](../experiments/iterations/cmb02_rt_it030.json) real-time + `it030` | Do they add? (declared) | merged settings | [D11], Linux x86, against `lx001` | extra-person images 60 -> 0 at real-time step time; interaction 0 | **accepted as a flag combination**; not a candidate for the default | same |
| [`cmb03`](../experiments/iterations/cmb03_rt_it060.json) real-time + `it060` | Does real-time keep `it060`'s position gain at a fraction of its step time? (declared) | merged settings | [D11], Linux x86, against `lx001` | all-images position -5.7 mm (9 of 11, p = 0.065); step p95 1515 ms against 1040 (default) and 325 (real-time), four parallel jobs | **not accepted**: step time; hypothesis not supported | same |
| [`it062`](../experiments/iterations/it062_obs_occlusion_person_cap_1m.json) | Person an occluder only while its stated radius is at most 1 m | `predicted_occlusion_person_cap` (1.0) | [D11], re-run on Linux x86 | equal to `it060` on 8 of 11 variants; `side_3` 550 -> 548 wrong-yaw images | **inconclusive**; the cap has no effect | [it062](it062-results.md), #15 |
| [`it062a`](../experiments/iterations/it062a_probe_occlusion_no_person.json) | Ablation: predicted occlusion with no person occluder | `predicted_occlusion_person_cap` (0.0) | [D11], re-run on Linux x86 | yaw share 0.183 -> 0.150; `side_3`, `row_6` back to `it001`; position [ALL] -3.2 mm; false positive +1 on 3 variants | **inconclusive** (OA2, guardrails) | [it062](it062-results.md), #15 |
| [`it063`](../experiments/iterations/it063_obs_occlusion_person_arms.json) | Person silhouette with the arms out (bar along the heading), on top of `it062` | `predicted_occlusion_person_arms` | [D11], Linux x86 | `side_3` unchanged (548), `row_6` 296 -> 330, `row_5` 1036 -> 946; false positives 18 -> 13; position [ALL] +2.1 mm against `it062` | **inconclusive**; the arms do not repair `side_3`, `row_6`. Line closed by the owner; future plan in [research directions](research-directions.md) s8 | [it063](it063-results.md), #15 |
| [`it080`](../experiments/iterations/it080_box_refine_grabcut.json) | Static boxes refined from their own image with GrabCut before the step (flag `box_refine`, on by default; `--no-flag box_refine`) | `box_refine` settings section | [D11], macOS arm64 | position [OFF] 0.141 -> 0.127 (11 of 11 better), median 0.105 -> 0.069, yaw share 0.182 -> 0.156; memory position 0.087 -> 0.101, all-frames missed / false 105 / 14 -> 130 / 35, step +120 ms | own criteria met; recorded **rejected** (guardrails); **R2: not accepted as a flag** (significant harm: all-frames missed/false, memory, `row_1`); **on by default by the owner's decision of 2026-12-08**, after the run; off by default with `--rt` (25 -> 6 fps with it) | [box-refine-default](box-refine-default.md) |
| `it001`, `it060` re-run on another machine | Do recorded results carry across machines? | re-runs, Linux x86 against macOS arm64 | [D11] | `it001` wrong-yaw images 2702 -> 2708; `it060` 2347 -> 2515 (`side_3` 459 -> 550) | baseline nearly equal; `it060` not | [it062](it062-results.md) s2 |
| Default changed (owner's decision, 2026-12-06) | `it030` on by default, `it060` opt-in | `solver/flags.json`: `person_three_boxes` on, `predicted_occlusion` off | whole recordings, Linux x86 | default = recorded `it030` settings run, `--no-flag person_three_boxes` = baseline, byte for byte, also with `--rt` | **promoted by the owner on development evidence**; the held-out run of gate G3 was not made | [architecture](architecture.md), Settings |
| [`it010`](../experiments/iterations/it010_yaw_two_hypotheses.json) | Two quarter-turn hypotheses, switch on recent evidence | `both_orientations`, `evidence_hysteresis` | [D8] as written | none | **planned**, not implemented, not run | definition |
| [`it040`](../experiments/iterations/it040_person_cut_margin.json) | Relative margin detects cut person boxes | `relative_cut_margin` | [D8] as written | none | **planned** | definition |
| [`it050`](../experiments/iterations/it050_report_no_instant_cut_box.json) | No instant report of a border-cut first box | `no_instant_cut` | [D8] as written | none | **planned** | definition |
| [`it051`](../experiments/iterations/it051_assoc_border_containment.json) | Associate slivers by containment | `border_containment` | [D8] as written | none | **planned** (only if `it050` fails) | definition |
| [`it061`](../experiments/iterations/it061_yaw_k_hypotheses.json) | Revision of `it010`: K = 2 sector pair | `sector_pair`, `evidence_hysteresis` | [D8] as written, parent `it060` | none | **planned** draft; needs rebase because `it060` was rejected; replaces `it010` if approved | definition, #9 |

### 3.3 Offline studies (no solver change)

| Name | Question | Data | Key result | Verdict | Detail |
|---|---|---|---|---|---|
| Segmentation quality | Can GrabCut from the box give usable masks? | [ID] `it000` | median IoU with proxy mask 0.59 (`row_6`) to 0.92 (`row_2`) | usable with failures | [image](image-feasibility.md) s3, #9 |
| (a) selectors S1, S4, S5, S6 | Can image evidence choose the yaw candidate? | [ID] | S1: bad set right 30%, good set wrong 41% (needs >= 60%, <= 5%) | **fail** | [image](image-feasibility.md) s4, [tables](../experiments/results/image_feasibility_selectors.md) |
| (b) S2, S3, H1 | Does removing occluder pixels help? | [ID] | bad set right 30% (S1) -> 53% (S2) -> 94% (S3, true occluders); good set wrong 36% | **fail** | same |
| Selectors on six more variants | Does any pass elsewhere? | 6 dev variants | none passes | fail | [tables](../experiments/results/image_feasibility_selectors_variants.md) |
| Post-hoc D1-D4 | Why do selectors fail? | [ID] | candidates differ by 0.03-1.95 px (median); perfect masks still fail (36% / 28%); D3, switching only on a clear score advantage (counterfactual), at best 154 wrong images against 159 | explanation (not pre-declared) | [diagnostics](../experiments/results/image_feasibility_diagnostics.md) |
| (b) C1 / C1t refit | Image-free occlusion-aware cost; C1t with true occluders | [ID], every 5th image | C1: 67% right / 7% wrong; C1t: 60% / 16% | **fail** (C1 narrowly) | [table](../experiments/results/image_feasibility_refit_C1_C1t.md) |
| C1 replication | Does the C1 gain repeat? | `noise_s0`, `later_start_a` | 45% / 9% and 17% / 24%; `row_5` position gain repeats | yaw not replicated | [table](../experiments/results/image_feasibility_refit_C1.md) |
| F1 / F2 contour fit (exploratory) | Contour as a loss term, or alone | [ID], every 10th image | position 0.095 -> 0.138 (F1), 0.209 m (F2) | **fail** | [table](../experiments/results/image_feasibility_refit_F1_F2.md) |
| (c) yaw sweep | How many hypotheses are needed? | [ID] | truth in 2 cheapest minima 97% (99% at 45 deg) | K = 2 suffices | [sweep](../experiments/results/image_feasibility_sweep.md) |
| (d) near-square views | Which views could resolve near-square footprints? | [ID] poses and invented views | quarter-turn cost gap on actual views: `row_6` 0.40, `side_3` 1.92 | `row_6` not resolvable on this path | [tables](../experiments/results/image_feasibility_nearsquare.md) |
| (d) `yaw: null` rules (counterfactual) | Is withholding yaw better? | [D8] | withheld estimates only 7-10% wrong | no rule pays off | same |
| (e) nearest-footprint distance | Is closest distance better estimated than the centre? | [D8] | no (section 6.5) | tooling metric only | [tables](../experiments/results/image_feasibility_surface_distance.md) |
| (f) yaw by range | Is yaw good where it matters? | [D8]; later [D11] | within tolerance near 93%, mid 88%, far 77% [D8] | tooling metric; bands assumed | [tables](../experiments/results/image_feasibility_yaw_range.md) |
| Mask-overlap `comb_proj` (main) | Does fitting by mask overlap, with the box cost, beat the box fit? | replay of `it000`: [ID], `noise_s0`, `later_start_a` | [P6] position 0.101 -> 0.088, 0.104 -> 0.097, 0.100 -> 0.088 m; wrong yaw 158 -> 92, 267 -> 160, 154 -> 135 | **success definition not met** | [mask fit](mask-overlap-fit.md), #11 |
| Ablation `box_opt` (control) | Same search, no mask | [ID] | 0.102 m / 168 [P6] | fails | same |
| Ablation `comb_boxinit` | Segmentation started from the box | [ID] | 0.118 m / 240 [P6] | fails | same |
| Ablation `comb_proj_noexplore` | Without confidence-driven exploration | [ID] | 0.088 m / 92 [P6] | fails (same as main) | same |
| Ablation `pure_proj` | Mask overlap without box edges | [ID] | 0.154 m / 391 [P6] | fails | same |
| Segmentation start and self-confirmation | Does a projected seed help, or confirm its own errors? | 3 variants | mean IoU 0.799 -> 0.829 [ID]; no extra pull to a wrong estimate in single views | helps; limited test | [table](../experiments/results/mask_fit_segmentation.md) |
| Lock-in | Do wrong states persist longer? | 3 variants | right yaw turns wrong less often; some wrong states last longer | mixed | [table](../experiments/results/mask_fit_lockin.md) |
| Final sizes (post hoc) | Why does `back_3` get worse? | 3 variants | footprint 0.86 x 0.86 -> 1.13 x 1.07 m, truth 1.02 x 1.02 [ID] | likely early size lock (untested) | [table](../experiments/results/mask_fit_final_sizes.md) |
| Mask-overlap run time | Cost | 3 variants | 11.4 / 7.7 / 8.9 s per image (`comb_proj`) | too slow as written | [table](../experiments/results/mask_fit_runtime.md) |
| Mask-overlap round 2 (`abc`: no exploration, size from the box fit, mask step only where unsure) | Do the three changes make it pass? | replay of `it000`: 3 design and 4 fresh variants | [P6] position 0.101 -> 0.119, 0.104 -> 0.096, 0.100 -> 0.094 m; `back_3` loss gone, `side_1` turned on 4 of 7 variants; mask step still on 98-100% of boxes; 6.1 s per image [ID] | **success definition not met; not for the final solver** | [round 2](mask-overlap-round2.md) |

### 3.4 Reproduction checks and supporting tooling

| Check | Result | Record |
|---|---|---|
| Solver equals baseline after restructure | byte-identical on `session_a` and 8 variants, official and every image | [record](../experiments/results/it000_baseline_refactor.reproduction_test.txt) |
| After phase 2 strategies | byte-identical on all 12 non-held-out inputs; suites 22 / 31 / 21 tests OK | [record](../experiments/results/phase2_reproduction_test.txt) |
| After `predicted_occlusion` | byte-identical on all 12; 33 solver tests OK | [record](../experiments/results/it060_reproduction_test.txt) |
| Mask-fit determinism and causality | re-run of 20 images reproduced 203 estimates bit for bit | [mask fit](mask-overlap-fit.md) s12 |

Not experiments: the `.agents/` knowledge base (#1) and the debug viewer (#4).

## 4. Results by group

### 4.1 Exploration of the baseline ([findings](findings.md), [ID])

- [OFF]: 255/256 in view found; 356 predictions, 1 false positive, 0 duplicates; 13/13 objects
  discovered, delay mean 0.038 s, p95 0.2 s; 93/93 out-of-view static objects kept; 0 id switches.
- Position in view: mean 0.113, median 0.073, p95 0.330 m; 61% within 10 cm, 87% within 25 cm. By class:
  case 0.050, container 0.094, drum 0.089, pallet 0.116, person 0.232 m.
- Yaw: 200 box-shaped matches, mean 0.239 rad, p95 1.408 rad. Estimates switch between orientations about
  a quarter turn apart rather than being constantly off.
- Inputs: 40 of 257 in-view cases at the snapshots have no box. Objects without a box were still
  reported: 39 cases, position median 11.2 cm against 6.7 cm with a box.
- Person out of view: kept 7/7, distance mean 0.892 m, radius contained 7/7, radius mean 3.15 m.
- No declared pass criteria in this phase.
- Learned: the world model absorbs most input misses and false boxes; the failures are position, yaw,
  a phantom person, and run time.

### 4.2 Variants baseline ([variants](variants.md), [D8])

| Variant | Position mean / p95 m [OFF] | Yaw mean rad [OFF] | FP [OFF] | Yaw over 45 deg [ALL] | Static missed / dup / FP [ALL] | Person images extra |
|---|---|---|---|---|---|---|
| `identity` | 0.113 / 0.330 | 0.239 | 1 | 158/1353 (12%) | 6 / 1 / 0 | 7 |
| `loop` | 0.097 / 0.316 | 0.251 | 6 | 308/2703 (11%) | 6 / 1 / 12 | 17 |
| `speed_1p5` | 0.140 / 0.434 | 0.281 | 2 | 112/902 (12%) | 7 / 0 / 1 | 8 |
| `later_start_a` | 0.111 / 0.288 | 0.280 | 1 | 154/841 (18%) | 8 / 1 / 0 | 7 |
| `noise_s0` | 0.134 / 0.378 | 0.398 | 0 | 267/1349 (20%) | 8 / 1 / 0 | 0 |
| `noise_s1` | 0.129 / 0.361 | 0.296 | 1 | 186/1346 (14%) | 11 / 0 / 0 | 7 |
| `noise_s2` | 0.144 / 0.384 | 0.317 | 0 | 245/1349 (18%) | 12 / 0 / 1 | 0 |
| `no_bottom_bias` | 0.223 / 0.485 | 0.312 | 1 | 169/1353 (12%) | 6 / 1 / 0 | 7 |

Learned: the second person is two false person boxes; `container_013` is a one-sliver second track on
`row_5` (0.52 m away, confidence 0.93); `loop` shows ghosts and a wrong `row_5` yaw for the whole return
pass; two boxes are enough to report an object; a first estimate from a border-cut sliver can be over
1 m off (`noise_s2`, `row_1`); a cold start costs the first image.

### 4.3 Refactor (`it000`) and 11-variant baseline (`it001`)

- `it000`: criterion A1 (byte identity) passed. All later phase 1 comparisons use it.
- `it001`: B1 (byte-identical to `baseline/solve.py` on 11), B2 (identity reproduces `session_a`), B3
  (every non-time metric of the 8 old variants equals `it000`) all hold.
- D8 -> D11 means: position [OFF] 0.136 -> 0.141 m; wrong-yaw share 0.148 -> 0.182; extra-person images
  53 -> 60; person missing images 1 -> 4. These differences come only from the added seeds.
- Learned: `noise_s3` and `noise_s4` are much worse than earlier seeds (wrong-yaw share 0.36 and 0.33)
  and bring the first baseline id switches.

### 4.4 Ceilings ([phase 1](phase1-results.md), [D8])

| Metric | base | c01 | c02 | c03 | c04 |
|---|---|---|---|---|---|
| position mean [OFF], m | 0.136 | 0.136 | 0.060 | 0.106 | 0.058 |
| position p95 [OFF], m | 0.372 | 0.372 | 0.219 | 0.303 | 0.220 |
| yaw mean [OFF], rad | 0.297 | 0.296 | 0.146 | 0.196 | 0.129 |
| position mean [ALL], m | 0.114 | 0.114 | 0.044 | 0.085 | 0.040 |
| wrong-yaw share [ALL] | 0.148 | 0.151 | 0.070 | 0.079 | 0.047 |
| yaw flips (sum) | 104 | 102 | 24 | 110 | 31 |
| static missed (sum) | 64 | 73 | 63 | 45 | 50 |
| static FP / duplicates [ALL] (sum) | 14 / 5 | 1 / 5 | 10 / 3 | 18 / 211 | 0 / 0 |
| FP / duplicates [OFF] (sum) | 12 / 0 | 0 / 0 | 11 / 1 | 13 / 42 | 0 / 0 |
| extra-person images (sum) | 53 | 0 | 53 | 53 | 0 |

| Criterion (for ceilings, "holds" means the lever is material) | Measured | Holds |
|---|---|---|
| c01 CA1 extra-person images <= 5 | 53 -> 0 | yes |
| c01 CA2 yaw share -0.03 | -> 0.151 | no |
| c01 CA3 position -1 cm | -> 0.136 | no |
| c02 CA1 position -3 cm | -> 0.060 | yes |
| c02 CA2 yaw share -0.05 | -> 0.070 | yes |
| c02 CA3 yaw share >= 0.05 on some variant | `noise_s0` 0.191 and others | yes |
| c03 CA1 noise seeds position [ALL] -1 cm | 0.108 -> 0.069 | yes |
| c03 CA2 noise seeds yaw share -0.03 | 0.173 -> 0.099 | yes |
| c04 CA1 position still >= 0.06 m | 0.058 | **no** (2 mm) |
| c04 CA2 yaw share still >= 0.03 | 0.047 | yes |

Learned:

- False boxes explain the phantom person and the false positives, not accuracy. Removing them adds static
  misses (a real `back_3` report on `identity` relied on a track started by a false box).
- True edges remove all wrong-yaw images on `row_5`, `row_2`, `row_6`, `back_2`, but `side_3`
  (219 -> 580 images) and `side_1` (23 -> 139) get **worse**, and `row_1` position worsens
  (0.094 -> 0.141 m).
- c03 helps clean variants too and creates duplicates. Its gain could not be split into "more views" and
  "perfect views" until c05.
- With all three, all remaining wrong yaw is `side_3` (472 images) plus one `side_2` image.
- Without `no_bottom_bias` (7 variants, baseline 0.124 m, share 0.151): c02 0.060 and 0.073, c03 0.093
  and 0.082, c04 0.058 and 0.048; no criterion changes.

**c05, the jittered fill** ([phase 2](phase2-results.md) s2):

| Criterion | Measured | Holds |
|---|---|---|
| NA1 position [ALL] -1 cm [D11] | 0.120 -> 0.117 | no |
| NA2 yaw share -0.03 [D11] | 0.182 -> 0.177 | no |
| NA3 at least half of c03's position gain [D8] | 0.112 (needs <= 0.0996) | no |
| NA4 at least half of c03's yaw gain [D8] | 0.144 (needs <= 0.1133) | no |
| NA5 duplicates persist [D8] | 73 (baseline 5, c03 211) | yes |
| NR1 position worse by 5 mm | -3 mm | no |

| [D8] | baseline | c03 (perfect) | c05 (noisy) |
|---|---|---|---|
| position mean / p95 [OFF], m | 0.136 / 0.372 | 0.106 / 0.303 | 0.134 / 0.369 |
| wrong-yaw share | 0.148 | 0.079 | 0.144 |
| static missed (sum) | 64 | 45 | 45 |
| static FP / duplicates [ALL] (sum) | 14 / 5 | 18 / 211 | 29 / 73 |
| static id switches (sum) | 0 | 0 | 4 |

[D11]: static misses 105 -> 61; per object, wrong-yaw images `row_2` 90 -> 12, `back_2` 232 -> 368.
Learned: c03's accuracy gain was edge quality, not view count. Extra realistic boxes help detection but
feed tracks born from false boxes.

### 4.5 Probes ([phase 1](phase1-results.md) s3, [D8])

| Criterion | `it011a` (margin 0) | `it011b` (margin 3) |
|---|---|---|
| YA1 yaw share -0.03 | 0.148 -> 0.171, fails | -> 0.156, fails |
| YA2 images not up on 7 of 8 | 3 of 8, fails | 5 of 8, fails |
| YA3 no noise seed worse | `noise_s1` 0.138 -> 0.282, fails | `s0`, `s1` worse, fails |
| YA4 two objects improve | passes | passes |
| YA5 no object worse | fails | fails |
| YA6 position within 5 mm | +1.3 mm, passes | -0.5 mm, passes |
| YR1 share worse by 0.01 | **fires** (+0.023) | no (+0.008) |
| YR2 / YR3 | no / no | no / no |

Flips: 104 -> 156 (margin 0), 100 (margin 3). Both have an out-of-view position regression.

| `it012` criterion | Measured | Holds |
|---|---|---|
| XA1 yaw share costs <= 0.01 | 0.148 -> 0.260 | no |
| XA2 position costs <= 5 mm | 0.136 -> 0.147 | no |
| XA3 no object worse | several | no |
| XR1 share worse by 0.02 | +0.112 | **fires** |

Learned: margin tuning is not the lever. The axis prior is needed here, and the rotated container
`back_2` loses most (64 -> 700 wrong-yaw images). The dependence on this layout's axes remains a
limitation. Two parameters changed together in `it012`.

### 4.6 Fit-cost diagnostic and gate G1

Wrong-yaw object-images (4 objects, [D8]), by what the cost favoured:

| Evaluation | wrong cheaper | right cheaper by <= 1.0 | right cheaper by > 1.0 |
|---|---|---|---|
| true pose and size, footprint as is or turned | 51% | 2% | 47% |
| yaw held, rest re-optimised | 77% | 12% | 11% |
| each orientation fully re-optimised (what selection can choose) | **90%** | **10%** | **0.6% (9 images)** |

`row_5` (behind a drum): wrong clearly cheaper (median difference -11.6). `row_2`, `row_6`, `side_3`:
near ties. The rebuild matches traced costs to at most 0.0046 over 3156 fits. On the `c02` run, all
`side_3` (582) and `side_1` (139) wrong images are ties; on `c04`, all 474 `side_3` images.

**G1**: "c02 removes most wrong yaw and probes do not move it" and "wrong yaw survives true edges or
probes move it" both fire. The recorded recommendation (a judgement) was observations first (`it020`,
`it022`), then `it010`; drop `it021`. That order produced no accepted change.

### 4.7 Phase 2 solution iterations ([phase 2](phase2-results.md), [D11], parent `it001`)

| Metric | `it001` | `it030` | `it031` | `it020` | `it022` |
|---|---|---|---|---|---|
| position mean [OFF], m | 0.141 | 0.141 | 0.141 | 0.133 | 0.150 |
| position p95 [OFF], m | 0.385 | 0.385 | 0.385 | 0.363 | 0.386 |
| position mean [ALL], m | 0.120 | 0.120 | 0.120 | 0.121 | 0.127 |
| wrong-yaw share | 0.182 | 0.182 | 0.182 | 0.186 | 0.185 |
| false positives [OFF] (sum) | 13 | 2 | 13 | 13 | 13 |
| duplicates [OFF] (sum) | 0 | 0 | 0 | 7 | 0 |
| extra-person images (sum) | 60 | 0 | 60 | 60 | 60 |
| person missing images (sum) | 4 | 26 | 4 | 4 | 4 |
| static duplicates / id switches [ALL] (sum) | 7 / 2 | 7 / 2 | 7 / 2 | 22 / 8 | 6 / 2 |

(`it031`, `it020`, `it022` sums added from `experiments/results/<name>.json`.)

| Iteration | Criteria passed | Criteria failed or fired | Learned |
|---|---|---|---|
| `it030` | DA1 (60 -> 0), DA3 | DA2 (+3 images on `noise_s0`; allowed 2); **DR1 fired**; DR2 not; guardrail: person missing up on all 11 | the phantom's cause is confirmed; the remedy delays the real person 2-3 images typically at the start |
| `it031` | DA2, DA3 | DA1 (60) | the phantom's boxes are 6.7-7.4 m from the real person; the rule acted on 7 boxes that would never have been reported |
| `it020` | PA4, PA6 | PA1 (-8 mm, needs -1 cm), PA2 (3 of 11, needs 9), PA3, PA5; PR1, PR2 not fired; guardrails: duplicates, id switches, out-of-view position | `row_5` improves (0.259 -> 0.181 m), `row_1` much worse (0.150 -> 0.324 m), `side_3` wrong-yaw images 342 -> 558; official in-view gain does not carry to all images |
| `it022` | PA4, PA6 | PA1 (0.133 -> 0.146 on the other 10), PA3 (all 6 seeds), PA5, PA7 (0.192, needs <= 0.15); **PR1 fired**; one more static FP | the estimate does not identify the shortfall: final values 0.036 to 0.086 on the same detector, 0.046 where the truth is about 0 |

The border-cut and small-box factors of `it020` were never separated.

### 4.8 Image-evidence feasibility ([image feasibility](image-feasibility.md), `it000` replay)

**Pre-declared thresholds** (selectors): pick the right candidate on at least 60% of the *bad set*
(`it000` yaw wrong and cost prefers or ties the wrong one) and the wrong one on at most 5% of the *good
set*. "Passes" needs both, pooled over all objects and without `row_5`.

| Score [ID] | bad right | good wrong | without `row_5`: bad / good | Result |
|---|---|---|---|---|
| box cost (reference) | 26/158 (16%) | 65/898 (7%) | 42% / 6% | fails |
| S1 silhouette IoU | 30% | 41% | 81% / 39% | fails |
| S2 S1 minus predicted occluders | 53% | 36% | 83% / 35% | fails |
| S3 S1 minus true occluders | 94% | 36% | 90% / 35% | fails |
| S4 outline edges | 63% | 36% | 44% / 35% | fails |
| S5 all visible edges | 62% | 32% | 42% / 34% | fails |
| S6 photometric | 61% | 32% | 68% / 31% | fails |
| H1 cost, S2 on ties | 36% | 36% | 81% / 34% | fails |
| C1 occlusion-aware box fit (every 5th image) | 20/30 (67%) | 13/187 (7%) | 56% / 4% | fails narrowly |
| C1t true occluders (every 5th) | 60% | 16% | 67% / 14% | fails |
| F1 box plus contour (every 10th, exploratory) | 4/16 (25%) | 22% | 80% / 19% | fails |
| F2 contour only (every 10th, exploratory) | 31% | 30% | 100% / 26% | fails |

C1 replication (every 5th image):

| | `identity` | `noise_s0` | `later_start_a` | pooled |
|---|---|---|---|---|
| bad set right, cost -> C1 | 5/30 -> 20/30 | 7/53 -> 24/53 | 1/30 -> 5/30 | 13/113 -> 49/113 |
| good set wrong, cost -> C1 | 14/187 -> 13/187 | 11/162 -> 15/162 | 10/101 -> 24/101 | 35/450 -> 52/450 |
| wrong object-images: `it000` / cost / C1 | 30 / 39 / 23 | 53 / 57 / 44 | 30 / 39 / 49 | 113 / 135 / 116 |
| position, cheaper candidate, m, cost -> C1 | 0.092 -> 0.080 | 0.095 -> 0.080 | 0.133 -> 0.137 | |
| `row_5` position, m, cost -> C1 | 0.215 -> 0.137 | 0.320 -> 0.191 | 0.201 -> 0.162 | |

Learned: the two box-fit candidates look nearly the same in the image because refitted position and size
absorb the quarter turn. At the **true** position and size the silhouette (S2) favours the correct yaw on
100% of fits for `row_2`, `row_5`, `back_2`, `side_1`, `side_2`, `side_3`, and on 1% for `row_6`. A
perfect proxy mask on the fitted candidates still fails (36% / 28%). A counterfactual that keeps
`it000` unless the other candidate scores higher by a margin trades one error for the other: S6 with 1
grey level gives 161 wrong object-images against 159 (without `row_5` 43 against 59), with 2 grey levels
154 (52); the margins were chosen after seeing the data. Segmentation alone cost about 0.4 s
per image. Results (c) to (f) are in section 6. The recommendation was `it060`, then `it061`, with no
image-based iteration.

### 4.9 `it060`, predicted occlusion in the fit ([it060](it060-results.md), [D11])

| Criterion | `it001` -> `it060` | Holds |
|---|---|---|
| OA1 wrong-yaw share -0.03 | 0.182 -> 0.164 (-0.019) | no |
| OA2 position [ALL] -5 mm | 0.1204 -> 0.1155 (-4.9 mm) | no |
| OA3 position [OFF] not worse by 5 mm | 0.141 -> 0.137 | yes |
| OA4 no noise seed worse by 0.01 | `s1` 0.138 -> 0.186, `s5` 0.132 -> 0.196 | no |
| OA5 no object worse | `side_3`, `row_6`, `back_2` yaw; `row_3` position | no |
| OR1 / OR2 | not fired | - |
| OR3 median step time +500 ms | 517 -> 1208 ms (+691); repeat +609 | **fired** |
| guardrails | official duplicates 0 -> 1 on two variants; static FP +1 on four | regression |

Other: position p95 [OFF] 0.385 -> 0.359; yaw mean [OFF] 0.321 -> 0.302; wrong-yaw images 2702 -> 2347;
flips 142 -> 123; static FP / duplicates [ALL] 14 / 7 -> 18 / 4; person metrics equal. Wrong-yaw share on
the 8 old variants 0.148 -> 0.119, on the 6 noise seeds 0.224 -> 0.216.

| Object [D11 ALL] | wrong-yaw images (sum) | position mean m |
|---|---|---|
| `row_5` | 1535 -> 999 | 0.259 -> 0.222 |
| `row_6` | 203 -> 251 | 0.200 -> 0.194 |
| `side_3` | 342 -> 459 | 0.082 -> 0.076 |
| `back_2` | 232 -> 248 | 0.080 -> 0.084 |

`row_5` yaw is better on six variants and unchanged on five. Run time: mean p95 step 1.02 -> 3.05 s,
largest step 7.6 s; one-job repeat 331 -> 744 ms. The only rejection criterion that fired is run time,
and with one job it would not have; acceptance fails independently, so nothing would have been adopted.

### 4.10 Mask-overlap pose fit ([mask fit](mask-overlap-fit.md))

Offline causal replay of `it000` for pallets, containers and cases; association, births, merges, drums
and the person come from the recorded run. One parameter set, committed before any measurement
(`eedb8a2`), unchanged. **Success** = P1, P2 and P3 on `identity`; **replicated** = also on `noise_s0` and
`later_start_a`.

- P1: [P6] pooled position error at least 2 cm lower.
- P2: near-band share of yaws within 10 deg not lower, and [P6] wrong-yaw object-images not higher.
- P3: no static box object worse by more than 5 cm or 10 wrong-yaw images.

| Configuration, variant | P1 | P2 (near share; wrong yaw) | P3 | Success |
|---|---|---|---|---|
| `comb_proj`, `identity` | fail: 0.101 -> 0.088 m | pass: 91% -> 99%; 158 -> 92 | fail: `back_3` +10.3 cm | no |
| `comb_proj`, `noise_s0` | fail: 0.104 -> 0.097 | pass: 95% -> 98%; 267 -> 160 | fail: `back_3` +11.5 cm | no |
| `comb_proj`, `later_start_a` | fail: 0.100 -> 0.088 | pass: 100% -> 100%; 154 -> 135 | fail: `row_5` +22, `row_6` +19 wrong-yaw images | no |
| `box_opt`, `identity` | fail: 0.102 | fail: 91% -> 90%; 168 | fail | no |
| `comb_boxinit`, `identity` | fail: 0.118 | fail: 91% -> 41%; 240 | fail: `back_3`, `side_1` | no |
| `comb_proj_noexplore`, `identity` | fail: 0.088 | pass: 91% -> 99%; 92 | fail: `back_3` +10.7 cm | no |
| `pure_proj`, `identity` | fail: 0.154 | fail: 91% -> 41%; 391 | fail: five objects | no |

All static box objects as the official scorer sees them (`it000` -> `comb_proj`):

| [OFF] | `identity` | `noise_s0` | `later_start_a` |
|---|---|---|---|
| in-view position, m | 0.113 -> 0.116 | 0.134 -> 0.139 | 0.111 -> 0.107 |
| within 25 cm | 0.871 -> 0.859 | 0.875 -> 0.816 | 0.891 -> 0.903 |
| yaw mean, rad | 0.239 -> 0.180 | 0.398 -> 0.260 | 0.280 -> 0.280 |

Learned: see section 6.7. The near-range half of P2 rests mainly on `row_2`. The mask often prefers a
wrong prism to the true one (share of views preferring the true prism over `it000`'s fit, [ID]: `back_3`
2%, `side_2` 8%, `side_3` 12%, `row_6` 16%), which bounds what an overlap fit can do here. The recorded
recommendation: not into the solver now; no iteration JSON was written.

**Second and last round** ([round 2](mask-overlap-round2.md); pre-registered in `2cfb216`). Changes: A no
exploration; B footprint size taken from the box fit; C mask step only where the box fit is unsure. P1-P3
unchanged; added P4: official in-view position of static objects not worse by more than 5 mm on any variant.
Main configuration `abc`: P1 fails on all seven variants; P2 passes on `noise_s0` and `later_start_a` only;
P3 passes on `noise_s0` only; P4 passes on all seven (-2 to -7 mm). Not successful, not replicated.

- A: no effect. B: removes the `back_3` loss but turns `side_1` a quarter on `identity`, `noise_s1`,
  `noise_s2`, `loop` (post hoc: the height taken from a wrongly turned fit). C: skipped 2 of 897 boxed
  track-steps on `identity`; its thresholds were badly set and the idea is effectively untested.
- Checked on round-1 records: the slow-size penalty was **not** the cause of the `back_3` loss; the
  solver's box cost has two nearly equal footprints for that track.
- Run time, one run at a time [ID]: 6.1 s per image (round-1 main configuration 6.8 s) against a 0.56 s
  baseline step recorded under other conditions.
- P4 misses the `side_1` failure: that object is 3 of 200 official in-view samples [ID].

### 4.11 Not run

| Iteration | Declared criteria | State to fix before any run |
|---|---|---|
| `it010` | YA1-YA6, YR1-YR3 | parent `it000`, texts for 8 variants; strategies not implemented |
| `it040` | MA1-MA3, MR1 | same |
| `it050`, `it051` | GA1-GA3, GR1 | same |
| `it061` | KA1 (share -0.02), KA2, KA3, KA4 (flips +10 at most), KA5, KA6; KR1-KR3 | parent `it060` (rejected): rebase on `it001` with the baseline observation model; restate for 11 variants |
| `it021` | PA1-PA6, PR1-PR2 | dropped |

How 8-variant criteria read over 11 variants is fixed in [experiment plan](experiment-plan.md) s5.1.

## 5. Measured gaps in the baseline and their status

Baseline = `it001` [D11] unless tagged. "Sum" and mean-over-variants values without a document citation
are added from `experiments/results/it001_baseline_dev11.json`.

| Gap | Measurement | What is known | Status |
|---|---|---|---|
| False positives | [OFF] 13 (sum); [ALL] static 14, of which 12 in `loop`; static duplicates 7. [ID OFF]: 1 (`person_006`, 10.0 s) | `it030` brings official FP to 2 (the phantom); ghosts come from pairs of false boxes; `container_013` from one sliver | open |
| Phantom person | 60 extra-person images (sum) | two false boxes (traced); `it030` rejected, `it031` premise false | open, cause verified |
| Misses at snapshots | [OFF] in view 2959 of 2972 found; [ID] `back_1` at 8.5 s (first box, confidence 0.75, under the 0.8 single-box threshold) | | open, small |
| Misses between snapshots | [ALL] 105 of 18623 static instances (sum); [ID] 6 of 1633, five within the first 0.1 s | cold start; reporting rule needs 2 boxes or confidence 0.8 | partly diagnosed; open |
| Position (in view and static) | [OFF] mean 0.141, p95 0.385 m, 81% within 25 cm; [ALL] 0.120 / 0.363 m; boxed 0.135, remembered 0.103 m | edges are the main lever (c02); worst objects [ALL, mean of variants]: `row_5` 0.259, `row_6` 0.200, `back_3` 0.164, `row_1` 0.150, `row_3` 0.140 m | open |
| Bottom-edge dependence | `no_bottom_bias` [OFF] 0.223 m against `identity` 0.113 | fixed 5.5% assumption; `it022` rejected | open |
| Yaw | [OFF] mean 0.321, p95 1.419 rad; [ALL] share over 45 deg 0.182; 2702 wrong object-images; 142 flips | by object (sum): `row_5` 1535, `side_3` 342, `side_1` 300, `back_2` 232, `row_6` 203, `row_2` 90 | open; `it060` rejected |
| Person position | [OFF] in view mean 0.252 m (mean of variants), [ID] 0.232 m, 23 samples; [ALL, approximate] 0.242 m; [ID] 54 cm at 12.0 s | suspected undetected border cut (hypothesis); `it040` not run | open |
| Person memory | kept 84/84 out-of-view instants, contained 1.0, radius mean 3.09 m (mean of variants) | radius is large | adequate on containment; radius open |
| Person missing | 4 images (sum) | | small |
| Identity and memory | out-of-view static 1114/1114 kept; position mean 0.087 m; id switches 2 [OFF], 2 [ALL], on `noise_s3`, `noise_s4` | | small |
| Delay: discovery | mean 0.038 s (mean of variants); [ID] p95 0.2 s | recorded, not optimised | no requirement |
| Delay: compute | step p50 517 ms (mean of variants, recorded run); `identity` official run 95 s in that run; first session 62-69 s for 15 s | 99% of step time is fitting; profile dominated by prism projection | open, deferred |
| Distance to the object | [ALL, static] nearest-footprint distance: absolute mean / p95 0.117 / 0.341 m, signed +0.070 m (believed farther), 34.4% over by more than 10 cm ([it001 table](../experiments/results/it060_surface_distance_it001.md)) | bias is in the unsafe direction | open; tooling metric only |
| Yaw by range (assumed bands) | [ALL] within tolerance near 87%, mid 86%, far 74% ([D11](../experiments/results/it060_yaw_range.md)); [D8] 93 / 88 / 77% | near misses concentrate on `side_1` in D11 | open; tooling metric only |

## 6. The owner's ideas and what the evidence says

### 6.1 Yaw ambiguity for near-square boxes, and whether scoring should change

- The scorer already frees a quarter turn where the true footprint is square within 10%. Ground truth
  treats only `row_3` and `back_3` that way. `row_6` (1.36 x 1.15 m) and `side_3` (1.33 x 1.12 m) are not
  square by that rule, yet the pallet prior (1.08 x 1.08 m) gives the fit no preference.
- Their wrong-yaw cases are cost ties (section 4.6). With noise-free boxes on the actual path the
  quarter-turn cost gap is 0.40 for `row_6` (optimistic chance of a right pick 67%) and 1.92 for `side_3`
  (84%). Invented views show a 90 deg or wider arc around a diagonal would give a gap of 4 to 6;
  `row_6` sees about 2 deg of bearing change.
- Reporting `yaw: null` was tested offline: 7-10% of the withheld estimates were wrong, against 14%
  overall. It helps only a consumer who counts a wrong quarter turn as several times (about nine here)
  worse than no yaw. No iteration was drafted.
- **Scoring:** the official scorer and ground truth were not changed, and no experiment evaluates a
  changed official rule. The only addition is the range-banded metric, recommended next to the official
  one, not instead of it. Open oddity: `row_6`'s detections fit slightly better with its two sides
  swapped; asset outline or ground-truth orientation, undecided.

### 6.2 More than two yaw options

A full sweep [ID] found more than two minima at 47% of instants, but the truth was among the best 1 / 2 /
3 / 4 at 77 / 97 / 98 / 98% (22.5 deg) and 78 / 99 / 100 / 100% (45 deg). The quarter-turn pair held
exactly one right candidate on all 1057 object-images. K = 2 is enough; what is missing is evidence to
choose. `it061` (K = 2) is drafted and not run.

### 6.3 Silhouette or mask IoU fitting

- As a **selector** between fitted candidates it fails (S1: 30% / 41%), also on six more variants.
- As an added **contour loss** it worsens position (F1, F2), except on the unhidden `row_2`.
- As **mask overlap combined with the box cost, over past views** it helps yaw on all three variants and
  position by 0.7 to 1.3 cm [P6], short of 2 cm, and damages some object on each.
- Overlap alone, without box edges, is far worse (0.154 m, 391 wrong).

### 6.4 Removing occluder pixels

- In the image score it raises the bad-set share 30% -> 53% (predicted) -> 94% (true), almost all through
  `row_5`; the good set barely improves (41% -> 36%). Predicted don't-care covers 73-93% of truly covered
  pixels at 75-97% precision.
- Image-free inside the box fit (C1): better than the current cost as a chooser on two of three variants,
  `row_5` position better on all three.
- Online (`it060`): `row_5` better on average, other objects worse, run time up; rejected. True occluders
  offline (C1t) were **not** better (`side_3` 0.058 -> 0.154 m).
- In the mask fit, predicted occluders are removed from the scored area; that ingredient was not ablated.

### 6.5 Closest-point distance against centre distance

| [D8, ALL, static, `it000`] | absolute mean m | signed mean m |
|---|---|---|
| centre **position** error | 0.108 | - |
| **range** to the centre | 0.097 | +0.022 |
| **range** to the nearest footprint point | 0.109 | +0.057 |
| **position** of the nearest point | 0.167 | - |

The nearest point is not estimated better than the centre. Compared range with range, it is worse
(0.109 against 0.097 m). The source summary compares 0.109 with the 0.108 m position error (section 10).
It improves on `row_5`, `row_4`, `row_3` and is twice as bad on `side_3`. In view at official instants it
is overestimated by more than 10 cm in 36% of cases; on `no_bottom_bias` the signed bias flips to
-0.134 m. With `it060` [D11] the nearest distance barely changes (0.117 -> 0.114 m) and the nearest
point's position gets worse (0.175 -> 0.189 m). The required output remains the centre.

### 6.6 Distance-dependent yaw tolerance

Assumed bands, fixed before computing. [D8, `it000`]: near 93%, mid 88%, far 77%. `row_5`, two thirds of
wrong-yaw images, never comes closer than 8.1 m. Only `row_2`, `side_1`, `side_2` come within 4 m, so the
near band is weakly supported. Yaw lock (right within 10 deg through the closest approach): 54 of 71
approaches [D8]; 74 -> 70 of 98 from `it001` to `it060` [D11]. `it060`'s gain is far away (74% -> 80%),
mid gets worse (86% -> 83%), near is unchanged. If only near yaw mattered, border handling would rank
above `row_5`. No iteration's criteria use this metric.

### 6.7 The mask-overlap optimisation design

Design: segmentation seeded from the method's projected previous estimate; IoU over up to 8 informative
views; confidence weighting and gating; confidence-driven exploration (narrow / normal / wide); slow
size and time priors; gradient-free multi-start search.

| Ingredient | Evidence |
|---|---|
| Overlap term | helps: against the same search without a mask, [P6] 0.102 -> 0.088 m, wrong yaw 168 -> 92 [ID] |
| Combination with box edges | necessary: overlap alone 0.154 m / 391 |
| Projected segmentation start | helps: box start gives 0.118 m / 240; `side_1` turned for most of the run |
| Confidence gate | hardly acts: off on 23 of 848 steps [ID], 10 and 0 elsewhere; does not protect misleading masks (`back_3`) |
| Exploration modes | no effect; the widening branch fired on only 6, 3 and 2 steps of mature tracks, so that half is barely tested |
| Time priors and search without a mask (`box_opt`) | slightly harmful over all objects (0.095 -> 0.104 m), mostly `back_3` and yaw of `row_5`, `row_2` |
| Slow-size penalty | thought in round 1 to cause the `back_3` loss; round 2 does not support that (dropping it alone leaves +8.8 cm and costs yaw, [ID]) |
| Size taken from the box fit (round 2) | removes the `back_3` loss, breaks `side_1`, weakens the yaw gain |
| Mask step only where unsure (round 2) | with the declared thresholds it almost never skips; no saving |
| Run time | 6.0 to 11.4 s per image in round 1 (loaded machine); 4.4 to 7.0 s in round 2 |

Next step: none for this method. Round 2 was the last round; the recommendation is not to use it in the final
solver. Ideas it leaves untested: length and width from the box fit with the height fitted, a better
segmenter or better shapes.

### 6.8 Projecting the previous estimate into the new view

- For the box fit the baseline already does this: the previous estimate is a start and wins 99% of fits
  for older tracks (78% young). "A projected estimate would be a much better start" was therefore wrong.
- As a **segmentation seed** it is new and helps: mean mask IoU 0.799 -> 0.829, 0.792 -> 0.820,
  0.804 -> 0.826; mostly `row_6` (median 0.59 -> 0.82 [ID]); `back_2` slightly worse. Used on 90-93% of
  non-first views.
- Self-confirmation: with a wrong previous estimate the projected start does not pull the mask towards it
  more than the box start does. The test has little power for yaw, and one small cell (wrong position on
  `later_start_a`, 23 views) is worse.

### 6.9 Smoothing and trust in history

- A plain Kalman filter on yaw was judged a poor fit (two-peaked answer; the fit already uses the whole
  history). This is an argument, not a test.
- Switch margin 0 and 3 do not help (section 4.5).
- In `loop`, `row_5` stays wrong for the whole return pass: history locks in early errors.
- Recent boxes favour the right orientation by more than 2 on only 17% of wrong images (almost all
  `row_5`), and favour the wrong one on 37%.
- `comb_proj` turns right yaws wrong far less often within 10 boxed views (10/498 against 40/458 [ID]),
  but recovers wrong ones less often on two variants (29% against 44%, 18% against 18%, 24% against 35%),
  and has long cases (`row_5` yaw wrong 105 images on `later_start_a`, `it000` 63; `back_3` position 102
  images on `noise_s0`, `it000` 10).
- Evidence-with-hysteresis (`it010`, `it061`) has not been run. Confidence weighting of boxes (`it021`)
  was dropped untested.

## 7. Hypotheses and claims that turned out wrong

| Claim or expectation | What was found | Source |
|---|---|---|
| A missing bottom-edge correction hurts person localisation | adding it creates a -0.21 m radial bias | [findings](findings.md) s7 |
| 100 ms per step is the requirement | our own assumption from the 10 Hz camera | same |
| Latency grows with recording length | not seen within 15 s | same |
| Input false boxes and misses leave a large output margin | the world model absorbs most of them | same |
| A projected previous estimate would be a much better start | the baseline already warm-starts | same |
| Detected-minus-projected edge offsets are detector noise | not clean: occlusion and shape effects | same |
| Withheld boxes cost little, only on noise variants (c03) | large effect, clean variants too, plus duplicates | [phase 1](phase1-results.md) s6 |
| c03's gain shows more views help | 5% survives realistic edges: it was edge quality | [phase 2](phase2-results.md) s2 |
| Position stays at least 6 cm with perfect inputs | 0.058 m, narrowly not | [phase 1](phase1-results.md) s6 |
| True edges leave yaw wrong only where silhouettes coincide | total falls 55%, but `side_3`, `side_1` get worse, `noise_s0` barely moves | same |
| Removing false boxes is harmless | static misses 64 -> 73 | same |
| Wrong yaw is a selection problem; margin 0 gives fewer wrong images | more wrong images; the cost prefers or ties the wrong turn | same |
| Margin 3 reduces flips | 104 -> 100 only | same |
| Removing the axis prior: small loss, gain on rotated objects | large loss, largest on a rotated object | same |
| G1 would choose the order | both branches fired | same |
| Three noise seeds describe the noise | spread 2 to 10 times wider with six | [phase 2](phase2-results.md) s7 |
| Three boxes delay the real person about one image | two typically, three with a dropped box | same |
| The false person boxes are near the real person | about 7 m away | same |
| `it020` helps `row_1`, most on `speed_1p5` | `row_1` is the biggest loser; the expected gain did not appear | same |
| An online shortfall estimate protects without harm | unstable, worse on all six seeds | same |
| C1's yaw gain is general | not replicated on two variants | [image](image-feasibility.md) s5 |
| C1t (true occluders) is an upper bound | it is not; `side_3` much worse | same |
| Nearest-surface distance is better estimated than the centre | it is not | [image](image-feasibility.md) s8 |
| `it060` improves `row_5` and leaves others | only on average; `side_3`, `row_6` worse; `row_5` flips 11 -> 20 | [it060](it060-results.md) s7 |
| Mask-overlap fitting meets its thresholds; exploration matters | no configuration passes; exploration shows no effect | [mask fit](mask-overlap-fit.md) s2, s4 |
| The slow-size penalty is what loses `back_3` | not supported: the box cost has two nearly equal footprints | [round 2](mask-overlap-round2.md) s1.1, s5 |
| Taking the size from the box fit is a safe fix | `side_1` turned on four of seven variants | [round 2](mask-overlap-round2.md) s6 |
| Running the mask step only where unsure cuts run time | with the declared thresholds nearly every box was unsure | [round 2](mask-overlap-round2.md) s7 |

## 8. Limitations of the evidence

- **One scene, one path, one real person.** All variants re-use `session_a` and are not independent;
  `loop` starts with `identity`. A gain seen on both is one observation.
- **Tuning data equals test data.** The baseline's constants and priors were tuned on this recording's
  ground truth by its author; our iterations were chosen after inspecting its failures. The detector
  noise model of c05 is estimated from and applied to the same recording.
- **Few objects carry effects.** `row_5` alone holds 68% [D8] or more than half (1535 of 2702 [D11]) of
  wrong-yaw images.
- **Weak hold-out.** `loop`'s return leg is `reversed`'s frame order and was inspected;
  `later_start_b` is a suffix of recordings in use. A final run there is a consistency check only.
- **Synthetic noise.** Independent drops and Gaussian jitter, no new false boxes, no correlated errors.
  `no_bottom_bias` assumes the solver's own 5.5%, so `it022`'s target is partly circular.
- **Idealised counterfactuals.** Ceilings use ground truth: `true_edges` gives hidden parts their full
  silhouette and overwrites the bottom-bias perturbation; `fill_missing` adds perfect static boxes;
  which boxes c05 restores also uses ground truth. They bound levers on this scene; they are not
  achievable results.
- **Offline replay is not closed loop.** Image studies and the mask fit reuse `it000`'s association,
  births and other tracks. Selector counterfactuals ("wrong images if the score chose") are not solver
  runs. The fit-cost minima are searched from ground-truth seeds.
- **Proxy ground truth for masks.** No true masks; projected prisms overstate loaded pallets and ignore
  arms, walls and untracked things. The clean rendering probably makes image results optimistic.
- **Range bands and tolerances are assumed.**
- **Samples.** Object-images without a box repeat the last estimate, so one decision can count over a
  hundred times. The person has 23 in-view and 7 out-of-view snapshot samples per variant of 15 s.
- **Untuned or bundled choices.** One parameter set in the mask fit; paired changes in `it012` and
  `it020`; no ablation of `it060`'s choices.
- **Run times** come from one shared 8-core machine with load averages that varied widely (2 to 60 in
  phase 2, up to about 95 during the image study); baseline timing differs between documents because the
  conditions differ. The `it060` rejection flips between six jobs and one.
- **Multiple comparisons.** About 15 iterations were planned on one scene; pre-declared criteria limit
  but do not remove chance findings.
- **Post-hoc analyses** (D1-D4, F1/F2 after S1-S6, final sizes, `it060` trace analysis) are explanations,
  not tests.

## 9. How to reproduce

From the repository root, Python 3.10+ (recorded runs: 3.13.13, numpy 2.2.6, scipy 1.15.3). Unset any
`PYTHONPATH` from your shell. Raw outputs are git-ignored. **Do not pass `--include-held-out` before gate
G3.**

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONDONTWRITEBYTECODE=1; unset PYTHONPATH

# baseline and official score
python baseline/solve.py session_a/input baseline_a.jsonl
python tools/score_session.py session_a baseline_a.jsonl results_baseline_a

# exploration (session 0)
pip install -r analysis/requirements.txt
sh analysis/exploration/run_all.sh

# tests
python -m unittest discover -s benchmark/tests
python -m unittest discover -s experiments/tests
python -m unittest discover -s solver/tests
REPRO_FULL=1 REPRO_JOBS=6 python -m unittest discover -s solver/tests -v   # full byte identity

# variants baseline (--name keeps the committed results/baseline untouched)
python benchmark/run.py --jobs 6 --name repro_baseline
```

**A recorded iteration.** The runner refuses one that already has a result file. Check out, in a separate
worktree, the commit stored under `git.commit` in `experiments/results/<name>.json`, then:

```sh
python experiments/run_iteration.py experiments/iterations/<name>.json --jobs 6
python experiments/compare.py <name> --out /tmp/<name>.compare.md
```

| Run | Commit | Run | Commit |
|---|---|---|---|
| `it000` | `1291b2f` | `it001` | `fec87a6` |
| `c01` | `7d46ac3` | `c05` | `be214a0` |
| `c02` | `7ec07cd` | `it030` | `b345158` |
| `c03` | `250ae92` | `it031` | `6ec17c1` |
| `c04` | `5a2d97a` | `it020` | `bdd0a23` |
| `it011a` | `72a99ba` | `it022` | `4167621` |
| `it011b` | `27bad72` | `it060` | `248dbde` |
| `it012` | `02aea76` | | |

**Diagnostics and studies** (`RUNS=experiments/runs`; they need the recorded run folders):

```sh
python experiments/fit_cost.py $RUNS/it000_baseline_refactor --jobs 6 --json /tmp/fit.json --out /tmp/fit.md
# for ceiling runs add: --objects side_3 side_1   (c02)   or --objects side_3   (c04)

python experiments/repeat_step_time.py $RUNS/it060_obs_predicted_occlusion it001_baseline_dev11 --jobs 6 --tag <new tag>

pip install -r experiments/image_feasibility/requirements.txt
```

The image-feasibility command list is in [image feasibility](image-feasibility.md) s12, the `it060` extra
metrics in [it060](it060-results.md) s10, and the mask fit in [mask fit](mask-overlap-fit.md) s12 and
[round 2](mask-overlap-round2.md) s11. Several
of these scripts write into `experiments/results/`; run them in a scratch worktree so committed results
are not overwritten. The viewer: `python viewer/server.py --inputs experiments/runs/<name>/sessions
--outputs experiments/runs/<name>/viewer`.

## 10. Disagreements between sources and numbers not traced

| Item | Detail |
|---|---|
| Second timing of the first session | "62 s and 69 s" appears in [findings](findings.md) and [evidence notes](evidence/notes.md); the committed `evidence/outputs/baseline_time.txt` holds only 62.10 s. 69 s is **not traceable** to an output |
| "Best seen" switch rule | [image feasibility](image-feasibility.md) s4 calls S6 with delta 1 the best (161 against 159 wrong images; without `row_5` 43 against 59). The committed diagnostics show delta 2 lower on all objects (154); delta 1 is best only without `row_5`. Both thresholds were chosen after seeing data |
| Nearest distance against centre | s2 and s8 of the same document and #9 set 0.109 (range to nearest point) beside 0.108 (centre position error). The like-for-like centre range error in the table is 0.097 |
| Three-seed spread of official position | 0.015 m in [experiment plan](experiment-plan.md) s2, 0.014 m in [phase 2](phase2-results.md) s1 (unrounded 0.0144) |
| `loop` official yaw mean | 0.251 rad in [variants](variants.md), 0.252 in the compare files (0.2515): rounding |
| Wrong-yaw counts for one run | `it000` `identity`: 158 over all objects (scorer-side metrics), 100 + 32 + 10 + 16 on four objects in the fit-cost table (`row_5` 100 against 99 elsewhere; tracks assigned by detection labels), 159 of 1057 in the image study. Totals 1521 (fit cost) against 1512 for the same objects (scorer) |
| `row_5` offline position | the `it060` definition quotes 0.214 -> 0.137 m (`it000` -> C1); the study's table 0.215 -> 0.137 (cheaper box candidate -> C1) |
| `container_013` | "unmatched static prediction" in [findings](findings.md); the all-images metrics of `identity` count it as a duplicate (duplicates 1, false positives 0) |
| Definition status fields | `it000`, `c01`-`c04`, `it011a`, `it011b`, `it012` have run but still read `status: ready`, `decision: null`; `c05` is `done` with `null`. Their verdicts live in the compare files and phase 1 report |
| Stale cross-references | [image feasibility](image-feasibility.md) s10 speaks of `it020` / `it022` as still open alternatives; both had been run in phase 2 (parallel branches) |
| Selector counterfactual beyond `identity` | the statement that any score alone gives more wrong images than `it000` is for `identity`. Pooled over the six other variants, S5 gives fewer (999 against 1131), but more without `row_5` (826 against 387) |
| Numbers only in prose | several figures (for example the 6.7-7.4 m phantom distance, the `it022` final shortfall estimates, `it060`'s moved-edge counts and post-hoc cost shares, don't-care coverage) are quoted from the reports; they come from git-ignored traces and were not recomputed here |
