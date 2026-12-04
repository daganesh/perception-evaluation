# Image-evidence feasibility study

Offline analysis of the recorded `it000_baseline_refactor` run. No solver change. Ground truth is
read by analysis tooling only (`experiments/image_feasibility/`).

## 1. Pre-declared thresholds and definitions (committed before any measurement of (a)/(b))

Parameters: `experiments/image_feasibility/params.json`.

**Hypotheses.** At every image where an `it000` track exists, two candidate fits: the lowest cost
of the solver's own cost function over all of the track's boxes so far, with the long axis within 45
degrees of the solver's current long axis (`keep`) and of its perpendicular (`turn`). Both are
causal and use no ground truth. A candidate is *right* if its long axis is within 45 degrees of the
true one. Images where both or neither candidate is right are counted and left out.

**Objects.** Static box-shaped objects with a track. Drums have no yaw; `row_3` and `back_3` are
square by ground truth (quarter turns are equal) and cannot be wrong by more than 45 degrees.

**Image sets** (object-images; an image without a box of the object uses the latest fit):

* *bad set*: the `it000` yaw is wrong and the box-fit cost prefers or ties the wrong candidate
  (`cost_wrong - cost_right <= 1.0`);
* *good set*: the `it000` yaw is right.

**Image score** of a candidate at time t: mean over the track's boxed images up to t of the score of
the candidate rendered from that image's robot pose. The higher mean is picked.

**Thresholds.** A score is feasible as a selector if it picks the **right** candidate on at least
**60%** of the bad set and the **wrong** one on at most **5%** of the good set. Reported per object,
pooled over all objects, and pooled without `row_5`. "Passes" means both thresholds on both poolings;
"passes partly" on one pooling only. Primary variant: `identity`; other development variants are
reported separately.

**Primary scores** (one per question; everything else is secondary, and a secondary pass needs
confirmation before it is relied on):

| id | score | question |
|---|---|---|
| S1 | silhouette IoU, projected box against the segmented mask | (a), primary |
| S2 | S1 without pixels of occluders predicted from the solver's own estimate of that time | (b), primary |
| S3 | S1 without pixels of true occluders | (b), upper bound |
| S4 | share of the silhouette outline supported by image edges (with S2's don't-care) | (a), secondary |
| S5 | as S4 for all visible box edges, inner edges included | (a), secondary |
| S6 | photometric consistency of the candidate's surface across views | (a), secondary (appearance) |
| H1 | S2 where the cost difference is within 1.0, else the cheaper candidate | combined, secondary |
| C1 | box fit with predicted occluder silhouettes: an edge that a predicted occluder moves by more than 2 px is compared two-sided with the predicted *visible* box; other edges as now. Cheaper candidate wins | (b), image-free |

C1 is refitted at every fifth image only (run time); its sets are the bad and good sets restricted
to those images.

**Questions (c), (d), (e)** are descriptive; their settings (yaw grid, prominence, what counts as the
true minimum, near-square null policies) are fixed in `params.json`.

**Added after S1-S6 had been seen (exploratory, parameters committed before running):** `F1`, the
box fit plus a silhouette-contour term, and `F2`, the contour term and priors alone, as fit losses
for the two candidates (causal don't-care; at most 30 views; every tenth image). Same image sets,
restricted to those images.

### 1.1 Yaw accuracy by range (item f): definitions, committed before computing the metric

An additional metric in analysis tooling only; the official scorer and the existing acceptance
criteria are unchanged. **The bands and tolerances are an assumption** (the owner's proposal that
closer objects need a better heading, e.g. for a forklift approach), not a requirement of the
assignment.

| band | range | yaw tolerance |
|---|---|---|
| near | below 4 m | 10 deg |
| mid | 4 to 8 m | 20 deg |
| far | above 8 m | 45 deg |

* **Range**: floor distance from the robot frame origin to the nearest point of the **true**
  footprint (the camera is 1.26 m ahead of that origin).
* **Yaw error**: against ground truth modulo its `yaw_symmetry_rad` (a quarter turn is free for the
  two square pallets). Static objects other than drums.
* **Population**: every image from the object's first box on, and the official instants. Each is
  *within*, *outside*, *yaw null* (an estimate without yaw) or *missing* (no estimate of the class
  within 1 m). Share within tolerance is given over estimates with a yaw, and over all due.
* **Yaw lock range**: for an object that gets at least 1 m closer than where it was first boxed, over
  the images up to its closest approach: the true range at the first image from which the yaw stays
  within the near tolerance (10 deg) through the closest approach; "not locked" if it is outside at
  the closest approach.
* **Selectors in a band**: the candidate a score picks, judged with the band's tolerance.

Ranges were looked at before fixing this (`experiments/image_feasibility/ranges.py`, no estimates):
nearest-point ranges run from 1.4 to 15.2 m, so the proposed bands were kept unchanged. Only three
objects ever come within 4 m (`row_2`, `side_1`, `side_2`). Overall wrong-yaw counts per object
(over 45 deg, from phase 1 and sections (a)-(b)) were already known when this was written.
