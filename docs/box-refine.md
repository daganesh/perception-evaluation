# Box refinement from the image: can a static object's 2D box beat the detection box?

Offline experiment on `session_a`, the 30 snapshot images only, each detection on its own (no
tracking, no propagation between frames). No solver change. Code: `experiments/box_refine/`.
Parameters: `experiments/box_refine/params.json`. Ground truth is read by the analysis only, never by
a refinement method.

## 1. Pre-declared definitions (committed before any measurement)

### 1.1 Population

* Images: the 30 instants of `session_a/input/evaluation_timestamps.json`.
* Boxes: every detection in `session_a/input/detections.jsonl` on those images of class `pallet`,
  `container`, `case` or `drum`. Every one is refined (a method cannot tell a false box). Only boxes
  that `detection_associations.jsonl` assigns to an object are scored; false boxes are counted.
  The person is never refined; its detection box may be used as an occluder (1.3).

### 1.2 Truth

* **True silhouette**: the object's true prism (`x`, `y`, `yaw`, `size_m` of `ground_truth.jsonl`;
  a drum as a 32-sided prism of diameter `(a + b) / 2`) projected with the pinhole camera of
  `calibration.json` at the image's robot pose (`robot_poses.jsonl`), convex hull, not clipped.
* **Visible truth box**: the bounding box of the silhouette clipped to the image less the
  silhouettes of nearer true objects (nearer = smaller nearest footprint distance to the camera
  centre on the floor): every other static object, and the person as a cylinder of 1.5 m diameter
  (the arm span) and 1.75 m height at its true position. Continuous pixel coordinates (pixel centres
  as in `conventions.md`); the inclusive integer boxes are compared with it directly, so there is a
  half-pixel ambiguity.
* **Edge state** of each of the four edges of a scored box:
  * *cut*: the unclipped silhouette reaches within 1 px of the image border on that side, or past it;
  * *occluded*: not cut, and the nearer objects move that edge of the box by more than 1 px;
  * *clean*: otherwise.
  A box is *clean* if all four edges are clean. A box whose visible truth is empty is left out and
  counted.
* Known bias of the yardstick: the assets do not fill their `size_m` prisms (pallets carry loads), so
  a mask that follows the object exactly can score as too small, chiefly at the top and sides of
  pallets. Overlays are shown for that reason.

### 1.3 Methods (all start from the detection box; none reads ground truth)

* **`det`** (baseline): the detection box itself.
* **`grabcut`**: OpenCV GrabCut exactly as `experiments/image_feasibility/segment.py` with its
  parameters (region of interest = box widened 8% each side and at the top, 12% below, plus 3 px;
  context 0.5 + 12 px; 5 iterations; seed 0).
* **`sam`**: SAM 2.1 (`facebook/sam2.1-hiera-large`, revision pinned in `params.json`, through
  `transformers`), prompted with the detection box, one mask (`multimask_output=False`), CPU, float32.
  Secondary, not used for a verdict: **`sam_roi`**, prompted with the region-of-interest rectangle.
* **Post-processing, the same for every mask**: the mask is cut to the region of interest; the
  8-connected component with the largest overlap with the detection box is kept; the refined box is
  its tight bounding box (inclusive pixels). Fallbacks to the detection:
  * the whole box, if the kept component is empty or smaller than 25% of the detection box's area;
  * an edge, if (one-sided, as the solver treats it) the detection edge lies within 1 px of the
    image border; or the mask reaches the region-of-interest limit on that side where that limit is
    not the image border (the mask was stopped by the limit, not by the object); or the midpoint of
    the detection edge lies inside a person detection box of the same image widened by 2 px (a
    possible occluder).
