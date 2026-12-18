"""Floor 1, calmer. Farmland is cut from the roads and rivers outward, and the wild lands are left quiet."""
import data2 as B,numpy as np,cv2,math,random,json
from data2 import S,HALF,COAST,ISLES,LAKE,LAGOON,RIVERS,CITY,TOWNS,SPECIAL,CLANS,CR,REG,MOUNT,MOUNT2,MOUNT3,ZONES,zone,region,f,g,N,inr
from scipy.spatial import cKDTree
R=random.Random(4)
VILLAGES=[v for v in B.VILLAGES if v[0] not in('Hillfoot','Greywall','Oxley','Canopy','Barrowby')]
ROADS=[r for i,r in enumerate(B.ROADS) if i not in(16,17,20,21,22,25,26)]+[('lane',[(-985,1700),(-860,1680),(-700,1790),(-640,2080)]),('lane',[(-1780,-1480),(-1500,-1560),(-1060,-1360)])]
BRIDGES=B.BRIDGES
def smooth(P,n=12):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
LINES=[('road',k,smooth(p)) for k,p in ROADS]+[('river',w,smooth(p)) for w,p in RIVERS.values()]
def dense(P,st=4.):
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];s=np.arange(0,L[-1],st);Q=np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])];k=np.ones(25)/25
    t=np.gradient(Q,axis=0);t=np.c_[[np.convolve(np.pad(t[:,i],12,mode='edge'),k,'valid') for i in(0,1)]].T;return Q,s,t/np.hypot(*t.T)[:,None]
