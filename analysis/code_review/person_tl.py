from common import *
import gzip
rows = [json.loads(l) for l in gzip.open('../trace.jsonl.gz', 'rt')]
steps = [r for r in rows if r['type'] == 'step']
A = {a['timestamp_ns']: {x['detection_index']: x['gt_id'] for x in a['associations']} for a in assoc}
print('person boxes per frame (W=worker box, F=false person box, .=none); births marked')
line = ''
for s, f in zip(steps, dets):
    idx = [i for i, d in enumerate(f['detections']) if d['class'] == 'person']
    c = ''.join('W' if A[s['t']][i] == 'worker_1' else 'F' for i in idx) or '.'
    line += c if len(c) == 1 else '['+c+']'
print(line)
# map trace det index -> original det index (solver filters classes; all known here)
for s, f in zip(steps, dets):
    pb = [(tid, i) for tid, i in s['births'] if tid.startswith('person')]
    pt = [k for k in s['tracks'] if k['cls'] == 'person']
    ev = []
    for tid, i in pb: ev.append(f"birth {tid} from {'worker' if A[s['t']][i]=='worker_1' else 'FALSE'} box conf {f['detections'][i]['confidence']:.2f} bbox {f['detections'][i]['bbox']}")
    for e in s['person_assoc']:
        if e['group'] == 'stale': ev.append(f"stale group tracks {e['tracks']} dets {e['dets']} cost {e['cost']} pairs {e['pairs']}")
    for m in s['merges']: 
        if m[0].startswith('person'): ev.append(f'merge {m}')
    for d in s['dropped']:
        if d.startswith('person'): ev.append(f'drop {d}')
    if ev: print(f"t={s['t']/1e9:5.1f}", '; '.join(ev), '| tracks', [(k['id'], k['hits'], round((s['t']-k['last_seen'])/1e9, 1)) for k in pt])
# worker ground truth
for g in gt:
    for o in g['objects']:
        if o['gt_id'] == 'worker_1': print(f"  gt t={g['timestamp_ns']/1e9:4.1f} xy=({o['x']:.2f},{o['y']:.2f}) {o['eligibility']:10s} in_view={o['in_view']}", end='\n' if g['timestamp_ns'] % 2e9 < 5e8 else '')
