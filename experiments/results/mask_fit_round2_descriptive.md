# Mask-overlap round 2: descriptive tables (not pre-declared)

## Reproduction of round 1

| run | round-1 run | object table identical to the committed one | estimates compared | bit identical to round-1 cache |
|---|---|---|---|---|
| r1_main | comb_proj | True | 1571 | True |
| a | comb_proj_noexplore | True | 1571 | True |

## Final footprint and position error, `identity` (long x short m; position error m)

| object | truth | it000 | r1_main | a | ab | abc | a_freesize |
|---|---|---|---|---|---|---|---|
| back_2 | 1.20 x 1.00 | 1.22 x 1.02; 0.033 | 1.23 x 1.01; 0.006 | 1.23 x 1.02; 0.006 | 1.22 x 1.02; 0.022 | 1.22 x 1.02; 0.022 | 1.23 x 1.02; 0.007 |
| back_3 | 1.02 x 1.02 | 0.86 x 0.86; 0.072 | 1.13 x 1.07; 0.165 | 1.13 x 1.07; 0.166 | 0.86 x 0.86; 0.050 | 0.86 x 0.86; 0.050 | 0.87 x 0.82; 0.033 |
| row_2 | 1.20 x 1.00 | 1.25 x 0.91; 0.040 | 1.24 x 0.92; 0.033 | 1.24 x 0.92; 0.033 | 1.25 x 0.91; 0.039 | 1.25 x 0.91; 0.039 | 1.24 x 0.92; 0.033 |
| row_3 | 0.86 x 0.84 | 0.89 x 0.75; 0.042 | 0.88 x 0.84; 0.010 | 0.87 x 0.85; 0.013 | 0.89 x 0.75; 0.037 | 0.89 x 0.75; 0.037 | 0.88 x 0.78; 0.021 |
| row_5 | 1.20 x 1.00 | 1.17 x 0.97; 0.135 | 1.16 x 0.99; 0.067 | 1.13 x 0.98; 0.054 | 1.17 x 0.97; 0.141 | 1.17 x 0.97; 0.141 | 1.17 x 0.98; 0.135 |
| row_6 | 1.36 x 1.15 | 1.22 x 0.94; 0.054 | 1.20 x 0.98; 0.014 | 1.20 x 0.97; 0.017 | 1.22 x 0.94; 0.046 | 1.22 x 0.94; 0.046 | 1.21 x 0.96; 0.022 |
| side_1 | 0.82 x 0.43 | 0.70 x 0.43; 0.034 | 0.70 x 0.43; 0.035 | 0.70 x 0.42; 0.036 | 0.70 x 0.43; 0.219 | 0.70 x 0.43; 0.219 | 0.70 x 0.43; 0.035 |
| side_2 | 0.61 x 0.43 | 0.59 x 0.38; 0.006 | 0.56 x 0.39; 0.006 | 0.56 x 0.39; 0.005 | 0.59 x 0.38; 0.015 | 0.59 x 0.38; 0.015 | 0.57 x 0.39; 0.007 |
| side_3 | 1.33 x 1.12 | 1.21 x 0.93; 0.057 | 1.19 x 0.96; 0.043 | 1.19 x 0.96; 0.041 | 1.21 x 0.93; 0.057 | 1.21 x 0.93; 0.057 | 1.22 x 0.95; 0.052 |

## C against it000's errors: problem-object object-images whose track's latest decision was "sure"

| variant | it000 wrong yaw: sure / all | it000 position over 25 cm: sure / all | all object-images: sure / all |
|---|---|---|---|
| identity | 0 / 158 | 0 / 128 | 0 / 904 |
| noise_s0 | 0 / 267 | 0 / 112 | 2 / 901 |
| later_start_a | 0 / 154 | 0 / 73 | 0 / 525 |
| noise_s1 | 0 / 186 | 0 / 150 | 0 / 897 |
| noise_s2 | 4 / 245 | 4 / 174 | 4 / 901 |
| speed_1p5 | 9 / 112 | 6 / 133 | 9 / 602 |
| loop | 0 / 308 | 0 / 128 | 0 / 1804 |

## Turns of the estimate by more than 45 degrees between consecutive images (all box objects)

| configuration | variant | it000 | method |
|---|---|---|---|
| abc | identity | 25 | 14 |
| abc | noise_s0 | 14 | 9 |
| abc | later_start_a | 7 | 3 |
| abc | noise_s1 | 5 | 4 |
| abc | noise_s2 | 10 | 6 |
| abc | speed_1p5 | 9 | 6 |
| abc | loop | 25 | 14 |
| ab | identity | 25 | 14 |
| a | identity | 25 | 4 |
| r1_main | identity | 25 | 4 |
| a_freesize | identity | 25 | 9 |

## Lock-in over boxed views (10 views later), main configuration

| variant | run | position > 25 cm, right later | position right, wrong later | yaw > 45, right later | yaw right, wrong later |
|---|---|---|---|---|---|
| identity | it000 | 46/100 | 26/676 | 39/88 | 40/458 |
| identity | abc | 48/76 | 28/700 | 32/68 | 42/478 |
| noise_s0 | it000 | 34/64 | 21/478 | 20/114 | 35/267 |
| noise_s0 | abc | 41/80 | 27/462 | 17/84 | 21/297 |
| later_start_a | it000 | 39/68 | 3/404 | 23/66 | 13/254 |
| later_start_a | abc | 36/66 | 2/406 | 10/75 | 0/245 |
| noise_s1 | it000 | 26/95 | 16/441 | 10/77 | 14/296 |
| noise_s1 | abc | 21/90 | 14/446 | 9/78 | 14/295 |
| noise_s2 | it000 | 56/131 | 36/387 | 6/78 | 13/285 |
| noise_s2 | abc | 50/121 | 32/397 | 11/83 | 20/280 |
| speed_1p5 | it000 | 32/95 | 5/400 | 9/67 | 10/283 |
| speed_1p5 | abc | 36/97 | 8/398 | 15/73 | 16/277 |
| loop | it000 | 46/100 | 26/1538 | 40/186 | 40/973 |
| loop | abc | 49/77 | 28/1561 | 32/180 | 42/979 |

