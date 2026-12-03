# Findings: first exploration of the baseline world model

Scope: one recording (`session_a`: 151 images, about 15 s, 30 evaluation snapshots), single-seed
perturbations, solver unchanged. Sources: [evidence notes](evidence/notes.md) and
[outputs](evidence/outputs/). Drafted by Claude Haiku from that evidence, then checked and corrected.

## 1. Experiments

All reproduced by `sh analysis/exploration/run_all.sh` (8-core Mac, Python 3.13).

| Experiment | Script (`analysis/exploration/`) | Output (`docs/evidence/outputs/`) |
|---|---|---|
| Official score, 30 snapshots | `tools/score_session.py` | `baseline_score.txt`, `baseline_summary.json` |
| Run time | `run_all.sh` | `baseline_time.txt` |
| Per-step latency, profile (includes profiler overhead) | `prof.py` | `profile.txt` |
| Errors by class and object, yaw timeline, person, input errors, speeds | `breakdown.py` | `breakdown.txt` |
| Output at all 151 images (static: presence within 1 m; person: count) | `allframes.py` | `all_frames.txt` |
| Perturbed inputs, seed 0 | `stress.py`, `score.py` | `perturbed_scores.txt` |
| Bottom-edge correction on person boxes | `person.py` | `person_correction.txt` |
| How often the previous estimate wins the fit | `starts.py` | `starts.txt` |
| Failure frames | `viz.py` | [images](evidence/images/) |

Perturbations: `drop30` removes each box with probability 0.3; `jitter5` adds Gaussian edge noise of
5% of box size; `nobias` moves bottom edges down to remove the detector's 5.5% offset.

## 2. Results

### Official score
- In view: 255 of 256 found (case 14/14, container 78/78, drum 32/33, pallet 108/108, person 23/23).
- Predictions: 356; 355 matched, 1 false positive, 0 duplicates (precision 0.997).
- Objects: 13 of 13 discovered; discovery delay mean 0.038 s, p95 0.2 s.
- Memory: 93/93 out-of-view static objects retained; 0 ID switches; status agreement 1.000.

### Run time
- 62 s and 69 s in two runs for a 15 s recording.
- Per step (profiled): p50 508 ms, p95 845, p99 1094, max 1323.
- Fitting takes 99% of step time; 1043 fits. Extra starts are 64% of optimizer runs.
- Latency did not grow over the 15 s (3 s window means 608, 496, 416, 538, 523 ms).

### Position (in view)

| Class | n | Mean m | Median m | p95 m | Over 25 cm |
|---|---|---|---|---|---|
| all | 255 | 0.113 | 0.073 | 0.330 | 32 |
| case | 14 | 0.050 | 0.041 | 0.141 | 0 |
| container | 78 | 0.094 | 0.064 | 0.313 | 9 |
| drum | 32 | 0.089 | 0.055 | 0.225 | 1 |
| pallet | 108 | 0.116 | 0.077 | 0.308 | 12 |
| person | 23 | 0.232 | 0.228 | 0.374 | 10 |

Within 10 / 25 / 50 cm: 61% / 87% / 99%. Over 25 cm by object: `worker_1` 10, `row_6` 9, `row_5` 9,
`row_3` 3, `row_1` 1. Out-of-view static: mean 0.055 m, p95 0.287 m.

### Yaw (in view)
- 200 of 255 matches are box-shaped and carry yaw (drums and people are not scored).
- Mean 0.239 rad (13.7 deg), median 0.087 rad (5 deg), p95 1.408 rad (81 deg).
- By class: pallet 9.5 deg, container 21.1 deg, case 4.9 deg.
- Over 30 deg: `row_5` 12, `row_2` 5, `row_6` 2, `side_3` 2.

The estimate **switches** between orientations about a quarter turn apart:

| Object | Yaw error over time |
|---|---|
| `row_5` | about 0 to 2.5 s; 79-81 deg 3.0-10.5 s; about 10 deg 11.0-12.5 s; 4 deg 13.0 s; 87-88 deg 13.5-15.0 s |
| `row_2` | 4 deg at 0.5 s; 78-82 deg 1.0-3.0 s; 0-19 deg afterwards, 3-5 deg from 6.5 s |
| `row_6` | mostly under 10 deg; single jumps to 82 deg (6.0 s) and 83 deg (7.5 s) |

### Person
- In view: 23/23; mean 0.232 m. Bias is small: radial +0.029 m, lateral +0.045 m.
- Out of view: kept 7/7; distance mean 0.892 m; stated radius contained the person 7/7;
  radius grows from 0.9 to 5.4 m (mean 3.15 m).
- A second person is reported in 7 images (9.8-10.4 s).

Bottom-edge correction on person boxes:

