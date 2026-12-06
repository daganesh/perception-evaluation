# Rules revision R1: paired statistics, guardrail tolerances, and the earlier iterations re-judged

Date: 2026-12-05. Evaluation tooling and documents only: no change to `solver/`, `baseline/`, inputs,
schema or the scorer, no run of any solver, no held-out variant. Everything here is computed from the
committed result files in `experiments/results/`.

**This is a rule change made after seeing results**, on the owner's decision. The rules are in the
[experiment plan](experiment-plan.md), section 5.2. Every verdict below under R1 is **post hoc**: a
re-judgement under changed rules, not a pre-registered pass. The pre-registered verdicts are unchanged
and `compare.py` still computes them.

## 0. Summary

**Superseded in part (2026-12-06).** The owner's rule R2 separates "accepted as a flag" from "promoted to
default" and judges every variant on the same primary metrics: see [flags and combinations](flags-and-combinations.md).
The R1 verdicts below are still computed. The `<name>.r1.md` files now carry all three readings.

| Iteration | Pre-registered verdict (decision) | R1 verdict (post hoc) | What changed the verdict | What still argues against it |
|---|---|---|---|---|
| `it020` view-quality sigmas | inconclusive | **inconclusive** | nothing | no consistent gain; `row_1` 17 cm and `side_3` 20 wrong-yaw images systematically worse; three guardrails systematically worse, id switches on three seeds |
| `it022` online bottom shortfall | meets rejection (rejected) | **inconclusive** | PR1's 1.5 cm is inside the six-seed range (4.8 cm), so it no longer fires | worse on all six seeds (+1.5 cm all images, +1.8 cm official); `back_2` worse on 10 of 11 variants; its own targets PA1 and PA7 fail |
| `it030` person after three boxes | meets rejection (rejected) | **meets rejection** | nothing | DR1: `noise_s0` +3 images; the real person later on all 11 variants |
| `it031` suppress near tracked | inconclusive | **inconclusive** | nothing | no effect at all (byte-identical output) |
| `it060` predicted occlusion | meets rejection on run time (rejected) | **meets revised acceptance criteria, no guardrail breach** | run time not applied (not a real-time run); OA2 read as a consistent gain; OA4, OA5 and the guardrails read against the seed range | the yaw gain is not distinguishable from seed swings; both gains rest on `row_5`; `side_3` and `row_6` worse in yaw; two official duplicates; more in section 4 |

Nothing is adopted by this page. The parent is still `it001` and `solver/settings.json` is unchanged.
Whether `it060` becomes the parent is the owner's decision (gate G2), and plan section 6 still says a
gain from one object needs generated scenes first.

Two choices in R1 decide `it060`'s verdict, and both were made with its results known (section 5):
requiring **one** consistent gain rather than all pre-registered effects, and **adding** false positives
and duplicates in the guardrails. With either choice reversed, `it060` is not accepted. The owner has since
confirmed the first (one gain is enough); the second is still open (section 7).

## 1. What was wrong with the rules, measured

| Problem | Measurement |
|---|---|
| Thresholds finer than the noise | wrong-yaw share over the six seeds of `it001`: 0.132 to 0.359 (range 0.228); thresholds 0.01 to 0.03. Position, all images: range 0.058 m; thresholds 5 mm to 1.5 cm. `it060` OA2: -4.9 mm against -5 mm |
| Zero-tolerance guardrails | `it060`, `identity` and `loop`: static false positives 0 -> 1 and 12 -> 13, duplicates 1 -> 0 and 1 -> 0. The same single image, relabelled |
| "No object worse on any variant" | 132 object-variant pairs each against 10 images or 5 cm; the six-seed range of one object is up to 84 images (`back_2`) or 39 cm (`row_1`). `it060` `side_3`: -56 (`s4`) to +64 (`s1`) |
| Run time | `it060` OR3: +609 ms with six jobs, +412 ms with one; limit +500 ms |

## 2. The statistics added to `compare.py`

`experiments/paired.py` (standard library only, deterministic) and `experiments/revised_rules.py`.
`python experiments/compare.py <name>` now prints both verdicts and a section "Revised rules R1" with:

- **per variant**, for ten headline metrics, over all variants and over the noise seeds: mean and median
  paired difference, variants better / worse / equal, exact two-sided sign test, 95% bootstrap interval
  of the mean (10 000 resamples of whole variants, fixed seed);
