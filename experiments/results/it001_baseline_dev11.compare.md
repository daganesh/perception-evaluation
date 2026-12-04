# it001_baseline_dev11 vs parent it000_baseline_refactor and baseline -

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

- Hypothesis: The baseline settings on the 11 development variants (the 8 old ones and noise_s3..s5) change nothing on the old 8: the solver is deterministic and the old variants are built unchanged.
- Expected effect: Every non-time metric of the 8 old variants equals it000's; byte-identical to baseline/solve.py on all 11. The six-seed spread is at least the three-seed spread. Serves as the baseline of every phase 2 comparison.
- Code: fec87a695f8e; inputs: dev; held out, not run: reversed, later_start_b
- Byte-identical to baseline/solve.py: True
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| B1 | True | Byte-identical to baseline/solve.py on every dev variant. | reproduction: True |
| B2 | True | The identity variant reproduces session_a and the recorded baseline summary. | identity_validation: True |
| B3 | True | Every non-time metric, per-object record and episode of the variants shared with the parent is equal. | 8 shared variants: every record equal |

## Guardrail regressions (detection, memory, ids)

None.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (= / -) | 0.330 (= / -) | 0.239 (= / -) | 0.092 (= / -) | 0.117 (= / -) | 25 (= / -) | 80 (= / -) | 7 (= / -) | 1 (= / -) | 0 (= / -) | 6 (= / -) | 0 (= / -) | 95.240 (+11.020 / -) |
| loop | 0.097 (= / -) | 0.316 (= / -) | 0.252 (= / -) | 0.071 (= / -) | 0.114 (= / -) | 25 (= / -) | 169 (= / -) | 17 (= / -) | 6 (= / -) | 12 (= / -) | 6 (= / -) | 0 (= / -) | 235.4 (+29.830 / -) |
| speed_1p5 | 0.140 (= / -) | 0.434 (= / -) | 0.281 (= / -) | 0.121 (= / -) | 0.124 (= / -) | 9 (= / -) | 99 (= / -) | 8 (= / -) | 2 (= / -) | 1 (= / -) | 7 (= / -) | 0 (= / -) | 54.620 (+0.950 / -) |
| later_start_a | 0.111 (= / -) | 0.288 (= / -) | 0.280 (= / -) | 0.115 (= / -) | 0.183 (= / -) | 7 (= / -) | 63 (= / -) | 7 (= / -) | 1 (= / -) | 0 (= / -) | 8 (= / -) | 0 (= / -) | 67.320 (+11.030 / -) |
| noise_s0 | 0.134 (= / -) | 0.378 (= / -) | 0.398 (= / -) | 0.106 (= / -) | 0.198 (= / -) | 14 (= / -) | 135 (= / -) | 0 (= / -) | 0 (= / -) | 0 (= / -) | 8 (= / -) | 0 (= / -) | 65.760 (+2.760 / -) |
| noise_s1 | 0.129 (= / -) | 0.361 (= / -) | 0.296 (= / -) | 0.103 (= / -) | 0.138 (= / -) | 5 (= / -) | 150 (= / -) | 7 (= / -) | 1 (= / -) | 0 (= / -) | 11 (= / -) | 0 (= / -) | 70.620 (+10.120 / -) |
| noise_s2 | 0.144 (= / -) | 0.384 (= / -) | 0.317 (= / -) | 0.116 (= / -) | 0.182 (= / -) | 10 (= / -) | 150 (= / -) | 0 (= / -) | 0 (= / -) | 1 (= / -) | 12 (= / -) | 0 (= / -) | 70.440 (+9.610 / -) |
| noise_s3 | 0.148 (- / -) | 0.366 (- / -) | 0.447 (- / -) | 0.129 (- / -) | 0.359 (- / -) | 10 (- / -) | 149 (- / -) | 0 (- / -) | 0 (- / -) | 0 (- / -) | 14 (- / -) | 1 (- / -) | 65.840 (- / -) |
| noise_s4 | 0.177 (- / -) | 0.564 (- / -) | 0.416 (- / -) | 0.161 (- / -) | 0.333 (- / -) | 14 (- / -) | 150 (- / -) | 7 (- / -) | 1 (- / -) | 0 (- / -) | 15 (- / -) | 1 (- / -) | 66.010 (- / -) |
| noise_s5 | 0.136 (- / -) | 0.327 (- / -) | 0.291 (- / -) | 0.124 (- / -) | 0.132 (- / -) | 14 (- / -) | 150 (- / -) | 0 (- / -) | 0 (- / -) | 0 (- / -) | 12 (- / -) | 0 (- / -) | 67.850 (- / -) |
| no_bottom_bias | 0.223 (= / -) | 0.485 (= / -) | 0.312 (= / -) | 0.187 (= / -) | 0.125 (= / -) | 9 (= / -) | 121 (= / -) | 7 (= / -) | 1 (= / -) | 0 (= / -) | 6 (= / -) | 0 (= / -) | 110.5 (+25.400 / -) |

