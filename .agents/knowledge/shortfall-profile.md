# Shortfall profile (offline diagnostic)

Evaluation tooling under `experiments/shortfall_profile/`. It asks whether the
detector's bottom-edge shortfall (`shrink[3] = 0.055` in `solver/settings.json`)
can be read off the solver's own fit cost. It reads ground truth and is never
imported by `solver/`. Write-up: `docs/shortfall-identifiability.md`.

## Files

| Path | Role |
|---|---|
| `params.json` | Grid (-0.03..0.10), ten causal times, three configurations, tolerance 0.015 and the decision rule; fixed before measuring |
| `measure.py` | Rebuilds every static track from a run's trace (`fit_cost.replay`) and minimises the solver's cost at each grid value; one JSON per variant |
| `analyse.py` | Sums the per-track profiles, measures the truth from labelled boxes, applies the rule, writes the tables |
| `truth_check.py` | Post-hoc: true bottom gap as share of height plus pixel offset |
| `test_shortfall_profile.py` | 24 unit tests, about 45 s, one short solver run |

## Commands (run from the repo root, `.venv` active)

```bash
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s experiments/shortfall_profile -p 'test_*.py' -v
python experiments/shortfall_profile/measure.py experiments/runs/it001_baseline_dev11 --out OUT --jobs 4
python experiments/shortfall_profile/analyse.py OUT --json R.json --out R.md
```

`measure.py` takes about 20 min on 4 cores for the 11 development variants and
refuses held-out variants.

## Regenerating the traced run

`experiments/runs/` is git-ignored and `run_iteration.py` refuses an iteration
whose `experiments/results/<name>.json` exists. Move that file aside, run with
`--allow-dirty`, then `git checkout --` the file (about 20 min on 4 cores). On
Linux x86_64 the run is byte-identical to `baseline/solve.py` but differs from
the committed macOS result by up to 1 mm of mean position error, so its
identity validation prints FAILED; do not commit the regenerated result.

## How it works

- `measure.residual_at(track, s)` captures the residual function that
  `StaticTrack.fit` builds, with the observation model's `shrink()` bottom entry
  replaced by `s`; optional: clean boxes only, height prior removed.
- `profile_track` minimises from the solver's estimate, its quarter turn, the
  neighbouring grid value's minimiser and the previous time's; no ground truth.
- Truth of a variant: median of (true bottom - box bottom) / true height over
  clean labelled boxes: 0.069 on `identity`, 0.012 on `no_bottom_bias`.

## Result to remember

Verdict by the declared rule: not identifiable. The summed profile has a sharp
minimum (0.047-0.063 on the unchanged detector, 0.014 on `no_bottom_bias`) but
it sits about 0.02 below the measured shortfall, settles only after about 80%
of a 15 s recording, and per-track, per-class and clean-box profiles are worse.
`shrink[3]` stays a fixed constant and a stated limitation.
