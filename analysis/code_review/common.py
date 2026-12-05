import json, math, sys, importlib.util
import numpy as np
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[2])
def load_baseline():
    spec = importlib.util.spec_from_file_location('baseline_solve', REPO+'/baseline/solve.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
B = load_baseline()
INP = REPO+'/session_a/input'
cal = json.load(open(INP+'/calibration.json')); cam = B.Camera(cal)
poses = {}
for l in open(INP+'/robot_poses.jsonl'):
    p = json.loads(l); q = p['orientation_xyzw']
    poses[p['timestamp_ns']] = (p['position_m'][0], p['position_m'][1], 2*math.atan2(q[2], q[3]))
dets = [json.loads(l) for l in open(INP+'/detections.jsonl')]
gt = [json.loads(l) for l in open(REPO+'/session_a/ground_truth/ground_truth.jsonl')]
assoc = [json.loads(l) for l in open(REPO+'/session_a/ground_truth/detection_associations.jsonl')]
def brute_box(cam, pose, ring, h, n=80):
    """bbox of the visible (in front of NEAR, inside the image) part of the prism surface, by dense sampling."""
    Rcw, tcw = cam.cam_from_world(pose); R, t = Rcw[0], tcw[0]
    pts = []
    m = len(ring); s = np.linspace(0, 1, n)
    for i in range(m):   # side faces
        a, b = ring[i], ring[(i+1) % m]
        xy = a[None]+s[:, None]*(b-a)[None]
        for z in s*h:
            pts.append(np.c_[xy, np.full(n, z)])
    if m == 4:           # top and bottom faces
        a, b, c, d = ring
        uu, vv = np.meshgrid(s, s)
        xy = (a[None, None]+uu[..., None]*(b-a)+vv[..., None]*(d-a)).reshape(-1, 2)
    else:
        ctr = ring.mean(0); xy = np.concatenate([ctr+k*(ring-ctr) for k in s])
    for z in (0, h):
        pts.append(np.c_[xy, np.full(len(xy), z)])
    P = np.concatenate(pts) @ R.T + t
    P = P[P[:, 2] > B.NEAR]
    if not len(P): return None
    u = cam.fx*P[:, 0]/P[:, 2]+cam.cx; v = cam.fy*P[:, 1]/P[:, 2]+cam.cy
    k = (u >= 0) & (u <= cam.W-1) & (v >= 0) & (v <= cam.H-1)
    if not k.any(): return None
    return np.array([u[k].min(), v[k].min(), u[k].max(), v[k].max()])
