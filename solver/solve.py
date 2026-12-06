#!/usr/bin/env python3
"""World model from one camera, robot poses and noisy 2D detections.

    python solver/solve.py <input_folder> <submission_file>

The restructured baseline: the same algorithm, with the decisions that experiments
vary behind named seams (docs/architecture.md). It runs with the one set of settings
in solver/settings.json. By default each static detection box is first refined from its
own image with GrabCut (docs/box-refine-default.md).

    --rt              real-time mode: per track and image, skip the refit, refit from the
                      previous estimate only, or fit with every start (docs/rt-mode.md).
                      Off by default.
    --no-box-refine   use the detection boxes as given. With it (and without --rt) the
                      output is the baseline's.

Development options, used by experiments/run_iteration.py:

    --settings FILE   another settings file (same keys; see worldmodel/settings.py)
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
    ap.add_argument('--no-box-refine', action='store_true',
                    help='use the detection boxes as given (docs/box-refine-default.md)')
    ap.add_argument('--settings', help=argparse.SUPPRESS)
    ap.add_argument('--trace', help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    settings = settings_mod.load(args.settings)
    if args.no_box_refine:
        settings = settings_mod.without_box_refine(settings)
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
