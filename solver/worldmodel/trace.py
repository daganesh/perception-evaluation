"""Intermediate state of the world model, one JSON line per step (gzip).

Observes only: nothing here feeds back into the estimate. Line types:

* ``header``: settings hash and format version;
* ``step``: one image: the detections, association scores and pairs (static and
  person), births, suppressed second boxes, merges, dropped tracks, every fit
  (each start, its minimum and cost, the start chosen, the number of residual
  evaluations ``nres``, of projection calls ``ncalls`` and, in real-time mode, the path taken), the state of every
  track after the step, and the step's wall time in ms; with an observation model
  that learns while running, also what it holds after the step;
* ``snapshot``: an output instant: the ids reported and the wall time in ms;
* ``footer``: run totals (steps, snapshots, pose lookups without an exact pose).

Floats are rounded (4 decimals) to keep the file small.
"""
import gzip
import json
import math

import numpy as np

FORMAT = 1


def _r(v, nd=4):
    if v is None:
        return None
    if isinstance(v, (list, tuple, np.ndarray)):
        return [_r(x, nd) for x in v]
    f = float(v)
    if math.isnan(f) or math.isinf(f):
        return None
    return round(f, nd)


class Trace:
    def __init__(self, path, header):
        self.fh = gzip.open(path, 'wt', encoding='utf-8', compresslevel=6)
        self._fits = []
        self._write({'type': 'header', 'format': FORMAT, **header})

    def _write(self, row):
        self.fh.write(json.dumps(row, separators=(',', ':')) + '\n')

    def fit(self, track, n_obs, fits, chosen, nres=None, info=None, ncalls=None):
        self._fits.append({
            'id': track.id, 'hits': track.hits, 'n_obs': n_obs, 'chosen': chosen, 'nres': nres, 'ncalls': ncalls,
            **({'rt': info} if info is not None else {}),
            'starts': [{'kind': kind, 'p0': _r(p0), 'ok': sol is not None,
                        'x': _r(sol.x) if sol is not None else None,
                        'cost': _r(sol.cost) if sol is not None else None,
                        'nfev': int(sol.nfev) if sol is not None else None}
                       for kind, p0, sol in fits]})

    def step(self, model, t, pose, dets, matched, static_log, person_log, births, doubles, merges, dropped):
        self._pending = {
            'type': 'step', 't': int(t), 'pose': _r(pose, 5),
            'dets': [[d['class'], [int(v) for v in d['bbox']], d['confidence']] for d in dets],
            'static_assoc': [{**{k: v for k, v in e.items() if k != 'score'}, 'score': _r(e['score'], 3)}
                             for e in static_log],
            'person_assoc': [{**{k: v for k, v in e.items() if k != 'cost'},
                              'cost': [[None if c >= 1e5 else round(float(c), 3) for c in row] for row in e['cost']]}
                             for e in person_log],
            'matched': {k: int(v) for k, v in matched.items()},
            'births': births, 'doubles': doubles, 'merges': merges, 'dropped': dropped,
            'fits': self._fits,
            'tracks': [_track_state(k) for k in model.tracks],
        }
        self._fits = []

    def annotate(self, **data):
        """Extra fields on the pending step line (only strategies that have something to say)."""
        self._pending.update(data)

    def end_step(self, ms):
        """Called by the runner after ``step`` with the step's wall time."""
        row = getattr(self, '_pending', None)
        if row is not None:
            row['ms'] = round(ms, 2)
            self._write(row)
            self._pending = None

    def snapshot(self, t, snap, ms):
        self._write({'type': 'snapshot', 't': int(t), 'ms': round(ms, 2),
                     'reported': [o['object_id'] for o in snap['objects']]})

    def footer(self, **data):
        self._write({'type': 'footer', **data})

    def close(self):
        self.fh.close()


def _track_state(k):
    if k.cls == 'person':
        return {'id': k.id, 'cls': k.cls, 'x': _r(k.x), 'P_diag': _r(np.diag(k.P)), 'hits': k.hits,
                'confirmed': k.confirmed, 'born': int(k.born), 'last_seen': int(k.last_seen),
                'return_pending': k.backup is not None}
    return {'id': k.id, 'cls': k.cls, 'p': _r(k.p), 'hits': k.hits, 'confirmed': k.confirmed,
            'born': int(k.born), 'last_seen': int(k.last_seen)}


def read(path):
    """The rows of a trace file."""
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        return [json.loads(line) for line in fh]
