"""Score submissions against session_a. usage: score.py SUBMISSION..."""
import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from evaluate_submission import Config, report, score
for p in sys.argv[1:]:
    s, _ = score(Path(p), Path('session_a/ground_truth/ground_truth.jsonl'), Path('session_a/input'),
                 Path('submission_schema/submission.schema.json'), Config())
    print(f'=== {Path(p).stem}')
    print(report(s))
