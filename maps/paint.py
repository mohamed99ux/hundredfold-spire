"""Floor 1 painted like an old hand-coloured map: our own land, towns drawn from above, pins for shops and secrets."""
import sys,json,math,random;sys.path.insert(0,'/home/claude/plan')
from data3 import COAST,ISLES,LAKE,LAGOON,RIVERS,CITY,TOWNS,VILLAGES,SPECIAL,CLANS,CR,ROADS,BRIDGES,REG,MOUNT,MOUNT2,MOUNT3,farmland
from data3 import P as PLACES
import cairocffi as C,numpy as np,cv2
R=random.Random(7);HF=3072;W=H=4300;OX=OY=150;MP=4000;K=MP/6144
X=lambda x:OX+(x+HF)*K;Y=lambda z:OY+(HF-z)*K;T=lambda p:(X(p[0]),Y(p[1]))
def fb(lo,seed):
    r=np.random.default_rng(seed);o=np.zeros((H//4,W//4),'f4')
    for k in range(5):n=lo*2**k;o+=cv2.resize(r.standard_normal((n+2,n+2)).astype('f4'),(W//4,H//4),interpolation=cv2.INTER_CUBIC)/1.7**k
    return cv2.resize((o-o.mean())/o.std(),(W,H),interpolation=cv2.INTER_CUBIC)
def smooth(P,closed=False,n=10):
    P=[np.array(p,float) for p in P];Q=(P[-1:]+P+P[:2]) if closed else ([2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]);o=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+([] if closed else [P[-1]])
px=lambda P:np.array([T(p) for p in P]).round().astype('i4')
pap,fine,mid=fb(5,1),fb(80,2),fb(18,3)
# ---------------------------------------------------------------- land and water
land=np.zeros((H,W),'u1');cv2.fillPoly(land,[px([(-HF,HF)]+smooth(COAST)+[(-HF,-HF)])],255)
for x,z,a,b in ISLES:cv2.fillPoly(land,[px(smooth([(x+a*math.cos(t)*R.uniform(.75,1.15),z+b*math.sin(t)*R.uniform(.75,1.15)) for t in np.arange(0,6.28,.6)],True))],255)
for L_ in(LAKE,LAGOON):cv2.fillPoly(land,[px(smooth([(L_[0]+L_[2]*math.cos(t)*R.uniform(.85,1.12),L_[1]+L_[3]*math.sin(t)*R.uniform(.85,1.12)) for t in np.arange(0,6.28,.5)],True))],0)
for w,p in RIVERS.values():
    q=px(smooth(p))
    for i in range(len(q)-1):cv2.line(land,tuple(q[i].tolist()),tuple(q[i+1].tolist()),0,max(4,int(w*K*(.6+.6*i/len(q))*1.35)),cv2.LINE_AA)
frame=np.zeros((H,W),bool);frame[OY:OY+MP,OX:OX+MP]=True;sea=(land<128)&frame
def poly_mask(P,blur=0):
    m=np.zeros((H,W),'u1');cv2.fillPoly(m,[px(smooth(P,True))],255);m=m.astype('f4')/255
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m
# settlements: where they are, how big on the picture
SETS=[('city',CITY['name'],CITY['x'],CITY['z'],CITY['r']*K*1.5)]+[('town',n,x,z,r*K*(1.75 if n!="Marrow's End" else 1.45)) for n,x,z,r,_ in TOWNS]+[('village',n,x,z,r*K*1.55) for n,x,z,r,_ in VILLAGES];RAD={n:r for _,n,_,_,r in SETS}
img=np.zeros((H,W,3),'f4')
base=np.array((86,128,124),'f4')   # BGR olive green
img[:]=base*(1+.05*mid[...,None])+np.array((-6,4,8),'f4')*fine[...,None]
def tint(m,bgr,a):m=np.clip(m,0,1)[...,None]*a;img[:]=img*(1-m)+np.array(bgr,'f4')*(1+.04*mid[...,None])*m
tint(poly_mask(REG['moor'],40)*(.75+.25*np.clip(pap,0,1)),(96,128,140),.85);tint(poly_mask(REG['marsh'],30),(98,114,98),.8);tint(poly_mask(REG['vines'],30),(80,134,142),.5)
for k in('jungle','pine','kingswood','oldwood','southwood','birch'):tint(poly_mask(REG[k],18),(48,78,54) if k!='jungle' else (40,80,44),.85)
mt=np.zeros((H,W),'f4')
for p in(MOUNT,MOUNT2,MOUNT3):mt=np.maximum(mt,poly_mask(p,34))
tint(mt,(124,134,140),.85)
# light from the north west
hgt=cv2.GaussianBlur(mt*90+mid*2,(0,0),9);gy,gx=np.gradient(hgt);img*=np.clip(1-(gx+gy)*.05,.72,1.25)[...,None]
for _,n,x,z,r in SETS:
    m=np.zeros((H,W),'u1');cv2.circle(m,(int(X(x)),int(Y(z))),int(r*1.08),255,-1);m=cv2.GaussianBlur(m.astype('f4')/255,(0,0),r*.12);tint(np.clip(m*1.6-.2+.12*fine,0,1),(110,146,166),.9)
# fields
L_,CR_,S1,O1,RV=[np.ascontiguousarray(a[::-1]) for a in farmland(MP)]
PAL=np.array([(84,150,182),(86,136,140),(70,98,126),(86,130,112),(70,114,108),(72,118,100)],'f4');on=L_>=0;im=np.zeros((MP,MP,3),'f4');im[on]=PAL[CR_[on]]
im[on]*=(1+np.random.default_rng(8).uniform(-.08,.08,6000)[L_[on]%6000])[:,None];ln=lambda v,p,w:np.abs((v+p/2)%p-p/2)<w
ar=on&(CR_<3);im[ar&ln(S1,11,1.1)]*=.82;vi=on&(CR_==4)&ln(O1,13,2.6);im[vi]*=.62;orc=on&(CR_==5)&(np.hypot((S1%22)-11,(O1%22)-11)<6.5);im[orc]=(50,96,58)
k3=np.ones((3,3),'u1');Lf=L_.astype('f4');edge=((cv2.dilate(Lf,k3)!=cv2.erode(Lf,k3))&cv2.dilate(on.astype('u1'),k3).astype(bool));wl=cv2.GaussianBlur(cv2.dilate(edge.astype('u1'),k3).astype('f4'),(0,0),.9)
im=im*(1-np.clip(wl*1.2,0,1)[...,None])+np.array((34,64,46),'f4')*np.clip(wl*1.2,0,1)[...,None];al=np.clip(np.maximum(cv2.GaussianBlur(on.astype('f4'),(0,0),1),wl),0,1)*.88
clr=np.zeros((H,W),'u1')
for _,n,x,z,r in SETS:cv2.circle(clr,(int(X(x)),int(Y(z))),int(r*1.12),255,-1)
clr=cv2.GaussianBlur(clr.astype('f4')/255,(0,0),6)[OY:OY+MP,OX:OX+MP];al*=1-clr;on&=clr<.5
sub=img[OY:OY+MP,OX:OX+MP];sub[:]=sub*(1-al[...,None])+im*(1+.06*fine[OY:OY+MP,OX:OX+MP,None])*al[...,None]
# water: grey teal, darker away from the shore, pale lines along it
d=cv2.distanceTransform(sea.astype('u1'),cv2.DIST_L2,5);dp=np.clip(d/240,0,1)[...,None];WC=np.array((122,128,96),'f4')*(1-dp)+np.array((106,104,72),'f4')*dp
WC=WC*(1+.06*mid[...,None]+.05*fine[...,None]);ws=cv2.GaussianBlur(sea.astype('f4'),(0,0),1.)[...,None]
sand=np.exp(-(cv2.distanceTransform((land>127).astype('u1'),cv2.DIST_L2,5)/5)**2)*(land>127)*(d.max()>0);img=img*(1-ws)+WC*ws
for k_,a in((7,.35),(18,.18)):l=np.exp(-((d-k_)/1.6)**2)*a*sea;img=img*(1-l[...,None])+np.array((170,182,176),'f4')*l[...,None]
img*=(1-.45*np.exp(-(cv2.distanceTransform((land>127).astype('u1'),cv2.DIST_L2,5)/3)**2)*(land>127))[...,None]**0+0
dl=cv2.distanceTransform((land>127).astype('u1'),cv2.DIST_L2,5);seaw=cv2.dilate(sea.astype('u1'),np.ones((41,41),'u1'))>0
cliff=np.clip((HF-(yy0:=np.mgrid[0:H,0:W][0]-OY)/K-1500)/300,0,1) if False else None
zz_=HF-(np.arange(H)[:,None]-OY)/K;cl=np.clip((zz_-1400)/250,0,1)*np.ones((1,W))
beach=np.exp(-(dl/(16+10*np.clip(fine,0,1)))**2)*(land>127)*seaw*(1-cl)
img=img*(1-beach[...,None]*.85)+np.array((150,196,222),'f4')*(1+.05*fine[...,None])*beach[...,None]*.85
rock=np.exp(-(dl/9)**2)*(land>127)*seaw*cl;img=img*(1-rock[...,None]*.8)+np.array((104,112,118),'f4')*(1+.15*fine[...,None])*rock[...,None]*.8
hill=np.clip(fb(9,9)*.9-.1,0,None);hs2=cv2.GaussianBlur(hill,(0,0),14);gy2,gx2=np.gradient(hs2*40);img*=np.clip(1-(gx2+gy2)*.10,.80,1.18)[...,None]
# parchment outside, and the paper grain everywhere
img[~frame]=(150,196,222);img*=(1+.04*pap+.03*fine)[...,None];yy,xx=np.mgrid[0:H,0:W];v=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));img*=(1-.40*np.exp(-v/80.))[...,None]
buf=bytearray(np.dstack([np.clip(img,0,255).astype('u1'),np.full((H,W),255,'u1')]).tobytes());sf=C.ImageSurface.create_for_data(buf,C.FORMAT_ARGB32,W,H,W*4);c=C.Context(sf);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_cap(C.LINE_CAP_ROUND)
INK=(.18,.12,.07)
def col(*k):c.set_source_rgba(*k) if len(k)==4 else c.set_source_rgb(*k)
def path(P,cl=False):
    c.new_path();[c.line_to(*p) for p in P]
    if cl:c.close_path()
def stroke(w,k=INK,a=1.):c.set_line_width(w);col(*k,a);c.stroke()
def fill(k,a=1.,keep=False):col(*k,a);(c.fill_preserve if keep else c.fill)()
c.save();c.rectangle(OX,OY,MP,MP);c.clip()
cn,_=cv2.findContours((land>127).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
for q in cn:
    q=q[:,0,:][::3].astype(float)
    if len(q)>6:path([tuple(p) for p in q],True);stroke(2.2,(.16,.18,.15),.8)
OCC=np.zeros((H,W),'u1')  # where something already stands
cv2.dilate((land<128).astype('u1')*255,np.ones((5,5),'u1'),dst=OCC)
for p in(MOUNT,MOUNT2,MOUNT3):cv2.fillPoly(OCC,[px(smooth(p,True))],255)
OCC[OY:OY+MP,OX:OX+MP]|=(on*255).astype('u1')
# ---------------------------------------------------------------- roads
RPX=[]
for kind in('lane','great'):
    for k,p in ROADS:
        if k!=kind:continue
        q=[T(a) for a in smooth(p)];RPX.append(q);path(q)
        if k=='great':stroke(9,(.30,.22,.13),.9);path(q);stroke(5.5,(.80,.70,.50))
        else:stroke(5,(.33,.24,.14),.75);path(q);stroke(2.6,(.74,.64,.46))
        rm=np.zeros((H,W),'u1');cv2.polylines(OCC,[np.array(q).round().astype('i4')],False,255,14 if k=='great' else 10)
for x,z in BRIDGES:
    best=None
    for k,p in ROADS:
        q=np.array(smooth(p));i=int(np.hypot(q[:,0]-x,q[:,1]-z).argmin());dd=math.hypot(*(q[i]-(x,z)))
        if best is None or dd<best[0]:i=min(max(i,1),len(q)-2);best=(dd,q[i+1]-q[i-1],q[i])
    t=best[1]/np.hypot(*best[1]);tx,ty=t[0],-t[1];a,b=X(best[2][0]),Y(best[2][1]);q=[(a-tx*22-ty*8,b-ty*22+tx*8),(a+tx*22-ty*8,b+ty*22+tx*8),(a+tx*22+ty*8,b+ty*22-tx*8),(a-tx*22+ty*8,b-ty*22-tx*8)]
    path(q,True);fill((.72,.68,.60),1,True);stroke(2.4)
# ---------------------------------------------------------------- houses seen from above
RED=[(.66,.27,.16),(.72,.32,.19),(.60,.24,.15),(.70,.36,.22),(.64,.30,.20)]
def roof(cx,cy,L,D,a,k,ridge=True):
    ca,sa=math.cos(a),math.sin(a);q=[(cx+ca*u-sa*v,cy+sa*u+ca*v) for u,v in((-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2))]
    path([(x+2.2,y+2.6) for x,y in q],True);fill((.08,.05,.03),.45)
    path(q,True);k2=tuple(min(1,v*R.uniform(.9,1.08)) for v in k);fill(k2)
    path([q[0],q[1],((q[1][0]+q[2][0])/2,(q[1][1]+q[2][1])/2),((q[0][0]+q[3][0])/2,(q[0][1]+q[3][1])/2)],True);fill((1,.95,.85),.16)
    path(q,True);stroke(1.1,(.20,.09,.05),.9)
    if ridge:path([((q[0][0]+q[3][0])/2,(q[0][1]+q[3][1])/2),((q[1][0]+q[2][0])/2,(q[1][1]+q[2][1])/2)]);stroke(1.0,(.25,.10,.05),.8)
    return q
def free(q,m=1):
    a=np.array(q);x0,y0=np.floor(a.min(0)).astype(int)-m;x1,y1=np.ceil(a.max(0)).astype(int)+m
    if x0<0 or y0<0 or x1>=W or y1>=H:return False
    t=np.zeros((y1-y0+1,x1-x0+1),'u1');cv2.fillConvexPoly(t,(a-[x0,y0]).round().astype('i4'),1);return not (OCC[y0:y1+1,x0:x1+1][t>0]>0).any()
def mark(q,m=1):a=np.array(q).round().astype('i4');cv2.fillConvexPoly(OCC,a,255);cv2.polylines(OCC,[a],True,255,1+2*m)
def resample(q,st=1.):
    q=np.array(q,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];s=np.arange(0,L[-1],st);return np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]
def lane(q,w,k=(.80,.72,.55)):path(q);stroke(w+2.4,(.34,.25,.15),.75);path(q);stroke(w,k)
def along(streets,cx,cy,rmax,sw,rows,big,rk,dens=1.):
    hs=[]
    for q in streets:
        q=resample(q);n=len(q)
        for sd in(1,-1):
            for row in range(rows):
                s=R.uniform(0,6)
                while s<n-2:
                    i=int(s);t=q[min(i+3,n-1)]-q[max(i-3,0)];t/=max(np.hypot(*t),1e-6);nn=np.array((-t[1],t[0]))*sd
                    L=R.uniform(*big);D=R.uniform(big[0]*.62,big[0]*.8);off=sw/2+1.2+D/2+row*(D+1.4)
                    c0=q[i]+nn*off+t*L/2;a=math.atan2(t[1],t[0])
                    ca,sa=math.cos(a),math.sin(a);qq=[(c0[0]+ca*u-sa*v,c0[1]+sa*u+ca*v) for u,v in((-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2))]
                    if math.hypot(c0[0]-cx,c0[1]-cy)<rmax and R.random()<dens and free(qq,0):mark(qq,0);hs.append((c0,L,D,a,R.choice(rk)));s+=L+R.uniform(.3,1.4)
                    else:s+=3
    return hs
def infill(cx,cy,rmax,n,big,rk,hs):
    for _ in range(n*12):
        if n<=0:break
        a,u=R.random()*6.28,rmax*math.sqrt(R.random());x,y=cx+u*math.cos(a),cy+u*math.sin(a);L=R.uniform(*big);D=L*R.uniform(.6,.8);t=a+(math.pi/2 if R.random()<.5 else 0)
        ca,sa=math.cos(t),math.sin(t);qq=[(x+ca*p-sa*q,y+sa*p+ca*q) for p,q in((-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2))]
        if free(qq,0):mark(qq,0);hs.append((np.array((x,y)),L,D,t,R.choice(rk)));n-=1
    return hs
def drawhouses(hs):
    for c0,L,D,a,k in sorted(hs,key=lambda h:h[0][1]):roof(c0[0],c0[1],L,D,a,k)
def wallring(cx,cy,rx,ry,n_t,gates,k=(.58,.30,.20),w=7):
    P=[(cx+rx*math.cos(t),cy+ry*math.sin(t)) for t in np.linspace(0,2*math.pi,240)]
    def gap(t):return any(abs((t-g+math.pi)%(2*math.pi)-math.pi)<.10*(130/rx) for g in gates)
    segs=[];cur=[]
    for t,p in zip(np.linspace(0,2*math.pi,240),P):
        if gap(t):
            if cur:segs.append(cur);cur=[]
        else:cur.append(p)
    if cur:segs.append(cur)
    for s in segs:path([(x+2,y+3) for x,y in s]);stroke(w+2,(.08,.05,.03),.4)
    for s in segs:path(s);stroke(w+2.5,INK);path(s);stroke(w,k);path(s);stroke(1.2,(1,.9,.8),.25)
    for i in range(n_t):
        t=2*math.pi*i/n_t+.13
        if gap(t) or any(abs((t-g+math.pi)%(2*math.pi)-math.pi)<.22*(130/rx) for g in gates):continue
        x,y=cx+rx*math.cos(t),cy+ry*math.sin(t);c.new_path();c.arc(x+1.5,y+2,w*.95,0,6.3);fill((.08,.05,.03),.4);c.new_path();c.arc(x,y,w*.95,0,6.3);fill(k,1,True);stroke(1.8)
    for g in gates:
        x,y=cx+rx*math.cos(g),cy+ry*math.sin(g);roof(x,y,w*2.6,w*2.0,g+math.pi/2,(.62,.30,.18))
def clip_streets(cx,cy,r):
    out=[]
    for q in RPX:
        q=resample(q,2.);ins=np.hypot(q[:,0]-cx,q[:,1]-cy)<r;run=[]
        for p,o in zip(q,ins):
            if o:run.append(tuple(p))
            elif len(run)>3:out.append(run);run=[]
            else:run=[]
        if len(run)>3:out.append(run)
    return out
def gate_angles(cx,cy,rx,ry):
    g=[]
    for q in RPX:
        q=np.array(q);e=np.hypot((q[:,0]-cx)/rx,(q[:,1]-cy)/ry)-1
        for i in np.nonzero(e[:-1]*e[1:]<0)[0]:
            a=math.atan2((q[i,1]-cy)/ry,(q[i,0]-cx)/rx)
            if all(abs((a-b+math.pi)%(2*math.pi)-math.pi)>.35 for b in g):g.append(a)
    return g
def trees_in(cx,cy,r,n,k=(.27,.40,.20)):
    for _ in range(n*8):
        a,u=R.random()*6.28,r*math.sqrt(R.random());x,y=cx+u*math.cos(a),cy+u*math.sin(a);s=R.uniform(3.5,5.5);q=[(x-s,y-s),(x+s,y-s),(x+s,y+s),(x-s,y+s)]
        if n>0 and free(q,0):mark(q,0);ptree(x,y,s,k);n-=1
def ptree(x,y,s,k=(.27,.40,.20)):
    c.new_path();c.arc(x+s*.3,y+s*.4,s,0,6.3);fill((.05,.06,.03),.35);c.new_path();c.arc(x,y,s,0,6.3);fill(k,1,True);stroke(max(.8,s*.12),(.10,.14,.07),.9)
    c.new_path();c.arc(x-s*.3,y-s*.3,s*.45,0,6.3);fill((.85,.95,.6),.16)
STY={'Ironhollow':[(.40,.42,.45),(.46,.46,.48)],'Whitecut':[(.52,.52,.52),(.60,.58,.55)],'Rootwater':[(.56,.46,.28),(.50,.42,.26)],'Reedham':[(.56,.48,.30),(.60,.50,.32)],'Pinewatch':[(.44,.32,.22),(.40,.30,.20)]}
SERV={}  # where the pins go
def generic(kind,n,x,z,r):
    cx,cy=X(x),Y(z);rk=STY.get(n,RED);st=clip_streets(cx,cy,r*1.25)
    if kind=='town':
        st+=[[(cx+r*.5*math.cos(t),cy+r*.42*math.sin(t)) for t in np.linspace(0,2*math.pi,80)]]
        for a in np.linspace(0,2*math.pi,7)[:-1]+R.uniform(0,1):st.append([(cx+r*.12*math.cos(a),cy+r*.12*math.sin(a)),(cx+r*.9*math.cos(a),cy+r*.9*math.sin(a))])
    else:st+=[[(cx+r*.42*math.cos(t),cy+r*.34*math.sin(t)) for t in np.linspace(.4,5.2,40)]]
    sq=r*.15;c.new_path();c.save();c.translate(cx,cy);c.scale(1,.8);c.arc(0,0,sq,0,6.3);c.restore();fill((.78,.70,.52),1,True);stroke(1.4,(.34,.25,.15),.7)
    for q in st:lane(q,5 if kind=='town' else 3.6)
    for q in st:cv2.polylines(OCC,[np.array(q).round().astype('i4')],False,255,6 if kind=='town' else 5)
    cv2.circle(OCC,(int(cx),int(cy)),int(sq),255,-1)
    rmax=r*.86 if kind=='town' else r*.9;hs=along(st,cx,cy,rmax,5 if kind=='town' else 3.8,3 if kind=='town' else 2,(13,20) if kind=='town' else (10,15),rk,.97 if kind=='town' else .85);hs=infill(cx,cy,rmax,160 if kind=='town' else 20,(10,15),rk,hs)
    drawhouses(hs);trees_in(cx,cy,r*.8,6 if kind=='town' else 5)
    if kind=='town':wallring(cx,cy,r*.94,r*.84,22,gate_angles(cx,cy,r*.94,r*.84),w=5.5)
    SERV[n]=(cx,cy,[h[0] for h in hs])
def highcrown():
    cx,cy,r=X(CITY['x']),Y(CITY['z']),RAD['Highcrown'];rx,ry=r,r*.86;gates=gate_angles(cx,cy,rx,ry)
    if len(gates)<4:gates+=[a for a in(-math.pi/2,0,math.pi/2,math.pi) if all(abs(a-b)>.6 for b in gates)][:4-len(gates)]
    # castle hill in the north, the market in the middle, the cathedral in the east
    kx,ky=cx-r*.05,cy-r*.52;mx,my=cx+r*.04,cy+r*.06;ex,ey=cx+r*.52,cy+r*.02
    c.new_path();c.save();c.translate(kx,ky);c.scale(1,.72);c.arc(0,0,r*.30,0,6.3);c.restore();fill((.70,.68,.60),1,True);stroke(2.4)
    cv2.ellipse(OCC,(int(kx),int(ky)),(int(r*.33),int(r*.25)),0,0,360,255,-1)
    st=[[(mx+r*.13*math.cos(a)*1.25,my+r*.13*math.sin(a)),(cx+rx*1.02*math.cos(a),cy+ry*1.02*math.sin(a))] for a in gates]
    for a in np.linspace(0,2*math.pi,17)[:-1]+.26:
        if all(abs((a-g+math.pi)%(2*math.pi)-math.pi)>.3 for g in gates):st.append([(cx+rx*.30*math.cos(a),cy+ry*.30*math.sin(a)),(cx+rx*.93*math.cos(a),cy+ry*.93*math.sin(a))])
    for f_ in(.30,.52,.76):st.append([(cx+rx*f_*math.cos(t),cy+ry*f_*math.sin(t)) for t in np.linspace(0,2*math.pi,160)])
    c.new_path();c.save();c.translate(mx,my);c.scale(1.25,1);c.arc(0,0,r*.13,0,6.3);c.restore();fill((.82,.76,.62),1,True);stroke(2)
    for q in st:lane(q,6.5)
    for q in st:cv2.polylines(OCC,[np.array(q).round().astype('i4')],False,255,8)
    cv2.ellipse(OCC,(int(mx),int(my)),(int(r*.17),int(r*.14)),0,0,360,255,-1)
    # the cathedral: a cross of roofs
    a=.1;cv2.circle(OCC,(int(ex),int(ey)),int(r*.12),255,-1);roof(ex,ey,r*.26,r*.075,a,(.42,.44,.48));roof(ex+r*.03,ey,r*.075,r*.17,a,(.42,.44,.48));c.new_path();c.arc(ex-r*.14,ey-r*.012,r*.035,0,6.3);fill((.46,.48,.52),1,True);stroke(1.5)
    hs=along(st,cx,cy,r*.9,6.5,3,(15,24),RED,.99);hs=infill(cx,cy,r*.88,600,(11,18),RED,hs);drawhouses(hs);trees_in(cx,cy,r*.85,14)
    # stalls on the market, the fountain in the middle
    for i in range(9):a=i/9*6.28+.2;roof(mx+r*.085*1.25*math.cos(a),my+r*.085*math.sin(a),6,4,a,(.80,.66,.40) if i%2 else (.52,.30,.28),False)
    c.new_path();c.arc(mx,my,5,0,6.3);fill((.55,.66,.72),1,True);stroke(1.4)
    # the King's castle
    q=[(kx-r*.2,ky-r*.12),(kx+r*.2,ky-r*.12),(kx+r*.2,ky+r*.12),(kx-r*.2,ky+r*.12)];path([(x+3,y+4) for x,y in q],True);fill((.05,.04,.03),.4);path(q,True);fill((.62,.60,.55),1,True);stroke(5,(.42,.40,.36));path(q,True);stroke(1.6)
    roof(kx,ky-r*.02,r*.22,r*.09,0,(.32,.38,.48));roof(kx-r*.05,ky+r*.06,r*.08,r*.06,0,(.32,.38,.48))
    for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1)):c.new_path();c.arc(kx+dx*r*.2,ky+dy*r*.12,6.5,0,6.3);fill((.60,.58,.53),1,True);stroke(1.6)
    c.new_path();c.arc(kx+r*.08,ky-r*.04,r*.045,0,6.3);fill((.56,.55,.52),1,True);stroke(1.8);c.new_path();c.arc(kx+r*.08,ky-r*.04,r*.022,0,6.3);fill((.30,.36,.46),1,True);stroke(1.2)
    wallring(cx,cy,rx,ry,40,gates,w=10);SERV['Highcrown']=(cx,cy,[h[0] for h in hs])
