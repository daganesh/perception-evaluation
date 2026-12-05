import gzip, json, numpy as np, sys
rows = [json.loads(l) for l in gzip.open('../trace.jsonl.gz', 'rt')]
steps = [r for r in rows if r['type'] == 'step']
# find the container track nearest row_5 (-12.7, 24.0)
fin = steps[-1]['tracks']
tid = min((k for k in fin if k['cls'] == 'container'), key=lambda k: np.hypot(k['p'][0]+12.7, k['p'][1]-24.0))['id']
print(tid, [k for k in fin if k['id'] == tid])
for s in steps:
    for f in s['fits']:
        if f['id'] != tid: continue
        cur = f['starts'][0]
        alts = ' '.join(f"{st['kind'][:7]}:{st['cost']:.2f}(yaw{st['x'][2]:+.2f},l{st['x'][3]:.2f},w{st['x'][4]:.2f},n{st['nfev']})" for st in f['starts'][1:])
        if f['hits'] % 6 == 0 or f['chosen'] != 0:
            print(f"t={s['t']/1e9:5.1f} hits={f['hits']:3d} chosen={f['starts'][f['chosen']]['kind']:8s} cur:{cur['cost']:.2f}(x{cur['x'][0]:.2f},y{cur['x'][1]:.2f},yaw{cur['x'][2]:+.2f},l{cur['x'][3]:.2f},w{cur['x'][4]:.2f},h{cur['x'][5]:.2f}) | {alts}")
