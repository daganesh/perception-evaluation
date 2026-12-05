# Real-time mode: work, paths and wall time, `it073_rt_cheap_fits` against `it072_rt_batched_jacobian`

Commits: default `aee2e22a2ee1`, rt `c20772b33db7`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 1.01): mean ratio **0.786**: met
* RR3 (ratio > 1.01): not triggered

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 852 | 709 | 0.832 | 10.2 | 9.8 | 5.2 | 5.2 | 6.9 | 2148 / 5799 (default 2430 / 5799) | 935 |
| loop | 644 | 523 | 0.812 | 8.5 | 8.3 | 4.7 | 4.7 | 6.9 | 1367 / 5799 (default 1616 / 5799) | 1938 |
| speed_1p5 | 898 | 718 | 0.800 | 10.5 | 10.0 | 5.4 | 5.3 | 6.9 | 2374 / 5271 (default 3420 / 5271) | 606 |
| later_start_a | 792 | 625 | 0.790 | 9.0 | 8.5 | 4.8 | 4.8 | 6.5 | 1429 / 7076 (default 2436 / 7076) | 590 |
| noise_s0 | 677 | 546 | 0.806 | 7.9 | 7.6 | 4.2 | 4.2 | 5.0 | 1652 / 3954 (default 1988 / 3954) | 666 |
| noise_s1 | 697 | 527 | 0.756 | 7.9 | 7.5 | 4.1 | 4.1 | 5.0 | 1554 / 5207 (default 2253 / 5207) | 652 |
| noise_s2 | 671 | 511 | 0.762 | 7.2 | 6.8 | 3.9 | 3.9 | 4.8 | 2031 / 5361 (default 2867 / 5361) | 628 |
| noise_s3 | 670 | 510 | 0.762 | 7.3 | 6.9 | 3.9 | 3.9 | 4.9 | 1637 / 3513 (default 2008 / 3846) | 639 |
| noise_s4 | 694 | 523 | 0.754 | 7.3 | 7.0 | 3.9 | 4.0 | 4.8 | 1602 / 4335 (default 1924 / 4335) | 632 |
| noise_s5 | 630 | 496 | 0.786 | 7.4 | 7.0 | 4.0 | 4.0 | 4.8 | 1496 / 4665 (default 1689 / 4665) | 629 |
| no_bottom_bias | 782 | 613 | 0.784 | 8.8 | 8.4 | 4.9 | 4.9 | 6.9 | 1889 / 6840 (default 2484 / 6840) | 935 |
| **mean** | 728 | 573 | **0.786** | 8.4 | 8.0 | 4.4 | 4.4 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 233 -> 184, mean ratio 0.787.

## Paths (every box attributed to a static track)

| variant | boxes | skip | refine | full | full, by reason |
|---|---|---|---|---|---|
| identity | 1043 | 265 (25%) | 415 (40%) | 363 (35%) | unsettled 175, young 108, innovation 50, backstop 23, viewpoint 7 |
| loop | 2082 | 667 (32%) | 854 (41%) | 561 (27%) | unsettled 255, young 144, innovation 95, backstop 54, viewpoint 13 |
| speed_1p5 | 699 | 160 (23%) | 311 (44%) | 228 (33%) | young 93, unsettled 78, innovation 35, viewpoint 12, backstop 10 |
| later_start_a | 686 | 172 (25%) | 318 (46%) | 196 (29%) | young 96, innovation 43, unsettled 35, backstop 17, viewpoint 5 |
| noise_s0 | 761 | 133 (17%) | 366 (48%) | 262 (34%) | young 95, innovation 87, unsettled 68, backstop 8, viewpoint 4 |
| noise_s1 | 750 | 127 (17%) | 368 (49%) | 255 (34%) | young 98, innovation 79, unsettled 65, backstop 7, viewpoint 6 |
| noise_s2 | 724 | 132 (18%) | 379 (52%) | 213 (29%) | young 96, innovation 76, unsettled 29, viewpoint 6, backstop 6 |
| noise_s3 | 733 | 151 (21%) | 346 (47%) | 236 (32%) | young 94, innovation 68, unsettled 55, viewpoint 11, backstop 8 |
| noise_s4 | 731 | 130 (18%) | 372 (51%) | 229 (31%) | young 99, innovation 77, unsettled 39, backstop 9, viewpoint 5 |
| noise_s5 | 724 | 124 (17%) | 375 (52%) | 225 (31%) | young 95, innovation 74, unsettled 41, viewpoint 10, backstop 5 |
| no_bottom_bias | 1043 | 310 (30%) | 470 (45%) | 263 (25%) | young 108, unsettled 68, innovation 56, backstop 25, viewpoint 6 |
| **all** | 9976 | 2371 (24%) | 4574 (46%) | 3031 (30%) | young 1126, unsettled 908, innovation 740, backstop 172, viewpoint 85 |

