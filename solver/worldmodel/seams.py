"""Registry of the interchangeable parts ("seams") of the world model.

Each seam names one decision that experiments vary. A strategy is a class
registered under ``(seam, name)``; the settings choose one per seam:

    "algorithms": {"yaw_selection": {"name": "baseline", "params": {}}, ...}

A strategy is built as ``Strategy(cfg, params)``: ``cfg`` is the shared flat
parameter dictionary (``settings["params"]``), ``params`` its own parameters.
docs/architecture.md describes every seam and its contract.
"""

SEAMS = (
    'observation_model',     # occlusion flags and edge sigmas of a box in the static fit
    'static_association',    # which detection updates which static track
    'start_generation',      # starting points of the static fit
    'yaw_selection',         # which fitted minimum a static track takes
    'person_measurement',    # floor point and covariance from a person box
    'person_tracks',         # person association to tracks, and merging of person tracks
    'reporting',             # which tracks a snapshot reports
)

_REGISTRY = {seam: {} for seam in SEAMS}


def register(seam, name):
    """Class decorator: make a strategy selectable as ``name`` for ``seam``."""
    if seam not in _REGISTRY:
        raise KeyError(f'unknown seam {seam!r}')

    def wrap(cls):
        if name in _REGISTRY[seam]:
            raise KeyError(f'{seam}: {name!r} registered twice')
        _REGISTRY[seam][name] = cls
        cls.seam, cls.strategy = seam, name
        return cls
    return wrap


def available():
    """seam -> sorted names of the registered strategies."""
    _load()
    return {seam: sorted(names) for seam, names in _REGISTRY.items()}


def build(algorithms, cfg):
    """seam -> strategy instance, from ``settings["algorithms"]``."""
    _load()
    missing = set(SEAMS) - set(algorithms)
    extra = set(algorithms) - set(SEAMS)
    if missing or extra:
        raise ValueError(f'algorithms: missing seams {sorted(missing)}, unknown seams {sorted(extra)}')
    out = {}
    for seam in SEAMS:
        choice = algorithms[seam]
        name = choice['name']
        if name not in _REGISTRY[seam]:
            raise ValueError(f'{seam}: strategy {name!r} is not implemented '
                             f'(available: {sorted(_REGISTRY[seam])})')
        out[seam] = _REGISTRY[seam][name](cfg, dict(choice.get('params', {})))
    return out


def _load():
    """Import the modules that register strategies."""
    from . import observation, static, person, world  # noqa: F401
