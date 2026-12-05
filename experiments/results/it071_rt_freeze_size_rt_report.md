# Real-time mode: work, paths and wall time, `it071_rt_freeze_size` against `it070_rt_path_selection`

Commits: default `f59596ca90ca`, rt `843325970a8a`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 0.9): mean ratio **0.997**: NOT met
* RR3 (ratio > 0.97): TRIGGERED

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 753 | 751 | 0.998 | 10.2 | 10.2 | 5.2 | 5.2 | 6.9 | 2156 / 5137 (default 2156 / 5137) | 935 |
| loop | 569 | 562 | 0.987 | 8.5 | 8.5 | 4.7 | 4.7 | 6.9 | 1426 / 5137 (default 1426 / 5137) | 1938 |
| speed_1p5 | 793 | 794 | 1.001 | 10.5 | 10.6 | 5.4 | 5.4 | 6.9 | 3037 / 4660 (default 3037 / 4660) | 606 |
| later_start_a | 700 | 699 | 0.998 | 9.0 | 9.0 | 4.8 | 4.8 | 6.5 | 2160 / 6274 (default 2160 / 6274) | 590 |
| noise_s0 | 598 | 595 | 0.996 | 7.9 | 7.9 | 4.2 | 4.2 | 5.0 | 1769 / 3503 (default 1769 / 3503) | 666 |
| noise_s1 | 615 | 614 | 0.998 | 7.9 | 7.9 | 4.1 | 4.1 | 5.0 | 1996 / 4621 (default 1996 / 4621) | 652 |
| noise_s2 | 593 | 593 | 0.999 | 7.2 | 7.2 | 3.9 | 3.9 | 4.8 | 2545 / 4746 (default 2545 / 4746) | 628 |
| noise_s3 | 592 | 591 | 0.999 | 7.3 | 7.3 | 3.9 | 3.9 | 4.9 | 1782 / 3412 (default 1782 / 3412) | 639 |
| noise_s4 | 613 | 611 | 0.997 | 7.3 | 7.3 | 3.9 | 3.9 | 4.8 | 1707 / 3850 (default 1707 / 3850) | 632 |
| noise_s5 | 557 | 557 | 1.000 | 7.4 | 7.4 | 4.0 | 4.0 | 4.8 | 1492 / 4138 (default 1492 / 4138) | 629 |
| no_bottom_bias | 692 | 691 | 0.998 | 8.8 | 8.8 | 4.9 | 4.9 | 6.9 | 2206 / 6053 (default 2206 / 6053) | 935 |
| **mean** | 643 | 642 | **0.997** | 8.4 | 8.4 | 4.4 | 4.4 | 5.8 | | |

## Paths (every box attributed to a static track)

| variant | boxes | skip | refine | full | full, by reason |
|---|---|---|---|---|---|
| identity | 1043 | 263 (25%) | 418 (40%) | 362 (35%) | unsettled 173, young 108, innovation 50, backstop 24, viewpoint 7 |
| loop | 2082 | 666 (32%) | 854 (41%) | 562 (27%) | unsettled 255, young 144, innovation 95, backstop 55, viewpoint 13 |
| speed_1p5 | 699 | 158 (23%) | 310 (44%) | 231 (33%) | young 93, unsettled 79, innovation 36, viewpoint 12, backstop 11 |
| later_start_a | 686 | 173 (25%) | 318 (46%) | 195 (28%) | young 96, innovation 43, unsettled 35, backstop 16, viewpoint 5 |
| noise_s0 | 761 | 134 (18%) | 365 (48%) | 262 (34%) | young 95, innovation 87, unsettled 66, backstop 9, viewpoint 5 |
| noise_s1 | 750 | 127 (17%) | 362 (48%) | 261 (35%) | young 98, innovation 79, unsettled 70, backstop 8, viewpoint 6 |
| noise_s2 | 724 | 133 (18%) | 376 (52%) | 215 (30%) | young 96, innovation 76, unsettled 31, viewpoint 6, backstop 6 |
| noise_s3 | 733 | 148 (20%) | 342 (47%) | 243 (33%) | young 94, innovation 69, unsettled 63, backstop 9, viewpoint 8 |
| noise_s4 | 731 | 138 (19%) | 366 (50%) | 227 (31%) | young 99, innovation 80, unsettled 35, backstop 8, viewpoint 5 |
| noise_s5 | 724 | 126 (17%) | 371 (51%) | 227 (31%) | young 95, innovation 75, unsettled 43, viewpoint 9, backstop 5 |
| no_bottom_bias | 1043 | 305 (29%) | 474 (45%) | 264 (25%) | young 108, unsettled 68, innovation 56, backstop 26, viewpoint 6 |
| **all** | 9976 | 2371 (24%) | 4556 (46%) | 3049 (31%) | young 1126, unsettled 918, innovation 746, backstop 177, viewpoint 82 |

Refine fits with the sizes kept (`freeze_size`): 181 of 4556.

Per image: `it071_rt_freeze_size_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[1.91, 3.16, 2.35], [3.03, 3.36, 2.6]], rt [[0.73, 0.87, 0.54], [2.86, 2.25, 1.19]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 193 | 227 | 562 | 698 | 1172 | 1309 | 29/151 | 23/151 | 0.312 | 0.374 |
| loop | 182 | 215 | 489 | 563 | 1136 | 1510 | 57/301 | 42/301 | 0.383 | 0.451 |
| speed_1p5 | 162 | 190 | 710 | 759 | 1117 | 1174 | 24/101 | 20/101 | 0.289 | 0.326 |
| later_start_a | 145 | 154 | 506 | 575 | 1419 | 1490 | 24/106 | 23/106 | 0.285 | 0.313 |
| noise_s0 | 122 | 133 | 480 | 548 | 821 | 929 | 59/151 | 54/151 | 0.302 | 0.329 |
| noise_s1 | 138 | 153 | 474 | 501 | 1058 | 1096 | 59/151 | 49/151 | 0.295 | 0.321 |
| noise_s2 | 119 | 123 | 617 | 630 | 1101 | 1110 | 62/151 | 59/151 | 0.289 | 0.308 |
| noise_s3 | 132 | 146 | 455 | 501 | 764 | 920 | 53/151 | 42/151 | 0.293 | 0.334 |
| noise_s4 | 130 | 153 | 431 | 476 | 868 | 894 | 52/151 | 44/151 | 0.296 | 0.332 |
| noise_s5 | 131 | 141 | 383 | 435 | 949 | 1157 | 57/151 | 49/151 | 0.293 | 0.325 |
| no_bottom_bias | 159 | 191 | 577 | 641 | 1337 | 1531 | 35/151 | 26/151 | 0.309 | 0.351 |
| **mean** | 147 | 166 | 517 | 575 | | | | | 0.304 | 0.342 |
