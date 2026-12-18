"""Floor 1 at 6 x 6 km. x east, z north, 0,0 is the middle. The first plan times 1.5, then more towns, villages and places."""
import data as A,numpy as np,cv2,math,random,json
S=6144;HALF=3072;R=random.Random(12);F=1.5;m=lambda P:[(p[0]*F,p[1]*F) for p in P]
COAST=m(A.COAST);COAST[0]=(COAST[0][0],HALF+40);COAST[-1]=(COAST[-1][0],-HALF-40)
ISLES=[(2820,840,150,95),(2860,-500,95,70),(2640,1770,130,90),(2780,2560,110,80)]
LAKE=tuple(v*F for v in A.LAKE);LAGOON=tuple(v*1.5 for v in A.LAGOON);RIVERS={k:(w*1.25,m(p)) for k,(w,p) in A.RIVERS.items()}
RIVERS['Hart']=(11,[(-1180,-2700),(-900,-2440),(-620,-2330),(-330,-2160),(-60,-1960),(160,-1700),(300,-1420),(330,-1010)])
CITY=dict(name='Highcrown',x=195,z=1050,r=400)
TOWNS=[(n,x*F,z*F,r*1.15,w) for n,x,z,r,w in A.TOWNS]+[('Southgate',-90,-2400,150,'soldiers and travellers')]
VILLAGES=[(n,x*F,z*F,{'Redhill':105,"Shepherd's Rest":100}.get(n,max(r,85)*1.08),w) for n,x,z,r,w in A.VILLAGES]+[('Hillfoot',-470,1800,90,'under the abbey'),('Greywall',-2430,-1180,90,'the last village of the moor'),('Southwick',760,-2300,95,'wheat and geese'),('Eastcliff',1960,2230,90,'fishing boats'),('Oxley',560,-300,90,'ox market'),('Canopy',2400,-2060,95,'houses in the trees'),('Barrowby',-1560,-1960,90,'shepherds by the graves')]
SPECIAL=[(n,x*F,z*F,k) for n,x,z,k in A.SPECIAL if n!='Southgate Fort']
# the four clans of the story. One stronghold in each corner, about the same way from the middle of the map
CLANS=[('Dawnblades',1930,1726,'dawn'),('Hollow Wardens',-985,1700,'warden'),('Pale Choir',-1780,-1480,'choir'),('Ashen Hand',2370,-960,'hand')];CR=185
ROADS=[(k,m(p)) for k,p in A.ROADS]+[('lane',[(-470,1800),(-400,1880)]),('lane',[(-1635,-615),(-2050,-860),(-2430,-1180),(-2300,-1650),(-2160,-1860)]),('lane',[(760,-2300),(800,-2190)]),('lane',[(1140,1995),(1560,2170),(1960,2230),(2120,1800),(2130,1300),(1800,960)]),
 ('lane',[(255,-495),(420,-390),(560,-300),(900,-60),(900,380)]),('lane',[(2220,-2430),(2400,-2060),(2060,-1700),(1640,-1660)]),('lane',[(-1515,-2085),(-1560,-1960),(-1500,-1600),(-1060,-1360)]),('lane',[(195,1500),(330,2150),(250,2900)])]
