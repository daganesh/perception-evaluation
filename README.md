# Perception engineering: evaluate and improve a world model

A robot drives through a simulated warehouse. It observes goods and people
through one camera. A world model estimates where objects are relative to the
robot and maintains knowledge of objects after they leave the camera's view.

You receive an existing implementation, a development recording and evaluation
tools. Your task is to understand the implementation, assess it, and improve it.
The baseline is a starting point, not proof that its design or assumptions are
right for every situation.

**Your submission will be assessed on improvements in any meaningful operational
or business way.** Identifying what constitutes a meaningful improvement in this
system is part of the assignment. Explain why your chosen objective matters,
define how to measure it, and demonstrate the improvement with reproducible
before/after evidence. We do not prescribe an optimization target or a list of
metrics. Explain tradeoffs and the limits of what your experiments establish.
The supplied scorer is an evaluation tool, not the whole assignment.

## Work in Git from the beginning

Submit a Git repository with access for the hiring team and its complete
development history. Commit the supplied kit before making changes, then commit
meaningful increments throughout your investigation and implementation. We will
review the history alongside the final result. Do not replace it with one final
snapshot or squash the entire exercise; there is no required commit count.
AI coding tools are allowed. You must understand and be able to explain and
modify your submission. Keep secrets and dependency caches out of Git.

## Get started

Python 3.10+ is required. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python baseline/solve.py session_a/input baseline_a.jsonl
python tools/score_session.py session_a baseline_a.jsonl results_baseline_a
```

The solver writes snapshots to `baseline_a.jsonl`. Scoring produces a printed
report plus `summary.json` and `per_timestamp.jsonl` in the results directory.
These commands run locally; no ROS, simulator installation or model API key is
required. The baseline does not read the images, but your implementation may.

Read `submission_schema/conventions.md` before working: it defines timestamps,
coordinate frames, units, bounding boxes and the required output semantics.

## What is included

| Path | Purpose |
|---|---|
| `baseline/solve.py` | Supplied implementation; retain unchanged for comparison |
| `baseline/README.md` | Original author's architecture notes and historical findings |
| `session_a/input/` | Development inputs: images, calibration, robot poses and noisy detections |
| `session_a/ground_truth/` | Reference answers for development-time evaluation only |
| `submission_schema/` | Output schema, conventions and an illustrative example |
| `tools/score_session.py` | Runs the supplied evaluation against reference answers |
| `requirements.txt` | Versions of dependencies for the supplied code |

The original author's notes describe a version of the development recording
with less detection noise. Their historical scores are not measurements of this
kit. Run the baseline yourself and establish your own comparison.

The development input contains:

- `recording/images.jsonl` and `recording/images/`: camera images and timestamps;
- `calibration.json`: camera intrinsics and its mounting on the robot;
- `robot_poses.jsonl`: the robot's pose in the world;
- `detections.jsonl`: timestamped 2D boxes, classes and confidences, without object
  identities or depth. Detections may be missing, noisy, false or duplicated;
- `evaluation_timestamps.json`: the instants at which to emit snapshots.

## Your work

1. Understand the task, interfaces and baseline. Establish a reproducible baseline
   measurement and identify a meaningful operational or business objective.
2. Design and justify your evaluation. Add your own tests or benchmark cases
   beyond running the supplied scorer unchanged. Document assumptions and separate
   evidence used for development from evidence used to support your conclusions.
3. Implement an improvement and compare it with the baseline under comparable
   conditions. Include unfavorable results and explain what you did not establish.

You may change the architecture or retain it. Implement your version outside
`baseline/` and preserve the input data, schema and original scorer so the starting
point remains reproducible. Additional evaluation code belongs alongside them.

## Runtime and evaluation rules

- At each output timestamp, use only inputs at or before that timestamp. Processing
  a recording offline does not permit looking ahead.
- Provide one program with one set of settings, callable as:
  `python solve.py <input_folder> <submission_file>`.
  Its behavior must not depend on the recording's name or path.
- Ground truth is for evaluation, never a runtime input. Do not embed reference
  answers, fixed object positions or identities for this recording in the solver.
- Keep the published output format and semantics. The example submission is
  illustrative; its values are not answers to this recording.
- After submission, we will run your code ourselves on recordings not provided
  in this kit, under the same published input/output contracts. Your evaluation
  design and explanation are assessed alongside the observed results.

The simulator's people move in a fixed arms-out pose; do not assume animated gait.

## Submit

- A repository link accessible to the hiring team, preserving development history.
  Identify the final submission commit in your README. A ZIP alone is insufficient.
- The runnable implementation, dependency versions, and exact reproduction commands.
- `submission_a.jsonl`, generated by your implementation, plus the benchmark code,
  configurations and evidence supporting the baseline/improvement comparison.
  Commit required artifacts or provide accessible, versioned links for large files.
- A concise report: your chosen objective and why it matters, evaluation design,
  before/after results, unsuccessful attempts, tradeoffs and limitations. State
  time spent and unfinished work.
- An architecture explanation file in any format: how and why responsibilities
  and interactions changed, or why retaining the architecture was appropriate.
  Identify this file in your README. Diagrams are optional.

Do not submit credentials, virtual environments or dependency caches.

## Project documents

[Record of every experiment, measurement and result so far](docs/experiments-record.md).

[Rules revision R1](docs/rules-revision-r1.md): the acceptance rules were revised after seeing results (paired
statistics, guardrail tolerances, run time judged only in real-time mode) and the earlier iterations re-judged
post hoc; the pre-registered verdicts are kept beside the new ones.

[Flags and combinations](docs/flags-and-combinations.md): rule R2 separates "accepted as an opt-in flag" from
"promoted to default", with tooling to judge combinations of flags. Post hoc, `it060` is accepted as a flag and
nothing is a candidate for the defaults. The flag `box_refine` (it080: static boxes refined from the image with
GrabCut, [box refinement by default](docs/box-refine-default.md)) is not accepted under R2 but is on by default by
the owner's decision, except with `--rt` (`--flag box_refine` / `--no-flag box_refine` override either way).
