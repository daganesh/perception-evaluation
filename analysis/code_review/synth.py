from common import *
rng = np.random.default_rng(0)
# --- T1: see t1_big.py for the random comparison (fine sampling) ---------------------
# one oversized prism (inside the fit bounds) 1.6 m in front of the camera
p = [2.86, -0.02, 3.09, 1.95, 1.35, 2.08]; ring, h = B.ring_of('pallet', p); Rcw, tcw = cam.cam_from_world((0., 0., 0.))
print('T1 minimal:', np.round(cam.project_prism(Rcw, tcw, ring, h)[0], 1), 'true', np.round(brute_box(cam, (0., 0., 0.), ring, h, 160), 1))

# --- T2 person process noise depends on how the interval is cut ------------------------
cfg = dict(B.CFG)
def P_after(steps, T=1.0):
    k = B.PersonTrack('p', cam, cfg, np.array([0., 0.]), np.eye(2)*0.01, 0); k.P = np.diag([0.01, 0.01, 0.01, 0.01])
    for i in range(1, steps+1): k.advance(int(i*T/steps*1e9))
    return np.diag(k.P)
for s in (1, 3, 10, 30): print('T2 P diag after 1 s in %2d steps:' % s, np.round(P_after(s), 4))

# --- T3 stale person: gate centre keeps moving at the last velocity ---------------------
k = B.PersonTrack('p', cam, cfg, np.array([5., 0.]), np.eye(2)*0.02, 0)
t = 0
for i in range(1, 21):   # walk +y at 1.2 m/s, seen for 2 s
    t = int(i*0.1e9); k.advance(t); k.update(np.array([5., 0.12*i]), np.eye(2)*0.02, t)
print('T3 at last sighting x=', np.round(k.x, 2))
for T in (1, 2, 3, 5, 8, 12, 20, 40):
    kk = B.PersonTrack('p', cam, cfg, np.array([5., 0.]), np.eye(2)*0.02, 0)
    kk.__dict__.update({a: (v.copy() if isinstance(v, np.ndarray) else v) for a, v in k.__dict__.items()})
    tt = t
    for i in range(int(T*10)): tt += int(0.1e9); kk.advance(tt)
    z = k.last_xy   # the person comes back exactly where they were last seen
    v = z - kk.x[:2]; Sm = kk.P[:2, :2] + np.eye(2)*0.02 + np.eye(2)*cfg['person_slack']**2
    d2 = float(v @ np.linalg.solve(Sm, v)); rep, rad = kk.report_xy(tt)
    print(f'T3 out of sight {T:2d} s: filter x-y drift {np.linalg.norm(kk.x[:2]-k.last_xy):5.1f} m, reported drift {np.linalg.norm(rep-k.last_xy):4.2f} m, radius {rad:5.2f}; return at the same spot: d2={d2:6.1f} -> {"accepted" if d2 < cfg["person_chi2"] else "REJECTED (new track)"}')

# --- T4 baseline pose_at reads the next pose --------------------------------------------
import tempfile, os, shutil
def run_with(poses_rows, dets_rows, ev):
    d = tempfile.mkdtemp()
    shutil.copy(INP+'/calibration.json', d)
    open(d+'/robot_poses.jsonl', 'w').write(''.join(json.dumps(p)+'\n' for p in poses_rows))
    open(d+'/detections.jsonl', 'w').write(''.join(json.dumps(p)+'\n' for p in dets_rows))
    json.dump({'timestamps_ns': ev}, open(d+'/evaluation_timestamps.json', 'w'))
    out, _ = B.run(d); shutil.rmtree(d); return out
P = [json.loads(l) for l in open(INP+'/robot_poses.jsonl')]
D = dets[:6]; tend = D[-1]['timestamp_ns']
te = D[3]['timestamp_ns']
# poses at 30 Hz but none exactly at te; the later poses are altered in the second run only
Pa = [p for p in P if p['timestamp_ns'] <= tend and p['timestamp_ns'] != te]
Pb = [dict(p, position_m=[p['position_m'][0]+(1.0 if p['timestamp_ns'] > te else 0), p['position_m'][1], 0.0]) for p in Pa]
a = run_with(Pa, D, [te]); b = run_with(Pb, D, [te])
print('T4 baseline snapshot at t changes when only poses AFTER t change:', a != b, '| first object x:', a[0]['objects'][0]['x'], 'vs', b[0]['objects'][0]['x'])
sys.path.insert(0, REPO+'/solver')
from worldmodel import settings as sm; from worldmodel.runner import run as run_new
def run_new_with(poses_rows, dets_rows, ev):
    d = tempfile.mkdtemp(); shutil.copy(INP+'/calibration.json', d)
    open(d+'/robot_poses.jsonl', 'w').write(''.join(json.dumps(p)+'\n' for p in poses_rows))
    open(d+'/detections.jsonl', 'w').write(''.join(json.dumps(p)+'\n' for p in dets_rows))
    json.dump({'timestamps_ns': ev}, open(d+'/evaluation_timestamps.json', 'w'))
    out, _ = run_new(d, sm.load()); shutil.rmtree(d); return out
print('T4 solver/ (zero-order hold) changes:', run_new_with(Pa, D, [te]) != run_new_with(Pb, D, [te]))
