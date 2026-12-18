s=open('world.py').read()
def cut(a,b,new,keep_b=True):
    global s
    i=s.index(a);j=s.index(b,i+1);s=s[:i]+new+s[j:]
def r(a,b,n=1):
    global s
    assert a in s,a[:90];s=s.replace(a,b,n)
# --- river and roads of the new map (0,0 is the green of Marrow's End; the map puts it at -950,-1310)
cut("river=[(","stream=[(","river=[(385,1120),(345,935),(170,665),(20,560),(-130,470),(-212,360),(-236,270),(-226,170),(-185,100),(-130,62),(-95,50),(-40,47),(6,47),(60,46),(110,54),(170,60),(260,92),(400,160),(560,215),(725,255),(1120,310)]\n")
r(";brook=[(404,-352),(428,-410),(436,-470),(444,-540)]",";brook=[(560,-1100),(600,-960),(680,-850),(820,-700),(1100,-520)]")
cut("('lane',2.3,[(97,-31),(118,-36)","('lane',2.0,[(-50,-10)","""('lane',2.2,[(97,-31),(118,-36),(142,-44),(166,-52),(196,-50),(236,-62),(290,-70),(400,-84),(620,-86),(820,-60),(1023,-20)]),
('cobble',2.9,[(-4,-104),(-6,-130),(8,-165),(55,-198),(170,-224),(320,-268),(500,-420),(695,-595),(800,-800),(850,-1023)]),
('lane',2.3,[(-8,-18),(-26,-17),(-50,-10),(-76,-2),(-104,6),(-132,4),(-160,4),(-200,-6),(-290,-50),(-400,-165),(-530,-232),(-660,-232),(-770,-200)]),
""")
i=s.index("# ---- the rest of the land (20 ...)");j=s.index("lines=[(k,w,catmull(p))")
s=s[:i]+"""# ---- the rest of the land (20 ...)
('cobble',2.9,[(-66,66),(-56,96),(-22,136),(30,200),(88,300),(170,430),(300,580),(420,760),(515,920),(545,1023)]),
('lane',2.2,[(-188,-2),(-236,60),(-292,180),(-400,350),(-530,505),(-625,640),(-690,712)]),
('lane',2.1,[(-690,712),(-790,560),(-880,330),(-970,120),(-1023,0)]),
('lane',2.2,[(-1023,-640),(-800,-735),(-565,-765),(-200,-690),(170,-625),(440,-605),(695,-595)]),
('foot',1.1,[(-770,-200),(-812,-190)]),('foot',1.1,[(-690,712),(-735,745),(-780,760)])]
"""+s[j:]
# --- the shape of the land
i=s.index("r0=np.hypot(X,Z+20)");j=s.index("w=10.5+1.6*n3")
s=s[:i]+"""r0=np.hypot(X,Z+20);edge=np.maximum(np.abs(X),np.abs(Z));poly=lambda P,g=14:cv2.GaussianBlur(cv2.fillPoly(np.zeros((RES,RES),'f4'),[px(catmull(P+P[:1],12)).round().astype('i4')],1.),(0,0),g)
GX,GZ=-830.,-170.;QX,QZ=-775.,800.
east=ss(.25,.8,poly([(455,20),(560,350),(800,420),(1100,430),(1300,0),(1100,-330),(710,-205)],22)+.10*nb)
oldw=ss(.15,.85,poly([(-470,1100),(-100,1250),(180,1100),(140,870),(-90,680),(-330,760)],30)+.10*nb);southw=ss(.15,.85,poly([(50,-800),(390,-690),(590,-900),(560,-1200),(150,-1290),(-100,-1090)],30)+.10*nb)
jung=np.zeros_like(X);pine=np.zeros_like(X);M=np.zeros_like(X)
roll=ss(150,480,r0)*(6+6.5*nw+3.*nb)*(1-.85*east)*(1-.9*(1-ss(30,170,riv)))
h=.55+.16*n1+.06*n2+ss(60,150,-Z)*(1-ss(300,500,-Z))*1.6+nb*1.0*ss(60,160,r0)*(1-ss(300,600,r0))+np.maximum(roll,0)
h+=7*oldw+9*southw*(1+.5*nb);moor=ss(-420,-760,X)*(1-ss(250,520,Z));h+=moor*(8+4*nw)+ss(-560,-1000,Z)*(10+7*nw)
h=np.maximum(h,.34+.08*n2);h=h*(.06+.94*ss(10,230,brk));h=np.maximum(h,.34+.08*n2);h=h*(1-east)+east*(-.34+.46*n3+.08*n2)
h+=9.5*(1-ss(14,62,np.hypot((X+112)/1.25,Z+62)))+6.5*(1-ss(10,60,np.hypot((X-185)/1.3,Z+55)))
# the hill of the Pale Choir: steep on the side that looks at the village, flat on top
gd=np.hypot((X-GX)*1.02,Z-GZ)+10*nb+5*n1;h+=56*(1-ss(58,300,gd))**1.15;k=1-ss(46,70,np.hypot(X-GX,Z-GZ));gt=float(np.median(h[np.hypot(X-GX,Z-GZ)<40]));h=h*(1-k)+k*gt
# the quarry ridge of Whitecut: a long back with a white bite taken out of it, cut in steps
qa=math.radians(35);u_=(X-QX)*math.cos(qa)+(Z-QZ)*math.sin(qa);v_=-(X-QX)*math.sin(qa)+(Z-QZ)*math.cos(qa);ridge=92*np.exp(-(u_/330)**2)*np.exp(-((v_-95)/120)**2)*(1+.12*nb)+14*np.exp(-((v_-95)/95)**2)*np.exp(-(u_/330)**2)*rdg
bite=1-ss(.80,1.02,np.hypot(u_/150,(v_-5)/118)+.05*nb+.03*n1);st_=np.clip((v_+8+8*nb)/23,0,6);step=(np.floor(st_)+ss(.80,1.,st_%1))*15.5;base=h.copy();h=h+ridge;h=h*(1-bite)+bite*np.minimum(h,8+step+.35*n1);chalk=np.clip(np.maximum(bite*ss(.0,.5,bite),0),0,1)
marsh=ss(8,30,Z-62)*(1-ss(150,235,Z+14*nb))*(1-ss(130,220,np.abs(X-95)+20*nb));h=h*(1-marsh)+marsh*(-.42+.50*n3)
h+=3.2*(1-ss(5,22,np.hypot(X-70,Z-128)))
lag=np.full_like(h,9.);lake=lag;ab=np.full_like(h,999.)
"""+s[j:]
# --- buildings that belong to other parts of the kingdom go away
i=s.index(" # Lowfield, the farm town");j=s.index("TOWN=['Cottage_Stone'")
s=s[:i]+""" # farms: a house, a barn, and small buildings around one yard
 *[(n,x+dx,z+dz,a) for x,z,q in((70,318,0),(440,742,1),(-452,404,2),(-262,-668,3),(-352,-100,4),(585,-470,5),(236,-268,6),(330,-118,7)) for n,dx,dz,a in([('Long_House',0,0,200),('Barn',-22,16,100),('Granary',18,14,10)],[('Manor_House',0,0,150),('Barn',24,-8,-70),('Granary',-4,26,0)],[('Cottage_Stone_Open',0,0,60),('Barn',-6,24,160),('Garden_Shed',12,10,0)],[('Long_House',0,0,20),('Granary',-18,-10,90),('Barn',20,-14,-20)],[('Cottage_Timber_Open',0,0,0),('Barn',-22,4,80),('Garden_Shed',10,12,0)],[('Long_House',0,0,120),('Barn',26,10,-60),('Granary',4,-24,200)],[('Cottage_Timber',0,0,170),('Barn',24,-6,-80)],[('Cottage_Stone',0,0,10),('Granary',16,-6,-90),('Garden_Shed',-11,-6,90)])[q]],
 # Whitecut, the quarry village
 ('Tower_House',-664,664,150),('Long_House',-700,668,200),('Saw_Mill',-748,718,30),('Watch_Tower',-600,596,140),
 # on the moor
 ('Ruin_Arches',-560,-330,40),('Ruin_Circle',-420,-470,0),('Ruin_Wall',-300,-420,70),('Saint_Statue',-742,-212,100),('Saint_Statue',-742,-186,100),('Ruined_Cottage',-640,-60,30),('Roadside_Tavern',300,-246,-150),('Watch_Tower',690,-560,30)):build(n,x,z,yaw)
P.append(dict(n='Pale_Choir',x=GX,z=GZ,yaw=79.3,y=None,s=1.));addbox(rect('Pale_Choir',GX,GZ,79.3,3))
"""+s[j:]
i=s.index("STREET={");j=s.index("\n",i);s=s[:i]+"STREET={0:(2,6,CITY),1:(2,6,CITY),4:(6,20,TOWN),5:(6,14,TOWN),8:(2,7,TOWN),9:(2,7,TOWN),10:(2,7,TOWN),6:(3,9,TOWN),2:(26,70,FARM),3:(14,40,FARM),17:(9,18,FARM),21:(8,20,TOWN)};REACH={3:175,2:330,4:215,21:(800,1300)}"+s[j:]
r("if np.abs(q).max()<900 and build(","if (lambda g_:g_ is None or (np.hypot(*q)<g_ if not isinstance(g_,tuple) else g_[0]<np.hypot(*q)<g_[1]))(REACH.get(li)) and np.abs(q).max()<900 and not view(q,FP[n][4]) and build(")
r("cnt=0\nfor li,","""cnt=0
# the view from the green to the cathedral stays open: no tall house close to that line
VX,VZ=2.,-5.;vl=math.hypot(GX-VX,GZ-VZ);vu=((GX-VX)/vl,(GZ-VZ)/vl)
def view(q,ht):a=(q[0]-VX)*vu[0]+(q[1]-VZ)*vu[1];b=abs(-(q[0]-VX)*vu[1]+(q[1]-VZ)*vu[0]);return 0<a<190 and b<13+a*.03 and hat(*q)+ht>1.5+a*.11
for li,""")
# --- loose things
import re
r("(690,150,10),(700,190,70),(660,180,120),(430,-560,30),(455,-585,100),(-480,58,80)","(250,82,60),(-196,108,130)");r(";put('Dock',676,124,-35,.16)","")
cut("for x,z,y in((-12.2,-21.5,30)","def along(","""for x,z,y in((-12.2,-21.5,30),(-53,-14,80),(76,-33,10),(-6,-107,0),(-60,74,40),(-186,2,20),(44,-196,0),(690,-588,0),(-684,704,0),(-172,116,0)):put('Signpost',x,z,y)
for x,z,y in((-12,-12.5,90),(14.5,-2.5,-80),(-676,690,120)):put('Tent_Stall',x,z,y)
put('Well',-680,684,0)
""")
i=s.index("for i,o,n,sk,a,b in((2,3.4");j=s.index("def wallrun(");s=s[:i]+"for i,o,st in((0,3.6,17),(0,-3.6,23),(1,3.2,19),(4,3.1,30),(6,-2.9,22),(8,2.9,24),(9,2.8,24),(10,2.8,24),(5,-2.9,24),(21,3.1,40)):along(i,st,o,'Lantern_Post',0,0,9,190,-90 if o>0 else 90)\n"+s[j:]
i=s.index("F_=[((128,-88)");j=s.index("for i in(11,12,13):")
s=s[:i]+"""# ------------------------------------------------------------------ farmland: long strips from the road or the river, and they share their walls
from scipy.spatial import cKDTree
BELT={2:'mud',3:'wheat',4:'moor',20:'hay',21:'stone',23:'south'};D0,D1,WID=112.,104.,74.
def dense(c):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s=np.arange(0,L[-1],2.);q=np.c_[np.interp(s,L,c[:,0]),np.interp(s,L,c[:,1])];t=np.gradient(q,axis=0);kn=np.ones(31)/31;t=np.stack([np.convolve(np.pad(t[:,i],15,mode='edge'),kn,'valid') for i in(0,1)],1);return q,s,t/np.linalg.norm(t,axis=1)[:,None]
SR=[(i,dense(lines[i][2]),lines[i][1]+2.2) for i in BELT]+[(99,dense(catmull(river)),17.)]
PT=np.concatenate([a[0] for _,a,_ in SR]);SS_=np.concatenate([a[1] for _,a,_ in SR]);TT=np.concatenate([a[2] for _,a,_ in SR]);LI=np.concatenate([np.full(len(a[0]),i) for i,a,_ in SR]);OF=np.concatenate([np.full(len(a[0]),o) for _,a,o in SR])
g_=np.gradient(cv2.GaussianBlur(h,(0,0),4));gs=np.hypot(*g_)
hd0=np.full((RES,RES),255,'u1')
for b in BX:cv2.fillConvexPoly(hd0,(px(b)*16).round().astype('i4'),0,cv2.LINE_8,4)
hd0=cv2.distanceTransform(hd0,cv2.DIST_L2,5)
can=(r0>118)&(np.hypot(X*.95,(Z-30)*.92)<800)&(gs<.24)&(h>.12)&(east<.35)&(marsh<.3)&(oldw<.3)&(southw<.3)&(np.hypot(X-GX,Z-GZ)>300)&(chalk<.02)&(np.hypot(X-QX,Z-QZ)>190)&(hd0>5)&(riv>17)&(stm>8)&(np.hypot(X+114,Z+66)>44)&(D['cobble']>2)&(D['lane']>1.8)&(D['foot']>1.2)&(np.hypot(X+690,Z-705)>70)
jj,ii=np.nonzero(can);pt=np.c_[X[can],Z[can]];dd,ix=cKDTree(PT).query(pt,workers=2);v=pt-PT[ix];sd=(TT[ix,0]*v[:,1]-TT[ix,1]*v[:,0]>0).astype(int);out=dd-OF[ix];row=(out>D0).astype(int);key=((LI[ix]*2+sd)*2+row)*100+((SS_[ix]+sd*31)//WID).astype(int);key=np.where((out>0)&(out<D0+D1),key,-1)
u,inv,ct=np.unique(key,return_inverse=True,return_counts=True);ok=(u>=0)&(ct>D0*WID*.22);LAB=np.full((RES,RES),-1,'i4');LAB[jj,ii]=np.where(ok[inv],inv,-1)
CROPS=dict(wheat=['wheat','wheat','wheat','soil','wheat','wheat','oats'],mud=['pasture','soil','pasture','turnip','pasture','pasture'],moor=['barley','soil','pasture','barley','pasture'],hay=['hay','oats','hay','orchard','hay','wheat'],stone=['pasture','pasture','turnip','pasture','barley'],south=['barley','pasture','soil','barley'],river=['meadow'])
EDGE=dict(wheat='hedge',mud='Fence',moor='Field_Wall',hay='hedge',stone='Field_Wall',south='hedge',river='ditch');CR_=np.full(len(u),'',object);BE=np.full(len(u),'',object)
for q_,k in enumerate(u):
    if not ok[q_]:continue
    l,sd_,rw,n_=k//400,k//200%2,k//100%2,k%100;b='river' if l==99 else BELT[l]
    if l==99 and rw:b='hay'
    BE[q_]=b;L_=CROPS[b];CR_[q_]=L_[(n_+rw*2+sd_*3)%len(L_)]
fieldof=lambda names:np.isin(np.where(LAB>=0,CR_[LAB],''),names)
CM={c:fieldof([c]) for c in('wheat','barley','oats','turnip','hay','soil','orchard','pasture','meadow')};ang=np.zeros((RES,RES),'f4');ang[jj,ii]=np.degrees(np.arctan2(TT[ix,0],TT[ix,1]))
say('fields',int(ok.sum()),{c:round(float(m.sum())/1e4,1) for c,m in CM.items()},'ha')
K3=np.ones((3,3),'u1');Lf=LAB.astype('f4');bd=(cv2.dilate(Lf,K3)!=cv2.erode(Lf,K3))&(D['cobble']>3)&(D['lane']>2.6);bj,bi=np.nonzero(bd);bp=np.c_[X[bj,bi],Z[bj,bi]];bt=cKDTree(bp);left=np.ones(len(bp),bool);HED=[];nw_=0
blab=cv2.dilate(Lf,np.ones((5,5),'u1')).astype(int)
for q in RG.permutation(len(bp)):
    if not left[q]:continue
    nb_=bt.query_ball_point(bp[q],4.2);w_=bp[nb_]-bp[nb_].mean(0)
    if len(nb_)<5:left[q]=False;continue
    e_,vv=np.linalg.eigh(w_.T@w_);t=vv[:,1];line=e_[1]>6*e_[0]
    # walk both ways along the border so that the pieces stand end to end
    b_=BE[blab[bj[q],bi[q]]];ed=EDGE.get(b_,'hedge');stp=1.15 if ed=='hedge' else 3.0;c0=bp[nb_].mean(0)-((bp[nb_].mean(0)-bp[q])@t)*t
    for sg in(1,-1):
        c_=c0.copy() if sg==1 else c0-t*stp;d_=t*sg
        for _ in range(400):
            nn=bt.query_ball_point(c_,2.2)
            if not nn or not left[nn].any():break
            left[bt.query_ball_point(c_,1.75)]=False
            nn=bt.query_ball_point(c_,4.);z_=bp[nn]-bp[nn].mean(0);ee,v2=np.linalg.eigh(z_.T@z_);t2=v2[:,1];t2=t2 if t2@d_>0 else -t2;d_=d_*.4+t2*.6;d_/=np.linalg.norm(d_);x,z=c_;gate=R.random()<(.012 if ed=='hedge' else .035)
            if abs(x)<1000 and abs(z)<1000 and not gate:
                if ed=='hedge':HED.append((x+RG.normal(0,.12),z+RG.normal(0,.12)))
                elif ed!='ditch' and not hits(np.array([(x-.5,z-.5),(x+.5,z-.5),(x+.5,z+.5),(x-.5,z+.5)],'f4')):put(ed,x,z,math.degrees(math.atan2(d_[0],d_[1]))+90+R.uniform(-1.5,1.5));nw_+=1
            c_=c_+d_*stp
            if gate and ed=='hedge':c_=c_+d_*2.4
HED=np.array(HED);say('hedge plants',len(HED),'wall pieces',nw_)
di=cv2.GaussianBlur((bd&(blab>=0)&np.isin(np.where(blab>=0,BE[blab],''),['river'])).astype('f4'),(0,0),1.1);h-=np.clip(di*2.2,0,1)*.75
fm=np.where(LAB>=0,-1.,99.);soil=cv2.GaussianBlur(np.isin(np.where(LAB>=0,CR_[LAB],''),['soil','turnip','wheat','barley','oats']).astype('f4'),(0,0),1.)
"""+s[j:]
cut("for x,z,y in((-11.6,5.6,200)","for p in P:\n    if p['y'] is None","for x,z,y in((-11.6,5.6,200),(13,-13.5,75),(-30,-19.8,95),(176,-58,40),(60,-18.5,70),(90,312,100),(-340,-88,80),(470,740,20),(-720,722,40)):put('Cart',x,z,y)\nfor x,z in((-27,33.5),(22,33),(14,32)):put('Fish_Rack',x,z,R.uniform(-15,15))\n")
# --- ground: field soil and white stone take the places of jungle and pine needles
r("mud=np.maximum(mud,soil)","pass")
i=s.index("over(4,ss(.2,1.4");j=s.index("# ------------------------------------------------------------------ plants: species")
s=s[:i]+"""bm_=lambda names:cv2.GaussianBlur(np.isin(np.where(LAB>=0,BE[LAB],''),names).astype('f4'),(0,0),1.5)
past=cv2.GaussianBlur((CM['pasture']|CM['meadow']).astype('f4'),(0,0),1.5)
over(4,np.maximum(ss(.2,1.4,n3*.6+nb*.5+.3*n2)*.75,np.maximum(oldw,southw)*.9)*(1-past*.5));over(5,soil);over(3,bm_(['mud'])*past*ss(-.9,.5,n3*.7+.5*n2)*.95);over(3,moor*(1-np.clip(soil+past,0,1))*ss(.2,1.2,n3+.4*n2)*.5)
over(7,np.clip(ss(.66,1.0,cv2.GaussianBlur(slope,(0,0),1.5)+.08*n2),0,1)*(1-chalk));over(6,chalk*(1-.35*ss(.6,1.6,n3)));over(3,mud*(1-ss(.5,1.,slope))*(1-soil)*(1-chalk));over(1,np.maximum(lane,foot));over(2,cob)
"""+s[j:]
i=s.index("grove=ss(.1,1.0");j=s.index("V_={k:np.concatenate(v)")
s=s[:i]+"""# trees never grow in the open line between the village and the cathedral
def los(ax,az,wd,tall=1.):
    L=math.hypot(GX-ax,GZ-az);ux,uz=(GX-ax)/L,(GZ-az)/L;a=(X-ax)*ux+(Z-az)*uz;b=np.abs(-(X-ax)*uz+(Z-az)*ux);return (a>0)&(a<L-90)&(b<wd+a*.02)
gap=los(0,0,16)|los(-188,0,12)|los(-4,-108,14)|los(40,-190,14);tr=(~gap).astype('f4')
grove=ss(.1,1.0,n3*.7+nb*.7);wild=ss(110,330,r0);bare=(1-.92*moor)*(1-chalk)*tr;wood=np.maximum(oldw,southw)*tr
scatter('Tree_Marsh',np.clip(grove*(.25+.75*ss(60,160,r0))+.05,0,1)*bare*(1-wood),17,.9,2.0);scatter('Birch',wild*grove*bare*(1-wood),7,.45,.75);scatter('Bush_A',grove*bare,9,.18,.42,.05);scatter('Bush_C',(.25+.6*grove)*bare,8,.22,.5,.05)
scatter('Oak',wood,105,.85,1.6);scatter('Birch',wood,45,.45,.8);scatter('Pine_Tall',wood*ss(-.3,.6,nb),80,.4,.8,.3);scatter('Bush_B',wood,40,.2,.45,.05);scatter('Fern',wood,130,.6,1.2,.03)
scatter('Tree_Marsh',east*ss(.2,1.2,n3),3.,.7,1.1,.1,-.2)
def at(n,xz,smin,smax,yaw=None,sink=.06):
    x,z=xz[:,0],xz[:,1];a=px(x).round().astype(int);b=px(z).round().astype(int);V_.setdefault(n,[]).append(np.stack([x,h[b,a]-sink,z,RG.uniform(0,360,len(x)) if yaw is None else yaw[b,a],RG.uniform(smin,smax,len(x))],1).astype('f4'))
H_=HED[(D['cobble'][px(HED[:,1]).astype(int),px(HED[:,0]).astype(int)]>3)];w_=RG.random(len(H_));at('Hedge_A',H_[w_<.5],.25,.34);at('Hedge_C',H_[(w_>=.5)&(w_<.965)],.46,.62);t_=H_[w_>=.965];g2=gap[px(t_[:,1]).astype(int),px(t_[:,0]).astype(int)];at('Tree_Marsh',t_[~g2],.8,1.7,sink=.1)
def rows(n,mask,st,smin,smax,sink=.03):
    # plants in rows that follow the strip
    m=cv2.erode(mask.astype('u1'),np.ones((5,5),'u1'))>0;c_=np.arange(-S/2+3,S/2-3,st);gx,gz=np.meshgrid(c_,c_)
    for q_ in np.unique(LAB[m]):
        jb,ib=np.nonzero((LAB==q_)&m);a=math.radians(float(np.median(ang[jb,ib])));mx,mz=X[0,ib].mean(),Z[jb,0].mean();rr=max(np.ptp(ib),np.ptp(jb))*.75+st;e=np.arange(-rr,rr,st);U,V2=np.meshgrid(e,e);x=mx+U*math.cos(a)+V2*math.sin(a);z=mz-U*math.sin(a)+V2*math.cos(a);x,z=x.ravel(),z.ravel();k=(np.abs(x)<S/2-4)&(np.abs(z)<S/2-4);x,z=x[k],z[k];k=(m&(LAB==q_))[px(z).round().astype(int),px(x).round().astype(int)];x,z=x[k],z[k]
        if len(x):b=px(z).round().astype(int);a_=px(x).round().astype(int);V_.setdefault(n,[]).append(np.stack([x,h[b,a_]-sink,z,np.full(len(x),math.degrees(a)),RG.uniform(smin,smax,len(x))],1).astype('f4'))
rows('Crop_Wheat',CM['wheat'],2.9,.97,1.05);rows('Crop_Barley',CM['barley'],2.9,.95,1.05);rows('Crop_Oats',CM['oats'],2.9,.95,1.05);rows('Crop_Turnip',CM['turnip'],2.9,.95,1.05);rows('Tree_Marsh',CM['orchard'],8.5,.42,.56,.08);rows('Crop_Hay',CM['hay'],2.9,.95,1.1)
rd2=np.minimum(np.minimum(D['cobble'],D['lane']),D['foot']+.4);gz,gx=np.meshgrid(np.arange(-S/2+3,S/2-3,1.5),np.arange(-S/2+3,S/2-3,1.5),indexing='ij');gx=(gx+RG.uniform(-.8,.8,gx.shape)).ravel();gz=(gz+RG.uniform(-.8,.8,gz.shape)).ravel();a_=px(gx).round().astype(int);b_=px(gz).round().astype(int)
vg=(w0[0]+w0[4]>.55)&(h>.02)&(slope<.42)&(hd>1.3)&(rd2>1.5)&((rd2<15)|((past>.5)&(rd2<48))|(r0<70));k_=vg[b_,a_]&(RG.random(len(gx))<np.where(rd2<15,.95,.8)[b_,a_]);V_['Crop_Grass']=[np.stack([gx,h[b_,a_]-.04,gz,RG.uniform(0,360,len(gx)),RG.uniform(.8,1.25,len(gx))],1)[k_].astype('f4')]
wet=((h<.0)&(h>-.95));free2=free;free=(hd>2)&(clear>1.4);scatter('Reeds',np.clip(wet*(.25+.75*ss(-.3,.8,n3))+(di>.12)*.8,0,1),150,.35,.62,.05,-1,.3);free=free2
scatter('Rock_Grey',np.clip(moor*.5+.02+chalk*.8,0,1),7,.2,.8,.5,ymax=260,sl=1.4);scatter('Rock_Square',np.clip(moor*.35+chalk,0,1),9,.2,.9,.5,ymax=260,sl=1.4);scatter('Rock_Moss',np.clip(wood*.8+.03,0,1),8,.2,.8,.3,sl=1.)
nr=np.clip((1-ss(16,26,riv))+(1-ss(6,12,stm))+(1-ss(5,11,brk)),0,1);scatter('Moss_Rocks_A',nr,30,.8,1.6,.05,-1.2);scatter('Moss_Rocks_B',nr,20,.8,1.6,.05,-1.2);scatter('Boulder',np.clip(nr+.02+moor*.2,0,1),14,.5,1.3,.05,-1.2)
"""+s[j:]
r("*(soil<.2),0,1)","*(soil<.2)*(1-chalk),0,1)")
r("jung=jung.astype('f4'),pine=pine.astype('f4')","crop=LAB.astype('i4')");r("Jungle=(38,92,50),Needles=(48,72,62)","Jungle=(52,92,128),Needles=(205,212,214)")
s=s.replace("out/world.npz","out4/world.npz").replace("out/plants.npz","out4/plants.npz").replace("out/Ground_","out4/Ground_").replace("out/world.json","out4/world.json").replace("os.makedirs('out'","os.makedirs('out4'").replace("r/world.png","r/world4.png")
r("    for n,A in V_.items():\n","    CC=dict(Crop_Grass=(60,110,80),Crop_Wheat=(70,170,215),Crop_Barley=(90,160,170),Crop_Oats=(70,140,120),Crop_Turnip=(60,110,70),Crop_Hay=(80,150,130))\n    for n,A in V_.items():\n        if n in CC:\n            for x,y,z,_,s in A:cv2.circle(v,tuple(int(a) for a in px((x,z))),1,CC[n],-1)\n    for x,z in HED:cv2.circle(v,tuple(int(a) for a in px((x,z))),1,(30,60,34),-1)\n    for p in P:\n        if p['n'] in('Field_Wall','Fence'):cv2.circle(v,tuple(int(a) for a in px((p['x'],p['z']))),1,(200,205,208) if p['n']=='Field_Wall' else (60,90,120),-1)\n    for n,A in V_.items():\n        if n in CC:continue\n")
r("FP['MB']=[-3.8,3.8,-3.6,3.3]","FP['MB']=[-3.8,3.8,-3.6,3.3];FP['Pale_Choir']=[-20,20,-34,34,84,0]")
r("build('Inn',-19.5,-2,90)","build('Inn',-21.5,11.5,90)");r("build('Tall_House',-17.5,14.5,110)","build('Tall_House',-42,-34,20)")
r("    for nme,ii in(('A',(2,1,0,3))","    np.save('out4/straw.npy',cv2.GaussianBlur((CM['wheat']|CM['barley']).astype('f4'),(0,0),1.));np.save('out4/w0.npy',w0.astype('f4'))\n    for nme,ii in(('A',(2,1,0,3))")

