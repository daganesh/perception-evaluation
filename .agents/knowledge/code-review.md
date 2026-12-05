# Code review of the baseline, `solver/` default path and the scorer

Full report: `docs/code-review.md`. No significant bug; five confirmed defects, four of
them latent on `session_a`. Nothing was fixed: each fix is its own iteration.

## Known defects (do not rediscover)

| # | Where | What | On `session_a` |
|---|---|---|---|
| F1 | `solver/worldmodel/geometry.py:98-100` | bottom-edge shrink also applied to an edge cut by the image | 50 of 1047 boxes; no measurable score effect |
| F2 | `solver/worldmodel/person.py:36-48`, `:194-199` | out of sight, the gate follows the dead-reckoned position; a return at the same spot after 2 to ~10 s starts a new track | never (one return passed at 2.2 of 4.0) |
| F3 | `person.py:39-44`, `world.py:195` | process noise and tentative lifetime assume 10 Hz images | no effect |
| F4 | `baseline/solve.py:689-697` | pose interpolation reads the next pose | 0 lookups; `solver/` already holds the last pose |
| F5 | `geometry.py:77-97` | edge-wise clipping wrong for prisms larger than any class within 3 m | 0 of 1477 states |
| F6 | `static.py:98-100` | invisible-prediction penalty is 0 on a flagged xmax/ymax, 5 on xmin/ymin | not counted |

Scorer: yaw coverage 0.784 (= 200/255) is a ceiling, drums and people are in the
denominator; discovery delay is on the 0.5 s evaluation grid.

## Facts worth knowing before changing the fit or the tracker

- On `session_a` no track exceeds 128 boxes and no static merge happens: `max_obs` thinning
  and the static merge are never exercised by any result from this recording.
- `least_squares` raises nothing in 2929 runs; 43 stop at `max_nfev=40`, 6 of those are chosen.
- The `quarter_swap` start is the incumbent prism re-labelled (15 % of optimiser runs).
- The axis prior, the `snap` start and the fan's `yaw = 0` are in the world frame.
- The modelled bottom shrink (0.055) matches ground truth (0.060); person boxes have none.

## Commands

```bash
python -m unittest discover -s solver/tests -p 'test_review*' -v   # 13 tests, 23 s, 5 expected failures
sh analysis/code_review/run_all.sh                                 # every number in the report, ~6 min
```

An `expectedFailure` test that starts to pass ("unexpected success") means its defect was
fixed: remove the marker in the same change and record the fix as an iteration.
Outputs go to `analysis_out/code_review/` (git-ignored). Not reviewed: `benchmark/`,
non-default strategies, `solver/worldmodel/occlusion.py`.
