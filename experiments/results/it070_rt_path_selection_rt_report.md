# Real-time mode: work, paths and wall time, `it070_rt_path_selection` against `it001_baseline_dev11`

Commits: default `f59596ca90ca`, rt `f59596ca90ca`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 0.5): mean ratio **0.497**: met
* RR3 (ratio > 0.67): not triggered

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 1460 | 753 | 0.516 | 19.4 | 10.2 | 6.9 | 5.2 | 6.9 | 2156 / 5137 (default 2718 / 5137) | 935 |
| loop | 1397 | 569 | 0.407 | 19.2 | 8.5 | 6.9 | 4.7 | 6.9 | 1426 / 5137 (default 2430 / 5137) | 1938 |
| speed_1p5 | 1546 | 793 | 0.513 | 19.8 | 10.5 | 6.9 | 5.4 | 6.9 | 3037 / 4660 (default 3037 / 4660) | 606 |
| later_start_a | 1510 | 700 | 0.464 | 18.6 | 9.0 | 6.5 | 4.8 | 6.5 | 2160 / 6274 (default 2803 / 6274) | 590 |
| noise_s0 | 1135 | 598 | 0.527 | 14.3 | 7.9 | 5.0 | 4.2 | 5.0 | 1769 / 3503 (default 2080 / 3503) | 666 |
| noise_s1 | 1149 | 615 | 0.535 | 14.0 | 7.9 | 5.0 | 4.1 | 5.0 | 1996 / 4621 (default 2159 / 4621) | 652 |
| noise_s2 | 1158 | 593 | 0.512 | 13.7 | 7.2 | 4.8 | 3.9 | 4.8 | 2545 / 4746 (default 2632 / 4746) | 628 |
| noise_s3 | 1144 | 592 | 0.517 | 13.8 | 7.3 | 4.9 | 3.9 | 4.9 | 1782 / 3412 (default 2310 / 3412) | 639 |
| noise_s4 | 1167 | 613 | 0.526 | 13.7 | 7.3 | 4.8 | 3.9 | 4.8 | 1707 / 3850 (default 2482 / 3850) | 632 |
| noise_s5 | 1102 | 557 | 0.506 | 13.5 | 7.4 | 4.8 | 4.0 | 4.8 | 1492 / 4138 (default 2482 / 4138) | 629 |
| no_bottom_bias | 1567 | 692 | 0.442 | 19.5 | 8.8 | 6.9 | 4.9 | 6.9 | 2206 / 6053 (default 3006 / 6053) | 935 |
| **mean** | 1303 | 643 | **0.497** | 16.3 | 8.4 | 5.8 | 4.4 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 1303 -> 643, mean ratio 0.497.

## Paths (every box attributed to a static track)

| variant | boxes | skip | refine | full | full, by reason |
|---|---|---|---|---|---|
| identity | 1043 | 263 (25%) | 418 (40%) | 362 (35%) | unsettled 173, young 108, innovation 50, backstop 24, viewpoint 7 |
| loop | 2082 | 666 (32%) | 854 (41%) | 562 (27%) | unsettled 255, young 144, innovation 95, backstop 55, viewpoint 13 |
| speed_1p5 | 699 | 158 (23%) | 311 (44%) | 230 (33%) | young 93, unsettled 78, innovation 36, viewpoint 12, backstop 11 |
| later_start_a | 686 | 173 (25%) | 318 (46%) | 195 (28%) | young 96, innovation 43, unsettled 35, backstop 16, viewpoint 5 |
| noise_s0 | 761 | 134 (18%) | 365 (48%) | 262 (34%) | young 95, innovation 87, unsettled 66, backstop 9, viewpoint 5 |
| noise_s1 | 750 | 127 (17%) | 362 (48%) | 261 (35%) | young 98, innovation 79, unsettled 70, backstop 8, viewpoint 6 |
| noise_s2 | 724 | 133 (18%) | 376 (52%) | 215 (30%) | young 96, innovation 76, unsettled 31, viewpoint 6, backstop 6 |
| noise_s3 | 733 | 148 (20%) | 342 (47%) | 243 (33%) | young 94, innovation 69, unsettled 63, backstop 9, viewpoint 8 |
| noise_s4 | 731 | 138 (19%) | 366 (50%) | 227 (31%) | young 99, innovation 80, unsettled 35, backstop 8, viewpoint 5 |
| noise_s5 | 724 | 126 (17%) | 371 (51%) | 227 (31%) | young 95, innovation 75, unsettled 43, viewpoint 9, backstop 5 |
| no_bottom_bias | 1043 | 305 (29%) | 474 (45%) | 264 (25%) | young 108, unsettled 68, innovation 56, backstop 26, viewpoint 6 |
| **all** | 9976 | 2371 (24%) | 4557 (46%) | 3048 (31%) | young 1126, unsettled 917, innovation 746, backstop 177, viewpoint 82 |

