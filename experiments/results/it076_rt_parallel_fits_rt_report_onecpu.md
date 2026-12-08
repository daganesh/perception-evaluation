# Real-time mode: work, paths and wall time, `it076_rt_parallel_fits` against `it074_rt_no_redundant_work`

Commits: default `9c447e47c797`, rt `4e627e275151`. Every-image runs, 11 variants. Work is counted from the traces (deterministic); wall time is from a shared machine.

## Criteria

* RA1 (ratio <= 1.01): mean ratio **1.000**: met
* RR3 (ratio > 1.01): not triggered

## Work per step (deterministic)

| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 627 | 627 | 1.000 | 9.8 | 9.8 | 5.2 | 5.2 | 6.9 | 1906 / 5137 (default 1906 / 5137) | 935 |
| loop | 462 | 462 | 1.000 | 8.3 | 8.3 | 4.7 | 4.7 | 6.9 | 1207 / 5137 (default 1207 / 5137) | 1938 |
| speed_1p5 | 635 | 635 | 1.000 | 10.0 | 10.0 | 5.3 | 5.3 | 6.9 | 2099 / 4660 (default 2099 / 4660) | 606 |
| later_start_a | 553 | 553 | 1.000 | 8.5 | 8.5 | 4.8 | 4.8 | 6.5 | 1269 / 6274 (default 1269 / 6274) | 590 |
| noise_s0 | 482 | 482 | 1.000 | 7.6 | 7.6 | 4.2 | 4.2 | 5.0 | 1463 / 3503 (default 1463 / 3503) | 666 |
| noise_s1 | 466 | 466 | 1.000 | 7.5 | 7.5 | 4.1 | 4.1 | 5.0 | 1378 / 4621 (default 1378 / 4621) | 652 |
| noise_s2 | 452 | 452 | 1.000 | 6.8 | 6.8 | 3.9 | 3.9 | 4.8 | 1804 / 4746 (default 1804 / 4746) | 628 |
| noise_s3 | 451 | 451 | 1.000 | 6.9 | 6.9 | 3.9 | 3.9 | 4.9 | 1457 / 3111 (default 1457 / 3111) | 639 |
| noise_s4 | 463 | 463 | 1.000 | 7.0 | 7.0 | 4.0 | 4.0 | 4.8 | 1424 / 3850 (default 1424 / 3850) | 632 |
| noise_s5 | 438 | 438 | 1.000 | 7.0 | 7.0 | 4.0 | 4.0 | 4.8 | 1330 / 4138 (default 1330 / 4138) | 629 |
| no_bottom_bias | 543 | 543 | 1.000 | 8.4 | 8.4 | 4.9 | 4.9 | 6.9 | 1682 / 6053 (default 1682 / 6053) | 935 |
| **mean** | 506 | 506 | **1.000** | 8.0 | 8.0 | 4.4 | 4.4 | 5.8 | | |

Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): 159 -> 159, mean ratio 1.000.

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

Per image: `it076_rt_parallel_fits_rt_report_onecpu_paths.json`.

## Wall time per step (recorded runs; each run under its own load)

Load averages (start, end): default [[1.0, 1.0, 1.07], [2.89, 1.72, 1.33]], rt [[3.4, 4.17, 3.17], [3.37, 4.01, 3.26]].

| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | ms per residual evaluation: default | rt |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 110 | 78 | 271 | 167 | 493 | 289 | 70/151 | 96/151 | 0.191 | 0.130 |
| loop | 109 | 78 | 303 | 204 | 511 | 342 | 139/301 | 179/301 | 0.268 | 0.197 |
| speed_1p5 | 75 | 60 | 281 | 161 | 479 | 237 | 68/101 | 77/101 | 0.163 | 0.117 |
| later_start_a | 64 | 48 | 224 | 144 | 620 | 260 | 75/106 | 90/106 | 0.155 | 0.112 |
| noise_s0 | 57 | 52 | 253 | 148 | 351 | 175 | 102/151 | 118/151 | 0.177 | 0.129 |
| noise_s1 | 58 | 43 | 221 | 153 | 431 | 301 | 107/151 | 119/151 | 0.172 | 0.131 |
| noise_s2 | 41 | 34 | 219 | 128 | 428 | 182 | 114/151 | 123/151 | 0.159 | 0.117 |
| noise_s3 | 56 | 47 | 216 | 150 | 324 | 192 | 114/151 | 121/151 | 0.166 | 0.131 |
| noise_s4 | 56 | 49 | 216 | 149 | 357 | 226 | 106/151 | 124/151 | 0.170 | 0.127 |
| noise_s5 | 57 | 36 | 217 | 152 | 408 | 206 | 108/151 | 120/151 | 0.175 | 0.130 |
| no_bottom_bias | 81 | 63 | 281 | 173 | 599 | 294 | 90/151 | 104/151 | 0.195 | 0.139 |
| **mean** | 69 | 54 | 245 | 157 | | | | | 0.181 | 0.133 |

## Paired repeat (`experiments/runs/_timing/it076_rt_parallel_fits_onecpu`): both settings side by side under one load

Work per step identical to the recorded runs on every variant and both settings: **True**.

| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | mean ms: default | rt | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 110 | 112 | 1.01 | 286 | 299 | 72/151 | 69/151 | 122 | 126 | 1.03 |
| loop | 107 | 105 | 0.98 | 288 | 292 | 143/301 | 148/301 | 122 | 119 | 0.98 |
| speed_1p5 | 74 | 73 | 0.98 | 268 | 264 | 69/101 | 69/101 | 101 | 97 | 0.96 |
| later_start_a | 61 | 62 | 1.02 | 223 | 227 | 74/106 | 74/106 | 85 | 85 | 0.99 |
| noise_s0 | 60 | 63 | 1.04 | 243 | 249 | 102/151 | 99/151 | 84 | 90 | 1.08 |
| noise_s1 | 57 | 55 | 0.97 | 207 | 203 | 107/151 | 106/151 | 79 | 79 | 1.00 |
| noise_s2 | 40 | 43 | 1.08 | 221 | 209 | 111/151 | 111/151 | 74 | 73 | 0.97 |
| noise_s3 | 59 | 57 | 0.96 | 224 | 218 | 114/151 | 112/151 | 77 | 77 | 1.00 |
| noise_s4 | 54 | 56 | 1.04 | 203 | 210 | 106/151 | 109/151 | 77 | 79 | 1.03 |
| noise_s5 | 50 | 51 | 1.02 | 227 | 216 | 111/151 | 111/151 | 75 | 76 | 1.02 |
| no_bottom_bias | 80 | 80 | 1.00 | 262 | 258 | 91/151 | 92/151 | 102 | 99 | 0.98 |
| **mean** | 68 | 69 | 1.01 | 241 | 241 | | | 91 | **91** | 1.00 |
