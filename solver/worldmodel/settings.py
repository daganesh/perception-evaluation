"""The solver's settings: hyper-parameters, class size priors, one strategy per seam, the
thresholds of the real-time mode (``rt``; off unless ``enabled``, docs/rt-mode.md) and the image
refinement of static boxes (``box_refine``; off when absent or not ``enabled``,
docs/box-refine-default.md).

``solver/settings.json`` holds the baseline settings; ``solver/flags.json`` names the
accepted variants and says which are on by default. A flag either puts one strategy on one
seam (``seam``, ``strategy``) or adds one optional settings section (``section``, ``values``;
``box_refine``). The submitted program runs with settings.json plus the default flags
(``with_flags``).
Experiments pass another file with ``--settings``; it must have exactly the same
parameter keys (an unknown or missing key is an error, not a silent default). The
``rt`` section may be absent from such a file: the mode is then off. So may the ``box_refine``
section: the detection boxes are then used as given, as before the section existed.
"""
import hashlib
import json
from pathlib import Path

from .seams import SEAMS

DEFAULT_PATH = Path(__file__).resolve().parent.parent / 'settings.json'
FLAGS_PATH = Path(__file__).resolve().parent.parent / 'flags.json'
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
    if set(settings) - {'rt', 'box_refine'} != {'params', 'priors', 'algorithms'}:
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
        if 'box_refine' in settings:
            br, ref_br = settings['box_refine'], ref.get('box_refine') or flags()['box_refine']['values']
            if not isinstance(br, dict) or set(br) != set(ref_br):
                problems.append(f'box_refine: keys must be exactly {sorted(ref_br)}')
            else:
                problems += [f'box_refine.{name}: {type(value).__name__}, expected {type(ref_br[name]).__name__}'
                             for name, value in br.items() if type(value) is not type(ref_br[name])]
        if 'rt' in settings:
            rt, ref_rt = settings['rt'], ref.get('rt') or json.loads(DEFAULT_PATH.read_text())['rt']
            if not isinstance(rt, dict) or set(rt) - set(ref_rt) or 'enabled' not in rt:
                problems.append(f'rt: keys must be among {sorted(ref_rt)}, with "enabled"')
            else:
                problems += [f'rt.{name}: {type(value).__name__}, expected {type(ref_rt[name]).__name__}'
                             for name, value in rt.items() if type(value) is not type(ref_rt[name])]
    if problems:
        raise ValueError('invalid settings: ' + '; '.join(problems))


# Keys added to the real-time section after iterations had been defined without them, with
# the value that leaves the mode as it was then. A settings file lacking one gets this
# value, not the released one, so that an older definition still reproduces its run.
RT_ADDED_LATER = {'freeze_size': False, 'batched_jacobian': False, 'cheap_fits': False, 'lean': False,
                  'explore_innovation_boxes': 1, 'fit_workers': 0}


def rt_of(settings):
    """The real-time section with every key, or None when the mode is off."""
    rt = settings.get('rt')
    if rt is None or not rt['enabled']:
        return None
    return {**json.loads(DEFAULT_PATH.read_text())['rt'], **RT_ADDED_LATER, **rt}


def with_rt(settings):
    """``settings`` with the real-time mode on (what ``--rt`` does). A settings file
    without an ``rt`` section takes the thresholds of solver/settings.json."""
    rt = settings.get('rt') or json.loads(DEFAULT_PATH.read_text())['rt']
    return {**settings, 'rt': {**rt, 'enabled': True}}


def flags():
    """The named opt-in variants of solver/flags.json: name -> {default, seam, strategy, ...}."""
    return json.loads(FLAGS_PATH.read_text())


def is_default(f, rt=False):
    """Whether flag ``f`` is on by default: ``default``, or in the real-time mode
    ``default_rt`` where the flag gives one (``box_refine``: on, but off with --rt)."""
    return f.get('default_rt', f['default']) if rt else f['default']


def default_flags(rt=False):
    return [name for name, f in flags().items() if is_default(f, rt)]


def with_flags(settings, on=(), off=(), defaults=True, rt=None):
    """``settings`` with flags applied: those on by default (unless ``defaults`` is
    false), plus ``on``, minus ``off``. Each flag puts its strategy on its seam, or its
    section into the settings. ``rt``: whether the real-time defaults apply (default:
    whether ``settings`` has the real-time mode enabled).
    ValueError for an unknown name, a name both on and off, two flags on one seam, or a
    seam that ``settings`` already gives to another strategy."""
    known = flags()
    unknown = sorted((set(on) | set(off)) - set(known))
    if unknown:
        raise ValueError(f'unknown flag {", ".join(unknown)}; known: {", ".join(sorted(known))}')
    if set(on) & set(off):
        raise ValueError(f'flag both on and off: {", ".join(sorted(set(on) & set(off)))}')
    if rt is None:
        rt = bool((settings.get('rt') or {}).get('enabled'))
    names = [n for n in known if (n in on or (defaults and is_default(known[n], rt))) and n not in off]
    algorithms = dict(settings['algorithms'])
    sections = {}
    taken = {}
    for name in names:
        if 'section' in known[name]:
            sec, values = known[name]['section'], known[name]['values']
            have = settings.get(sec)
            if have is not None and have.get('enabled') and have != values:
                raise ValueError(f'flag {name}: {sec} is already set differently in the settings')
            sections[sec] = dict(values)
            continue
        seam, strategy = known[name]['seam'], known[name]['strategy']
        if seam in taken:
            raise ValueError(f'flags {taken[seam]} and {name} both set {seam}: one strategy per seam')
        if algorithms[seam]['name'] != 'baseline' and algorithms[seam] != strategy:
            raise ValueError(f'flag {name}: {seam} is already {algorithms[seam]["name"]} in the settings')
        taken[seam] = name
        algorithms[seam] = {'name': strategy['name'], 'params': dict(strategy['params'])}
    return {**settings, 'algorithms': algorithms, **sections}


def digest(settings):
    """sha256 of the canonical JSON form."""
    return hashlib.sha256(json.dumps(settings, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
