#!/usr/bin/env python3
"""Run time only: repeat an iteration's step times next to its parent's, under the same load.

    python experiments/repeat_step_time.py RUN_DIR PARENT --jobs 6 --tag jobs6

RUN_DIR is a finished run folder (its inputs and settings are reused), PARENT an
iteration name (its settings are read from the definition). For every variant of the
run, both settings are run traced on the every-image input, parent and iteration next
to each other in one pool, with OMP_NUM_THREADS=1. Nothing recorded is changed: raw
output goes to experiments/runs/_timing/<iteration>_<tag>/ (never overwritten), the
summary to experiments/results/<iteration>_timing_<tag>.json.

Rule for it060's rejection criterion OR3, written before the repeat was run: it is
confirmed if, with --jobs 6 (the load protocol of every recorded run), the mean over
the 11 variants of (iteration step p50 - parent step p50) exceeds 500 ms. A repeat
with --jobs 1 is reported for information only.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import iterations  # noqa: E402
import metrics  # noqa: E402
from run_iteration import solve  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('parent')
    ap.add_argument('--jobs', type=int, required=True)
    ap.add_argument('--tag', required=True)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    summary = json.loads((run / 'summary.json').read_text())
    name = summary['iteration']
    out = iterations.RUNS / '_timing' / f'{name}_{args.tag}'
    out.mkdir(parents=True, exist_ok=False)
    parent = iterations.load(args.parent)
    settings = {args.parent: parent['settings'], name: json.loads((run / 'resolved_settings.json').read_text())}
    for key, value in settings.items():
        (out / f'{key}.settings.json').write_text(json.dumps(value, indent=1) + '\n')
    variants = list(summary['variants'])
    load = {'start': [round(x, 2) for x in os.getloadavg()]}

    def execute(task):
        variant, key = task
        work = out / variant / key
        work.mkdir(parents=True)
        seconds = solve(iterations.REPO / parent['solver'], run / 'variants' / variant / 'all_frames_input',
                        work / 'submission_all_frames.jsonl', work / 'solver', out / f'{key}.settings.json',
                        work / 'trace.jsonl.gz')
        step = metrics.step_times(read_trace(work / 'trace.jsonl.gz'))
        row = {'p50_ms': round(step['p50_ms'], 1), 'p95_ms': round(step['p95_ms'], 1), 'wall_s': round(seconds, 1),
               'load_after': round(os.getloadavg()[0], 2)}
        if key == name:      # the repeat must reproduce the recorded run's output
            row['same_output_as_run'] = ((work / 'submission_all_frames.jsonl').read_bytes()
                                         == (run / 'variants' / variant / 'submission_all_frames.jsonl').read_bytes())
        print(variant, key, row, flush=True)
        return row

    tasks = [(v, key) for v in variants for key in (args.parent, name)]
    with ThreadPoolExecutor(args.jobs) as pool:
        rows = dict(zip(tasks, pool.map(execute, tasks)))
    load['end'] = [round(x, 2) for x in os.getloadavg()]
    per = {v: {'parent': rows[v, args.parent], 'iteration': rows[v, name],
               'delta_p50_ms': round(rows[v, name]['p50_ms'] - rows[v, args.parent]['p50_ms'], 1)} for v in variants}
    mean = {k: round(sum(per[v][k]['p50_ms'] for v in variants) / len(variants), 1) for k in ('parent', 'iteration')}
    record = {'iteration': name, 'parent': args.parent, 'jobs': args.jobs, 'cpus': os.cpu_count(),
              'load_average': load, 'mean_p50_ms': mean,
              'mean_delta_p50_ms': round(mean['iteration'] - mean['parent'], 1), 'variants': per}
    (iterations.RESULTS / f'{name}_timing_{args.tag}.json').write_text(json.dumps(record, indent=1) + '\n')
    print('mean step p50 ms', mean, 'delta', record['mean_delta_p50_ms'], 'load', load)
    return 0


if __name__ == '__main__':
    sys.exit(main())