def marrows_end():
    B='/home/claude/big/';Wd=json.load(open(B+'out4/world.json'));FP=json.load(open(B+'fp.json'));TT=Wd['things'];NB=Wd['buildings'];ox,oz=-960,-1320;S_=1.55
    S2=1.45;G=lambda x,z:(X(ox)+x*K*S2,Y(oz)-z*K*S2);cx,cy=G(0,-40);r=170*K*S2
    import re;src=open(B+'world4.py').read();ns=dict(np=np);i=src.index('def catmull');exec(src[i:src.index('px=lambda',i)],ns);i=src.index('RD=[');exec(src[i:src.index('lines=[',i)],ns)
    st=[]
    for k,w,P_ in ns['RD']:
        q=[G(a,b) for a,b in ns['catmull'](P_) if math.hypot(a,b+40)<240]
        if len(q)>3 and k!='foot':st.append(q)
    for q in st:lane(q,4.6)
    for q in st:cv2.polylines(OCC,[np.array(q).round().astype('i4')],False,255,5)
    hs=[];named={}
    for p in TT[:NB]:
        n=p['n']
        if n not in FP or n.startswith('Village') or math.hypot(p['x'],p['z']+40)>260:continue
        x0,x1,y0,y1=FP[n][:4];a=math.radians(p['yaw']);L=(x1-x0)*K*S2*1.25;D=(y1-y0)*K*S2*1.25;cx_,cy_=G(p['x'],p['z'])
        # model x runs along -yaw in the picture
        ang=-a;cc=(cx_,cy_);q=[(cc[0]+math.cos(ang)*u-math.sin(ang)*v,cc[1]+math.sin(ang)*u+math.cos(ang)*v) for u,v in((-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2))]
        mark(q,0);k=(.48,.36,.24) if n in('Barn','Garden_Shed','Granary') else (.44,.45,.47) if n=='Chapel' else R.choice(RED);hs.append((np.array(cc),L,D,ang,k));named.setdefault(n,np.array(cc))
    drawhouses(hs)
    for p in TT[:NB]:
        if p['n'] in('Village_Wall','Village_Wall_Water'):
            a=math.radians(p['yaw']);e=(2 if p['n']=='Village_Wall' else 6)*p.get('sx',1);path([G(p['x']+s*e*math.cos(a),p['z']-s*e*math.sin(a)) for s in(-1,1)]);stroke(8,INK);
    for p in TT[:NB]:
        if p['n'] in('Village_Wall','Village_Wall_Water'):
            a=math.radians(p['yaw']);e=(2.05 if p['n']=='Village_Wall' else 6)*p.get('sx',1);q=[G(p['x']+s*e*math.cos(a),p['z']-s*e*math.sin(a)) for s in(-1,1)];path(q);stroke(5.6,(.58,.30,.20));mark(q+[q[0]],2)
    for p in TT[:NB]:
        if p['n']=='Village_Wall_Tower':x,y=G(p['x'],p['z']);c.new_path();c.arc(x,y,6,0,6.3);fill((.58,.30,.20),1,True);stroke(1.6)
        if p['n']=='Village_Gate':x,y=G(p['x'],p['z']);roof(x,y,13,10,-math.radians(p['yaw']),(.62,.30,.18))
    trees_in(cx,cy,r*.8,5);SERV["Marrow's End"]=(cx,cy,[h[0] for h in hs]);SERV['me_named']={k:v for k,v in named.items()}
