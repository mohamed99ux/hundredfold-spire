import numpy as np,json,math,random,sys,os,cv2,time
sys.path[:0]=['/home/claude/vil'];os.chdir('/home/claude/vil')
from tex import fbm
os.chdir('/home/claude/big');T0=time.time();say=lambda *a:print(*a,round(time.time()-T0),flush=True)
S=2048.;RES=2049;R=random.Random(11);RG=np.random.default_rng(11);WATER=-.6
lin=np.linspace(-S/2,S/2,RES,dtype='f4');X,Z=np.meshgrid(lin,lin)
nz=lambda seed,b,lo,hi:cv2.resize(fbm(seed,b,lo*3.4,hi*3.4,n=2048),(RES,RES),interpolation=cv2.INTER_LINEAR).astype('f4')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
n1,n2,n3=nz(1,2,2,40),nz(2,1.8,10,240),nz(3,1.8,6,100);nb=nz(5,2.2,1,12);nw=cv2.resize(fbm(6,2.0,2,9,n=2048),(RES,RES)).astype('f4');rd_=cv2.resize(fbm(7,2.3,3,22,n=2048),(RES,RES)).astype('f4');rdg=1-np.clip(np.abs(rd_)*.8,0,1);rdg=cv2.GaussianBlur(rdg,(0,0),5);dt_=cv2.resize(fbm(8,2.0,16,190,n=2048),(RES,RES)).astype('f4')
ell=lambda cx,cz,rx,rz:np.hypot((X-cx)/rx,(Z-cz)/rz)
def catmull(P,step=1.5):
    P=[np.array(p,float) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for a,b,c,d in zip(P[:-3],P[1:-2],P[2:-1],P[3:]):
        n=max(2,int(np.linalg.norm(c-b)/step))
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-2]])
px=lambda p:((np.asarray(p,'f4')+S/2)/S*(RES-1))
def dist(pl):
    im=np.full((RES,RES),255,'u1');cv2.polylines(im,[(px(pl)*16).round().astype('i4').reshape(-1,1,2)],False,0,1,cv2.LINE_8,4);return cv2.distanceTransform(im,cv2.DIST_L2,5)
