"""Write perturbed copies of session_a/input (drop30, jitter5, nobias; seed 0). usage: stress.py OUT
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,json,shutil,random,os
S=sys.argv[1]; W,H=None,None
cal=json.load(open('session_a/input/calibration.json')); W,H=cal['image']['width'],cal['image']['height']
D=[json.loads(l) for l in open('session_a/input/detections.jsonl')]
def write(name,fn):
    d=f'{S}/{name}'; os.makedirs(d,exist_ok=True)
    for f in ('calibration.json','robot_poses.jsonl','evaluation_timestamps.json'): shutil.copy(f'session_a/input/{f}',d)
    r=random.Random(0)
    with open(d+'/detections.jsonl','w') as o:
        for line in D:
            o.write(json.dumps({**line,'detections':[x for x in (fn(dict(e),r) for e in line['detections']) if x]})+'\n')
def drop(e,r): return None if r.random()<0.3 else e
def jitter(e,r):
    x0,y0,x1,y1=e['bbox']; w,h=x1-x0+1,y1-y0+1
    b=[x0+r.gauss(0,.05*w),y0+r.gauss(0,.05*h),x1+r.gauss(0,.05*w),y1+r.gauss(0,.05*h)]
    b=[max(0,min(W-1,round(b[0]))),max(0,min(H-1,round(b[1]))),max(0,min(W-1,round(b[2]))),max(0,min(H-1,round(b[3])))]
    b[2]=max(b[2],b[0]); b[3]=max(b[3],b[1]); e['bbox']=b; return e
def nobias(e,r):
    x0,y0,x1,y1=e['bbox']
    if y1<H-2: e['bbox']=[x0,y0,x1,min(H-1,round(y1+.055/.945*(y1-y0)))]
    return e
write('drop30',drop); write('jitter5',jitter); write('nobias',nobias)
