# GrabCut-refined boxes in the solver (it080)

Status: **the flag `box_refine` in `solver/flags.json`: on by default, and off by default with `--rt`,
by the owner's decisions of 2026-12-08, taken after the runs with their results known.** Its own pre-declared criteria are met, but the
recorded outcome is `rejected` (guardrail regressions block acceptance), and under rule R2 (2026-12-06,
section 2.1) it is not accepted even as an opt-in flag, nor a promotion candidate. The default overrides
both; see section 4.
`python solver/solve.py IN OUT --no-flag box_refine` uses the detection boxes as given. With
`--no-flag person_three_boxes --no-flag box_refine` the output is the baseline's, byte for byte.

Background: [box refinement experiment](box-refine.md) (which boxes are better), and the
[offline replay](box-refine-replay.md) (what the unchanged solver does with them). This page covers the
step into the solver and the iteration that measured it.

## 1. What changed

* `solver/worldmodel/box_refine.py`: before each world-model step, every pallet, container, case and drum
  box is replaced by its GrabCut refinement on the image of the same instant (`recording/images.jsonl`).
  Person boxes are not refined; they are used as occluders, as in the experiment. No tracking, no other
  image: causal.
* The experiment's method and constants, ported unchanged (`docs/box-refine.md` section 1). Checked: the
  solver's refined boxes equal the experiment's replay boxes on all 2512 static boxes of `identity`,
  `noise_s0` and `speed_1p5`, and it080's per-variant results equal the replay's `gc_all` arm.
* Settings: a new optional section `box_refine` (`enabled`, `classes`, the GrabCut and fallback constants,
  `workers`). It is absent from `solver/settings.json` (still the baseline) and absent means off, so every
  older iteration definition still validates and reproduces. The flag `box_refine` in `solver/flags.json`
  adds the section with it080's values (a flag may now add a settings section as well as set a seam;
  `settings.with_flags`). The boxes of one image are refined in `workers` = 4 threads; the result does
  not depend on it.
* `--flag box_refine` / `--no-flag box_refine`, like the other flags, in either mode. A flag may now give
  a separate real-time default (`default_rt`; `settings.is_default`): `box_refine` has `"default": true`,
  `"default_rt": false`, so `--rt` alone runs without refinement and `--rt --flag box_refine` with it.
* `requirements.txt` gains `opencv-python-headless==5.1.0.95`.
* Tests: `solver/tests/test_box_refine.py` (9); `solver/tests/test_flags.py` checks that the flag is
  exactly it080's settings and that all default flags off is the baseline program; the reproduction tests
  turn every default flag off.