def near(pl):
    """distance to the line, and which point of it is closest"""
    im=np.full((RES,RES),255,'u1');q=np.clip(px(pl).round().astype(int),0,RES-1);im[q[:,1],q[:,0]]=0;d,l=cv2.distanceTransformWithLabels(im,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(l.max()+1,'i4');lut[l[q[:,1],q[:,0]]]=np.arange(len(q));return d,lut[l]
river=[(-1030,200),(-900,165),(-760,85),(-620,105),(-500,60),(-400,30),(-300,64),(-230,40),(-160,58),(-95,44),(-40,47),(6,47),(60,46),(110,54),(170,38),(235,52),(310,70),(390,110),(460,190),(540,280)]
stream=[(118,-107),(104,-60),(97,-30),(98,0),(92,22),(94,46)];brook=[(404,-352),(428,-410),(436,-470),(444,-540)]
riv,stm,brk=dist(catmull(river)),dist(catmull(stream)),dist(catmull(brook))
# ------------------------------------------------------------------ roads
RD=[('cobble',2.7,[(-4,-104),(-3,-84),(-8,-62),(-9,-38),(-8,-18),(-4,-4),(2,9),(6,22),(6,36)]),
('cobble',2.3,[(-4,-4),(14,-5),(34,-12),(58,-22),(80,-29),(97,-31)]),
('lane',2.3,[(97,-31),(118,-36),(142,-44),(166,-52),(196,-50),(236,-62),(290,-70),(360,-84),(420,-72)]),
('lane',2.3,[(-4,-104),(-8,-130),(2,-165),(-10,-205),(-4,-250),(6,-300),(22,-400),(-18,-520),(14,-640),(-10,-780),(12,-900),(4,-1023)]),
('lane',2.2,[(-8,-18),(-26,-17),(-50,-10),(-76,-2),(-104,6),(-132,4),(-160,10),(-188,4),(-215,8),(-300,-8),(-380,-32),(-420,-34)]),
('lane',2.0,[(-50,-10),(-58,-30),(-74,-46),(-92,-54),(-106,-58)]),
('lane',2.0,[(6,30),(-18,31),(-44,28),(-66,27),(-72,32)]),('lane',2.0,[(-72,62),(-74,74),(-64,92),(-38,104),(-6,112),(30,118),(62,122)]),
('lane',1.9,[(6,24),(28,26),(52,24),(72,18),(80,2),(80,-29)]),('lane',1.8,[(-9,-38),(-30,-42),(-50,-56),(-48,-78),(-26,-88),(-3,-84)]),('lane',1.8,[(-8,-62),(14,-60),(36,-54),(46,-36),(34,-12)]),
('foot',.9,[(62,122),(70,127)]),('foot',.9,[(6,62),(8,76),(2,92),(-6,112)]),('foot',.9,[(-74,74),(-104,88),(-138,96),(-168,112)]),('foot',.9,[(-58,-30),(-76,-2)]),
('foot',.9,[(36,-54),(58,-66),(80,-74),(104,-78),(128,-72),(142,-44)]),('foot',.9,[(0,2),(8,7),(15,8)]),('foot',.9,[(-106,-58),(-118,-84),(-100,-118),(-60,-132),(-8,-130)]),('lane',1.8,[(166,-52),(172,-34),(190,-22),(206,-30),(196,-50)]),
('foot',.9,[(-160,10),(-166,28),(-160,44)]),
# ---- the rest of the land (20 ...)
('cobble',2.4,[(420,-72),(460,-62),(505,-58),(545,-40)]),('lane',2.2,[(545,-40),(590,-10),(640,40),(668,92)]),('lane',2.0,[(460,-62),(456,-20),(480,20),(530,18),(545,-40)]),('lane',2.0,[(505,-58),(515,-100),(490,-135),(440,-130),(420,-72)]),
('lane',2.0,[(440,-130),(412,-190),(404,-260),(362,-330),(352,-400),(368,-462),(392,-500)]),('foot',1.1,[(392,-500),(380,-560),(400,-620),(450,-640),(505,-610),(510,-550),(470,-490),(392,-500)]),('foot',1.1,[(505,-610),(560,-650),(610,-700),(640,-740)]),
('lane',2.0,[(-168,112),(-240,160),(-300,220),(-352,262),(-420,300),(-470,352),(-520,392)]),('lane',1.8,[(-420,300),(-452,262),(-505,270),(-520,320),(-470,352)]),('foot',1.1,[(-520,392),(-600,430),(-650,500),(-640,580)]),
('cobble',2.2,[(-420,-34),(-460,-28),(-505,-20),(-545,-4)]),('lane',2.1,[(-545,-4),(-640,30),(-760,30),(-880,100),(-1023,140)]),('lane',1.8,[(-460,-28),(-470,-70),(-520,-86),(-556,-50),(-545,-4)]),
('lane',1.9,[(-64,92),(-84,170),(-140,240),(-96,312),(-176,372),(-120,440),(-186,500),(-140,566),(-120,612)]),
('lane',2.0,[(-4,-250),(-90,-290),(-200,-318),(-300,-372),(-384,-420),(-430,-452)]),('foot',1.1,[(-430,-452),(-500,-470),(-560,-540),(-600,-640),(-560,-720)]),
('lane',1.9,[(22,-400),(80,-450),(130,-520),(128,-590)]),('foot',1.1,[(30,118),(90,170),(150,250),(160,340),(200,420),(250,470)]),('foot',1.1,[(668,92),(640,160),(600,170),(540,150),(440,120)]),('foot',1.1,[(-505,-20),(-520,30),(-505,52)])]
lines=[(k,w,catmull(p)) for k,w,p in RD]
# ------------------------------------------------------------------ the land
r0=np.hypot(X,Z+20);edge=np.maximum(np.maximum(np.abs(X),np.abs(Z)),np.hypot(X,Z)*.80)
valley=lambda i,a,b:ss(a,b,dist(lines[i][2])+30*nb)
keep=np.minimum(np.minimum(valley(3,50,260),valley(31,50,240)),ss(40,230,riv+25*nb))
lake=ell(655,400,290,265)+.10*nb+.03*n3
ring=ss(600,960,edge+60*nb)*keep*(1-.80*np.exp(-((Z-380)/300)**2)*(X>0)*ss(300,700,X))
massif=(1-ss(.35,1.15,ell(-620,640,420,400)+.08*nb))*keep;north=(1-ss(.3,1.1,ell(-110,720,330,330)+.08*nb));west=(1-ss(.3,1.1,ell(-700,-480,330,330)+.08*nb))*keep
M=np.clip(np.sqrt(ring**2+(massif*.9)**2+(north*.72)**2+(west*.62)**2),0,1.25)
r2_=1-np.clip(np.abs(cv2.resize(fbm(9,2.0,14,120,n=2048),(RES,RES)).astype('f4'))*.8,0,1);mt=M**1.5*(62+185*rdg**2.0)+M*(9*dt_+26*r2_**2*ss(.15,.6,M))
roll=ss(220,520,r0)*(5+5.5*nw+4.5*nb*.6)
jung=1-ss(.72,1.08,ell(500,-560,330,330)+.07*nb);pine=np.clip(np.maximum(1-ss(.6,1.05,ell(-480,400,360,320)+.08*nb),ss(.06,.22,M)*(1-ss(.70,.95,M))*ss(-420,-250,Z)),0,1)*(1-jung)
h=.55+.16*n1+.06*n2+ss(60,150,-Z)*(1-ss(300,500,-Z))*1.6+nb*1.1*ss(60,160,r0)*(1-ss(300,600,r0))+np.maximum(roll,0)*(1-.55*jung)+mt
h=np.maximum(h,.34+.08*n2)
h+=9.5*(1-ss(14,62,np.hypot((X+112)/1.25,Z+62)))+6.5*(1-ss(10,60,np.hypot((X-185)/1.3,Z+55)))
h+=26*(1-ss(10,120,np.hypot(X-128,Z+610)))+22*(1-ss(8,95,np.hypot(X-258,Z-485)))+14*(1-ss(20,120,np.hypot(X-655,Z+760)))
ab=np.hypot((X+120)/1.0,(Z-650)/1.15);k=1-ss(38,105,ab);h=h*(1-k)+k*112
marsh=ss(8,30,Z-62)*(1-ss(150,235,Z+14*nb))*(1-ss(230,330,np.abs(X-20)+20*nb));h=h*(1-marsh)+marsh*(-.42+.50*n3)
k=1-ss(.80,1.22,lake);h=h*(1-k)+k*np.minimum(h,-.35+2.6*ss(.95,1.2,lake));k=1-ss(.62,.98,lake);h=h*(1-k)+k*(-7+.6*n2)
lag=ell(446,-566,50,46)+.12*nb+.06*n3;k=1-ss(1.0,2.0,lag);h=h*(1-k)+k*np.minimum(h,.9);k=1-ss(.72,1.05,lag);h=h*(1-k)+k*(-3+.3*n2)
h+=4.6*(1-ss(5,22,np.hypot(X-70,Z-128)))
w=10.5+1.6*n3;val=1-ss(0,130,riv-w);h=h*(1-val*.0)+0;bk=1-ss(w-3.5,w+6,riv);low=(1-ss(w+4,w+60,riv))*(1-bk);h=h*(1-low)+low*np.minimum(h,.35+.12*n2+np.maximum(0,riv-w-10)*.22);h=h*(1-bk)+bk*(-3.1+.2*n2)
for d_ in(stm,brk):
    sb=1-ss(1.7+.4*n3,4.6,d_);low=(1-ss(4,24,d_))*(1-sb);h=h*(1-low*.85)+low*.85*np.minimum(h,.25+np.maximum(0,d_-6)*.12);h=h*(1-sb)+sb*np.minimum(h,-1.25)
say('land',h.min(),h.max())
D={k:np.full_like(h,999.) for k in('cobble','lane','foot')}
def hat(x,z,A=None):
    A=h if A is None else A;i=min(max((x+S/2)/S*(RES-1),0),RES-1.001);j=min(max((z+S/2)/S*(RES-1),0),RES-1.001);a,b=int(i),int(j);u,v=i-a,j-b;return float((A[b,a]*(1-u)+A[b,a+1]*u)*(1-v)+(A[b+1,a]*(1-u)+A[b+1,a+1]*u)*v)
dry=(riv>15)&(stm>5)&(brk>5)
for (k,w_,c) in lines: # every road gets a gentle slope of its own, and the land is cut or filled to meet it
    prof=np.array([hat(*p) for p in c]);n_=len(prof);g_=int(26/1.5);kn=np.exp(-.5*(np.arange(-3*g_,3*g_+1)/g_)**2);kn/=kn.sum();pr=np.convolve(np.pad(prof,3*g_,mode='edge'),kn,'valid')
    mx=.17*1.5 if k!='foot' else .34*1.5
    for _ in range(3):
        for i in range(1,n_):pr[i]=min(max(pr[i],pr[i-1]-mx),pr[i-1]+mx)
        for i in range(n_-2,-1,-1):pr[i]=min(max(pr[i],pr[i+1]-mx),pr[i+1]+mx)
    if k!='foot':pr=np.maximum(pr,.18)
    d,ix=near(c);D[k]=np.minimum(D[k],d-w_);t=cv2.GaussianBlur(pr[ix].astype('f4'),(0,0),3.5);m_=d<90;a=np.zeros_like(h);sp=w_+3.5+np.abs(h-t)*1.25;a[m_]=(1-ss(w_+.5,sp,d))[m_];a*=dry;h=h*(1-a)+a*t
say('roads')
# ------------------------------------------------------------------ buildings
FP=json.load(open('fp.json'));FP['MB']=[-3.8,3.8,-3.6,3.3];P=[];BX=[];CX=[];pads=[]
def rect(n,x,z,yaw,g=0.):
    x0,x1,y0,y1=FP[n][:4];a=math.radians(yaw);c,s=math.cos(a),math.sin(a);return np.array([(x-bx*c-by*s,z+bx*s-by*c) for bx,by in((x0-g,y0-g),(x1+g,y0-g),(x1+g,y1+g),(x0-g,y1+g))],'f4')
def hits(r):
    c=r.mean(0);return any(abs(c[0]-q[0])<60 and abs(c[1]-q[1])<60 and cv2.intersectConvexConvex(r,b)[0]>.01 for b,q in zip(BX,CX))
def addbox(r):BX.append(r);CX.append(r.mean(0))
def ondry(r,wet=False):
    pts=[r[i]*(1-t)+r[(i+1)%4]*t for i in range(4) for t in(0,.25,.5,.75)];pts.append(r.mean(0))
    return all(min(hat(*p,D['cobble']),hat(*p,D['lane']),hat(*p,D['foot'])+.2)>.35 and hat(*p,riv)>15 and hat(*p,stm)>5.5 and hat(*p,brk)>6 for p in pts)
def flatok(r,lim):v=[hat(*p) for p in r];return max(v)-min(v)<lim and min(v)>-.1
def put(n,x,z,yaw,y=None,s=1.):P.append(dict(n=n,x=round(float(x),3),z=round(float(z),3),yaw=round(float(yaw),1),y=y,s=round(float(s),3)))
def build(n,x,z,yaw,force=True,wet=False,search=26,lim=3.2,pad=True):
    if force and not wet and n!='Mill':
        for rr in np.arange(0,search,1.):
            ok=False
            for a in np.arange(0,6.28,.35 if rr else 7):
                q=rect(n,x+rr*math.cos(a),z+rr*math.sin(a),yaw,.5)
                if not hits(q) and ondry(q) and q.mean(0)[0]<1000 and hat(*q.mean(0))>(-.15 if 'Ruin' in n else .05):x,z,ok=x+rr*math.cos(a),z+rr*math.sin(a),True;break
            if ok:break
        else:print('no room for',n,x,z)
    r=rect(n,x,z,yaw,.5)
    if not force and(hits(r) or not ondry(r) or not flatok(r,lim)):return False
    addbox(r);f=rect(n,x,z,yaw,0);v=[hat(*q) for q in f]+[hat(*r.mean(0))]*2;y=float(np.mean(v))+(.1 if max(v)-min(v)>1.5 else 0)
    if n=='Mill':y=.55
    if pad:pads.append((rect(n,x,z,yaw,.8) if n!='Mill' else rect('MB',x,z,yaw,.2),y,wet))
    put(n,x,z,yaw,y if not wet else WATER+.75);return True
for q in([(-5,-2),(5,-2),(5,7),(-5,7)],[(-1,-22),(7,-22),(7,-6.5),(-1,-6.5)],[(6,4),(10,4),(10,9),(6,9)]):addbox(np.array(q,'f4'))
build('Inn',-19.5,-2,90);build('Bakery',17.2,9.5,-100);build('Post_House',22,-18.5,8);build('Smithy',-21,-27,24);build('Tall_House',-17.5,14.5,110);build('Pells_House',18.5,20.2,-140)
P.append(dict(n='Village_Gate',x=-3.3,z=-91,yaw=176,y=None,s=1.));addbox(rect('Village_Gate',-3.3,-91,176,.5))
build('Chapel',-114,-66,20);build('Mill',89.9,4,180);build('Ashgrove_House',-196,16,180);build('Barn',186,-64,12);build('Granary',205,-40,-100);build('Cottage_Timber_Open',198,-13,180);build('Net_Loft',-20,38.5,0,wet=True);build('Net_Loft',32,38,0,wet=True)
for n,x,z,yaw in(('Ruined_Cottage',-58,84,160),('Ruined_Cottage',-30,113,200),('Ruined_Cottage',4,122,170),('Ruined_Cottage',-86,86,140),('Ruined_Cottage',62,-150,20),('Ruined_Cottage',40,112,10),
 ('Guild_House',20,-31,10),('Manor_House',-150,-8,0),
 # Lowfield, the farm town
 ('Guild_House',478,-44,200),('Tower_House',522,-70,0),('Manor_House',455,-95,-90),('Long_House',500,2,180),('Barn',560,-70,20),('Barn',400,-110,-70),('Granary',420,-98,30),('Granary',575,10,-60),('Smithy',440,-50,180),
 # Stillwater, on the lake
 ('Long_House',650,66,-40),('Roadside_Tavern',628,18,-130),
 # Upper Marrow, west up the river
 ('Tower_House',-482,-40,0),('Manor_House',-520,-40,90),('Barn',-560,-76,60),('Long_House',-500,-4,180),('Saw_Mill',-486,36,180),
 # Pinewatch
 ('Watch_Tower',-530,404,140),('Log_House',-480,300,0),('Log_House',-494,336,-60),('Watch_Tower',-300,236,200),('Log_Shack',-640,590,180),
 # the road south
 ('Roadside_Tavern',-18,-330,80),('Old_Fort',128,-618,0),('Watch_Tower',30,-660,-90),('Ruined_Cottage',-44,-470,70),
 # the abbey on its mountain
 ('Great_Abbey',-120,660,180),('Cottage_Stone',-84,618,-120),('Cottage_Stone_Open',-156,622,120),('Garden_Shed',-78,640,-90),
 # the old city in the hills
 ('Ruin_Cathedral',-440,-470,30),('Ruin_Arches',-404,-440,50),('Ruin_Temple_A',-470,-436,0),('Ruin_Temple_B',-500,-500,0),('Ruin_Wall',-424,-492,120),('Ruin_Wall',-462,-506,20),('Ruined_Cottage',-380,-400,40),('Ruined_Cottage',-410,-398,130),('Ruin_Circle',-560,-735,20),
 # jungle
 ('Stone_Temple',648,-756,0),('Ruin_Temple_B',560,-690,0),('Ruin_Altar',520,-640,40),('Ruin_Arches',600,-712,60),('Ruin_Circle',258,486,200),('Saint_Statue',-112,598,180),('Saint_Statue',-440,-436,20),('Saint_Statue',486,-68,180)):build(n,x,z,yaw)
for a in range(0,360,30):
    for rr in(62,70,80):
        x,z=446+rr*math.cos(math.radians(a)),-566+rr*math.sin(math.radians(a)) 
        if R.random()<.95 and build('Jungle_Hut',x,z,math.degrees(math.atan2(446-x,-566-z)),False,lim=2.5):break
for x,z,y in((650,112,-60),(636,130,-70),(676,108,-30)):build('Net_Loft',x,z,y,wet=True)
TOWN=['Cottage_Stone','Cottage_Timber','Cottage_Stone','Row_Houses','Cottage_Timber','Tall_House','Cottage_Stone_Open','Cottage_Timber_Open','Cottage_Timber','Long_House'];FARM=['Cottage_Stone','Cottage_Timber','Cottage_Stone_Open','Long_House','Cottage_Timber','Granary'];LOG=['Log_House','Log_Shack','Log_House','Garden_Shed'];HUT=['Jungle_Hut'];CITY=TOWN+['Guild_House','Tower_House','Manor_House','Row_Houses','Tall_House']
STREET={0:(2,6,CITY),1:(2,6,CITY),4:(5,17,TOWN),5:(6,14,TOWN),8:(2,7,TOWN),9:(2,7,TOWN),10:(2,7,TOWN),6:(3,9,TOWN),2:(26,70,FARM),3:(50,130,FARM),17:(9,18,FARM),20:(2,7,CITY),21:(6,24,TOWN),22:(3,10,TOWN),23:(3,12,TOWN),24:(60,120,FARM),27:(40,90,LOG),28:(5,14,LOG),30:(2,7,CITY),31:(40,110,FARM),32:(4,12,TOWN),34:(50,110,FARM),25:(9,22,HUT)}
cnt=0
for li,(g0,g1,kinds) in STREET.items():
    k,w_,c=lines[li];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    for sd in(-1,1):
        s=R.uniform(2,8)
        while s<L[-1]-3:
            i=min(max(int(np.searchsorted(L,s)),1),len(c)-1);p=c[i];t=c[i]-c[i-1];t/=np.linalg.norm(t);nn=np.array((t[1],-t[0]))*sd;ok=False;n=R.choice(kinds)
            if hat(*p,jung)>.35:n='Jungle_Hut'
            for tr in range(4):
                x0,x1,y0,y1=FP[n][:4];o=w_+R.uniform(1.0,2.6)-y0;q=p+nn*o;yaw=math.degrees(math.atan2(-nn[0],-nn[1]))+R.uniform(-7,7)
                if li in(4,2,3) and np.hypot(*q)<215 or True:
                    if np.abs(q).max()<900 and build(n,q[0],q[1],yaw,False):ok=True;cnt+=1;break
                n=R.choice(kinds) if hat(*p,jung)<.35 else 'Jungle_Hut'
            s+=((x1-x0)+R.uniform(g0,g1)) if ok else 3
for q in [q for q in P if q['n'] in('Cottage_Stone','Cottage_Timber','Row_Houses','Long_House')]:
    if R.random()<.35:a=math.radians(q['yaw']);b=FP[q['n']][3]+R.uniform(3,6);k_=R.uniform(-3,3);build('Garden_Shed',q['x']-b*math.sin(a)+k_*math.cos(a),q['z']-b*math.cos(a)-k_*math.sin(a),q['yaw']+R.choice([90,-90,180]),False)
NB=len(P);say('buildings',NB,'on streets',cnt)
for r_,y,wet in pads:
    if wet:continue
    c=px(r_.mean(0)).astype(int);e=40;x0,x1,y0,y1=max(0,c[0]-e),min(RES,c[0]+e),max(0,c[1]-e),min(RES,c[1]+e);im=np.zeros((y1-y0,x1-x0),'u1');cv2.fillConvexPoly(im,((px(r_)-[x0,y0])*16).round().astype('i4'),255,cv2.LINE_8,4);d=cv2.distanceTransform(255-im,cv2.DIST_L2,5);sub=h[y0:y1,x0:x1];k=1-ss(.6,6.5+np.abs(sub-y)*.9,d);h[y0:y1,x0:x1]=sub*(1-k)+k*y
for k,wd in(('cobble',3.),('lane',2.6)): # keep the streets open after the ground under the houses was levelled
    sm=cv2.GaussianBlur(h,(0,0),2.2);a=(1-ss(-.4,wd,D[k]))*dry;h=h*(1-a)+a*sm
h-=.05*(1-ss(-.4,1.,D['lane']))*dry
gv=1-ss(8,16,np.hypot(X,Z-1));h=h*(1-gv)+gv*(.12+.03*n2);dk=1-ss(2,5,np.maximum(np.abs(X-6),np.abs(Z-34.5)));h=h*(1-dk)+dk*np.minimum(h,.05);st=1-ss(2.5,5,np.maximum(np.abs(X-3)-1,np.abs(Z+12)-5));h=h*(1-st)+st*.08
# ------------------------------------------------------------------ things
put('White_Stairs',3,-9.5,0,.06);put('Well',8,6.5,20,.10);put('Bonfire',0,2,0,.12);put('Dock',6,35,0,.16);put('Ferry',8.75,46.5,4,WATER-.12);put('Ferry_Post',7,61.2,180,0.)
for a in range(5):ang=a*72+20;put('Bench',3.4*math.sin(math.radians(ang)),2+3.4*math.cos(math.radians(ang)),ang)
for i in range(3):put('Small_Boat',-11.1+i*2.1,33,R.uniform(-4,4))
for x,z,y in((11.5,41,25),(-34,46,80),(40,47,100),(-100,49,60),(118,50,20),(690,150,10),(700,190,70),(660,180,120),(430,-560,30),(455,-585,100),(-480,58,80)):put('Small_Boat',x,z,y,WATER-.14)
put('Timber_Bridge',-72,47,0,.45);put('Stone_Bridge',98.6,-31.2,96,.30);put('Dock',676,124,-35,.16)
for x,z,y in((-12.2,-21.5,30),(-53,-14,80),(76,-33,10),(-6,-107,0),(-70,72,40),(0,-246,20),(414,-78,0),(436,-136,60),(-416,-40,0),(-172,116,0),(16,-396,0),(664,86,0),(398,-494,0)):put('Signpost',x,z,y)
for x,z,y in((482,-32,200),(474,-30,170),(466,-34,190),(-492,-12,180),(-12,-12.5,90),(660,84,130)):put('Tent_Stall',x,z,y)
for x,z,y in((-588,426,40),(-594,434,100),(130,-572,0),(122,-566,60),(140,-568,-40),(-430,-424,10),(224,440,0)):put(R.choice(['Tent_Small','Tent_Open']),x,z,y)
put('Well',502,-50,0);put('Well',-506,-32,0);put('Bonfire',-590,430,0);put('Bonfire',131,-566,0);put('Bonfire',406,-515,0)
def along(i,step,off,n,jy=0,skip=0.,s0=2,s1=None,yawo=90):
    k,w_,c=lines[i];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s=s0
    while s<min(s1 or 1e9,L[-1]-2):
        j=min(max(int(np.searchsorted(L,s)),1),len(c)-1);t=c[j]-c[j-1];t/=np.linalg.norm(t);q=c[j]+np.array((t[1],-t[0]))*off;a=math.degrees(math.atan2(t[0],t[1]));r_=np.array([(q[0]+u,q[1]+v) for u,v in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],'f4')
        if R.random()>skip and not hits(r_) and hat(*q,riv)>12 and hat(*q,stm)>6 and min(hat(*q,D[x]) for x in D)>.25:put(n,q[0],q[1],a+yawo+R.uniform(-jy,jy))
        s+=step
for i,o,n,sk,a,b in((2,3.4,'Field_Wall',.06,24,300),(2,-3.4,'Field_Wall',.12,30,300),(3,3.3,'Field_Wall',.15,6,160),(3,-3.3,'Fence',.15,6,260),(4,3.2,'Fence',.2,90,300),(4,-3.2,'Field_Wall',.2,60,260),(5,3.1,'Field_Wall',.15,8,None),(21,3.3,'Fence',.15,10,None),(24,-3.2,'Field_Wall',.3,4,120),(31,3.3,'Field_Wall',.2,6,140),(34,3.2,'Field_Wall',.35,200,None),(33,2.9,'Field_Wall',.5,300,None)):along(i,3.0,o,n,2,sk,a,b)
for i,o,st in((0,3.6,17),(0,-3.6,23),(1,3.2,19),(4,3.1,30),(6,-2.9,22),(8,2.9,24),(9,2.8,24),(10,2.8,24),(5,-2.9,24),(20,3.3,18),(20,-3.3,22),(22,2.9,26),(23,2.9,26),(30,3.1,18),(32,2.7,28),(21,-3.1,34),(28,2.7,30),(25,-2.2,24)):along(i,st,o,'Lantern_Post',0,0,9,260,-90 if o>0 else 90)
def wallrun(a,b,n='Field_Wall',skip=.05):
    d=math.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,int(d/3));yw=math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))+90
    for i in range(k):
        t=(i+.5)/k;x,z=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;r_=np.array([(x+u,z+v) for u,v in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],'f4')
        if R.random()>skip and not hits(r_) and hat(x,z,stm)>5 and hat(x,z,riv)>13 and min(hat(x,z,D[q]) for q in D)>.3:put(n,x,z,yw+R.uniform(-2,2))