highcrown()
for kind,n,x,z,r in SETS[1:]:
    if n=="Marrow's End":marrows_end()
    else:generic(kind,n,x,z,r)
import castles as CASTLES
for nm,x,z,k in CLANS:cv2.ellipse(OCC,(int(X(x)),int(Y(z))),(175,125),0,0,360,255,-1)
# ---------------------------------------------------------------- mountains and forests
G_=[]
def mountain(x,y,s):
    h=s*R.uniform(.95,1.3);w=s*R.uniform(.8,1.);t=R.uniform(-.12,.12)*w;n=7;L=[(x-w,y)]
    for i in range(1,n):u=i/n;L.append((x-w+(w+t)*u+R.gauss(0,s*.035),y-h*u**1.1+R.gauss(0,s*.03)))
    pk=(x+t,y-h);Q=[]
    for i in range(1,n):u=i/n;Q.append((x+t+(w-t)*u+R.gauss(0,s*.035),y-h*(1-u)**1.1+R.gauss(0,s*.03)))
    Q.append((x+w,y));ridge=[pk]+[(x+t+s*(.10*i+R.uniform(-.08,.05)),y-h*(1-i/4.6)) for i in range(1,4)]+[(x+t+s*.30,y)]
    path(L+[pk]+Q,True);g=C.LinearGradient(x,y-h,x,y);g.add_color_stop_rgba(0,.86,.86,.84,1);g.add_color_stop_rgba(.55,.62,.62,.58,1);g.add_color_stop_rgba(1,.50,.52,.44,.0);c.set_source(g);c.fill()
    path(ridge+[(x+w,y)]+Q[::-1],True);g=C.LinearGradient(x,y-h,x,y);g.add_color_stop_rgba(0,.22,.22,.24,.70);g.add_color_stop_rgba(1,.25,.26,.22,0);c.set_source(g);c.fill()
    if s>95:sn=[pk]+[(x+t+(L[-1][0]-x-t)*f,pk[1]+h*.22*f*1.1) for f in(.35,)]+[(x+t-w*.12,y-h*.74),(x+t,y-h*.80),(x+t+w*.14,y-h*.72)];path([pk,(x+t-w*.22,y-h*.76),(x+t-w*.08,y-h*.80),(x+t+.02*w,y-h*.74),(x+t+w*.12,y-h*.79),(x+t+w*.22,y-h*.74)],True);fill((.98,.98,.97),.92)
    path(L+[pk]+Q);stroke(2.2,(.20,.19,.18),.9);path(ridge[:4]);stroke(1.3,(.20,.19,.18),.7)
