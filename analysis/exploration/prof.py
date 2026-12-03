"""Per-frame latency and profile of the baseline. usage: prof.py BASELINE_SUBMISSION
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,time,json,math,collections,cProfile,pstats
import numpy as np
sys.path.insert(0,'baseline'); import solve
lat=[]; fits=[]; orig=solve.WorldModel.step; of=solve.StaticTrack.fit
def step(self,t,pose,dets):
    a=time.perf_counter(); orig(self,t,pose,dets); lat.append((t/1e9,time.perf_counter()-a,len(self.tracks),len(dets)))
def fit(self):
    a=time.perf_counter(); of(self); fits.append(time.perf_counter()-a)
solve.WorldModel.step=step; solve.StaticTrack.fit=fit
pr=cProfile.Profile(); pr.enable(); out,wm=solve.run('session_a/input'); pr.disable()
l=np.array([x[1] for x in lat])*1000
print('step ms p50 %.0f p95 %.0f p99 %.0f max %.0f total %.1fs'%(*np.percentile(l,[50,95,99]),l.max(),l.sum()/1000))
print('over 100ms budget: %d/%d'%((l>100).sum(),len(l)))
for lo in range(0,15,3):
    s=[x for x in lat if lo<=x[0]<lo+3+(lo==12)]
    print(f' t {lo:2d}-{lo+3:2d}s mean {np.mean([x[1] for x in s])*1000:.0f}ms tracks {np.mean([x[2] for x in s]):.0f}')
print('fits',len(fits),'fit share %.0f%%'%(100*sum(fits)/(l.sum()/1000)))
st=pstats.Stats(pr); st.sort_stats('tottime').print_stats(6)
same=[json.dumps(o) for o in out]==[l.strip() for l in open(sys.argv[1])]
print('identical to first run:',same)
print('final tracks',collections.Counter((t.cls,t.confirmed) for t in wm.tracks))
