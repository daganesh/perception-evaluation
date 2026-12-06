# Research directions

Priority: position and yaw accuracy first, then the duplicate person. Delay is recorded in every run
but optimized only after the accuracy results settle. Evidence is in [findings](findings.md).

## 1. Position accuracy (priority 1)
- **Problem:** mean 0.113 m, p95 0.330 m; 32 of 255 in-view matches over 25 cm.
- **Evidence:** `row_6` 40 cm and `row_5` 36 cm (occlusion); `row_3` 31 cm with an oversized estimate;
  removing the detector's bottom-edge offset raises the mean to 0.223 m.
- **Ideas:** weight each box in the fit by view quality (occlusion, border cut, pixel size,
  confidence); estimate the bottom-edge offset online instead of a fixed 5.5%; rely less on size priors
  when parallax is weak.
- **Test:** first the ceiling experiments (no false boxes; true-shape edges; missing boxes filled).
  Then compare with the baseline per class on all variants.
- **Risk:** overfitting to this recording; online offset may drift; size priors describe this
  simulator's assets.

## 2. Yaw accuracy (priority 1)
- **Problem:** mean 0.239 rad, p95 1.408 rad; estimates flip about a quarter turn and stay for seconds.
- **Evidence:** yaw timeline of `row_5`, `row_2`, `row_6`; the previous estimate wins 99% of fits for
  older tracks.
- **Ideas:** two orientation hypotheses per object with hysteresis; larger or scaled switch margin
  (an alternative start already needs a cost gain of 1.0 after 6 boxes); image edges or corners as
  new evidence, after a feasibility check on `row_2` and `row_5`. A plain Kalman filter on yaw suits a
  two-peaked answer poorly, and the fit already uses the history.
- **Test:** compare fit cost at the true and wrong yaw (offline diagnostic); count frames over 30 deg
  per object; count flips; measure time to correct a wrong yaw.
- **Risk:** stickiness locks in early errors (`row_2` was wrong early and recovered); image work is
  costly and edges may mislead.

## 3. Duplicate person (priority 2)
- **Problem:** a second person for 7 images (9.8-10.4 s); one official false positive.
- **Ideas:** first inspect the input boxes then; merge nearby person tracks, or demand more evidence
  before reporting a second one.
- **Test:** all-frames person count on every variant; generated scenes with two people.
- **Risk:** merging two real people, or reporting a real second person late.

## 4. Person position and uncertainty
- **Problem:** in view mean 0.232 m; out of view the radius averages 3.15 m.
- **Ideas:** widen the margin for detecting a border-cut person box; study filter lag and arm-pose
  geometry; tighten the radius model.
- **Test:** all variants; containment rate together with radius size.
- **Risk:** 23 in-view and 7 out-of-view samples of one person; a smaller radius may stop containing.

## 5. Detections
- **Problem:** 51 false boxes and 40 snapshot misses in the input; edge noise and partial boxes.
- **Ideas:** confidence-weighted fit (confidence does not separate false boxes by itself); refine box
  edges from images.
- **Test:** ceiling experiments; several seeds per perturbation, reporting spread.
- **Risk:** synthetic perturbations are not a real detector's error model.

## 6. Test data
- **Variants:** reversed, back-and-forth loop, 1.5x speed, two later starts, extra misses and jitter,
  bottom bias removed. Hold out the reversed one and one more.
- **Constraints:** rebuild ground truth per variant; keep person speed within 1.5 m/s (peak here is
  0.85 m/s, so at most 1.75x); loops repeat identical noise; timeouts assume about 10 Hz.
- **Later:** boxes-only scene generator (NumPy depth buffer) for new layouts, validated against
  `session_a`; rendered images only if image edges prove useful.
- **Risk:** all temporal variants share one scene; a generator shares the solver's assumptions.

## 7. Delay (deferred)
- **Problem:** p50 508 ms per step (profiled); 62-69 s for 15 s of data.
- **Ideas:** refit only on informative boxes; fewer extra starts (64% of optimizer runs); cheaper
  projection (`project_prism` dominates); recursive per-object update.
- **Test:** repeated runs without the profiler, time and accuracy together.
- **Risk:** losing accuracy. No latency requirement is given by the assignment.

## 8. Person body shape and its occlusions (future plan; closed for now)
- **State:** closed by the owner after `it062`, `it062a` and `it063` ([it062](it062-results.md),
  [it063](it063-results.md)); nothing adopted. The options stay in the solver, off by default.
- **Problem:** predicting what a person hides makes `side_3` and `row_6` worse in yaw (wrong-yaw images,
  11 variants: 344 -> 548 and 203 -> 296), and it does so while the person is boxed. Capping the
  person by its stated radius (1 m) changes nothing. Adding the arms does not repair it: `side_3` is
  untouched by the arms, so the body column itself harms it.
- **What is known:** predicted occlusion from static tracks alone is the best variant on yaw (share
  0.183 -> 0.150, no object worse). The column is a median 37 px short of the person's own box per side;
  column plus an arm bar along the heading is right on average (-1.6 px) but within 5 px on only 31% of
  the sides. The arms lie along the direction of travel in this simulator.
- **Ideas, in order:** (1) trace which occluder moved which edge of which box, to see how a boxed
  person's column bends `side_3`; (2) use the person's own detection box in that image for the image
  extent of the body (no yaw needed while boxed), and the 3D shape only when not boxed; (3) a measured
  outline from the images where the person is whole, in place of column and bar; (4) carry the person's
  position uncertainty into the silhouette, so that an edge is only moved where the person surely is;
  (5) re-predict the silhouette at fit time for a moving occluder; it is fixed when the box is stored.
- **Test:** the arms of `it062`/`it063` on one machine (results differ between machines); per object and
  per variant; `side_3` and `row_6` back to the baseline's without losing `row_5`'s gain; position and
  the false-positive guardrail not harmed.
- **Risk:** one person in one fixed pose on one path; a shape fitted here describes this simulator.
  A real person's arms and heading are not a bar along the velocity. Each step costs run time
  (median step +200 ms without the person, +580 to +660 ms with it).