inp=lambda P,x,z:cv2.pointPolygonTest(np.array(P,'f4').reshape(-1,1,2),(float(x),float(z)),True)
for poly,s0,s1,st in((MOUNT,66,130,160),(MOUNT2,58,104,150),(MOUNT3,52,90,140)):
    xs=[p[0] for p in poly];zs=[p[1] for p in poly]
    for z in np.arange(min(zs),max(zs),st*.74):
        for x in np.arange(min(xs),max(xs),st*1.2):
            a,b=x+R.uniform(-.45,.45)*st,z+R.uniform(-.35,.35)*st;e=inp(poly,a,b)
            if e>8 and land[int(Y(b)),int(X(a))]>127 and all(math.hypot(X(a)-X(cx_),Y(b)-Y(cz_))>300 for _,cx_,cz_,_ in CLANS):s=s0+(s1-s0)*min(1,e/330)*R.uniform(.8,1.15);G_.append((Y(b),mountain,(X(a),Y(b),s*K*2.2)))
def pine(x,y,s):path([(x-s*.42,y),(x,y-s*1.5),(x+s*.42,y)],True);fill((.05,.06,.04),.3,False);path([(x-s*.42+2,y+2),(x+2,y-s*1.5+2),(x+s*.42+2,y+2)],True);fill((.05,.05,.03),.25);path([(x-s*.42,y),(x,y-s*1.5),(x+s*.42,y)],True);fill((.16,.26,.18),1,True);stroke(1.2,(.06,.10,.07));path([(x,y-s*1.5),(x+s*.42,y),(x+s*.05,y)],True);fill((.04,.08,.05),.45)
def oak(x,y,s,k):
    c.new_path();[c.new_sub_path() or c.arc(x+dx*s,y+dy*s,rr*s,0,6.3) for dx,dy,rr in((-.3,-.15,.42),(.3,-.12,.42),(0,-.45,.48))];fill(k,1,True);stroke(1.2,(.07,.10,.05),.9)
    c.new_path();c.arc(x-s*.12,y-s*.55,s*.2,0,6.3);fill((.9,1,.6),.15)
