"""Named scalar metrics of one variant run, from both metric sets and the timings.

Every metric has a name, a direction (``lower`` or ``higher`` is better, ``None`` for
information only) and a group. The compare tool and the acceptance criteria of an
iteration refer to metrics by these names only.

Prefixes: ``off_`` official scorer at the evaluation instants; ``af_`` all-frames
metrics (benchmark/all_frames.py) at every image, person position APPROXIMATE;
``time_`` run time.
"""
from __future__ import annotations

import math

# name -> (better, group, description)
METRICS = {
    # official scorer, evaluation instants ------------------------------------------
    'off_in_view_found': ('higher', 'detection', 'in-view objects reported (official)'),
    'off_in_view_due': (None, 'detection', 'in-view objects due (official)'),
    'off_recall': ('higher', 'detection', 'in-view recall (official)'),
    'off_fp': ('lower', 'detection', 'false-positive predictions (official)'),
    'off_dup': ('lower', 'detection', 'duplicate predictions (official)'),
    'off_discovery_delay_mean_s': ('lower', 'delay', 'mean delay from due to first report (official)'),
    'off_pos_mean': ('lower', 'position', 'in-view position error mean, m'),
    'off_pos_median': ('lower', 'position', 'in-view position error median, m'),
    'off_pos_p95': ('lower', 'position', 'in-view position error p95, m'),
    'off_within_10cm': ('higher', 'position', 'share of in-view objects within 10 cm'),
    'off_within_25cm': ('higher', 'position', 'share of in-view objects within 25 cm'),
    'off_pos_mean_pallet': ('lower', 'position', 'in-view pallet position mean, m'),
    'off_pos_mean_container': ('lower', 'position', 'in-view container position mean, m'),
    'off_pos_mean_case': ('lower', 'position', 'in-view case position mean, m'),
    'off_pos_mean_drum': ('lower', 'position', 'in-view drum position mean, m'),
    'off_pos_mean_person': ('lower', 'position', 'in-view person position mean, m'),
    'off_yaw_mean': ('lower', 'yaw', 'in-view yaw error mean, rad'),
    'off_yaw_median': ('lower', 'yaw', 'in-view yaw error median, rad'),
    'off_yaw_p95': ('lower', 'yaw', 'in-view yaw error p95, rad'),
    'off_yaw_coverage': ('higher', 'yaw', 'share of in-view matches with a yaw'),
    'off_mem_found': ('higher', 'memory', 'out-of-view static objects kept'),
    'off_mem_due': (None, 'memory', 'out-of-view static objects due'),
    'off_mem_pos_mean': ('lower', 'memory', 'out-of-view position error mean, m'),
    'off_mem_pos_p95': ('lower', 'memory', 'out-of-view position error p95, m'),
    'off_person_ooview_found': ('higher', 'memory', 'person out of view: instants kept'),
    'off_person_ooview_due': (None, 'memory', 'person out of view: instants due'),
    'off_person_contained': ('higher', 'memory', 'person out of view: share inside the stated radius'),
    'off_person_radius_mean': ('lower', 'memory', 'person out of view: mean stated radius, m'),
    'off_id_switches': ('lower', 'ids', 'id switches (official)'),
    'off_status_agreement': ('higher', 'ids', 'observed/remembered status agreement'),
    # all frames ----------------------------------------------------------------------
    'af_static_due': (None, 'detection', 'static object-instances due (all images)'),
    'af_static_missed': ('lower', 'detection', 'static object-instances missed'),
    'af_static_dup': ('lower', 'detection', 'static duplicate predictions'),
    'af_static_fp': ('lower', 'detection', 'static false-positive predictions'),
    'af_static_early': (None, 'detection', 'predictions on a real object before its first box'),
    'af_pos_mean': ('lower', 'position', 'static position error mean, m (all images)'),
    'af_pos_p95': ('lower', 'position', 'static position error p95, m'),
    'af_pos_observed_mean': ('lower', 'position', 'static position mean where boxed in the image, m'),
    'af_pos_remembered_mean': ('lower', 'position', 'static position mean where not boxed, m'),
    'af_yaw_mean': ('lower', 'yaw', 'static yaw error mean, rad (all images)'),
    'af_yaw_p95': ('lower', 'yaw', 'static yaw error p95, rad'),
    'af_yaw45_share': ('lower', 'yaw', 'share of yaw matches over 45 deg wrong'),
    'af_yaw30_share': ('lower', 'yaw', 'share of yaw matches over 30 deg wrong'),
    'af_yaw_flips': ('lower', 'yaw', 'yaw flips (estimate turns > 45 deg between images)'),
    'af_wrong_yaw_episodes': ('lower', 'yaw', 'wrong-yaw episodes (runs of images over 45 deg)'),
    'af_wrong_yaw_images': ('lower', 'yaw', 'images in wrong-yaw episodes (object-images)'),
    'af_wrong_yaw_longest': ('lower', 'yaw', 'longest wrong-yaw episode, images'),
    'af_wrong_yaw_objects': ('lower', 'yaw', 'objects with a wrong-yaw episode'),
    'af_id_switches': ('lower', 'ids', 'static id switches (all images)'),
    'af_person_images_missing': ('lower', 'person', 'images with fewer people reported than due'),
    'af_person_images_extra': ('lower', 'person', 'images with more people reported than due (duplicate person)'),
    'af_person_extra_episodes': ('lower', 'person', 'episodes of an extra person'),
    'af_person_pos_mean_APPROX': ('lower', 'person', 'person position mean where boxed, m (APPROXIMATE truth)'),
    'af_person_within25_APPROX': ('higher', 'person', 'person within 25 cm where boxed (APPROXIMATE truth)'),
    # time ------------------------------------------------------------------------------
    'time_official_s': (None, 'time', 'wall time of the official run, s (shared machine)'),
    'time_all_frames_s': (None, 'time', 'wall time of the traced all-frames run, s'),
    'time_step_p50_ms': (None, 'time', 'per-image step time p50, ms (traced run)'),
    'time_step_p95_ms': (None, 'time', 'per-image step time p95, ms (traced run)'),
    'time_step_max_ms': (None, 'time', 'per-image step time max, ms (traced run)'),
}

