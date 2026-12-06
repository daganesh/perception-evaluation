from common import *
wm = B.WorldModel(cam)
A = {a['timestamp_ns']: {x['detection_index']: x['gt_id'] for x in a['associations']} for a in assoc}
G = {g['timestamp_ns']: next(o for o in g['objects'] if o['gt_id'] == 'worker_1') for g in gt}
# the worker walks a straight line at constant speed between turns: interpolate GT (2 Hz) to every image, excluding spans with a turn
ts = sorted(G); rows = []
def gt_at(t):
    i = np.searchsorted(ts, t)
    if i == 0 or i >= len(ts): return None
    a, b = G[ts[i-1]], G[ts[i]]
    if i >= 2 and i+1 < len(ts):   # skip intervals next to a reversal
        v0 = G[ts[i-1]]['y']-G[ts[i-2]]['y']; v1 = b['y']-a['y']; v2 = G[ts[i+1]]['y']-b['y']
        if v0*v1 <= 0 or v1*v2 <= 0 or abs(v1-v0) > 0.05 or abs(v2-v1) > 0.05: return None
    else: return None
    f = (t-ts[i-1])/(ts[i]-ts[i-1]); return np.array([a['x']+f*(b['x']-a['x']), a['y']+f*(b['y']-a['y'])])
for f in dets:
    t = f['timestamp_ns']; pose = poses[t]; g = gt_at(t) if t not in G else np.array([G[t]['x'], G[t]['y']])
    if g is None: continue
    for i, d in enumerate(f['detections']):
        if A[t].get(i) != 'worker_1': continue
        b = np.array(d['bbox'], float)
        if b[3] >= cam.H-3: continue
        cam_xy = np.array(B.StaticTrack._cam_xy(type('o', (), {'cam': cam})(), pose))
        tr = np.linalg.norm(g-cam_xy)
        out = []
        for k in (0.0, 0.03, 0.055, 0.08):
            bb = b.copy(); bb[3] = b[3] + k/(1-k)*(b[3]-b[1])   # undo a bottom shrink of share k
            bb[3] = min(bb[3], cam.H-4); m = wm.person_meas(pose, bb)
            out.append(np.linalg.norm(m[0]-cam_xy)-tr)
            if k == 0: e0 = np.linalg.norm(m[0]-g); u = (g-cam_xy)/tr; lat0 = (m[0]-g) @ np.array([-u[1], u[0]])
        # true feet/head rows for reference: project GT floor point and head (1.75 m)
        _, vfeet = cam.project_point(pose, [g[0], g[1], 0]); _, vhead = cam.project_point(pose, [g[0], g[1], 1.75])
        rows.append((t, tr, *out, e0, lat0, b[3]-vfeet, b[1]-vhead, b[3]-b[1], vfeet-vhead, int(b[0] <= 2 or b[2] >= cam.W-3)))
R = np.array(rows); print('worker boxes with feet in the image and GT available:', len(R), '(side-cut %d)' % R[:, -1].sum())
for j, k in enumerate((0.0, 0.03, 0.055, 0.08)): print(f'  range error (measured - true), bottom edge moved down by share {k}: mean {R[:, 2+j].mean():+.3f} m, median {np.median(R[:, 2+j]):+.3f}, rms {np.sqrt((R[:, 2+j]**2).mean()):.3f}')
print('  position error of the raw measurement: mean %.3f m; lateral mean %+.3f' % (R[:, 6].mean(), R[:, 7].mean()))
print('  box bottom - projected feet row: mean %+.1f px (%.3f of true height); box top - projected head row: mean %+.1f px' % (R[:, 8].mean(), (R[:, 8]/R[:, 11]).mean(), R[:, 9].mean()))
print('  range bins:', [(round(lo, 1), round(R[(R[:, 1] >= lo) & (R[:, 1] < lo+2), 2].mean(), 3), int(((R[:, 1] >= lo) & (R[:, 1] < lo+2)).sum())) for lo in (2, 4, 6, 8)])
