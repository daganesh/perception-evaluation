from common import *
import pickle
from collections import defaultdict
objs = {}
for g in gt:
    for o in g['objects']: objs.setdefault(o['gt_id'], o)
print('GT objects:')
for k, o in sorted(objs.items()):
    s = o['size_m']; r = max(s[:2])/min(s[:2])
    sym = o['yaw_symmetry_rad']
    flag = ''
    if o['class'] not in ('drum', 'person'):
        exp = math.pi/2 if r <= 1.10+1e-9 else math.pi
        if abs(exp-sym) > 1e-6: flag = '  <-- symmetry inconsistent with 10% rule'
    print(f"  {k:10s} {o['class']:9s} xy=({o['x']:6.1f},{o['y']:6.1f}) yaw={o['yaw']:+.3f} sym={sym if sym is None else round(sym,3)} size={s} ratio={r:.3f}{flag}")
rows = pickle.load(open('../gt_rows.pkl', 'rb'))
W, H = 640, 360
# per-edge shrink of uncut pallets other than row_6 (true box from brute force)
E = []
for gid, cls, t, box, c, conf in rows:
    tb = c['L'][1]
    if cls != 'pallet' or gid == 'row_6' or tb is None or not (tb[0] > 5 and tb[1] > 5 and tb[2] < W-6 and tb[3] < H-6): continue
    w, h = tb[2]-tb[0], tb[3]-tb[1]; E.append((box-tb)/np.array([w, h, w, h]))
sh = np.median(E, 0); print('pallet edge shrink (others):', sh.round(3))
d = defaultdict(list)
for gid, cls, t, box, c, conf in rows:
    if gid != 'row_6': continue
    for n in 'AL':
        tb = c[n][1]
        if tb is None or not (tb[0] > 5 and tb[1] > 5 and tb[2] < W-6 and tb[3] < H-6): continue
        w, h = tb[2]-tb[0], tb[3]-tb[1]
        d[n].append((t, box-(tb+sh*np.array([w, h, w, h]))))
ta = {t for t, _ in d['A']} & {t for t, _ in d['L']}
A = np.array([e for t, e in d['A'] if t in ta]); L = np.array([e for t, e in d['L'] if t in ta])
print('row_6 uncut frames', len(A))
print(' model order (A): mean err per edge', A.mean(0).round(2), 'mean|err|', np.abs(A).mean(0).round(2))
print(' long along yaw (L): mean err per edge', L.mean(0).round(2), 'mean|err|', np.abs(L).mean(0).round(2))
wA = A[:, 2]-A[:, 0]; wL = L[:, 2]-L[:, 0]
print(' width error (det - pred) px: A mean %.2f +- %.2f, L mean %.2f +- %.2f' % (wA.mean(), wA.std()/np.sqrt(len(wA)), wL.mean(), wL.std()/np.sqrt(len(wL))))
diff = np.abs(A).sum(1)-np.abs(L).sum(1); print(' paired sum|err| A-L: mean %.2f, se %.2f, t=%.1f' % (diff.mean(), diff.std()/np.sqrt(len(diff)), diff.mean()/(diff.std()/np.sqrt(len(diff)))))