FK=dict(jungle=[(.18,.40,.18),(.24,.46,.20)],pine=None,kingswood=[(.32,.44,.20),(.28,.40,.18)],oldwood=[(.30,.40,.20),(.36,.42,.22)],southwood=[(.30,.42,.20),(.26,.38,.18)],birch=[(.40,.48,.24),(.34,.44,.22)])
for k_,cols in FK.items():
    P=REG[k_];xs=[X(p[0]) for p in P];ys=[Y(p[1]) for p in P];pp=np.array([T(p) for p in smooth(P,True)],'f4').reshape(-1,1,2);st=18 if k_!='pine' else 16
    for y in np.arange(min(ys),max(ys),st*.7):
        for x in np.arange(min(xs),max(xs),st):
            a,b=x+R.uniform(-.5,.5)*st,y+R.uniform(-.5,.5)*st
            if cv2.pointPolygonTest(pp,(float(a),float(b)),True)>R.gauss(4,5) and 0<=int(b)<H and 0<=int(a)<W and OCC[int(b),int(a)]==0:
                G_.append((b,pine,(a,b,R.uniform(15,22))) if cols is None or (k_=='oldwood' and R.random()<.3) else (b,oak,(a,b,R.uniform(13,19),R.choice(cols))))
for _ in range(2600):
    x,y=R.uniform(OX+20,OX+MP-20),R.uniform(OY+20,OY+MP-20)
    if OCC[int(y),int(x)]==0 and land[int(y),int(x)]>127 and all(inp(REG[k],(x-OX)/K-HF,HF-(y-OY)/K)<-15 for k in REG if k not in('moor','marsh')) and R.random()<.45:G_.append((y,oak,(x,y,R.uniform(9,13),(.36,.46,.22))))