F_=[((128,-88),(176,-84),(180,-126),(130,-124)),((192,-82),(232,-84),(230,-130),(188,-126)),((206,-12),(244,-20),(240,-48),(216,-44)),((-150,-20),(-196,-14),(-200,-58),(-156,-54)),((-84,16),(-124,18),(-122,34),(-88,36)),((24,-100),(66,-96),(70,-128),(26,-130)),
((250,-90),(330,-100),(326,-160),(246,-150)),((340,-110),(390,-120),(384,-180),(336,-172)),((300,-30),(370,-44),(372,10),(296,16)),((380,-30),(430,-26),(428,30),(378,28)),((560,-90),(630,-70),(640,-130),(566,-150)),((590,-40),(650,-20),(680,-60),(640,-66)),((470,50),(540,44),(550,90),(476,100)),
((-340,-60),(-400,-70),(-396,-130),(-330,-120)),((-580,-40),(-640,-10),(-660,-60),(-590,-90)),((-300,20),(-380,0),(-384,24),(-306,36)),((40,-260),(110,-270),(112,-340),(36,-334)),((-110,-240),(-40,-250),(-36,-200),(-106,-186)),((-40,-380),(-110,-372),(-116,-430),(-44,-440))]
fm=np.full_like(h,99.);soil=np.zeros_like(h)
for i,f in enumerate(F_):
    for a,b in zip(f,f[1:]+f[:1]):wallrun(a,b,R.choice(['Field_Wall','Field_Wall','Fence']))
    im=np.zeros((RES,RES),'u1');cv2.fillPoly(im,[px(f).round().astype('i4')],255);fm=np.where(im>0,-1.,fm)
    if i%3!=2:soil=np.maximum(soil,cv2.GaussianBlur((cv2.erode(im,np.ones((4,4)))/255).astype('f4'),(0,0),1.))
