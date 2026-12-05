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
