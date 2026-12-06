from common import *
import gzip
rows = [json.loads(l) for l in gzip.open('../trace.jsonl.gz', 'rt')]
steps = [r for r in rows if r['type'] == 'step']
n = bad = 0; ex = []
for s in steps:
    pose = tuple(s['pose']); Rcw, tcw = cam.cam_from_world(pose)
    for k in s['tracks']:
        if k['cls'] == 'person': continue
        ring, h = B.ring_of(k['cls'], k['p']); a = cam.project_prism(Rcw, tcw, ring, h)[0]; t = brute_box(cam, pose, ring, h, 40)
        if t is None and np.isnan(a[0]): continue
        n += 1
        if t is None or np.isnan(a[0]) or np.abs(a-t).max() > 4: bad += 1; ex.append((s['t'], k['id'], np.round(a, 1), t))
print('session_a: fitted track states x step poses with a visible prediction:', n, '; project_prism off by > 4 px:', bad, ex[:3])
# static boxes at the bottom border
W, H = cam.W, cam.H
st = [d for f in dets for d in f['detections'] if d['class'] != 'person']
print('static boxes', len(st), 'ymax>=H-2:', sum(d['bbox'][3] >= H-2 for d in st), 'xmin<=1:', sum(d['bbox'][0] <= 1 for d in st), 'xmax>=W-2:', sum(d['bbox'][2] >= W-2 for d in st), 'ymin<=1:', sum(d['bbox'][1] <= 1 for d in st))
