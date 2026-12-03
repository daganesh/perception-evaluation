#!/usr/bin/env python3
"""Score a submission against one session's ground truth.

    score_session.py SESSION_DIR SUBMISSION.jsonl [RESULTS_DIR]

`SESSION_DIR` holds `input/` (what the solution read) and `ground_truth/`;
the submission format is read from `submission_schema/` beside the session.
Prints the three-part report that `submission_schema/conventions.md`
describes; `RESULTS_DIR` gets `summary.json` and `per_timestamp.jsonl` (per
evaluation timestamp: each object, what it was matched to and how far off).
The rules are the module docstring of `evaluate_submission.py`.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_submission import Config, SubmissionError, report, score, write_results  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    session, submission = Path(argv[0]), Path(argv[1])
    ground_truth = session / "ground_truth" / "ground_truth.jsonl"
    if not ground_truth.exists():
        print(f"{session} has no ground truth here: it is scored by whoever holds it",
              file=sys.stderr)
        return 2
    try:
        summary, details = score(
            submission, ground_truth, session / "input",
            session.resolve().parent / "submission_schema" / "submission.schema.json", Config())
    except (SubmissionError, json.JSONDecodeError) as exc:
        print(f"invalid submission {submission}:\n{exc}", file=sys.stderr)
        return 2
    print(report(summary))
    if len(argv) == 3:
        write_results(Path(argv[2]), summary, details)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