DL=[dense(p) for _,_,p in LINES];PT=np.concatenate([a for a,_,_ in DL]);SS=np.concatenate([b for _,b,_ in DL]);TT=np.concatenate([t for _,_,t in DL]);LI=np.concatenate([np.full(len(a),i) for i,(a,_,_) in enumerate(DL)]);TREE=cKDTree(PT)
OFF=np.array([(13 if k=='great' else 8) if t=='road' else k*1.25 for t,k,_ in LINES]);RIV=np.array([t=='river' for t,_,_ in LINES])
# who farms, how far out, and what
FARM=[('Highcrown',CITY['x'],CITY['z'],980,0)]+[(n,*next((q[1],q[2]) for q in TOWNS+VILLAGES if q[0]==n),r,c) for n,r,c in(("Marrow's End",830,0),('Lowfield',560,0),('Millbrook',330,0),('Saltmere',360,0),('Redhill',420,2),("Shepherd's Rest",430,1),('Southwick',400,0),('Stillwater',280,1))]
D0,D1,WID=165,150,150
def farmland(n):
    """for an n x n picture of the floor: cell number, crop, way along the road, way out from the road"""
    q=(np.mgrid[0:n,0:n][::-1]+.5)/n*S-HALF;rz=lambda m:cv2.resize(m,(n,n),interpolation=cv2.INTER_LINEAR)
    fr=B.land.copy()
    for k in('jungle','pine','kingswood','oldwood','southwood','marsh','birch','moor'):cv2.fillPoly(fr,[f(REG[k])],0)
    fr=(rz(cv2.erode(fr,np.ones((7,7),'u1')))>127)
    for x,z,r in [(CITY['x'],CITY['z'],CITY['r']+28)]+[(x,z,r+6) for _,x,z,r,_ in TOWNS+VILLAGES]+[(x,z,150) for _,x,z,_ in SPECIAL]+[(x,z,CR+35) for _,x,z,_ in CLANS]:fr&=np.hypot(q[0]-x,q[1]-z)>r
    e=np.stack([np.hypot(q[0]-x,q[1]-z)/r for _,x,z,r,_ in FARM]);near=e.min(0);who=e.argmin(0);cand=near<1.25;pt=np.c_[q[0][cand],q[1][cand]];dd,ix=TREE.query(pt,workers=2,distance_upper_bound=420)
    good=np.isfinite(dd);ix=np.where(good,ix,0);v=pt-PT[ix];side=(TT[ix,0]*v[:,1]-TT[ix,1]*v[:,0]>0).astype(int);li=LI[ix];s=SS[ix]+(v*TT[ix]).sum(1).clip(-6,6);out=dd-OFF[li];row=np.where(out<D0,0,1);ok=good&(out>2)&(out<D0+D1)
    key=(li*2+side)*2+row;key=key*200+((s+side*61+row*0)//WID).astype(int);key=np.where(ok,key,-1);frc=fr[cand];zn=near[cand]<1
    u,inv=np.unique(key,return_inverse=True);a=np.bincount(inv,frc);al=np.bincount(inv);zz=np.bincount(inv,zn&frc)/np.maximum(a,1);px_=(S/n)**2
    keep=(zz>.55)&(a*px_>D0*WID*.20)&(u>=0);small=keep&(a*px_<D0*WID*.42)
    w0=who[cand];crop=np.zeros(len(u),int)
    first=np.zeros(len(u),int);first[inv]=np.arange(len(inv))
    CY=[[0,0,1,1,2,0,3,1],[3,3,1,3,0,3],[4,4,5,4,0,4,2]]
    for i,k in enumerate(u):
        if k<0:continue
        l,sd,rw,n_=k//200//4,k//200//2%2,k//200%2,k%200;cy=CY[FARM[w0[first[i]]][4]];crop[i]=3 if (RIV[l] and rw==0 and n_%3!=1) or small[i] else cy[(n_+rw*3+sd*5+l)%len(cy)]
    m=keep[inv]&frc&ok;L=np.full((n,n),-1,'i4');C_=np.full((n,n),-1,'i1');s_=np.zeros((n,n),'f4');o_=np.zeros((n,n),'f4');rv=np.zeros((n,n),bool)
    L[cand]=np.where(m,inv,-1);C_[cand]=np.where(m,crop[inv],-1);s_[cand]=s;o_[cand]=out;rv[cand]=RIV[li]&m;return L,C_,s_,o_,rv
LAB=farmland(N)[0];FM=(LAB>=0)
# ---------------- farmhouses stand at the road, at the corner of their own strips
P=[]
busy=[(CITY['x'],CITY['z'],CITY['r']+120)]+[(x,z,r+170) for _,x,z,r,_ in TOWNS+VILLAGES]+[(x,z,260) for _,x,z,_ in SPECIAL]+[(x,z,CR+200) for _,x,z,_ in CLANS]
at=lambda m,x,z:m[min(N-1,max(0,int((z+HALF)/S*N))),min(N-1,max(0,int((x+HALF)/S*N)))]
for (t,k,_),(Q,s,tn) in zip(LINES,DL):
    if t=='river':continue
    for i in range(0,len(Q),6):
        for sd in(1,-1):
            x,z=Q[i][0]-tn[i][1]*sd*42,Q[i][1]+tn[i][0]*sd*42
            if at(FM,x,z) and all(math.hypot(x-a,z-b)>r for a,b,r in busy) and all(math.hypot(x-p[3],z-p[4])>560 for p in P):P.append(['p','farm','',x,z])
nf=len(P)
for a,b,x,z in(('p','windmill',560,-420),('p','windmill',1480,620),('p','windmill',-470,-560)):P.append([a,b,'',x,z])
P+=[q[:5] for q in B.P if q[1] in('ferry','hermit','light')]
# ---------------- the wild places. How far apart they stand depends on the land
SP=dict(moor=860,marsh=760,hills=840,pine=640,jungle=640,oldwood=520,southwood=520,kingswood=600,birch=620,vines=640,coast=640,open=660)
MIX=dict(jungle=[('s','temple'),('d','nest'),('s','ruin'),('d','cave'),('p','hut')],pine=[('d','cave'),('p','camp'),('s','shrine'),('d','bandit')],marsh=[('d','nest'),('s','wreck'),('p','hut')],moor=[('s','stones'),('d','nest'),('s','battle'),('s','grave')],
 kingswood=[('p','lodge'),('s','shrine')],oldwood=[('s','tree'),('d','nest')],southwood=[('d','bandit'),('s','shrine')],birch=[('s','stones'),('d','cave')],vines=[('s','shrine')],hills=[('d','cave'),('p','mine'),('s','shrine'),('d','nest')],coast=[('s','wreck'),('d','cave'),('p','hut')],open=[('d','bandit'),('s','grave'),('p','inn'),('s','ruin'),('s','battle')])
n4=N//4;g4=g[:,2::4,2::4];ok=(B.land[2::4,2::4]>0)&(np.abs(g4[0])<HALF-130)&(np.abs(g4[1])<HALF-130);RG=np.empty((n4,n4),object);SPM=np.ones((n4,n4))
for j in range(n4):
    for i in range(n4):
        if ok[j,i]:RG[j,i]=region(g4[0][j,i],g4[1][j,i]);SPM[j,i]=SP[RG[j,i]]
d=np.full((n4,n4),1e9);SET=[(CITY['x'],CITY['z'],CITY['r'])]+[(x,z,r*.6) for _,x,z,r,_ in TOWNS+VILLAGES]+[(x,z,60) for _,x,z,_ in SPECIAL]+[(x,z,CR*.6) for _,x,z,_ in CLANS]
for x,z,r in SET+[(q[3],q[4],0) for q in P]:d=np.minimum(d,np.hypot(g4[0]-x,g4[1]-z)-r)
fm4=FM[2::4,2::4];cnt={}
while True:
    e=np.where(ok&~fm4,d/SPM,0);j,i=np.unravel_index(e.argmax(),e.shape)
    if e[j,i]<.72:break
    x,z=float(g4[0][j,i]),float(g4[1][j,i]);k=RG[j,i];n=cnt.get(k,0);cnt[k]=n+1;a,b=MIX[k][n%len(MIX[k])]
    if b=='inn' and B.road_dir(x,z)[0]>250:a,b='s','ruin'
    P.append([a,b,'',x,z]);d=np.minimum(d,np.hypot(g4[0]-x,g4[1]-z))
# the farmland has a few secrets too: every land gets at least seven places that are not houses
ZI=np.empty((n4,n4),object)
for j in range(n4):
    for i in range(n4):
        if ok[j,i]:ZI[j,i]=zone([0,0,0,g4[0][j,i],g4[1][j,i]])
for zn_ in ZONES:
    mx=[('s','grave'),('s','ruin'),('d','cave'),('s','shrine'),('s','battle'),('d','bandit'),('s','tree')];t=0
    while sum(q[0]!='p' and zone(q)==zn_ for q in P)<7:
        e=np.where(ok&(ZI==zn_),d,0);j,i=np.unravel_index(e.argmax(),e.shape);x,z=float(g4[0][j,i]),float(g4[1][j,i]);P.append([*mx[t%7],'',x,z]);t+=1;d=np.minimum(d,np.hypot(g4[0]-x,g4[1]-z))
for x,z,b,a in((2860,-500,'nest','d'),(2780,2560,'temple','s')):P.append([a,b,'',x,z])
for q in P:q.append('')
# one tower to fight over in every land, one set of four pieces hidden in every land
TW=[]
for k,(x,z) in ZONES.items():
    q=min((q for q in P if q[0]!='p' and zone(q)==k and q[1] not in('temple',)),key=lambda q:math.hypot(q[3]-x,q[4]-z));q[0],q[1]='s','tower';TW.append(q)
for x,z in((-2730,870),(2430,-1845)):min((q for q in P if q[0]!='p' and q[1]!='tower'),key=lambda q:math.hypot(q[3]-x,q[4]-z))[5]='legend'
for k in ZONES:
    L=[q for q in P if zone(q)==k and q[0]!='p' and q[1]!='tower' and not q[5]];R.shuffle(L);L.sort(key=lambda q:q[1] in('shrine','stones'))
    for q in L[:4]:q[5]='rare'
    for q in L[4:]:q[5]='gold' if R.random()<.6 else ''
for q in P:
    if q[0]=='p' and q[1] in('farm','hut','mine','camp','lodge') and R.random()<.4:q[5]='gold'
COUNT={k:sum(q[5]==k for q in P) for k in('gold','rare','legend')};V=1000/210
quiet=np.isin(RG.astype(str),['moor','marsh','hills']);tm=lambda m:(round(float(np.mean(d[m]))/V),round(float(np.percentile(d[m],95))/V));STAT=dict(places=len(P),farms=nf,settled=tm(ok&(fm4|~quiet)),quiet=tm(ok&quiet),farm_ha=round(FM.sum()*16/1e4))
if __name__=='__main__':
    import collections;print(STAT,COUNT,dict(collections.Counter(q[1] for q in P)),{k:sum(zone(q)==k and q[5]=='rare' for q in P) for k in ZONES})
    json.dump(dict(size=S,clans=CLANS,coast=COAST,isles=ISLES,lake=LAKE,lagoon=LAGOON,rivers=RIVERS,city=CITY,towns=TOWNS,villages=VILLAGES,special=SPECIAL,roads=ROADS,bridges=BRIDGES,regions=REG,mountains=[MOUNT,MOUNT2,MOUNT3],places=P),open('plan6b.json','w'))
