import json,math,numpy as np,cv2,collections
W=json.load(open('out4/world.json'));FP=json.load(open('fp.json'));h=np.load('out4/world.npz')['h'];NB=W['buildings'];T=W['things']
def H(x,z):
    i=min(max(x+1024,0),2047.9);j=min(max(z+1024,0),2047.9);a,b=int(i),int(j);u,v=i-a,j-b;return (h[b,a]*(1-u)+h[b,a+1]*u)*(1-v)+(h[b+1,a]*(1-u)+h[b+1,a+1]*u)*v
def R(p,g=0):
    x0,x1,y0,y1=FP[p['n']][:4];a=math.radians(p['yaw']);c,s=math.cos(a),math.sin(a);k=p['s'];return np.array([(p['x']-bx*k*c-by*k*s,p['z']+bx*k*s-by*k*c) for bx,by in((x0+g,y0+g),(x1-g,y0+g),(x1-g,y1-g),(x0+g,y1-g))],'f4')
gap=collections.defaultdict(list)
for p in T[:NB]:
    if p['n'] in('Pale_Choir','Net_Loft','Mill','Village_Wall_Water'):continue
    q=R(p);pts=[q[i]*(1-t)+q[(i+1)%4]*t for i in range(4) for t in np.linspace(0,.95,9)];v=[p['y']-H(*a) for a in pts];gap[p['n']].append((round(max(v),2),round(-min(v),2),p['x'],p['z']))
for n,v in gap.items():m=max(v);b=max(v,key=lambda a:a[1]);print('%-22s n%3d  hangs %.2f at %d,%d   buried %.2f at %d,%d'%(n,len(v),m[0],m[2],m[3],b[1],b[2],b[3]))
ok={('Village_Wall','Village_Wall'),('Village_Wall','Village_Wall_Pier'),('Village_Wall','Village_Wall_Tower'),('Village_Gate','Village_Wall'),('Village_Wall','Village_Wall_Water'),('Village_Wall_Pier','Village_Wall_Tower'),('Village_Wall_Pier','Village_Wall_Water'),('Boardwalk','Boardwalk'),('Dock','Ferry'),('Boardwalk','Ferry_Post'),('Village_Wall_Pier','Village_Wall_Pier'),('Village_Gate','Village_Wall_Pier')}
S=[p for p in T if p['n'] not in('Fence','Field_Wall','Fence_Post','Field_Wall_End') and p['n'] in FP];C=np.array([(p['x'],p['z']) for p in S]);Q=[R(p,.12 if FP[p['n']][1]-FP[p['n']][0]>1 else .02) for p in S];D=np.array([max(FP[p['n']][1]-FP[p['n']][0],FP[p['n']][3]-FP[p['n']][2]) for p in S]);cnt=collections.Counter();ex={}
for i in range(len(S)):
    for j in np.nonzero(np.hypot(*(C[i+1:]-C[i]).T)<(D[i+1:]+D[i])*.75)[0]+i+1:
        a=cv2.intersectConvexConvex(Q[i],Q[j])[0];k=tuple(sorted((S[i]['n'],S[j]['n'])))
        if a>.03 and k not in ok:cnt[k]+=1;ex[k]=(S[i]['x'],S[i]['z'],round(a,2))
print('OVERLAPS',sum(cnt.values()));[print('  ',*k,c,ex[k]) for k,c in cnt.most_common(40)]
fl=collections.Counter()
for p in T[NB:]:
    if p['n'] in('Fence','Field_Wall','Dock','Ferry','Small_Boat','Boardwalk','Timber_Bridge','Stone_Bridge'):continue
    d=p['y']-H(p['x'],p['z'])
    if abs(d)>.12:fl[p['n'],round(d,1)]+=1
print('THINGS off the ground',dict(fl))
PL=np.load('out4/plants.npz');tr=0
hm=np.zeros((4096,4096),'u1');[cv2.fillConvexPoly(hm,((R(p)+1024)*2).round().astype('i4'),255) for p in T[:NB] if p['n'] in FP]
for n in PL.files:
    a=PL[n];k=hm[np.clip((a[:,2]+1024)*2,0,4095).astype(int),np.clip((a[:,0]+1024)*2,0,4095).astype(int)]>0
    if k.sum():print('plants in houses',n,int(k.sum()))
    d=a[:,1]-np.array([H(x,z) for x,z in a[:4000,[0,2]]]) if len(a)<=4000 else None
    if d is not None and d.max()>.1:print('plants above ground',n,round(float(d.max()),2))