def reeds(x,y):
    for k in range(4):path([(x+k*4-6,y),(x+k*4-6+R.uniform(-2,2),y-R.uniform(7,12))]);stroke(1.4,(.22,.30,.18))
for _ in range(900):
    x,z=R.uniform(-700,1100),R.uniform(-1900,-700)
    if inp(REG['marsh'],x,z)>10 and OCC[int(Y(z)),int(X(x))]==0:G_.append((Y(z),reeds,(X(x),Y(z))))
# ---------------------------------------------------------------- strongholds and special places, drawn from the side
exec(open('/home/claude/plan/draw3.py').read().split("def house(x,y,s")[0].split("# ---------------- painted ground")[0].split("rng=np.random")[0]) if 0 else None
def house3(x,y,s,roof_=(.66,.27,.16),wall=(.90,.84,.70),rev=False):
    w,h,d=s*.62,s*.42,s*.62;f=-1 if rev else 1
    path([(x-f*w*.5,y),(x-f*w*.5,y-h),(x-f*w*.5+f*d*.36,y-h-s*.40),(x-f*w*.5+f*d*.72,y-h),(x-f*w*.5+f*d*.72,y)],True);fill(wall,1,True);stroke(2)
    path([(x-f*w*.5+f*d*.72,y-h),(x-f*w*.5+f*d*.36,y-h-s*.40),(x+f*w*.75,y-h-s*.40),(x+f*w*1.1,y-h)],True);fill(roof_,1,True);stroke(2)
    path([(x-f*w*.5+f*d*.72,y),(x-f*w*.5+f*d*.72,y-h),(x+f*w*1.1,y-h),(x+f*w*1.1,y)],True);fill((wall[0]*.8,wall[1]*.78,wall[2]*.74),1,True);stroke(2)
src=open('/home/claude/plan/draw3.py').read();a=src.index('def towr(');b=src.index('def church(');d_=src.index('CC=dict(');e_=src.index('def emblem(');f_=src.index('def fort(');g_=src.index('CC=dict(')
blk=src[a:b]+src[b:src.index('\n',b)+1]+src[f_:d_]+src[d_:e_]+src[e_:src.index('for nm,x,z,k in CLANS:',e_)]
blk=blk.replace('house(','house3(').replace('def house3(','def _x(')
exec(blk,globals())
for nm,x,z,k in CLANS:
    G_.append((Y(z)+60,CASTLES.CLANDRAW2[k],(c,X(x),Y(z)+10)))
for nm,x,z,k in SPECIAL:
    f=dict(fort=fort,abbey=abbey,ruincity=ruincity,temple=temple,manor=manor)[k]
    def big(f,x=X(x),y=Y(z)+18):c.save();c.translate(x,y);c.scale(1.2,1.2);f(0,0);c.restore()
    G_.append((Y(z)+50,big,(f,)))
def windm(x,y):
    path([(x-7,y+11),(x-5,y-11),(x+5,y-11),(x+7,y+11)],True);fill((.90,.84,.72),1,True);stroke(1.8);path([(x-6,y-10),(x,y-19),(x+6,y-10)],True);fill((.62,.25,.16),1,True);stroke(1.6)
    for a in(.5,2.07,3.64,5.21):path([(x,y-10),(x+20*math.cos(a),y-10+20*math.sin(a))]);stroke(3.6,(.93,.88,.76));path([(x,y-10),(x+20*math.cos(a),y-10+20*math.sin(a))]);stroke(1.4)
def farmstead(x,y):
    a=R.uniform(0,3.14);roof(x,y,14,9,a,R.choice(RED));roof(x+math.cos(a+1.57)*13,y+math.sin(a+1.57)*13,12,8,a+1.57,(.50,.38,.24));roof(x+math.cos(a)*14,y+math.sin(a)*14,8,6,a,(.52,.40,.26))
for q in PLACES:
    if q[0]!='p':continue
    x,y=X(q[3]),Y(q[4])
    if q[1]=='farm':farmstead(x,y);cv2.circle(OCC,(int(x),int(y)),18,255,-1)
    elif q[1]=='windmill':G_.append((y+11,windm,(x,y)))
    elif q[1] in('hut','lodge','hermit','camp','inn','mine'):roof(x,y,13,9,R.uniform(0,3),(.50,.40,.26) if q[1]!='inn' else RED[0]);cv2.circle(OCC,(int(x),int(y)),14,255,-1)
    elif q[1]=='light':G_.append((y+14,towr,(x,y+14,12,34,'cone',(.86,.82,.74),(.66,.20,.14))))
    elif q[1]=='ferry':path([(x-12,y),(x-8,y+6),(x+8,y+6),(x+12,y)],True);fill((.50,.34,.20),1,True);stroke(1.6)
for _,f,a in sorted(G_,key=lambda t:t[0]):f(*a)
# ---------------------------------------------------------------- pins
LT=(1,.98,.94)
def glyph(k):
    L=lambda P,w=2.2:(path(P),stroke(w,LT))
    F=lambda P:(path(P,True),fill(LT))
    if k=='sign':L([(0,10),(0,-11)],2.6);F([(-9,-9),(6,-9),(10,-6),(6,-3),(-9,-3)]);F([(9,-1),(-6,-1),(-10,2),(-6,5),(9,5)])
    elif k=='mug':F([(-7,-6),(5,-6),(5,9),(-7,9)]);c.new_path();c.arc(6,1.5,4.5,-1.6,1.6);stroke(2.4,LT);c.new_path();[c.new_sub_path() or c.arc(dx,-7,3.4,0,6.3) for dx in(-5,-1,3)];fill(LT)
    elif k=='anvil':F([(-11,-5),(9,-5),(5,0),(3,0),(3,4),(7,9),(-7,9),(-3,4),(-3,0),(-8,0)])
    elif k=='bag':c.new_path();c.arc(0,3,8,0,6.3);fill(LT);F([(-4,-10),(4,-10),(2,-4),(-2,-4)])
    elif k=='bang':F([(-2.6,-11),(2.6,-11),(1.6,4),(-1.6,4)]);c.new_path();c.arc(0,8.5,2.6,0,6.3);fill(LT)
    elif k=='bread':c.new_path();c.save();c.scale(1.5,1);c.arc(0,1,6.5,0,6.3);c.restore();fill(LT);[L([(a,-3),(a+3,5)],1.6) for a in()]
    elif k=='bell':F([(-8,6),(-6,-2),(-4,-8),(0,-10),(4,-8),(6,-2),(8,6)]);c.new_path();c.arc(0,8,2.5,0,6.3);fill(LT)
    elif k=='q':c.select_font_face('Cinzel',0,1);c.set_font_size(22);c.move_to(-7,8);c.text_path('?');fill(LT)
    elif k=='skull':c.new_path();c.arc(0,-2,8.5,0,6.3);fill(LT);F([(-5,3),(5,3),(4,10),(-4,10)]);[(c.new_path(),c.arc(dx,-2,2.4,0,6.3),fill((.62,.16,.12))) for dx in(-3.5,3.5)]
    elif k=='swords':L([(-8,-8),(8,8)],3);L([(8,-8),(-8,8)],3);L([(-9,3),(-3,9)],2.2);L([(9,3),(3,9)],2.2)
    elif k=='cave':c.new_path();c.arc(0,5,10,math.pi,0);c.line_to(10,8);c.line_to(-10,8);c.close_path();fill(LT);c.new_path();c.arc(0,6,5,math.pi,0);c.line_to(5,8);c.line_to(-5,8);c.close_path();fill((.62,.16,.12))
    elif k=='ruin':F([(-8,10),(-8,-7),(-3,-7),(-3,10)]);F([(3,10),(3,-1),(5,-4),(8,0),(8,10)])
    elif k=='grave':L([(0,-11),(0,11)],3.6);L([(-7,-4),(7,-4)],3.6)
    elif k=='tower':F([(-6,11),(-6,-5),(-8,-5),(-8,-11),(-3,-11),(-3,-8),(3,-8),(3,-11),(8,-11),(8,-5),(6,-5),(6,11)])
    elif k=='battle':F([(-8,-9),(8,-9),(8,0),(0,11),(-8,0)])
    elif k=='shrine':F([(0,-12),(6,-2),(5,6),(0,9),(-5,6),(-6,-2)])
    elif k=='stones':[F([(a,9),(a-1,9-hh),(a+4,8-hh),(a+5,9)]) for a,hh in((-11,13),(-3,19),(6,14))]
    elif k=='tree':L([(0,11),(0,0)],3.6);c.new_path();c.arc(0,-4,8,0,6.3);fill(LT)
    elif k=='wreck':F([(-12,2),(-8,9),(8,9),(12,2)]);L([(-2,2),(2,-12)]);L([(2,-12),(9,-3)],1.8)
    elif k=='temple':F([(-11,9),(-8,2),(-5,2),(-3,-5),(-1,-5),(0,-11),(1,-5),(3,-5),(5,2),(8,2),(11,9)])
    elif k=='nest':c.new_path();c.arc(0,-2,9,0,6.3);fill(LT);[(c.new_path(),c.arc(dx,-2,2.4,0,6.3),fill((.62,.16,.12))) for dx in(-3.6,3.6)];F([(-6,5),(6,5),(4,10),(-4,10)])
