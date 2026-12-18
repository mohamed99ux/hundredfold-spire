import sys;sys.path.insert(0,'/home/claude/plan')
from data3 import COAST,ISLES,LAKE,LAGOON,RIVERS,CITY,TOWNS,VILLAGES,SPECIAL,CLANS,CR,ROADS,BRIDGES,REG,MOUNT,MOUNT2,MOUNT3,STAT,COUNT,zone,ZONES,farmland,FM
from data3 import P as PLACES
from data2 import road_dir
import cairocffi as C,numpy as np,cv2,math,random
R=random.Random(5);W,H=5060,3990;MP=3600;HF=3072;OX,OY,K=110,190,MP/6144;Q=.7324/K
X=lambda x:OX+(x+HF)*K
Y=lambda z:OY+(HF-z)*K
T=lambda p:(X(p[0]),Y(p[1]))
rng=np.random.default_rng(3)
def fb(lo,seed,h=H,w=W):
    r=np.random.default_rng(seed);o=np.zeros((h//4,w//4),'f4')
    for k in range(5):n=lo*2**k;o+=cv2.resize(r.standard_normal((int(n*h/w)+2,n+2)).astype('f4'),(w//4,h//4),interpolation=cv2.INTER_CUBIC)/1.7**k
    o=(o-o.mean())/o.std();return cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC)
def smooth(P,closed=False,n=10):
    P=[np.array(p,float) for p in P];Q=(P[-1:]+P+P[:2]) if closed else ([2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]);o=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+([] if closed else [P[-1]])
px=lambda P:np.array([T(p) for p in P]).round().astype('i4')
# ---------------- painted ground
pap=fb(5,1);fine=fb(90,2);img=np.zeros((H,W,3),'f4')+np.array((163,199,222),'f4') # BGR parchment
land=np.zeros((H,W),'u1');coast=smooth(COAST);cv2.fillPoly(land,[px([(-HF,HF)]+coast+[(-HF,-HF)])],255)
for x,z,a,b in ISLES:cv2.fillPoly(land,[px(smooth([(x+a*math.cos(t)*R.uniform(.75,1.15),z+b*math.sin(t)*R.uniform(.75,1.15)) for t in np.arange(0,6.28,.6)],True))],255)
lakeP=smooth([(LAKE[0]+LAKE[2]*math.cos(t)*R.uniform(.85,1.1),LAKE[1]+LAKE[3]*math.sin(t)*R.uniform(.85,1.1)) for t in np.arange(0,6.28,.45)],True);cv2.fillPoly(land,[px(lakeP)],0)
lagP=smooth([(LAGOON[0]+LAGOON[2]*math.cos(t)*R.uniform(.85,1.15),LAGOON[1]+LAGOON[3]*math.sin(t)*R.uniform(.85,1.15)) for t in np.arange(0,6.28,.7)],True);cv2.fillPoly(land,[px(lagP)],0)
for w,p in RIVERS.values():
    q=smooth(p)
    for i,(a,b) in enumerate(zip(q[:-1],q[1:])):cv2.line(land,tuple(px([a])[0].tolist()),tuple(px([b])[0].tolist()),0,max(3,int(w*K*(.55+.6*i/len(q))*1.15)),cv2.LINE_AA)
frame=np.zeros((H,W),'u1');frame[OY:OY+MP,OX:OX+MP]=255;sea=(land<128)&(frame>0)
def wash(poly,col,a,soft=26,key=0):
    m=np.zeros((H//2,W//2),'u1');cv2.fillPoly(m,[(px(smooth(poly,True))/2).astype('i4')],255);m=cv2.resize(cv2.GaussianBlur(m,(0,0),soft),(W,H)).astype('f4')/255;m=np.clip((m-.5+.12*fine+.06*pap)*3.2+.5,0,1)*a*(.85+.15*np.clip(pap,-1,1));m=m[...,None];img[:]=img*(1-m)+np.array(col[::-1],'f4')*m
img[land>0]=(150,194,205);wash([(-HF,-HF),(-HF,HF),(2250,HF),(2250,-HF)],(206,199,150),.55,40)
for r_,c_,a in(('moor',(176,160,122),.75),('pine',(104,126,96),.80),('oldwood',(128,148,96),.75),('kingswood',(132,154,92),.75),('marsh',(134,156,128),.8),('jungle',(78,124,66),.86),('vines',(170,160,92),.7),('southwood',(128,148,96),.75),('birch',(146,164,104),.7)):wash(REG[r_],c_,a)
for p in(MOUNT,MOUNT2,MOUNT3):wash(p,(168,158,144),.85,30)
d=cv2.distanceTransform(sea.astype('u1'),cv2.DIST_L2,5);deep=np.clip(d/260,0,1)[...,None];S_=np.array((176,168,122),'f4')*(1-deep)+np.array((140,118,72),'f4')*deep;m=cv2.GaussianBlur(sea.astype('f4'),(0,0),1.0)[...,None];img=img*(1-m)+S_*m
for k,a in((9,.50),(21,.34),(38,.22),(60,.14)):
    l=np.exp(-((d-k)/1.5)**2)*a*sea;img=img*(1-l[...,None])+np.array((235,240,232),'f4')*l[...,None]
ed=np.exp(-(cv2.distanceTransform((land>127).astype('u1'),cv2.DIST_L2,5)/9)**2)*(land>127)*.35;img*=(1-ed[...,None]*np.array((.5,.4,.3)))
out=(frame==0);img[out]=(168,203,224);img*=(1+.035*pap+.022*fine)[...,None]
yy,xx=np.mgrid[0:H,0:W];v=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));img*=(1-.42*np.exp(-v/90.))[...,None]*np.array((.97,1,1.0))
bg=np.dstack([np.clip(img,0,255).astype('u1'),np.full((H,W),255,'u1')]);buf=np.ascontiguousarray(bg)
sf=C.ImageSurface.create_for_data(bytearray(buf.tobytes()),C.FORMAT_ARGB32,W,H,W*4);c=C.Context(sf);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_cap(C.LINE_CAP_ROUND)
INK=(.20,.13,.08)
def col(r,g,b,a=1):c.set_source_rgba(r,g,b,a)
def path(P,close=False):
    c.new_path()
    for p in P:c.line_to(*p)
    if close:c.close_path()
def stroke(w,k=INK,a=1):c.set_line_width(w);col(*k,a);c.stroke()
def wob(P,s=1.):return [(x+R.gauss(0,s),y+R.gauss(0,s)) for x,y in P]
c.save();c.rectangle(OX,OY,MP,MP);c.clip()
for q_,cl in((coast,False),(lakeP,True),(lagP,True)):path([T(p) for p in q_],cl);stroke(4)
for x,z,a,b in ISLES:pass
cn,_=cv2.findContours((land>127).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
for q in cn:
    q=q[:,0,:][::3].astype(float)
    if len(q)>8:path([tuple(p) for p in q],True);stroke(2.6)
inp=lambda P,x,z:cv2.pointPolygonTest(np.array(P,'f4').reshape(-1,1,2),(float(x),float(z)),True)
# ---------------- keep-out circles so that symbols never run over each other
KO=[(CITY['x'],CITY['z'],CITY['r']+50)]+[(x,z,r+62) for _,x,z,r,_ in TOWNS+VILLAGES]+[(x,z,155) for _,x,z,_ in SPECIAL]+[(x,z,CR+75) for _,x,z,_ in CLANS]+[(q[3],q[4],62) for q in PLACES]
RP=[smooth(p) for _,p in ROADS]+[smooth(p) for _,p in RIVERS.values()];RA=np.concatenate([np.array(p) for p in RP])
def free(x,z,m=0,rd=32):
    i,j=int(X(x)),int(Y(z));
    if not(0<=j<H and 0<=i<W) or land[j,i]<128:return False
    return all(math.hypot(x-a,z-b)>r+m for a,b,r in KO) and np.hypot(RA[:,0]-x,RA[:,1]-z).min()>rd+m
G=[] # (bottom y, draw)
def mountain(x,y,s):
    h=s*R.uniform(.95,1.35);w=s*R.uniform(.80,1.0);t=R.uniform(-.12,.12)*w;L=[(x-w,y)];n=7
    for i in range(1,n):u=i/n;L.append((x-w+(w+t)*u+R.gauss(0,s*.035),y-h*u**1.12+R.gauss(0,s*.03)))
    pk=(x+t,y-h);Q=[]
    for i in range(1,n):u=i/n;Q.append((x+t+(w-t)*u+R.gauss(0,s*.035),y-h*(1-u)**1.12+R.gauss(0,s*.03)))
    Q.append((x+w,y));ridge=[pk]+[(x+t+s*(.10*i+R.uniform(-.08,.05)),y-h*(1-i/4.6)) for i in range(1,4)]+[(x+t+s*.30,y)]
    path(L+[pk]+Q,True);g=C.LinearGradient(x,y-h,x,y);g.add_color_stop_rgba(0,.86,.83,.77,1);g.add_color_stop_rgba(.6,.74,.68,.58,1);g.add_color_stop_rgba(1,.69,.65,.50,.0);c.set_source(g);c.fill()
    path(ridge+[(x+w,y)]+Q[::-1],True);g=C.LinearGradient(x,y-h,x,y);g.add_color_stop_rgba(0,.36,.29,.24,.62);g.add_color_stop_rgba(1,.40,.33,.26,.0);c.set_source(g);c.fill()
    path(L+[pk]+Q);stroke(3.1)
    path(ridge[:4]);stroke(1.8)
    for k in range(5):u=R.uniform(.15,.75);a=(x+t+(w-t)*u*.92,y-h*(1-u)*.97);path([a,(a[0]-s*.05,a[1]+s*.16),(a[0]-s*.02,a[1]+s*.26)]);stroke(1.3,a=.65)
def tree(x,y,s,kind):
    if kind=='pine':
        path([(x,y),(x,y-s*.3)]);stroke(2.4)
        path([(x-s*.36,y-s*.22),(x,y-s*1.35),(x+s*.36,y-s*.22)],True);col(.25,.36,.27);c.fill_preserve();stroke(1.7);path([(x+s*.02,y-s*1.25),(x+s*.33,y-s*.25),(x+s*.05,y-s*.25)],True);col(.12,.20,.15,.55);c.fill()
    elif kind=='palm':
        path([(x,y),(x+s*.10,y-s*.5),(x+s*.05,y-s*.95)]);stroke(3.2,(.36,.25,.14))
        for a in(-2.9,-2.4,-1.9,-1.2,-.7,-.2):path([(x+s*.05,y-s*.95),(x+s*.05+math.cos(a)*s*.32,y-s*.98+math.sin(a)*s*.26),(x+s*.05+math.cos(a)*s*.58,y-s*.84+math.sin(a)*s*.12)]);stroke(3.4,(.13,.33,.13))
    else:
        g_=dict(oak=((.47,.55,.28),(.27,.35,.16)),jungle=((.26,.46,.20),(.12,.27,.10)),dry=((.60,.54,.32),(.38,.33,.18)),orch=((.55,.58,.28),(.40,.40,.18)))[kind];path([(x,y),(x,y-s*.4)]);stroke(2.6)
        c.new_path()
        for dx,dy,r in((-.22,-.52,.25),(.22,-.5,.25),(0,-.78,.29)):c.new_sub_path();c.arc(x+dx*s,y+dy*s,r*s,0,6.29)
        col(*INK);c.set_line_width(3);c.stroke_preserve();col(*g_[0]);c.fill();c.new_path()
        for dx,dy,r in((.25,-.46,.18),(.10,-.68,.18)):c.new_sub_path();c.arc(x+dx*s,y+dy*s,r*s,0,6.29)
        col(*g_[1],.6);c.fill()
fb_=lambda P_:((np.array(P_,float)+HF)/6144*1536).round().astype('i4');FB=np.where(cv2.dilate(FM.astype('u1'),np.ones((5,5),'u1'))>0,255,0)
HEDGE=(.25,.33,.15)
L_,CR_,S1,O1,RV=[np.ascontiguousarray(a[::-1]) for a in farmland(MP)]
PAL=np.array([(219,184,92),(163,176,96),(160,130,90),(163,186,108),(186,174,104),(176,180,102)],'f4');on=L_>=0;im=np.zeros((MP,MP,3),'f4');im[on]=PAL[CR_[on]]
def shade(m,a):im[m]*=(1-a)
ar=on&(CR_<3);shade(ar&((S1//25).astype(int)%2==1),.07);rnd=np.random.default_rng(8).uniform(-.055,.055,4000);im[on]*=(1+rnd[L_[on]%4000])[:,None]
ln=lambda v,p,w:np.abs((v+p/2)%p-p/2)<w
m=ar&ln(S1,12.5,1.15);im[m]*=.80
vi=on&(CR_==4)&ln(O1,15,3.0)&((S1%9)<6.2);im[vi]=(92,112,50)
orc=on&(CR_==5)&(np.hypot((S1%25)-12.5,(O1%25)-12.5)<7.6);im[orc]=(86,116,50)
im*=(1+.05*fine[OY:OY+MP,OX:OX+MP])[...,None]
# walls: where two cells meet. Beside the river the wall line is a ditch with water
k3=np.ones((3,3),'u1');Lf=L_.astype('f4');edge=((cv2.dilate(Lf,k3)!=cv2.erode(Lf,k3))&cv2.dilate(on.astype('u1'),k3).astype(bool)).astype('u1')
wall=cv2.GaussianBlur(cv2.dilate(edge,np.ones((2,2),'u1')).astype('f4'),(0,0),.8)
ditch=cv2.GaussianBlur((RV&(O1<165)&ln(S1+0,50,2.0)&(CR_==3)).astype('f4'),(0,0),.8)
im=im*(1-ditch[...,None]*.85)+np.array((104,158,172),'f4')*ditch[...,None]*.85
w_=np.clip(wall*1.15,0,1)[...,None];im=im*(1-w_)+np.array((62,80,38),'f4')*w_;al=np.clip(np.maximum(cv2.GaussianBlur(on.astype('f4'),(0,0),.8),wall*1.15),0,1)
arr=np.dstack([im[...,2]*al,im[...,1]*al,im[...,0]*al,al*255]).clip(0,255).astype('u1');fs=C.ImageSurface.create_for_data(bytearray(np.ascontiguousarray(arr).tobytes()),C.FORMAT_ARGB32,MP,MP,MP*4);c.set_source_surface(fs,OX,OY);c.paint()
ey,ex=np.nonzero(edge);pick=np.random.default_rng(4).permutation(len(ex))[:520]
for i_ in sorted(pick,key=lambda i_:ey[i_]):x,y=OX+ex[i_],OY+ey[i_];c.new_path();c.arc(x,y-4,R.uniform(4.2,7),0,6.29);col(.34,.45,.19);c.fill_preserve();stroke(1.3)
sy_,sx_=np.nonzero(on&(CR_==3)&(edge==0));pick=np.random.default_rng(6).permutation(len(sx_))[:210]
for i_ in pick:c.new_path();c.save();c.translate(OX+sx_[i_],OY+sy_[i_]);c.scale(1,.65);c.arc(0,0,4.4,0,6.29);c.restore();col(.97,.95,.88);c.fill_preserve();stroke(1.2)
nf=len(np.unique(L_))-1;TRACK=[]
for q in PLACES:
    if q[1] not in('inn','hermit','mine'):continue
    d_,an,n_=road_dir(q[3],q[4])
    if 30<d_<500:TRACK.append(((q[3],q[4]),n_,an))
for poly,s0,s1,st in((MOUNT,62,122,124),(MOUNT2,56,98,118),(MOUNT3,50,84,110)):
    xs=[p[0] for p in poly];zs=[p[1] for p in poly]
    for z in np.arange(min(zs),max(zs),st*.80):
        for x in np.arange(min(xs),max(xs),st*1.28):
            xx_,zz_=x+R.uniform(-.45,.45)*st,z+R.uniform(-.35,.35)*st;e=inp(poly,xx_,zz_)
            if e>2 and free(xx_,zz_,18,40) and free(xx_,zz_+55,-30,12):s=s0+(s1-s0)*min(1,e/330)*R.uniform(.8,1.15);G.append((Y(zz_),mountain,(X(xx_),Y(zz_),s)))
def forest(poly,kinds,st,s,dens=1.,edge=0):
    xs=[p[0] for p in poly];zs=[p[1] for p in poly]
    for z in np.arange(min(zs),max(zs),st*.8):
        for x in np.arange(min(xs),max(xs),st):
            a,b=x+R.uniform(-.5,.5)*st,z+R.uniform(-.5,.5)*st
            if inp(poly,a,b)>edge+R.gauss(0,14) and R.random()<dens and free(a,b,4,24):G.append((Y(b),tree,(X(a),Y(b),s*R.uniform(.85,1.2),R.choice(kinds))))
forest(REG['jungle'],['jungle','jungle','palm'],58,37);forest(REG['pine'],['pine'],56,35);forest(REG['kingswood'],['oak'],58,33);forest(REG['oldwood'],['oak','dry','pine'],60,33,.92);forest(REG['southwood'],['oak','oak','pine'],60,33,.95);forest(REG['birch'],['oak','pine'],70,31,.8);forest(REG['moor'],['dry'],250,26,.4);forest(REG['vines'],['orch'],110,20,.3)
forest([(-3040,1050),(-1575,960),(-1350,1650),(-2100,1650),(-3040,1350)],['pine'],96,32,.6);forest([(-1350,1620),(450,2070),(500,2500),(-300,2070),(-1350,1860)],['pine'],108,32,.55);forest([(600,1770),(2160,1770),(2160,3000),(1425,3000),(1440,2250)],['pine','oak'],150,31,.4)
for _ in range(1900): # single trees along the open country
    x,z=R.uniform(-3000,2500),R.uniform(-3000,3000)
    if free(x,z,8,36) and FB[tuple(np.clip(fb_((x,z))[::-1],0,1535))]==0 and all(inp(REG[k],x,z)<-20 for k in REG) and all(inp(p,x,z)<-30 for p in(MOUNT,MOUNT2,MOUNT3)) and R.random()<.5:G.append((Y(z),tree,(X(x),Y(z),28,R.choice(('oak','oak','dry')))))
def reeds(x,y):
    for k in range(5):path([(x+k*6-12,y),(x+k*6-12+R.uniform(-4,4),y-R.uniform(12,22))]);stroke(1.8,(.25,.33,.18))
    path([(x-20,y+4),(x+20,y+4)]);stroke(1.6,(.30,.42,.48),.8)
for _ in range(460):
    x,z=R.uniform(-495,900),R.uniform(-1680,-780)
    if inp(REG['marsh'],x,z)>10 and free(x,z,6,26) and all(math.hypot(X(x)-a[0],Y(z)-a[1])>46 for k,f_,a in G if f_ is reeds):G.append((Y(z),reeds,(X(x),Y(z))))
# ---------------- roads under the symbols
for a,b,an in TRACK:
    m_=((a[0]+b[0])/2+R.uniform(-14,14),(a[1]+b[1])/2+R.uniform(-14,14));path([T(p) for p in smooth([a,m_,b])]);c.set_dash([7,6]);stroke(3.6,(.40,.27,.14));c.set_dash([])
for kind in('lane','great'):
    for k,p in ROADS:
        if k!=kind:continue
        q=[T(a) for a in smooth(p)];path(q)
        if k=='great':stroke(15,(.30,.19,.10));path(q);stroke(9.5,(.93,.82,.58))
        else:c.set_dash([15,10]);stroke(5.2,(.33,.20,.10));c.set_dash([])
for x,z in BRIDGES:
    a,b=X(x),Y(z);near=RA[np.hypot(RA[:,0]-x,RA[:,1]-z).argsort()[:1]][0];best=None
    for k,p in ROADS:
        q=np.array(smooth(p));i=np.hypot(q[:,0]-x,q[:,1]-z).argmin();dd=math.hypot(*(q[i]-(x,z)))
        if best is None or dd<best[0]:i=min(max(i,1),len(q)-2);best=(dd,q[i+1]-q[i-1],q[i])
    t=best[1]/np.hypot(*best[1]);tx,ty=t[0],-t[1];a,b=X(best[2][0]),Y(best[2][1])
    for s in(-1,1):path([(a-tx*26-ty*s*11,b-ty*26+tx*s*11),(a+tx*26-ty*s*11,b+ty*26+tx*s*11)]);stroke(5)
# ---------------- houses, towers, churches
def house(x,y,s,roof=(.70,.25,.16),wall=(.93,.87,.74),rev=False):
    w,h,d=s*.62,s*.42,s*.62;f=-1 if rev else 1
    path([(x-f*w*.5,y),(x-f*w*.5,y-h),(x-f*w*.5+f*d*.36,y-h-s*.40),(x-f*w*.5+f*d*.72,y-h),(x-f*w*.5+f*d*.72,y)],True);col(*wall);c.fill_preserve();stroke(2.2)
    path([(x-f*w*.5+f*d*.72,y-h),(x-f*w*.5+f*d*.36,y-h-s*.40),(x+f*w*.75,y-h-s*.40),(x+f*w*1.1,y-h)],True);col(*roof);c.fill_preserve();stroke(2.2)
    path([(x-f*w*.5+f*d*.72,y),(x-f*w*.5+f*d*.72,y-h),(x+f*w*1.1,y-h),(x+f*w*1.1,y)],True);col(wall[0]*.82,wall[1]*.80,wall[2]*.76);c.fill_preserve();stroke(2.2)
def towr(x,y,w,h,top='cren',k=(.80,.75,.66),roof=(.34,.38,.44)):
    path([(x-w/2,y),(x-w/2,y-h),(x+w/2,y-h),(x+w/2,y)],True);col(*k);c.fill_preserve();stroke(2.5);path([(x+w*.12,y),(x+w*.12,y-h),(x+w/2,y-h),(x+w/2,y)],True);col(.25,.18,.14,.28);c.fill()
    if top=='cren':
        for i in range(3):c.rectangle(x-w*.6+i*w*.45,y-h-w*.28,w*.30,w*.30);col(*k);c.fill_preserve();stroke(1.9)
    else:path([(x-w*.65,y-h),(x,y-h-w*1.5),(x+w*.65,y-h)],True);col(*roof);c.fill_preserve();stroke(2.4)
def church(x,y,s,roof=(.34,.38,.44)):house(x+s*.2,y,s*1.1,roof,(.84,.79,.70));towr(x-s*.42,y+2,s*.34,s*1.05,'cone',roof=roof)
RED=[(.70,.25,.16),(.62,.22,.15),(.75,.31,.19),(.55,.21,.16)]
def cluster(x,z,r,kind,n):
    pts=[]
    if kind=='street': # houses line the road that runs through, round a green in the middle
        for k,p in ROADS:
            q=smooth(p,n=26)
            for i in range(1,len(q)-1):
                a=q[i]
                if math.hypot(a[0]-x,a[1]-z)<r*.95:
                    t=q[i+1]-q[i-1];t/=np.hypot(*t)
                    for s in(-1,1):b=a+np.array((-t[1],t[0]))*s*(43);pts.append((b[0],b[1],s))
    elif kind=='ring':
        for i in range(14):t=i/14*6.283;pts.append((x+r*.72*math.cos(t),z+r*.60*math.sin(t),1))
        for i in range(7):t=i/7*6.283+.3;pts.append((x+r*.36*math.cos(t),z+r*.30*math.sin(t),1))
    else:
        for i in range(n*60):t=R.random()*6.28;u=r*.85*math.sqrt(R.random());pts.append((x+u*math.cos(t),z+u*.8*math.sin(t),1))
    o=[];R.shuffle(pts)
    for a,b,s in pts:
        if len(o)<n and land[int(Y(b)),int(X(a))]>127 and math.hypot(a-x,b-z)>33 and all(abs(a-p[0])>41 or abs(b-p[1])>31 for p in o) and np.hypot(RA[:,0]-a,RA[:,1]-b).min()>27:o.append((a,b))
    return o
for nm,x,z,r,why in TOWNS+VILLAGES:
    big=r>=120;n=22 if big else 11;pts=cluster(x,z,r,'ring' if nm in("Redhill","Shepherd's Rest") else 'street',n)
    if len(pts)<n-3:
        for p in cluster(x,z,r,'fill',n):
            if len(pts)<n and all(abs(p[0]-q[0])>41 or abs(p[1]-q[1])>31 for q in pts):pts.append(p)
    rf=[(.55,.45,.26),(.48,.40,.24)] if nm in('Rootwater','Reedham','Canopy') else [(.45,.33,.24),(.38,.29,.22)] if nm=='Pinewatch' else [(.36,.38,.42),(.42,.36,.34)] if nm in('Ironhollow','Whitecut','Greywall') else RED
    if nm=="Marrow's End":
        wx_,wy_,rx_,ry_=X(x)+4,Y(z)+10,112,88;ins=lambda a,b,f=.74:math.hypot((X(a)-wx_)/rx_,(Y(b)-wy_)/ry_)<f
        pts=[p for p in pts if ins(*p)]
        for p in [(x+u*math.cos(t),z+u*.8*math.sin(t)) for u in range(45,200,12) for t in np.arange(u*.1,6.28+u*.1,.45)]:
            if len(pts)<19 and ins(*p) and math.hypot(p[0]-x,p[1]-z)>60 and all(abs(p[0]-q[0])>40 or abs(p[1]-q[1])>31 for q in pts) and np.hypot(RA[:,0]-p[0],RA[:,1]-p[1]).min()>25:pts.append(p)
        ST=(.80,.75,.66);nv=20;V_=[(wx_+rx_*math.cos(t),wy_+ry_*math.sin(t)) for t in np.arange(nv)*2*math.pi/nv]
        def piece(a,b):
            path([a,b,(b[0],b[1]-17),(a[0],a[1]-17)],True);col(*ST);c.fill_preserve();stroke(2.4);L_s=math.hypot(b[0]-a[0],b[1]-a[1]);k_=max(2,int(L_s/10))
            for i in range(k_):u=(i+.5)/k_;c.rectangle(a[0]+(b[0]-a[0])*u-3,a[1]+(b[1]-a[1])*u-22.5,6,6);col(*ST);c.fill_preserve();stroke(1.4)
        for i in range(nv):
            a,b=V_[i],V_[(i+1)%nv]
            if i in(16,17):continue # the harbour stays open to the river
            G.append((max(a[1],b[1])+(1 if math.sin((i+.5)*2*math.pi/nv)>0 else -30),piece,(a,b)))
        hit=[]
        for k,p in ROADS: # a gate where each road comes in
            q=[T(a) for a in smooth(p,n=40)];e=[math.hypot((a[0]-wx_)/rx_,(a[1]-wy_)/ry_) for a in q]
            for i in range(len(q)-1):
                if (e[i]-1)*(e[i+1]-1)<0 and all(math.hypot(q[i][0]-g[0],q[i][1]-g[1])>30 for g in hit):hit.append(q[i])
        print('gates',hit)
        def gate_(x,y):
            path([(x-17,y+4),(x-17,y-27),(x+17,y-27),(x+17,y+4)],True);col(*ST);c.fill_preserve();stroke(2.5);path([(x-21,y-27),(x-12,y-43),(x+12,y-43),(x+21,y-27)],True);col(.70,.25,.16);c.fill_preserve();stroke(2.3);c.new_path();c.arc(x,y-9,8,math.pi,0);c.line_to(x+8,y+4);c.line_to(x-8,y+4);c.close_path();col(.16,.10,.07);c.fill()
        for i in(0,2,4,6,8,10,12,14,16,18):
            if all(math.hypot(V_[i][0]-g[0],V_[i][1]-g[1])>34 for g in hit):G.append((V_[i][1]+(4 if i<11 else -20),towr,(V_[i][0],V_[i][1]+3,17,30,'cone',ST,(.70,.25,.16))))
        for g in hit:G.append((g[1]+(8 if g[1]>wy_ else -14),gate_,g))
    for a,b in pts:G.append((Y(b)+9,house,(X(a),Y(b)+9,31,R.choice(rf),(.93,.87,.74),R.random()<.5)))
    if nm in('Saltmere','Lowfield',"Marrow's End",'Ironhollow','Stillwater','Southgate','Southwick','Hillfoot'):G.append((Y(z)+15,church,(X(x),Y(z)+15,40)))
def city():
    x,y,r=X(CITY['x']),Y(CITY['z']),CITY['r']*K;e=[(x+r*math.cos(t)*(1+.05*math.sin(3*t)),y+r*.80*math.sin(t)*(1+.05*math.cos(2*t))) for t in np.arange(0,6.2832,.0628)]
    path(e,True);col(.88,.80,.62);c.fill()
    gates=[.32*6.283/6.283*0+1.72,0.07,3.07,4.75];n=18;top=[i for i in range(n)]
    def wallseg(i):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;P_=[(x+r*math.cos(t),y+r*.80*math.sin(t)) for t in np.linspace(a,b,6)];path(P_+[(p[0],p[1]-22) for p in P_[::-1]],True);col(.78,.72,.63);c.fill_preserve();stroke(2.4)
    for i in range(n//2,n):wallseg(i)
    for i in range(n//2,n+1):t=2*math.pi*i/n;towr(x+r*math.cos(t),y+r*.80*math.sin(t)+3,17,34)
    B=[];cx,cy=x-10,y-r*.36
    for _ in range(5000):
        a,u=R.random()*6.28,r*math.sqrt(R.random());p=(x+u*math.cos(a)*.90,y+u*math.sin(a)*.72+6)
        if len(B)<74 and math.hypot((p[0]-cx)/64,(p[1]-cy)/44)>1 and math.hypot((p[0]-x)/34,(p[1]-y-32)/21)>1 and math.hypot((p[0]-x-98)/46,(p[1]-y-2)/30)>1 and abs(p[0]-x-(p[1]-y)*.02)>9 and abs(p[1]-y-32)>8 and all(abs(p[0]-q[0])>25 or abs(p[1]-q[1])>18 for q in B):B.append(p)
    D_=[(p[1],lambda p=p:house(p[0],p[1],25,R.choice(RED),(.93,.87,.74),R.random()<.5)) for p in B]
    def castle():
        path([(cx-70,cy+30),(cx-46,cy-6),(cx+46,cy-6),(cx+72,cy+30)],True);col(.66,.62,.48);c.fill_preserve();stroke(2)
        for dx,w,h,t in((-44,18,58,'cone'),(44,18,58,'cone'),(-22,22,86,'cone'),(24,20,78,'cone'),(0,30,108,'cone')):towr(cx+dx,cy+12,w,h,t,roof=(.25,.32,.42))
        path([(cx-52,cy+24),(cx-52,cy+2),(cx+52,cy+2),(cx+52,cy+24)],True);col(.80,.75,.66);c.fill_preserve();stroke(2.5)
        for i in range(9):c.rectangle(cx-52+i*12.4,cy-5,7,8);col(.80,.75,.66);c.fill_preserve();stroke(1.6)
        c.new_path();c.arc(cx,cy+14,8,math.pi,0);c.line_to(cx+8,cy+24);c.line_to(cx-8,cy+24);c.close_path();col(.16,.10,.07);c.fill()
    D_+=[(cy+25,castle),(y+14,lambda:church(x+98,y+14,50)),(y+32,lambda:(c.new_path(),c.save(),c.translate(x,y+32),c.scale(1,.6),c.arc(0,0,27,0,6.29),c.restore(),col(.95,.88,.70),c.fill_preserve(),stroke(1.8),towr(x,y+36,7,24,'cone')))]
    for _,f_ in sorted(D_,key=lambda q:q[0]):f_()
    for i in range(0,n//2):wallseg(i)
    for i in range(0,n//2+1):t=2*math.pi*i/n;towr(x+r*math.cos(t),y+r*.80*math.sin(t)+3,17,34)
    for t in(1.63,):gx,gy=x+r*math.cos(t),y+r*.8*math.sin(t);towr(gx-15,gy+5,18,46);towr(gx+15,gy+5,18,46);c.new_path();c.arc(gx,gy-8,7,math.pi,0);c.line_to(gx+7,gy+4);c.line_to(gx-7,gy+4);c.close_path();col(.16,.10,.07);c.fill()
G.append((Y(CITY['z'])+CITY['r']*K*.8,lambda:city(),()))
def fort(x,y):
    for dx in(-34,34):towr(x+dx,y,22,50)
    path([(x-30,y),(x-30,y-30),(x+30,y-30),(x+30,y)],True);col(.80,.75,.66);c.fill_preserve();stroke(2.6);c.new_path();c.arc(x,y-12,9,math.pi,0);c.line_to(x+9,y);c.line_to(x-9,y);c.close_path();col(.16,.10,.07);c.fill()
def abbey(x,y):church(x+30,y-12,34);church(x-6,y,64,(.30,.34,.40));house(x+52,y+14,30,(.36,.38,.42))
def ruincity(x,y):
    for dx,dy,h in((-72,10,34),(-44,-26,50),(-10,14,28),(20,-30,58),(50,4,40),(78,-18,26),(-22,-46,30),(62,32,24),(-58,38,22)):
        a,b=x+dx,y+dy;path([(a-11,b),(a-11,b-h),(a-5,b-h+9),(a+1,b-h-4),(a+6,b-h+14),(a+11,b-h+8),(a+11,b)],True);col(.74,.70,.61);c.fill_preserve();stroke(2.2)
    for dx,dy in((-34,30),(30,34),(6,-8)):a,b=x+dx,y+dy;c.new_path();c.arc(a,b-16,12,math.pi,0);stroke(5);path([(a-12,b-16),(a-12,b)]);stroke(5);path([(a+12,b-16),(a+12,b)]);stroke(5)
def temple(x,y):
    for i,(w,h) in enumerate(((84,16),(62,16),(42,16),(24,14))):path([(x-w/2,y-i*16),(x-w/2+4,y-i*16-h),(x+w/2-4,y-i*16-h),(x+w/2,y-i*16)],True);col(.66,.67,.52);c.fill_preserve();stroke(2.3)
    path([(x-6,y),(x-5,y-64),(x+5,y-64),(x+6,y)],True);col(.24,.20,.14,.6);c.fill()
def manor(x,y):house(x+20,y-8,44);towr(x-26,y,20,46,'cone',roof=(.62,.22,.15));house(x-2,y+6,38)
CC=dict(dawn=(.86,.62,.12),warden=(.24,.46,.44),choir=(.95,.92,.86),hand=(.13,.11,.12));CD=dict(dawn=(.72,.46,.05),warden=(.14,.36,.35),choir=(.52,.20,.40),hand=(.13,.11,.12))
def arcw(x,y,w,h,k,o=(.16,.10,.07)):path([(x-w/2,y),(x-w/2,y-h*.6)]);c.curve_to(x-w/2,y-h,x+w/2,y-h,x+w/2,y-h*.6);c.line_to(x+w/2,y);c.close_path();col(*k);c.fill_preserve();stroke(2.4,o)
def wallseg(x0,y0,x1,y1,h,k):
    path([(x0,y0),(x0,y0-h),(x1,y1-h),(x1,y1)],True);col(*k);c.fill_preserve();stroke(2.6);n=max(2,int(abs(x1-x0)/13))
    for i in range(n):u=(i+.5)/n;c.rectangle(x0+(x1-x0)*u-3.5,y0+(y1-y0)*u-h-7,7,7);col(*k);c.fill_preserve();stroke(1.7)
def s_dawn(x,y):
    W=(.95,.92,.84);G_=(.84,.60,.14);c.new_path();c.save();c.translate(x,y+8);c.scale(1,.42);c.arc(0,0,104,0,6.29);c.restore();col(.72,.73,.46);c.fill_preserve();stroke(2.6)
    wallseg(x-70,y-22,x+70,y-22,18,(.84,.81,.73));house(x-38,y-4,40,G_,W);house(x+40,y-4,40,G_,W);towr(x,y+4,36,104,'cren',k=W)
    path([(x-9,y-104),(x-13,y-122),(x-4,y-118),(x,y-140),(x+6,y-120),(x+13,y-124),(x+9,y-104)],True);col(.98,.66,.14);c.fill_preserve();stroke(2)
    towr(x-72,y+16,24,54,'cone',k=W,roof=G_);towr(x+72,y+16,24,54,'cone',k=W,roof=G_);wallseg(x-62,y+20,x+62,y+20,24,W);arcw(x,y+20,24,28,(.40,.24,.12))
def s_warden(x,y):
    S=(.56,.59,.57);path([(x-104,y+22),(x-92,y-34),(x-64,y-64),(x-40,y-104),(x-8,y-88),(x+26,y-116),(x+56,y-70),(x+88,y-46),(x+106,y+22)],True);col(.60,.56,.50);c.fill_preserve();stroke(3)
    for a,b in(((x-40,y-104),(x-50,y-60)),((x+26,y-116),(x+40,y-74)),((x+88,y-46),(x+76,y-8))):path([a,b]);stroke(1.8,a=.6)
    towr(x-44,y+20,32,86,'cren',k=S);towr(x+44,y+20,32,86,'cren',k=S);wallseg(x-28,y+20,x+28,y+20,62,S);arcw(x,y+20,38,50,(.12,.13,.14));c.new_path();c.arc(x,y-4,7,0,6.29);col(.98,.78,.30);c.fill_preserve();stroke(1.8);path([(x,y-28),(x,y-11)]);stroke(1.8,(.8,.7,.5))
    house(x-84,y+18,28,(.28,.42,.42),(.74,.72,.64));house(x+84,y+18,28,(.28,.42,.42),(.74,.72,.64))
def s_choir(x,y):
    W=(.96,.95,.93);V=(.50,.24,.42);wallseg(x-92,y+4,x-40,y-14,17,(.78,.76,.76));wallseg(x+40,y-14,x+92,y+4,17,(.78,.76,.76));house(x+4,y-6,92,V,W)
    towr(x-34,y+14,28,100,'cone',k=W,roof=V);towr(x+34,y+14,28,100,'cone',k=W,roof=V);path([(x-21,y+16),(x-21,y-38),(x,y-72),(x+21,y-38),(x+21,y+16)],True);col(*W);c.fill_preserve();stroke(2.6);c.new_path();c.arc(x,y-30,10,0,6.29);col(*V);c.fill_preserve();stroke(2);arcw(x,y+16,18,28,(.22,.10,.18))
    for dx in(-76,-58,60,78):path([(x+dx-5,y+26),(x+dx-5,y+12),(x+dx,y+6),(x+dx+5,y+12),(x+dx+5,y+26)],True);col(*W);c.fill_preserve();stroke(1.8)
def s_hand(x,y):
    B=(.36,.33,.33);D_=(.14,.12,.13);house(x-52,y-12,46,D_,(.56,.50,.44));house(x+46,y-14,46,D_,(.56,.50,.44));towr(x+4,y+2,40,82,'cone',k=B,roof=D_)
    for a,b in((x-4,y-50),(x+12,y-50),(x+4,y-28)):c.rectangle(a-3,b,6,10);col(.96,.70,.25);c.fill_preserve();stroke(1.3)
    wallseg(x-80,y+16,x+70,y+16,24,B);arcw(x-6,y+16,22,26,(.10,.07,.07));towr(x-80,y+18,22,48,'cren',k=B);towr(x+70,y+18,22,48,'cren',k=B);house(x-30,y+36,30,D_,(.50,.42,.36));house(x+30,y+38,30,D_,(.50,.42,.36))
def emblem(k,x,y,s=1.):
    """the sign of the clan on a shield"""
    c.save();c.translate(x,y);c.scale(s,s);path([(-27,-30),(27,-30),(27,2)]);c.curve_to(27,20,10,31,0,37);c.curve_to(-10,31,-27,20,-27,2);c.close_path();col(.98,.95,.86);c.set_line_width(9);c.stroke_preserve();col(*CC[k]);c.fill_preserve();stroke(3);I=dict(dawn=(1,.97,.86),warden=(.95,.95,.88),choir=(.50,.18,.38),hand=(.90,.30,.20))[k]
    if k=='dawn':
        for i in range(8):a=i*math.pi/4;path([(14*math.cos(a-.2),14*math.sin(a-.2)),(23*math.cos(a),23*math.sin(a)),(14*math.cos(a+.2),14*math.sin(a+.2))],True);col(*I);c.fill()
        c.new_path();c.arc(0,0,11,0,6.29);col(*I);c.fill()
    elif k=='warden':path([(-20,0)]);c.curve_to(-9,-16,9,-16,20,0);c.curve_to(9,16,-9,16,-20,0);c.close_path();col(*I);c.fill();c.new_path();c.arc(0,0,7.5,0,6.29);col(*CC[k]);c.fill()
    elif k=='choir':path([(-12,-20),(4,-20),(13,-11),(13,18),(5,12),(0,20),(-6,13),(-12,18)],True);col(*I);c.fill();[(path([(-7,v),(8,v)]),stroke(2.2,CC[k])) for v in(-8,-1,6)]
    else:c.new_path();c.arc(0,-13,8,0,6.29);c.set_line_width(5);col(*I);c.stroke();path([(0,-5),(0,21)]);stroke(5,I);path([(0,19),(10,19)]);stroke(5,I);path([(0,10),(8,10)]);stroke(5,I)
    c.restore()
for nm,x,z,k in CLANS:
    c.new_path();c.arc(X(x),Y(z),430*K,0,6.29);col(*CD[k],.15);c.fill_preserve();c.set_dash([22,13]);stroke(6,CD[k],a=.9);c.set_dash([])
    G.append((Y(z)+30,dict(dawn=s_dawn,warden=s_warden,choir=s_choir,hand=s_hand)[k],(X(x),Y(z)+18)))
for nm,x,z,k in SPECIAL:f_=dict(fort=fort,abbey=abbey,ruincity=ruincity,temple=temple,manor=manor)[k];G.append((Y(z)+26,f_,(X(x),Y(z)+14)))
for _,f_,a in sorted(G,key=lambda q:q[0]):f_(*a)
# ---------------- the small places: little pictures for people, blue signs for secrets, red signs for danger
LT=(1,.96,.86)
def windm(x,y):
    path([(x-9,y+14),(x-6,y-14),(x+6,y-14),(x+9,y+14)],True);col(.92,.86,.74);c.fill_preserve();stroke(2.2);path([(x-8,y-13),(x,y-24),(x+8,y-13)],True);col(.62,.23,.16);c.fill_preserve();stroke(2)
    for a in(.5,2.07,3.64,5.21):path([(x,y-13),(x+25*math.cos(a),y-13+25*math.sin(a))]);stroke(4.6,(.95,.90,.78));path([(x,y-13),(x+25*math.cos(a),y-13+25*math.sin(a))]);stroke(1.8)
def tent(x,y):path([(x-20,y+10),(x,y-18),(x+20,y+10)],True);col(.80,.66,.42);c.fill_preserve();stroke(2.4);path([(x-5,y+10),(x,y-8),(x+5,y+10)],True);col(.25,.16,.10);c.fill()
def people(k,x,y):
    if k=='farm':house(x-2,y+8,30,R.choice(RED));house(x+20,y+15,22,(.50,.38,.24),(.74,.62,.44))
    elif k in('windmill','mill'):windm(x,y)
    elif k=='camp':tent(x,y);tent(x+20,y+8)
    elif k=='inn':house(x,y+10,38,(.62,.22,.15));path([(x+26,y+12),(x+26,y-12)]);stroke(3);c.rectangle(x+18,y-18,17,12);col(.86,.70,.30);c.fill_preserve();stroke(1.8)
    elif k=='mine':path([(x-22,y+12),(x-14,y-12),(x,y-20),(x+15,y-11),(x+23,y+12)],True);col(.66,.61,.54);c.fill_preserve();stroke(2.4);path([(x-8,y+12),(x-8,y-2),(x+8,y-2),(x+8,y+12)],True);col(.14,.09,.06);c.fill_preserve();stroke(2)
    elif k=='light':towr(x,y+14,14,40,'cone',roof=(.66,.20,.14))
    elif k=='ferry':path([(x-20,y),(x-13,y+10),(x+13,y+10),(x+20,y)],True);col(.55,.38,.22);c.fill_preserve();stroke(2.2);path([(x,y),(x,y-22),(x+14,y-5),(x,y-5)]);stroke(2)
    else:house(x,y+9,30,(.50,.42,.25),(.78,.66,.46))
def sign(fam,k,x,y,s=1.):
    c.save();c.translate(x,y);c.scale(s,s);c.new_path()
    if fam=='s':[c.line_to(dx,dy) for dx,dy in((0,-27),(27,0),(0,27),(-27,0))]
    else:[c.line_to(22.5*math.cos(a),22.5*math.sin(a)) for a in [math.pi/8+j*math.pi/4 for j in range(8)]]
    c.close_path();col(.97,.93,.82);c.set_line_width(7);c.stroke_preserve();col(*((.16,.30,.52) if fam=='s' else (.66,.16,.12)));c.fill_preserve();stroke(1.6);L=lambda P_,w=2.6,f=False,cl=False:(path(P_,cl),col(*LT),c.fill() if f else (c.set_line_width(w),c.stroke()))
    if k=='cave':c.new_path();c.arc(0,4,11,math.pi,0);c.line_to(11,9);c.line_to(-11,9);c.close_path();col(*LT);c.fill();c.new_path();c.arc(0,5,5.5,math.pi,0);c.line_to(5.5,9);c.line_to(-5.5,9);c.close_path();col(.3,.06,.05);c.fill()
    elif k=='nest':
        c.new_path();c.arc(0,-3,9.5,0,6.29);col(*LT);c.fill();c.rectangle(-5,4,10,7);c.fill()
        for dx in(-3.8,3.8):c.new_path();c.arc(dx,-3,2.5,0,6.29);col(.5,.08,.06);c.fill()
    elif k=='bandit':L([(-9,-9),(9,9)],3.2);L([(9,-9),(-9,9)],3.2);L([(-10,4),(-4,10)],2.6);L([(10,4),(4,10)],2.6)
    elif k=='ruin':L([(-8,11),(-8,-8),(-3,-8),(-3,11)],f=True,cl=True);L([(3,11),(3,-1),(5.5,-4),(8,0),(8,11)],f=True,cl=True);L([(-11,-9),(0,-9)],3)
    elif k=='grave':L([(0,-12),(0,12)],4);L([(-7,-4),(7,-4)],4)
    elif k=='tower':L([(-6,12),(-6,-6),(-8,-6),(-8,-12),(-3,-12),(-3,-9),(3,-9),(3,-12),(8,-12),(8,-6),(6,-6),(6,12)],f=True,cl=True)
    elif k=='battle':L([(-9,-10),(9,-10),(9,0),(0,12),(-9,0)],f=True,cl=True)
    elif k=='shrine':L([(0,-13),(6,-2),(5,6),(0,9),(-5,6),(-6,-2)],f=True,cl=True);L([(-9,12),(9,12)],3)
    elif k=='stones':[L([(a,10),(a-1,10-h),(a+4,9-h),(a+5,10)],f=True,cl=True) for a,h in((-12,14),(-3,21),(6,15))]
    elif k=='tree':L([(0,12),(0,0)],4);c.new_path();c.arc(0,-4,8.5,0,6.29);col(*LT);c.fill()
    elif k=='wreck':L([(-13,2),(-8,10),(8,10),(13,2)],f=True,cl=True);L([(-2,2),(2,-13)],2.6);L([(2,-13),(10,-3)],2)
    elif k=='temple':L([(-12,10),(-8,2),(-5,2),(-3,-5),(-1,-5),(0,-11),(1,-5),(3,-5),(5,2),(8,2),(12,10)],f=True,cl=True)
    c.restore()
def coin(x,y,s=1.):c.new_path();c.arc(x,y,9.5*s,0,6.29);col(.98,.80,.25);c.fill_preserve();stroke(2.2*s);c.new_path();c.arc(x,y,5*s,0,6.29);stroke(1.4*s,(.60,.40,.08))
def gem(x,y,s=1.):path([(x-13*s,y-5*s),(x-7*s,y-13*s),(x+7*s,y-13*s),(x+13*s,y-5*s),(x,y+13*s)],True);col(1,.97,.90);c.set_line_width(6*s);c.stroke_preserve();col(.55,.22,.66);c.fill_preserve();stroke(2.2*s);path([(x-13*s,y-5*s),(x+13*s,y-5*s)]);stroke(1.5*s,(.93,.80,.97));path([(x-5*s,y-5*s),(x,y+12*s),(x+5*s,y-5*s)]);stroke(1.3*s,(.93,.80,.97))
def crown(x,y,s=1.):path([(x-19*s,y+12*s),(x-22*s,y-13*s),(x-9*s,y-1*s),(x,y-19*s),(x+9*s,y-1*s),(x+22*s,y-13*s),(x+19*s,y+12*s)],True);col(1,.97,.90);c.set_line_width(8*s);c.stroke_preserve();col(.97,.74,.16);c.fill_preserve();stroke(2.6*s);[(c.new_path(),c.arc(x+dx*s,y+6*s,3*s,0,6.29),col(.75,.12,.12),c.fill()) for dx in(-9,0,9)]
for q in sorted(PLACES,key=lambda q:-q[4]):
    x,y=X(q[3]),Y(q[4]);people(q[1],x,y) if q[0]=='p' else sign(q[0],q[1],x,y)
    dx,dy=(24,18) if q[0]=='p' else (19,19)
    if q[5]=='gold':coin(x+dx,y+dy)
    elif q[5]=='rare':gem(x+dx+2,y+dy+2)
    elif q[5]=='legend':crown(x,y-38,1.25)
def text(s,x,y,size,font='IM FELL English SC',k=INK,halo=9,center=True,slant=0,ls=0,rot=0,hc=(.95,.90,.76)):
    c.select_font_face(font,C.FONT_SLANT_ITALIC if slant else C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if font=='Cinzel' else C.FONT_WEIGHT_NORMAL);c.set_font_size(size);w=sum(c.text_extents(ch)[4]+ls for ch in s)-ls;c.save();c.translate(x,y);c.rotate(rot);c.move_to(-w/2 if center else 0,0)
    if ls:
        px_=-w/2 if center else 0;c.new_path()
        for ch in s:c.move_to(px_,0);c.text_path(ch);px_+=c.text_extents(ch)[4]+ls
    else:c.text_path(s)
    if halo:col(*hc,.88);c.set_line_width(halo);c.stroke_preserve()
    col(*k);c.fill();c.restore();return w
REGN=(.30,.20,.12)
for s,x,z,sz,r_,ls in(('THE GREY TEETH',-2100,2720,74,-.04,18),('BLACKPINE',-2560,210,58,0,14),('THE GREY MOOR',-2330,-2400,56,0,12),('THE OVERGROWTH',1960,-1440,56,0,12),('THE DROWNED MARSH',250,-1720,42,0,6),('KINGSWOOD',880,52,38,0,7),('THE GREEN SEA',2975,180,54,1.571,22),('MIRROR LAKE',900,2370,46,0,5)):
    w_='SEA' in s or 'LAKE' in s;text(s,X(x),Y(z),sz,'Cinzel',(.18,.27,.36) if w_ else REGN,9,ls=ls,rot=r_,hc=(.80,.84,.80) if w_ else (.93,.87,.70))
x0_,y0_=T((-1974,-286));x1_,y1_=T((74,-2334));c.rectangle(x0_,y0_,x1_-x0_,y1_-y0_);c.set_dash([34,12]);stroke(12,(.97,.92,.80),.9);c.rectangle(x0_,y0_,x1_-x0_,y1_-y0_);stroke(6,(.62,.08,.06));c.set_dash([]);c.rectangle(x0_,y0_-46,560,46);col(.62,.08,.06);c.fill();text('1  built, in your game now',x0_+280,y0_-11,38,k=(1,.96,.86),halo=0)
text('River Marrow',X(-700),Y(-1010),36,'IM FELL English',(.14,.26,.36),7,slant=1,rot=-.10);text('River Silver',X(2000),Y(1245),32,'IM FELL English',(.14,.26,.36),6,slant=1,rot=1.35);text("The King's Road",X(-135),Y(-2800),32,'IM FELL English',INK,7,slant=1,rot=-1.571)
by_=Y(CITY['z'])+CITY['r']*K*.8;text('HIGHCROWN',X(CITY['x']),by_+64,74,'Cinzel',(.45,.10,.08),13,ls=5);text("the King's city",X(CITY['x']),by_+102,38,'IM FELL English',INK,8,slant=1)
for nm,x,z,r,why in TOWNS:
    me=nm=="Marrow's End";dy=r*K*.8+46;text(nm,X(x),Y(z)+dy,58 if me else 52,k=(.45,.10,.08) if me else INK);text(why if not me else 'START: the walled village of Ren',X(x),Y(z)+dy+33,32,'IM FELL English',INK,7,slant=1)
for nm,x,z,r,why in VILLAGES:text(nm,X(x),Y(z)+r*K*.8+40,42);text(why,X(x),Y(z)+r*K*.8+67,28,'IM FELL English',INK,6,slant=1)
for nm,x,z,k in CLANS:text(nm,X(x),Y(z)+98,58,k=CD[k]);text('clan stronghold',X(x),Y(z)+130,32,'IM FELL English',INK,7,slant=1);emblem(k,X(x)-128,Y(z)-70,1.15)
for nm,x,z,k in SPECIAL:text(nm,X(x),Y(z)+(94 if k=='ruincity' else 76),44)
c.restore()
for o,w in((0,10),(-16,3),(-26,6)):c.rectangle(OX+o,OY+o,MP-2*o,MP-2*o);stroke(w)
text('THE KINGDOM OF THE FIRST FLOOR',OX+MP/2,118,100,'Cinzel',(.36,.12,.08),0,ls=9)
bx,by=X(2780),Y(1330);c.save();c.translate(bx,by)
for a in range(8):
    L=112 if a%2==0 else 62;t=a*math.pi/4-math.pi/2
    for s in(-1,1):path([(0,0),(L*math.cos(t),L*math.sin(t)),(23*math.cos(t+s*.6),23*math.sin(t+s*.6))],True);col(*((.30,.14,.10) if s>0 else (.94,.88,.72)));c.fill_preserve();stroke(2)
c.restore();text('N',bx,by-124,50,'Cinzel',INK,8)
sx,sy=OX+90,OY+MP-90
for i in range(4):c.rectangle(sx+i*250*K,sy,250*K,16);col(*(INK if i%2==0 else (.95,.90,.76)));c.fill_preserve();stroke(2)
for l,d_ in(('0',0),('500 m',500),('1 km',1000)):text(l,sx+d_*K,sy-14,30,halo=7)
text('Ren runs 1 km in about 3 and a half minutes',sx,sy+54,30,'IM FELL English',INK,7,center=False,slant=1)
# ================= right side
lx=OX+MP+80;RD_=(.36,.12,.08);y=224
def head(t):
    global y
    text(t,lx,y,52,center=False,halo=0,k=RD_);y+=20
import collections
CN=collections.Counter(q[1] for q in PLACES);tot=lambda *k:sum(CN[i] for i in k)
head('What is in the land')
def row(L):
    global y
    y+=62
    for i,(f_,k,t) in enumerate(L):
        a=lx+30+i*385;people(k,a,y-12) if f_=='p' else sign(f_,k,a,y-12,.95);t=dict((('1 inns','1 inn'),('1 camps','1 camp'),('1 mines','1 mine'))).get(t,t);text(t,a+(50 if f_=='p' else 40),y,30,'IM FELL English',INK,0,center=False)
row((('p','farm','%d farms'%tot('farm')),('p','windmill','%d mills'%tot('windmill','mill')),('p','inn','%d inns'%tot('inn'))))
row((('p','camp','%d camps'%tot('camp')),('p','mine','%d mines'%tot('mine')),('p','hut','%d lone houses'%tot('hut','lodge','hermit','ferry','light'))))
row((('s','ruin','%d ruins'%tot('ruin')),('s','tower','%d old towers'%tot('tower')),('s','grave','%d graveyards'%tot('grave'))))
row((('s','shrine','%d shrines'%tot('shrine')),('s','stones','%d stone circles'%tot('stones')),('s','temple','%d temples'%tot('temple'))))
row((('s','battle','%d battlefields'%tot('battle')),('s','wreck','%d wrecks'%tot('wreck')),('s','tree','%d great trees'%tot('tree'))))
row((('d','bandit','%d bandit camps'%tot('bandit')),('d','cave','%d caves'%tot('cave')),('d','nest','%d Hollow nests'%tot('nest'))))
y+=92;head('What you can find')
y+=44;text('In the story game',lx+95,y,32,center=False,halo=0,k=(.20,.42,.30));text('In the online game',lx+620,y,32,center=False,halo=0,k=(.16,.30,.52))
for f_,n,a,b in((coin,COUNT['gold'],('a small chest: gold,','food, lamp oil'),('a small chest: gold,','things to craft with')),(gem,COUNT['rare'],('a big chest: much gold','and a thing with a story'),('one piece of a weapon','or armour set')),(crown,COUNT['legend'],('a secret about the king','and a full chest'),('a legendary weapon:','one owner in the world'))):
    y+=62;f_(lx+32,y+4,1.5 if f_ is not crown else 1.3)
    for i in(0,1):text(a[i],lx+95,y+i*33,30,'IM FELL English',INK,0,center=False);text(b[i],lx+620,y+i*33,30,'IM FELL English',INK,0,center=False)
    text('%d'%n,lx+18 if n>9 else lx+26,y+56,25,'Cinzel',INK,0,center=False);y+=36
y+=78;head('One set is hidden in each land');y+=4
for a,b,d_ in(('Grey Teeth','war hammer','miner\'s heavy plate'),('Blackpine','longbow','hunter\'s leather and fur'),('Grey Moor','great sword','grave knight\'s armour'),('Drowned Marsh','spear','ferryman\'s scale coat'),('Overgrowth','twin blades','bark and bone armour'),('Highcrown lands','sword and shield','king\'s guard armour'),('Green Sea coast','harpoon and hook','captain\'s coat')):
    y+=38;text(a,lx+6,y,31,center=False,halo=0,k=RD_);text(b,lx+330,y,30,'IM FELL English',INK,0,center=False);text(d_,lx+620,y,30,'IM FELL English',INK,0,center=False)
y+=36;text('four purple places in each land: 1 weapon and 3 pieces of armour',lx+6,y,28,'IM FELL English',INK,0,center=False,slant=1)
y+=82;head('What gets built, and when')
for n_,s,e_ in(('1',"Marrow's End and its land, 2 x 2 km",'built. You can walk in it now'),('2','Highcrown, then the four strongholds','made by hand'),('3','The other towns and villages','put together from the same kit of houses'),('4','The wild lands, one at a time','mostly placed by rules, then fixed by hand')):
    y+=41;text(n_,lx+8,y,36,'Cinzel',RD_,0,center=False);text(s,lx+50,y,32,'IM FELL English',INK,0,center=False);y+=30;text(e_,lx+50,y,27,'IM FELL English',INK,0,center=False,slant=1)
y+=84
# ---------------- the capital from above
head('Highcrown, street by street');c.save();c.translate(lx,y);c.scale(1.2,1.2);x0,y0=495,395;RR=385
def E(t,u,asp=.84):return(x0+u*RR*math.cos(t),y0+20+u*RR*asp*math.sin(t))
path([(x0-RR-95,y0-330),(x0-RR-50,y0-150),(x0-RR-38,y0+40),(x0-RR-62,y0+200),(x0-RR-30,y0+360)]);stroke(48,(.33,.55,.62));path([(x0-RR-95,y0-330),(x0-RR-50,y0-150),(x0-RR-38,y0+40),(x0-RR-62,y0+200),(x0-RR-30,y0+360)]);stroke(40,(.52,.70,.74))
path([E(t,1.0) for t in np.arange(0,6.29,.05)],True);col(.90,.83,.66);c.fill_preserve();stroke(15,(.35,.28,.22));path([E(t,1.0) for t in np.arange(0,6.29,.05)],True);stroke(9,(.80,.74,.64))
DIS=[('Castle hill',-2.15,-.98,(.52,.50,.52)),('Upper town',-.98,-.10,(.42,.48,.60)),('Cathedral',-.10,.72,(.55,.50,.34)),('Merchants',.72,1.50,(.72,.28,.18)),('Craftsmen',1.62,2.50,(.62,.38,.18)),('Harbour',2.50,3.35,(.30,.48,.52)),('Soldiers',3.35,4.133,(.50,.22,.20))]
for nm,a,b,k in DIS:
    path([E(t,.27) for t in np.linspace(a+.05,b-.05,12)]+[E(t,.945) for t in np.linspace(b-.025,a+.025,20)],True);col(*k,.22);c.fill()
    for u in((.33,.43,.53,.66,.76,.86) if nm!='Castle hill' else ()):
        step=.125/u*.62;t=a+.10
        while t<b-.09:
            q=E(t,u);L_=RR*.052*R.uniform(.8,1.25);w_=RR*.030;th=math.atan2(.84*math.cos(t),-math.sin(t))
            if not((nm=='Cathedral' and .36<u<.80 and abs(t-.31)<.17) or (nm=='Soldiers' and .5<u<.80 and abs(t-3.74)<.15)):
                c.save();c.translate(*q);c.rotate(th+R.uniform(-.07,.07));c.rectangle(-L_,-w_,2*L_,2*w_);col(*[min(1,v*R.uniform(.88,1.15)) for v in k]);c.fill_preserve();stroke(1.5);path([(-L_,0),(L_,0)]);stroke(1.1,a=.6);c.restore()
            t+=step*R.uniform(.92,1.2)
def block(x,y,w,h,k):c.rectangle(x-w/2,y-h/2,w,h);col(*k);c.fill_preserve();stroke(2.2)
path([E(t,u) for t,u in((-2.0,.40),(-1.12,.40),(-1.12,.86),(-2.0,.86))],True);col(.66,.64,.56);c.fill_preserve();stroke(5)
qx,qy=E(-1.56,.62);block(qx,qy,118,70,(.72,.68,.62));block(qx,qy-4,52,44,(.48,.50,.56))
for dx in(-62,62):
    for dy in(-38,38):c.new_path();c.arc(qx+dx,qy+dy,14,0,6.29);col(.60,.58,.55);c.fill_preserve();stroke(2.2)
qx,qy=E(.31,.58);block(qx,qy,104,34,(.62,.58,.46));block(qx-12,qy,30,82,(.62,.58,.46));qx,qy=E(3.74,.65);block(qx,qy,86,62,(.86,.76,.56));block(qx,qy-34,86,16,(.50,.22,.20))
c.new_path();c.save();c.translate(x0,y0+20);c.scale(1,.84);c.arc(0,0,RR*.215,0,6.29);c.restore();col(.96,.89,.72);c.fill_preserve();stroke(2.4)
for i in range(11):t=i*.571;c.new_path();c.rectangle(x0+62*math.cos(t)-7,y0+20+50*math.sin(t)-5,14,10);col(*R.choice(((.75,.28,.2),(.30,.45,.50),(.80,.62,.28))));c.fill_preserve();stroke(1.2)
c.new_path();c.arc(x0,y0+20,13,0,6.29);col(.50,.68,.72);c.fill_preserve();stroke(2.2)
for t,nm,dx,dy in((1.56,'South gate',0,46),(-.10,'East gate',24,8),(3.2,'River gate',-4,-30),(-.98,'North gate',62,-14)):
    q=E(t,1.0);block(*q,30,30,(.62,.55,.46));path([E(t,.955),E(t,.23)]);stroke(13,(.93,.85,.66));text(nm,q[0]+dx+(40 if dx>20 else 0),q[1]+dy,27,'IM FELL English',INK,6,slant=1)
for i in range(22):t=i/22*6.283;q=E(t,1.0);c.new_path();c.arc(*q,9.5,0,6.29);col(.70,.64,.56);c.fill_preserve();stroke(2)
for nm,a,b,k in DIS:t=(a+b)/2;q=E(t,.60 if nm not in('Castle hill','Cathedral','Soldiers') else .90 if nm!='Castle hill' else .80);text(nm,q[0],q[1]+10,33,k=INK,halo=8)
text('Market square',x0,y0+20+RR*.84*.215-74,30,k=(.45,.10,.08),halo=7)
c.restore();y+=990
# ---------------- the four clans
head('The four clans');y+=20
for k,nm,a,b,e,f_ in(('dawn','Dawnblades','Good. They protect people and serve the Throne.','White walls on a green hill, gold roofs, a fire','that never goes out.',s_dawn),('warden','Hollow Wardens','Grey. They help the side that pays them.','Two stone towers and a great gate cut into','the rock, with one lantern in it.',s_warden),('choir','Pale Choir','Evil. They serve the Dominion.','A bone white cathedral by the graves of the','moor, with stone singers outside.',s_choir),('hand','Ashen Hand','Killers for hire. They work for anyone.','A black harbour keep hidden between the','jungle and the sea.',s_hand)):
    y+=20;c.save();c.rectangle(lx,y,1190,196);col(.97,.92,.78,.55);c.fill_preserve();stroke(3);c.restore();f_(lx+140,y+150);emblem(k,lx+318,y+92,1.25)
    text(nm,lx+390,y+50,46,center=False,halo=0,k=CD[k]);text(a,lx+390,y+92,32,'IM FELL English',INK,0,center=False);text(b,lx+390,y+132,30,'IM FELL English',INK,0,center=False,slant=1);text(e,lx+390,y+166,30,'IM FELL English',INK,0,center=False,slant=1);y+=196
y+=50;text('Dashed ring: home ground of the clan. No fighting inside the walls.',lx+6,y,31,'IM FELL English',INK,0,center=False)
print('end',y,H,'fields',nf)
sf.write_to_png('/home/claude/plan/map7.png');im=cv2.imread('/home/claude/plan/map7.png');cv2.imwrite('/home/claude/plan/Floor1_map_v4.jpg',im,[1,88]);cv2.imwrite('/home/claude/plan/s3.jpg',cv2.resize(im,(2000,int(2000*H/W)),interpolation=cv2.INTER_AREA),[1,88])
