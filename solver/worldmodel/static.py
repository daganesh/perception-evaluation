"""Static objects: one prism (box or cylinder) per object in the world frame, fitted to
every box attributed to it so far (robust least squares on the four box edges, class
size priors, occluded and image-cut edges one-sided).

Seams used here: ``observation_model`` (edge flags and sigmas), ``start_generation``
(starting points of the fit) and ``yaw_selection`` (which minimum the track takes).
"""
import math

import numpy as np
from scipy.optimize import least_squares

from .geometry import ring_of
from .seams import register


class Observation(tuple):
    """(pose, box, flags, t, confidence); indexable like the baseline's 4-tuple.
    ``occlusion``: what the observation model stored with the box (None: nothing)."""

    def __new__(cls, pose, box, flags, t, confidence, occlusion=None):
        self = tuple.__new__(cls, (pose, box, flags, t, confidence))
        self.occlusion = occlusion
        return self


class StaticTrack:
    def __init__(self, tid, cls, model, pose, box, t):
        self.id, self.cls, self.model = tid, cls, model
        self.cam, self.cfg, self.prior = model.cam, model.cfg, model.priors[cls]
        self.obs = []          # Observation
        self.hits = 0
        self.born = t
        self.last_seen = t
        self.confirmed = False
        self.p = self._init(pose, box)

    def _init(self, pose, box):
        pr = self.prior
        l, w, h = pr['l'][0], pr['w'][0], pr['h'][0]
        u = 0.5 * (box[0] + box[2])
        g = None
        if box[3] < self.cam.H - 2:
            g = self.cam.ray_floor(pose, u, box[3])
            if g is not None:  # bottom edge is the near face: step half a footprint back
                cam_xy = np.array(self.cam.cam_xy(pose))
                d = g[:2] - cam_xy
                g = g + np.r_[d / (np.linalg.norm(d) + 1e-9) * 0.5 * w, 0]
        if g is None:
            g = self.cam.ray_floor(pose, u, 0.5 * (box[1] + box[3]), z=0.5 * h)
        if g is None:
            c, s = math.cos(pose[2]), math.sin(pose[2])
            g = np.array([pose[0] + 10 * c, pose[1] + 10 * s, 0])
        if self.cls == 'drum':
            return np.array([g[0], g[1], l, h])
        return np.array([g[0], g[1], 0.0, l, w, h])

    def predict(self, pose):
        ring, h = ring_of(self.cls, self.p)
        Rcw, tcw = self.cam.cam_from_world(pose)
        return self.cam.project_prism(Rcw, tcw, ring, h, self.model.seams['observation_model'].shrink())[0]

    def add(self, pose, box, flags, t, confidence, occlusion=None):
        self.obs.append(Observation(np.array(pose), np.array(box, float), np.array(flags, bool), t, confidence,
                                    occlusion))
        self.hits += 1
        self.last_seen = t

    def fit(self):
        cfg = self.cfg
        obs = self.obs
        if len(obs) > cfg['max_obs']:   # keep the newest, thin the rest evenly
            keep = cfg['max_obs'] // 3
            old = np.linspace(0, len(obs) - keep - 1, cfg['max_obs'] - keep).astype(int)
            obs = [obs[i] for i in old] + obs[-keep:]
        poses = np.array([o[0] for o in obs])
        boxes = np.array([o[1] for o in obs])
        flags = np.array([o[2] for o in obs])
        Rcw, tcw = self.cam.cam_from_world(poses)
        obs_model = self.model.seams['observation_model']
        sig = obs_model.sigmas(boxes, flags, np.array([o[4] for o in obs], float), self.cam)
        shrink = obs_model.shrink()
        replacement = obs_model.replacement(obs, Rcw, tcw, shrink, self.cam)
        if replacement is not None:     # edges the observation model predicts itself, two-sided
            two_sided, predict = replacement
            flags = flags & ~two_sided
        sign = np.array([1.0, 1.0, -1.0, -1.0])   # inward direction of each edge
        pr = self.prior
        drum = self.cls == 'drum'
        fs = cfg['f_scale']
        evaluations = [0]      # parameter vectors evaluated: the deterministic work measure
        calls = [0]            # projection calls (several vectors per call with a batched Jacobian)

        def res(p):
            evaluations[0] += 1
            calls[0] += 1
            ring, h = ring_of(self.cls, p)
            pred = self.cam.project_prism(Rcw, tcw, ring, h, shrink)
            if replacement is not None:
                pred = predict(ring, h, pred)
            r = (pred - boxes) / sig
            r = np.where(np.isnan(r), 5.0, r)
            # one-sided where the edge may be hidden: the model may reach further out
            r = np.where(flags, np.maximum(0.0, r * sign), r)
            r = fs * np.sign(r) * np.sqrt(2 * (np.sqrt(1 + (r / fs) ** 2) - 1))  # soft-l1
            if drum:
                prior = [(p[2] - pr['l'][0]) / pr['l'][1], (p[3] - pr['h'][0]) / pr['h'][1]]
            else:
                prior = [(p[3] - pr['l'][0]) / pr['l'][1], (p[4] - pr['w'][0]) / pr['w'][1],
                         (p[5] - pr['h'][0]) / pr['h'][1], math.sin(2 * p[2]) / cfg['yaw_sigma']]
            return np.concatenate([r.ravel(), prior])

        def res_many(ps):
            """``res`` for several parameter vectors (K,m) in one projection: (K, residuals)."""
            evaluations[0] += len(ps)
            calls[0] += 1
            shapes = [ring_of(self.cls, p) for p in ps]
            pred = self.cam.project_prisms(Rcw, tcw, np.array([ring for ring, _ in shapes]),
                                           np.array([h for _, h in shapes]), shrink)
            r = (pred - boxes) / sig
            r = np.where(np.isnan(r), 5.0, r)
            r = np.where(flags, np.maximum(0.0, r * sign), r)
            r = fs * np.sign(r) * np.sqrt(2 * (np.sqrt(1 + (r / fs) ** 2) - 1))
            if drum:
                prior = np.stack([(ps[:, 2] - pr['l'][0]) / pr['l'][1], (ps[:, 3] - pr['h'][0]) / pr['h'][1]], 1)
            else:
                prior = np.stack([(ps[:, 3] - pr['l'][0]) / pr['l'][1], (ps[:, 4] - pr['w'][0]) / pr['w'][1],
                                  (ps[:, 5] - pr['h'][0]) / pr['h'][1], np.sin(2 * ps[:, 2]) / cfg['yaw_sigma']], 1)
            return np.concatenate([r.reshape(len(ps), -1), prior], 1)

        rt = getattr(self.model, 'rt', None)
        # real-time mode: all columns of a finite-difference Jacobian from one projection
        many = res_many if (rt is not None and rt['batched_jacobian'] and replacement is None) else None
        lean = many is not None and rt['lean']
        res.many = many if lean else None      # a start strategy may batch its own evaluations

        lo = [-np.inf, -np.inf, 0.2, 0.1] if drum else [-np.inf, -np.inf, -np.inf, 0.2, 0.2, 0.1]
        hi = [np.inf, np.inf, 1.5, 2.5] if drum else [np.inf, np.inf, np.inf, 2.5, 2.5, 2.5]
        start_gen = self.model.seams['start_generation']
        starts = start_gen.starts(self, obs, res, lo, hi)     # may be empty (real-time mode: no refit)
        fits = []
        for kind, p0, *options in starts:
            try:
                if options or many is not None:
                    # a start may carry options: the parameters to fit, tolerances, steps
                    sol = _solve(res, p0, lo, hi, many, lean=lean, **(options[0] if options else {}))
                else:
                    sol = least_squares(res, p0, bounds=(lo, hi), x_scale='jac', max_nfev=40)
            except Exception:
                sol = None
            fits.append((kind, p0, sol))
        chosen = self.model.seams['yaw_selection'].select(self, fits)
        if chosen is not None:
            self.p = fits[chosen][2].x
        fitted = getattr(start_gen, 'fitted', None)
        info = fitted(self, fits, chosen) if fitted is not None else None
        trace = self.model.trace
        if trace is not None:
            trace.fit(self, len(obs), fits, chosen, evaluations[0], info, calls[0])

    def is_cut(self, box):
        m = max(3.0, 0.1 * max(box[2] - box[0], box[3] - box[1]))
        return box[0] < m or box[1] < m or box[2] > self.cam.W - 1 - m or box[3] > self.cam.H - 1 - m

    def candidates(self, pose, box):
        """A fan of places along the box's pixel column(s): for a new or border-cut box."""
        pr = self.prior
        l, w, h = pr['l'][0], pr['w'][0], pr['h'][0]
        cam_xy = np.array(self.cam.cam_xy(pose))
        us = [0.5 * (box[0] + box[2])]
        ww = box[2] - box[0] + 1
        if box[0] < 3:
            us += [box[0] - 0.5 * ww, box[2] - 0.5 * l / 1.5 * self.cam.fx]
        if box[2] > self.cam.W - 4:
            us += [box[2] + 0.5 * ww, box[0] + 0.5 * l / 1.5 * self.cam.fx]
        out = []
        for u in us:
            # horizontal direction of the pixel column, in the world
            g = self.cam.ray_floor(pose, u, self.cam.H - 1)
            if g is None:
                continue
            d = g[:2] - cam_xy
            d /= np.linalg.norm(d) + 1e-9
            for r in (0.7, 1.0, 1.4, 1.9, 2.5, 3.3, 4.5, 6.0, 8.0, 11.0, 15.0, 20.0):
                c = cam_xy + r * d
                out.append(np.array([c[0], c[1], l, h]) if self.cls == 'drum'
                           else np.array([c[0], c[1], pose[2], l, w, h]))
                if self.cls != 'drum':
                    out.append(np.array([c[0], c[1], 0.0, l, w, h]))
        return out

    def state(self):
        if self.cls == 'drum':
            return self.p[0], self.p[1], None
        x, y, yaw, l, w, h = self.p
        return x, y, (yaw if l >= w else yaw + math.pi / 2)


