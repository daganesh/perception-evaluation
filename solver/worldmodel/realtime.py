"""Real-time mode (``--rt``): choose per track and image how much fitting a new box gets.

``RtPathSelection`` wraps the configured ``start_generation`` strategy and hands the
fit one of three start lists:

* ``skip``    no start: the estimate is kept, the stored box waits for the next fit;
* ``refine``  the previous estimate only; with ``freeze_size`` and a geometry the last
  fits agree on, position and yaw only (the sizes stay; docs/rt-mode.md, section 7);
* ``full``    what the wrapped strategy returns at this box (the default behaviour).

It only removes work: every optimiser run it allows is one the default would also
have started at that box. The rules, signals and thresholds are in docs/rt-mode.md;
the thresholds are the ``rt`` section of the settings. Causal: it reads the track's
own estimate and boxes and the outcome of the track's earlier fits, nothing else.
"""
import math

import numpy as np

SIGN = np.array([1.0, 1.0, -1.0, -1.0])   # inward direction of each edge, as in the fit


class RtPathSelection:
    seam, strategy = 'start_generation', 'rt_path_selection'

    def __init__(self, inner, cfg, rt):
        self.inner, self.cfg, self.rt = inner, cfg, rt
        self.projections = 0     # innovation projections (one pose each), for the work count
        if rt.get('cheap_fits'):   # the wrapped strategy with a shorter fan phase, for young tracks
            self.young = type(inner)({**cfg, 'multistart_hits': rt['fan_boxes']}, dict(inner.params))

    # --- signals -----------------------------------------------------------------------
    def innovation(self, track, o):
        """Largest edge residual of the new box against the current estimate, in sigmas,
        with the fit's treatment of flagged edges and of a missing prediction."""
        self.projections += 1
        box, flags = o[1], o[2]
        sig = track.model.seams['observation_model'].sigmas(box[None], flags[None], np.array([o[4]], float),
                                                            track.cam)[0]
        r = (track.predict(o[0]) - box) / sig
        r = np.where(np.isnan(r), 5.0, r)
        r = np.where(flags, np.maximum(0.0, r * SIGN), r)
        return float(np.max(np.abs(r)))

    @staticmethod
    def view(track, pose):
        """(bearing from the object to the camera, range) for the current estimate."""
        cx, cy = track.cam.cam_xy(pose)
        dx, dy = cx - track.p[0], cy - track.p[1]
        return math.atan2(dy, dx), math.hypot(dx, dy)

    def same_minimum(self, track, a, b):
        ax, ay, ayaw = _state(track.cls, a)
        bx, by, byaw = _state(track.cls, b)
        if math.hypot(ax - bx, ay - by) > self.rt['same_minimum_m']:
            return False
        if ayaw is None:
            return True
        turn = abs((ayaw - byaw + math.pi / 2) % math.pi - math.pi / 2)
        return turn <= math.radians(self.rt['same_minimum_deg'])

    # --- the decision ------------------------------------------------------------------
    def decide(self, track, obs):
        """(path, reason, innovation or None) for the newest box of ``track``."""
        rt, st = self.rt, getattr(track, 'rt', None)
        if track.hits <= self.cfg['multistart_hits']:
            return 'full', 'young', None
        if st is None or st['explored_hits'] is None:
            return 'full', 'unexplored', None
        if len(track.obs) != st['n_obs'] + 1:
            return 'full', 'merged', None
        innovation = self.innovation(track, obs[-1])
        if not st['settled']:
            return 'full', 'unsettled', innovation
        if innovation > rt['explore_innovation']:
            if st['over'] + 1 >= rt['explore_innovation_boxes']:
                return 'full', 'innovation', innovation
            return 'refine', 'contradicted', innovation      # a first such box: refit, do not explore yet
        bearing, rng = self.view(track, obs[-1][0])
        turn = abs((bearing - st['bearing'] + math.pi) % (2 * math.pi) - math.pi)
        ratio = max(rng, st['range']) / max(min(rng, st['range']), 1e-6)
        if turn >= math.radians(rt['explore_bearing_deg']) or ratio >= rt['explore_range_ratio']:
            return 'full', 'viewpoint', innovation
        if track.hits - st['explored_hits'] >= rt['explore_max_boxes']:
            return 'full', 'backstop', innovation
        if (track.hits >= rt['skip_min_hits'] and innovation <= rt['skip_innovation']
                and st['skipped'] < rt['skip_max_run']):
            return 'skip', 'consistent', innovation
        return 'refine', 'confident', innovation

    def freeze(self, track):
        """Whether a refine fit of ``track`` may keep the sizes: the last free fits agree on
        them, the boxes span enough bearing, and the sizes were refitted recently."""
        rt, st = self.rt, track.rt
        if not rt['freeze_size'] or track.hits < rt['freeze_min_hits'] or st['frozen'] >= rt['freeze_max_run']:
            return False
        if len(st['sizes']) < rt['freeze_window'] + 1:
            return False
        sizes = np.array(st['sizes'])
        if float(np.max(sizes.max(0) - sizes.min(0))) > rt['freeze_size_tol_m']:
            return False
        return st['bearing_hi'] - st['bearing_lo'] >= math.radians(rt['freeze_bearing_deg'])

    # --- the start_generation contract ----------------------------------------------------
    def starts(self, track, obs, res, lo, hi):
        rt = self.rt
        path, reason, innovation = self.decide(track, obs)
        track.rt_decision = (path, reason, innovation)
        track.rt_frozen = False
        if path == 'skip':
            return []
        if path == 'refine':
            p0 = np.clip(track.p, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
            options = {}
            if reason == 'contradicted':     # all parameters, default tolerances
                return [('current', p0)]
            track.rt_frozen = self.freeze(track)
            if track.rt_frozen:     # position (and yaw) only; the sizes stay
                options['free'] = [0, 1] if track.cls == 'drum' else [0, 1, 2]
            if rt['cheap_fits']:    # a warm start of a settled track: centimetres, not eight digits
                options.update(tol=rt['refine_tol'], max_nfev=rt['refine_max_nfev'])
            return [('current', p0, options)] if options else [('current', p0)]
        inner = self.young if (rt['cheap_fits'] and reason == 'young') else self.inner
        return inner.starts(track, obs, self._fan_in_one_call(track, obs, res, inner), lo, hi)

    def _fan_in_one_call(self, track, obs, res, inner):
        """``res`` with the residuals of the range fan's candidates ready, from one batched
        projection: the wrapped strategy asks for them one at a time. Same values."""
        many = getattr(res, 'many', None)
        if many is None or not (track.hits <= inner.cfg['multistart_hits'] or track.is_cut(obs[-1][1])):
            return res
        cand = track.candidates(obs[-1][0], obs[-1][1])
        if not cand:
            return res
        ready = {c.tobytes(): r for c, r in zip(cand, many(np.array(cand)))}

        def cached(p):
            r = ready.get(np.asarray(p, float).tobytes())
            return res(p) if r is None else r
        return cached

    def fitted(self, track, fits, chosen):
        """Record what this fit says about the track; returns the decision for the trace."""
        path, reason, innovation = track.rt_decision
        st = getattr(track, 'rt', None)
        if st is None:
            st = track.rt = {'n_obs': 0, 'skipped': 0, 'explored_hits': None, 'settled': False,
                             'bearing': 0.0, 'range': 0.0, 'idle': 0,
                             'over': 0, 'sizes': [], 'frozen': 0, 'bearing0': None, 'bearing_lo': 0.0, 'bearing_hi': 0.0}
        self._seen_from(track, st)
        st['over'] = st['over'] + 1 if (innovation is not None and innovation > self.rt['explore_innovation']) else 0
        frozen = getattr(track, 'rt_frozen', False)
        if frozen:
            st['frozen'] += 1
        elif chosen is not None:      # the sizes were free and a result was taken
            st['frozen'] = 0
            st['sizes'] = (st['sizes'] + [np.array(track.p[2:] if track.cls == 'drum' else track.p[3:])]
                           )[-(self.rt['freeze_window'] + 1):]
        st['n_obs'] = len(track.obs)
        st['skipped'] = st['skipped'] + 1 if path == 'skip' else 0
        if path == 'full':
            if len(fits) > 1:
                self._explored(track, st, self._settled(track, fits, chosen))
            else:
                st['idle'] += 1
                if st['idle'] >= self.cfg['flip_every']:     # nothing to explore at this track
                    self._explored(track, st, True)
        info = {'path': path, 'reason': reason, 'settled': st['settled']}
        if frozen:
            info['frozen'] = True
        if innovation is not None:
            info['innovation'] = round(innovation, 3)
        return info

    def _seen_from(self, track, st):
        """Keep the span of bearings (object to camera) of the track's boxes."""
        bearing, _ = self.view(track, track.obs[-1][0])
        if st['bearing0'] is None:
            st['bearing0'] = bearing
        turn = (bearing - st['bearing0'] + math.pi) % (2 * math.pi) - math.pi
        st['bearing_lo'], st['bearing_hi'] = min(st['bearing_lo'], turn), max(st['bearing_hi'], turn)

    def _explored(self, track, st, settled):
        st['explored_hits'], st['settled'], st['idle'] = track.hits, settled, 0
        st['bearing'], st['range'] = self.view(track, track.obs[-1][0])

    def _settled(self, track, fits, chosen):
        if chosen != 0:
            return False
        own = fits[0][2]
        for _, _, sol in fits[1:]:
            if sol is None or self.same_minimum(track, sol.x, own.x):
                continue
            if sol.cost - own.cost < self.rt['settled_gap']:
                return False
        return True


def _state(cls, p):
    """Reported (x, y, yaw) of a parameter vector, as ``StaticTrack.state``."""
    if cls == 'drum':
        return p[0], p[1], None
    x, y, yaw, l, w, _ = p
    return x, y, (yaw if l >= w else yaw + math.pi / 2)
