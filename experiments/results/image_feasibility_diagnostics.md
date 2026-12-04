# Post-hoc diagnostics of the image selectors

Not pre-declared. See `experiments/image_feasibility/diagnostics.py`.

## Variant `identity`

D1: perfect segmentation (proxy mask), same candidates and image sets.

| object | bad: picks right | good: picks wrong |
|---|---|---|
| row_6 | 14/16 | 4/135 |
| side_3 | 5/10 | 52/141 |
| row_2 | 30/32 | 0/119 |
| row_5 | 7/99 | 48/51 |
| back_2 | 0/0 | 13/151 |
| side_1 | 1/1 | 16/150 |
| side_2 | 0/0 | 114/151 |
| **all** | 57/158 (36%) | 247/898 (28%) |
| **without_row_5** | 50/59 (85%) | 199/847 (23%) |

D2: true prism against the quarter-turned true prism; share of fits (history up to then) where the correct yaw scores higher. D1 here = proxy mask.

| object | true size (long, short) | S2 | S3 | S5 | S6 | proxy mask | D4: median px between the two candidates' silhouettes |
|---|---|---|---|---|---|---|---|
| row_3 | 0.86, 0.84 | 100% (median +0.00245) | 100% (median +0.00285) | 34% (median -0.000454) | 93% (median +0.343) | 100% (median +0.0157) | 0.16 |
| row_6 | 1.36, 1.15 | 1% (median -0.012) | 0% (median -0.0151) | 90% (median +0.00936) | 0% (median -4.49) | 100% (median +0.0657) | 0.03 |
| back_3 | 1.02, 1.02 | 0% (median +0) | 0% (median +0) | 0% (median +0) | 15% (median +0) | 0% (median +0) | 0.04 |
| side_3 | 1.33, 1.12 | 100% (median +0.0576) | 100% (median +0.0602) | 92% (median +0.121) | 100% (median +6.83) | 100% (median +0.133) | 0.08 |
| row_2 | 1.20, 1.00 | 100% (median +0.0711) | 100% (median +0.0711) | 100% (median +0.473) | 100% (median +5.84) | 100% (median +0.115) | 1.95 |
| row_5 | 1.20, 1.00 | 100% (median +0.0854) | 100% (median +0.0917) | 100% (median +0.0564) | 0% (median -1.84) | 100% (median +0.0686) | 0.96 |
| back_2 | 1.20, 1.00 | 100% (median +0.061) | 100% (median +0.0618) | 100% (median +0.239) | 100% (median +4.52) | 100% (median +0.098) | 0.70 |
| side_1 | 0.82, 0.43 | 100% (median +0.365) | 100% (median +0.365) | 100% (median +0.727) | 100% (median +6.8) | 100% (median +0.599) | 0.63 |
| side_2 | 0.61, 0.43 | 100% (median +0.22) | 100% (median +0.22) | 100% (median +0.541) | 100% (median +9.4) | 100% (median +0.334) | 1.45 |

D3: it000 kept unless the score favours the other candidate by more than delta (mean over the history). Wrong object-images (it000 in the header).

| S2: delta | all: bad fixed | all: good broken | all: wrong images | w/o row_5: bad fixed | w/o row_5: good broken | w/o row_5: wrong images |
|---|---|---|---|---|---|---|
| 0 | 83/158 | 327/898 | 402 (159) | 49/59 | 298/847 | 308 (59) |
| 0.002 | 63/158 | 108/898 | 203 (159) | 35/59 | 82/847 | 106 (59) |
| 0.005 | 43/158 | 52/898 | 168 (159) | 21/59 | 28/847 | 66 (59) |
| 0.01 | 9/158 | 32/898 | 182 (159) | 8/59 | 23/847 | 74 (59) |
| 0.02 | 4/158 | 25/898 | 180 (159) | 4/59 | 21/847 | 76 (59) |
| 0.03 | 2/158 | 19/898 | 176 (159) | 2/59 | 16/847 | 73 (59) |
| 0.05 | 1/158 | 11/898 | 169 (159) | 1/59 | 8/847 | 66 (59) |

| S3: delta | all: bad fixed | all: good broken | all: wrong images | w/o row_5: bad fixed | w/o row_5: good broken | w/o row_5: wrong images |
|---|---|---|---|---|---|---|
| 0 | 148/158 | 321/898 | 331 (159) | 53/59 | 297/847 | 303 (59) |
| 0.002 | 125/158 | 86/898 | 119 (159) | 35/59 | 68/847 | 92 (59) |
| 0.005 | 65/158 | 32/898 | 126 (159) | 21/59 | 26/847 | 64 (59) |
| 0.01 | 18/158 | 23/898 | 164 (159) | 8/59 | 20/847 | 71 (59) |
| 0.02 | 4/158 | 21/898 | 176 (159) | 4/59 | 19/847 | 74 (59) |
| 0.03 | 2/158 | 18/898 | 175 (159) | 2/59 | 16/847 | 73 (59) |
| 0.05 | 1/158 | 8/898 | 166 (159) | 1/59 | 8/847 | 66 (59) |

| S6: delta | all: bad fixed | all: good broken | all: wrong images | w/o row_5: bad fixed | w/o row_5: good broken | w/o row_5: wrong images |
|---|---|---|---|---|---|---|
| 0 | 97/158 | 289/898 | 350 (159) | 40/59 | 261/847 | 280 (59) |
| 0.2 | 76/158 | 211/898 | 294 (159) | 29/59 | 187/847 | 217 (59) |
| 0.5 | 48/158 | 46/898 | 157 (159) | 28/59 | 23/847 | 54 (59) |
| 1 | 27/158 | 29/898 | 161 (159) | 25/59 | 9/847 | 43 (59) |
| 2 | 12/158 | 7/898 | 154 (159) | 10/59 | 3/847 | 52 (59) |
| 3 | 3/158 | 1/898 | 157 (159) | 3/59 | 1/847 | 57 (59) |
| 5 | 1/158 | 0/898 | 158 (159) | 1/59 | 0/847 | 58 (59) |

