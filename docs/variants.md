# Perturbed test sequences

Variants of `session_a`, ground truth rebuilt for each, and two metric sets. Baseline numbers:
[results/baseline/summary.json](../results/baseline/summary.json). All of this is evaluation tooling:
it reads ground truth and none of it is a solver input.

## 1. How to run

From the repository root, with the dependencies of `requirements.txt` installed:

```sh
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s benchmark/tests -v      # builder and metric tests, runs no solver
python benchmark/run.py --jobs 6                       # build, run baseline, score, write summary
python benchmark/run.py --solver path/to/solve.py --name mine
python benchmark/build_variants.py                     # only build the sessions
python tools/score_session.py benchmark_out/sessions/loop \
    benchmark_out/runs/baseline/loop/submission.jsonl  # the official scorer on one variant
python benchmark/trace_baseline_tracks.py loop person_006   # boxes behind a baseline track
```

| Path | Content |
|---|---|
| `benchmark/variants.json` | Variant definitions, including which are held out |
| `benchmark/build_variants.py` | Writes `<variant>/{input,ground_truth}/`; images are symlinks |
| `benchmark/all_frames.py` | Metrics over every image |
| `benchmark/run.py` | One command for everything |
| `benchmark_out/` | Generated sessions and raw outputs (git-ignored) |
| `results/<name>/summary.json` | Committed results |

The runner calls the solver twice per variant: on `input/` (official scorer) and on a linked copy that
asks for a snapshot at every image (all-frames metrics). It also runs it on `session_a` itself for the
identity check. `--include-held-out` is needed to run or score a held-out variant.

## 2. Variants

| Variant | What it is | Images | Evaluation instants | Held out |
|---|---|---|---|---|
| `identity` | Source frames 0-150, rebuilt | 151 | 30 | |
| `reversed` | Frames 150-0 | 151 | 29 | **yes** |
| `loop` | 0-150, then 149-0 (turning frame not repeated), 30 s | 301 | 59 | |
| `speed_1p5` | 101 frames kept, time divided by 1.5 | 101 | 30 | |
| `later_start_a` | Frames 45-150 (starts at 4.5 s) | 106 | 21 | |
| `later_start_b` | Frames 90-150 (starts at 9.0 s) | 61 | 12 | **yes** |
| `noise_s0` ... `noise_s5` | Each box dropped with p = 0.3, then edge jitter with sigma 5% of box size; seeds 0-5 (3-5 added in phase 2; the baseline tables below cover 0-2) | 151 | 30 | |
| `no_bottom_bias` | Bottom edges moved down by 0.055/0.945 of box height, unless the box touches the image bottom | 151 | 30 | |

No solver has been run or scored on `reversed` or `later_start_b`. Their data are built and pass the
structural tests. See the limits of this hold-out in section 6.

## 3. How inputs and truth are rebuilt

### Inputs
- A variant is a list of source frames. Output time advances by the source time between consecutive
  frames, in either direction, divided by the speed. It starts at 0 and strictly increases.
- Detections and their labels move with their frame. A dropped box takes its label with it and
  `detection_index` is renumbered.
- Robot poses: at speed 1 the source 30 Hz poses, re-timed. At 1.5x they are interpolated to about
  30 Hz (position linear, yaw on the shorter arc), with the exact source pose at every image.
- `speed_1p5`: all 30 source snapshot frames are kept and the others spread evenly, so image intervals
  alternate between 67 and 133 ms. The motion is exactly 1.5x. The person's peak speed becomes
  1.28 m/s (mean between snapshots; instantaneous peaks are not known). The builder rejects a variant
  above 1.5 m/s.

### Ground truth
Evaluation instants are the output times of source snapshot images (every fifth image, 5-150), except
t = 0. Only there do `in_view` and the person's position exist. `reversed` has 29 because source
image 150 lands on t = 0 and source image 0 has no truth.

| Field | Rule | Exact? |
|---|---|---|
| position, size, class, symmetry | Copied from the source snapshot of that image | Yes |
| `in_view` | Copied from the source snapshot of that image (a property of the image) | Yes |
| `eligibility`, first / last observable | Recomputed from the variant's boxes and labels up to that instant | Yes, given the labels |
| person `yaw` (walking direction) | Plus pi where the frames play backwards. Not scored | Direction between frames only |
| `image_evidence` | Bounds, see below | **Approximate** |

