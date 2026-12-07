# Combination cmb03_rt_it060 = lx076_rt_released + lx060_predicted_occlusion, against lx001_baseline_x86

**Pre-declared** on 2026-12-06 (reported): --rt keeps the position gain of predicted occlusion at a fraction of its step time; interaction unknown.

The variants re-use one scene; every table below is one more set of comparisons on the same recordings.

## Each flag and the combination under rule R2 (against the baseline)

| run | verdict | significant gains | promotion candidate |
|---|---|---|---|
| lx076_rt_released | accepted as a flag | time_step_p50_ms, time_step_p95_ms | no |
| lx060_predicted_occlusion | accepted as a flag | af_pos_mean | no |
| cmb03_rt_it060 (combination) | not accepted as a flag: significant harm | time_step_p50_ms | no |

## The combination against each flag alone (combination - flag)

| flag | metric | mean | better / worse / equal | sign p | 95% interval | significant |
|---|---|---|---|---|---|---|
| lx076_rt_released | off_pos_mean | -0.003173 | 8 / 3 / 0 | 0.227 | -0.007309 .. +0.0008909 | no |
| lx076_rt_released | af_pos_mean | -0.003927 | 8 / 3 / 0 | 0.227 | -0.007482 .. -0.0005543 | no |
| lx076_rt_released | af_yaw45_share | -0.0059 | 6 / 4 / 1 | 0.754 | -0.03286 .. +0.02241 | no |
| lx076_rt_released | af_person_images_extra | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |
| lx060_predicted_occlusion | off_pos_mean | +0.001045 | 5 / 6 / 0 | 1.000 | -0.002736 .. +0.005155 | no |
| lx060_predicted_occlusion | af_pos_mean | -0.0001818 | 6 / 5 / 0 | 1.000 | -0.003782 .. +0.003709 | no |
| lx060_predicted_occlusion | af_yaw45_share | -0.008891 | 6 / 5 / 0 | 1.000 | -0.03953 .. +0.01656 | no |
| lx060_predicted_occlusion | af_person_images_extra | +0 | 0 / 0 / 11 | 1.000 | +0 .. +0 | no |

## Do the effects add?

| metric (better) | variants | lx076_rt_released | lx060_predicted_occlusion | sum of the flags | combination | interaction (combination - sum) | 95% interval | sign p | reading |
|---|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower) | 11 | -0.0004 | -0.004618 | -0.005018 | -0.003573 | +0.001445 | -0.0009545 .. +0.004382 | 1.000 | no departure from additive shown |
| af_pos_mean (lower) | 11 | -0.001764 | -0.005509 | -0.007273 | -0.005691 | +0.001582 | -0.0005 .. +0.004146 | 0.754 | no departure from additive shown |
| af_yaw45_share (lower) | 11 | -0.009864 | -0.006873 | -0.01674 | -0.01576 | +0.0009727 | -0.0133 .. +0.01587 | 1.000 | no departure from additive shown |
| af_person_images_extra (lower) | 11 | +0 | +0 | +0 | +0 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| off_pos_p95 (lower) | 11 | +0.001182 | -0.02318 | -0.022 | -0.02211 | -0.0001091 | -0.002364 .. +0.002245 | 1.000 | no departure from additive shown |
| af_wrong_yaw_images (lower) | 11 | -14.73 | -17.55 | -32.27 | -35.55 | -3.273 | -25.73 .. +18.73 | 1.000 | no departure from additive shown |
| af_wrong_yaw_longest (lower) | 11 | +3.455 | -24.73 | -21.27 | -24.64 | -3.364 | -19.82 .. +10.64 | 0.688 | no departure from additive shown |
| af_yaw_flips (lower) | 11 | -2.727 | -1.909 | -4.636 | -4.091 | +0.5455 | -0.6364 .. +1.727 | 0.727 | no departure from additive shown |

Means of the differences to the baseline over the shared variants. "smaller than additive": the combination is consistently worse than the sum of its flags' effects; "larger": consistently better. "No departure shown" is not proof that they add.