for i in(11,12,13):
    k,w_,c=lines[i];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    for s in np.arange(1.5,L[-1]-1,3.0):
        j=min(max(int(np.searchsorted(L,s)),1),len(c)-1);t=c[j]-c[j-1];q=c[j]
        if hat(*q)<.15 and hat(*q,riv)>11:put('Boardwalk',q[0],q[1],math.degrees(math.atan2(t[0],t[1])),max(-.18,hat(*q)+.16))
for p in [p for p in P[:NB] if FP[p['n']][4]>3.5 and not p['n'].startswith(('Ruin','Great','Old_F','Saint','Stone_T','Village','Net'))]:
    for _ in range(3 if p['n'] not in('Inn','Barn','Smithy','Roadside_Tavern','Guild_House','Saw_Mill') else 7):
        n=R.choice(['Barrel_Real','Crate_Real','Bucket_Real','Basket_A','Wood_Pile','Sacks','Barrel_Real','Stump','Hay_Heap' if p['n'] in('Barn','Smithy') else 'Crate_A','Barrel_Lying','Crate_B']);x0,x1,y0,y1=FP[p['n']][:4];sd=R.choice('lrf');bx,by=(x0-R.uniform(.4,.8),R.uniform(y0*.6,y1*.6)) if sd=='l' else (x1+R.uniform(.4,.8),R.uniform(y0*.6,y1*.6)) if sd=='r' else (R.uniform(x0*.8,x1*.8),y0+R.uniform(-.3,.15));a=math.radians(p['yaw']);c_,s_=math.cos(a),math.sin(a);x,z=p['x']-bx*c_-by*s_,p['z']+bx*s_-by*c_
        if min(hat(x,z,D[k]) for k in D)>.2:put(n,x,z,R.uniform(0,360) if n!='Wood_Pile' else p['yaw'])
