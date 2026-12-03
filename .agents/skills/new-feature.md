# Skill: implement an improvement

1. Re-read `.agents/knowledge/assignment-rules.md`. State the operational
   objective the change serves and the metric that will show it.
2. Branch from `main`:
   ```bash
   git checkout main && git pull
   git checkout -b feat/person-memory-radius   # name the branch after the change
   ```
3. Record the baseline measurement first (skip if `results_baseline_a/`
   is current):
   ```bash
   source .venv/bin/activate
   python baseline/solve.py session_a/input baseline_a.jsonl
   python tools/score_session.py session_a baseline_a.jsonl results_baseline_a
   ```
4. Implement outside `baseline/`. For a first version, copy the baseline and
   modify the copy so the diff stays reviewable:
   ```bash
   mkdir -p solver && cp baseline/solve.py solver/solve.py
   git add solver/solve.py && git commit -m "solver: start from unmodified baseline copy"
   ```
   Keep the CLI `python solver/solve.py <input_folder> <submission_file>`,
   one fixed config, no dependence on the input path or ground truth, and
   strict causality (only data with timestamp ≤ snapshot time).
5. Add unit tests for new logic (see `write-test.md`).
6. Run and score:
   ```bash
   python solver/solve.py session_a/input submission_a.jsonl
   python tools/score_session.py session_a submission_a.jsonl results_a
   python -m unittest discover -s tests -v
   ```
7. Compare with the baseline (`benchmark-compare.md`) and write down wins,
   losses and what the experiment does not establish.
8. Commit in meaningful increments (the history is assessed), push, open a PR:
   ```bash
   git add -A && git commit -m "feat: state the change and its measured effect"
   git push -u origin HEAD
   gh pr create --repo daganesh/perception-evaluation --base main --fill
   ```
9. If architecture, CLI or workflow changed, update `.agents/knowledge/`
   (and the architecture explanation file named in `README.md`) in a
   separate commit.
