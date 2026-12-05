from common import *
import gzip, tempfile, shutil
rows = [json.loads(l) for l in gzip.open('../trace.jsonl.gz', 'rt')]
steps = [r for r in rows if r['type'] == 'step']
fits = [f for s in steps for f in s['fits']]
# 1 order dependence of the margin rule; 2 unconverged chosen
od = unconv = 0
for f in fits:
    c = f['starts'][f['chosen']]
    unconv += c['nfev'] >= 40
    if f['hits'] > 6:
        costs = [st['cost'] for st in f['starts']]
        if min(costs) < c['cost'] - 1e-4 and min(costs) < costs[0] - 1.0: od += 1
print('fits', len(fits), '| chosen solution stopped at max_nfev:', unconv, '| a start beat the incumbent by the margin yet a costlier one was kept (order dependence):', od)
# 4 thinning indices
badthin = 0
for n in range(301, 3000):
    keep = 100; old = np.linspace(0, n-keep-1, 200).astype(int)
    idx = list(old)+list(range(n-keep, n))
    if len(set(idx)) != 300 or idx != sorted(idx) or idx[0] != 0: badthin += 1
print('thinning: lengths 301..2999 with duplicate / unsorted / missing-first indices:', badthin)
# 7 output semantics
sub = [json.loads(l) for l in open('../sub.jsonl')]
dts = {f['timestamp_ns'] for f in dets}
print('snapshots', len(sub), '| last_seen > t:', sum(o['last_seen_timestamp_ns'] > s['timestamp_ns'] for s in sub for o in s['objects']),
      '| observed != (last_seen == t):', sum((o['status'] == 'observed') != (o['last_seen_timestamp_ns'] == s['timestamp_ns']) for s in sub for o in s['objects']),
      '| yaw outside [-pi/2, pi/2]:', sum(o['yaw'] is not None and abs(o['yaw']) > math.pi/2+1e-4 for s in sub for o in s['objects']),
      '| static without yaw:', sum(o['yaw'] is None and o['class'] in ('pallet', 'container', 'case') for s in sub for o in s['objects']),
      '| drum/person with yaw:', sum(o['yaw'] is not None and o['class'] in ('drum', 'person') for s in sub for o in s['objects']),
      '| duplicate ids:', sum(len({o['object_id'] for o in s['objects']}) != len(s['objects']) for s in sub))
# 8 causality: baseline on a prefix
def run_prefix(nframes):
    d = tempfile.mkdtemp(); shutil.copy(INP+'/calibration.json', d); D = dets[:nframes]; end = D[-1]['timestamp_ns']
    open(d+'/detections.jsonl', 'w').write(''.join(json.dumps(p)+'\n' for p in D))
    open(d+'/robot_poses.jsonl', 'w').write(''.join(l for l in open(INP+'/robot_poses.jsonl') if json.loads(l)['timestamp_ns'] <= end))
    ev = [t for t in json.load(open(INP+'/evaluation_timestamps.json'))['timestamps_ns'] if t <= end]
    json.dump({'timestamps_ns': ev}, open(d+'/evaluation_timestamps.json', 'w'))
    out, _ = B.run(d); shutil.rmtree(d); return out
full = [json.loads(l) for l in open('../base.jsonl')]
pre = run_prefix(41)
print('causality: baseline on the first 41 images gives', len(pre), 'snapshots; identical to the full run:', pre == full[:len(pre)])
# 10 yaw coverage ceiling
S = json.load(open('../res/summary.json')); bc = S['detection']['by_class']
asked = sum(bc[c]['found'] for c in ('pallet', 'container', 'case')); allm = S['detection']['in_view']['found']
print('yaw coverage reported', round(S['localization']['yaw']['coverage'], 4), '= matched pallet+container+case / all matched in view =', asked, '/', allm, '=', round(asked/allm, 4))
# GT consistency: eligibility observed <=> a box associated in that image
A = {a['timestamp_ns']: {x['gt_id'] for x in a['associations']} for a in assoc}
bad = sum((o['eligibility'] == 'observed') != (o['gt_id'] in A[g['timestamp_ns']]) for g in gt for o in g['objects'])
first = {}
for a in assoc:
    for x in a['associations']:
        if x['gt_id']: first.setdefault(x['gt_id'], a['timestamp_ns'])
bad2 = sum(o['first_observable_timestamp_ns'] != first.get(o['gt_id']) for g in gt for o in g['objects'] if o['eligibility'] != 'never_observable')
print('ground truth: eligibility vs detection_associations mismatches:', bad, '| first_observable mismatches:', bad2)
# scorer unit checks
sys.path.insert(0, REPO+'/tools'); import evaluate_submission as ev, wm_frames as wf
P = [{'class': 'pallet', 'x': 0.0, 'y': 0}, {'class': 'pallet', 'x': 0.9, 'y': 0}]; T = [{'class': 'pallet', 'x': 0.8, 'y': 0}, {'class': 'pallet', 'x': 1.7, 'y': 0}]
print('scorer match (max pairs first):', ev.match(P, T, [1.0, 1.0]), '| wrap pi/2:', round(wf.wrap_angle(1.5, math.pi/2), 3), '| world_to_robot:', np.round(wf.world_to_robot(1, 2, 0.3, (1, 1, math.pi/2)), 3))
for q in ((0, 0, math.sin(0.4), math.cos(0.4)), (0, 0, math.sin(2.0), math.cos(2.0)), (0, 0, -math.sin(0.4), -math.cos(0.4))):
    print('   yaw from quaternion: solver', round(2*math.atan2(q[2], q[3]), 4), 'scorer', round(wf.quat_yaw(*q), 4), 'same direction:', abs(math.remainder(2*math.atan2(q[2], q[3])-wf.quat_yaw(*q), 2*math.pi)) < 1e-9)