* **`corners_grabcut`, `corners_sam`** (box-shaped classes only; drums are reported under
  segmentation only): from the kept component of the respective mask:
  1. convex hull, simplified with `approxPolyDP` at 2% of the hull perimeter, the tolerance grown by
     1.25x until at most 6 vertices remain (at least 4);
  2. *side edges*: polygon edges within 25 degrees of the image vertical; left = smallest mean `u`,
     right = largest. Without both, the view is a corner failure;
  3. bottom corners `B_left`, `B_right` = lower ends of the side edges; the hull vertices between them
     along the bottom: if one lies farther than max(2 px, 3% of the box width) from the chord, the
     view shows two faces and the farthest is `B_front`; otherwise one face;
  4. top corners `T_left`, `T_right` = upper ends of the side edges; for two faces the inner edge
     between them is searched from `B_front` over directions within 20 degrees (1-degree steps) of the
     mean side-edge direction, length = mean side-edge length, scored by the mean image gradient across
     the line; `T_front` = the point of the best line nearest to the projection of the front vertical
     edge's top: `B_front` back-projected to the floor (calibration, input robot pose) and raised by the
     mean of the heights read off `B_left`-`T_left` and `B_right`-`T_right` (amended, see 1.8;
     parallelogram completion `T_left + B_front - B_left` if the back-projection fails);
  5. face quadrilaterals: (`B_left`, `B_front`, `T_front`, `T_left`) and (`B_front`, `B_right`,
     `T_right`, `T_front`), or (`B_left`, `B_right`, `T_right`, `T_left`) for one face;
  6. the refined box is the bounding box of the polygon of step 1, with the mask method's per-edge
     fallbacks applied; where no corners are found, the mask method's own refined box;
  7. **single-view yaw**: `B_left`, `B_front`, `B_right` back-projected to the floor with the
     calibration and the input robot pose; yaw = direction of the longer floor edge. With one face only
     the axis is given, not which side is long.

### 1.4 What is measured

* **Per edge** (left, top, right, bottom), signed error positive outward (the estimate's box is too
  large on that side): pixels and share of the visible truth box's width (left, right) or height (top,
  bottom). Median signed, median absolute, p90 absolute, gross share. Per class, per object, pooled.
* **Clean boxes**: all four edges, two-sided. **Cut / occluded boxes**: their clean edges two-sided;
  their hidden edges descriptively against the visible truth, plus the *overshoot* share (estimate
  beyond the unoccluded, image-clipped true edge by more than 2 px).
* **Corners** (clean boxes of box-shaped classes): truth from the 8 projected true corners; a side face
  is visible if it faces the camera and projects wider than 3 px; true `B_left`/`B_right`/`T_*` are the
  outer corners of the visible faces, `B_front`/`T_front` the shared ones. Error in pixels of
  `B_left`, `B_right`, `T_left`, `T_right` always; of `B_front`, `T_front` where both say two faces.
  Face-count agreement.
* **Yaw**: error modulo the object's `yaw_symmetry_rad` (two-face views); axis error modulo 90 degrees
  (all views with corners). Single-view yaw is called *usable* if its median error is at most 10
  degrees and at most 10% of views are off by more than 45 degrees; the axis alone if its median error
  is at most 5 degrees.
* Run time per box, indicative.

### 1.5 "Better than the detection box"

On one edge and one group of boxes, a method is **better** if all three hold:

1. its median absolute error is lower than the detection's by at least 0.5 px;
2. of the boxes where the two absolute errors differ by more than 0.5 px, the method's is the smaller
   on at least 60%;
3. its gross-error share (absolute error above max(4 px, 15% of the truth extent)) exceeds the
   detection's by at most 3 percentage points.

**Worse** is the same with the roles swapped. A method **beats the detection box** if, on the clean
boxes pooled over the four classes, it is better on at least one edge and worse on none. Per class a
verdict is given only with at least 10 clean boxes; per object the numbers are descriptive. `sam_roi`
and the corner methods' boxes are reported with the same rule but are secondary.

### 1.6 Overlays

For `grabcut` and `sam`: the 4 clean boxes with the largest gain and the 4 with the largest loss in
summed absolute edge error against the detection; for `corners_sam`: the 2 best and 2 worst by mean
corner error. Detection white, visible truth yellow, true silhouette outline orange, mask green, refined
box cyan, corners magenta.

