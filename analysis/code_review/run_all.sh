#!/bin/sh
# Reproduce the measurements quoted in docs/code-review.md (about 6 minutes; evaluation tooling: reads ground truth).
# usage: sh analysis/code_review/run_all.sh        (from the repository root, with the kit's virtualenv active)
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
HERE="$REPO/analysis/code_review"
OUT="$REPO/analysis_out/code_review"       # git-ignored
mkdir -p "$OUT/chk"
[ -f "$OUT/trace.jsonl.gz" ] || python "$REPO/solver/solve.py" "$REPO/session_a/input" "$OUT/sub.jsonl" --trace "$OUT/trace.jsonl.gz"
[ -f "$OUT/base.jsonl" ] || python "$REPO/baseline/solve.py" "$REPO/session_a/input" "$OUT/base.jsonl"
cmp "$OUT/base.jsonl" "$OUT/sub.jsonl" && echo "baseline and solver/ outputs are byte-identical"
python "$REPO/tools/score_session.py" "$REPO/session_a" "$OUT/sub.jsonl" "$OUT/res"
cd "$OUT/chk"                               # the scripts read ../trace.jsonl.gz, ../sub.jsonl, ../base.jsonl, ../res
for s in trace_stats.py:../trace.jsonl.gz per_obj.py:../res row5.py gt_edges.py gt_edges2.py gt_meta.py person_meas.py person_tl.py t1_session.py t1_big.py synth.py misc.py; do
    echo "== ${s%%:*}"
    case "$s" in *:*) python "$HERE/${s%%:*}" "${s#*:}" ;; *) python "$HERE/$s" ;; esac
done
echo "== fix measured, repository code untouched: detector shrink only on edges not cut by the image"
python "$HERE/run_patched.py" shrink_unclipped "$OUT/p_shrink"