- **per object and variant**, for wrong-yaw images and position: the same per object over its variants,
  the pooled mean over all pairs with an interval that resamples whole variants, and the pooled mean
  with each object left out;
- each criterion under both readings, the guardrails with their tolerances, and a list of what still
  argues against the iteration.

A **consistent gain** needs the sign test (p < 0.05) and an interval that excludes zero. A **systematic
harm** needs either. The rules, the tolerance of every guardrail and the reason for each are in plan
section 5.2. Tests: `experiments/tests/test_paired.py` (37 tests: exact p-values, ties, direction,
determinism, cluster resampling, each kind of criterion, each guardrail case, real-time handling, both
verdicts on the five recorded iterations).

Limits of these statistics: 11 variants of one scene, not independent (`loop` contains `identity`'s
path; the seeds share every image). With all 11 variants differing a sign test needs 10 against 1 to reach
p < 0.05 (9 against 2 gives 0.065); ties are dropped, so 9 against 1 or 6 against 0 also reach it; over the 6
seeds only 6 against 0 does. They say whether a change is consistent across these variants,
not whether it holds elsewhere.

## 3. Re-judgement: `it020`, `it022`, `it030`, `it031`

Full output: `experiments/results/<name>.r1.md` and `.r1.json`. Differences are iteration - `it001`.

### it020 (view quality): inconclusive -> inconclusive

| Criterion | Pre-registered | R1 | Values |
|---|---|---|---|
| PA1 official position | fails (-8 mm against -1 cm) | no consistent gain | better on 8, worse on 3 (p = 0.23); interval -12 .. -3 mm |
| PA2 all-images position on 9 of 11 | fails (3 of 11) | unchanged | all-images mean +0.5 mm, worse on 8 |
| PA3 no seed worse | fails (`s0` +7 mm) | holds | worst seed +7 mm against a range of 58 mm; seed mean -7 mm |
| PA5 no object worse | fails | **fails** | `row_1` position +17 cm, worse on 10 of 11 (p = 0.012); `side_3` +20 wrong-yaw images, worse on 10 of 11 |
| guardrails | regressions | **breach** | official spurious +1 on 7 variants; all-images spurious +15; out-of-view position +2.4 cm, worse on 10; id switches +2 on `s0`, `s3`, `s5` |

R1 relaxes PA3 and nothing else matters: the harm to `row_1` and to memory is systematic. The interval of
PA1 alone would call the official gain real; the sign test does not, which is why a gain needs both.

### it022 (online shortfall): rejected -> inconclusive

| Criterion | Pre-registered | R1 | Values |
|---|---|---|---|
| PA1 the ten others within 5 mm | fails (+13 mm) | unchanged, fails | |
| PA3 no seed worse | fails | **fails** | worse on all 6 seeds, seed mean +15 mm (limit 0) |
| PA5 no object worse | fails | holds | 15 pairs beyond the limit on one variant; no object beyond 5 cm on its mean |
| PA7 `no_bottom_bias` <= 0.15 m | fails (0.192) | unchanged, fails | |
| PR1 any variant worse by 1.5 cm | **fires** (`s0`, `s1`, `s2`, `s5`) | does not fire | worst +30 mm (`s2`); six-seed range 48 mm |

"Rejected" becomes "inconclusive" only because a single variant's +3 cm is inside what the seed alone
does to the baseline. The effect is the same: not accepted. The paired statistics add evidence against
it that the old rules did not state: official position is worse on 9 of 11 variants and on **all six
seeds** (+1.8 cm, p = 0.031, the only arrangement of six seeds that reaches significance), and `back_2`
is worse on 10 of 11 variants (+1.9 cm, under the 5 cm limit, so not blocking).

### it030 (person after three boxes): rejected -> rejected

DR1 still fires: `noise_s0` 0 -> 3 missing images, beyond both its threshold (3) and the seed range (2).
DA2 still fails on the same variant. The guardrail on missing person images is a systematic breach
(worse on 11 of 11, +2 on the mean), although no single variant exceeds its new tolerance of 5 images.
The extra-person images fall 60 -> 0 as before.

### it031 (suppress near tracked): inconclusive -> inconclusive

Every submission is byte-identical to `it001`'s, so every paired difference is zero. DA1 fails as before.

## 4. Re-judgement: `it060` (predicted occlusion)

Pre-registered: meets rejection criteria (OR3, run time); acceptance not met either (OA1, OA2, OA4, OA5
fail; guardrail regressions). **R1, post hoc: meets revised acceptance criteria, no guardrail breach.**

