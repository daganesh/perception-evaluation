# Real-time mode: work, paths and wall time, `it075_rt_innovation_twice` against `it074_rt_no_redundant_work`

Commits: default `9c447e47c797`, rt `0f1415faf769`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 1.01): mean ratio **0.935**: met
* RR3 (ratio > 1.01): not triggered

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 627 | 607 | 0.968 | 9.8 | 9.5 | 5.2 | 5.2 | 6.9 | 1906 / 5137 (default 1906 / 5137) | 935 |
| loop | 462 | 443 | 0.958 | 8.3 | 8.0 | 4.7 | 4.7 | 6.9 | 1247 / 5137 (default 1207 / 5137) | 1938 |
| speed_1p5 | 635 | 594 | 0.935 | 10.0 | 9.5 | 5.3 | 5.4 | 6.9 | 2099 / 4660 (default 2099 / 4660) | 606 |
| later_start_a | 553 | 526 | 0.951 | 8.5 | 8.1 | 4.8 | 4.8 | 6.5 | 1436 / 6274 (default 1269 / 6274) | 590 |
| noise_s0 | 482 | 436 | 0.904 | 7.6 | 6.9 | 4.2 | 4.2 | 5.0 | 1292 / 3503 (default 1463 / 3503) | 666 |
| noise_s1 | 466 | 411 | 0.884 | 7.5 | 6.7 | 4.1 | 4.1 | 5.0 | 1269 / 4621 (default 1378 / 4621) | 652 |
| noise_s2 | 452 | 417 | 0.923 | 6.8 | 6.4 | 3.9 | 4.0 | 4.8 | 1804 / 4746 (default 1804 / 4746) | 628 |
| noise_s3 | 451 | 439 | 0.973 | 6.9 | 6.6 | 3.9 | 3.9 | 4.9 | 1462 / 3111 (default 1457 / 3111) | 639 |
| noise_s4 | 463 | 433 | 0.935 | 7.0 | 6.6 | 4.0 | 3.9 | 4.8 | 1424 / 3850 (default 1424 / 3850) | 632 |
| noise_s5 | 438 | 378 | 0.864 | 7.0 | 6.4 | 4.0 | 4.0 | 4.8 | 1198 / 4138 (default 1330 / 4138) | 629 |
| no_bottom_bias | 543 | 536 | 0.989 | 8.4 | 8.3 | 4.9 | 4.9 | 6.9 | 1632 / 6053 (default 1682 / 6053) | 935 |
| **mean** | 506 | 474 | **0.935** | 8.0 | 7.6 | 4.4 | 4.5 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 159 -> 150, mean ratio 0.940.

## Paths (every box attributed to a static track)

| variant | boxes | skip | refine | full | full, by reason |
|---|---|---|---|---|---|
| identity | 1043 | 265 (25%) | 452 (43%) | 326 (31%) | unsettled 165, young 108, backstop 32, innovation 11, viewpoint 10 |
| loop | 2082 | 661 (32%) | 924 (44%) | 497 (24%) | unsettled 243, young 144, backstop 74, viewpoint 19, innovation 17 |
| speed_1p5 | 699 | 156 (22%) | 344 (49%) | 199 (28%) | young 93, unsettled 69, backstop 16, viewpoint 15, innovation 6 |
| later_start_a | 686 | 172 (25%) | 350 (51%) | 164 (24%) | young 96, unsettled 32, backstop 19, innovation 11, viewpoint 6 |
| noise_s0 | 761 | 133 (17%) | 428 (56%) | 200 (26%) | young 95, unsettled 58, backstop 19, innovation 18, viewpoint 10 |
| noise_s1 | 750 | 129 (17%) | 425 (57%) | 196 (26%) | young 98, unsettled 53, backstop 20, viewpoint 13, innovation 12 |
| noise_s2 | 724 | 124 (17%) | 430 (59%) | 170 (23%) | young 96, unsettled 24, innovation 17, backstop 17, viewpoint 16 |
| noise_s3 | 733 | 145 (20%) | 390 (53%) | 198 (27%) | young 94, unsettled 58, backstop 21, innovation 13, viewpoint 12 |
| noise_s4 | 731 | 135 (18%) | 414 (57%) | 182 (25%) | young 99, unsettled 36, innovation 18, backstop 18, viewpoint 11 |
| noise_s5 | 724 | 125 (17%) | 443 (61%) | 156 (22%) | young 95, backstop 21, unsettled 20, innovation 12, viewpoint 8 |
| no_bottom_bias | 1043 | 299 (29%) | 503 (48%) | 241 (23%) | young 108, unsettled 79, backstop 32, viewpoint 12, innovation 10 |
| **all** | 9976 | 2344 (23%) | 5103 (51%) | 2529 (25%) | young 1126, unsettled 837, backstop 289, innovation 145, viewpoint 132 |