GROUPS = ('detection', 'position', 'yaw', 'memory', 'ids', 'person', 'delay', 'time')

# Guardrails: a change on any of these, for the worse, is a regression to report
# whatever the iteration's purpose (detection, memory, ids). Counts: any change.
GUARDRAILS = {
    'off_in_view_found': 0, 'off_fp': 0, 'off_dup': 0, 'af_static_missed': 0, 'af_static_fp': 0,
    'af_static_dup': 0, 'af_person_images_missing': 0,
    'off_mem_found': 0, 'off_person_ooview_found': 0, 'off_person_contained': 0.0,
    'off_mem_pos_mean': 0.01,
    'off_id_switches': 0, 'af_id_switches': 0,
}


def _get(d, *path, default=None):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return default
        d = d[p]
    return d


def _pct(values, q):
    if not values:
        return None
    v = sorted(values)
    k = (len(v) - 1) * q / 100
    lo, hi = math.floor(k), math.ceil(k)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def step_times(trace_rows) -> dict:
    ms = [r['ms'] for r in trace_rows if r.get('type') == 'step' and 'ms' in r]
    return {'steps': len(ms), 'p50_ms': _pct(ms, 50), 'p95_ms': _pct(ms, 95),
            'max_ms': max(ms) if ms else None, 'mean_ms': sum(ms) / len(ms) if ms else None}


