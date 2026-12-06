# Can the bottom-edge shortfall be identified from the data? An offline profile

Offline diagnostic on the recorded `it001_baseline_dev11` run. No solver change. Code:
`experiments/shortfall_profile/`. Parameters: `experiments/shortfall_profile/params.json`.
Evaluation tooling only: the analysis reads ground truth; nothing here is imported by `solver/`.
Held-out variants are not built, run or read.

## 1. Pre-declared method, grid, tolerance and decision rule (committed before any measurement)

### 1.1 Question

`solver/settings.json` holds `shrink[3] = 0.055`: the detector's bottom edge is assumed to sit 5.5% of
the box height inside the silhouette. Removing that shortfall from the detections (`no_bottom_bias`)
raises the position error from 0.113 to 0.223 m. `it022` estimated the shortfall online from per-box
residuals against fits that already used the estimate; it ended between 0.036 and 0.086 on the same
detector ([phase 2](phase2-results.md), section 6). The question here is narrower and comes first:
**does the solver's own cost, minimised over everything else, have a minimum near the true shortfall
at all**, on the unchanged detector and on the one without the shortfall?

### 1.2 The profile

For a value `s` of the shortfall and a static track with its stored boxes:

* the cost is the solver's own, captured from `StaticTrack.fit` as in `experiments/fit_cost.py`
  (soft-l1 box edges over the stored boxes with the run's sigmas and occlusion flags, size priors,
  axis pull), with the predicted bottom edge moved up by `s` of the predicted box height instead of
  0.055. The other three entries of `shrink` stay 0;
* `c(track, s)` is its minimum over the track's whole parameter vector (position, yaw, length, width,
  height; position, diameter, height for a drum) within the solver's bounds, `s` held fixed;
* the profile is `C(s) = sum over tracks of c(track, s)`.

Tracks, boxes, their order, the occlusion flags, births and merges are those of the recorded run,
rebuilt from its trace with `fit_cost.replay` (so they are the baseline's, decided with 0.055; a
solver that changed `s` could also change association, which this replay does not show). A track
enters the sum if it is confirmed and holds at least 3 boxes at that time. No ground truth is used to
choose tracks, boxes or starts: the profile is something a solver could compute.

**Minimisation.** `scipy.optimize.least_squares`, `max_nfev` 200, from every one of: the recorded
solver estimate at that time; for boxes, that estimate turned a quarter; the minimiser found at the
neighbouring grid value; the minimiser found at the same grid value at the previous time. The grid is
swept outwards from the value nearest 0.055 and then inwards from both ends (two sweeps), so that a
lower minimum found at one value is offered to its neighbours. The lowest cost reached is kept. The
share of fits that did not converge is reported.

**Grid** (fixed): `s` = -0.03, -0.02, ..., 0.10 (14 values). It extends below 0 so that a minimum at
the truth of `no_bottom_bias` (about 0) can be bracketed.

**Causal times** (fixed): after the image at 10%, 20%, ..., 100% of each variant's images (image index
`ceil(f * N) - 1`); only boxes stored up to then, and the solver's estimate of then.

**Estimate and sharpness** from a profile:

* `s_hat`: the vertex of the parabola through the lowest grid value and its two neighbours. If the
  lowest value is at an end of the grid the minimum is **not bracketed** and `s_hat` is that end.