Refine fits with the sizes kept (`freeze_size`): 0 of 5103.

Per image: `it075_rt_innovation_twice_rt_report_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[1.0, 1.0, 1.07], [2.89, 1.72, 1.33]], rt [[0.79, 0.96, 1.09], [2.78, 1.62, 1.31]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 110 | 93 | 271 | 280 | 493 | 493 | 70/151 | 80/151 | 0.191 | 0.189 |
| loop | 109 | 89 | 303 | 275 | 511 | 586 | 139/301 | 164/301 | 0.268 | 0.255 |
| speed_1p5 | 75 | 73 | 281 | 257 | 479 | 412 | 68/101 | 66/101 | 0.163 | 0.158 |
| later_start_a | 64 | 56 | 224 | 240 | 620 | 673 | 75/106 | 81/106 | 0.155 | 0.156 |
| noise_s0 | 57 | 48 | 253 | 212 | 351 | 331 | 102/151 | 109/151 | 0.177 | 0.169 |
| noise_s1 | 58 | 46 | 221 | 189 | 431 | 487 | 107/151 | 120/151 | 0.172 | 0.167 |
| noise_s2 | 41 | 40 | 219 | 227 | 428 | 445 | 114/151 | 124/151 | 0.159 | 0.162 |
| noise_s3 | 56 | 55 | 216 | 200 | 324 | 323 | 114/151 | 119/151 | 0.166 | 0.162 |
| noise_s4 | 56 | 50 | 216 | 201 | 357 | 376 | 106/151 | 118/151 | 0.170 | 0.160 |
| noise_s5 | 57 | 40 | 217 | 180 | 408 | 453 | 108/151 | 121/151 | 0.175 | 0.168 |
| no_bottom_bias | 81 | 67 | 281 | 276 | 599 | 573 | 90/151 | 96/151 | 0.195 | 0.186 |
| **mean** | 69 | 60 | 245 | 231 | | | | | 0.181 | 0.176 |

## Paired repeat (`experiments/runs/_timing/it075_rt_innovation_twice_jobs1`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 108 | 89 | 0.83 | 272 | 276 | 70/151 | 80/151 | 118 | 114 | 0.96 |
| loop | 104 | 90 | 0.87 | 284 | 286 | 145/301 | 161/301 | 120 | 115 | 0.95 |
| speed_1p5 | 75 | 70 | 0.93 | 279 | 270 | 68/101 | 72/101 | 101 | 91 | 0.90 |
| later_start_a | 60 | 54 | 0.89 | 239 | 233 | 74/106 | 81/106 | 86 | 80 | 0.93 |
| noise_s0 | 59 | 48 | 0.81 | 248 | 206 | 102/151 | 110/151 | 83 | 73 | 0.88 |
| noise_s1 | 55 | 44 | 0.79 | 202 | 179 | 110/151 | 120/151 | 75 | 66 | 0.88 |
| noise_s2 | 42 | 40 | 0.95 | 211 | 207 | 113/151 | 119/151 | 73 | 68 | 0.93 |
| noise_s3 | 60 | 54 | 0.90 | 211 | 189 | 109/151 | 117/151 | 77 | 72 | 0.94 |
| noise_s4 | 52 | 45 | 0.87 | 196 | 195 | 110/151 | 119/151 | 73 | 68 | 0.93 |
| noise_s5 | 55 | 41 | 0.75 | 216 | 191 | 109/151 | 122/151 | 75 | 62 | 0.83 |
| no_bottom_bias | 80 | 69 | 0.86 | 264 | 284 | 92/151 | 95/151 | 102 | 105 | 1.03 |
| **mean** | 68 | 58 | 0.86 | 238 | 229 | | | 89 | **83** | 0.92 |
