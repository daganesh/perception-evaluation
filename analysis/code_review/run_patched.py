"""Run solver/ with one proposed fix monkeypatched in (the repository code is not changed), then score.
usage: run_patched.py <patch> <out_dir>"""
import sys, json, subprocess
import numpy as np
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, REPO+'/solver')
from worldmodel import settings as sm, geometry
from worldmodel.runner import run
patch, out = sys.argv[1], sys.argv[2]
orig = geometry.Camera.project_prism
if patch == 'shrink_unclipped':
    def pp(self, Rcw, tcw, ring, h, shrink=None):
        box = orig(self, Rcw, tcw, ring, h, None)
        if shrink is not None:
            w, hh = box[:, 2]-box[:, 0], box[:, 3]-box[:, 1]
            free = np.stack([box[:, 0] > 0.5, box[:, 1] > 0.5, box[:, 2] < self.W-1.5, box[:, 3] < self.H-1.5], 1)
            box = box + free*np.stack([shrink[0]*w, shrink[1]*hh, -shrink[2]*w, -shrink[3]*hh], 1)
        return box
    geometry.Camera.project_prism = pp
elif patch == 'none':
    pass
else:
    raise SystemExit('unknown patch')
import os; os.makedirs(out, exist_ok=True)
snaps, wm = run(REPO+'/session_a/input', sm.load())
with open(out+'/sub.jsonl', 'w') as f:
    for o in snaps: f.write(json.dumps(o)+'\n')
print(subprocess.run([sys.executable, REPO+'/tools/score_session.py', REPO+'/session_a', out+'/sub.jsonl', out+'/res'], capture_output=True, text=True).stdout)