def flat(result: dict) -> dict:
    """name -> value for one variant's full result (as the runner stores it)."""
    o, af, t = result['official'], result['all_frames'], result.get('timing', {})
    det, loc, mem = o['detection'], o['localization'], o['memory']
    s, p = af['static'], af['person']
    m = {
        'off_in_view_found': det['in_view']['found'], 'off_in_view_due': det['in_view']['ground_truth'],
        'off_recall': det['in_view']['recall'], 'off_fp': det['predictions']['false_positive'],
        'off_dup': det['predictions']['duplicate'],
        'off_discovery_delay_mean_s': _get(det, 'objects', 'delay_s', 'mean'),
        'off_pos_mean': loc['position_error_m']['mean'], 'off_pos_median': loc['position_error_m']['median'],
        'off_pos_p95': loc['position_error_m']['p95'],
        'off_within_10cm': _get(loc, 'recall_at_tolerance_m', '0.1'),
        'off_within_25cm': _get(loc, 'recall_at_tolerance_m', '0.25'),
        'off_yaw_mean': _get(loc, 'yaw', 'error_rad', 'mean'), 'off_yaw_median': _get(loc, 'yaw', 'error_rad', 'median'),
        'off_yaw_p95': _get(loc, 'yaw', 'error_rad', 'p95'), 'off_yaw_coverage': _get(loc, 'yaw', 'coverage'),
        'off_mem_found': mem['out_of_view']['found'], 'off_mem_due': mem['out_of_view']['ground_truth'],
        'off_mem_pos_mean': mem['position_error_m']['mean'], 'off_mem_pos_p95': mem['position_error_m']['p95'],
        'off_person_ooview_found': mem['moving_out_of_view']['found'],
        'off_person_ooview_due': mem['moving_out_of_view']['ground_truth'],
        'off_person_contained': _get(mem, 'moving_out_of_view', 'uncertainty', 'contained_the_object'),
        'off_person_radius_mean': _get(mem, 'moving_out_of_view', 'uncertainty', 'mean_radius_m'),
        'off_id_switches': mem['identity']['id_switches'], 'off_status_agreement': mem.get('status_agreement'),
    }
    for cls in ('pallet', 'container', 'case', 'drum', 'person'):
        m[f'off_pos_mean_{cls}'] = _get(loc, 'by_class', cls, 'mean')
    yaw_matches = s['yaw_error_rad']['count']
    wrong = s['episodes']['yaw_over_45deg']
    extra = p['episodes']['extra']
    m.update({
        'af_static_due': s['due_instances'], 'af_static_missed': s['missed'], 'af_static_dup': s['duplicate'],
        'af_static_fp': s['false_positive'], 'af_static_early': s['on_object_without_box_yet'],
        'af_pos_mean': s['position_error_m']['all']['mean'], 'af_pos_p95': s['position_error_m']['all']['p95'],
        'af_pos_observed_mean': s['position_error_m']['observed']['mean'],
        'af_pos_remembered_mean': s['position_error_m']['remembered']['mean'],
        'af_yaw_mean': s['yaw_error_rad']['mean'], 'af_yaw_p95': s['yaw_error_rad']['p95'],
        'af_yaw45_share': s['yaw_over_45deg'] / yaw_matches if yaw_matches else None,
        'af_yaw30_share': s['yaw_over_30deg'] / yaw_matches if yaw_matches else None,
        'af_yaw_flips': s['yaw_flips'],
        'af_wrong_yaw_episodes': len(wrong), 'af_wrong_yaw_images': sum(e['images'] for e in wrong),
        'af_wrong_yaw_longest': max((e['images'] for e in wrong), default=0),
        'af_wrong_yaw_objects': len({e['name'] for e in wrong}),
        'af_id_switches': s['id_switches'],
        'af_person_images_missing': p['images_missing'], 'af_person_images_extra': p['images_extra'],
        'af_person_extra_episodes': len(extra),
        'af_person_pos_mean_APPROX': _get(p, 'position_APPROXIMATE', 'error_m', 'boxed_in_image', 'mean'),
        'af_person_within25_APPROX': _get(p, 'position_APPROXIMATE', 'boxed_within_25cm'),
        'time_official_s': t.get('official_s'), 'time_all_frames_s': t.get('all_frames_s'),
        'time_step_p50_ms': t.get('step', {}).get('p50_ms'), 'time_step_p95_ms': t.get('step', {}).get('p95_ms'),
        'time_step_max_ms': t.get('step', {}).get('max_ms'),
    })
    missing = set(METRICS) ^ set(m)
    assert not missing, f'metric table and extraction disagree: {sorted(missing)}'
    return m


def objects(result: dict) -> dict:
    """Per static ground-truth object, all frames: a compact record."""
    out = {}
    for gid, o in result['all_frames']['static']['by_object'].items():
        out[gid] = {'pos_mean': o['position_error_m']['mean'], 'pos_p95': o['position_error_m']['p95'],
                    'yaw_mean': o['yaw_error_rad']['mean'], 'yaw_over_45deg': o['yaw_over_45deg'],
                    'yaw_flips': o['yaw_flips'], 'missed': o['missed'], 'id_switches': o['id_switches']}
    return out


def worse(name: str, before, after, tolerance=0) -> bool:
    """Whether ``after`` is worse than ``before`` by more than ``tolerance``."""
    better = METRICS[name][0]
    if better is None or before is None or after is None:
        return False
    return after - before > tolerance if better == 'lower' else before - after > tolerance


def aggregate(values: list, how: str):
    values = [v for v in values if v is not None]
    if not values:
        return None
    if how == 'mean':
        return sum(values) / len(values)
    if how == 'sum':
        return sum(values)
    if how == 'max':
        return max(values)
    if how == 'min':
        return min(values)
    raise ValueError(f'unknown aggregate {how!r}')