### 1.7 Limits known in advance

30 images, 197 labelled static boxes (8 more are false), one scene; a simple simulator (flat pale floor, saturated
colours, no blur or noise), so a pass is optimistic for real images. An upper bound for the use of
better boxes exists: with true projected boxes as input the solver's mean position error went from
0.136 m to 0.060 m (`c02_ceiling_true_edges`).

### 1.8 Amendments before any measurement

* `T_front` (1.3, step 4). Declared first as the intersection of the inner-edge line with the line
  through `T_left` parallel to `B_front - B_left`. The synthetic unit test (a container rendered 5 m
  away) put it 24 px off: at these ranges the image lines of parallel 3D edges converge too much. Replaced
  by the calibrated construction above before any real image was refined.
* The corner method's box keeps its mask's per-edge fallbacks (1.3, step 6): this was implied by "the
  same for every mask" and is now written out.

### 1.9 Deviations after the results were seen

* **Person occluder.** The pre-declared 1.5 m cylinder (the arm span) is far too large: with the worker
  1-5 m from the camera it "hides" 30 boxes that the detector boxes and the image shows, and flags more
  edges as occluded. The primary result keeps it: an oversized occluder only makes the clean set
  stricter (83 clean boxes), so the clean-box verdict stays valid. A sensitivity run with the
  earlier studies' 0.5 m body cylinder (`--person-diameter 0.5`) is reported beside it (106 clean
  boxes).
* **Post-hoc additions** (labelled in the outputs): the spread (IQR) of the signed edge error; the
  single-view yaw without `row_6`, whose ground-truth orientation was already in doubt
  (`docs/image-feasibility.md`, "A ground-truth oddity").

## 2. Result

**Yes: a box-prompted segmentation beats the detection box, on 3 or 4 of the 4 edges and worse on none
(pre-declared rule, 83 clean boxes pooled).** Most of the gain is in spread, less in bias. The corner
and face reconstruction works on containers. A single view gives the footprint *axis*, but it does not
reliably say which side is longer.

Full tables: [`experiments/results/box_refine.md`](../experiments/results/box_refine.md) (primary) and
[`box_refine_person0p5.md`](../experiments/results/box_refine_person0p5.md) (sensitivity); `.json` beside
them.

### 2.1 Per edge, clean boxes, all four classes

Median signed error in px (as a share of the true extent) / p90 absolute px. Positive = the box is too
large on that side.

| method | left | top | right | bottom | verdict (pre-declared) |
|---|---|---|---|---|---|
| detection | -1.0 (-1.8%) / 8.4 | +1.0 (+2.1%) / 7.6 | -2.7 (-4.5%) / 8.5 | -3.7 (-8.8%) / 8.6 | reference |
| GrabCut | -1.8 (-3.0%) / 3.2 | -1.7 (-3.4%) / 5.1 | -2.5 (-3.9%) / 4.7 | -2.1 (-5.0%) / 3.5 | **beats**: left, right, bottom |
| SAM 2.1, box prompt | -1.8 (-2.8%) / 3.2 | -0.3 (-0.7%) / 3.6 | -2.5 (-4.6%) / 4.8 | -2.9 (-6.4%) / 5.5 | **beats**: left, top, right |
| SAM 2.1, region prompt (secondary) | -1.6 (-2.5%) / 3.1 | +0.1 (+0.2%) / 4.0 | -2.4 (-3.7%) / 4.7 | -2.6 (-5.6%) / 3.9 | **beats**: all four |
| corners on GrabCut mask | -2.1 (-3.0%) / 3.9 | -1.5 (-3.0%) / 6.0 | -2.9 (-3.8%) / 5.9 | -2.1 (-5.4%) / 5.0 | beats: left, right |
| corners on SAM mask | -2.2 (-3.5%) / 4.3 | -0.8 (-1.5%) / 3.6 | -2.9 (-5.2%) / 6.0 | -3.7 (-7.3%) / 6.0 | beats: left, top |

