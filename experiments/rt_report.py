#!/usr/bin/env python3
"""Real-time mode: deterministic work, paths and wall time of a run next to the default's.

    python experiments/rt_report.py DEFAULT_RUN RT_RUN [--repeat TIMING_DIR] [--out-stem STEM]

DEFAULT_RUN and RT_RUN are finished run folders (experiments/runs/<name>) of the
reference (the default settings, or a parent iteration; the tables call it "default")
and of the real-time mode on the same variants. Reads the traces
of the every-image runs and writes STEM.md, STEM.json (default
experiments/results/<rt iteration>_rt_report) and STEM_paths.json (the path of
every track at every image).

Work is counted, not timed: ``nres`` is every call of the fit's residual function
(optimiser steps, finite-difference Jacobian columns, the fan's candidate costs),
so it is the same on every repeat and machine. ``--repeat`` names a folder written
by experiments/repeat_step_time.py; its traces must show the same work, and its
paired step times are reported. Wall time decides nothing.

Criteria evaluated here (docs/rt-mode.md, section 4): RA1 mean over the variants of
(rt residual evaluations per step / default's) <= 0.50; RR3 the same ratio > 0.67.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / 'solver')]
import iterations  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

RA1_MAX, RR3_MIN = 0.50, 0.67
BUDGET_MS = 100.0        # one image period at 10 Hz


def pct(values, q):
    v = sorted(values)
    if not v:
        return None
    k = (len(v) - 1) * q / 100
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def work(trace_path: Path) -> dict:
    """Per-step work of one traced run, and the path rows of a real-time run."""
    steps = [r for r in read_trace(trace_path) if r['type'] == 'step']
    nres, runs, fitted, boxes, ms, ncalls = [], [], [], [], [], []
    paths, reasons, kinds = Counter(), Counter(), Counter()
    projections = 0
    rows = []
    for s in steps:
        fits = s['fits']
        nres.append(sum(f['nres'] for f in fits))
        ncalls.append(sum(f.get('ncalls') or f['nres'] for f in fits))     # older traces: one vector per call
        runs.append(sum(len(f['starts']) for f in fits))
        fitted.append(sum(1 for f in fits if f['starts']))
        boxes.append(len(fits))
        ms.append(s['ms'])
        row = {'t': s['t'], 'skip': [], 'refine': [], 'full': {}}
        for f in fits:
            kinds.update(a['kind'] for a in f['starts'])
            rt = f.get('rt')
            if rt is None:
                continue
            paths[rt['path']] += 1
            paths['frozen'] += bool(rt.get('frozen'))
            projections += 'innovation' in rt
            if rt['path'] == 'full':
                reasons[rt['reason']] += 1
                row['full'][f['id']] = rt['reason']
            else:
                row[rt['path']].append(f['id'])
        rows.append(row)
    n = len(steps)
    return {
        'steps': n, 'fits': sum(boxes), 'nres_total': sum(nres), 'runs_total': sum(runs), 'fitted_total': sum(fitted),
        'nres_per_step': sum(nres) / n, 'ncalls_per_step': sum(ncalls) / n, 'ncalls_total': sum(ncalls), 'runs_per_step': sum(runs) / n, 'fitted_per_step': sum(fitted) / n,
        'boxes_per_step': sum(boxes) / n, 'nres_step_p50': pct(nres, 50), 'nres_step_p95': pct(nres, 95),
        'nres_step_max': max(nres), 'ms_p50': pct(ms, 50), 'ms_p95': pct(ms, 95), 'ms_max': max(ms),
        'ms_mean': sum(ms) / n, 'steps_within_budget': sum(1 for m in ms if m <= BUDGET_MS),
        'ms_per_residual': sum(ms) / max(sum(nres), 1),
        'paths': dict(paths), 'full_reasons': dict(reasons), 'start_kinds': dict(kinds), 'projections': projections,
        '_rows': rows, '_nres': nres,
    }


def main(argv=None) -> int:
    global RA1_MAX, RR3_MIN
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('default_run', type=Path)
    ap.add_argument('rt_run', type=Path)
    ap.add_argument('--repeat', type=Path)
    ap.add_argument('--out-stem', type=Path)
    ap.add_argument('--limits', type=float, nargs=2, default=[RA1_MAX, RR3_MIN], metavar=('ACCEPT_MAX', 'REJECT_ABOVE'),
                    help='work-ratio limits of the iteration (default: it070\'s RA1 and RR3)')
    args = ap.parse_args(argv)
    RA1_MAX, RR3_MIN = args.limits
    summaries = {k: json.loads((run / 'summary.json').read_text()) for k, run in
                 (('default', args.default_run), ('rt', args.rt_run))}
    names = {k: s['iteration'] for k, s in summaries.items()}
    variants = [v for v in summaries['rt']['variants'] if v in summaries['default']['variants']]
    stem = args.out_stem or iterations.RESULTS / f'{names["rt"]}_rt_report'
    per, path_rows = {}, {}
    for v in variants:
        d = work(args.default_run / 'variants' / v / 'trace.jsonl.gz')
        r = work(args.rt_run / 'variants' / v / 'trace.jsonl.gz')
        path_rows[v] = r.pop('_rows')
        d.pop('_rows')
        row = {'default': d, 'rt': r, 'nres_ratio': r['nres_total'] / d['nres_total'],
               'ncalls_ratio': r['ncalls_total'] / d['ncalls_total'],
               'runs_ratio': r['runs_total'] / d['runs_total'], 'fitted_ratio': r['fitted_total'] / d['fitted_total']}
        if args.repeat:
            rep = {}
            for key, name in names.items():
                w = work(args.repeat / v / name / 'trace.jsonl.gz')
                rep[key] = {'ms_p50': w['ms_p50'], 'ms_p95': w['ms_p95'], 'ms_mean': w['ms_mean'],
                            'steps_within_budget': w['steps_within_budget'], 'steps': w['steps'],
                            'same_work_as_run': w['_nres'] == row[key]['_nres']}
            row['repeat'] = rep
        d.pop('_nres'), r.pop('_nres')
        per[v] = row
    mean = lambda f: sum(f(per[v]) for v in variants) / len(variants)      # noqa: E731
    ratio = mean(lambda x: x['nres_ratio'])
    paths = Counter()
    reasons = Counter()
    for v in variants:
        paths.update(per[v]['rt']['paths'])
        reasons.update(per[v]['rt']['full_reasons'])
    record = {
        'default': names['default'], 'rt': names['rt'], 'variants': per,
        'git': {k: s['git']['commit'] for k, s in summaries.items()},
        'load_average': {k: [s['environment'].get('load_average_at_start'), s['environment'].get('load_average_at_end')]
                         for k, s in summaries.items()},
        'mean_nres_ratio': ratio, 'mean_ncalls_ratio': mean(lambda x: x['ncalls_ratio']),
        'mean_ncalls_per_step': {k: mean(lambda x, k=k: x[k]['ncalls_per_step']) for k in ('default', 'rt')},
        'mean_runs_ratio': mean(lambda x: x['runs_ratio']),
        'mean_fitted_ratio': mean(lambda x: x['fitted_ratio']),
        'paths': dict(paths), 'full_reasons': dict(reasons),
        'frozen_refine_fits': sum(per[v]['rt']['paths'].get('frozen', 0) for v in variants),
        'criteria': {'RA1': {'text': f'mean residual-evaluation ratio <= {RA1_MAX}', 'value': ratio, 'met': ratio <= RA1_MAX},
                     'RR3': {'text': f'mean residual-evaluation ratio > {RR3_MIN}', 'value': ratio, 'met': ratio > RR3_MIN}},
        'repeat': str(args.repeat) if args.repeat else None,
    }
    Path(f'{stem}.json').write_text(json.dumps(record, indent=1) + '\n')
    Path(f'{stem}_paths.json').write_text(json.dumps({'iteration': names['rt'], 'variants': path_rows},
                                                      separators=(',', ':')) + '\n')

    out = [f'# Real-time mode: work, paths and wall time, `{names["rt"]}` against `{names["default"]}`', '',
           f'Commits: default `{record["git"]["default"][:12]}`, rt `{record["git"]["rt"][:12]}`. Every-image runs, '
           f'{len(variants)} variants. Work is counted from the traces (deterministic); wall time is from a shared machine.',
           '', '## Criteria', '',
           f'* RA1 (ratio <= {RA1_MAX}): mean ratio **{ratio:.3f}**: {"met" if ratio <= RA1_MAX else "NOT met"}',
           f'* RR3 (ratio > {RR3_MIN}): {"TRIGGERED" if ratio > RR3_MIN else "not triggered"}',
           '', '## Work per step (deterministic)', '',
           '| variant | residual evaluations / step: default | rt | ratio | optimiser runs / step: default | rt | '
           'tracks fitted / step: default | rt | boxes / step | rt evaluations p95 / max step | innovation projections |',
           '|---|---|---|---|---|---|---|---|---|---|---|']
    for v in variants:
        d, r = per[v]['default'], per[v]['rt']
        out.append(f'| {v} | {d["nres_per_step"]:.0f} | {r["nres_per_step"]:.0f} | {per[v]["nres_ratio"]:.3f} | '
                   f'{d["runs_per_step"]:.1f} | {r["runs_per_step"]:.1f} | {d["fitted_per_step"]:.1f} | '
                   f'{r["fitted_per_step"]:.1f} | {r["boxes_per_step"]:.1f} | {r["nres_step_p95"]:.0f} / {r["nres_step_max"]} '
                   f'(default {d["nres_step_p95"]:.0f} / {d["nres_step_max"]}) | {r["projections"]} |')
    out.append(f'| **mean** | {mean(lambda x: x["default"]["nres_per_step"]):.0f} | '
               f'{mean(lambda x: x["rt"]["nres_per_step"]):.0f} | **{ratio:.3f}** | '
               f'{mean(lambda x: x["default"]["runs_per_step"]):.1f} | {mean(lambda x: x["rt"]["runs_per_step"]):.1f} | '
               f'{mean(lambda x: x["default"]["fitted_per_step"]):.1f} | {mean(lambda x: x["rt"]["fitted_per_step"]):.1f} | '
               f'{mean(lambda x: x["rt"]["boxes_per_step"]):.1f} | | |')
    frozen = paths.pop('frozen', 0)
    out += ['', f'Projection calls per step (a batched Jacobian evaluates several parameter vectors per call): '
            f'{record["mean_ncalls_per_step"]["default"]:.0f} -> {record["mean_ncalls_per_step"]["rt"]:.0f}, '
            f'mean ratio {record["mean_ncalls_ratio"]:.3f}.']
    total = sum(paths.values())
    out += ['', '## Paths (every box attributed to a static track)', '',
            '| variant | boxes | skip | refine | full | full, by reason |', '|---|---|---|---|---|---|']
    for v in variants:
        p, why = per[v]['rt']['paths'], per[v]['rt']['full_reasons']
        n = sum(c for k, c in p.items() if k != 'frozen')
        out.append(f'| {v} | {n} | ' + ' | '.join(f'{p.get(k, 0)} ({100 * p.get(k, 0) / n:.0f}%)' for k in
                                                  ('skip', 'refine', 'full'))
                   + ' | ' + ', '.join(f'{k} {c}' for k, c in sorted(why.items(), key=lambda x: -x[1])) + ' |')
    out.append(f'| **all** | {total} | ' + ' | '.join(f'{paths.get(k, 0)} ({100 * paths.get(k, 0) / total:.0f}%)'
                                                     for k in ('skip', 'refine', 'full'))
               + ' | ' + ', '.join(f'{k} {c}' for k, c in sorted(reasons.items(), key=lambda x: -x[1])) + ' |')
    out += ['', f'Refine fits with the sizes kept (`freeze_size`): {frozen} of {paths.get("refine", 0)}.',
            '', f'Per image: `{Path(f"{stem}_paths.json").name}`.', '',
            '## Wall time per step (recorded runs; each run under its own load)', '',
            f'Load averages (start, end): default {record["load_average"]["default"]}, rt {record["load_average"]["rt"]}.',
            '', '| variant | p50 ms: default | rt | p95 ms: default | rt | max ms: default | rt | steps <= 100 ms: default | rt | '
            'ms per residual evaluation: default | rt |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for v in variants:
        d, r = per[v]['default'], per[v]['rt']
        out.append(f'| {v} | {d["ms_p50"]:.0f} | {r["ms_p50"]:.0f} | {d["ms_p95"]:.0f} | {r["ms_p95"]:.0f} | '
                   f'{d["ms_max"]:.0f} | {r["ms_max"]:.0f} | {d["steps_within_budget"]}/{d["steps"]} | '
                   f'{r["steps_within_budget"]}/{r["steps"]} | {d["ms_per_residual"]:.3f} | {r["ms_per_residual"]:.3f} |')
    out.append(f'| **mean** | {mean(lambda x: x["default"]["ms_p50"]):.0f} | {mean(lambda x: x["rt"]["ms_p50"]):.0f} | '
               f'{mean(lambda x: x["default"]["ms_p95"]):.0f} | {mean(lambda x: x["rt"]["ms_p95"]):.0f} | | | | | '
               f'{mean(lambda x: x["default"]["ms_per_residual"]):.3f} | {mean(lambda x: x["rt"]["ms_per_residual"]):.3f} |')
    if args.repeat:
        same = all(per[v]['repeat'][k]['same_work_as_run'] for v in variants for k in ('default', 'rt'))
        out += ['', f'## Paired repeat (`{args.repeat}`): both settings side by side under one load', '',
                f'Work per step identical to the recorded runs on every variant and both settings: **{same}**.', '',
                '| variant | p50 ms: default | rt | ratio | p95 ms: default | rt | steps <= 100 ms: default | rt | '
                'mean ms: default | rt | ratio |', '|---|---|---|---|---|---|---|---|---|---|---|']
        for v in variants:
            d, r = per[v]['repeat']['default'], per[v]['repeat']['rt']
            out.append(f'| {v} | {d["ms_p50"]:.0f} | {r["ms_p50"]:.0f} | {r["ms_p50"] / d["ms_p50"]:.2f} | {d["ms_p95"]:.0f} | '
                       f'{r["ms_p95"]:.0f} | {d["steps_within_budget"]}/{d["steps"]} | {r["steps_within_budget"]}/{r["steps"]} | '
                       f'{d["ms_mean"]:.0f} | {r["ms_mean"]:.0f} | {r["ms_mean"] / d["ms_mean"]:.2f} |')
        record['repeat_mean_step_ms'] = {k: mean(lambda x, k=k: x['repeat'][k]['ms_mean']) for k in ('default', 'rt')}
        record['repeat_mean_step_ratio'] = mean(lambda x: x['repeat']['rt']['ms_mean'] / x['repeat']['default']['ms_mean'])
        Path(f'{stem}.json').write_text(json.dumps(record, indent=1) + '\n')
        out.append(f'| **mean** | {mean(lambda x: x["repeat"]["default"]["ms_p50"]):.0f} | '
                   f'{mean(lambda x: x["repeat"]["rt"]["ms_p50"]):.0f} | '
                   f'{mean(lambda x: x["repeat"]["rt"]["ms_p50"] / x["repeat"]["default"]["ms_p50"]):.2f} | '
                   f'{mean(lambda x: x["repeat"]["default"]["ms_p95"]):.0f} | {mean(lambda x: x["repeat"]["rt"]["ms_p95"]):.0f} | | | '
                   f'{record["repeat_mean_step_ms"]["default"]:.0f} | **{record["repeat_mean_step_ms"]["rt"]:.0f}** | '
                   f'{record["repeat_mean_step_ratio"]:.2f} |')
    Path(f'{stem}.md').write_text('\n'.join(out) + '\n')
    print('\n'.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