## Accuracy worse than parent (any amount)

None.

## Objects that changed vs parent (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Objects that changed vs baseline (wrong-yaw images >= 5, position >= 0.03 m, or flips)

None.

## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration

- **identity**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-15.0 s (19). Extra person: 9.8-10.4 s (7).
- **loop**: wrong yaw: row_2 0.1-0.4 s (4), row_2 0.6-3.3 s (28), side_1 1.2-1.2 s (1), row_5 3.0-10.9 s (80), row_6 5.4-5.4 s (1), row_6 5.6-6.4 s (9), row_6 6.7-6.7 s (1), row_6 7.2-7.2 s (1), row_6 7.4-7.5 s (2), side_3 7.4-8.0 s (7), row_6 7.7-7.8 s (2), side_3 13.1-13.3 s (3), row_5 13.2-30.0 s (169). Extra person: 9.8-10.4 s (7), 15.3-15.5 s (3), 20.4-21.0 s (7).
- **speed_1p5**: wrong yaw: row_5 0.2-10.0 s (99), side_1 0.6-0.8 s (3), row_2 3.2-3.4 s (3), row_6 4.1-4.1 s (1), side_3 4.8-5.3 s (6). Extra person: 6.5-7.2 s (8).
- **later_start_a**: wrong yaw: row_5 0.1-6.3 s (63), side_3 0.1-2.0 s (20), side_3 2.2-6.9 s (48), row_5 8.6-10.5 s (20), side_3 8.6-8.8 s (3). Extra person: 5.3-5.9 s (7).
- **noise_s0**: wrong yaw: side_3 0.0-0.1 s (2), row_2 0.1-0.4 s (4), side_1 0.3-0.6 s (4), side_1 1.2-1.4 s (3), row_5 1.6-15.0 s (135), row_6 4.1-8.3 s (43), side_3 5.3-6.2 s (10), side_3 7.9-8.0 s (2), back_2 8.7-15.0 s (64). Extra person: none.
- **noise_s1**: wrong yaw: row_5 0.1-15.0 s (150), side_1 0.1-0.5 s (5), side_3 6.7-8.0 s (14), side_3 12.6-14.2 s (17). Extra person: 9.8-10.4 s (7).
- **noise_s2**: wrong yaw: row_2 0.1-0.4 s (4), row_5 0.1-15.0 s (150), side_1 0.9-1.4 s (6), row_6 6.2-6.2 s (1), side_3 7.2-14.8 s (77), row_6 7.7-8.3 s (7). Extra person: none.
- **noise_s3**: wrong yaw: row_5 0.2-15.0 s (149), side_1 1.4-15.0 s (137), row_6 4.4-8.8 s (45), back_2 6.8-15.0 s (83), side_3 7.2-11.4 s (43), row_6 9.1-10.6 s (16), side_3 12.9-13.6 s (8). Extra person: none.
- **noise_s4**: wrong yaw: row_5 0.1-15.0 s (150), side_1 1.1-15.0 s (140), back_2 3.0-11.3 s (84), row_2 5.0-5.5 s (6), row_6 5.6-5.7 s (2), row_6 6.2-6.6 s (5), row_6 6.8-6.9 s (2), side_3 7.9-11.4 s (36), side_3 12.9-14.8 s (20). Extra person: 9.8-10.4 s (7).
- **noise_s5**: wrong yaw: row_5 0.1-15.0 s (150), back_2 0.2-0.2 s (1), row_2 0.3-0.4 s (2), row_2 4.8-5.0 s (3), row_6 5.3-5.4 s (2), row_6 6.1-6.3 s (3), side_3 7.5-7.6 s (2), side_3 12.6-13.9 s (14). Extra person: none.
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [1.98, 1.86, 1.73], end [32.76, 35.61, 23.8].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 95.240 | 96.380 | 614.4 | 1063.4 | 1205.5 | - |
| loop | 235.4 | 243.9 | 729.1 | 1628.1 | 2050.4 | - |
| speed_1p5 | 54.620 | 55.420 | 495.6 | 1042.9 | 1246.8 | - |
| later_start_a | 67.320 | 68.390 | 585.5 | 1110.7 | 2114.8 | - |
| noise_s0 | 65.760 | 66.450 | 439.0 | 803.4 | 1010.6 | - |
| noise_s1 | 70.620 | 70.160 | 462.1 | 823.4 | 1313.6 | - |
| noise_s2 | 70.440 | 68.870 | 413.9 | 957.8 | 1643.8 | - |
| noise_s3 | 65.840 | 64.640 | 400.9 | 812.0 | 1094.0 | - |
| noise_s4 | 66.010 | 65.650 | 397.9 | 859.7 | 1107.6 | - |
| noise_s5 | 67.850 | 69.650 | 436.6 | 891.1 | 1175.7 | - |
| no_bottom_bias | 110.5 | 109.1 | 708.1 | 1213.2 | 1908.5 | - |

