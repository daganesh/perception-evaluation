# it000_baseline_refactor vs parent - and baseline -

**Verdict (pre-registered criteria and guardrails): meets acceptance criteria, no guardrail regression.** The owner decides.

- Hypothesis: Moving the baseline behind named seams, with every constant in a settings file, a per-step trace and a causal pose lookup, changes no output.
- Expected effect: Byte-identical submissions to baseline/solve.py on every non-held-out variant, on the official instants and at every image. Metrics equal results/baseline/summary.json. Serves as the baseline of every comparison.
- Code: 1291b2f5e548; inputs: dev; held out, not run: reversed, later_start_b
- Byte-identical to baseline/solve.py: True
- Settings changed vs parent: none

## Acceptance criteria

| id | holds | criterion | values |
|---|---|---|---|
| A1 | True | Every submission byte-identical to baseline/solve.py's (checked by the runner, reproduction.passed). | reproduction: True |

## Guardrail regressions (detection, memory, ids)

None.

## Headline per variant: this (delta vs parent / vs baseline)

| variant | off_pos_mean | off_pos_p95 | off_yaw_mean | af_pos_mean | af_yaw45_share | af_yaw_flips | af_wrong_yaw_longest | af_person_images_extra | off_fp | af_static_fp | af_static_missed | af_id_switches | time_official_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| identity | 0.113 (- / -) | 0.330 (- / -) | 0.239 (- / -) | 0.092 (- / -) | 0.117 (- / -) | 25 (- / -) | 80 (- / -) | 7 (- / -) | 1 (- / -) | 0 (- / -) | 6 (- / -) | 0 (- / -) | 84.220 (- / -) |
| loop | 0.097 (- / -) | 0.316 (- / -) | 0.252 (- / -) | 0.071 (- / -) | 0.114 (- / -) | 25 (- / -) | 169 (- / -) | 17 (- / -) | 6 (- / -) | 12 (- / -) | 6 (- / -) | 0 (- / -) | 205.6 (- / -) |
| speed_1p5 | 0.140 (- / -) | 0.434 (- / -) | 0.281 (- / -) | 0.121 (- / -) | 0.124 (- / -) | 9 (- / -) | 99 (- / -) | 8 (- / -) | 2 (- / -) | 1 (- / -) | 7 (- / -) | 0 (- / -) | 53.670 (- / -) |
| later_start_a | 0.111 (- / -) | 0.288 (- / -) | 0.280 (- / -) | 0.115 (- / -) | 0.183 (- / -) | 7 (- / -) | 63 (- / -) | 7 (- / -) | 1 (- / -) | 0 (- / -) | 8 (- / -) | 0 (- / -) | 56.290 (- / -) |
| noise_s0 | 0.134 (- / -) | 0.378 (- / -) | 0.398 (- / -) | 0.106 (- / -) | 0.198 (- / -) | 14 (- / -) | 135 (- / -) | 0 (- / -) | 0 (- / -) | 0 (- / -) | 8 (- / -) | 0 (- / -) | 63.000 (- / -) |
| noise_s1 | 0.129 (- / -) | 0.361 (- / -) | 0.296 (- / -) | 0.103 (- / -) | 0.138 (- / -) | 5 (- / -) | 150 (- / -) | 7 (- / -) | 1 (- / -) | 0 (- / -) | 11 (- / -) | 0 (- / -) | 60.500 (- / -) |
| noise_s2 | 0.144 (- / -) | 0.384 (- / -) | 0.317 (- / -) | 0.116 (- / -) | 0.182 (- / -) | 10 (- / -) | 150 (- / -) | 0 (- / -) | 0 (- / -) | 1 (- / -) | 12 (- / -) | 0 (- / -) | 60.830 (- / -) |
| no_bottom_bias | 0.223 (- / -) | 0.485 (- / -) | 0.312 (- / -) | 0.187 (- / -) | 0.125 (- / -) | 9 (- / -) | 121 (- / -) | 7 (- / -) | 1 (- / -) | 0 (- / -) | 6 (- / -) | 0 (- / -) | 85.060 (- / -) |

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
- **no_bottom_bias**: wrong yaw: row_2 0.1-0.4 s (4), row_5 3.0-15.0 s (121), row_6 3.6-4.1 s (6), row_6 4.5-8.0 s (36), row_6 8.2-8.3 s (2). Extra person: 9.8-10.4 s (7).

## Run time (recorded, not optimised; shared machine)

6 jobs on 8 CPUs; load average start [2.89, 6.16, 5.49], end [5.35, 7.44, 6.62].

| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |
|---|---|---|---|---|---|---|
| identity | 84.220 | 84.800 | 536.6 | 932.1 | 1218.8 | - |
| loop | 205.6 | 238.9 | 739.8 | 1438.6 | 1917.1 | - |
| speed_1p5 | 53.670 | 53.560 | 504.8 | 878.2 | 1260.2 | - |
| later_start_a | 56.290 | 55.700 | 497.2 | 901.5 | 1544.3 | - |
| noise_s0 | 63.000 | 62.750 | 417.9 | 736.2 | 992.2 | - |
| noise_s1 | 60.500 | 60.970 | 374.8 | 701.2 | 1191.4 | - |
| noise_s2 | 60.830 | 60.210 | 373.1 | 739.4 | 1410.6 | - |
| no_bottom_bias | 85.060 | 85.270 | 538.5 | 914.1 | 1485.2 | - |

