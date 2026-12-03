"""How often the previous estimate wins the static fit. usage: starts.py
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,collections
import numpy as np
sys.path.insert(0,'baseline'); import solve
orig_ls=solve.least_squares; orig_fit=solve.StaticTrack.fit
log=[]; cur=[]
def ls(*a,**k):
    s=orig_ls(*a,**k); cur.append(s); return s
def fit(self):
    cur.clear(); before=self.p.copy(); orig_fit(self)
    win=next(i for i,s in enumerate(cur) if np.array_equal(s.x,self.p))
    log.append((self.hits,len(cur),win,cur[0].cost,cur[win].cost,float(np.hypot(*(self.p[:2]-cur[0].x[:2])))))
solve.least_squares=ls; solve.StaticTrack.fit=fit
solve.run('session_a/input')
for name,f in (('young (<=6 boxes)',lambda h:h<=6),('older (>6 boxes)',lambda h:h>6)):
    L=[x for x in log if f(x[0])]
    other=[x for x in L if x[2]>0]; big=[x for x in other if x[5]>0.1 or x[3]-x[4]>1]
    print(f"{name}: fits {len(L)}, starts/fit {np.mean([x[1] for x in L]):.1f}, previous estimate wins {1-len(other)/len(L):.0%}, other start wins {len(other)} (material: moves >10cm or cost gain >1: {len(big)})")
print('share of optimizer runs that are extra starts: %.0f%%'%(100*(1-len(log)/sum(x[1] for x in log))))
