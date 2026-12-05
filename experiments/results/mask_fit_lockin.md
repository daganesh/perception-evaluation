# Mask-overlap fit: lock-in

Over boxed views of each track: state now and 10 boxed views later. Longest wrong episode in images.

## `identity`

| run | position > 25 cm, right later | position right, wrong later | yaw > 45, right later | yaw right, wrong later |
|---|---|---|---|---|
| it000 | 46/100 | 26/676 | 39/88 | 40/458 |
| box_opt | 53/104 | 32/672 | 19/97 | 19/449 |
| comb_boxinit | 59/102 | 39/674 | 14/51 | 12/495 |
| comb_proj | 58/108 | 38/668 | 14/48 | 10/498 |
| comb_proj_noexplore | 59/111 | 38/665 | 14/48 | 10/498 |
| pure_proj | 46/193 | 25/583 | 21/170 | 15/376 |

| object (longest episode: position / yaw) | it000 | box_opt | comb_boxinit | comb_proj | comb_proj_noexplore | pure_proj |
|---|---|---|---|---|---|---|
| back_2 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 2 / 40 |
| back_3 | 4 / - | 4 / - | 5 / - | 8 / - | 9 / - | 35 / - |
| row_2 | 0 / 28 | 0 / 33 | 0 / 4 | 0 / 4 | 0 / 4 | 0 / 2 |
| row_3 | 14 / - | 10 / - | 9 / - | 9 / - | 9 / - | 1 / - |
| row_5 | 78 / 80 | 78 / 124 | 76 / 88 | 76 / 88 | 76 / 88 | 104 / 149 |
| row_6 | 34 / 9 | 32 / 0 | 30 / 0 | 31 / 0 | 31 / 0 | 50 / 52 |
| side_1 | 0 / 1 | 0 / 0 | 0 / 148 | 0 / 0 | 0 / 0 | 0 / 148 |
| side_2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| side_3 | 1 / 7 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |

## `noise_s0`

| run | position > 25 cm, right later | position right, wrong later | yaw > 45, right later | yaw right, wrong later |
|---|---|---|---|---|
| it000 | 34/64 | 21/478 | 20/114 | 35/267 |
| comb_proj | 34/118 | 20/424 | 12/65 | 16/316 |

| object (longest episode: position / yaw) | it000 | comb_proj |
|---|---|---|
| back_2 | 4 / 64 | 4 / 0 |
| back_3 | 10 / - | 102 / - |
| row_2 | 0 / 4 | 0 / 4 |
| row_3 | 14 / - | 7 / - |
| row_5 | 95 / 135 | 95 / 135 |
| row_6 | 2 / 43 | 6 / 14 |
| side_1 | 2 / 4 | 2 / 4 |
| side_2 | 0 / 0 | 0 / 0 |
| side_3 | 0 / 10 | 0 / 2 |

## `later_start_a`

| run | position > 25 cm, right later | position right, wrong later | yaw > 45, right later | yaw right, wrong later |
|---|---|---|---|---|
| it000 | 39/68 | 3/404 | 23/66 | 13/254 |
| comb_proj | 34/66 | 1/406 | 19/79 | 5/241 |

| object (longest episode: position / yaw) | it000 | comb_proj |
|---|---|---|
| back_2 | 1 / 0 | 0 / 0 |
| back_3 | 30 / - | 34 / - |
| row_2 | 0 / 0 | 0 / 0 |
| row_3 | 7 / - | 4 / - |
| row_5 | 46 / 63 | 59 / 105 |
| row_6 | 6 / 0 | 4 / 19 |
| side_2 | 0 / 0 | 0 / 0 |
| side_3 | 1 / 48 | 0 / 10 |

