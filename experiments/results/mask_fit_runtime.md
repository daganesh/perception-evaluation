# Mask-overlap fit: run time and use of the modes

Python on a shared 8-core machine, two jobs at a time; indicative only. Per image: segmentation plus fitting of all box tracks (the main configuration also computes the analysis-only box mask, included in segmentation).

| configuration | variant | images | s per image mean | median | p95 | segmentation s per image | fits | s per fit | modes | gate zero / partial / full |
|---|---|---|---|---|---|---|---|---|---|---|
| box_opt | identity | 151 | 1.35 | 1.36 | 1.93 | 0.00 | 848 | 0.24 | normal 812, wide 36 | 848 / 0 / 0 |
| comb_boxinit | identity | 151 | 7.31 | 7.57 | 9.91 | 0.28 | 813 | 1.31 | narrow 109, normal 691, wide 48 | 35 / 238 / 575 |
| comb_proj | identity | 151 | 11.36 | 12.22 | 17.53 | 0.36 | 825 | 2.01 | narrow 111, normal 695, wide 42 | 23 / 238 / 587 |
| comb_proj | noise_s0 | 151 | 7.73 | 7.44 | 13.32 | 0.27 | 604 | 1.86 | narrow 91, normal 484, wide 39 | 10 / 168 / 436 |
| comb_proj | later_start_a | 106 | 8.88 | 8.24 | 14.78 | 0.37 | 536 | 1.68 | narrow 73, normal 429, wide 34 | 0 / 132 / 404 |
| comb_proj_noexplore | identity | 151 | 7.32 | 7.50 | 10.03 | 0.27 | 825 | 1.29 | normal 812, wide 36 | 23 / 237 / 588 |
| pure_proj | identity | 151 | 5.97 | 6.29 | 8.66 | 0.26 | 848 | 1.02 | narrow 113, normal 692, wide 43 | 0 / 0 / 848 |