class _Partial:
    """Result of a fit over some of the parameters: what the selection and the trace read."""

    def __init__(self, x, cost, nfev):
        self.x, self.cost, self.nfev = x, cost, nfev


def _solve(res, p0, lo, hi, many=None, free=None, tol=None, max_nfev=40, lean=False):
    """Least squares from ``p0`` with options: ``free`` (indices of the parameters to fit,
    the rest are kept), ``tol`` (ftol and xtol; None: scipy's), ``max_nfev``, ``many``
    (a batched residual function: the Jacobian's columns from one call) and ``lean`` (the
    Jacobian reuses the residual just computed at the same point)."""
    more = {} if tol is None else {'ftol': tol, 'xtol': tol}
    full = np.array(p0, float)
    idx = np.arange(len(full)) if free is None else np.asarray(free)
    last = {'x': None, 'f': None}

    def fun(q):
        if free is None:
            f = res(q)
        else:
            p = full.copy()
            p[idx] = q
            f = res(p)
        if lean:
            last['x'], last['f'] = np.array(q, float), f
        return f

    jac = '2-point' if many is None else _batched_jacobian(many, p0, free, lo, hi, last if lean else None)
    sol = least_squares(fun, full[idx], jac=jac, bounds=(np.asarray(lo)[idx], np.asarray(hi)[idx]),
                        x_scale='jac', max_nfev=max_nfev, **more)
    if free is None:
        return sol
    x = full.copy()
    x[idx] = sol.x
    return _Partial(x, sol.cost, sol.nfev)


