# Mask-overlap round 2: run time and use of the mask step

Python, one 8-core machine. Per image: the unsure test, segmentation and fitting of all box tracks; the baseline's own box fit is not included. A "boxed track-step" is a box-class track receiving a box in an image.

## Timing pass: `identity`, one run at a time

| configuration | variant | images | s per image mean | median | p95 | of which unsure test | segmentation | fit | boxed track-steps | got the mask step | mature steps: got it | fits / fittable | load before / after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1_main | identity | 151 | 6.83 | 7.03 | 9.27 | 0.00 | 0.25 | 6.58 | 897 | 897 (100%) | 812 / 812 | 825 / 848 | 1.8 / 2.1 |
| abc | identity | 151 | 6.05 | 6.19 | 8.27 | 0.11 | 0.25 | 5.69 | 897 | 895 (100%) | 810 / 812 | 823 / 848 | 2.1 / 2.7 |

Estimates identical to the full run: r1_main True, abc True.

## All runs (two jobs at a time)

| configuration | variant | images | s per image mean | median | p95 | of which unsure test | segmentation | fit | boxed track-steps | got the mask step | mature steps: got it | fits / fittable | load before / after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abc | identity | 151 | 6.23 | 6.44 | 8.56 | 0.11 | 0.26 | 5.86 | 897 | 895 (100%) | 810 / 812 | 823 / 848 | 2.1 / 2.9 |
| abc | noise_s0 | 151 | 4.57 | 4.74 | 6.65 | 0.08 | 0.19 | 4.29 | 653 | 652 (100%) | 577 / 578 | 607 / 614 | 2.1 / 2.9 |
| abc | later_start_a | 106 | 5.70 | 5.81 | 8.08 | 0.10 | 0.28 | 5.33 | 579 | 579 (100%) | 504 / 504 | 536 / 536 | 2.9 / 2.8 |
| abc | noise_s1 | 151 | 4.45 | 4.52 | 7.40 | 0.08 | 0.17 | 4.20 | 649 | 649 (100%) | 572 / 572 | 593 / 608 | 2.9 / 3.0 |
| abc | noise_s2 | 151 | 4.38 | 4.58 | 7.06 | 0.09 | 0.18 | 4.11 | 629 | 626 (100%) | 551 / 554 | 587 / 590 | 2.8 / 3.5 |
| abc | speed_1p5 | 101 | 6.25 | 6.46 | 8.67 | 0.11 | 0.26 | 5.87 | 602 | 592 (98%) | 521 / 531 | 557 / 567 | 3.0 / 2.9 |
| abc | loop | 301 | 6.98 | 6.91 | 10.99 | 0.17 | 0.26 | 6.55 | 1790 | 1788 (100%) | 1672 / 1674 | 1685 / 1710 | 3.5 / 3.6 |
| ab | identity | 151 | 6.07 | 6.26 | 8.20 | 0.00 | 0.26 | 5.82 | 897 | 897 (100%) | 812 / 812 | 825 / 848 | 3.6 / 2.9 |
| a | identity | 151 | 7.00 | 7.27 | 9.59 | 0.00 | 0.26 | 6.74 | 897 | 897 (100%) | 812 / 812 | 825 / 848 | 2.8 / 3.0 |
| r1_main | identity | 151 | 7.00 | 7.22 | 9.54 | 0.00 | 0.26 | 6.74 | 897 | 897 (100%) | 812 / 812 | 825 / 848 | 2.9 / 2.8 |
| a_freesize | identity | 151 | 6.94 | 7.10 | 9.33 | 0.00 | 0.26 | 6.68 | 897 | 897 (100%) | 812 / 812 | 825 / 848 | 3.0 / 1.9 |

## Why a box got the mask step (`abc`; counts of boxed track-steps)

| variant | poor_fit | sure | yaw_gap | yaw_gap+poor_fit | young | young+poor_fit | young+yaw_gap | young+yaw_gap+poor_fit |
|---|---|---|---|---|---|---|---|---|
| identity | 468 | 2 | 38 | 304 | 18 | 13 | 42 | 12 |
| noise_s0 | 326 | 1 | 3 | 248 | 24 | 10 | 18 | 23 |
| later_start_a | 258 | 0 | 15 | 231 | 17 | 22 | 24 | 12 |
| noise_s1 | 370 | 0 | 0 | 202 | 17 | 20 | 18 | 22 |
| noise_s2 | 285 | 3 | 0 | 266 | 16 | 17 | 13 | 29 |
| speed_1p5 | 322 | 10 | 5 | 194 | 19 | 14 | 24 | 14 |
| loop | 847 | 2 | 64 | 761 | 28 | 15 | 58 | 15 |