Refine fits with the sizes kept (`freeze_size`): 0 of 4557.

Per image: `it070_rt_path_selection_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[0.45, 0.67, 0.44], [1.91, 3.16, 2.35]], rt [[1.91, 3.16, 2.35], [3.03, 3.36, 2.6]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 497 | 193 | 806 | 562 | 1311 | 1172 | 0/151 | 29/151 | 0.341 | 0.312 |
| loop | 577 | 182 | 1132 | 489 | 1433 | 1136 | 0/301 | 57/301 | 0.443 | 0.383 |
| speed_1p5 | 446 | 162 | 816 | 710 | 1114 | 1117 | 0/101 | 24/101 | 0.316 | 0.289 |
| later_start_a | 425 | 145 | 779 | 506 | 1434 | 1419 | 1/106 | 24/106 | 0.307 | 0.285 |
| noise_s0 | 356 | 122 | 637 | 480 | 788 | 821 | 9/151 | 59/151 | 0.313 | 0.302 |
| noise_s1 | 339 | 138 | 641 | 474 | 1011 | 1058 | 6/151 | 59/151 | 0.312 | 0.295 |
| noise_s2 | 328 | 119 | 655 | 617 | 1111 | 1101 | 10/151 | 62/151 | 0.306 | 0.289 |
| noise_s3 | 337 | 132 | 681 | 455 | 943 | 764 | 3/151 | 53/151 | 0.311 | 0.293 |
| noise_s4 | 343 | 130 | 683 | 431 | 936 | 868 | 8/151 | 52/151 | 0.303 | 0.296 |
| noise_s5 | 309 | 131 | 652 | 383 | 1066 | 949 | 8/151 | 57/151 | 0.302 | 0.293 |
| no_bottom_bias | 512 | 159 | 841 | 577 | 1318 | 1337 | 0/151 | 35/151 | 0.334 | 0.309 |
| **mean** | 406 | 147 | 757 | 517 | | | | | 0.326 | 0.304 |

## Paired repeat (`experiments/runs/_timing/it070_rt_path_selection_jobs1`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 478 | 195 | 0.41 | 826 | 572 | 0/151 | 28/151 | 491 | 234 | 0.48 |
| loop | 562 | 180 | 0.32 | 1063 | 440 | 0/301 | 60/301 | 604 | 214 | 0.35 |
| speed_1p5 | 418 | 158 | 0.38 | 766 | 653 | 0/101 | 25/101 | 455 | 217 | 0.48 |
| later_start_a | 414 | 138 | 0.33 | 748 | 530 | 1/106 | 26/106 | 447 | 198 | 0.44 |
| noise_s0 | 338 | 117 | 0.35 | 602 | 440 | 10/151 | 63/151 | 337 | 169 | 0.50 |
| noise_s1 | 323 | 133 | 0.41 | 573 | 465 | 7/151 | 61/151 | 338 | 177 | 0.52 |
| noise_s2 | 314 | 114 | 0.36 | 603 | 576 | 11/151 | 65/151 | 333 | 167 | 0.50 |
| noise_s3 | 311 | 120 | 0.38 | 599 | 399 | 5/151 | 57/151 | 335 | 161 | 0.48 |
| noise_s4 | 322 | 123 | 0.38 | 642 | 422 | 11/151 | 58/151 | 329 | 172 | 0.52 |
| noise_s5 | 300 | 126 | 0.42 | 616 | 362 | 9/151 | 59/151 | 318 | 158 | 0.50 |
| no_bottom_bias | 519 | 157 | 0.30 | 791 | 569 | 0/151 | 36/151 | 515 | 213 | 0.41 |
| **mean** | 391 | 142 | 0.37 | 712 | 494 | | | 409 | **189** | 0.47 |