for x,z,y in((-11.6,5.6,200),(13,-13.5,75),(-30,-19.8,95),(176,-58,40),(60,-18.5,70),(470,-52,100),(-470,-34,80),(-24,-318,20),(560,-52,40)):put('Cart',x,z,y)
for x,z in((-27,33.5),(22,33),(14,32),(660,100),(645,90),(420,-510)):put('Fish_Rack',x,z,R.uniform(-15,15))
for p in P:
    if p['y'] is None:p['y']=hat(p['x'],p['z'])-(.03 if p['n']!='Village_Gate' else 0)
    p['y']=round(float(p['y']),3)
say('things',len(P))
# ------------------------------------------------------------------ ground colours
g=np.gradient(h,S/(RES-1));slope=np.hypot(*g);im=np.full((RES,RES),255,'u1')
for r_,y,w_ in pads:cv2.fillConvexPoly(im,(px(r_)*16).round().astype('i4'),0,cv2.LINE_8,4)
hd=cv2.distanceTransform(im,cv2.DIST_L2,5)
cob=np.clip(1-ss(-.5,.6,D['cobble']+.45*n2),0,1);cob=np.maximum(cob,1-ss(3,4.2,np.hypot(X-8,Z-6.5)+.4*n2));cob=np.maximum(cob,(1-ss(5.2,7,np.hypot(X,Z-2)+.5*n2))*.9);cob=np.maximum(cob,(1-ss(26,34,ab+2*n2))*.85)
lane=np.clip(1-ss(-.5,.7,D['lane']+.5*n2),0,1);foot=np.clip(1-ss(-.4,.6,D['foot']+.35*n2),0,1)*.9
mud=np.maximum(np.maximum(ss(-.05,-.5,h),(1-ss(.3,2.2,hd+.5*n2))*.85),np.clip(ss(1.2,2.1,n3)*.6,0,1));mud=np.maximum(mud,soil)
L8=['Grass','Path','Cobble','Mud','Leaves','Jungle','Needles','Cliff'];w0=np.zeros((8,RES,RES),'f4');w0[0]=1
def over(i,a):
    a=np.clip(a,0,1);
    for q in range(8):w0[q]*=1-a
    w0[i]+=a