| Criterion | Pre-registered | R1 | Values under R1 |
|---|---|---|---|
| OA1 wrong-yaw share -0.03 | fails (-0.019) | **no consistent gain**; not worse | better on 7, worse on 3, equal on 1 (p = 0.34); interval -0.049 .. +0.011 |
| OA2 all-images position -5 mm | fails (-4.9 mm) | **consistent gain** | better on 10, worse on 1 (p = 0.012); interval -8.3 .. -2.3 mm |
| OA3 official position not worse by 5 mm | holds | unchanged | -3.9 mm |
| OA4 no seed worse by 0.01 in wrong-yaw share | fails (`s1` +0.048, `s5` +0.064) | holds | worst +0.064 against a six-seed range of 0.228; seed mean -0.007 |
| OA5 no object worse | fails (8 pairs) | holds | no object systematically worse beyond 10 images or 5 cm; the 8 pairs are listed below |
| OR1, OR2 | do not fire | unchanged | |
| OR3 step time +500 ms | **fires** | not applicable | not a real-time run |
| guardrails | regression | no breach | official spurious +1 on `later_start_a` and `noise_s5` (tolerance 1); all-images spurious +1 in sum, +2 on `later_start_a` (tolerance 5) |

### What R1 says in its favour

- **Position, all images**: -4.9 mm on the mean (4%), better on 10 of 11 variants. Dropping any one
  variant leaves 9 against 1 or 10 against 0 (p <= 0.021), so `loop` repeating `identity` does not make it.
- Official position p95: better on all 11 (-2.6 cm). Longest wrong-yaw episode: shorter on 6, longer on
  none (-28 images on the mean). Out-of-view position better on all 11.

### What still argues against it

1. **The yaw gain is not established.** Wrong-yaw share: 7 better, 3 worse (`later_start_a`, `s1`, `s5`),
   p = 0.34, interval includes zero. On the six seeds alone: -0.007, 4 better, 2 worse. The pre-registered
   -0.03 was not reached either. `it060` was drafted as a yaw fix.
2. **Both gains rest on `row_5`.** Wrong-yaw images, pooled over 131 object-variant pairs: -2.7; without
   `row_5` **+1.5** (interval -0.6 .. +4.0). Position: -4.5 mm pooled; without `row_5` -1.5 mm (interval
   -3.4 .. +0.6 mm). `row_5` is the only object better in yaw on the mean (-49 images; better on 6
   variants, unchanged on 5). One object behind one drum: plan section 6 asks for generated scenes
   before accepting this.
3. **`side_3` is worse in yaw**: +10.6 images on the mean (342 -> 459 in sum), worse on 7 variants,
   better on 3. Over the 10-image limit on the mean; it does not block only because neither test calls
   it systematic (p = 0.34; interval -7.5 .. +27.8). That is an absence of evidence from 11 noisy pairs,
   not evidence of no harm. Largest: `s1` +64, `s5` +49, `no_bottom_bias` +37, `s3` +21; `s4` -56.
4. **`row_6` swings**: better on 7 variants and worse on 2, but those two are +74 (`s5`) and +39
   (`later_start_a`), so its mean is +4.4 images. The offline study had predicted `row_6` worse on
   `later_start_a`.
5. **The gain is weak on the noise seeds**, the only replicated unit: all-images position better on 5,
   worse on 1 (p = 0.22); official position 4 against 2.
6. **Official position mean** alone would not pass: better on 9, worse on 2 (p = 0.065).
7. **Spurious predictions**: two official duplicates where the baseline has none on any variant
   (`later_start_a`, `noise_s5`), each within the one-event tolerance.
8. `back_2` position is worse by 4 mm on the mean with an interval that excludes zero (under the limit);
   `row_3` worse on 7 variants (+6 mm).
9. **Run time was not judged.** The median step is about 2.3 times the baseline's
   ([it060 results](it060-results.md), section 5). R1 sets that aside for a run without real-time mode;
   it does not say the cost is acceptable. A run with `--rt` would be judged on it.
10. From the [it060 results](it060-results.md), unchanged by R1: the mid range (4 to 8 m) got worse in
    yaw, nearest-point position got worse for `row_6` and `back_3`, and no ablation explains `side_3`.

The 8 object-variant pairs beyond the old limit on one variant: `side_3` yaw on `s1`, `s3`, `s5`,
`no_bottom_bias`; `row_6` yaw on `later_start_a`, `s5`; `back_2` yaw on `s4`; `row_3` position on `s1`.

