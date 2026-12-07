# Mask-overlap replay `comb_proj` against `it000`: paired differences per object and variant

Descriptive only: three variants, an offline replay, no verdict under the revised rules (docs/rules-revision-r1.md, section 6). Differences are method - it000, all images.

## wrong-yaw object-images (identity, noise_s0, later_start_a)

| object | identity | noise_s0 | later_start_a | mean | better / worse / equal | pooled mean without this object |
|---|---|---|---|---|---|---|
| back_2 | +0 | -64 | +0 | -21.33 | 1 / 0 / 2 | -5.565 |
| row_2 | -28 | +0 | +0 | -9.333 | 1 / 0 / 2 | -7.13 |
| row_5 | -11 | +1 | +22 | +4 | 1 / 2 / 0 | -8.87 |
| row_6 | -16 | -29 | +19 | -8.667 | 2 / 1 / 0 | -7.217 |
| side_1 | -1 | -3 | - | -2 | 2 / 0 / 0 | -7.833 |
| side_3 | -10 | -12 | -60 | -27.33 | 3 / 0 / 0 | -4.783 |

Pooled over 26 object-variant pairs: mean -7.385; better on 10, worse on 3, equal on 13 (sign test over pairs p = 0.092; the pairs are not independent). Objects better on the mean: back_2, row_2, row_6, side_1, side_3; worse: row_5. The pooled gain rests on side_3.

## position mean, m (identity, noise_s0, later_start_a)

| object | identity | noise_s0 | later_start_a | mean | better / worse / equal | pooled mean without this object |
|---|---|---|---|---|---|---|
| back_2 | -0.03909 | +0.01329 | +0.00798 | -0.00594 | 1 / 2 / 0 | +0.0002187 |
| back_3 | +0.1029 | +0.1149 | +0.01226 | +0.07669 | 0 / 3 / 0 | -0.01056 |
| row_2 | -0.02925 | -0.00535 | -0.03834 | -0.02431 | 3 / 0 / 0 | +0.002615 |
| row_3 | +0.01488 | -0.02645 | +0.00245 | -0.00304 | 1 / 2 / 0 | -0.0001596 |
| row_5 | -0.00482 | -0.00192 | +0.02309 | +0.00545 | 2 / 1 / 0 | -0.001267 |
| row_6 | -0.01252 | -0.01739 | -0.02373 | -0.01788 | 3 / 0 / 0 | +0.001776 |
| side_1 | -0.00636 | -0.02202 | - | -0.01419 | 2 / 0 / 0 | +0.0006496 |
| side_2 | -0.00098 | -0.00358 | -0.04632 | -0.01696 | 3 / 0 / 0 | +0.001656 |
| side_3 | +0.01327 | -0.01061 | -0.02909 | -0.00881 | 2 / 1 / 0 | +0.000593 |

Pooled over 26 object-variant pairs: mean -0.0004919; better on 17, worse on 9, equal on 0 (sign test over pairs p = 0.169; the pairs are not independent). Objects better on the mean: back_2, row_2, row_3, row_6, side_1, side_2, side_3; worse: back_3, row_5. The pooled gain rests on row_2.

