# Person tracking (baseline)

Code: `PersonTrack`, `WorldModel.person_meas` and the person branch of
`WorldModel.step` in `baseline/solve.py`.

## Measurement (`person_meas`)

- Range from the bottom edge of the box (the feet) via `Camera.ray_floor`.
- Bearing from the box centre column taken at shoulder height
  (`person_shoulder=1.4` m), iterated 3 times, because the arms-out box
  sides are arm tips well above the floor.
- Covariance: along-ray from one-pixel floor sensitivity scaled by edge
  noise; lateral from `rng / fx * s_u`; plus 5 cm isotropic.
- Feet cut by the image bottom: bearing only, at the range of a prior
  position (`person_cut_sigma=1.5` m along-ray doubt); no prior → no
  measurement. Side-cut boxes inflate lateral doubt.

## Filter (`PersonTrack`)

- State `[x, y, vx, vy]`, constant velocity, white-acceleration process
  noise `person_acc=0.5` m/s²; speed clamped to `PERSON_VMAX=1.5`.
- `advance(t)` predicts; `update(z, R, t)` is a standard KF update and
  records `last_xy`, `last_v`, `P_seen`.

## Association

- Tracks seen within `person_fresh=1.0` s get first pick; stale tracks only
  see leftovers that are not duplicate boxes of matched people.
- Gate: Mahalanobis `d2 < person_chi2=16` (with `person_slack` added) **and**
  within reach `1.5 * dt + 3σ + person_gate` of the last sighting.
- A stale track's return is provisional: `hold` snapshots state; `settle`
  undoes it unless `person_return_hits=3` boxes arrive within
  `person_return_s=0.6` s.
- Confirmed at `person_confirm=4` hits; two confirmed people within
  `person_merge=1.0` m never boxed together are merged.

## Reporting (`report_xy`)

- In view: filter position, radius `r0 = max(0.3, 2σ)`.
- Missed briefly: coast along `last_v` for at most `person_coast=0.5` s.
- Out of view: hold near last seen, `position_uncertainty_m = r0 + 1.5 * dt`.

Scorer view: a person out of view counts as kept if within
`1 m + 1.5 m/s * dt` of truth; it also reports how often your radius
contained them and the mean radius (baseline: 7/7 contained, mean 3.15 m).
A tighter but still-honest radius is a possible improvement axis.

## The person as an occluder of static objects (it060, it062, it063; closed)

- Options, all off by default (`solver/worldmodel/observation.py`):
  `predicted_occlusion` (person as a 0.5 m body column, always),
  `predicted_occlusion_person_cap` (only while `report_xy`'s radius is within
  `person_max_radius_m`; 0 = never), `predicted_occlusion_person_arms` (column
  plus an arm bar along the filter velocity).
- Measured (`docs/it062-results.md`, `docs/it063-results.md`): the cap changes
  nothing; without the person `side_3` and `row_6` recover; the arms do not
  repair them. The harm comes from a boxed person's column.
- Closed by the owner; future plan: `docs/research-directions.md` section 8.