over(4,ss(.2,1.4,n3*.6+nb*.5+.3*n2)*.75);over(6,pine*ss(-.6,.9,n3+.3*n2)*.9);over(5,jung*ss(-1.2,.4,n3+.4*n2));over(7,np.maximum(ss(.66,1.0,cv2.GaussianBlur(slope,(0,0),1.5)+.08*n2),ss(150,205,h+12*n1)*.75));over(3,mud*(1-ss(.5,1.,slope)));over(1,np.maximum(lane,foot));over(2,cob)
# ------------------------------------------------------------------ plants: species, then rows of x y z yaw scale
V_={}
clear=np.minimum(np.minimum(D['cobble'],D['lane']),D['foot']);free=(hd>2.2)&(clear>1.4)&(fm>0)&(np.hypot(X-3,Z+4)>17)&(riv>14)&(stm>4.5)&(brk>3.5)
def scatter(n,dens,per,smin,smax,sink=.1,ymin=.05,ymax=170,sl=.75,lowkey=1.):
    """dens 0..1 map, per = plants in 100 x 100 m at full density"""
    k=int(per*(S/100)**2);x,z=RG.uniform(-S/2+4,S/2-4,k),RG.uniform(-S/2+4,S/2-4,k);i,j=px(x).astype(int),px(z).astype(int);ok=(RG.random(k)<dens[j,i])&free[j,i]&(h[j,i]>ymin)&(h[j,i]<ymax)&(slope[j,i]<sl);x,z,i,j=x[ok],z[ok],i[ok],j[ok];q_=RG.uniform(smin,smax,len(x));u=px(x);v=px(z);a=u.astype(int);b=v.astype(int);fu,fv=u-a,v-b;y=(h[b,a]*(1-fu)+h[b,a+1]*fu)*(1-fv)+(h[b+1,a]*(1-fu)+h[b+1,a+1]*fu)*fv-sink*np.maximum(1,q_)-slope[j,i]*q_*(2.6 if 'Rock' in n or n=='Boulder' else .75)
    V_.setdefault(n,[]).append(np.stack([x,y,z,RG.uniform(0,360,len(x)),q_],1).astype('f4'))