ROADS+=[('lane',[(1930,1726),(2010,1760),(2121,1730)]),('lane',[(-985,1700),(-900,1660),(-720,1700),(-530,1770)]),('lane',[(-1780,-1480),(-1650,-1520),(-1500,-1600)]),('lane',[(2370,-960),(2240,-760),(2070,-570)])]
BRIDGES=[(x*F,z*F) for x,z in A.BRIDGES if not(abs(x*F-195)<560 and abs(z*F-1050)<300)]+[(-60,-1960),(760,-2300),(330,-1290)]
REG={k:m(p) for k,p in A.REG.items()};REG['southwood']=[(-900,-2100),(-560,-1960),(-330,-2230),(-420,-2560),(-800,-2600),(-1050,-2400)];REG['birch']=[(1250,2400),(1700,2420),(1850,2750),(1700,3000),(1200,3000),(1050,2700)]
MOUNT=m(A.MOUNT);MOUNT2=m(A.MOUNT2);MOUNT3=m(A.MOUNT3)
# which settlement farms how much land: name, half length along its road, half depth, crop
BELT=[('Lowfield',560,360,'grain'),("Marrow's End",430,330,'grain'),('Millbrook',330,300,'grain'),('Oxley',300,240,'pasture'),('Southwick',360,280,'grain'),('Redhill',330,300,'vines'),("Shepherd's Rest",330,260,'pasture'),('Saltmere',330,280,'grain'),('Hillfoot',270,200,'grain'),('Stillwater',300,190,'grain'),('Highcrown',860,640,'grain'),('Barrowby',250,190,'pasture'),('Eastcliff',250,190,'pasture'),('Greywall',250,190,'pasture')]
P=[[a,b,c,x*F,z*F] for a,b,c,x,z in A.P if all(math.hypot(x*F-t[1],z*F-t[2])>t[3]+45 for t in TOWNS+VILLAGES) and all(math.hypot(x*F-t[1],z*F-t[2])>CR+85 for t in CLANS)]
def road_dir(x,z):
    best=(1e9,0,(x,z))
    for k,p in ROADS:
        p=np.array(p,float)
        for a,b in zip(p[:-1],p[1:]):
            d=b-a;t=np.clip(((x,z)-a)@d/(d@d),0,1);q=a+d*t;e=math.hypot(*(q-(x,z)))
            if e<best[0]:best=(e,math.atan2(d[1],d[0]),tuple(q))
    return best
N=1536;f=lambda p:((np.array(p,float)+HALF)/S*N).round().astype('i4')
land=np.full((N,N),255,'u1');cv2.fillPoly(land,[f(COAST+[(HALF+50,-HALF-50),(HALF+50,HALF+50)])],0)
sea=land==0
for q in(MOUNT,MOUNT2,MOUNT3):cv2.fillPoly(land,[f(q)],0)
for e in(LAKE,LAGOON):cv2.ellipse(land,tuple(int(v) for v in f(e[:2])),(int(e[2]/S*N),int(e[3]/S*N)),0,0,360,0,-1)
for w,p in RIVERS.values():cv2.polylines(land,[f(p).reshape(-1,1,2)],False,0,max(2,int(w*2.2/S*N)))
g=(np.mgrid[0:N,0:N][::-1]+.5)/N*S-HALF
inr=lambda k,x,z:cv2.pointPolygonTest(np.array(REG[k],'f4').reshape(-1,1,2),(float(x),float(z)),False)>=0
def region(x,z):
    for k in('jungle','pine','marsh','moor','kingswood','oldwood','southwood','birch','vines'):
        if inr(k,x,z):return k
    if cv2.pointPolygonTest(np.array(MOUNT,'f4').reshape(-1,1,2),(float(x),float(z)),True)>-420 and z>900:return 'hills'
    if sea[int((z+HALF)/S*N)-1 if z>-HALF+30 else 0,min(N-1,int((x+260+HALF)/S*N))]:return 'coast'
    return 'open'
MIX=dict(jungle=[('s','temple'),('d','nest'),('p','hut'),('s','ruin'),('d','cave'),('s','tree')],pine=[('p','camp'),('d','cave'),('s','shrine'),('p','lodge'),('d','bandit'),('s','tower')],marsh=[('p','hut'),('d','nest'),('s','ruin'),('s','wreck')],moor=[('s','stones'),('d','nest'),('s','grave'),('d','bandit'),('s','tower'),('s','battle'),('p','camp')],
 kingswood=[('p','lodge'),('s','shrine')],oldwood=[('s','tree'),('d','nest'),('s','ruin')],southwood=[('d','bandit'),('s','shrine'),('d','cave')],birch=[('p','camp'),('s','stones'),('d','cave')],vines=[('p','farm'),('s','shrine')],hills=[('d','cave'),('p','mine'),('s','tower'),('p','farm'),('s','shrine'),('d','nest')],coast=[('s','wreck'),('p','hut'),('d','cave'),('s','tower'),('d','bandit')],open=[('p','farm'),('s','ruin'),('p','farm'),('d','bandit'),('p','inn'),('s','grave'),('p','farm'),('s','battle'),('p','windmill'),('s','tower')])
belts={}
for n,a,b,c in BELT:
    x,z=next((q[1],q[2]) for q in TOWNS+VILLAGES if q[0]==n) if n!='Highcrown' else (CITY['x'],CITY['z'])
    an=road_dir(x,z)[1];belts[n]=dict(x=x,z=z,a=a,b=b,c=c,an={'Highcrown':0.,"Marrow's End":-.42}.get(n,an))
