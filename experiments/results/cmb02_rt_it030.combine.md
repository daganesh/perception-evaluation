# Combination cmb02_rt_it030 = lx076_rt_released + lx030_person_three_boxes, against lx001_baseline_x86

**Pre-declared** on 2026-12-06 (reported): --rt touches static fits, it030 person reporting: effects add.

The variants re-use one scene; every table below is one more set of comparisons on the same recordings.

## Each flag and the combination under rule R2 (against the baseline)

| run | verdict | significant gains | promotion candidate |
|---|---|---|---|
| lx076_rt_released | accepted as a flag | time_step_p50_ms, time_step_p95_ms | no |
| lx030_person_three_boxes | accepted as a flag | af_person_images_extra | no |
| cmb02_rt_it030 (combination) | accepted as a flag | af_person_images_extra, time_step_p50_ms, time_step_p95_ms | no |

## The combination against each flag alone (combination - flag)

| flag | metric | mean | better / worse / equal | sign p | 95% interval | significant |
|---|---|---|---|---|---|---|
| lx076_rt_released | off_pos_mean | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| lx076_rt_released | af_pos_mean | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| lx076_rt_released | af_yaw45_share | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| lx076_rt_released | af_person_images_extra | -5.455 | 7 / 0 / 4 | 0.016 | -8.545 .. -2.636 | gain |
| lx030_person_three_boxes | off_pos_mean | -0.0004 | 6 / 5 / 0 | 1.000 | -0.002373 .. +0.001537 | no |
| lx030_person_three_boxes | af_pos_mean | -0.001764 | 7 / 4 / 0 | 0.549 | -0.004182 .. +0.0003455 | no |
| lx030_person_three_boxes | af_yaw45_share | -0.009864 | 3 / 5 / 3 | 0.727 | -0.03695 .. +0.006227 | no |
| lx030_person_three_boxes | af_person_images_extra | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

## Do the effects add?

| metric (better) | variants | lx076_rt_released | lx030_person_three_boxes | sum of the flags | combination | interaction (combination - sum) | 95% interval | sign p | reading |
|---|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower) | 11 | -0.0004 | +0 | -0.0004 | -0.0004 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_pos_mean (lower) | 11 | -0.001764 | +0 | -0.001764 | -0.001764 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_yaw45_share (lower) | 11 | -0.009864 | +0 | -0.009864 | -0.009864 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_person_images_extra (lower) | 11 | +0 | -5.455 | -5.455 | -5.455 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| off_pos_p95 (lower) | 11 | +0.001182 | +0 | +0.001182 | +0.001182 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_wrong_yaw_images (lower) | 11 | -14.73 | +0 | -14.73 | -14.73 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_wrong_yaw_longest (lower) | 11 | +3.455 | +0 | +3.455 | +3.455 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| af_yaw_flips (lower) | 11 | -2.727 | +0 | -2.727 | -2.727 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |

Means of the differences to the baseline over the shared variants. "smaller than additive": the combination is consistently worse than the sum of its flags' effects; "larger": consistently better. "No departure shown" is not proof that they add.

