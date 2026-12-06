"""Real-time mode (``--rt``): choose per track and image how much fitting a new box gets.

``RtPathSelection`` wraps the configured ``start_generation`` strategy and hands the
fit one of three start lists:

* ``skip``    no start: the estimate is kept, the stored box waits for the next fit;
* ``refine``  the previous estimate only;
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
            return 'full', 'innovation', innovation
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

    # --- the start_generation contract ----------------------------------------------------
    def starts(self, track, obs, res, lo, hi):
        path, reason, innovation = self.decide(track, obs)
        track.rt_decision = (path, reason, innovation)
        if path == 'skip':
            return []
        if path == 'refine':
            return [('current', np.clip(track.p, np.array(lo) + 1e-6, np.array(hi) - 1e-6))]
        return self.inner.starts(track, obs, res, lo, hi)

    def fitted(self, track, fits, chosen):
        """Record what this fit says about the track; returns the decision for the trace."""
        path, reason, innovation = track.rt_decision
        st = getattr(track, 'rt', None)
        if st is None:
            st = track.rt = {'n_obs': 0, 'skipped': 0, 'explored_hits': None, 'settled': False,
                             'bearing': 0.0, 'range': 0.0, 'idle': 0}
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
        if innovation is not None:
            info['innovation'] = round(innovation, 3)
        return info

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
