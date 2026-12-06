"""Fit several static tracks of one image in worker processes (real-time mode).

A fit reads only its own track: the boxes, the estimate, the track's real-time state.
``FitPool.fit(tracks)`` sends each track's data to a worker, which rebuilds the track
against a world model of its own (same camera and settings, no tracks) and runs the
unchanged ``StaticTrack.fit``; the results are applied in the order given, so the
outcome does not depend on scheduling and equals the sequential one.

Only valid when no configured seam reads other tracks or keeps state between fits:
``usable(model)`` checks that the observation model, start generation and yaw
selection are the baseline's. docs/rt-mode.md, section 11.
"""
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import os
import weakref

import numpy as np

from .static import Observation, StaticTrack, _Partial

STATELESS = ('observation_model', 'start_generation', 'yaw_selection')
_worker = None      # the world model of a worker process


def cpus():
    """CPUs this process may run on."""
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:      # not on this platform
        return os.cpu_count() or 1


def usable(settings, workers):
    """Whether fits may run in parallel: more than one CPU and only stateless seams."""
    return (min(workers, cpus()) >= 2
            and all(settings['algorithms'][seam]['name'] == 'baseline' for seam in STATELESS))


class _Collector:
    """Stands where the trace stands in a worker: keeps what the fit reports."""

    def __init__(self):
        self.record = None

    def fit(self, track, n_obs, fits, chosen, nres=None, info=None, ncalls=None):
        light = [(kind, np.asarray(p0, float), None if sol is None else (sol.x, float(sol.cost), int(sol.nfev)))
                 for kind, p0, sol in fits]
        self.record = (n_obs, light, chosen, nres, info, ncalls)


def _init(cam, settings):
    global _worker
    from .world import WorldModel
    quiet = {**settings, 'rt': {**settings['rt'], 'fit_workers': 0}}
    _worker = WorldModel(cam, quiet, _Collector())


def _payload(k):
    return {'id': k.id, 'cls': k.cls, 'hits': k.hits, 'born': k.born, 'last_seen': k.last_seen,
            'confirmed': k.confirmed, 'p': k.p, 'rt': getattr(k, 'rt', None),
            'poses': np.array([o[0] for o in k.obs]), 'boxes': np.array([o[1] for o in k.obs]),
            'flags': np.array([o[2] for o in k.obs]), 'times': [o[3] for o in k.obs],
            'confidences': [o[4] for o in k.obs]}


def _fit(d):
    model = _worker
    k = object.__new__(StaticTrack)
    k.id, k.cls, k.model = d['id'], d['cls'], model
    k.cam, k.cfg, k.prior = model.cam, model.cfg, model.priors[d['cls']]
    k.hits, k.born, k.last_seen, k.confirmed, k.p = d['hits'], d['born'], d['last_seen'], d['confirmed'], d['p']
    k.obs = [Observation(d['poses'][i], d['boxes'][i], d['flags'][i], d['times'][i], d['confidences'][i])
             for i in range(len(d['times']))]
    if d['rt'] is not None:
        k.rt = d['rt']
    model.trace.record = None
    k.fit()
    return {'p': k.p, 'rt': getattr(k, 'rt', None), 'decision': getattr(k, 'rt_decision', None),
            'frozen': getattr(k, 'rt_frozen', False), 'record': model.trace.record}


class FitPool:
    def __init__(self, cam, settings, workers):
        method = 'fork' if 'fork' in multiprocessing.get_all_start_methods() else 'spawn'
        self.pool = ProcessPoolExecutor(min(workers, cpus()), mp_context=multiprocessing.get_context(method),
                                        initializer=_init, initargs=(cam, settings))
        self._finalizer = weakref.finalize(self, self.pool.shutdown, wait=False, cancel_futures=True)

    def fit(self, tracks, trace=None):
        """Fit ``tracks`` (each with its newest box already added), as ``k.fit()`` in turn would."""
        for k, out in zip(tracks, list(self.pool.map(_fit, [_payload(k) for k in tracks]))):
            k.p = out['p']
            if out['rt'] is not None:
                k.rt = out['rt']
            k.rt_decision, k.rt_frozen = out['decision'], out['frozen']
            if trace is not None and out['record'] is not None:
                n_obs, light, chosen, nres, info, ncalls = out['record']
                fits = [(kind, p0, None if sol is None else _Partial(*sol)) for kind, p0, sol in light]
                trace.fit(k, n_obs, fits, chosen, nres, info, ncalls)

    def close(self):
        self._finalizer()