* **Spread is where the gain is.** Interquartile range of the signed error, share of extent (post hoc):
  detection 9.2 / 13.6 / 10.3 / 10.2 points (left / top / right / bottom), GrabCut 3.1 / 5.3 / 4.8 / 2.5,
  SAM 2.5 / 5.4 / 4.9 / 3.5. Gross errors on the bottom edge: 14% of detections, 2% GrabCut, 6% SAM.
* **Bias moves less.** The detector's bottom inset shrinks from -8.8% to -5.0% (GrabCut) or -6.4% (SAM).
  But every method sits 1.6-2.9 px inside the true prism on *every* edge, drums and containers
  included. In the overlays the masks follow the rendered objects closely and the prism (orange) is
  slightly larger than the asset all round. **A mask-free check on the image confirms that the
  remaining inset belongs to the yardstick, not the segmenter** (section 3): at the outermost point of
  the true prism the image shows background, and the object begins a median 2 px further in on every
  edge and every class. Measured against the rendered objects, the masks' remaining error is close to
  zero on most edges. The detector's own bottom gap to the real object is about 1.5-2 px, not 3.7 px.
* **Top edge.** GrabCut cuts the top 1.7 px short (it drops the pale lid rims of containers and drums).
  SAM keeps the top (-0.3 px) and wins there. On pallets SAM's top is +2.0 px above the prism, because the
  loads stick out above it.
* The detection re-measured here roughly matches the ad hoc numbers from the cloud session (151 images,
  identity): bottom -8.8% (6.9%), left -1.8% (2.3%), right -4.5% (4.0%), top +2.1% (+3.2%).

### 2.2 Per class (clean boxes; a verdict needs at least 10)

| class (clean boxes) | GrabCut better on | SAM better on | SAM region prompt better on |
|---|---|---|---|
| container (20) | left, right, bottom | **all four** | all four |
| pallet (41) | left, top, bottom | left, top | left, top, right |
| drum (16) | right | top | left, top, right |
| case (6) | no verdict | no verdict | no verdict |

No method is worse than the detection on any edge of any class. Per object (table in the results file)
the clearest gains are on `back_2` (container) and `back_1` (drum). `row_2` (2 clean boxes, about 4.3 m from the camera) has
a 23 px disagreement between the image and the projected prism on its left side, for every method and
the detection alike.

### 2.3 Cut and occluded boxes

* Their clean edges, two-sided: GrabCut is better than the detection on left, top and bottom, SAM on
  top only.
* Hidden edges: no method reaches beyond the unoccluded true edge more often than the detection does,
  except GrabCut's bottom (1 edge in 28). The fallbacks are one-sided by construction: an edge at the
  image border, stopped by the region limit or under a person box keeps the detection edge.
* The person-box rule fires often (104 edges for GrabCut, 138 for SAM, out of 820). The arms-out
  person box is wide and spans neighbouring objects, so it gives up gains where the person stands
  behind. It was not tuned.

### 2.4 Corners and faces (67 clean views of pallets, containers, cases)

| | GrabCut mask | SAM mask |
|---|---|---|
| corners found | 67/67 | 67/67 |
| face count agrees with truth | 53/67 | 45/67 |
| median corner error, outer corners (B_left, B_right, T_left, T_right) | 2.8-4.1 px | 2.8-5.3 px |
| median error, front corners B_front / T_front | 3.0 / 9.2 px | 3.5 / 3.5 px |
| p90 error, B_left | 19.4 px | 19.7 px |
| single-view yaw, two-face views: median / share over 45 deg | 1.8 deg / 21% (n 53) | 1.5 deg / 22% (n 45) |
| same without `row_6` (post hoc) | 1.0 deg / 9% (n 46) | 1.2 deg / 10% (n 39) |
| footprint axis mod 90 deg: median / p90 | 2.9 / 37.6 deg | 3.1 / 37.0 deg |