def inbelt(x,z,g_=1.):
    for n,q in belts.items():
        dx,dz=x-q['x'],z-q['z'];u=dx*math.cos(q['an'])+dz*math.sin(q['an']);v=-dx*math.sin(q['an'])+dz*math.cos(q['an'])
        if (u/q['a'])**2+(v/q['b'])**2<g_:return n
d=np.full((N,N),1e9)
for x,z,r in [(CITY['x'],CITY['z'],CITY['r']-60)]+[(x,z,r-60) for _,x,z,r,_ in TOWNS+VILLAGES]+[(x,z,70) for _,x,z,_ in SPECIAL]+[(x,z,CR-60) for _,x,z,_ in CLANS]+[(q[3],q[4],0) for q in P]:d=np.minimum(d,np.hypot(g[0]-x,g[1]-z)-max(r,0))
ok=(land>0)&(np.abs(g[0])<HALF-110)&(np.abs(g[1])<HALF-110);cnt={}
while True:
    e=np.where(ok,d,0);j,i=np.unravel_index(e.argmax(),e.shape)
    if e[j,i]<262:break
    x,z=float(g[0][j,i]),float(g[1][j,i]);k=region(x,z);n=cnt.get(k,R.randrange(3));cnt[k]=n+1;a,b=MIX[k][n%len(MIX[k])]
    if b in('farm','inn','windmill') and road_dir(x,z)[0]>420:a,b=R.choice([('s','ruin'),('s','grave'),('d','bandit')])
    P.append([a,b,'',x,z]);d=np.minimum(d,np.hypot(g[0]-x,g[1]-z))
for x,z,b,a in((2820,840,'tower','s'),(2860,-500,'nest','d'),(2640,1770,'cave','d'),(2780,2560,'temple','s')):P.append([a,b,'',x,z])
e=np.where(ok,d,np.nan);STAT=dict(places=len(P),mean=float(np.nanmean(e)),p95=float(np.nanpercentile(e,95)),near=float(np.nanmean((e<192)[ok])))
# ---------------- loot. The same place pays differently in the two games.
# gold: a small chest. rare: a piece of a weapon or armour set online, a big chest of gold and a story thing offline. legend: only two on the whole floor
for q in P:
    h={'nest':.9,'cave':.85,'bandit':.75,'temple':1,'ruin':.5,'wreck':.6,'tower':.45,'battle':.6,'grave':.45,'shrine':.2,'stones':.3,'tree':.3,'mine':.6}.get(q[1],.10);u=R.random();q.append('rare' if u<h*.62 and q[0]!='p' else 'gold' if u<h+.22 else '')
far=[(-2730,870),(2430,-1845)]
for x,z in far:min((q for q in P if q[0]!='p'),key=lambda q:math.hypot(q[3]-x,q[4]-z))[5]='legend'
# every region hides one whole set, so it needs at least five rare places
ZONES=dict(teeth=(-1900,2000),blackpine=(-2500,50),moor=(-2000,-1800),marsh=(250,-1150),jungle=(1900,-1900),crown=(500,900),coast=(2150,1300))
zone=lambda q:min(ZONES,key=lambda k:math.hypot(q[3]-ZONES[k][0],(q[4]-ZONES[k][1])))
for k in ZONES:
    L=[q for q in P if zone(q)==k and q[0]!='p'];R.shuffle(L);L.sort(key=lambda q:q[5]!='rare');
    for i,q in enumerate(L):
        if q[5]=='legend':continue
        q[5]='rare' if i<6 else ('gold' if q[5]=='rare' else q[5])
COUNT={k:sum(q[5]==k for q in P) for k in('gold','rare','legend')}
if __name__=='__main__':
    import collections;print(STAT,COUNT,collections.Counter(q[1] for q in P),{k:sum(zone(q)==k and q[5]=='rare' for q in P) for k in ZONES})
    json.dump(dict(size=S,clans=CLANS,coast=COAST,isles=ISLES,lake=LAKE,lagoon=LAGOON,rivers=RIVERS,city=CITY,towns=TOWNS,villages=VILLAGES,special=SPECIAL,roads=ROADS,bridges=BRIDGES,regions=REG,mountains=[MOUNT,MOUNT2,MOUNT3],farmland=belts,places=P),open('plan6.json','w'))
