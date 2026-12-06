# Real-time mode: work, paths and wall time, `it072_rt_batched_jacobian` against `it070_rt_path_selection`

Commits: default `f59596ca90ca`, rt `aee2e22a2ee1`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 1.01): mean ratio **1.132**: NOT met
* RR3 (ratio > 1.01): TRIGGERED

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 753 | 852 | 1.131 | 10.2 | 10.2 | 5.2 | 5.2 | 6.9 | 2430 / 5799 (default 2156 / 5137) | 935 |
| loop | 569 | 644 | 1.133 | 8.5 | 8.5 | 4.7 | 4.7 | 6.9 | 1616 / 5799 (default 1426 / 5137) | 1938 |
| speed_1p5 | 793 | 898 | 1.132 | 10.5 | 10.5 | 5.4 | 5.4 | 6.9 | 3420 / 5271 (default 3037 / 4660) | 606 |
| later_start_a | 700 | 792 | 1.131 | 9.0 | 9.0 | 4.8 | 4.8 | 6.5 | 2436 / 7076 (default 2160 / 6274) | 590 |
| noise_s0 | 598 | 677 | 1.132 | 7.9 | 7.9 | 4.2 | 4.2 | 5.0 | 1988 / 3954 (default 1769 / 3503) | 666 |
| noise_s1 | 615 | 697 | 1.132 | 7.9 | 7.9 | 4.1 | 4.1 | 5.0 | 2253 / 5207 (default 1996 / 4621) | 652 |
| noise_s2 | 593 | 671 | 1.132 | 7.2 | 7.2 | 3.9 | 3.9 | 4.8 | 2867 / 5361 (default 2545 / 4746) | 628 |
| noise_s3 | 592 | 670 | 1.132 | 7.3 | 7.3 | 3.9 | 3.9 | 4.9 | 2008 / 3846 (default 1782 / 3412) | 639 |
| noise_s4 | 613 | 694 | 1.131 | 7.3 | 7.3 | 3.9 | 3.9 | 4.8 | 1924 / 4335 (default 1707 / 3850) | 632 |
| noise_s5 | 557 | 630 | 1.132 | 7.4 | 7.4 | 4.0 | 4.0 | 4.8 | 1689 / 4665 (default 1492 / 4138) | 629 |
| no_bottom_bias | 692 | 782 | 1.131 | 8.8 | 8.8 | 4.9 | 4.9 | 6.9 | 2484 / 6840 (default 2206 / 6053) | 935 |
| **mean** | 643 | 728 | **1.132** | 8.4 | 8.4 | 4.4 | 4.4 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 643 -> 233, mean ratio 0.363.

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

Per image: `it072_rt_batched_jacobian_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[1.91, 3.16, 2.35], [3.03, 3.36, 2.6]], rt [[0.61, 0.78, 0.75], [3.19, 1.82, 1.15]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 193 | 141 | 562 | 333 | 1172 | 542 | 29/151 | 45/151 | 0.312 | 0.191 |
| loop | 182 | 150 | 489 | 349 | 1136 | 633 | 57/301 | 80/301 | 0.383 | 0.265 |
| speed_1p5 | 162 | 116 | 710 | 365 | 1117 | 477 | 24/101 | 43/101 | 0.289 | 0.161 |
| later_start_a | 145 | 95 | 506 | 294 | 1419 | 681 | 24/106 | 59/106 | 0.285 | 0.156 |
| noise_s0 | 122 | 90 | 480 | 309 | 821 | 381 | 59/151 | 83/151 | 0.302 | 0.180 |
| noise_s1 | 138 | 87 | 474 | 294 | 1058 | 486 | 59/151 | 84/151 | 0.295 | 0.165 |
| noise_s2 | 119 | 78 | 617 | 305 | 1101 | 476 | 62/151 | 89/151 | 0.289 | 0.160 |
| noise_s3 | 132 | 87 | 455 | 251 | 764 | 390 | 53/151 | 89/151 | 0.293 | 0.168 |
| noise_s4 | 130 | 91 | 431 | 273 | 868 | 448 | 52/151 | 82/151 | 0.296 | 0.165 |
| noise_s5 | 131 | 88 | 383 | 254 | 949 | 414 | 57/151 | 90/151 | 0.293 | 0.167 |
| no_bottom_bias | 159 | 115 | 577 | 358 | 1337 | 665 | 35/151 | 56/151 | 0.309 | 0.196 |
| **mean** | 147 | 103 | 517 | 308 | | | | | 0.304 | 0.179 |

## Paired repeat (`experiments/runs/_timing/it072_rt_batched_jacobian_jobs1`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 194 | 137 | 0.71 | 541 | 343 | 31/151 | 45/151 | 229 | 159 | 0.70 |
| loop | 189 | 157 | 0.83 | 472 | 386 | 60/301 | 76/301 | 217 | 182 | 0.84 |
| speed_1p5 | 160 | 121 | 0.76 | 669 | 413 | 22/101 | 43/101 | 234 | 158 | 0.68 |
| later_start_a | 144 | 97 | 0.67 | 513 | 304 | 28/106 | 56/106 | 200 | 127 | 0.64 |
| noise_s0 | 133 | 92 | 0.69 | 544 | 310 | 51/151 | 81/151 | 193 | 123 | 0.64 |
| noise_s1 | 131 | 98 | 0.75 | 442 | 319 | 58/151 | 79/151 | 177 | 125 | 0.71 |
| noise_s2 | 130 | 82 | 0.63 | 651 | 321 | 58/151 | 87/151 | 188 | 114 | 0.61 |
| noise_s3 | 136 | 87 | 0.64 | 447 | 241 | 48/151 | 89/151 | 186 | 109 | 0.59 |
| noise_s4 | 136 | 95 | 0.70 | 513 | 293 | 52/151 | 80/151 | 194 | 121 | 0.62 |
| noise_s5 | 123 | 88 | 0.72 | 371 | 259 | 59/151 | 92/151 | 154 | 107 | 0.69 |
| no_bottom_bias | 159 | 122 | 0.77 | 547 | 349 | 33/151 | 57/151 | 221 | 158 | 0.71 |
| **mean** | 149 | 107 | 0.72 | 519 | 322 | | | 199 | **135** | 0.67 |
