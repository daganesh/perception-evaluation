# Mask-overlap pose fitting, round 2 (the last round)

Offline replay of the recorded `it000_baseline_refactor` run, as in [round 1](mask-overlap-fit.md). No solver
change. Parameters: `experiments/mask_fit/params_round2.json`.

## 1. Pre-registration (committed before any round-2 run)

### 1.1 What changes against round 1

Everything not named here is round 1 unchanged ([mask-overlap-fit.md](mask-overlap-fit.md) section 1.1), and
every parameter block shared with `params.json` has the same values.

**A. No exploration control.** Every track older than 6 boxes uses the `normal` mode, younger ones `wide`
(this is round 1's `comb_proj_noexplore`).

**B. The footprint size comes from the solver's box fit.** First the cause of the `back_3` loss was checked
on the cached round-1 records, since round 1 only called it "likely"
(`experiments/mask_fit/diagnose_size.py`, [table](../experiments/results/mask_fit_round2_diag_size.md); ground
truth is used there to name the object and to quote errors).

* The rebuilt round-1 objective reproduces the recorded values exactly.
* **True:** the size starts near the class prior (1.08 m), and at the recorded steps where `back_3`'s two
  footprints differ the slow-size penalty is the largest term between them (median 18 of 21 cost units on
  `identity`).
* **Not supported:** that the penalty is what makes the method lose. Taking the penalty away would make
  `it000`'s point the better one at 0 of 91 such steps of `comb_proj` on `identity` (0 of 51 `noise_s0`,
  0 of 32 `later_start_a`; 5 of 82 for `box_opt`). On `later_start_a` the method followed the footprint down
  from 1.08 to 0.85 m despite the penalty.
* **What the evidence shows instead:** the solver's own box cost has two minima for this track, a large
  footprint (about 1.12 x 1.07 m) and a small one (about 0.88 x 0.86 m), within 2.2 cost units of each other,
  and from the 63rd box on the cheaper one changes from step to step (the last: large, by 0.7, less than the
  solver's switch margin of 1.0). `it000` crept into the small one and stays there. Round 1's method takes the
  lowest value of its own objective and has its own size history, and stayed in the large one; where the mask
  was used it also favoured the large one. The small footprint gives the better position (0.07 against
  0.13 m at the end, box cost alone) although its size is further from the truth (1.02 m).

**Form of B.** The method no longer fits or remembers a size. At each fitted step length, width and height are
those of the solver's current box fit (`it000`'s estimate of that step); only x, y and yaw are optimised
(what the design asks for: 3D position and yaw, standing on the floor). The slow-size penalty is gone. The
temporal yaw prior compares with the previous yaw, turned a quarter first if that matches the previous side
lengths better to the current ones. The previous estimate is offered as a start with the current sizes.
Everything else of the search is unchanged (random starts perturb x, y, yaw only). This is a choice that
follows the solver's footprint where the box cost cannot decide; it does not make a wrong footprint right.

**C. The mask step runs only where the box fit is unsure.** Decided per box-class track at each step in which
it receives a box, from the solver's own stored boxes and current estimate `p` only. Unsure if any of:

