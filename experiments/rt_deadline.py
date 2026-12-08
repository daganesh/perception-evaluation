#!/usr/bin/env python3
"""Deadline-aware replay: what the world model reports if each step takes the time its work costs.

    python experiments/rt_deadline.py RT_RUN --ms-per-residual C --fixed-ms F [--scale 1 0.5 0.25]
           [--jobs 4] [--out-stem STEM]

RT_RUN is the finished run folder of the real-time iteration (its inputs and
settings are reused; the default is the same settings with the mode off). For every
variant and for both settings, the images are replayed against a clock:

* an image arriving while a step is still running is dropped (never processed);
* a step that starts at image time t ends at t + F + C x (residual evaluations of that
  step), times ``scale``; the clock is this cost model, not the wall clock, so the
  replay is deterministic and independent of machine load;
* a snapshot at an instant shows the state after the last step that had ENDED by then
  (people advanced to the instant, everything put in the robot frame of the instant).

A snapshot is written at every image and scored with both metric sets, like a run of
experiments/run_iteration.py. ``scale`` below 1 asks what a proportionally faster
machine or residual would give. Writes STEM.md and STEM.json (default
experiments/results/<iteration>_rt_deadline). Definition: docs/rt-mode.md, section 6.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import json
from pathlib import Path
import sys
import tempfile

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver')]
import all_frames  # noqa: E402
import build_variants as bv  # noqa: E402
import iterations  # noqa: E402
import metrics  # noqa: E402
import run as bench  # noqa: E402
from worldmodel.geometry import Camera  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402

REPORTED = ['af_pos_mean', 'af_yaw45_share', 'af_static_missed', 'af_static_fp', 'af_static_dup',
            'af_person_images_missing', 'af_id_switches', 'off_recall', 'off_pos_mean', 'off_yaw_mean', 'off_fp']


class Work:
    """Stands where the trace stands and counts the residual evaluations of a step."""

    def __init__(self):
        self.nres = 0

    def fit(self, track, n_obs, fits, chosen, nres=None, info=None, ncalls=None):
        self.nres += nres

    def step(self, *args):
        pass

    def annotate(self, **data):
        pass


def frozen(model):
    """A copy of what a snapshot reads: the track list, each static track's fields (the
    estimate is replaced, never changed in place) and each person filter in full."""
    out = copy.copy(model)
    out.tracks = [copy.deepcopy(k) if k.cls == 'person' else copy.copy(k) for k in model.tracks]
    return out


def replay(inp: Path, settings: dict, ms_per_residual: float, fixed_ms: float, scale: float):
    """(snapshots at the evaluation instants of ``inp``, statistics)."""
    cam = Camera(json.loads((inp / 'calibration.json').read_text()))
    poses = Poses(inp / 'robot_poses.jsonl')
    dets = bv.read_jsonl(inp / 'detections.jsonl')
    instants = json.loads((inp / 'evaluation_timestamps.json').read_text())['timestamps_ns']
    work = Work()
    live = WorldModel(cam, settings, work)       # includes the step in flight
    shown = None                                  # the state before the step in flight; None: ``live`` is current
    busy_until = None
    out, ages, processed, step_ms = [], [], [], []
    last_done = None                              # image time of the newest completed step
    in_flight = None

    def snapshot(t):
        nonlocal shown, busy_until, last_done
        if busy_until is not None and busy_until <= t:
            shown, busy_until, last_done = None, None, in_flight
        model = live if shown is None else shown
        for k in model.tracks:
            if k.cls == 'person':
                k.advance(t)
        out.append(model.snapshot(t, poses.at(t)))
        ages.append(None if last_done is None else (t - last_done) * 1e-6)

    ei = 0
    for d in dets:
        t = d['timestamp_ns']
        while ei < len(instants) and instants[ei] < t:
            snapshot(instants[ei])
            ei += 1
        if busy_until is not None and busy_until <= t:
            shown, busy_until, last_done = None, None, in_flight
        if busy_until is None:
            shown = frozen(live)
            work.nres = 0
            live.step(t, poses.at(t), d['detections'])
            ms = scale * (fixed_ms + ms_per_residual * work.nres)
            busy_until, in_flight = t + int(round(ms * 1e6)), t
            processed.append(t)
            step_ms.append(ms)
    while ei < len(instants):
        snapshot(instants[ei])
        ei += 1
    known = [a for a in ages if a is not None]
    stats = {'images': len(dets), 'processed': len(processed), 'step_ms_mean': sum(step_ms) / len(step_ms),
             'step_ms_max': max(step_ms), 'state_age_ms_mean': sum(known) / len(known) if known else None,
             'snapshots_before_first_state': len(ages) - len(known)}
    return out, stats


def one(task):
    run, variant, key, settings, c, f, scale = task
    session = run / 'sessions' / variant
    snapshots, stats = replay(run / 'variants' / variant / 'all_frames_input', settings, c, f, scale)
    source = bv.Source(REPO / bv.load_definition(bv.DEFAULT_DEFINITION)['source_session'])
    af = all_frames.evaluate_session(session, snapshots, source)
    official = set(json.loads((session / 'input' / 'evaluation_timestamps.json').read_text())['timestamps_ns'])
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / 'submission.jsonl'
        bv.write_jsonl(sub, [s for s in snapshots if s['timestamp_ns'] in official])
        summary, _ = bench.official(sub, session)
    summary = json.loads(json.dumps(summary))
    flat = metrics.flat({'official': summary, 'all_frames': af})
    row = {**stats, **{k: flat[k] for k in REPORTED + ['af_static_due']}}
    print(variant, key, scale, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    return (variant, key, scale), row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--ms-per-residual', type=float, required=True)
    ap.add_argument('--fixed-ms', type=float, required=True)
    ap.add_argument('--scale', type=float, nargs='+', default=[1.0])
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--variants', nargs='+')
    ap.add_argument('--out-stem', type=Path)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    summary = json.loads((run / 'summary.json').read_text())
    name = summary['iteration']
    on = json.loads((run / 'resolved_settings.json').read_text())
    off = {**on, 'rt': {**on['rt'], 'enabled': False}}
    variants = args.variants or list(summary['variants'])
    tasks = [(run, v, key, s, args.ms_per_residual, args.fixed_ms, scale)
             for scale in args.scale for v in variants for key, s in (('default', off), ('rt', on))]
    with ProcessPoolExecutor(args.jobs) as pool:
        rows = dict(pool.map(one, tasks))
    reference = {}
    for key, it in (('default', summary['parent']), ('rt', name)):
        local = iterations.RUNS / it / 'summary.json'      # this machine's run, if it is here
        recorded = json.loads(local.read_text()) if local.exists() else iterations.result(it)
        if recorded:
            reference[key] = {v: {k: recorded['variants'][v]['metrics'].get(k) for k in REPORTED + ['af_static_due']}
                              for v in variants if v in recorded['variants']}

    def mean(key, scale, metric, table=None):
        values = [(table[key][v] if table else rows[v, key, scale])[metric] for v in variants]
        values = [x for x in values if x is not None]
        return sum(values) / len(values) if values else None

    record = {'iteration': name, 'ms_per_residual': args.ms_per_residual, 'fixed_ms': args.fixed_ms,
              'scales': args.scale, 'variants': variants,
              'replay': {f'{v}/{key}/{scale}': row for (v, key, scale), row in rows.items()},
              'without_deadline': reference}
    stem = args.out_stem or iterations.RESULTS / f'{name}_rt_deadline'
    Path(f'{stem}.json').write_text(json.dumps(bench.rounded(record), indent=1) + '\n')

    fmt = lambda x, nd=3: '-' if x is None else (f'{x:.{nd}f}' if isinstance(x, float) else str(x))    # noqa: E731
    out = [f'# Deadline-aware replay of `{name}` and of the default', '',
           f'Step time model: {args.fixed_ms} ms + {args.ms_per_residual} ms x residual evaluations, times the scale. '
           f'Images arriving during a step are dropped; a snapshot shows the last completed state. '
           f'Means over {len(variants)} variants; every-image snapshots.', '',
           '| scale | settings | images processed of 151 | step ms mean | state age ms | ' + ' | '.join(REPORTED) + ' |',
           '|---|---|---|---|---|' + '---|' * len(REPORTED)]
    for key in ('default', 'rt'):
        if key in reference and len(reference[key]) == len(variants):
            out.append(f'| no deadline | {key} | 151 | - | 0 | '
                       + ' | '.join(fmt(mean(key, None, m, reference)) for m in REPORTED) + ' |')
    for scale in args.scale:
        for key in ('default', 'rt'):
            out.append(f'| {scale} | {key} | {fmt(mean(key, scale, "processed"), 1)} | '
                       f'{fmt(mean(key, scale, "step_ms_mean"), 0)} | {fmt(mean(key, scale, "state_age_ms_mean"), 0)} | '
                       + ' | '.join(fmt(mean(key, scale, m)) for m in REPORTED) + ' |')
    out += ['', '## Per variant', '',
            '| scale | variant | settings | processed | af_pos_mean | af_yaw45_share | af_static_missed / due | af_static_fp | '
            'off_recall | off_pos_mean |', '|---|---|---|---|---|---|---|---|---|---|']
    for scale in args.scale:
        for v in variants:
            for key in ('default', 'rt'):
                r = rows[v, key, scale]
                out.append(f'| {scale} | {v} | {key} | {r["processed"]} | {fmt(r["af_pos_mean"])} | {fmt(r["af_yaw45_share"])} | '
                           f'{r["af_static_missed"]} / {r["af_static_due"]} | {r["af_static_fp"]} | {fmt(r["off_recall"])} | '
                           f'{fmt(r["off_pos_mean"])} |')
    Path(f'{stem}.md').write_text('\n'.join(out) + '\n')
    print('\n'.join(out[:12]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
