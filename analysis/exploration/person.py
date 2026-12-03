"""Bottom-edge correction applied to person boxes. usage: person.py OUT FRACTION
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,json,math
from pathlib import Path
import numpy as np
sys.path[:0]=['baseline','tools']; import solve
from evaluate_submission import score,Config
S,frac=sys.argv[1],float(sys.argv[2])
orig=solve.WorldModel.person_meas
def pm(self,pose,box,prior_xy=None):
    b=np.array(box,float)
    if b[3] < self.cam.H-3: b[3]=min(self.cam.H-4, b[3]+frac/(1-frac)*(b[3]-b[1]))
    return orig(self,pose,b,prior_xy)
solve.WorldModel.person_meas=pm
out,_=solve.run('session_a/input')
p=f'{S}/person_{frac}.jsonl'; open(p,'w').write(''.join(json.dumps(o)+'\n' for o in out))
s,d=score(Path(p),Path('session_a/ground_truth/ground_truth.jsonl'),Path('session_a/input'),Path('submission_schema/submission.schema.json'),Config())
by={'in_view':[], 'moving_out_of_view':[]}; rad=[]; oth=[]
for x,o in zip(d,out):
    pred={q['object_id']:q for q in o['objects']}
    for m in x['matches']:
        if m['class']!='person': 
            if m['group']=='in_view': oth.append(m['error_m'])
            continue
        q=pred[m['object_id']]; gx,gy=q['x']-m['dx_m'],q['y']-m['dy_m']; r=math.hypot(gx,gy)
        radial=(m['dx_m']*gx+m['dy_m']*gy)/r; lat=(-m['dx_m']*gy+m['dy_m']*gx)/r
        by[m['group']].append((m['error_m'],radial,lat,r))
for k,v in by.items():
    a=np.array(v); print(f"frac {frac} {k:18s} n={len(a):2d} mean {a[:,0].mean():.3f} p95 {np.percentile(a[:,0],95):.3f} | radial bias {a[:,1].mean():+.3f} lateral {a[:,2].mean():+.3f} | <10cm {np.mean(a[:,0]<.1):.2f} <25cm {np.mean(a[:,0]<.25):.2f}")
L=s['localization']; print(f"  all in view mean {L['position_error_m']['mean']:.4f} p95 {L['position_error_m']['p95']:.3f} tol {{{', '.join(f'{k}:{v:.3f}' for k,v in L['recall_at_tolerance_m'].items())}}}; static-only mean {np.mean(oth):.4f}; found {s['detection']['in_view']['found']} fp {s['detection']['predictions']['false_positive']}")