# ================================================================== the wall round Marrow's End
r("('foot',.9,[(36,-54),(58,-66),(80,-74),(104,-78),(128,-72),(142,-44)])","('foot',.9,[(36,-54),(58,-66),(80,-74),(104,-78),(122,-66),(122,-38)])")
r("('Roadside_Tavern',300,-246,-150)","('Inn',300,-246,-150)")
r("('Ruined_Cottage',62,-150,20),","('Ruined_Cottage',86,-190,20),")
r("P.append(dict(n='Village_Gate',x=-3.3,z=-91,yaw=176,y=None,s=1.));addbox(rect('Village_Gate',-3.3,-91,176,.5))","""WALLS=[];GATES=[]
def onroad(i,p):
    c=lines[i][2];d=np.hypot(*(c-np.array(p)).T);k=int(np.clip(d.argmin(),1,len(c)-2));t=c[k+1]-c[k-1];t/=np.linalg.norm(t);return c[k],t
def bank(x,off=15.2):
    # the village side of the river at this x
    z=np.arange(-60,140,.5);v=np.array([hat(x,a,riv) for a in z]);k=v.argmin();g=[a for a,b in zip(z[:k],v[:k]) if b>=off];return g[-1]
def gate(i,p,out):
    q,t=onroad(i,p);t=t if t@np.array(out,float)>0 else -t;yaw=math.degrees(math.atan2(-t[0],-t[1]))+180;s_=np.array((t[1],-t[0]));GATES.append((q,yaw));P.append(dict(n='Village_Gate',x=float(q[0]),z=float(q[1]),yaw=yaw,y=None,s=1.));addbox(rect('Village_Gate',q[0],q[1],yaw,.6));return q-s_*4.0,q+s_*4.0
def ends(a,b,prev):return (a,b) if np.hypot(*(a-prev))<np.hypot(*(b-prev)) else (b,a)
gW=gate(4,(-168,3),(-1,0));gS=gate(3,(0,-146),(0,-1));gE=gate(2,(137,-43),(1,0))
bx=-72.;q=np.array((bx,29.2));GATES.append((q,0.));P.append(dict(n='Village_Gate',x=bx,z=29.2,yaw=0.,y=None,s=1.));addbox(rect('Village_Gate',bx,29.2,0,.6));gB=(q+[-4.,0],q+[4.,0])
A=np.array;wend=A((-168.,bank(-168,9)));a0,a1=ends(*gW,wend);line1=[wend,a0];b0,b1=ends(*gS,A((-60,-148)));line2=[a1,A((-164,-50.)),A((-150,-94.)),A((-118,-128.)),A((-64,-146.)),b0]
c0,c1=ends(*gE,A((138,-96.)));line3=[b1,A((58,-140.)),A((114,-126.)),A((139,-98.)),c0];eend=A((133.,bank(133)));line4=[c1,A((136.,0.)),eend]
wx=94.;wz=bank(wx,16.5);line5=[eend,A((wx+10,bank(wx+10)+.5)),A((wx+5.9,wz))];line6=[A((wx-5.9,wz)),A((wx-12,bank(wx-12))),A((58.,bank(58)-.5))]
line7=[A((-40.,bank(-40)-2.0)),A((-54,bank(-54)-2.4)),gB[1]];line8=[gB[0],A((-92,bank(-92))),A((-120,bank(-120))),A((-146,bank(-146))),wend]
RING=[wend,a0,a1,*line2[1:-1],b0,b1,*line3[1:-1],c0,c1,A((136.,0.)),eend,A((wx,wz)),A((58.,bank(58)-.5)),A((6,33.)),A((-40.,bank(-40)-2.0)),A((bx,29.2)),A((-120,bank(-120)))]
RINGM=cv2.fillPoly(np.zeros((RES,RES),'u1'),[px(A(RING)).round().astype('i4')],1);RINGD=np.where(RINGM>0,-cv2.distanceTransform(RINGM,cv2.DIST_L2,5),cv2.distanceTransform(1-RINGM,cv2.DIST_L2,5))
inring=lambda x,z:hat(x,z,RINGD)
TOW=[wend,line2[1],line2[3],line2[4],line3[1],line3[3],line4[1],eend,line6[-1],line7[0]]
for t in TOW:a_=2.9;addbox(A([t+[-a_,-a_],t+[a_,-a_],t+[a_,a_],t+[-a_,a_]],'f4'))
for l_ in(line1,line2,line3,line4,line5,line6,line7,line8):
    WALLS.append(l_)
    for a,b in zip(l_[:-1],l_[1:]):
        d=(b-a)/np.linalg.norm(b-a);n_=A((d[1],-d[0]))*1.3;m_=max(1,int(np.linalg.norm(b-a)/8))
        for i in range(m_):p,q=a+(b-a)*i/m_,a+(b-a)*(i+1)/m_;addbox(A([p-n_,q-n_,q+n_,p+n_],'f4'))
P.append(dict(n='Village_Wall_Water',x=wx,z=wz,yaw=180.,y=.32,s=1.));addbox(A([(wx-6,wz-1.5),(wx+6,wz-1.5),(wx+6,wz+1.5),(wx-6,wz+1.5)],'f4'))""")
# streets with houses: in the village only inside the wall, on the farm roads only well outside it
r("if (lambda g_:g_ is None","if not(li!=21 and (-7<inring(*q)<45 or(li not in(2,4,3) and inring(*q)>0))) and (lambda g_:g_ is None")
r("build('Garden_Shed',q['x']-b*math.sin(a)+k_*math.cos(a)","abs(inring(q['x']-b*math.sin(a),q['z']-b*math.cos(a)))>5 and build('Garden_Shed',q['x']-b*math.sin(a)+k_*math.cos(a)")
# the pieces of the wall, on the finished ground
r("NB=len(P);say('buildings',NB","WALLAT=len(P);say('buildings',len(P)")
r("# ------------------------------------------------------------------ things\n","""# ------------------------------------------------------------------ the village wall
for t in TOW:P.append(dict(n='Village_Wall_Tower',x=float(t[0]),z=float(t[1]),yaw=round(R.choice((0,90,180,270))+0.,1),y=max(min(hat(t[0]+a,t[1]+b) for a in(-2.5,2.5) for b in(-2.5,2.5)),-.2),s=1.))
wc=0
for l_ in WALLS:
    for a,b in zip(l_[:-1],l_[1:]):
        L=np.linalg.norm(b-a);d=(b-a)/L;m_=max(1,round(L/4.));st=L/m_;yw=math.degrees(math.atan2(d[0],d[1]))+90;n_=A((d[1],-d[0]))
        mid=(a+b)/2;side=inring(*(mid+n_*6));yw+=0 if side<0 else 180   # battlements look outward
        ys=[max(np.mean([hat(*(a+d*st*(i+u))) for u in(.1,.5,.9)]),.1) for i in range(m_)];ys=[(ys[i]*2+ys[max(0,i-1)]+ys[min(m_-1,i+1)])/4 for i in range(m_)]
        # two pieces share one height, so the wall goes up and down in clear steps
        ys=[float(np.mean(ys[i//2*2:i//2*2+2])) for i in range(m_)]
        for i in range(m_):c=a+d*st*(i+.5);P.append(dict(n='Village_Wall',x=float(c[0]),z=float(c[1]),yaw=yw,y=round(ys[i],3),s=1.,sx=round(st/4.*1.012,4)));wc+=1
        for i in range(m_+1):
            if i%2==0 or i==m_:
                c=a+d*st*i;near_=ys[max(0,i-1):i+1]
                if min(np.hypot(*(c-t)) for t in TOW)<2.6 or min(np.hypot(*(c-g[0])) for g in GATES)<4.6:continue
                P.append(dict(n='Village_Wall_Pier',x=float(c[0]),z=float(c[1]),yaw=yw,y=round(max(near_),3),s=1.))
NB=len(P);say('wall pieces',wc,'buildings',NB)
# ------------------------------------------------------------------ things
""")
r("'Dock'],W","'Dock'],W") if "'Dock'],W" in s else None
# ================================================================== field borders: whole lines, post to post
i=s.index("K3=np.ones((3,3),'u1');Lf=LAB");j=s.index("HED=np.array(HED)")
s=s[:i]+"""K3=np.ones((3,3),'u1');Lf=LAB.astype('f4');bd=(cv2.dilate(Lf,K3)!=cv2.erode(Lf,K3))&(D['cobble']>3)&(D['lane']>2.6);HED=[];nw_=0;blab=cv2.dilate(Lf,np.ones((5,5),'u1')).astype(int)
# the outline of each field: straight sides, and a side that two fields share is built once
BP=[];OWN=[];KD=None;SEG=[]
hard=lambda x,z:abs(x)>1000 or abs(z)>1000 or hat(x,z,D['cobble'])<2.2 or hat(x,z,D['lane'])<1.9 or hat(x,z,D['foot'])<1.1 or hat(x,z,riv)<15 or hat(x,z,stm)<6 or hat(x,z,brk)<7 or hat(x,z,hd0)<4.5 or hat(x,z,RINGD)<9 or hat(x,z,east)>.35 or hat(x,z,h)<.05
cells=[q_ for q_ in range(len(u)) if ok[q_]];cells.sort(key=lambda q_:-ct[q_]);prio=dict(wheat=0,hay=0,south=0,moor=1,stone=1,mud=1,river=2);cells.sort(key=lambda q_:prio[BE[q_]])
def simp(p,e):return cv2.approxPolyDP(p.astype('f4').reshape(-1,1,2),e,False)[:,0].astype(float)
for q_ in cells:
    ed=EDGE.get(BE[q_],'hedge');m_=(LAB0==q_).astype('u1');m_=cv2.morphologyEx(m_,cv2.MORPH_CLOSE,np.ones((9,9),'u1'));m_=cv2.morphologyEx(m_,cv2.MORPH_OPEN,np.ones((9,9),'u1'));cs,_=cv2.findContours(m_,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if cv2.contourArea(c)<700:continue
        p=c[:,0].astype(float)-S/2;n_=len(p)
        # start in a corner, so that corners stay corners
        hull=cv2.approxPolyDP(c,6,True)[:,0];k0=int(np.hypot(*(c[:,0]-hull[0]).T).argmin());p=np.roll(p,-k0,0);p=np.vstack([p,p[:1]])
        used=np.zeros(len(p),bool)
        if BP:
            KD=cKDTree(np.vstack(BP));dd,_=KD.query(p);used=dd<4.5
        # runs that nobody has built yet
        k=0
        while k<len(p):
            if used[k]:k+=1;continue
            e=k
            while e<len(p) and not used[e]:e+=1
            run=p[k:e];k0_,k=k,e
            if len(run)<8:continue
            L=simp(run,2.4)
            if KD is not None: # both ends join the line that is already there
                for end in(0,-1):
                    if (end==0 and k0_>0) or (end==-1 and e<len(p)):
                        dn,ix_=KD.query(L[end]);
                        if dn<9:L[end]=KD.data[ix_]
            SEG.append((ed,L));fine=[]
            for a,b in zip(L[:-1],L[1:]):w_=max(1,int(np.hypot(*(b-a))/1.));fine+=[a+(b-a)*t/w_ for t in range(w_)]
            BP.append(np.array(fine+[L[-1]]))
NODE=set()
def post(n,p):
    key=(round(p[0]*1.2),round(p[1]*1.2))
    if key in NODE:return
    NODE.add(key);put(n,p[0],p[1],R.uniform(0,90) if n=='Fence_Post' else 0.)
for ed,L in SEG:
    if ed=='ditch':continue
    for a,b in zip(L[:-1],L[1:]):
        l_=float(np.hypot(*(b-a)))
        if l_<1.4:continue
        d=(b-a)/l_
        if ed=='hedge':
            k=max(1,round(l_/1.15));gap_=R.randrange(8,max(9,k-8)) if k>40 else -9
            for i in range(k):
                c=a+d*l_*(i+.5)/k
                if abs(i-gap_)<3 or hard(*c):continue
                HED.append((c[0]+RG.normal(0,.10),c[1]+RG.normal(0,.10)))
            continue
        k=max(1,round(l_/3.));st=l_/k;yw=math.degrees(math.atan2(d[0],d[1]))+90;gate_=R.randrange(2,k-2) if k>9 else -1;good=[not(i==gate_ or hard(*(a+d*st*(i+.5))) or hard(*(a+d*st*i)) or hard(*(a+d*st*(i+1)))) for i in range(k)]
        # no lonely pieces
        i=0
        while i<k:
            if good[i]:
                e=i
                while e<k and good[e]:e+=1
                if e-i<2 and k>2 and i>0 and e<k:good[i:e]=[False]*(e-i)
                i=e
            else:i+=1
        for i in range(k):
            if not good[i]:continue
            c=a+d*st*(i+.5);put(ed,c[0],c[1],yw,None,st/3.);nw_+=1
            for e_,q in((i-1,a+d*st*i),(i+1,a+d*st*(i+1))):
                if e_<0 or e_>=k or not good[e_]:post('Fence_Post' if ed=='Fence' else 'Field_Wall_End',q)
"""+s[j:]
# fields know their shape also where a house stands, and they stay away from the village wall
r("&(np.hypot(X+690,Z-705)>70)\n","&(np.hypot(X+690,Z-705)>70)&(RINGD>12)\ncan0=(RINGD>12)&(h>.12)&(east<.35)&(marsh<.3)&(oldw<.3)&(southw<.3)&(np.hypot(X-GX,Z-GZ)>300)&(chalk<.02)&(np.hypot(X-QX,Z-QZ)>190)&(riv>17)&(stm>8)&(np.hypot(X+690,Z-705)>70)&(np.hypot(X*.95,(Z-30)*.92)<800)&(D['cobble']>2)&(D['lane']>1.8);can=can&can0\n")
r("can=(r0>118)&","can=")
r("LAB[jj,ii]=np.where(ok[inv],inv,-1)\n","LAB[jj,ii]=np.where(ok[inv],inv,-1)\nj0_,i0_=np.nonzero(can0&~can);LAB0=LAB.copy();dn_,in_=cv2.distanceTransformWithLabels((LAB<0).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lu=np.zeros(in_.max()+1,'i4')-1;zz=LAB>=0;lu[in_[zz]]=LAB[zz];LAB0[j0_,i0_]=np.where(dn_[j0_,i0_]<26,lu[in_[j0_,i0_]],-1)\n")
r("if p['n'] in('Field_Wall','Fence')","if p['n'] in('Field_Wall','Fence','Village_Wall')")
r("[(-160,10),(-166,28),(-160,44)]","[(-156,8),(-158,26),(-150,38)]")

