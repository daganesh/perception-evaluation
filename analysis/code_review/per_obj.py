import json, sys, numpy as np
from collections import defaultdict
d = [json.loads(l) for l in open(sys.argv[1]+'/per_timestamp.jsonl')]
e = defaultdict(list)
for r in d:
    for m in r['matches']: e[m['gt_id']].append((m['group'], m['error_m'], m['yaw_error_rad'], m['dx_m'], m['dy_m']))
print('gt_id       n_in  err_in  dx_in  dy_in  yaw_in | n_out err_out yaw_out')
for g, v in sorted(e.items()):
    i = [x for x in v if x[0] == 'in_view']; o = [x for x in v if x[0] != 'in_view']
    f = lambda xs, k: ('%6.3f' % np.mean([x[k] for x in xs if x[k] is not None])) if [x for x in xs if x[k] is not None] else '   n/a'
    print(f'{g:10s} {len(i):4d} {f(i,1)} {f(i,3)} {f(i,4)} {f(i,2)} | {len(o):4d} {f(o,1)} {f(o,2)}')
print('unmatched', [(r['timestamp_ns'], u) for r in d for u in r['unmatched_predictions']][:5])
print('missing', [(r['timestamp_ns'], u['gt_id']) for r in d for u in r['missing']])
