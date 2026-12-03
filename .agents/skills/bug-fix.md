# Skill: fix a bug

Commands assume the new solver lives at `solver/solve.py`; adjust if not.

Applies to a new solver (outside `baseline/`) or added evaluation code.
Never "fix" `baseline/solve.py`, the scorer or the input data — they are the
reproducible reference.

1. Set up and reproduce on the development session:
   ```bash
   source .venv/bin/activate
   python solver/solve.py session_a/input submission_a.jsonl
   python tools/score_session.py session_a submission_a.jsonl results_a
   ```
   An exit code of 2 from the scorer means a schema/JSON problem — read the
   message it prints.
2. Localise the failure in `results_a/per_timestamp.jsonl`: find the
   timestamp and `gt_id` in `missing`, `unmatched_predictions`,
   `id_switches`, or a match with large `error_m`:
   ```bash
   python -c "import json
   for l in open('results_a/per_timestamp.jsonl'):
       d=json.loads(l)
       for m in d['matches']:
           if m['error_m']>0.3: print(d['timestamp_ns'],m['gt_id'],m['object_id'],round(m['error_m'],3))
       if d['missing'] or d['id_switches']: print(d['timestamp_ns'],'missing',d['missing'],'switches',d['id_switches'])"
   ```
3. Compare with the baseline on the same timestamps to tell a regression
   from a pre-existing weakness:
   ```bash
   python baseline/solve.py session_a/input baseline_a.jsonl
   python tools/score_session.py session_a baseline_a.jsonl results_baseline_a
   ```
4. Find the root cause in code: check against
   `submission_schema/conventions.md` (inclusive bbox ends, frame direction
   of `T_a_b`, yaw symmetry, `status` rule) and the relevant knowledge file.
5. Write a failing unit test that captures it (see `write-test.md`).
6. Fix the cause, not the symptom. Do not read ground truth or use future
   detections in the solver to make it pass.
7. Run the unit tests and the full score again:
   ```bash
   python -m unittest discover -s tests -v
   python tools/score_session.py session_a submission_a.jsonl results_a
   ```
   Confirm no other metric regressed (see `benchmark-compare.md`).
8. Commit the fix with its test, then open a PR:
   ```bash
   git add -A && git commit -m "fix: state the root cause and the effect"
   git push -u origin HEAD
   gh pr create --repo daganesh/perception-evaluation --base main --fill
   ```
9. If the fix changed behaviour described in `.agents/knowledge/`, update it
   in a separate commit.
