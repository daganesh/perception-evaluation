# it062: the person as an occluder only while its position is known (1 m cap)

A follow-up to [it060](it060-results.md) (predicted occlusion in the box fit), with two ablation arms that
isolate the person occluder. Parent and baseline: `it001_baseline_dev11`. Development variants only (11);
held-out variants are not run.

**Status: pre-declared, not run.** Sections 0 and 3 onwards are written after the run; section 1 is fixed
before it and is not edited afterwards except to mark what was done.

## 1. Pre-declaration (committed before implementing or running anything)

### 1.1 The instruction and the reading implemented

The owner's instruction, verbatim: *"Person tracking. Ok, also limit the maximal radius to 1m, ignoring
the arms, even when only partial person visible."*

Reading implemented (**reading A**, the one this session was given):

1. A person track counts as an occluder only while the radius it states for its own position is at most
   1 m. The radius is `PersonTrack.report_xy`'s, the one the solver reports as `position_uncertainty_m`:
   `max(0.3 m, 2 sigma)` while the person is boxed, plus 1.5 m/s times the time since the last box.
   Beyond 1 m the person predicts no occlusion.
2. The occluding shape is the body column only: it060's cylinder, 0.5 m across and 1.75 m high. Arms are
   not modelled (the simulator's people hold a fixed arms-out pose). This is unchanged from it060.
3. The same rule when the person is only partly visible (box cut by the image border, or partly hidden):
   still an occluder, subject to the same 1 m cap. The rule looks at the stated radius, not at the box.

A consequence of 1 and 3 together, stated now: a person whose feet are cut by the image is measured by
bearing only, with 1.5 m of doubt along the ray (`person_cut_sigma`), so its stated radius can exceed 1 m
**while it is in the image**. Under reading A such a person is then *not* an occluder. How often that
happens is counted in the run (section 1.4).

**Another reading the code suggests (reading B), not implemented.** "Person tracking ... limit the maximal
radius to 1 m" may be about the *reported* radius (`position_uncertainty_m`), not about occlusion: while a
person is seen, even partly, state a radius of at most 1 m, measured to the body and not to the arm tips.
The code makes this reading natural: the only place where a visible person gets a radius over 1 m is the
partly visible case just described, which the instruction names. Reading B would be a change to the
`reporting` or person seam with person criteria, and would not touch the static fit at all. The two
readings do not conflict and could both be meant. This is flagged for the owner; nothing of reading B is
changed here. Section 1.4 records how often a seen person's stated radius exceeds 1 m, which is the
number reading B would act on.

### 1.2 Arms (three runs, same machine, same commit of the solver code)

| arm | definition | person as occluder |
|---|---|---|
| A | `it060_obs_predicted_occlusion`, re-run as it is | always, however old (it060) |
| N | `it062a_probe_occlusion_no_person` (`person_max_radius_m` 0.0) | never |
| C | `it062_obs_occlusion_person_cap_1m` (`person_max_radius_m` 1.0) | while the stated radius is at most 1 m |

All three against a regenerated `it001_baseline_dev11`. Everything but the person rule is it060's:
`moved_edge_px` 2.0, `person_diameter_m` 0.5, `person_height_m` 1.75, the cylinder at the filter's position
(`x`), the same static occluders, the same choices as in it060 section 1. No value is tuned and no arm is
re-run for accuracy. The cap has one value, the owner's.

### 1.3 Criteria

For C (the candidate) and N (a probe), in the definitions and evaluated by `experiments/compare.py`:
it060's OA1 to OA5, OR1 and OR2 and the guardrails, unchanged, against `it001`.

**Run time is recorded and is not a criterion**: the owner decided that run time counts only when the
real-time mode is enabled. it060's OR3 is therefore not carried over.

### 1.4 Ablation readings (fixed now; sums of wrong-yaw images over the 11 variants)

Reference, from the recorded it060 run (`it001` -> `it060`): `row_5` 1535 -> 999, `side_3` 342 -> 459,
`row_6` 203 -> 251. If the regenerated runs give other numbers on this machine, the limits below are
recomputed from the regenerated `it001` and arm A by the same rule (half of the excess, half of the gain).

| id | statement | holds if |
|---|---|---|
| P1 | the person occluder accounts for the harm to `side_3` | arm N: `side_3` at most 400 (half of it060's excess of 117 removed) |
| P2 | ... and to `row_6` | arm N: `row_6` at most 227 (half of the excess of 48 removed) |
| P3 | `row_5`'s gain does not depend on the person | arm N: `row_5` at most 1267 (half of the gain of 536 kept) |
| P4 | the 1 m cap is enough to get that | arm C meets the limits of P1, P2 and P3 |
| P5 | a recently seen person is a useful occluder | arm C better than arm N by more than 10 wrong-yaw images on `side_3` or `row_6` (sum), and not worse by more than 10 on the other |

Also reported, without a threshold: every object and every variant for the three arms; `side_3`, `row_6`
and `row_5` per variant; every per-object regression against `it001` over OA5's limits (10 wrong-yaw
images or 5 cm on a variant); how often a nearer confirmed person was offered as an occluder and how
often the cap refused it, split by whether the person was boxed in that image and whether that box was
cut by the image border; and how often a boxed person's stated radius is over 1 m (for reading B).
Unfavourable results are reported with the favourable ones.

### 1.5 What this cannot show

One recording, one person, one path past two objects. The limits in 1.4 were chosen after seeing it060's
per-object results. An ablation says which occluder mattered in this scene.
