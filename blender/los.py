import json,math,numpy as np,cv2,collections
W=json.load(open('out4/world.json'));Z=np.load('out4/world.npz');h=Z['h'];PL=np.load('out4/plants.npz');FP=json.load(open('fp.json'));nb=W['buildings'];K=2;N=2049
H=cv2.resize(h,None,fx=1,fy=1).copy();ID=np.full((N,N),-1,int);G=h.copy()
for i,t in enumerate(W['things']):
    if t['n'] not in FP or t['n']=='Pale_Choir' or FP[t['n']][4]<3 or t['n'] in('Lantern_Post','Signpost'):continue
    x0,x1,y0,y1,ht=FP[t['n']][:5];a=math.radians(t['yaw']);c,s=math.cos(a),math.sin(a)
    for k in(1.,.75,.5,.25): # roofs get higher to the middle
        q=np.array([(t['x']-bx*c-by*s,t['z']+bx*s-by*c) for bx,by in((x0*k,y0*k),(x1*k,y0*k),(x1*k,y1*k),(x0*k,y1*k))]);m=np.zeros((N,N),'u1');cv2.fillConvexPoly(m,(q+1024).round().astype('i4'),1);v=t['y']+ht*(1-.45*k)*(.98 if t['n'] not in('Chapel','Inn') else .8);m=m>0;u=m&(v>G);G[u]=v;ID[u]=i
for n,hh in(('Oak',11),('Tree_Marsh',9),('Birch',26),('Pine_Tall',32)):
    for x,y,z,_,s in PL[n]:
        r=max(1,int(hh*s*.22));m=G[int(z+1024)-r:int(z+1024)+r+1,int(x+1024)-r:int(x+1024)+r+1];np.maximum(m,y+hh*s*.95,out=m)
cy=next(t['y'] for t in W['things'] if t['n']=='Pale_Choir')
TG=dict(choir=(-830,cy+74,-170,45),quarry=(-780,float(h[900+1024,-780+1024])-1,900,12))
def los(x,z,k,who=False):
    X,Y,Z_,c=TG[k];e=h[int(z+1024),int(x+1024)]+1.7;L=math.hypot(X-x,Z_-z);s=np.arange(1.5,L-c,.7);i=(z+(Z_-z)*s/L+1024).astype(int);j=(x+(X-x)*s/L+1024).astype(int);d=G[i,j]-(e+(Y-e)*s/L);b=d>0
    if who:return [(W['things'][a]['n'],round(W['things'][a]['x']),round(W['things'][a]['z'])) if a>=0 else 'tree/land' for a in collections.OrderedDict.fromkeys(ID[i,j][b])]
    return not b.any()
if __name__=='__main__':
    for x,z in((0,-3.5),(-6,-13),(8,-14),(-4,8),(8,9),(5,30),(97,-31),(-72,44),(60,-22),(-9,-40)):print((x,z),los(x,z,'choir'),los(x,z,'choir',True)[:6],'|',los(x,z,'quarry'),los(x,z,'quarry',True)[:4])
    P=[(x,z) for x in range(-150,151,3) for z in range(-125,46,3) if G[z+1024,x+1024]-h[z+1024,x+1024]<.5];a=np.array([(los(x,z,'choir'),los(x,z,'quarry')) for x,z in P]);print('village',len(P),'choir %.0f quarry %.0f either %.0f'%(*(100*a.mean(0)),100*a.any(1).mean()))
    g=[i for i,(x,z) in enumerate(P) if abs(x)<16 and -17<z<14];print('green',len(g),'choir %.0f quarry %.0f either %.0f'%(*(100*a[g].mean(0)),100*a[g].any(1).mean()))