| id | name | definition | threshold |
|---|---|---|---|
| U1 | young | boxes of the track | at most 6 (the solver's `multistart_hits`) |
| U2 | yaw not decided | `C_q - C_0`: `C_0` the solver's box cost (0.5 x sum of squared residuals, priors included) at `p`; `C_q` the cost reached by one bounded least-squares fit (at most 40 evaluations) from `p` turned a quarter, with the longer side held within 45 deg of the turned direction. Not applied if `\|l - w\| / max(l, w) < 0.1` (a quarter turn then changes nothing) | below 3.0 (about 20 : 1 if the cost were a clean log-likelihood; it is not, boxes are correlated) |
| U3 | poor fit | box residual cost (no priors) of the track's newest 20 boxes (or all, if fewer) at `p`, per box | above 2.0 (worse than a unit residual on all four edges) |

* Unsure: the new boxes are segmented and the mask fit runs as above (from the third box).
* Sure: no segmentation, no mask fit; the estimate is `it000`'s current box fit, which also becomes the
  "previous estimate". The skipped boxes are never segmented later and never become views.
* The thresholds were chosen by this reasoning alone. The values of U1 to U3 on any recording had not been
  computed when they were fixed, so the fraction of boxes that will get the mask step is not known.

### 1.2 Configurations and variants

| id | A | B | C | variants |
|---|---|---|---|---|
| `r1_main` (reference: round-1 main) | no | no | no | identity |
| `a` | yes | no | no | identity |
| `ab` | yes | yes | no | identity |
| **`abc` (main)** | yes | yes | yes | identity, noise_s0, later_start_a (design); noise_s1, noise_s2, speed_1p5, loop (fresh) |
| `a_freesize` (diagnostic, not a candidate) | yes | size still fitted, slow-size penalty removed; naming for the yaw prior chosen by the side lengths | no | identity |

`a_freesize` tests the reading of B above in closed loop: round 1's other proposal was only to drop the
penalty. `a` is expected to reproduce round 1's `comb_proj_noexplore`, and `r1_main` round 1's `comb_proj`.

* **Design variants** `identity`, `noise_s0`, `later_start_a`: A, B and C were motivated by results on them.
* **Fresh variants** `noise_s1`, `noise_s2`, `speed_1p5`, `loop`: not used by round 1; run with the main
  configuration only and reported separately. They are re-orderings or perturbations of the same recording,
  so everything here is exploratory.
* Held-out variants (`reversed`, `later_start_b`) are not run.

### 1.3 Success

P1, P2 and P3 are round 1's, unchanged, on the same six problem objects (`row_5`, `row_2`, `row_6`, `side_3`,
`side_1`, `back_2`), with round 1's population and metrics ([section 1.3, 1.4](mask-overlap-fit.md)).

| id | criterion (against `it000`) |
|---|---|
| P1 | position error, problem objects pooled, at least 2 cm lower |
| P2 | near band, problem objects pooled: share of yaws within 10 deg not lower; wrong-yaw object-images (any band), problem objects pooled, not higher |
| P3 | no static box object worse by more than 5 cm of mean position error or by more than 10 wrong-yaw object-images |
| **P4 (new)** | official scorer, official instants, **static objects only** (all matched in-view objects except the person): mean position error not worse by more than 5 mm, judged on **every variant** |

* **Success** (main configuration): P1, P2, P3 on `identity`, and P4 on every variant it runs on.
  **Replicated:** P1, P2, P3 also on `noise_s0` and `later_start_a`.
* Fresh variants: P1 to P4 reported for each; not part of "success".
* The official scorer's figures for all objects (person included), within 25 cm, yaw and false positives are
  reported beside P4.
* **Recommendation rule:** "use it in the final solver" only if success, replicated, no P3 failure on a fresh
  variant, and the run time is acceptable (judged in words; no run-time requirement exists).
* Ablations (`identity`): `r1_main`, `a`, `ab`, `abc`, and the diagnostic `a_freesize`; P1 to P4 for each.

### 1.4 Run time and what is counted

* Per image: the unsure test, segmentation and fitting of all box tracks (the box fit of the baseline itself is
  not included, as in round 1). No analysis-only second mask is computed in round 2.
* Share of boxed track-steps that got the mask step, with the reason; share of fits.
* All runs: at most two jobs on a shared machine, load recorded. In addition `r1_main` and `abc` are run again
  on `identity` one at a time with nothing else of this study running; that pass is the run-time comparison and
  must reproduce the estimates exactly.

### 1.5 Limits known in advance

The replay is offline: association, births, merges, confirmation, drums, the person and the box fit itself
come from the recorded baseline run. In particular B and the "sure" branch of C take `it000`'s estimate,
which in a real integration would itself be started from and altered by the new method's state.
