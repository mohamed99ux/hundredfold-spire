import json,math,numpy as np,cv2
W=json.load(open('out4/world.json'));FP=json.load(open('fp.json'));NB=W['buildings'];hm=np.zeros((4096,4096),'u1')
for p in W['things'][:NB]:
    if p['n'] not in FP or p['n']=='Pale_Choir' or 'Ruin' in p['n']:continue
    x0,x1,y0,y1=FP[p['n']][:4];a=math.radians(p['yaw']);c,s=math.cos(a),math.sin(a);q=np.array([(p['x']-bx*c-by*s,p['z']+bx*s-by*c) for bx,by in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]);cv2.fillConvexPoly(hm,((q+1024)*2).round().astype('i4'),255)
P=dict(np.load('out4/plants.npz'));n_=0
for n,a in P.items():k=hm[np.clip((a[:,2]+1024)*2,0,4095).astype(int),np.clip((a[:,0]+1024)*2,0,4095).astype(int)]==0;n_+=(~k).sum();P[n]=a[k]
np.savez_compressed('out4/plants.npz',**P);print('plants removed from houses',n_)
