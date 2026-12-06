import pickle, numpy as np
from collections import defaultdict
rows = pickle.load(open('../gt_rows.pkl','rb'))
W,H=640,360
per = defaultdict(lambda: defaultdict(list))
for gid, cls, t, box, c, conf in rows:
    for n in 'AL':
        if c[n][1] is not None: per[gid][n].append(np.abs(box-c[n][1]).sum())
print('object: mean sum|err| px with size in model order (A) vs longer side along yaw (L)')
best = {}
for gid, d in sorted(per.items()):
    a, l = np.mean(d['A']), np.mean(d['L']); best[gid] = 'A' if a <= l else 'L'
    if abs(a-l) > 0.5: print(f'  {gid:10s} n={len(d["A"]):3d} A={a:6.1f} L={l:6.1f}')
# edge bias using L (documented meaning of yaw) -- brute-force true visible box
def stats(sel, label, key=1):
    E = []
    for gid, cls, t, box, c, conf in rows:
        tb = c['L'][key]
        if tb is None or np.isnan(tb[0]) or not sel(box, tb, cls): continue
        w, h = tb[2]-tb[0]+1, tb[3]-tb[1]+1
        E.append((box-tb)/np.array([w, h, w, h]))
    E = np.array(E)
    print(f'{label:46s} n={len(E):4d} median rel err xmin,ymin,xmax,ymax', np.round(np.median(E, 0), 3), 'mean', np.round(E.mean(0), 3))
inside = lambda b, tb, c: tb[0] > 5 and tb[1] > 5 and tb[2] < W-6 and tb[3] < H-6
stats(inside, 'uncut (true box clear of border)')
for cls in ('pallet', 'container', 'drum', 'case'):
    stats(lambda b, tb, c, cls=cls: inside(b, tb, c) and c == cls, '  uncut '+cls)
stats(lambda b, tb, c: tb[3] >= H-2, 'true bottom at image border')
stats(lambda b, tb, c: tb[0] <= 1, 'true left at image border')
stats(lambda b, tb, c: tb[2] >= W-2, 'true right at image border')
# what does the detection ymax look like when the true bottom is cut
ys = [box[3] for gid, cls, t, box, c, conf in rows if c['L'][1] is not None and c['L'][1][3] >= H-2]
print('det ymax when true bottom cut:', np.unique(ys, return_counts=True))
# project_prism vs brute force on GT prisms
D = [(gid, t, c['L'][0], c['L'][1]) for gid, cls, t, box, c, conf in rows if c['L'][1] is not None]
bad = [(g, t, np.round(a, 1), np.round(b, 1)) for g, t, a, b in D if np.isnan(a[0]) or np.abs(a-b).max() > 3]
print('project_prism vs brute > 3px:', len(bad), 'of', len(D)); print(bad[:8])
