"""The solver's settings: hyper-parameters, class size priors and one strategy per seam.

``solver/settings.json`` is the one set of settings the submitted program runs with.
Experiments pass another file with ``--settings``; it must have exactly the same
parameter keys (an unknown or missing key is an error, not a silent default).
"""
import hashlib
import json
from pathlib import Path

from .seams import SEAMS

DEFAULT_PATH = Path(__file__).resolve().parent.parent / 'settings.json'
PRIOR_KEYS = {'l', 'w', 'h'}


def load(path=None):
    path = Path(path) if path else DEFAULT_PATH
    settings = json.loads(path.read_text())
    validate(settings)
    return settings


def validate(settings, reference=None):
    """Raise ValueError unless ``settings`` has the shape and keys of ``reference``
    (default: solver/settings.json). Strategy names are checked when the model is built."""
    ref = reference if reference is not None else json.loads(DEFAULT_PATH.read_text())
    problems = []
    if set(settings) != {'params', 'priors', 'algorithms'}:
        problems.append(f'top-level keys {sorted(settings)}')
    else:
        missing = set(ref['params']) - set(settings['params'])
        extra = set(settings['params']) - set(ref['params'])
        if missing or extra:
            problems.append(f'params: missing {sorted(missing)}, unknown {sorted(extra)}')
        for name, value in settings['params'].items():
            if name in ref['params'] and type(value) is not type(ref['params'][name]):
                problems.append(f'params.{name}: {type(value).__name__}, expected {type(ref["params"][name]).__name__}')
        if set(settings['priors']) != set(ref['priors']):
            problems.append(f'priors: classes {sorted(settings["priors"])}')
        for cls, prior in settings['priors'].items():
            if set(prior) != PRIOR_KEYS or any(len(v) != 2 for v in prior.values()):
                problems.append(f'priors.{cls}: needs l, w, h as [mean, sigma]')
        if set(settings['algorithms']) != set(SEAMS):
            problems.append(f'algorithms: seams {sorted(settings["algorithms"])}, expected {sorted(SEAMS)}')
        for seam, choice in settings['algorithms'].items():
            if not isinstance(choice, dict) or set(choice) - {'name', 'params'} or 'name' not in choice:
                problems.append(f'algorithms.{seam}: needs {{"name": ..., "params": {{...}}}}')
    if problems:
        raise ValueError('invalid settings: ' + '; '.join(problems))


def digest(settings):
    """sha256 of the canonical JSON form."""
    return hashlib.sha256(json.dumps(settings, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