## 5. Did a choice in R1 decide `it060`? Yes, two did

The tolerances were taken from the baseline's six-seed range and from two floors (plan section 5.2),
not from `it060`'s margins, and where `it060` passes a tolerance it does so with room (+0.064 against
0.228; +2 images against 5; a 10-against-1 sign test). But R1 was written knowing `it060`'s numbers, and
two structural choices decide its verdict:

| Choice in R1 | Alternative | `it060` under the alternative |
|---|---|---|
| at least one gain criterion shows a consistent gain, none is worse | every gain criterion must show a consistent gain | inconclusive (OA1, yaw) |
| false positives and duplicates are added, floor 5 object-images | kept apart, floor 1 | acceptance met but guardrail breach: all-images false positives +1 on four variants and better on none; the interval excludes zero (the sign test does not, p = 0.125). Two of the four are the relabelled image |
| a gain needs the sign test and the interval | the interval alone | unchanged for `it060`; `it020` PA1 would then count as a gain (it still fails PA2, PA5 and the guardrails) |

So the honest reading is: under R1 as written `it060` passes; its position gain is consistent but small
and carried by one object, its yaw gain is not shown, and a stricter but equally defensible R1 would
leave it inconclusive.

## 6. The mask-overlap fit

Not re-judged, and R1 cannot judge it: it is an offline replay on three variants, not an iteration, with
no guardrail metrics and its own success definition (P1 to P3, [mask-overlap fit](mask-overlap-fit.md)),
which stays not met. With three variants a sign test cannot go below p = 0.25. For a verdict under R1 it
would have to run as an iteration on the 11 development variants with criteria fixed before the run;
that run would be the first one for which R1 is pre-registered.

Descriptive paired numbers for `comb_proj` against `it000` (`experiments/mask_fit/paired_objects.py`,
`experiments/results/mask_fit_paired_r1.md`; 26 object-variant pairs, box-shaped objects only):

| | pooled mean | pairs better / worse / equal | objects better / worse on the mean |
|---|---|---|---|
| wrong-yaw object-images | -7.4 | 10 / 3 / 13 | 5 (`side_3` on all three variants, `row_6`, `back_2`, `row_2`, `side_1`) / 1 (`row_5`) |
| position mean | -0.5 mm | 17 / 9 / 0 | 7 / 2 (`back_3` +7.7 cm, on all three variants; `row_5`) |

Unlike `it060`, the yaw gain is spread over several objects and `row_5` is the one that gets worse. The
position gain is nil over all objects because of `back_3`, as the original report says. These are three
variants; nothing here is a test.

## 7. For the owner

| Item | State |
|---|---|
| Recorded decisions (`decision` in each definition) | unchanged: they record the pre-registered outcome. An R1 decision, if taken, should be recorded as post hoc |
| `it060` | R1 post hoc: meets revised criteria. Open before adopting: single-object dependence (plan section 6), `side_3`, the unjudged run time |
| `it022` | "inconclusive" under R1 instead of "rejected"; no practical difference |
| One consistent gain is enough (section 5, first choice) | **confirmed by the owner on 2026-12-05**, after this re-judgement was reported, so the confirmation is post hoc too |
| False positives and duplicates added in the guardrails (section 5, second choice) | made here; confirm or reverse. Reversing it leaves `it060` blocked by a guardrail |
| Floors of the guardrail tolerances (1 event, 5 object-images) | judgements, not measurements; confirm |
| Real-time flag | `revised_rules.real_time()` guesses where the record will carry it; align once the `--rt` session lands |
| First pre-registered use of R1 | the next iteration run after 2026-12-05 |

## 8. Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m unittest discover -s experiments/tests -v            # 59 tests
for n in it020_obs_view_quality it022_obs_online_bottom_shortfall it030_report_person_three_boxes \
         it031_person_suppress_near_tracked it060_obs_predicted_occlusion; do
  .venv/bin/python experiments/compare.py $n --out experiments/results/$n.r1.md --json experiments/results/$n.r1.json
done
.venv/bin/python experiments/mask_fit/paired_objects.py --out experiments/results/mask_fit_paired_r1.md \
    --json experiments/results/mask_fit_paired_r1.json
```

No solver was run: the committed result files hold every per-variant metric and per-object record
needed. The earlier `<name>.compare.md` files are left as they were written.