`image_evidence` is cumulative over the history and the source gives it only at snapshots, in source
order. `ground_truth.jsonl` holds the **lower bound**: `visible` if a shown frame has a labelled box in
the original detections (also if the variant dropped it) or is a snapshot with the object in view; a
level is also certain if the whole run of source frames in which it was first reached is shown.
`ground_truth_evidence_upper.jsonl` holds the upper bound (the source level at the first snapshot not
earlier than any shown frame). Ambiguous object-instants, all for objects not yet due: `reversed` 64,
`speed_1p5` 17, `later_start_a` 29, `later_start_b` 35, the others 0. The field only decides whether a
prediction on a never-boxed object is excused. For every variant run here, the baseline's prediction
counts are identical under both bounds.

## 4. All-frames metrics

Beside the official scorer (`tools/`, unchanged), over every image:

- **Static objects** (true positions are constant, so no interpolation): due from the first labelled
  box in the variant; matched per class within 1 m. Counts of misses, duplicates, false positives (no
  true object of the class within 1 m), and predictions on a real object that has no box yet (kept
  apart; the official scorer would excuse or penalise them by `image_evidence`). Position error, yaw
  error, images with yaw error over 30 and 45 degrees, **yaw flips** (the estimate itself turns by
  more than 45 degrees between two consecutive matches, modulo symmetry) and **id switches**.
- **Person counts**: images with fewer or more persons reported than are due.
- **Person position, APPROXIMATE**: truth interpolated linearly (in source time) between snapshots.
  Interpolating each snapshot from its neighbours, at twice the spacing used, errs by 0.04 m on
  average, 0.20 m at p95 and 0.32 m at worst. Images before source image 5 are not scored.

Counts grow with the number of images: compare rates, not counts, across variants of different length.

## 5. Validation

- `identity`: the seven input and ground-truth files are equal to `session_a`'s, byte for byte. The
  baseline's submission is byte-identical to the one from `session_a`, the official summary is equal,
  and it equals the one recorded in `docs/evidence/outputs/baseline_summary.json`. **Passed.**
  This is a real check for re-timing, labels, eligibility and first / last observable. For `in_view`,
  positions and `image_evidence` it holds by construction.
- The all-frames metrics on `identity` reproduce the first session's separate script: 6 missing static
  instances, one unmatched `container_013` at 10.1 s, a second person in 7 images.
- `no_bottom_bias` reproduces the first session's `nobias` figures (position 0.223 m, yaw 0.312 rad,
  29% within 10 cm, 58% within 25 cm).
- In every variant run, the snapshots at the evaluation instants are identical between the two solver
  runs.
- `benchmark/tests`: strictly increasing clocks; poses and image links match the source frame; labels
  stay with their boxes; eligibility recomputed independently; cutting a variant short changes nothing
  before the cut; person speed limit; held-out variants skipped; the all-frames metrics count injected
  faults correctly (on `identity`).

## 6. Limitations

- **One scene.** Every variant shows the same objects, the same person and mostly the same images.
  They test sensitivity to order, timing, history and noise, not generalization to a new place.
- **The hold-out is weak.** The return leg of `loop` is the frame order of `reversed` (with a warm world
  model), and its failures were inspected. `later_start_b` is a suffix of recordings used here. Treat
  both as checks of one configuration, not as unseen data.
- `loop` repeats identical detection noise, so a false box can be seen twice. Robot and person reverse
  velocity instantly at the turn.
- Played backwards, the robot drives in reverse and the person walks backwards relative to the render.
- `speed_1p5` only removes frames: no motion blur, and the intervals are uneven.
- The noise is synthetic (independent drops and Gaussian jitter, no new false boxes). Three seeds.
- `no_bottom_bias` assumes the baseline's own 5.5% shortfall and also moves false boxes and boxes
  whose bottom is hidden by another object.
- Run times in the summary were taken with 6 runs in parallel on 8 cores. They are not comparable with
  the first session's 62-69 s.

### 6.1 Contamination of the hold-out, and what it implies

The held-out variants are not independent of the development data:

- **`reversed` is contained in `loop`.** The return leg of `loop` (source frames 149 to 0) shows the
  same images, detections and false boxes in the same order as `reversed` (150 to 0). Only the world
  model's state differs: in `loop` it arrives warm, having seen the forward pass; in `reversed` it starts
  empty. Every failure on `loop`'s return leg was inspected during development (section 8, items 3-4).
- **`later_start_b` is a suffix** of `identity`, `loop`, `speed_1p5` and `later_start_a`: the same frames
  9.0-15.0 s, only with an empty world model at 9.0 s.

What this implies for conclusions:

