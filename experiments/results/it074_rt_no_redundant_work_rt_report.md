# Real-time mode: work, paths and wall time, `it074_rt_no_redundant_work` against `it073_rt_cheap_fits`

Commits: default `c20772b33db7`, rt `9c447e47c797`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 1.01): mean ratio **0.884**: met
* RR3 (ratio > 1.01): not triggered

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 709 | 627 | 0.884 | 9.8 | 9.8 | 5.2 | 5.2 | 6.9 | 1906 / 5137 (default 2148 / 5799) | 935 |
| loop | 523 | 462 | 0.883 | 8.3 | 8.3 | 4.7 | 4.7 | 6.9 | 1207 / 5137 (default 1367 / 5799) | 1938 |
| speed_1p5 | 718 | 635 | 0.884 | 10.0 | 10.0 | 5.3 | 5.3 | 6.9 | 2099 / 4660 (default 2374 / 5271) | 606 |
| later_start_a | 625 | 553 | 0.885 | 8.5 | 8.5 | 4.8 | 4.8 | 6.5 | 1269 / 6274 (default 1429 / 7076) | 590 |
| noise_s0 | 546 | 482 | 0.884 | 7.6 | 7.6 | 4.2 | 4.2 | 5.0 | 1463 / 3503 (default 1652 / 3954) | 666 |
| noise_s1 | 527 | 466 | 0.884 | 7.5 | 7.5 | 4.1 | 4.1 | 5.0 | 1378 / 4621 (default 1554 / 5207) | 652 |
| noise_s2 | 511 | 452 | 0.884 | 6.8 | 6.8 | 3.9 | 3.9 | 4.8 | 1804 / 4746 (default 2031 / 5361) | 628 |
| noise_s3 | 510 | 451 | 0.884 | 6.9 | 6.9 | 3.9 | 3.9 | 4.9 | 1457 / 3111 (default 1637 / 3513) | 639 |
| noise_s4 | 523 | 463 | 0.884 | 7.0 | 7.0 | 4.0 | 4.0 | 4.8 | 1424 / 3850 (default 1602 / 4335) | 632 |
| noise_s5 | 496 | 438 | 0.884 | 7.0 | 7.0 | 4.0 | 4.0 | 4.8 | 1330 / 4138 (default 1496 / 4665) | 629 |
| no_bottom_bias | 613 | 543 | 0.885 | 8.4 | 8.4 | 4.9 | 4.9 | 6.9 | 1682 / 6053 (default 1889 / 6840) | 935 |
| **mean** | 573 | 506 | **0.884** | 8.0 | 8.0 | 4.4 | 4.4 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 184 -> 159, mean ratio 0.866.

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

Per image: `it074_rt_no_redundant_work_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[0.71, 0.97, 1.02], [2.95, 1.79, 1.32]], rt [[1.0, 1.0, 1.07], [2.89, 1.72, 1.33]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 122 | 110 | 311 | 271 | 557 | 493 | 61/151 | 70/151 | 0.189 | 0.191 |
| loop | 116 | 109 | 329 | 303 | 547 | 511 | 136/301 | 139/301 | 0.256 | 0.268 |
| speed_1p5 | 85 | 75 | 310 | 281 | 537 | 479 | 59/101 | 68/101 | 0.162 | 0.163 |
| later_start_a | 71 | 64 | 278 | 224 | 743 | 620 | 70/106 | 75/106 | 0.166 | 0.155 |
| noise_s0 | 68 | 57 | 291 | 253 | 437 | 351 | 96/151 | 102/151 | 0.183 | 0.177 |
| noise_s1 | 64 | 58 | 280 | 221 | 529 | 431 | 100/151 | 107/151 | 0.179 | 0.172 |
| noise_s2 | 50 | 41 | 259 | 219 | 529 | 428 | 106/151 | 114/151 | 0.167 | 0.159 |
| noise_s3 | 60 | 56 | 230 | 216 | 329 | 324 | 106/151 | 114/151 | 0.163 | 0.166 |
| noise_s4 | 65 | 56 | 256 | 216 | 437 | 357 | 102/151 | 106/151 | 0.170 | 0.170 |
| noise_s5 | 62 | 57 | 247 | 217 | 464 | 408 | 102/151 | 108/151 | 0.172 | 0.175 |
| no_bottom_bias | 95 | 81 | 288 | 281 | 680 | 599 | 80/151 | 90/151 | 0.184 | 0.195 |
| **mean** | 78 | 69 | 280 | 245 | | | | | 0.181 | 0.181 |

## Paired repeat (`experiments/runs/_timing/it074_rt_no_redundant_work_jobs1`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 116 | 104 | 0.89 | 310 | 280 | 62/151 | 73/151 | 134 | 119 | 0.89 |
| loop | 114 | 109 | 0.96 | 311 | 289 | 138/301 | 143/301 | 128 | 121 | 0.94 |
| speed_1p5 | 80 | 77 | 0.97 | 312 | 283 | 60/101 | 67/101 | 112 | 104 | 0.93 |
| later_start_a | 64 | 63 | 0.97 | 255 | 231 | 74/106 | 74/106 | 95 | 86 | 0.91 |
| noise_s0 | 65 | 60 | 0.92 | 285 | 242 | 98/151 | 101/151 | 96 | 85 | 0.89 |
| noise_s1 | 63 | 55 | 0.87 | 220 | 217 | 100/151 | 107/151 | 86 | 78 | 0.91 |
| noise_s2 | 44 | 40 | 0.92 | 231 | 210 | 112/151 | 113/151 | 76 | 71 | 0.93 |
| noise_s3 | 59 | 58 | 0.98 | 228 | 213 | 109/151 | 113/151 | 79 | 75 | 0.94 |
| noise_s4 | 58 | 59 | 1.01 | 223 | 202 | 106/151 | 110/151 | 84 | 75 | 0.90 |
| noise_s5 | 59 | 52 | 0.88 | 238 | 215 | 107/151 | 106/151 | 83 | 76 | 0.91 |
| no_bottom_bias | 98 | 85 | 0.87 | 307 | 277 | 79/151 | 89/151 | 115 | 105 | 0.91 |
| **mean** | 75 | 69 | 0.93 | 266 | 242 | | | 99 | **90** | 0.91 |
