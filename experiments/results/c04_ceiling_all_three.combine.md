# Combination c04_ceiling_all_three = c01_ceiling_no_false_boxes + c02_ceiling_true_edges + c03_ceiling_fill_missing, against it000_baseline_refactor

**Pre-declared** on 2026-12-06 (demonstration): Not a flag combination: three input oracles already run in phase 1, used only to exercise combine.py on recorded results. Not counted against max_open.

The variants re-use one scene; every table below is one more set of comparisons on the same recordings.

## Each flag and the combination under rule R2 (against the baseline)

| run | verdict | significant gains | promotion candidate |
|---|---|---|---|
| c01_ceiling_no_false_boxes | not accepted as a flag: significant harm | af_person_images_extra | no |
| c02_ceiling_true_edges | not accepted as a flag: significant harm | off_pos_mean, af_pos_mean, af_yaw45_share | no |
| c03_ceiling_fill_missing | not accepted as a flag: significant harm | off_pos_mean, af_pos_mean, af_yaw45_share | no |
| c04_ceiling_all_three (combination) | not accepted as a flag: significant harm | off_pos_mean, af_pos_mean, af_yaw45_share, af_person_images_extra | no |

## The combination against each flag alone (combination - flag)

| flag | metric | mean | better / worse / equal | sign p | 95% interval | significant |
|---|---|---|---|---|---|---|
| c01_ceiling_no_false_boxes | off_pos_mean | -0.07798 | 8 / 0 / 0 | 0.008 | -0.1041 .. -0.06031 | gain |
| c01_ceiling_no_false_boxes | af_pos_mean | -0.07367 | 8 / 0 / 0 | 0.008 | -0.09587 .. -0.05777 | gain |
| c01_ceiling_no_false_boxes | af_yaw45_share | -0.1036 | 8 / 0 / 0 | 0.008 | -0.1227 .. -0.08592 | gain |
| c01_ceiling_no_false_boxes | af_person_images_extra | +0 | 0 / 0 / 8 | 1.000 | +0 .. +0 | no |
| c02_ceiling_true_edges | off_pos_mean | -0.00165 | 7 / 1 / 0 | 0.070 | -0.0028 .. -0.00065 | no |
| c02_ceiling_true_edges | af_pos_mean | -0.003488 | 7 / 1 / 0 | 0.070 | -0.007738 .. -0.0008 | no |
| c02_ceiling_true_edges | af_yaw45_share | -0.02283 | 7 / 0 / 1 | 0.016 | -0.05889 .. -0.002788 | gain |
| c02_ceiling_true_edges | af_person_images_extra | -6.625 | 6 / 0 / 2 | 0.031 | -10 .. -3.5 | gain |
| c03_ceiling_fill_missing | off_pos_mean | -0.04726 | 8 / 0 / 0 | 0.008 | -0.07296 .. -0.03161 | gain |
| c03_ceiling_fill_missing | af_pos_mean | -0.04496 | 8 / 0 / 0 | 0.008 | -0.0668 .. -0.03029 | gain |
| c03_ceiling_fill_missing | af_yaw45_share | -0.03186 | 6 / 2 / 0 | 0.289 | -0.05696 .. -0.009537 | no |
| c03_ceiling_fill_missing | af_person_images_extra | -6.625 | 6 / 0 / 2 | 0.031 | -10 .. -3.5 | gain |

## Do the effects add?

| metric (better) | variants | c01_ceiling_no_false_boxes | c02_ceiling_true_edges | c03_ceiling_fill_missing | sum of the flags | combination | interaction (combination - sum) | 95% interval | sign p | reading |
|---|---|---|---|---|---|---|---|---|---|---|
| off_pos_mean (lower) | 8 | -7.5e-05 | -0.0764 | -0.03079 | -0.1073 | -0.07805 | +0.02921 | +0.02065 .. +0.03753 | 0.008 | smaller than additive |
| af_pos_mean (lower) | 8 | +0.0002 | -0.06999 | -0.02851 | -0.0983 | -0.07347 | +0.02483 | +0.01835 .. +0.03118 | 0.008 | smaller than additive |
| af_yaw45_share (lower) | 8 | +0.00315 | -0.0776 | -0.06856 | -0.143 | -0.1004 | +0.04259 | +0.01736 .. +0.0653 | 0.070 | smaller than additive |
| af_person_images_extra (lower) | 8 | -6.625 | +0 | +0 | -6.625 | -6.625 | +0 | +0 .. +0 | 1.000 | no departure from additive shown |
| off_pos_p95 (lower) | 8 | +0.00065 | -0.1527 | -0.0692 | -0.2212 | -0.1518 | +0.06939 | +0.04486 .. +0.0928 | 0.008 | smaller than additive |
| af_wrong_yaw_images (lower) | 8 | +4.125 | -109.9 | -103.2 | -209 | -140.8 | +68.25 | +20 .. +127.6 | 0.070 | smaller than additive |
| af_wrong_yaw_longest (lower) | 8 | +0.125 | -46.88 | -73.75 | -120.5 | -63.62 | +56.88 | +31.25 .. +84.5 | 0.070 | smaller than additive |
| af_yaw_flips (lower) | 8 | -0.25 | -10 | +0.75 | -9.5 | -9.125 | +0.375 | -6.375 .. +6.753 | 0.727 | no departure from additive shown |

Means of the differences to the baseline over the shared variants. "smaller than additive": the combination is consistently worse than the sum of its flags' effects; "larger": consistently better. "No departure shown" is not proof that they add.

