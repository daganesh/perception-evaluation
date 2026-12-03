"""Baseline output checked at all 151 images. usage: allframes.py OUT
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,json,math,os,shutil,collections
S=sys.argv[1]; sys.path[:0]=['baseline','tools']; import solve
from evaluate_submission import match
L=lambda p:[json.loads(l) for l in open(p)]
D=L('session_a/input/detections.jsonl'); A=L('session_a/ground_truth/detection_associations.jsonl'); G=L('session_a/ground_truth/ground_truth.jsonl')
d=S+'/allframes'; os.makedirs(d,exist_ok=True)
for f in ('calibration.json','robot_poses.jsonl','detections.jsonl'): shutil.copy('session_a/input/'+f,d)
json.dump({'timestamps_ns':[x['timestamp_ns'] for x in D]},open(d+'/evaluation_timestamps.json','w'))
out,_=solve.run(d)
P={p['timestamp_ns']:(p['position_m'][0],p['position_m'][1],2*math.atan2(p['orientation_xyzw'][2],p['orientation_xyzw'][3])) for p in L('session_a/input/robot_poses.jsonl')}
static={o['gt_id']:o for g in G for o in g['objects'] if not o['moving']}
seen={}; fp=collections.defaultdict(list); miss=collections.defaultdict(list); extra=[]; nop=[]; due_n=0
for det,a,o in zip(D,A,out):
    t=det['timestamp_ns']; x0,y0,yw=P[t]; c,s=math.cos(yw),math.sin(yw)
    for q in a['associations']:
        if q['gt_id']: seen.setdefault(q['gt_id'],t)
    due=[static[k] for k in seen if k in static]; due_n+=len(due)
    pred=[{**p,'x':x0+c*p['x']-s*p['y'],'y':y0+s*p['x']+c*p['y']} for p in o['objects'] if p['class']!='person']
    m=match(pred,due,[1.0]*len(due))
    for i,p in enumerate(pred):
        if i not in {i for i,_,_ in m}: fp[p['object_id']].append(t/1e9)
    for j,g in enumerate(due):
        if j not in {j for _,j,_ in m}: miss[g['gt_id']].append(t/1e9)
    n=sum(p['class']=='person' for p in o['objects'])
    if n>1: extra.append(t/1e9)
    if n==0 and 'worker_1' in seen: nop.append(t/1e9)
print('images',len(out),'static object-instances due',due_n)
print('static unmatched predictions',sum(map(len,fp.values())),{k:(len(v),v[0],v[-1]) for k,v in fp.items()})
print('static missing (incl. not yet reported)',sum(map(len,miss.values())),{k:(len(v),v[0],v[-1]) for k,v in miss.items()})
print('images with >1 person reported',len(extra),extra); print('images with person missing after first box',len(nop),nop)
print('false input boxes',sum(q['gt_id'] is None for a in A for q in a['associations']))