Refine fits with the sizes kept (`freeze_size`): 0 of 4574.

Per image: `it073_rt_cheap_fits_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[0.61, 0.78, 0.75], [3.19, 1.82, 1.15]], rt [[0.71, 0.97, 1.02], [2.95, 1.79, 1.32]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 141 | 122 | 333 | 311 | 542 | 557 | 45/151 | 61/151 | 0.191 | 0.189 |
| loop | 150 | 116 | 349 | 329 | 633 | 547 | 80/301 | 136/301 | 0.265 | 0.256 |
| speed_1p5 | 116 | 85 | 365 | 310 | 477 | 537 | 43/101 | 59/101 | 0.161 | 0.162 |
| later_start_a | 95 | 71 | 294 | 278 | 681 | 743 | 59/106 | 70/106 | 0.156 | 0.166 |
| noise_s0 | 90 | 68 | 309 | 291 | 381 | 437 | 83/151 | 96/151 | 0.180 | 0.183 |
| noise_s1 | 87 | 64 | 294 | 280 | 486 | 529 | 84/151 | 100/151 | 0.165 | 0.179 |
| noise_s2 | 78 | 50 | 305 | 259 | 476 | 529 | 89/151 | 106/151 | 0.160 | 0.167 |
| noise_s3 | 87 | 60 | 251 | 230 | 390 | 329 | 89/151 | 106/151 | 0.168 | 0.163 |
| noise_s4 | 91 | 65 | 273 | 256 | 448 | 437 | 82/151 | 102/151 | 0.165 | 0.170 |
| noise_s5 | 88 | 62 | 254 | 247 | 414 | 464 | 90/151 | 102/151 | 0.167 | 0.172 |
| no_bottom_bias | 115 | 95 | 358 | 288 | 665 | 680 | 56/151 | 80/151 | 0.196 | 0.184 |
| **mean** | 103 | 78 | 308 | 280 | | | | | 0.179 | 0.181 |

## Paired repeat (`experiments/runs/_timing/it073_rt_cheap_fits_jobs1`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 139 | 116 | 0.83 | 323 | 303 | 48/151 | 62/151 | 157 | 133 | 0.85 |
| loop | 156 | 126 | 0.81 | 382 | 333 | 74/301 | 132/301 | 181 | 138 | 0.76 |
| speed_1p5 | 116 | 81 | 0.70 | 386 | 315 | 44/101 | 62/101 | 142 | 113 | 0.80 |
| later_start_a | 94 | 77 | 0.82 | 274 | 274 | 59/106 | 69/106 | 120 | 106 | 0.88 |
| noise_s0 | 91 | 66 | 0.72 | 322 | 280 | 83/151 | 100/151 | 121 | 96 | 0.79 |
| noise_s1 | 93 | 61 | 0.66 | 304 | 248 | 81/151 | 97/151 | 118 | 92 | 0.78 |
| noise_s2 | 83 | 45 | 0.54 | 319 | 245 | 91/151 | 109/151 | 111 | 81 | 0.73 |
| noise_s3 | 88 | 62 | 0.70 | 251 | 235 | 90/151 | 106/151 | 111 | 84 | 0.76 |
| noise_s4 | 91 | 64 | 0.71 | 261 | 260 | 85/151 | 102/151 | 112 | 90 | 0.80 |
| noise_s5 | 87 | 60 | 0.69 | 259 | 237 | 94/151 | 101/151 | 109 | 84 | 0.77 |
| no_bottom_bias | 114 | 89 | 0.78 | 360 | 276 | 56/151 | 84/151 | 152 | 110 | 0.73 |
| **mean** | 105 | 77 | 0.72 | 313 | 273 | | | 130 | **102** | 0.79 |
