# .agents — knowledge base for perception-evaluation

A take-home perception exercise: a causal world model that turns one camera's
noisy 2D detections and robot poses into robot-frame object snapshots, with a
supplied baseline solver and scorer to compare against.

Read `README.md` (the assignment) and `submission_schema/conventions.md` (the
output contract) before changing anything.

## Knowledge

| File | What it covers |
|---|---|
| [knowledge/architecture.md](knowledge/architecture.md) | Directory layout, entry points, data flow, dependencies |
| [knowledge/dev-environment.md](knowledge/dev-environment.md) | Python setup, exact run/score commands, runtimes, gotchas |
| [knowledge/testing.md](knowledge/testing.md) | How results are evaluated today, how to add unit tests |
| [knowledge/data-and-conventions.md](knowledge/data-and-conventions.md) | Input files, frames, timestamps, bbox and output semantics |
| [knowledge/static-objects.md](knowledge/static-objects.md) | Baseline prism fit, association, track lifecycle, `CFG` knobs |
| [knowledge/person-tracking.md](knowledge/person-tracking.md) | Baseline person Kalman filter, out-of-view uncertainty |
| [knowledge/evaluation-scoring.md](knowledge/evaluation-scoring.md) | What the scorer measures, its outputs, how to read them |
| [knowledge/real-time-mode.md](knowledge/real-time-mode.md) | `--rt`: per-track path selection, its settings, how its work and time are measured |
| [knowledge/assignment-rules.md](knowledge/assignment-rules.md) | Hard constraints: causality, no ground truth at runtime, Git history |
| [knowledge/acceptance-rules.md](knowledge/acceptance-rules.md) | How an experiment iteration is judged: `compare.py`, pre-registered, R1 and flag-level (R2) verdicts, paired statistics, combinations |
| [knowledge/image-box-refinement.md](knowledge/image-box-refinement.md) | Offline box refinement from the image (GrabCut, SAM 2.1, face corners): files, commands, results |
| [knowledge/shortfall-profile.md](knowledge/shortfall-profile.md) | Offline profile of the fit cost over the bottom-edge shortfall: tooling, commands, result |
| [knowledge/code-review.md](knowledge/code-review.md) | Known defects from the code review (F1-F8), facts before changing the fit or tracker, review commands |

## Skills

| File | When to use |
|---|---|
| [skills/bug-fix.md](skills/bug-fix.md) | A solver or tool produces wrong output, crashes or violates the contract |
| [skills/new-feature.md](skills/new-feature.md) | Implementing an improvement to the world model or adding evaluation code |
| [skills/write-test.md](skills/write-test.md) | Adding a unit test or a synthetic benchmark case |
| [skills/benchmark-compare.md](skills/benchmark-compare.md) | Producing reproducible before/after evidence against the baseline |

## Keeping Knowledge Up to Date

After any change that affects architecture, module responsibilities, CLI
commands, the output format, dev workflow or evaluation method, update the
relevant file in `.agents/knowledge/` (and `.agents/skills/` if a workflow
changed) **in a separate commit** from the code change, e.g.
`docs(agents): describe new solver module layout`. Keep each knowledge file
20–60 lines, reference real paths, and use commands you have actually run.
If you add a new subsystem, add a knowledge file for it and list it above.