* **Single-view yaw is not usable by the pre-declared rule** (at most 10% of views wrong by more than
  45 degrees): about a fifth of two-face views choose the wrong long side. `row_6` is wrong on every
  view; its ground truth was already suspect, and its boxes fit the quarter-turned prism better.
  `back_2` (a container 1.2 x 1.0 m, ratio 1.2) is wrong on 22-24% of views: from one view the two
  floor edges differ by less than their measurement error. Without `row_6` the rule is met just
  (9-10%), but that exclusion is post hoc.
* **The footprint axis (modulo 90 degrees) is usable by the rule** (median 3 degrees), with a tail
  (p90 37 degrees) from pallets whose stepped loads break the box model, and from flat cases.
* SAM's smoother outline gives better inner corners (`T_front` 3.5 px against 9.2 px). GrabCut's
  outline finds the second face more often (53 against 45 face-count agreements).
* As a box, the corner polygon is no better than the mask's box. It is reported but not recommended.

![SAM best and worst](evidence/images/box_refine_sam_best_worst.png)

SAM, box prompt: the 4 clean boxes with the largest gain (top) and loss (bottom) in summed absolute
edge error against the detection. Detection white, visible truth yellow, true prism outline orange,
mask green, refined box cyan. The worst losses are 4-6 px in total; the best gains are over 20 px.

![GrabCut best and worst](evidence/images/box_refine_grabcut_best_worst.png)

![Corners best and worst](evidence/images/box_refine_corners_sam_best_worst.png)

Corners on the SAM mask, 2 best and 2 worst by mean corner error: a container (2.3 px), a flat case seen
obliquely, and a pallet with a stepped load (12 px).

### 2.5 Sensitivity to the person occluder (post hoc)

With the person as a 0.5 m body cylinder: 106 clean boxes instead of 83 and 1 box without visible truth
instead of 32. The verdicts are the same, except that the corners-on-GrabCut box also becomes better
on the bottom edge.

### 2.6 Run time (CPU, indicative)

GrabCut 19 ms per box (median). SAM 2.1 hiera-large about 0.95 s per box: one forward pass per image
with all prompts, on CPU in float32. The MPS GPU was not used.

### 2.7 Limits

* 30 images, 83 clean boxes (case 6), one scene; the detector noise is this kit's synthetic noise.
  The simulator is easy (flat pale floor, saturated colours, no noise or blur), so this pass is
  optimistic for real images.
* The yardstick is the prism, not the asset. The rendered objects end about 2 px inside it on every
  side (section 3), so all absolute errors here carry that offset. Comparisons between methods do
  not, because every method is measured against the same prism.
* Parameters were not tuned (GrabCut's come from the earlier study; SAM's are defaults). The person-box
  fallback probably costs gains.

### 2.8 What this means, and the next step

The refined boxes are much less noisy than the detections, at the cost of a different but still
systematic inset (about 2-3 px, about 3-6% per edge, against the prism). For the solver that would mean
replacing the bottom-only shortfall model by a per-edge one. The upper bound of perfect edges is
known (`c02_ceiling_true_edges`: 0.136 -> 0.060 m). The consumer step, an offline replay feeding
GrabCut-refined boxes into the unchanged solver on every image, is in `docs/box-refine-replay.md`:
position mean 0.141 -> 0.128 m over the 11 development variants, median 0.105 -> 0.067 m. SAM is slightly better on tops but about 50 times slower on CPU. The single-view
footprint axis could seed yaw hypotheses, but the long side has to come from more than one view.

**Future improvement: fix the ground truth for image work.** The `size_m` prisms are about 2 px (3-4%)
larger than what the renderer draws, so every image-level measurement is offset by the yardstick
itself. Options, best first: true instance masks or visible-silhouette boxes exported from the
simulator; asset-accurate dimensions (or the assets' meshes) in `ground_truth.jsonl`; failing those, a
per-class prism-to-asset correction measured once on clean views and stated as such. The same gap
also sits inside the solver's tuned constants (the bottom shortfall 0.055 and the sides it treats as
exact), so a corrected ground truth would also let those be re-derived rather than tuned.