grove=ss(.1,1.0,n3*.7+nb*.7);wild=ss(110,330,r0);tm=1-jung;meadow=tm*(1-pine)
scatter('Tree_Marsh',(1-ss(260,360,r0))*grove*(.25+.75*ss(60,160,r0)),18,.75,1.5);scatter('Oak',meadow*wild*np.clip(grove*1.3+.08,0,1),42,.8,1.6);scatter('Birch',meadow*wild*np.clip(grove+.05,0,1),14,.45,.75);scatter('Bush_A',meadow*grove,9,.18,.42,.05);scatter('Bush_C',meadow*(.3+.7*grove),9,.22,.5,.05)
pf=pine*(.45+.55*ss(-.8,.5,n3));scatter('Pine_Tall',pf,105,.42,.95,.3,sl=.95,ymax=165);scatter('Birch',pf,5,.45,.7);scatter('Bush_B',pf,10,.2,.45,.05);scatter('Fern',pf,40,.5,1.0,.03)
jf=jung*(.5+.5*ss(-1,.3,n3))*(lag>1.35)
for n,c_,a,b in(('Ceiba',48,1.0,2.2),('Copal',44,.9,2.0),('Palm_A',24,.8,1.4),('Palm_B',24,.8,1.4),('Palm_C',20,.8,1.4),('Bamboo_A',16,.6,1.0),('Bamboo_B',24,1.0,2.4),('Banana_A',26,.7,1.2),('Banana_B',22,.7,1.2),('Monstera',170,.6,1.6),('Fern',200,.7,1.8)):scatter(n,jf,c_,a,b,.1 if c_<60 else .03)
sh=(1-ss(1.2,2.0,lag))*(lag>1.02);scatter('Palm_Beach',sh,60,.7,1.2,.05,-.3);scatter('Palm_B',sh,40,.8,1.2,.1,0.)
wet=((h<.0)&(h>-.95));free2=free;free=(hd>2)&(clear>1.4);reed=wet*(.25+.75*ss(-.3,.8,n3));scatter('Reeds',reed*(1-jung*.6),150,.35,.62,.05,-1,.1);free=free2
scatter('Rock_Grey',np.clip(ss(.1,.5,M)+.04,0,1),9,.25,1.1,.6,ymax=260,sl=1.4);scatter('Rock_Square',np.clip(ss(.15,.6,M)+.03,0,1),7,.2,.9,.5,ymax=260,sl=1.4);scatter('Rock_Moss',np.clip(pine*.8+jung*.8+.06,0,1),8,.2,.8,.3,sl=1.);scatter('Jungle_Rock',jf,2.2,.15,.6,.8)
nr=np.clip((1-ss(16,26,riv))+(1-ss(6,12,stm))+(1-ss(5,11,brk)),0,1);scatter('Moss_Rocks_A',nr,40,.8,1.6,.05,-1.2);scatter('Moss_Rocks_B',nr,30,.8,1.6,.05,-1.2);scatter('Boulder',np.clip(nr+.03,0,1),18,.5,1.3,.05,-1.2);scatter('Rock_Beach',(1-ss(1.0,1.15,lake))*(lake>.85),14,.3,.9,.2,-1.5)
V_={k:np.concatenate(v) for k,v in V_.items()};say('plants',sum(len(v) for v in V_.values()),{k:len(v) for k,v in V_.items()})
gr=np.clip((w0[0]+.8*w0[4]+.25*w0[5]+.15*w0[6])*(h>-.3)*ss(.15,.9,hd)*ss(.1,.9,clear)*(soil<.2),0,1)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);np.savez('out/world.npz',h=h.astype('f4'),grass=gr.astype('f4'),n3=n3.astype('f4'),jung=jung.astype('f4'),pine=pine.astype('f4'));np.savez('out/plants.npz',**V_)
    for nme,ii in(('A',(2,1,0,3)),('B',(6,5,4,7))):cv2.imwrite(f'out/Ground_{nme}.png',(np.clip(np.dstack([w0[q] for q in ii])[::-1],0,1)*255).astype('u1'))   # A: R grass G path B cobble A mud / B: R leaves G jungle B needles A cliff
    json.dump(dict(size=S,res=RES,water=WATER,things=P,buildings=NB),open('out/world.json','w'),indent=0)
    col=dict(Grass=(60,98,78),Path=(95,140,175),Cobble=(165,170,175),Mud=(58,76,95),Leaves=(70,118,120),Jungle=(38,92,50),Needles=(48,72,62),Cliff=(120,124,128));v=sum(w0[i][...,None]*np.array(col[n],'f4') for i,n in enumerate(L8));sh_=np.clip(1+(g[1]-g[0])*.55,.45,1.6);v*=sh_[...,None];dp=np.clip((WATER-h)/5,0,1)[...,None];v=np.where((h<WATER)[...,None],np.array((150,118,72))*(1-dp*.5),v);v=np.clip(v,0,255).astype('u1')
    for n,A in V_.items():
        if n in('Fern','Monstera','Reeds','Bush_A','Bush_B','Bush_C') or 'Rock' in n or n=='Boulder':continue
        cc=(30,62,34) if n not in('Pine_Tall',) else (38,52,30);cc=(24,84,30) if n[:4] in('Ceib','Copa','Palm','Bamb','Bana') else cc
        for x,y,z,_,s in A:cv2.circle(v,tuple(int(a) for a in px((x,z))),2 if n!='Tree_Marsh' else 3,cc,-1,cv2.LINE_AA)
    for p in P[:NB]:cv2.fillConvexPoly(v,px(rect(p['n'],p['x'],p['z'],p['yaw'])).round().astype('i4'),(45,60,190) if 'Ruin' not in p['n'] else (120,110,120),cv2.LINE_AA)
    cv2.imwrite('r/world.png',v[::-1]);say('done',h.min(),h.max())
