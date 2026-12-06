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