### 2.9 Reproduction

```sh
python3 -m venv .venv && .venv/bin/pip install -r experiments/box_refine/requirements.txt
.venv/bin/python -m unittest discover -s experiments/box_refine -p 'test_*.py' -v    # 16 tests, < 1 s
.venv/bin/python experiments/box_refine/run.py            # about 4 min on a laptop CPU; downloads SAM 2.1 once
.venv/bin/python experiments/box_refine/analyse.py        # -> experiments/results/box_refine.{md,json}
.venv/bin/python experiments/box_refine/analyse.py --person-diameter 0.5 --out experiments/results/box_refine_person0p5
.venv/bin/python experiments/box_refine/overlays.py       # -> docs/evidence/images/box_refine_*.png
```

New files only; no solver file, existing tool or result was changed.

## 3. Post hoc: is the remaining inset the segmenter's or the yardstick's?

Added after the results were seen. Script: `experiments/box_refine/edge_check.py` (2 unit tests);
outputs `experiments/results/box_refine_edge_check.md` (primary occluder) and
`..._edge_check_person0p5.md`.

**Check, without any mask.** For every clean box, take the outermost vertex of the projected true prism
on each side. Walk inward from the true edge along the image row (left, right) or column (top, bottom),
and find the first pixel whose grey level differs by more than 25 levels from the background 3 px
outside the true edge. If the segmenters were cutting objects short, the image would show the object
right at the true edge (distance about 0).

| edge (83 clean boxes) | all | pallet | container | case | drum | masks' signed error, GrabCut / SAM |
|---|---|---|---|---|---|---|
| left | 2.0 [1-4] | 2.0 | 2.0 | 3.0 | 1.0 | -1.8 / -1.7 |
| top | 2.0 [0-3] | 2.0 | 1.0 | 3.0 | 1.5 | -1.9 / -0.3 |
| right | 2.0 [1-3] | 1.5 | 2.0 | 5.0 | 2.0 | -2.5 / -2.5 |
| bottom | 2.0 [1-3] | 2.0 | 2.0 | - | 2.0 | -2.1 / -2.9 |

Median distance in px from the true edge to the first object pixel [interquartile range], per class;
right column: the masks' median signed error against the prism on the same boxes. The 0.5 m person
run gives the same picture (105 boxes, medians 1.5-2.0 px).

* **The image ends where the masks end.** On every edge and every class, the object begins a median
  1-3 px inside the prism (5 px on the right side of the six flat cases). That is the size of the masks'
  inset. Image edges are sharp (object to background in 1-3 px), so blur does not explain it. Example:
  drum `back_1` at 9.5 s, true bottom at row 262.1; rows 260-266 are floor, and the drum ends at row 259.
* **Not a calibration mismatch.** A wrong focal length or principal point in the renderer would move
  each object toward or away from the image centre: inside the prism on one side, outside on the other.
  Here every object is inside on both sides.
* **Most likely cause:** the rendered assets do not fill their `size_m` prisms (rounded or chamfered
  corners, lids and rims, drums a little narrower than the listed diameter). Without the assets or true
  masks this cannot be pinned down per object.
* **Consequences.** (1) Against the rendered objects, the segmentations are nearly unbiased on most
  edges; GrabCut's top (rims dropped) and SAM's bottom keep a small inset. (2) The detector's sides are
  also mostly this offset, and its true bottom gap to the object is about 1.5-2 px. The synthetic
  detector boxes appear to be drawn around the rendered object, not the listed size. (3) Verdicts
  between methods are unchanged. (4) A solver fitting `size_m`-type prisms should expect refined boxes
  about 2 px inside every edge; the inset is symmetric, so it biases fitted size, not position.
* Limits: the walk is along one row or column at a single vertex per side, and the 25-level threshold
  marks the start of the transition, so it slightly favours small distances. Pallets carry loads that
  may stick out (negative quartiles on the pallet top and right).