r("(R.uniform(x0*.8,x1*.8),y0+R.uniform(-.3,.15))","(R.choice((R.uniform(x0*.92,x0*.72),R.uniform(x1*.72,x1*.92))),y0-R.uniform(.35,.6))")
r("for p in P:\n    if p['y'] is None","""# nothing stands inside something else: move it to the side, or take it away
SM={'Barrel_Real','Crate_Real','Bucket_Real','Basket_A','Basket_B','Wood_Pile','Sacks','Stump','Hay_Heap','Crate_A','Crate_B','Barrel_Lying','Cart','Tent_Stall','Signpost','Lantern_Post','Fish_Rack','Bench','Garden_Shed'}
def foot_(p,x=None,z=None,g=0.):
    x0,x1,y0,y1=FP[p['n']][:4];a=math.radians(p['yaw']);c_,s_=math.cos(a),math.sin(a);x=p['x'] if x is None else x;z=p['z'] if z is None else z;return np.array([(x-bx*c_-by*s_,z+bx*s_-by*c_) for bx,by in((x0-g,y0-g),(x1+g,y0-g),(x1+g,y1+g),(x0-g,y1+g))],'f4')
keep=[p for i,p in enumerate(P) if i<NB or p['n'] not in SM];FT=[(foot_(p),np.array((p['x'],p['z'])),max(FP[p['n']][1]-FP[p['n']][0],FP[p['n']][3]-FP[p['n']][2])) for p in keep if p['n'] in FP and p['n'] not in('Fence','Field_Wall','Fence_Post','Field_Wall_End')];gone=mov=0;out=[]
for p in [p for i,p in enumerate(P) if i>=NB and p['n'] in SM]:
    sz=max(FP[p['n']][1]-FP[p['n']][0],FP[p['n']][3]-FP[p['n']][2]);near_=[f for f in FT if np.hypot(*(f[1]-(p['x'],p['z'])))<(f[2]+sz)*.75+2.2]
    def free_(x,z):
        q=foot_(p,x,z,.06);return all(cv2.intersectConvexConvex(q,f[0])[0]<.004 for f in near_) and (abs(x-p['x'])+abs(z-p['z'])<.01 or min(hat(x,z,D[k]) for k in D)>.25)
    done=False
    for rr in(0,.2,.4,.6,.8,1.0,1.3,1.6,2.):
        for a in range(1 if rr==0 else 12):
            x,z=p['x']+rr*math.cos(a*math.pi/6),p['z']+rr*math.sin(a*math.pi/6)
            if free_(x,z):done=True;break
        if done:break
    if not done:gone+=1;continue
    mov+=rr>0;p['x'],p['z']=round(float(x),3),round(float(z),3);out.append(p);FT.append((foot_(p),np.array((x,z)),sz))
P=keep+out;say('moved apart',mov,'taken away',gone)
for p in P:
    if p['y'] is None""")
# last word for the ground under each house: flat, right up to the walls
r("h-=.05*(1-ss(-.4,1.,D['lane']))*dry","""for r_,y,wet in pads:
    if wet:continue
    c=px(r_.mean(0)).astype(int);e=40;x0,x1,y0,y1=max(0,c[0]-e),min(RES,c[0]+e),max(0,c[1]-e),min(RES,c[1]+e);im=np.zeros((y1-y0,x1-x0),'u1');cv2.fillConvexPoly(im,((px(r_)-[x0,y0])*16).round().astype('i4'),255,cv2.LINE_8,4);d=cv2.distanceTransform(255-im,cv2.DIST_L2,5);sub=h[y0:y1,x0:x1];k=1-ss(.2,2.2+np.abs(sub-y)*.7,d);k*=ss(-.2,.8,np.minimum(D['cobble'],D['lane'])[y0:y1,x0:x1]);h[y0:y1,x0:x1]=sub*(1-k)+k*y
h-=.05*(1-ss(-.4,1.,D['lane']))*dry""")
r("wend=A((-168.,bank(-168,9)))","wend=A((-168.,bank(-168,12)))")
open('world4.py','w').write(s)
