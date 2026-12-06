#!/usr/bin/env python3
"""Solver replay with image-refined boxes on every image (definitions: docs/box-refine-replay.md).

    python experiments/box_refine/replay.py run [--out experiments/runs/box_refine_replay] [--jobs 6]
        [--variants NAME ...] [--arms NAME ...]
    python experiments/box_refine/replay.py report [--out ...] [--md experiments/results/box_refine_replay]

``run`` builds the development variants (benchmark/build_variants.py), refines every static box of
every image (refinement reads only the variant's input), writes one session per (variant, arm) whose
detections.jsonl carries the refined boxes, runs the unchanged solver with the arm's settings, and
scores it with the runner's own scoring (official + all frames). ``report`` applies the
pre-declared rule. The output folder is git-ignored (experiments/runs/).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver')]

RP = json.loads((HERE / 'replay_params.json').read_text())
DEFAULT_OUT = REPO / 'experiments' / 'runs' / 'box_refine_replay'
STATIC = ('pallet', 'container', 'case', 'drum')


def read_jsonl(path: Path) -> list:
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write_jsonl(path: Path, rows: list) -> None:
    with open(path, 'w') as fh:
        for r in rows:
            fh.write(json.dumps(r) + '\n')


# ---- refinement (input only) ----------------------------------------------------------

def refine_session(session: str, method: str) -> dict:
    """Refine every static box of every image of a session with ``method`` ('grabcut' or 'sam').
    Returns {'boxes': per image, per detection: refined bbox or None (not static), 'seconds', 'fallbacks'}."""
    import cv2
    import numpy as np
    import refine
    if method == 'sam':
        import torch
        torch.set_num_threads(4)
    inp = Path(session) / 'input'
    dets = read_jsonl(inp / 'detections.jsonl')
    images = {r['timestamp_ns']: inp / r['image'] for r in read_jsonl(inp / 'recording' / 'images.jsonl')}
    sam = refine.Sam() if method == 'sam' else None
    out, seconds, fallbacks = [], [], {}
    for row in dets:
        image = cv2.imread(str(images[row['timestamp_ns']]))
        persons = [d['bbox'] for d in row['detections'] if d['class'] == 'person']
        idx = [k for k, d in enumerate(row['detections']) if d['class'] in STATIC]
        boxes = [None] * len(row['detections'])
        masks = {}
        if sam is not None and idx:
            t0 = time.perf_counter()
            ms = sam.masks(image, [row['detections'][k]['bbox'] for k in idx])
            seconds += [(time.perf_counter() - t0) / len(idx)] * len(idx)
            masks = dict(zip(idx, ms))
        for k in idx:
            box = [int(v) for v in row['detections'][k]['bbox']]
            if sam is None:
                t0 = time.perf_counter()
                mask = refine.grabcut_mask(image, box)
                seconds.append(time.perf_counter() - t0)
            else:
                mask = masks[k]
            est, reasons, _ = refine.refine_box(mask, box, persons)
            boxes[k] = [int(v) for v in est]
            for r in reasons:
                if r:
                    fallbacks[r] = fallbacks.get(r, 0) + 1
        out.append(boxes)
    return {'boxes': out, 'seconds': seconds, 'fallbacks': fallbacks,
            'median_ms': float(np.median(seconds) * 1000) if seconds else None}


def apply_refined(rows: list, refined: dict, plan: dict) -> list:
    """Detection rows with the bbox of every box whose class is in ``plan`` (class -> method)
    replaced by that method's refined box; everything else unchanged."""
    out = []
    for i, row in enumerate(rows):
        dets = []
        for k, d in enumerate(row['detections']):
            m = plan.get(d['class'])
            if m is not None:
                b = refined[m]['boxes'][i][k]
                d = {**d, 'bbox': b}
            dets.append(d)
        out.append({**row, 'detections': dets})
    return out


def arm_session(variant_session: Path, dst: Path, rows: list) -> Path:
    """A session that is the variant with its detections.jsonl replaced (everything else linked)."""
    if dst.exists():
        shutil.rmtree(dst)
    (dst / 'input').mkdir(parents=True)
    src = variant_session.resolve()
    for name in os.listdir(src / 'input'):
        if name != 'detections.jsonl':
            os.symlink(src / 'input' / name, dst / 'input' / name)
    write_jsonl(dst / 'input' / 'detections.jsonl', rows)
    os.symlink(src / 'ground_truth', dst / 'ground_truth')
    return dst


def settings_for(arm: str, out: Path) -> Path:
    s = json.loads((REPO / 'solver' / 'settings.json').read_text())
    s['params']['shrink'] = list(RP['arms'][arm]['shrink'])
    path = out / 'settings' / f'{arm}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(s, indent=1) + '\n')
    return path


# ---- run ------------------------------------------------------------------------------