PC=dict(blue=(.28,.46,.70),yellow=(.80,.64,.14),red=(.66,.18,.14),slate=(.32,.35,.42),grey=(.42,.42,.40))
PINS=[]
def pin(x,y,k,colr,s=1.):
    c.save();c.translate(x,y);c.scale(s,s);c.new_path();c.move_to(0,0);c.curve_to(-6,-12,-17,-20,-17,-34);c.arc(0,-34,17,math.pi,0);c.curve_to(17,-20,6,-12,0,0);c.close_path()
    c.save();c.translate(3,3);c.restore();col(.05,.04,.03,.35);c.save();c.translate(2.5,2.5);c.fill_preserve();c.restore();c.new_path();c.move_to(0,0);c.curve_to(-6,-12,-17,-20,-17,-34);c.arc(0,-34,17,math.pi,0);c.curve_to(17,-20,6,-12,0,0);c.close_path()
    col(*PC[colr]);c.fill_preserve();g=C.LinearGradient(0,-52,0,0);g.add_color_stop_rgba(0,1,1,1,.30);g.add_color_stop_rgba(1,0,0,0,.18);c.set_source(g);c.fill_preserve();stroke(2.2,(.12,.10,.10))
    c.translate(0,-34);c.scale(.82,.82);glyph(k if colr!='slate' or k!='sign' else 'sign');c.restore();PINS.append((x,y,k,colr))
SVC=[('sign','slate'),('mug','blue'),('anvil','blue'),('bag','blue'),('bang','yellow')]
used=[]
def put_pin(x,y,k,colr,s=1.):
    for _ in range(30):
        if all(math.hypot(x-a,y-b)>40*s for a,b in used):break
        x+=R.uniform(-14,14);y+=R.uniform(-14,14)
    used.append((x,y));pin(x,y,k,colr,s)
def pick(lst,cx,cy,rmin,rmax,a0):
    best=min(lst,key=lambda p:abs(math.hypot(p[0]-cx,p[1]-cy)-(rmin+rmax)/2)+60*abs(((math.atan2(p[1]-cy,p[0]-cx)-a0+math.pi)%(2*math.pi))-math.pi)) if lst else (cx,cy);return best
for kind,n,x,z,r in SETS:
    cx,cy,hs=SERV[n];hs=[tuple(h) for h in hs]
    if n=="Marrow's End":
        nm=SERV['me_named']
        for b,k,cl in(('Inn','mug','blue'),('Smithy','anvil','blue'),('Bakery','bread','blue'),('Post_House','bang','yellow'),('Chapel','bell','blue')):
            if b in nm:put_pin(*nm[b],k,cl,1.1)
        put_pin(cx+18,cy+10,'sign','slate',1.1);continue
    kinds=[('sign','slate'),('bang','yellow')]+([('mug','blue'),('anvil','blue'),('bag','blue')] if kind!='village' else [('mug','blue')])
    if kind=='city':kinds+=[('mug','blue'),('bag','blue'),('bang','yellow'),('sign','slate'),('sign','slate'),('anvil','blue')]
    for i,(k,cl) in enumerate(kinds):
        a0=-2.2+i*2.39;p=pick(hs,cx,cy,r*.15,r*.75,a0) if hs else (cx,cy);hs=[h for h in hs if h!=p];put_pin(p[0],p[1],k,cl,.95*1.3 if kind=='city' else 1.12)
for nm,x,z,k in CLANS:put_pin(X(x)+150,Y(z)+60,'sign','slate',1.1)
GK=dict(cave=('cave','red'),nest=('nest','red'),bandit=('swords','red'),ruin=('ruin','slate'),grave=('grave','slate'),tower=('tower','yellow'),battle=('battle','slate'),shrine=('shrine','slate'),stones=('stones','slate'),tree=('tree','slate'),wreck=('wreck','slate'),temple=('temple','slate'))
for q in sorted(PLACES,key=lambda q:-q[4]):
    if q[0]=='p':
        if q[1] in('inn','mine','camp'):put_pin(X(q[3]),Y(q[4])-6,{'inn':'mug','mine':'anvil','camp':'swords'}[q[1]],'blue' if q[1]!='camp' else 'red',1.0)
        continue
    if q[1] in GK:k,cl=GK[q[1]];put_pin(X(q[3]),Y(q[4]),k,cl,1.0)
# ---------------------------------------------------------------- names
def text(s,x,y,size,font='IM FELL English SC',k=INK,halo=8,slant=0,ls=0,rot=0,hc=(.95,.90,.76),bold=False):
    c.select_font_face(font,C.FONT_SLANT_ITALIC if slant else 0,C.FONT_WEIGHT_BOLD if bold else 0);c.set_font_size(size);w=sum(c.text_extents(ch)[4]+ls for ch in s)-ls
    c.save();c.translate(x,y);c.rotate(rot);c.new_path();p_=-w/2
    for ch in s:c.move_to(p_,0);c.text_path(ch);p_+=c.text_extents(ch)[4]+ls
    if halo:col(*hc,.9);c.set_line_width(halo);c.stroke_preserve()
    col(*k);c.fill();c.restore()
RN=(.24,.17,.10)
for s,x,z,sz,r_,ls in(('THE GREY TEETH',-2250,2330,80,-.03,20),('BLACKPINE',-2480,300,60,0,16),('THE GREY MOOR',-2300,-2600,58,0,14),('THE OVERGROWTH',1520,-2180,58,0,14),('THE DROWNED MARSH',250,-1700,48,0,10),('KINGSWOOD',820,140,40,0,9),('THE GREEN SEA',2840,-100,58,1.571,22),('MIRROR LAKE',900,2370,44,0,10)):
    w_='SEA' in s or 'LAKE' in s;text(s,X(x),Y(z),sz,'Cinzel',(.15,.25,.30) if w_ else RN,9,ls=ls,rot=r_,hc=(.72,.78,.74) if w_ else (.92,.88,.74),bold=True)