| Fraction | In-view mean m | Radial bias m | Under 25 cm | Out-of-view mean m |
|---|---|---|---|---|
| 0 (baseline) | 0.232 | +0.029 | 57% | 0.892 |
| 0.03 | 0.216 | -0.100 | 70% | 0.967 |
| 0.055 | 0.241 | -0.207 | 57% | 1.034 |
| 0.08 | 0.327 | -0.309 | 39% | 1.104 |

## 3. False positives and misses

**Input (detector) errors**
- 51 of 1152 boxes are labelled false.
- 40 of 257 in-view cases at the 30 snapshots have no box. (The scorer counts 256: `row_1` at 9.0 s is
  visible but has had no box yet, so it is not asked for.)

**Output (world model) errors**
- At the 30 snapshots: 1 miss (`back_1`, drum, 8.5 s) and 1 false positive (`person_006`, 10.0 s).
- Over all 151 images, which **count as failures even where snapshots are correct**:
  - 1 unmatched static prediction (`container_013`, 10.1 s);
  - 6 of 1633 due static object-instances missing (`row_3`, `row_5`, `side_1` at 0.0 s; `side_2` at
    0.0 and 0.1 s; `back_1` at 8.5 s);
  - a second person in 7 images (9.8-10.4 s);
  - the person was never lost after the first box.

In-view objects without a box were still reported: 39 cases, position median 11.2 cm against 6.7 cm
with a box.

## 4. Perturbed detections (seed 0)

| Metric | Baseline | drop30 | jitter5 | nobias |
|---|---|---|---|---|
| In-view found | 255/256 | 255/256 | 255/256 | 255/256 |
| Position mean m | 0.113 | 0.135 | 0.129 | 0.223 |
| Within 10 cm | 61% | 54% | 57% | 29% |
| Within 25 cm | 87% | 86% | 82% | 58% |
| Yaw mean rad | 0.239 | 0.342 | 0.348 | 0.312 |
| Out-of-view mean m | 0.055 | 0.059 | 0.069 | 0.086 |
| ID switches | 0 | 0 | 0 | 0 |

`drop30` shows status agreement 0.792, but that is an artifact: it was scored against ground truth
built for the original detections. Perturbed variants need their ground truth rebuilt.

## 5. Gaps and failures

| # | Failure | Evidence | Cause | Status |
|---|---|---|---|---|
| G1 | `row_5` yaw about 80-88 deg for long periods; position up to 36 cm | [yaw](evidence/images/fail_1_container_yaw.png), [position](evidence/images/fail_2_position.png) | About half hidden behind a drum | hypothesis |
| G2 | `row_2` yaw about 80 deg, 1.0-3.0 s | [yaw](evidence/images/fail_1_container_yaw.png) | Both orientations fit the 2D box about equally (1.2 x 1.0 m) | hypothesis |
| G3 | `side_3` yaw 89 deg at 8.0 s | [other](evidence/images/fail_3_other.png) | Partly outside image and behind the person; footprint close to square (1.33 x 1.12 m) | hypothesis |
| G4 | `row_6` position 40 cm; length 1.12 vs 1.36 m | [position](evidence/images/fail_2_position.png) | Far and behind the person | hypothesis |
| G5 | `row_3` position 31 cm; size 1.10 x 0.94 vs 0.86 x 0.84 m | [other](evidence/images/fail_3_other.png) | Pallet size prior | hypothesis |
| G6 | Person 54 cm at 12.0 s | [person](evidence/images/fail_4_person_drum.png) | Cut by image edge but noisy box stops short, so the cut is not detected | hypothesis |
| G7 | Drum `back_1` missed at 8.5 s | [drum](evidence/images/fail_4_person_drum.png) | First box, confidence 0.75, below the 0.8 single-box report threshold | verified (box and code) |
| G8 | Second person, 9.8-10.4 s | `all_frames.txt` | Not diagnosed | unknown |
| G9 | `container_013` unmatched at 10.1 s | `all_frames.txt` | Not diagnosed | unknown |
| G10 | Static objects missing in the first 0.1 s | `all_frames.txt` | Probably too few or too weak boxes to report | hypothesis |

## 6. Not measured, and limitations
- One recording; no other layout, path, speed, start time or real detector.
- Baseline constants and size priors were tuned on this recording's ground truth (author's notes).
- Single seed for perturbations; two timing runs only.
- Position and yaw between snapshots are not measured.
- Ceiling experiments (remove false boxes, true-shape edges, fill misses) not run.
- Image-based yaw cues not tested.
- Historical scores in `baseline/README.md` refer to different data.

## 7. Claims tested and found wrong or overstated
- Missing bottom-edge correction hurts person localization: wrong; adding it creates a -0.21 m bias.
- 100 ms per step: our assumption from the 10 Hz camera, not a requirement.
- Latency grows with recording length: not seen within 15 s.
- Input false boxes and misses leave a large margin in output detection: the world model absorbs most.
- A projected previous estimate would be a much better starting point: the baseline already does this.
- Detected-minus-projected edge offsets are detector noise: not clean (occlusion and shape effects).