RELATIVE_STEP = float(np.finfo(float).eps) ** 0.5      # scipy's 2-point step


def _batched_jacobian(many, p0, free, lo, hi, last=None):
    """Forward-difference Jacobian of the residuals as scipy's '2-point' takes it (relative
    step, away from an upper bound), all columns from one call of ``many``. ``free``: the
    fitted parameters of ``p0`` (None: all). ``last``: {'x', 'f'} of the newest residual
    evaluation; if it is at the same point the base row is not projected again."""
    base = np.array(p0, float)
    free = np.arange(len(base)) if free is None else np.asarray(free)
    upper = np.asarray(hi, float)[free]
    rows = np.arange(len(free))

    def jac(q):
        q = np.asarray(q, float)
        h = RELATIVE_STEP * np.where(q >= 0, 1.0, -1.0) * np.maximum(1.0, np.abs(q))
        h = np.where(q + h > upper, -h, h)
        known = last is not None and last['x'] is not None and np.array_equal(last['x'], q)
        first = 0 if known else 1
        ps = np.tile(base, (len(free) + first, 1))
        ps[:, free] = q
        ps[rows + first, free] += h
        h = ps[rows + first, free] - q          # the step actually taken
        r = many(ps)
        f0 = last['f'] if known else r[0]
        return ((r[first:] - f0) / h[:, None]).T
    return jac


@register('start_generation', 'baseline')
class BaselineStartGeneration:
    """The current estimate; while young or border-cut the two best of a fan of ranges;
    every ``flip_every``-th box the quarter-turned footprint (two ways) and the estimate
    squared up with the building axes.

    ``starts(track, obs, res, lo, hi) -> [(kind, p0)]``; the first is the current one.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def starts(self, track, obs, res, lo, hi):
        cfg = self.cfg
        drum = track.cls == 'drum'
        starts = [('current', np.clip(track.p, np.array(lo) + 1e-6, np.array(hi) - 1e-6))]
        if track.hits <= cfg['multistart_hits'] or track.is_cut(obs[-1][1]):
            # one box, or a box cut by the image, leaves the range open: try a fan of places
            cand = track.candidates(obs[-1][0], obs[-1][1])
            cost = [float(np.sum(res(c) ** 2)) for c in cand]
            for i in np.argsort(cost)[:2]:
                starts.append(('fan', cand[i]))
        if not drum and track.hits % cfg['flip_every'] == 0:
            # the footprint turned a quarter: same silhouette family, another minimum
            x, y, yaw, l, w, h = starts[0][1]
            starts.append(('quarter_swap', np.array([x, y, yaw + math.pi / 2, w, l, h])))
            starts.append(('quarter', np.array([x, y, yaw + math.pi / 2, l, w, h])))
            if cfg['snap_start']:   # and squared up with the building
                starts.append(('snap', np.array([x, y, round(yaw / (math.pi / 2)) * math.pi / 2, l, w, h])))
        return starts


@register('yaw_selection', 'baseline')
class BaselineYawSelection:
    """Lowest cost wins, but once the track is past ``multistart_hits`` boxes another
    start's minimum must beat the incumbent by ``switch_margin``.

    ``select(track, fits) -> index into fits or None``; ``fits`` is
    ``[(kind, p0, scipy result or None)]`` in the order of the starts.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def select(self, track, fits):
        cfg = self.cfg
        best, chosen = None, None
        for n, (_, _, sol) in enumerate(fits):
            if sol is None:
                continue
            # another minimum has to be clearly better than the one the track is in
            margin = cfg['switch_margin'] if (n > 0 and track.hits > cfg['multistart_hits']) else 1e-6
            if best is None or sol.cost < best.cost - margin:
                best, chosen = sol, n
        return chosen
