"""Breakdowns of the baseline's errors and of the detector's input errors.
usage: breakdown.py OUT (needs OUT/results from score_session.py)
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys, json, math, collections
import numpy as np
sys.path.insert(0, 'baseline'); import solve
S = sys.argv[1]
L = lambda p: [json.loads(l) for l in open(p)]
R = L(S + '/results/per_timestamp.jsonl')
D = L('session_a/input/detections.jsonl')
A = L('session_a/ground_truth/detection_associations.jsonl')
G = L('session_a/ground_truth/ground_truth.jsonl')
P = L('session_a/input/robot_poses.jsonl')
cam = solve.Camera(json.load(open('session_a/input/calibration.json')))

print('--- output: missing and unmatched predictions at the 30 snapshots')
for d in R:
    for m in d['missing']: print(d['timestamp_ns'] / 1e9, 'MISSING', m['gt_id'], m['group'])
    for u in d['unmatched_predictions']: print(d['timestamp_ns'] / 1e9, 'UNMATCHED', u['object_id'], u['kind'])
al = [m for d in R for m in d['matches'] if m['group'] == 'in_view']
print('--- output: in view, by class')
for c in ('pallet', 'container', 'case', 'drum', 'person'):
    e = [m['error_m'] for m in al if m['class'] == c]
    y = [m['yaw_error_rad'] for m in al if m['class'] == c and m['yaw_error_rad'] is not None]
    print(c, len(e), 'pos mean %.3f p95 %.3f over25cm %d' % (np.mean(e), np.percentile(e, 95), sum(v > .25 for v in e)),
          ('yaw mean %.1fdeg over30deg %d' % (np.degrees(np.mean(y)), sum(v > .52 for v in y))) if y else '')
print('over 25 cm by object', dict(collections.Counter(m['gt_id'] for m in al if m['error_m'] > .25)))
print('yaw over 30 deg by object', dict(collections.Counter(m['gt_id'] for m in al if (m['yaw_error_rad'] or 0) > .52)))
print('--- yaw timeline (t s, yaw error deg, position error cm)')
for gid in ('row_5', 'row_2', 'row_6'):
    print(gid, [(round(d['timestamp_ns'] / 1e9, 1), round(math.degrees(m['yaw_error_rad'])) if m['yaw_error_rad'] is not None else None,
                 round(m['error_m'] * 100)) for d in R for m in d['matches'] if m['gt_id'] == gid and m['group'] == 'in_view'])
print('--- person out of view (t, error m, radius m)')
print([(round(d['timestamp_ns'] / 1e9, 1), round(m['error_m'], 2), m['position_uncertainty_m'])
       for d in R for m in d['matches'] if m['group'] == 'moving_out_of_view'])

print('--- input detections')
ids = [q['gt_id'] for a in A for q in a['associations']]
print('boxes', len(ids), 'labelled false', sum(i is None for i in ids))
labels = {a['timestamp_ns']: {q['gt_id'] for q in a['associations']} for a in A}
inview = [(g['timestamp_ns'], o['gt_id']) for g in G for o in g['objects'] if o['in_view']]
print('30 snapshots: in view', len(inview), 'without a box', sum(i not in labels[t] for t, i in inview))
w, wo = [], []
for r in R:
    for m in r['matches']:
        if m['group'] == 'in_view':
            (w if m['gt_id'] in labels[r['timestamp_ns']] else wo).append(m['error_m'])
for k, v in (('with box', w), ('without box', wo)):
    print('output', k, len(v), 'pos mean %.3f median %.3f' % (np.mean(v), np.median(v)))

pose = {p['timestamp_ns']: (p['position_m'][0], p['position_m'][1], 2 * math.atan2(p['orientation_xyzw'][2], p['orientation_xyzw'][3])) for p in P}
S0 = {o['gt_id']: o for o in G[0]['objects'] if o['class'] not in ('person', 'drum')}
off = []
for d, a in zip(D, A):
    Rcw, tcw = cam.cam_from_world(pose[d['timestamp_ns']])
    for q in a['associations']:
        o = S0.get(q['gt_id'])
        if not o: continue
        b = d['detections'][q['detection_index']]['bbox']; s = o['size_m']
        ring, h = solve.ring_of(o['class'], [o['x'], o['y'], o['yaw'], max(s[:2]), min(s[:2]), s[2]])
        p = cam.project_prism(Rcw, tcw, ring, h)[0]
        if np.isnan(p[0]) or p[0] < 3 or p[1] < 3 or p[2] > 636 or p[3] > 356: continue
        bw, bh = p[2] - p[0], p[3] - p[1]
        off.append([(b[0] - p[0]) / bw, (b[1] - p[1]) / bh, (b[2] - p[2]) / bw, (b[3] - p[3]) / bh])
off = np.array(off)
print('detected minus projected true box, share of size, occlusion NOT removed; n', len(off))
print(' median (xmin ymin xmax ymax)', np.median(off, 0).round(3), 'IQR', (np.percentile(off, 75, 0) - np.percentile(off, 25, 0)).round(3))

print('--- speeds')
pp = [(g['timestamp_ns'] / 1e9, next(o for o in g['objects'] if o['class'] == 'person')) for g in G]
v = [math.hypot(b[1]['x'] - a[1]['x'], b[1]['y'] - a[1]['y']) / (b[0] - a[0]) for a, b in zip(pp, pp[1:])]
r = [math.dist(a['position_m'][:2], b['position_m'][:2]) / ((b['timestamp_ns'] - a['timestamp_ns']) / 1e9) for a, b in zip(P, P[1:])]
print('person mean %.2f max %.2f m/s; robot mean %.2f max %.2f m/s' % (np.mean(v), max(v), np.mean(r), max(r)))