* curvature `k` = second difference of the cost at the lowest grid value divided by 0.01^2; half-width
  `w = 1 / sqrt(k)` (the change of `s` that raises the cost by 0.5, one sigma if the cost were a
  correct log-likelihood; it is not, the edge sigmas are the solver's assumptions);
* `depth`: the smaller of `C(s_min - 0.02) - C(s_min)` and `C(s_min + 0.02) - C(s_min)` on the grid
  (the solver's own selection margin between minima is 1.0, for scale).

### 1.3 Configurations

| Name | Boxes | Height prior | Times | Role |
|---|---|---|---|---|
| `all_boxes` | every stored box, flagged edges one-sided as in the solver | yes | all ten | **primary: the decision is taken on it** |
| `clean_boxes` | only boxes with no flagged edge and no edge within 3 px of the image border (the `it022` definition without its projection test); tracks with at least 3 such boxes | yes | 50%, 100% | do cut or occluded boxes need excluding? |
| `no_height_prior` | every stored box | the height term of the size prior removed (height free in the solver's bounds) | 50%, 100% | does the minimum rest on the height priors, which were tuned on this scene with 0.055? |

### 1.4 Truth, per variant (ground truth, analysis only)

For every stored box whose detection label is the object the track mostly shows, the true prism
(ground-truth pose and size) is projected at that image without any shortfall. The box is used if it
is clean (1.3) and the true projection lies at least 1 px inside the image on all four sides. Its
shortfall is `(true bottom - box bottom) / (true bottom - true top)`. **Truth `T` of a variant = the
median over these boxes**, also given for drums and for box-shaped classes separately. Expected from
earlier work, not used in the decision: about 0.051 on the unchanged detector, about 0 on
`no_bottom_bias`.

### 1.5 Per track, and range seen

For every track at the final time: `s_hat`, bracketed or not, `w`, `depth`, boxes, clean boxes, class,
the object it mostly shows, and the **range ratio**: largest over smallest distance from the camera
centre to the track's recorded position estimate (of that time) over its stored boxes. The ratio uses
no ground truth, so a solver could gate on it. Reported: per-track tables for `identity` and
`no_bottom_bias`; over all variants the median `|s_hat - T|` and the share within tolerance in the
bands ratio < 1.5, 1.5-2, 2-3, >= 3; Spearman rank correlation of `|s_hat - T|` with the ratio.

**Restricted profiles**: `C(s)` summed only over tracks with range ratio >= R, for R = 1.5, 2.0, 3.0,
at every time.

### 1.6 Classes

`C(s)` summed over drums only and over box-shaped classes (pallet, container, case) only, at the final
time. They **agree** on a variant if both minima are bracketed and their `s_hat` differ by at most
0.015. Compared with whether the truths of 1.4 differ between the two.

### 1.7 Decision rule

Tolerance: **0.015** (about a quarter of the 0.055 that separates the two detector kinds; with the
measured 0.11 m of position error per 0.055 of shortfall, roughly 3 cm if the dependence were linear).

A variant **passes** a profile at a time if the minimum is bracketed and `|s_hat - T| <= 0.015`.

On the primary configuration, at 100% of the images:

* **Identifiable**: `identity`, `loop`, `speed_1p5`, `later_start_a` and `no_bottom_bias` all pass, and
  at least 5 of the 6 noise seeds pass.
* **Only with enough approach**: not identifiable, but for one of R = 1.5, 2.0, 3.0 the profile
  restricted to tracks with range ratio >= R meets the same rule, every variant having at least 3
  such tracks. The smallest such R is reported.
* **Not identifiable**: neither.

Reported beside the verdict, not part of it: for each variant the earliest time from which every later
time passes; `w` and `depth`; the same rule applied to `clean_boxes` and `no_height_prior`. **Cut or
occluded boxes need excluding** if `clean_boxes` meets the rule and `all_boxes` does not. **The
minimum rests on the height priors** if `all_boxes` meets the rule and `no_height_prior` does not.

**Rebuild check** (validity of the measurement, as in the fit-cost diagnostic): at 0.055 the rebuilt
cost at each traced solution must equal the traced cost to within 0.05 over all fits; otherwise the
results are not reported.

**What follows.** If and only if the verdict is *identifiable*, an iteration definition for a slow,
global, shared estimate is drafted (status `planned`, not run). Otherwise the result is written up as
a stated limitation with the evidence. Nothing in `solver/` changes either way.

### 1.8 Known limits, stated in advance

* One scene and one detector; `no_bottom_bias` is our own perturbation, built with the same 0.055, and
  the noise seeds are synthetic. The two "kinds" differ only in the bottom edge.
* Association and flags are fixed at the baseline's.
* Minima are found by local optimisation from a handful of starts; a lower minimum can be missed.
* The size priors were tuned on this scene's ground truth by the original author, with 0.055 in place.

## 2. Result

**Verdict by the pre-declared rule: not identifiable.** No solver change; no iteration is drafted.
The verdict needs the qualification of 2.2: the profile does carry information about the shortfall,
but its minimum is not the shortfall measured on the boxes, and that is why the rule fails.

Full tables: [`experiments/results/it001_shortfall_profile.md`](../experiments/results/it001_shortfall_profile.md)
(`.json` beside it; raw per-track profiles in `experiments/results/it001_shortfall_profile_measured/`).

### 2.1 Validity

* Rebuild check passed: over 9,976 traced fits the rebuilt cost differs from the traced one by at
  most 0.032 (`loop`; at most 0.011 elsewhere; limit 0.05).
* 23,100 profile minimisations; 3 did not converge within 200 evaluations.
* The run was regenerated in this container (Linux x86_64, Python 3.13.18). It is byte-identical to
  `baseline/solve.py` here on all 11 variants. Against the committed `it001` result (macOS arm64) the
  official mean position error differs by at most 1 mm per variant, and the run's own identity
  validation reports failure because the summary no longer equals the recorded baseline summary
  exactly. The committed result file was left as it is.

### 2.2 The summed profile at the end of the recording (primary configuration)

| variant | truth T | `s_hat` | `s_hat - T` | half-width `w` | depth | passes |
|---|---|---|---|---|---|---|
| identity | 0.069 | 0.049 | -0.020 | 0.005 | 7.1 | no |
| loop | 0.069 | 0.049 | -0.019 | 0.004 | 13.8 | no |
| speed_1p5 | 0.074 | 0.051 | -0.023 | 0.006 | 5.1 | no |
| later_start_a | 0.068 | 0.047 | -0.021 | 0.006 | 4.1 | no |
| noise_s0 | 0.067 | 0.056 | -0.011 | 0.006 | 3.4 | yes |
| noise_s1 | 0.080 | 0.062 | -0.018 | 0.007 | 3.3 | no |
| noise_s2 | 0.072 | 0.063 | -0.009 | 0.006 | 4.0 | yes |
| noise_s3 | 0.066 | 0.061 | -0.004 | 0.006 | 5.7 | yes |
| noise_s4 | 0.069 | 0.061 | -0.008 | 0.006 | 5.6 | yes |
| noise_s5 | 0.063 | 0.047 | -0.016 | 0.006 | 3.9 | no |
| no_bottom_bias | 0.012 | 0.014 | +0.003 | 0.005 | 5.1 | yes |

Rule: 1 of the 5 must-pass variants and 4 of 6 seeds pass. What the table shows:

* **A minimum exists and is sharp.** Every variant has a bracketed minimum; its nominal half-width is
  0.004-0.007 and the cost rises by 3-14 two grid steps away (the solver's selection margin is 1.0).
* **It separates the two detector kinds.** 0.047-0.063 on the ten variants of the unchanged detector,
  0.014 on `no_bottom_bias`; the ranges do not come near each other.
* **It is not the measured shortfall.** On the unchanged detector the minimum sits 0.004-0.023 below
  the truth (0.02 below on the four variants without added noise); on `no_bottom_bias` it is on it.
  Between `identity` and `no_bottom_bias` the truth moves by 0.057 and the minimum by 0.035, about
  60% of the way. The nominal width (0.005) is several times smaller than this offset, so the width
  is not a measure of the error: the cost is not a correct likelihood of the boxes.
* **The seed spread is 0.016** (0.047 to 0.063), as large as the tolerance; the added jitter moves
  the minimum up by about 0.01 on five of six seeds.
* The truth is not what earlier pages quoted. Section 1.4 expected about 0.051 and about 0; the
  definition fixed there gives 0.069 and 0.012 (493 and 479 clean boxes of `identity` and
  `no_bottom_bias`). A post-hoc regression of the gap in pixels on the true height (not pre-declared,
  `truth_check.py`) finds a share of 0.060-0.067 and an offset of at most 0.3 px on `identity`, so
  the difference is not a pixel-rounding offset. Where 0.051 came from was not traced. Per object the
  median true shortfall ranges from 0.042 to 0.092 on `identity`: it is not one constant.

**The verdict depends on that yardstick** (stated because it changes the reading, not the verdict):
measured against 0.051 and 0 instead, the ten same-detector variants would be within 0.012 and
`no_bottom_bias` within 0.014. That comparison was not the declared one and is not used. What both
readings share: the profile's minimum is close to the tuned 0.055 (0.049 on `identity`), i.e. to the
value that makes this model fit and score best here, rather than to the physical shortfall. The model
has other systematic errors the bottom term can absorb (the other three edges are assumed exact; a
drum is a 16-sided prism; real objects are not prisms). Which of them accounts for the 0.02 was not
examined.

### 2.3 Over time

`s_hat` after each tenth of the images (truth 0.069 on `identity`, 0.012 on `no_bottom_bias`):

| variant | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% | 100% |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.049 | 0.025 | 0.020 | 0.019 | 0.030 | 0.036 | 0.036 | 0.042 | 0.047 | 0.049 |
| loop (30 s) | 0.025 | 0.019 | 0.036 | 0.041 | 0.049 | 0.048 | 0.048 | 0.050 | 0.049 | 0.049 |
| noise_s1 | -0.030 (end) | -0.030 (end) | -0.018 | 0.019 | 0.026 | 0.043 | 0.045 | 0.053 | 0.058 | 0.062 |
| no_bottom_bias | -0.001 | 0.004 | -0.014 | -0.010 | -0.011 | 0.002 | 0.005 | 0.009 | 0.014 | 0.014 |

* **No early minimum worth using.** From 20% to 50% of the recording the minimum on `identity` and
  `speed_1p5` lies at 0.01-0.03, nearer the truth of the *other* detector kind, and on four seeds it
  is at the end of the grid at 10% or 20%. The half-width is 0.016-0.048 at 10% and about 0.01 at 50%.
* The minimum comes within 0.01 of its own final value from 80% of the images on six of the eleven
  variants (from 40% on `loop`, whose second half repeats the first), i.e. after about 12 of 15 s.
* It rises with time on every variant, `no_bottom_bias` included (-0.011 at 50%, 0.014 at the end):
  the estimate drifts with the viewing geometry even when the detector does not change. Ten tracks
  enter the sum until 50%, twelve from 70%.

### 2.4 Per track, and range seen

* Per track the profile says little: of 131 track profiles over the 11 variants 87 are bracketed and
  26 are within tolerance of the truth; the median error is 0.028. On `identity` four of twelve
  tracks have their minimum at the upper end of the grid (`row_3`, `side_3`, `row_5`, `row_6`), with
  93, 43, 4 and 80 clean boxes behind their own measured shortfalls of 0.054, 0.092, 0.049 and 0.066.
* **Range seen helps only weakly, and this recording cannot test the idea properly.** Rank
  correlation of the error with the range ratio: -0.27. Median error 0.036 for ratio under 1.5
  (36 tracks), 0.026 for 1.5-2 (74), 0.028 for 2-3 (21). No track on any variant reaches a ratio of
  3; at most two reach 2. The profile restricted to ratio >= 1.5 (9 tracks, 5 on `later_start_a`)
  moves to 0.053 on `identity` and still fails; restricted to >= 2 it fails with too few tracks.
* The absorption `it022` ran into is visible directly: over the grid (0.13 of shortfall) the fitted
  position of a track moves by up to 1.12 m on `identity` (more than 0.4 m for every object seen
  only beyond 5.4 m) and the fitted height by up to 8 cm. The widest-seen track, `row_2` (1.9-5.1 m,
  ratio 2.75), has the sharpest single-track minimum (`w` 0.007) and lands at 0.041 against 0.042
  measured on its own four clean boxes; one object is not evidence.

### 2.5 Drums and boxes; cut and occluded boxes; height priors

* **Drums and boxes do not agree** (10 of 11 variants). Drums (3 tracks) put the minimum at
  0.023-0.051 on the unchanged detector and at 0.000 on `no_bottom_bias`; box-shaped classes (9, or 8)
  at 0.050-0.067 and 0.017. The truths differ much less (0.060 against 0.070 on `identity`). The sum
  is dominated by the box-shaped tracks.
* **Excluding cut and occluded boxes does not help; it moves the minimum up and makes it worse where
  it was right.** `clean_boxes`: 0.065-0.100 on the unchanged detector (twice at the end of the
  grid) and 0.045 on `no_bottom_bias` (truth 0.012). Three seeds pass, for the wrong reason: the
  whole profile shifted. One-sided edges of occluded boxes carry real constraint here.
* **The minimum does not rest on the height priors.** Without the height term the minima are within
  0.001 of the primary ones on every variant.

### 2.6 Statement

1. By the rule fixed in advance the shortfall is **not identifiable** from the solver's fit cost on
   this recording: the profile minimum is 0.02 below the shortfall measured on labelled boxes of the
   unchanged detector, and restricting to tracks seen over a wider range does not repair it (the
   recording has no track seen over a ratio of 3).
2. What the profile does identify is a **shared effective value** for this model: sharp, close to the
   tuned 0.055 on the unchanged detector, close to the truth on `no_bottom_bias`, and available only
   late (about 80% of a 15 s recording); before that it points the wrong way.
3. Per-track or per-class estimates are not usable; clean-box selection (the `it022` choice) biases
   the estimate upwards.

**Stated limitation.** `shrink[3] = 0.055` stays a fixed constant tuned on this scene. The data of a
15 s recording do not determine the detector's bottom shortfall to better than about 0.02 through the
solver's own cost, and not at all in the first half; with a different detector the solver's position
error is expected to degrade as on `no_bottom_bias` (0.113 -> 0.223 m) with no reliable online remedy
shown. Evidence: this page.

**Not drafted, by the rule; for the owner to decide.** The effective value moved 60% of the way to
the new detector by the end of the recording. Whether running with it would recover accuracy on
`no_bottom_bias` without costing the other variants was not measured: this replay keeps the
baseline's association and never feeds the estimate back. An iteration on that basis would be a new
pre-declared definition; it would have to hold the constant for most of the recording and could act
only near the end, so on recordings of this length its possible gain is small.

### 2.7 Limits

* Everything in 1.8. In particular the two detector kinds differ only by our own perturbation, and
  all 11 variants show one scene, so the eleven minima are not independent.
* The truth is a median over clean boxes with an unoccluded true projection; boxes the solver uses
  but the truth does not (cut, occluded) may have a different shortfall.
* Minima come from local optimisation (four kinds of start, two sweeps); 3 of 23,100 runs stopped at
  the evaluation limit. A global search was not done.
* Not examined: why the minimum lies below the measured shortfall; why it rises with time; why
  drums differ; the source of the 0.051 quoted in phase 2.

### 2.8 Reproduction

```sh
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s experiments/shortfall_profile -p 'test_*.py' -v     # 24 tests, about 45 s
# experiments/runs/ is git-ignored: regenerate the traced run (20 min on 4 cores). The runner refuses
# while experiments/results/it001_baseline_dev11.json exists; move it aside, run, then restore it:
mv experiments/results/it001_baseline_dev11.json /tmp/ && \
  python experiments/run_iteration.py experiments/iterations/it001_baseline_dev11.json --jobs 4 --allow-dirty; \
  git checkout -- experiments/results/it001_baseline_dev11.json
python experiments/shortfall_profile/measure.py experiments/runs/it001_baseline_dev11 --out OUT --jobs 4   # 20 min
python experiments/shortfall_profile/analyse.py OUT --json experiments/results/it001_shortfall_profile.json \
    --out experiments/results/it001_shortfall_profile.md
python experiments/shortfall_profile/truth_check.py experiments/runs/it001_baseline_dev11    # post-hoc table
```

New files only; no existing tool, solver file, setting or result was changed. Held-out variants were
not built or read.