- A result on the hold-out says that **one final configuration behaves the same on re-orderings of the
  same scene** with a cold start. It does not show generalisation to a new place, path, detector or
  person, and it cannot rescue a change whose gain comes from this scene's few objects.
- On `reversed`, behaviour that depends only on the frame order (association, births from false boxes,
  wrong-yaw episodes on the return path) is **partly known in advance** from `loop`; behaviour that
  depends on starting cold (first estimates, early reports) is not. A good result there is weaker
  evidence than the same result on unseen data; a bad one is still informative.
- `later_start_b` mainly tests **cold-start behaviour** in a part of the scene already used; its
  12 evaluation instants make it small.
- The hold-out is run **once**, for the final configuration and the baseline, and nothing is tuned
  after it ([experiment plan](experiment-plan.md), gate G3). Generated scenes are the remedy for the
  generalisation question (plan, section 6).

### 6.2 Ceiling variants

`benchmark/ceiling.py` builds oracle variants (`<base>__<oracle>`) from the non-held-out variants with
the same builder (`oracle` hook in `build_variants.py`): false boxes removed, static boxes replaced by
their true projected prism, or missing static boxes filled. They are evaluation tooling: they modify
inputs with ground truth and exist only to bound what a solver change can gain
([experiment plan](experiment-plan.md), section 3). None is built from a held-out variant.

## 7. Baseline results

### Official scorer (evaluation instants)

| Variant | In view found | FP | Position mean / p95 m | Within 25 cm | Yaw mean / p95 rad | Memory kept | Memory position mean m | Id switches |
|---|---|---|---|---|---|---|---|---|
| identity | 255/256 | 1 | 0.113 / 0.330 | 87% | 0.239 / 1.408 | 93/93 | 0.055 | 0 |
| loop | 505/506 | 6 | 0.097 / 0.316 | 90% | 0.251 / 1.423 | 213/213 | 0.045 | 0 |
| speed_1p5 | 255/256 | 2 | 0.140 / 0.434 | 84% | 0.281 / 1.383 | 93/93 | 0.083 | 0 |
| later_start_a | 164/165 | 1 | 0.111 / 0.288 | 89% | 0.280 / 1.445 | 64/64 | 0.127 | 0 |
| noise_s0 | 255/255 | 0 | 0.134 / 0.378 | 87% | 0.398 / 1.412 | 93/93 | 0.067 | 0 |
| noise_s1 | 255/256 | 1 | 0.129 / 0.361 | 81% | 0.296 / 1.384 | 93/93 | 0.057 | 0 |
| noise_s2 | 255/255 | 0 | 0.144 / 0.384 | 80% | 0.317 / 1.384 | 93/93 | 0.074 | 0 |
| no_bottom_bias | 255/256 | 1 | 0.223 / 0.485 | 58% | 0.312 / 1.475 | 93/93 | 0.086 | 0 |

No variant has an official duplicate. The person out of view was kept, and inside the stated radius, at
every such instant. Noise variants are scored against their own eligibility, so their in-view totals
differ.

### All images

| Variant | Static: due instances | Missed | Dup. | FP | Position mean / p95 m | Yaw over 45 deg (share of yaw matches) | Yaw flips | Id sw. | Person: images missing / extra | Person position mean m, boxed images (approx.) |
|---|---|---|---|---|---|---|---|---|---|---|
| identity | 1633 | 6 | 1 | 0 | 0.092 / 0.315 | 158/1353 (12%) | 25 | 0 | 0 / 7 | 0.23 |
| loop | 3433 | 6 | 1 | 12 | 0.071 / 0.237 | 308/2703 (11%) | 25 | 0 | 0 / 17 | 0.26 |
| speed_1p5 | 1092 | 7 | 0 | 1 | 0.121 / 0.392 | 112/902 (12%) | 9 | 0 | 0 / 8 | 0.22 |
| later_start_a | 1076 | 8 | 1 | 0 | 0.115 / 0.304 | 154/841 (18%) | 7 | 0 | 0 / 7 | 0.22 |
| noise_s0 | 1630 | 8 | 1 | 0 | 0.106 / 0.358 | 267/1349 (20%) | 14 | 0 | 0 / 0 | 0.27 |
| noise_s1 | 1629 | 11 | 0 | 0 | 0.103 / 0.356 | 186/1346 (14%) | 5 | 0 | 1 / 7 | 0.22 |
| noise_s2 | 1629 | 12 | 0 | 1 | 0.116 / 0.349 | 245/1349 (18%) | 10 | 0 | 0 / 0 | 0.26 |
| no_bottom_bias | 1633 | 6 | 1 | 0 | 0.187 / 0.476 | 169/1353 (12%) | 9 | 0 | 0 / 7 | 0.24 |