## 4. Post hoc: do corner cuts break GrabCut? (simulated cuts)

### 4.1 Pre-declaration (before the check was run)

Asked after the replay (`docs/box-refine-replay.md` 2.3): the worst replay object, drum `row_1`, is always
cut by the bottom-left image corner. A rule that keeps the detection edge there would be tuned on one
object and scored on the same images, so first test whether the failure is general. Parameters:
`experiments/box_refine/cut_check_params.json`; script `experiments/box_refine/cut_check.py`.

* **Mechanism tested.** GrabCut learns background colours from a band around the region of interest
  (`context_rel` 0.5). At an image corner that band exists on two sides only.
* **Simulation.** Each of the 83 clean snapshot boxes is cut at each of the four corners, removing 15% or
  30% of its width and height: the image is cropped, the detection box clipped to the crop, and GrabCut and
  the refinement run unchanged. Scored: the two edges away from the corner, against the true silhouette
  clipped to the crop, next to the same boxes and edges uncut.
* **Rule.** The failure is general if, at the 30% cut, GrabCut's gross-error share on those edges
  (|error| > max(4 px, 15% of the extent)) is at least 5 percentage points above the uncut share.
* **Only if it is general:** a protection threshold T (a two-sided edge of a border-cut box that moves more
  than T x the box extent keeps the detection edge) is chosen on the simulated cuts alone, from
  0.05-0.30, and then tested on the real cut boxes (snapshot boxes with a cut edge, and `row_1` on its
  9 replay frames).
* **Disclosed before running.** I had already scored `row_1` frame by frame against its (static) truth.
  The real cut boxes are therefore not blind; the threshold is chosen without them.

### 4.2 Result

Outputs: `experiments/results/box_refine_cut_check.{md,json}`. 83 boxes x 4 corners x 2 cut sizes = 664
simulated cuts, 1328 kept edges. Gross = |error| > max(4 px, 15% of the extent).

| kept edges, GrabCut | gross uncut | gross cut | detection (clipped) gross | median abs, uncut / cut / detection |
|---|---|---|---|---|
| 15% cut | 1.5% | 6.5% | 15.5% | 2.2 / 2.2 / 3.2 px |
| 30% cut | 1.5% | **10.1%** | 23.0% | 2.2 / 2.1 / 3.2 px |

* **The rule holds: the failure is general.** At the 30% cut the gross share rises 8.6 points (required:
  5). It shows on every corner (9-12%) and every class (drums least, 6%). The median does not move: a
  corner cut adds a tail, not a bias.
* **But the detection is not a better fallback.** On the same cut boxes the clipped detection edges are
  gross twice as often (23%) and have a larger median error. A protection threshold chosen on the
  simulated cuts alone ends at the largest candidate, T = 0.30 (median abs 2.17 px against 2.14 px
  unprotected); every smaller T is worse.
* **Held out, the same.** On the real border-cut boxes (36 snapshot boxes and `row_1` on 7 more frames,
  99 clean edges), GrabCut has median abs error 3.8 px and 7% gross; the detection 6.3 px and 12%. T = 0.30
  changes nothing; smaller T values are worse.
* **`row_1` was misdiagnosed** in the first replay write-up. Its big top moves are mostly GrabCut correcting
  a detection top that is 15-24 px too high; one frame in 9 (9.3 s) is a real GrabCut failure. Its solver
  loss is therefore not caused by worse image boxes (`docs/box-refine-replay.md` 2.3, corrected).
* **Verdict: no protection rule.** Corner cuts are a real, general weakness of GrabCut, but falling back
  to the detection is not the fix. A fix would need another signal: agreement across consecutive images, or
  a segmenter that does not need background on all sides.
* Limits: simulated cuts crop the image, so they remove context exactly as the image border does, but
  the clipped detection box is the true detector box cut, not what the detector would output for a cut
  object. The real cut boxes were looked at before the check (disclosed in 4.1); the threshold was chosen
  without them.