* Not changed: `shrink` and every other parameter (the replay's tuned inset arm is not what ships).
  `experiments/rt_deadline.py` calls `WorldModel.step` directly and so runs without refinement.

## 2. it080 on the 11 dev variants

Definition `experiments/iterations/it080_box_refine_grabcut.json` (criteria = the replay's pre-declared
rule); comparison `experiments/results/it080_box_refine_grabcut.compare.md`. Parent it001 (detector boxes).

| | it001 | it080 |
|---|---|---|
| official position mean (GA1: at least 1 cm better) | 0.141 m | **0.127 m** |
| variants better (GA2: at least 8 of 11) | | **11 of 11** |
| identity (GA3: not worse than +5 mm) | 0.113 m | **0.111 m** |
| wrong-yaw share, all images (GA4: not worse than +0.02) | 0.182 | **0.156** |
| official recall (GA5: not worse than -0.01) | 0.995 | 0.994 |
| official position median | 0.105 m | 0.069 m |
| within 10 cm | 51% | 60% |
| official position p95 | 0.385 m | 0.410 m |
| **memory position mean** (objects out of view) | 0.087 m | **0.101 m** |
| **all-frames static missed / false / duplicate** (sum over 11) | 105 / 14 / 7 | **130 / 35 / 11** |
| official false positives (sum) | 13 | 15 |
| step time p50 | 517 ms | 638 ms |

**Acceptance met (GA1-GA5), no rejection criterion holds; `compare.py` flags guardrail regressions.**

* **In view, better.** Typical objects improve most (median -3.6 cm); wrong-yaw images fall (row_2,
  back_2 and row_5 lose most of theirs). Largest gain on `no_bottom_bias` (0.223 -> 0.178 m).
* **Memory worse, by 1.4 cm on the mean.** Remembered positions inherit the last in-view estimate; the
  objects that get worse in view (`row_1` on every variant, 0.04-0.17 -> 0.15-0.49 m; `back_3`, `row_3`
  on some) are near objects that leave the view, so they weigh on memory.
* **All-frames detection worse,** mostly on the noisiest seeds: `noise_s4` 15 -> 27 missed and
  0 -> 12 false static instances, `no_bottom_bias` 6 -> 11 and 0 -> 5; elsewhere +0 to +3. The baseline's
  seed spread on these is 7 (missed) and 1 (false), so `noise_s4` is beyond noise. Not investigated: a
  likely cause is a refined box that no longer overlaps its track's predicted box enough to associate, so
  a second track is born (association gates on box overlap).
* **Slower:** about +120 ms per step (GrabCut's cost grows with box size; the large near boxes dominate).
  Not a criterion here. With `--rt` it would drop the frame rate from 25 to 6 fps, so it is off by default
  there (section 2.2).

### 2.1 Under the repository's rule R2 (2026-12-06)

The run finished after R2 was written, so R2 applies (`docs/experiment-plan.md` 5.3; R2 arrived on `main`
while this branch was open). `compare.py` against it001, paired over the 11 variants:

* **Level 1 (opt-in flag): not accepted, significant harm.** One significant gain: `off_pos_mean`
  (11 of 11 better, sign p = 0.001). `af_pos_mean` and `af_yaw45_share` improve on the mean but not
  significantly. Significant harms: all-frames missed and false static instances (worse on 7 of 11,
  p = 0.016; `noise_s4` beyond its tolerance), memory position (worse on 9 of 11, interval above zero),
  and the object `row_1` (+11 cm, worse on 10 of 11).
* **Level 2 (default): not a candidate.** Objects beyond the limits: `row_1` position, `side_1` wrong-yaw
  images (+12.2); the pooled per-object position gain rests on `row_4` (without it, +5 mm) and the
  wrong-yaw gain on `row_5`; no real-time run.

So by the repository's current rules this change would ship as neither default nor flag. The owner kept
it on by default after seeing these results (2026-12-08); switching it off is one word in
`solver/flags.json`.

### 2.2 Frame rate with `--rt` (measured 2026-12-08)

Script `experiments/box_refine_rt_fps.py`, output `experiments/results/box_refine_rt_fps.md`. The 11 dev
variants at their official instants, one solver run at a time, each variant's two configurations back
to back; Apple arm64, 8 CPUs, machine otherwise lightly loaded (load about 2.5). Step time from the
trace, refinement included. A timing measurement, not an acceptance run.

| configuration | mean step | p50 | p95 | frame rate | steps within 100 ms |
|---|---|---|---|---|---|
| `--rt --no-flag box_refine` | 39 ms | 31 ms | 100 ms | **25.4 fps** | 95% |
| `--rt --flag box_refine` | 160 ms | 115 ms | 440 ms | **6.3 fps** | 42% |

* **Refinement makes the real-time mode about 4 times slower** (per variant 3.7-5.5 times): 5.1-8.1 fps
  instead of 19-33. It adds about 120 ms per step, three times the rest of the real-time step.
* The 10 Hz goal of `--rt` (`docs/rt-mode.md`) is met without refinement and missed with it: the p95
  step is 440 ms, and fewer than half of the steps finish within 100 ms.
* The cost is GrabCut on large near boxes (the largest ~10% of boxes take ~40% of the time, section 1);
  the four refinement threads share the CPUs with the four fit threads of `--rt`.
* **Decision (owner, 2026-12-08): off by default with `--rt`** (`"default_rt": false`). The measurement
  above was made while it was still on by default there; both configurations were named explicitly, so it
  holds unchanged.

## 3. Limits

* One scene: the 11 variants are perturbations of `session_a`, not independent evidence, and the method
  was developed on its images. No second recording exists.
* `row_1`'s loss (a near drum cut by the image corner) is in how the solver turns a cut box into a range,
  not in the boxes (`docs/box-refine.md` section 4).

## 4. Open decisions and next steps

1. **Default: decided.** Better in view, worse in memory and all-frames detection, slower. The owner kept
   it on by default (2026-12-08), knowing the R2 verdict, and off by default with `--rt` (frame rate).
   The harms below are therefore the next work.
2. If it stays on: find why association breaks on `noise_s4` (the trace of the run has the association
   matrices), and why `row_1` ranges badly from a cut box.
3. Speed: GrabCut on a downscaled crop for large boxes would cut most of the time, but changes the boxes,
   so it needs its own measurement. With `--rt` this decides whether refinement and real time can go
   together (section 2.2: 6 fps with it, 25 fps without).

## 5. Reproduction

```bash
python -m unittest discover -s solver/tests
python experiments/run_iteration.py experiments/iterations/it080_box_refine_grabcut.json --jobs 6
python experiments/compare.py it080_box_refine_grabcut --out experiments/results/it080_box_refine_grabcut.compare.md
```
