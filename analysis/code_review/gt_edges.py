"""Detector edge model against ground truth: project every true static prism and compare with its detection box."""
from common import *
objs = {}
for g in gt:
    for o in g['objects']: objs[o['gt_id']] = o
rows = []
for f, a in zip(dets, assoc):
    t = f['timestamp_ns']; pose = poses[t]
    assert a['timestamp_ns'] == t
    for x in a['associations']:
        if x['gt_id'] is None: continue
        o = objs[x['gt_id']]; d = f['detections'][x['detection_index']]
        if o['class'] == 'person': continue
        sx, sy, h = o['size_m']
        ring = None
        cands = {}
        for name, (l, w, yaw) in {'A': (sx, sy, o['yaw']), 'B': (sy, sx, o['yaw']), 'L': (max(sx, sy), min(sx, sy), o['yaw'])}.items():
            if o['class'] == 'drum':
                r, hh = B.ring_of('drum', [o['x'], o['y'], sx, h])
            else:
                r, hh = B.ring_of(o['class'], [o['x'], o['y'], yaw, l, w, h])
            Rcw, tcw = cam.cam_from_world(pose)
            cands[name] = (cam.project_prism(Rcw, tcw, r, hh)[0], brute_box(cam, pose, r, hh, 40))
        rows.append((o['gt_id'], o['class'], t, np.array(d['bbox'], float), cands, d['confidence']))
import pickle; pickle.dump(rows, open('../gt_rows.pkl', 'wb'))
print(len(rows))
for name in 'ABL':
    D = np.array([r[3]-r[4][name][0] for r in rows if r[4][name][0] is not None and not np.isnan(r[4][name][0][0])])
    print(name, 'median |det - proj| per edge', np.round(np.nanmedian(np.abs(D), 0), 2))
