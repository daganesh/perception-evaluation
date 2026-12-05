from common import *
rng = np.random.default_rng(2)
for label, hmax, smax in (('class-sized (h<=1.3, sides<=1.5)', 1.3, 1.5), ('anything inside the fit bounds (h, sides <= 2.5)', 2.5, 2.5)):
    for lo, hi in ((0.3, 1.5), (1.5, 3.0), (3.0, 12.0)):
        m = small = 0; worst = 0; ex = None
        for i in range(400):
            r = rng.uniform(lo, hi); be = rng.uniform(-0.8, 0.8)
            p = [1.26+r*math.cos(be), r*math.sin(be), rng.uniform(0, math.pi), rng.uniform(0.4, smax), rng.uniform(0.4, smax), rng.uniform(0.25, hmax)]
            ring, h = B.ring_of('pallet', p); Rcw, tcw = cam.cam_from_world((0., 0., 0.))
            a = cam.project_prism(Rcw, tcw, ring, h)[0]; t = brute_box(cam, (0., 0., 0.), ring, h, 160)
            if t is None: continue
            m += 1
            inward = 999 if np.isnan(a[0]) else max(a[0]-t[0], a[1]-t[1], t[2]-a[2], t[3]-a[3])
            if inward > 4:
                small += 1
                if inward > worst: worst, ex = inward, (np.round(p, 2).tolist(), np.round(a, 0).tolist(), np.round(t, 0).tolist())
        print(f'{label}, {lo}-{hi} m: box misses visible surface by > 4 px in {small}/{m}', ex or '')
