"""Draw estimated, true and detected boxes on failure frames. usage: viz.py OUT (needs OUT/baseline_a.jsonl, OUT/results)
Exploration script, run from the repository root. Reads ground truth: never part of a solver."""
import sys,json,math,collections
import numpy as np
S=sys.argv[1]; sys.path.insert(0,'baseline'); import solve
from PIL import Image,ImageDraw,ImageFont
L=lambda p:[json.loads(l) for l in open(p)]
snaps={}; orig=solve.WorldModel.snapshot
def snapshot(self,t,pose):
    snaps[t]=(pose,{k.id:(k.cls,k.p.copy(),len(k.obs)) for k in self.tracks if k.cls!='person'}); return orig(self,t,pose)
solve.WorldModel.snapshot=snapshot
out,wm=solve.run('session_a/input'); cam=wm.cam
assert [json.dumps(o) for o in out]==[l.strip() for l in open(S+'/baseline_a.jsonl')]
res={d['timestamp_ns']:d for d in L(S+'/results/per_timestamp.jsonl')}
gt={g['timestamp_ns']:{o['gt_id']:o for o in g['objects']} for g in L('session_a/ground_truth/ground_truth.jsonl')}
img={i['timestamp_ns']:i for i in L('session_a/input/recording/images.jsonl')}
det={d['timestamp_ns']:d['detections'] for d in L('session_a/input/detections.jsonl')}
ass={d['timestamp_ns']:{a['detection_index']:a['gt_id'] for a in d['associations']} for d in L('session_a/ground_truth/detection_associations.jsonl')}
def path(t):
    r=img[t]; k=next(k for k,v in r.items() if isinstance(v,str) and v.endswith('.png'))
    p='session_a/input/recording/'+r[k]
    import os
    return p if os.path.exists(p) else 'session_a/input/recording/images/'+r[k].split('/')[-1]
def wire(d,pose,ring,h,col,wd):
    Rcw,tcw=cam.cam_from_world(pose); n=len(ring)
    P=np.concatenate([np.c_[ring,np.zeros(n)],np.c_[ring,np.full(n,h)]]) @ Rcw[0].T + tcw[0]
    E=[(i,(i+1)%n) for i in range(n)]+[(i+n,(i+1)%n+n) for i in range(n)]+[(i,i+n) for i in range(0,n,max(1,n//4))]
    for i,j in E:
        a,b=P[i],P[j]
        if a[2]<.3 and b[2]<.3: continue
        if a[2]<.3: a=a+(.3-a[2])/(b[2]-a[2])*(b-a)
        if b[2]<.3: b=b+(.3-b[2])/(a[2]-b[2])*(a-b)
        d.line([(2*(cam.fx*q[0]/q[2]+cam.cx),2*(cam.fy*q[1]/q[2]+cam.cy)) for q in (a,b)],fill=col,width=wd)
F=ImageFont.load_default(size=22); f2=ImageFont.load_default(size=18)
def panel(gid,t,title):
    pose,tr=snaps[t]; m=next((m for m in res[t]['matches'] if m['gt_id']==gid),None); g=gt[t][gid]
    im=Image.open(path(t)).convert('RGB').resize((1280,720)); d=ImageDraw.Draw(im)
    gs=g['size_m']; a,b=gs[0],gs[1]
    if g['class']=='drum': ring,h=solve.ring_of('drum',[g['x'],g['y'],(a+b)/2,gs[2]])
    elif g['class']=='person': ring=None
    else: ring,h=solve.ring_of(g['class'],[g['x'],g['y'],g['yaw'],max(a,b),min(a,b),gs[2]])
    if ring is not None: wire(d,pose,ring,h,(0,230,0),3)
    txt=[f'{title}: {gid} ({g["class"]})  t={t/1e9:.1f}s']
    for i,x in enumerate(det[t]):
        if ass[t].get(i)==gid:
            bb=[2*v for v in x['bbox']]; d.rectangle(bb,outline=(255,220,0),width=2); txt.append(f'detection conf {x["confidence"]:.2f}')
    if m:
        s=f'position error {m["error_m"]*100:.0f} cm'
        if m['yaw_error_rad'] is not None: s+=f', yaw error {math.degrees(m["yaw_error_rad"]):.0f} deg'
        if m['object_id'] in tr:
            cls,p,n=tr[m['object_id']]; r,hh=solve.ring_of(cls,p); wire(d,pose,r,hh,(255,30,30),3); s+=f', {n} boxes fitted'
            if cls!='drum': txt.append(f'size L x W x H  est {max(p[3],p[4]):.2f} x {min(p[3],p[4]):.2f} x {p[5]:.2f}   true {max(a,b):.2f} x {min(a,b):.2f} x {gs[2]:.2f}')
        txt.insert(1,s)
        if g['class']=='person':
            o=next(o for o in out[sorted(snaps).index(t)]['objects'] if o['object_id']==m['object_id'])
            c,sn=math.cos(pose[2]),math.sin(pose[2])
            for xy,col in (((g['x'],g['y']),(0,230,0)),((pose[0]+c*o['x']-sn*o['y'],pose[1]+sn*o['x']+c*o['y']),(255,30,30))):
                r,_=solve.ring_of('drum',[xy[0],xy[1],.4,0]); wire(d,pose,r,0.001,col,3)
    else: txt.insert(1,'NOT REPORTED')
    d.rectangle([0,600 if False else 0,0,0])
    bar=Image.new('RGB',(1280,28*len(txt)+8),(0,0,0)); bd=ImageDraw.Draw(bar)
    for i,s in enumerate(txt): bd.text((10,4+28*i),s,fill=(255,255,255),font=F if i==0 else f2)
    c=Image.new('RGB',(1280,720+120),(0,0,0)); c.paste(bar,(0,0)); c.paste(im,(0,120)); return c
def worst(gid,key):
    c=[(m[key],t) for t,d in res.items() for m in d['matches'] if m['gt_id']==gid and m['group']=='in_view' and m[key] is not None]
    return max(c)[1]
sheets={
 '1_container_yaw':[('row_5',worst('row_5','yaw_error_rad'),'Yaw failure'),('row_2',worst('row_2','yaw_error_rad'),'Yaw failure')],
 '2_position':[('row_6',worst('row_6','error_m'),'Position failure'),('row_5',worst('row_5','error_m'),'Position failure')],
 '3_other':[('side_3',worst('side_3','yaw_error_rad'),'Yaw failure'),('row_3',worst('row_3','error_m'),'Position failure')],
 '4_person_drum':[('worker_1',worst('worker_1','error_m'),'Person position'),('back_1',8500000443,'Missed drum')],
}
for n,ps in sheets.items():
    ims=[panel(*p) for p in ps]; W=Image.new('RGB',(1280,sum(i.height for i in ims)+10),(120,120,120)); y=0
    for i in ims: W.paste(i,(0,y)); y+=i.height+10
    W.save(f'{S}/fail_{n}.png'); print(f'{S}/fail_{n}.png')
for gid in ('row_5','row_2','row_6'):
    print(gid,[(t/1e9,round(math.degrees(m['yaw_error_rad'])) if m['yaw_error_rad'] is not None else None,round(m['error_m']*100)) for t,d in sorted(res.items()) for m in d['matches'] if m['gt_id']==gid and m['group']=='in_view'])
