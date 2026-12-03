#!/bin/sh
# Re-run every exploration measurement. From the repository root, with .venv set up:
#   .venv/bin/pip install -r requirements.txt -r analysis/requirements.txt
#   sh analysis/exploration/run_all.sh [OUT]
set -eu
OUT=${1:-analysis_out}
PY=.venv/bin/python
X=analysis/exploration
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
mkdir -p "$OUT/text"
# Timing runs go alone.
{ /usr/bin/time -p $PY baseline/solve.py session_a/input "$OUT/baseline_a.jsonl"; } 2> "$OUT/text/baseline_time.txt"
$PY tools/score_session.py session_a "$OUT/baseline_a.jsonl" "$OUT/results" > "$OUT/text/baseline_score.txt"
$PY $X/prof.py "$OUT/baseline_a.jsonl" > "$OUT/text/profile.txt"
$PY $X/breakdown.py "$OUT" > "$OUT/text/breakdown.txt"
$PY $X/starts.py > "$OUT/text/starts.txt"
$PY $X/stress.py "$OUT"
for n in drop30 jitter5 nobias; do $PY baseline/solve.py "$OUT/$n" "$OUT/$n.jsonl" & done; wait
$PY $X/score.py "$OUT/drop30.jsonl" "$OUT/jitter5.jsonl" "$OUT/nobias.jsonl" > "$OUT/text/perturbed_scores.txt"
for f in 0.0 0.03 0.055 0.08; do $PY $X/person.py "$OUT" $f > "$OUT/text/person_$f.txt" & done; wait
cat "$OUT"/text/person_0*.txt > "$OUT/text/person_correction.txt"; rm "$OUT"/text/person_0*.txt
$PY $X/allframes.py "$OUT" > "$OUT/text/all_frames.txt"
$PY $X/viz.py "$OUT" > "$OUT/text/viz.txt"
echo done
