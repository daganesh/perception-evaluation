import gzip, json, numpy as np, sys
from collections import Counter, defaultdict
rows = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]
steps = [r for r in rows if r['type'] == 'step']
print(rows[-1])
fits = [(s['t'], f) for s in steps for f in s['fits']]
print('steps', len(steps), 'fits', len(fits), 'starts', sum(len(f['starts']) for _, f in fits))
print('failed starts (exception swallowed):', sum(not st['ok'] for _, f in fits for st in f['starts']))
print('chosen None:', sum(f['chosen'] is None for _, f in fits))
print('max n_obs', max(f['n_obs'] for _, f in fits), 'max hits', max(f['hits'] for _, f in fits))
k = Counter(); ch = Counter(); nf = Counter()
for _, f in fits:
    for i, st in enumerate(f['starts']):
        k[st['kind']] += 1
        if st['ok'] and st['nfev'] >= 40: nf[st['kind']] += 1
    if f['chosen'] is not None: ch[f['starts'][f['chosen']]['kind']] += 1
print('starts by kind', dict(k)); print('chosen by kind', dict(ch)); print('hit max_nfev by kind', dict(nf))
# quarter_swap: does it land on the same geometry as current?
same = tot = 0; dc = []
late = Counter()
for _, f in fits:
    cur = f['starts'][0]
    for st in f['starts']:
        if st['kind'] == 'quarter_swap' and st['ok'] and cur['ok']:
            tot += 1; dc.append(st['cost']-cur['cost'])
            a, b = np.array(cur['x']), np.array(st['x'])
            if abs(a[0]-b[0]) < 0.01 and abs(a[1]-b[1]) < 0.01 and abs(a[3]-b[4]) < 0.01 and abs(a[4]-b[3]) < 0.01: same += 1
    # lower-cost alternatives refused by the margin
    if f['hits'] > 6 and cur['ok']:
        alt = min((st['cost'] for st in f['starts'][1:] if st['ok']), default=None)
        if alt is not None:
            late['fits with alternatives'] += 1
            if alt < cur['cost'] - 1e-6: late['alt lower'] += 1
            if alt < cur['cost'] - 1.0: late['alt lower by margin (switch)'] += 1
print('quarter_swap same geometry as current:', same, 'of', tot, 'cost diff median', np.median(dc))
print(dict(late))
# tracks
ids = set(); born = {}
for s in steps:
    for b in s['births']: ids.add(b[0])
print('tracks born', Counter(i.rsplit('_', 1)[0] for i in ids), 'merges', sum(len(s['merges']) for s in steps), 'dropped', sum(len(s['dropped']) for s in steps), 'doubles', sum(len(s['doubles']) for s in steps))
print('final tracks', Counter(k['cls'] for k in steps[-1]['tracks']), 'unconfirmed', [k['id'] for k in steps[-1]['tracks'] if not k['confirmed']])
print('merges', [(s['t'], s['merges']) for s in steps if s['merges']])
print('person assoc groups', Counter(e['group'] for s in steps for e in s['person_assoc']), 'stale pairs', [(s['t'], e['pairs']) for s in steps for e in s['person_assoc'] if e['group'] == 'stale' and e['pairs']])
print('return_pending steps', sum(any(k.get('return_pending') for k in s['tracks']) for s in steps))
ms = np.array([s['ms'] for s in steps]); print('step ms mean/max', ms.mean().round(1), ms.max().round(1), 'total s', ms.sum()/1e3)
# static fits with a NaN prediction of the final geometry? yaw magnitudes
yaws = [abs(k['p'][2]) for k in steps[-1]['tracks'] if k['cls'] not in ('person', 'drum')]
print('final |yaw| param max', max(yaws))