## 8. What the variants reveal

Source image numbers are used so that variants can be compared (image 98 = 9.8 s of the source).

### Verified (measured, or traced to boxes with `trace_baseline_tracks.py`)

1. **The second person (G8 in [findings](findings.md)) is two false boxes.** The track is built from the
   false person boxes of source images 96 and 98 and reported once it has two (traced in `loop`, on
   both passes; the first pass is the same input as `identity`). An extra person also appears at the
   same source time in `speed_1p5`, `later_start_a`, `noise_s1` and `no_bottom_bias`, which contain both
   boxes. It is absent in `noise_s0` and `noise_s2`, where the box of image 96 was dropped.
2. **`container_013` (G9) is a second track on `row_5`**, born from one sliver of `row_5` at the right
   image border with confidence 0.93, which is enough to be reported at once; it is 0.52 m from `row_5`.
3. **`loop` adds ghosts on the return leg**: three static tracks (`container_020`, `pallet_024`,
   `pallet_026`; 12 images) and a person (`person_007`, 3 images).
   - `container_020` and `person_007` are one false box each, seen twice because the loop replays it
     around the turn. This is mainly an artifact of the variant.
   - `pallet_026` is two different false boxes (images 14 and 13); `pallet_024` is a false box (46) and
     a box of `side_3` (42). Two boxes are enough to be reported.
4. **A wrong yaw can persist for a whole second pass.** In `loop`, `row_5` is over 45 degrees wrong
   without interruption from 13.2 s to the end at 30.0 s, which covers all 150 return images. No
   estimate flips on the return leg (25 flips in both `identity` and `loop`).
5. **New or much longer wrong-yaw runs** (source images, error over 45 degrees):

   | Object | `identity` | Variants |
   |---|---|---|
   | `side_3` | 10 images (74-80, 131-133) | `later_start_a` 71 (46-65, 67-114, 131-133); `noise_s2` 77 (72-148) |
   | `back_2` | none | `noise_s0` 64 (87-150) |
   | `row_6` | 16 images, broken, within 54-78 | `noise_s0` 43 (41-83) |
   | `row_5` | 99 of 151 images | `speed_1p5` 99 of 101, `noise_s0` 135, `noise_s1` 150, `noise_s2` 150 (of 151), `no_bottom_bias` 121 |

6. **`speed_1p5` has a ghost container** (`container_006`, one image) made of two false boxes 0.9 s apart
   in the source and 0.6 s apart in the variant. `identity` does not report it.
7. **`speed_1p5` is less accurate**: in-view mean 0.140 against 0.113 m; pallets 0.168 against 0.116 m.
8. **Without the bottom-edge shortfall the baseline's position error doubles** (0.223 m), drums most
   (0.312 against 0.089 m). Known from the first session; now also over all images (0.187 against
   0.092 m).
9. **A cold start costs the first image**: `later_start_a` misses 7 static objects there. By the code, a
   new track is reported at once only with confidence 0.8 or more.
10. **A first estimate from a border-cut sliver can be more than 1 m off.** In `noise_s2`, `row_1`
    starts from a box at the left image border; in its first image (9.4 s) it counts as a miss and a
    false positive. The same track is correct afterwards (mean position 0.06 m from the truth).
11. Not observed in any variant run: an id switch, a lost out-of-view static object at an evaluation
    instant, or a person lost for more than one image (`noise_s1`, at 0.1 s).

### Hypotheses (not tested)

- Item 6: the compressed gap falls within the baseline's 0.65 s lifetime for tentative tracks. This
  follows from the code; the constant was not varied.
- Item 7: fewer boxes per object, or fewer views during the same motion, rather than speed as such.
- Items 4 and 5: footprints that are close to square leave two orientations that fit about equally; the
  first views decide which one the track settles in, and the switch margin keeps it there.
- Item 3: why `pallet_024` and `pallet_026` do not appear on the forward pass (order of births and
  association, or the state of the world model) was not examined.
- The report rule "two boxes" looks too weak against false boxes that recur nearby. A stricter rule may
  delay real objects; neither side was measured.
- Noise raises the share of wrong yaw (14-20% against 12%). Three seeds show a wide spread (mean yaw
  error 0.30-0.40 rad); no significance is claimed.
