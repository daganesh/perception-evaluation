#!/usr/bin/env python3
"""World model from one camera, robot poses and noisy 2D detections.

    python solver/solve.py <input_folder> <submission_file>

The restructured baseline, with the decisions that experiments vary behind named seams
(docs/architecture.md). It runs with solver/settings.json plus the flags that
solver/flags.json marks as on by default.

    --rt              real-time mode: per track and image, skip the refit, refit from the
                      previous estimate only, or fit with every start (docs/rt-mode.md).
                      Off by default.
    --flag NAME       turn an accepted variant on (repeatable); --no-flag NAME turns one off.
                      person_three_boxes   on by default, in both modes
                      box_refine           on by default, but off by default with --rt (about
                                           4 times slower there): static boxes refined from the
                                           image with GrabCut (docs/box-refine-default.md)
                      predicted_occlusion  off by default
                      With --no-flag person_three_boxes --no-flag box_refine (and no other
                      flag, no --rt) the output is byte-identical to baseline/solve.py.

Development options, used by experiments/run_iteration.py:

    --settings FILE   another settings file (same keys; see worldmodel/settings.py), taken
                      as written: default flags are not applied to it, --flag still is
    --trace FILE      write the per-step intermediate state (gzip JSON lines)

Causal: a snapshot uses detections and poses at or before its instant only. Reads
nothing but the input folder; its behaviour does not depend on the folder's name.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.trace import Trace  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description='World model: python solve.py <input_folder> <submission_file>')
    ap.add_argument('input_folder')
    ap.add_argument('submission_file')
    ap.add_argument('--rt', action='store_true', help='real-time mode (docs/rt-mode.md); off by default')
    ap.add_argument('--flag', action='append', default=[], metavar='NAME',
                    help='turn a variant of solver/flags.json on (repeatable)')
    ap.add_argument('--no-flag', action='append', default=[], metavar='NAME', dest='no_flag',
                    help='turn a variant off (repeatable)')
    ap.add_argument('--settings', help=argparse.SUPPRESS)
    ap.add_argument('--trace', help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    settings = settings_mod.load(args.settings)
    try:
        settings = settings_mod.with_flags(settings, args.flag, args.no_flag, defaults=args.settings is None, rt=args.rt)
    except ValueError as e:
        ap.error(str(e))
    if args.rt:
        settings = settings_mod.with_rt(settings)
    trace = None
    if args.trace:
        trace = Trace(args.trace, {'settings_sha256': settings_mod.digest(settings),
                                   'rt': bool(settings.get('rt', {}).get('enabled'))})
    try:
        out, wm = run(args.input_folder, settings, trace)
        if trace is not None:
            trace.footer(snapshots=len(out), lookups_without_pose=wm.poses.lookups_without_pose)
    finally:
        if trace is not None:
            trace.close()
    with open(args.submission_file, 'w') as f:
        for o in out:
            f.write(json.dumps(o) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
