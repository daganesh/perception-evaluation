#!/usr/bin/env python3
"""A stand-in solver for the framework tests: reports nothing, fast. Same CLI as
solver/solve.py (``<input> <submission> [--settings F] [--trace F]``)."""
import argparse
import gzip
import json

ap = argparse.ArgumentParser()
ap.add_argument('input')
ap.add_argument('submission')
ap.add_argument('--settings')
ap.add_argument('--trace')
args = ap.parse_args()
with open(f'{args.input}/evaluation_timestamps.json') as fh:
    times = json.load(fh)['timestamps_ns']
with open(args.submission, 'w') as fh:
    for t in times:
        fh.write(json.dumps({'timestamp_ns': t, 'frame_id': 'base_link', 'objects': []}) + '\n')
if args.trace:
    with gzip.open(args.trace, 'wt') as fh:
        fh.write(json.dumps({'type': 'header', 'format': 1}) + '\n')
        for t in times:
            fh.write(json.dumps({'type': 'step', 't': t, 'ms': 1.0}) + '\n')
        fh.write(json.dumps({'type': 'footer', 'snapshots': len(times), 'lookups_without_pose': 0}) + '\n')