def run(out: Path, jobs: int, names: list | None, arms: list | None) -> None:
    import build_variants as bv
    import metrics
    import run as bench
    import run_iteration as ri
    definition = bv.load_definition(REPO / 'benchmark' / 'variants.json')
    names = names or [v['name'] for v in definition['variants'] if not v.get('held_out')]
    held = {v['name'] for v in definition['variants'] if v.get('held_out')}
    assert not set(names) & held, 'held-out variants are never run'
    arms = arms or list(RP['arms'])
    sessions = out / 'sessions'
    bv.build(REPO / 'benchmark' / 'variants.json', sessions, names)
    source = bv.Source(REPO / definition['source_session'])

    # refinement
    wanted = []
    for v in names:
        for a in arms:
            spec = RP['arms'][a]
            if v in spec.get('variants', names):
                wanted += [(v, m) for m in set(spec['refine'].values())]
    wanted = sorted(set(wanted))
    refined = {}
    (out / 'refined').mkdir(parents=True, exist_ok=True)
    todo = [(v, m) for v, m in wanted if not (out / 'refined' / f'{v}.{m}.json').exists()]
    print(f'refining {len(todo)} (variant, method) pairs', flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        futures = {(v, m): pool.submit(refine_session, str(sessions / v), m) for v, m in todo}
        for (v, m), f in futures.items():
            (out / 'refined' / f'{v}.{m}.json').write_text(json.dumps(f.result()))
            print(f'refined {v} {m}', flush=True)
    for v, m in wanted:
        refined[(v, m)] = json.loads((out / 'refined' / f'{v}.{m}.json').read_text())

    # sessions and solver runs
    arm_root = out / 'arm_sessions'
    arm_root.mkdir(parents=True, exist_ok=True)
    if not (arm_root / 'submission_schema').exists():
        os.symlink(REPO / 'submission_schema', arm_root / 'submission_schema')
    program = REPO / 'solver' / 'solve.py'
    tasks, sessions_of = [], {}
    for a in arms:
        spec = RP['arms'][a]
        settings = settings_for(a, out)
        for v in names:
            if v not in spec.get('variants', names):
                continue
            if spec['refine']:
                rows = read_jsonl(sessions / v / 'input' / 'detections.jsonl')
                rows = apply_refined(rows, {m: refined[(v, m)] for m in set(spec['refine'].values())}, spec['refine'])
                s = arm_session(sessions / v, arm_root / f'{v}__{a}', rows)
            else:
                s = sessions / v
            sessions_of[(v, a)] = s
            work = out / 'variants' / a / v
            if work.exists():
                shutil.rmtree(work)
            work.mkdir(parents=True)
            every = bench.all_frames_input(s, work / 'all_frames_input')
            tasks.append((v, a, 'official', s / 'input', work / 'submission.jsonl', work / 'solver_official', settings, None))
            tasks.append((v, a, 'all_frames', every, work / 'submission_all_frames.jsonl', work / 'solver_all_frames',
                          settings, work / 'trace.jsonl.gz'))
    seconds = {}

    def execute(t):
        v, a, kind, inp, dst, stem, settings, trace = t
        s = ri.solve(program, inp, dst, stem, settings, trace)
        print(f'{a:14} {v:16} {kind:10} {s:6.1f} s', flush=True)
        return s
    print(f'{len(tasks)} solver runs, {jobs} in parallel', flush=True)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {(t[0], t[1], t[2]): pool.submit(execute, t) for t in tasks}
        for k, f in futures.items():
            seconds[k] = f.result()

    results = {}
    for (v, a), s in sessions_of.items():
        work = out / 'variants' / a / v
        r = ri.score_variant(v, s, work, source, {'official': seconds[(v, a, 'official')],
                                                  'all_frames': seconds[(v, a, 'all_frames')]})
        results.setdefault(a, {})[v] = {'metrics': metrics.flat(r), 'objects': metrics.objects(r)}
    refine_stats = {f'{v}.{m}': {'median_ms': r['median_ms'], 'boxes': len(r['seconds']), 'fallbacks': r['fallbacks']}
                    for (v, m), r in refined.items()}
    (out / 'results.json').write_text(json.dumps({'variants': names, 'arms': arms, 'results': results,
                                                  'refinement': refine_stats}, indent=1))
    print('done ->', out / 'results.json')


# ---- report ---------------------------------------------------------------------------

def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def verdict(res: dict, arm: str, names: list) -> dict:
    R = RP['rule']
    raw, new = res['raw'], res[arm]
    common = [v for v in names if v in raw and v in new]
    d = {v: new[v]['metrics']['off_pos_mean'] - raw[v]['metrics']['off_pos_mean'] for v in common}
    gain = -mean(d.values())
    better = sum(x < 0 for x in d.values())
    ident = d.get('identity')
    dyaw = mean([new[v]['metrics']['af_yaw45_share'] for v in common]) - mean([raw[v]['metrics']['af_yaw45_share'] for v in common])
    drec = mean([new[v]['metrics']['off_recall'] for v in common]) - mean([raw[v]['metrics']['off_recall'] for v in common])
    full = len(common) == len(names)
    checks = {
        'mean_gain_m': gain, 'gain_ok': gain >= R['position_gain_m'],
        'variants_better': better, 'variants': len(common), 'count_ok': better >= R['position_min_variants'],
        'identity_delta_m': ident, 'identity_ok': ident is not None and ident <= R['identity_max_worse_m'],
        'yaw45_delta': dyaw, 'yaw_ok': dyaw <= R['yaw45_share_max_worse'],
        'recall_delta': drec, 'recall_ok': drec >= -R['recall_max_worse'],
    }
    checks['improves'] = full and all(checks[k] for k in ('gain_ok', 'count_ok', 'identity_ok', 'yaw_ok', 'recall_ok'))
    checks['complete'] = full
    return checks


def report(out: Path, md_path: str) -> None:
    data = json.loads((out / 'results.json').read_text())
    res, names = data['results'], data['variants']
    arms = [a for a in RP['arms'] if a in res]
    md = ['# Box refinement replay: results', '',
          'Generated by `experiments/box_refine/replay.py report`; definitions in `docs/box-refine-replay.md` '
          'section 1.', '']

    def f(x, p=3):
        return '-' if x is None else f'{x:.{p}f}'
    md += ['## Official position error mean (m) per variant', '',
           '| variant | ' + ' | '.join(arms) + ' |', '|---|' + '---|' * len(arms)]
    for v in names:
        md.append(f'| {v} | ' + ' | '.join(f(res[a][v]['metrics']['off_pos_mean']) if v in res[a] else '-'
                                           for a in arms) + ' |')
    md.append('| **mean** | ' + ' | '.join(
        f(mean([res[a][v]['metrics']['off_pos_mean'] for v in names if v in res[a]])) +
        ('' if all(v in res[a] for v in names) else ' (identity only)') for a in arms) + ' |')
    md += ['', '## The pre-declared rule (against `raw`, same machine)', '',
           '| arm | mean gain cm (>= 1.0) | variants better (>= 8 of 11) | identity change cm (<= +0.5) | '
           'wrong-yaw share change (<= +0.02) | recall change (>= -0.01) | improves the metrics |',
           '|---|---|---|---|---|---|---|']
    verdicts = {}
    for a in arms:
        if a == 'raw':
            continue
        c = verdict(res, a, names)
        verdicts[a] = c
        yes = 'yes' if c['improves'] else ('no' if c['complete'] else 'n/a (not run on all variants)')
        md.append(f"| {a} | {100 * c['mean_gain_m']:+.1f} | {c['variants_better']} of {c['variants']} | "
                  f"{'-' if c['identity_delta_m'] is None else f'{100 * c['identity_delta_m']:+.1f}'} | "
                  f"{c['yaw45_delta']:+.3f} | {c['recall_delta']:+.3f} | **{yes}** |")
    md += ['', '## All reported metrics, mean over the variants each arm ran on', '',
           '| metric | ' + ' | '.join(arms) + ' |', '|---|' + '---|' * len(arms)]
    for k in RP['reported']:
        md.append(f'| {k} | ' + ' | '.join(f(mean([res[a][v]['metrics'][k] for v in names if v in res[a]]))
                                          for a in arms) + ' |')
    md += ['', '## `identity` only', '', '| metric | ' + ' | '.join(arms) + ' |', '|---|' + '---|' * len(arms)]
    for k in RP['reported']:
        md.append(f'| {k} | ' + ' | '.join(f(res[a]['identity']['metrics'][k]) if 'identity' in res[a] else '-'
                                          for a in arms) + ' |')
    md += ['', '## Refinement', '', '| variant.method | boxes | median ms | fallbacks (edges) |', '|---|---|---|---|']
    for k, s in sorted(data['refinement'].items()):
        md.append(f"| {k} | {s['boxes']} | {f(s['median_ms'], 0)} | "
                  + ', '.join(f'{r} {n}' for r, n in sorted(s['fallbacks'].items())) + ' |')
    md.append('')
    Path(md_path + '.md').write_text('\n'.join(md))
    Path(md_path + '.json').write_text(json.dumps({'verdicts': verdicts, 'results': {
        a: {v: r['metrics'] for v, r in res[a].items()} for a in arms}, 'refinement': data['refinement']}, indent=1))
    print('\n'.join(md))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=('run', 'report'))
    ap.add_argument('--out', default=str(DEFAULT_OUT))
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--variants', nargs='+')
    ap.add_argument('--arms', nargs='+')
    ap.add_argument('--md', default=str(REPO / 'experiments' / 'results' / 'box_refine_replay'))
    a = ap.parse_args()
    if a.command == 'run':
        run(Path(a.out), a.jobs, a.variants, a.arms)
    else:
        report(Path(a.out), a.md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