text('River Marrow',X(-700),Y(-1030),34,'IM FELL English',(.12,.24,.30),7,slant=1,rot=-.10);text('River Silver',X(2010),Y(1245),30,'IM FELL English',(.12,.24,.30),6,slant=1,rot=1.35)
text('HIGHCROWN',X(CITY['x']),Y(CITY['z'])+RAD['Highcrown']*.88+62,70,'Cinzel',(.44,.10,.07),12,ls=6,bold=True);text("the King's city",X(CITY['x']),Y(CITY['z'])+RAD['Highcrown']*.88+100,34,'IM FELL English',INK,7,slant=1)
for nm,x,z,r,why in TOWNS:
    me=nm=="Marrow's End";dy=RAD[nm]*.92+44;text(nm.upper(),X(x),Y(z)+dy,50 if me else 44,'Cinzel',(.44,.10,.07) if me else INK,9,ls=2,bold=True);text(why if not me else 'start of the game',X(x),Y(z)+dy+32,30,'IM FELL English',INK,7,slant=1)
for nm,x,z,r,why in VILLAGES:text(nm,X(x),Y(z)+RAD[nm]*.9+36,38);text(why,X(x),Y(z)+RAD[nm]*.9+62,26,'IM FELL English',INK,6,slant=1)
for nm,x,z,k in CLANS:text(nm.upper(),X(x),Y(z)+92,46,'Cinzel',CD[k],10,ls=2,bold=True);text('clan stronghold',X(x),Y(z)+122,28,'IM FELL English',INK,7,slant=1);emblem(k,X(x)-150,Y(z)-80,.95)
for nm,x,z,k in SPECIAL:text(nm,X(x),Y(z)+(96 if k=='ruincity' else 84),38)
c.restore()
sf.flush();mm=np.frombuffer(buf,'u1').reshape(H,W,4)[OY:OY+MP,OX:OX+MP,:3].copy();cv2.imwrite('/mnt/user-data/outputs/Minimap_Floor1_Painted.png',mm)
# ---------------------------------------------------------------- the frame: grid, banner, compass, key
for o,w in((0,9),(-14,2.5),(-22,4.5)):c.rectangle(OX+o,OY+o,MP-2*o,MP-2*o);stroke(w)
for i in range(1,6):
    v=OX+MP*i/6;path([(v,OY),(v,OY+MP)]);stroke(2,INK,.32);path([(OX,v),(OX+MP,v)]);stroke(2,INK,.32)
    for o in(OY-22,OY+MP+22):path([(v,o-12),(v,o+12)]);stroke(3)
    for o in(OX-22,OX+MP+22):path([(o-12,v),(o+12,v)]);stroke(3)
for i in range(6):
    m=OX+MP*(i+.5)/6;L='ABCDEF'[i];text(L,m,OY-50,62,'Cinzel',INK,0,bold=True);text(L,m,OY+MP+112,62,'Cinzel',INK,0,bold=True);text(str(i+1),OX-78,m+22,62,'Cinzel',INK,0,bold=True);text(str(i+1),OX+MP+78,m+22,62,'Cinzel',INK,0,bold=True)
bx,by,bw=OX+MP/2,OY+150,1500
def ribbon():
    path([(bx-bw/2-120,by-30),(bx-bw/2-40,by-30),(bx-bw/2-40,by+60),(bx-bw/2-120,by+60),(bx-bw/2-80,by+15)],True);fill((.84,.74,.56),1,True);stroke(3)
    path([(bx+bw/2+120,by-30),(bx+bw/2+40,by-30),(bx+bw/2+40,by+60),(bx+bw/2+120,by+60),(bx+bw/2+80,by+15)],True);fill((.84,.74,.56),1,True);stroke(3)
    c.new_path();c.move_to(bx-bw/2,by-70);c.curve_to(bx-bw/4,by-90,bx+bw/4,by-90,bx+bw/2,by-70);c.line_to(bx+bw/2,by+40);c.curve_to(bx+bw/4,by+20,bx-bw/4,by+20,bx-bw/2,by+40);c.close_path();fill((.93,.86,.70),1,True);stroke(4)
ribbon();text('THE KINGDOM OF THE FIRST FLOOR',bx,by+2,78,'Cinzel',(.30,.12,.07),0,ls=4,bold=True)
cx,cy,rr=X(2760),Y(1300),150
c.new_path();c.arc(cx,cy,rr*.72,0,6.3);stroke(3);c.new_path();c.arc(cx,cy,rr*.62,0,6.3);stroke(1.6)
for i in range(8):
    a=i*math.pi/4;l=rr if i%2==0 else rr*.6;u=(math.sin(a),-math.cos(a));v=(-u[1],u[0])
    for s_,k_ in((1,INK),(-1,(.95,.90,.78))):path([(cx,cy),(cx+v[0]*s_*l*.17,cy+v[1]*s_*l*.17),(cx+u[0]*l,cy+u[1]*l)],True);fill(k_,1,True);stroke(2)
for L,a in(('N',0),('E',90),('S',180),('W',270)):r_=rr+38;text(L,cx+r_*math.sin(math.radians(a)),cy-r_*math.cos(math.radians(a))+16,44,'Cinzel',INK,8,bold=True)
x0,y0=OX+60,OY+MP-90;L=1000*K;c.rectangle(x0-30,y0-80,L+120,130);fill((.93,.86,.70),.92,True);stroke(3)
for i in range(4):c.rectangle(x0+L*i/4,y0-8,L/4,16);fill(INK if i%2==0 else (.95,.90,.78),1,True);stroke(1.6)
text('0',x0,y0-30,30,'IM FELL English',INK,0);text('1 km',x0+L,y0-30,30,'IM FELL English',INK,0);text('one square of the grid is 1 km',x0+L/2,y0+38,26,'IM FELL English',INK,0,slant=1)
lx,ly=X(2230),Y(-1250);lw,lh=560,740;c.rectangle(lx,ly,lw,lh);fill((.93,.86,.70),.95,True);stroke(4);c.rectangle(lx+8,ly+8,lw-16,lh-16);stroke(1.5)
text('KEY',lx+lw/2,ly+56,40,'Cinzel',INK,0,ls=4,bold=True)
for i,(k,cl,t) in enumerate((('sign','slate','Signpost, fast travel'),('bang','yellow','Notice board, work'),('mug','blue','Inn'),('anvil','blue','Smith'),('bag','blue','Shop'),('tower','yellow','Old tower, clan fights'),('ruin','slate','Ruin or secret'),('nest','red','Danger: monsters'),('swords','red','Danger: bandits'))):
    yy=ly+130+i*68;pin(lx+52,yy+34,k,cl,.95);PINS.pop();text(t,lx+300,yy+12,34,'IM FELL English',INK,0)
c.save()
sf.flush();out=np.frombuffer(buf,'u1').reshape(H,W,4)[...,:3].copy();cv2.imwrite('/mnt/user-data/outputs/Floor1_Painted_Map.jpg',out,[1,92]);cv2.imwrite('/tmp/pm.jpg',cv2.resize(out,(1600,1600),interpolation=cv2.INTER_AREA));print('ok')
