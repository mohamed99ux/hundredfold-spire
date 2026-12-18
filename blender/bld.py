import sys,math,random;sys.path[:0]=['/home/claude/vil','/home/claude/big']
import bpy,numpy as np
from contextlib import contextmanager
from mathutils import Vector as V,Matrix,noise
import kit
from kit import Mesh,Rz,Rx,Ry
R=kit.R;SC=kit.SC
SC.update(Dark=(1,1),Stone=(2.6,2.6),StoneB=(2.4,2.4),StoneOld=(2.2,2.2),Plaster=(3,3),PlasterB=(2.8,2.8),PlasterC=(3,3),Beam=(1.3,1.9),Board=(1.1,1.8),Planks=(2.,2.),PlanksGrey=(1.5,1.5),Door=(1.6,1.6),Reed=(4,4),ReedCut=(1.1,1.1),Shingle=(3.4,3.4),Slate=(4,4),Tile=(2.5,2.5),TileOld=(3.0,3.0),Brick=(2.2,2.2),Mossy=(2.6,2.6),RockDark=(2.2,2.2),Cobble=(2.6,2.6),Block=(1.6,1.6),Timber=(1.3,1.9),DockWood=(1.1,1.8),Thatch=(1.1,1.1))
ALIAS=dict(Timber='Beam',DockWood='Board',Thatch='ReedCut')
TX='/home/claude/big/tex/';OLD='/home/claude/vil/tex/'
def MAT(n):
    n=ALIAS.get(n,n);m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];L=nt.links
    def im(f,c,y):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name=c;t.location=(-700,y);return t
    import os
    if n=='Glow':p.inputs['Emission Color'].default_value=(1,.62,.25,1);p.inputs['Emission Strength'].default_value=4
    elif n=='BlackGlass':p.inputs['Base Color'].default_value=(.01,.01,.012,1);p.inputs['Roughness'].default_value=.08
    elif n=='Dark':p.inputs['Base Color'].default_value=(.012,.010,.008,1);p.inputs['Roughness'].default_value=1
    elif n=='Glass':
        a=im(OLD+'Window_Albedo.png','sRGB',0);L.new(a.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.16;b=im(OLD+'Window_Light.png','sRGB',-300);L.new(b.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.02
    elif n=='Plants':a=im(OLD+'Plants_Albedo.png','sRGB',0);L.new(a.outputs[0],p.inputs['Base Color']);L.new(a.outputs[1],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.8
    elif os.path.exists(TX+n+'_Albedo.jpg'):
        a=im(TX+n+'_Albedo.jpg','sRGB',300);L.new(a.outputs[0],p.inputs['Base Color']);b=im(TX+n+'_Normal.jpg','Non-Color',-300);k=nt.nodes.new('ShaderNodeNormalMap');k.location=(-350,-300);L.new(b.outputs[0],k.inputs[1]);L.new(k.outputs[0],p.inputs['Normal']);q=im(TX+n+'_Mask.png','Non-Color',0);i=nt.nodes.new('ShaderNodeMath');i.location=(-350,0);i.operation='SUBTRACT';i.inputs[0].default_value=1;L.new(q.outputs[1],i.inputs[1]);L.new(i.outputs[0],p.inputs['Roughness'])
    else:
        a=im(OLD+n+'_Albedo.png','sRGB',300);L.new(a.outputs[0],p.inputs['Base Color']);b=im(OLD+n+'_Normal.png','Non-Color',-300);k=nt.nodes.new('ShaderNodeNormalMap');L.new(b.outputs[0],k.inputs[1]);L.new(k.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.65
    return m
kit.MAT=MAT
HOL=None   # dict(mat=..,th=..) while a house that can be entered is being built
DOORS=[];PROPS=[]
@contextmanager
def hollow(m,mat='Plaster',th=.28):
    global HOL;HOL=dict(mat=mat,th=th);yield;HOL=None
def mark(m,p):m.v.append(tuple(p));return len(m.v)-1
@contextmanager
def at(m,x=0,y=0,rot=0,z=0,s=1):
    i=len(m.v);yield;M=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Scale(s,4)
    for k in range(i,len(m.v)):m.v[k]=tuple(M@V(m.v[k]))
def cuts(lo,hi,marks,step):
    k=sorted({round(x,4) for x in [lo,hi]+[c for c in marks if lo<c<hi]});o=[]
    for a,b in zip(k[:-1],k[1:]):n=max(1,int(round((b-a)/step)));o+=[a+(b-a)*i/n for i in range(n)]
    return o+[hi]
def sharedgrid(m,pts,uvs,keep,mat,smooth,n):
    """pts[i][j]; only the quads in keep(i,j); faces look along n"""
    o=len(m.v);b=len(pts[0]);m.v+=[tuple(p) for r in pts for p in r];mi=m.mi(mat);q=(V(pts[0][1])-V(pts[0][0])).cross(V(pts[1][0])-V(pts[0][0]));fl=q.dot(n)<0
    for i in range(len(pts)-1):
        for j in range(b-1):
            if not keep(i,j):continue
            c=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];c=c[::-1] if fl else c;m.f.append([o+a*b+k for a,k in c]);m.uv+=[tuple(uvs[a][k]) for a,k in c];m.m.append(mi);m.sm.append(smooth)
STONE=('Stone','StoneB','StoneOld','Brick')
def W_(s,z,w,h,t='w',**k):return dict(s=s,z=z,w=w,h=h,t=t,**k)    # s from the middle of the wall, z = sill height above the floor
def D_(s,w=1.05,h=2.05,**k):return dict(s=s,z=0,w=w,h=h,t='d',**k)
def wall(m,a,b,z0,z1,mat,ops=(),dp=.2,top=None,ou=0.,below=.0,thick=.0):
    H_=HOL if thick==0 else None;th=H_['th'] if H_ else 0
    a,b=V(a),V(b);d=(b-a);l=d.length;d/=l;n=V((d.y,-d.x));su,sv=SC[mat];bl=.035 if mat in STONE else .018;sd=R.random()*50
    O=[(l/2+o['s']-o['w']/2,l/2+o['s']+o['w']/2,z0+o['z'],z0+o['z']+o['h'],o) for o in ops]
    def P(s,z,off=0.):
        e=min(1,s/.35,(l-s)/.35);f=bl*noise.noise(V((s*.9+sd,z*.9,sd)))*max(0,e)*2;q=a+d*s+n*(f+off);return V((q.x,q.y,z))
    if top is None:
        S=cuts(0,l,[x for o in O for x in o[:2]],.55);Z=cuts(z0-below,z1,[x for o in O for x in o[2:4]]+[z0],.6)
        hole=lambda i,j:any(o[0]-.001<(S[j]+S[j+1])/2<o[1]+.001 and o[2]-.001<(Z[i]+Z[i+1])/2<o[3]+.001 for o in O)
        sharedgrid(m,[[P(s,z) for s in S] for z in Z],[[((s+ou)/su,z/sv) for s in S] for z in Z],lambda i,j:not hole(i,j),mat,True,V((n.x,n.y,0)))
        if th:
            im_=H_['mat'];si,ti=SC[im_];sharedgrid(m,[[P(s,z,-th) for s in S] for z in Z],[[((s+ou)/si,z/ti) for s in S] for z in Z],lambda i,j:not hole(i,j),im_,True,V((-n.x,-n.y,0)))
        if thick:sharedgrid(m,[[P(s,z,-thick) for s in S] for z in Z],[[((s+ou)/su,z/sv) for s in S] for z in Z],lambda i,j:not hole(i,j),mat,True,V((-n.x,-n.y,0)))
    else:
        S=cuts(0,l,[l/2],.5);Q=7;G=[[P(s,z0+(top(s)-z0)*i/Q) for s in S] for i in range(Q+1)];sharedgrid(m,G,[[((s+ou)/su,G[i][j].z/sv) for j,s in enumerate(S)] for i in range(Q+1)],lambda i,j:True,mat,True,V((n.x,n.y,0)))
        if th:G2=[[q-V((n.x,n.y,0))*th for q in r_] for r_ in G];sharedgrid(m,G2,[[((s+ou)/3,G[i][j].z/3) for j,s in enumerate(S)] for i in range(Q+1)],lambda i,j:True,H_['mat'],True,V((-n.x,-n.y,0)))
    for s0,s1,y0,y1,o in O:
        dd=o.get('dp',dp);rm=mat if mat in STONE else 'Beam'
        for (p,q,w_) in(((s0,y0),(s0,y1),(1,0)),((s1,y0),(s1,y1),(-1,0)),((s0,y1),(s1,y1),(0,-1)),((s0,y0),(s1,y0),(0,1))):
            A,B=P(*p),P(*q);i_=V((n.x,n.y,0))*(-max(dd,th)-(thick if o['t']=='o' else 0));f=[A,B,B+i_,A+i_];w=V((d.x*w_[0],d.y*w_[0],w_[1]));L=(B-A).length;q_=max(dd,th);u=[(0,0),(0,L/sv),(q_/su,L/sv),(q_/su,0)]
            if (f[1]-f[0]).cross(f[2]-f[0]).dot(w)<0:f=f[::-1];u=u[::-1]
            m.face(f,u,rm)
        c=P((s0+s1)/2,(y0+y1)/2,0);c=a+d*((s0+s1)/2);c=V((c.x,c.y,(y0+y1)/2));M=Matrix((V((d.x,d.y,0)),V((n.x,n.y,0)),V((0,0,1)))).transposed()
        if o['t']=='w':window(m,c,M,o['w'],o['h'],dd,o,mat)
        elif o['t']=='d':door(m,c,M,o['w'],o['h'],dd,o,mat)
        elif o['t']=='dark':
            e=[c+M@V((x,-dd,z)) for x,z in((-o['w']/2,-o['h']/2),(o['w']/2,-o['h']/2),(o['w']/2,o['h']/2),(-o['w']/2,o['h']/2))];m.face(e,[(0,0)]*4,'Dark')
            if (e[1]-e[0]).cross(e[2]-e[0]).dot(V((n.x,n.y,0)))<0:m.f[-1]=m.f[-1][::-1]
    return O
def window(m,c,M,w,h,dp,o,mat):
    B=lambda p,s,k='Beam',r=None,**q:m.box(c+M@V(p),s,k,M if r is None else M@r,**q)
    y=-dp+.04;q=[c+M@V((x,y,z)) for x,z in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))];nn=(q[1]-q[0]).cross(q[2]-q[0]);uv=[(0,0),(1,0),(1,1),(0,1)]
    if nn.dot(M@V((0,1,0)))<0:q=q[::-1];uv=uv[::-1]
    m.face(q,uv,'Glass')
    if HOL:m.face([p-M@V((0,.02,0)) for p in q[::-1]],uv[::-1],'Glass')
    for x in(-w/2+.035,w/2-.035):B((x,y+.04,0),(.07,.09,h),ch=.008)
    for z in(-h/2+.035,h/2-.035):B((0,y+.04,z),(w,.09,.07),ch=.008)
    k=2 if w<1.15 else 3
    for i in range(1,k):B((-w/2+w*i/k,y+.03,0),(.05,.07,h),ch=.006)
    for i in range(1,3):B((0,y+.02,-h/2+h*i/3),(w,.028,.022),ch=.004)
    stone=mat in STONE
    if stone:B((0,.015,h/2+.13),(w+.55,.10,.26),'Beam',jit=.012,ch=.025);B((0,.05,-h/2-.05),(w+.3,.26,.11),'Block',jit=.012,ch=.02)
    else:
        for x in(-w/2-.075,w/2+.075):B((x,.03,0),(.15,.11,h+.3),jit=.008)
        B((0,.035,h/2+.08),(w+.42,.13,.16),jit=.008);B((0,.07,-h/2-.06),(w+.46,.22,.11),jit=.008)
    if o.get('shut',R.random()<.6):
        for sd in(-1,1):
            a=o.get('ang',R.uniform(.03,.45) if R.random()<.8 else 1.3);hx=sd*(w/2+(.02 if stone else .15));r=Rz(-sd*a if sd>0 else a);r=Rz(sd*a);k=max(2,int(w/2/.17));p0=V((hx,.075,0))
            for i in range(k):m.box(c+M@(p0+r@V((sd*(w/2*(i+.5)/k),0,R.uniform(-.008,.008)))),(w/2/k-.008,.028,h+.06),'PlanksGrey' if o.get('grey') else 'Board',M@r,ch=.006,along=2)
            for z in(-h*.32,h*.32):m.box(c+M@(p0+r@V((sd*w/4,.026,z))),(w/2-.03,.026,.08),'Board',M@r,ch=.006,along=0);m.box(c+M@(p0+r@V((sd*w*.16,.045,z))),(w*.32,.008,.035),'Iron',M@r,ch=.002)
    if o.get('box'):
        B((0,.2,-h/2-.14),(w+.1,.24,.2),'Board',ch=.01)
        for i in range(5):m.card(c+M@V((-w/2+w*(i+.5)/5,.2,-h/2-.08)),.34,R.uniform(.22,.34),R.uniform(-.6,.6)+math.atan2(M[1][0],M[0][0]),7,tilt=.08)
def strap(m,c,M,x0,x1,z,y=.0):m.box(c+M@V(((x0+x1)/2,y,z)),(abs(x1-x0),.012,.055),'Iron',M,ch=.003)
def door(m,c,M,w,h,dp,o,mat):
    B=lambda p,s,k='Beam',**q:m.box(c+M@V(p),s,k,M,**q);y=-dp+.05;k=max(4,int(w/.2));lf=o.get('leaves',1)
    real=HOL is not None
    if real:
        for s_ in((-1,) if lf==1 else(-1,1)):p=c+M@V((s_*(w/2-.02),y-.03,-h/2));DOORS.append(dict(i=mark(m,p),j=mark(m,p+M@V((1,0,0))),w=round(w/lf-.03,2),h=round(h-.03,2),mat=o.get('mat','Door'),side=s_))
    for i in range(0 if real else k):B((-w/2+w*(i+.5)/k,y+R.uniform(-.004,.004),0),(w/k-.007,.06,h-.02),o.get('mat','Door'),ch=.008,along=2)
    for z in(() if real else(-h*.30,h*.28)):
        for s_ in ((-1,) if lf==1 else (-1,1)):strap(m,c,M,s_*w/2,s_*(w/2-w*(.8 if lf==1 else .38)),z,y+.038)
    hx=w*.36 if lf==1 else .12
    if not real:m.tube([c+M@V((hx+.055*math.sin(a),y+.05,-.02+.055*math.cos(a))) for a in [i*math.pi/6 for i in range(13)]],.009,'Iron',n=5)
    if mat in STONE:B((0,.01,h/2+.15),(w+.7,.14,.30),'Beam',jit=.012,ch=.03)
    else:
        for x in(-w/2-.09,w/2+.09):B((x,.03,0),(.18,.14,h),jit=.008)
        B((0,.04,h/2+.10),(w+.5,.17,.20),jit=.01)
    if o.get('step',1):
        B((0,.30,-h/2-.09),(w+.6,.62,.20),'Block',ch=.04,jit=.02)
        if (o.get('step',1)>1 or real and o.get('step',1)):B((0,.62,-h/2-.27),(w+1.1,1.1,.22),'Block',ch=.04,jit=.02)
def frame(m,a,b,z0,z1,ops=(),step=1.15,brace=True,mid=True,post=.2,X=False):
    """oak frame standing 3 cm proud of the plaster"""
    a,b=V(a),V(b);d=b-a;l=d.length;d/=l;n=V((d.y,-d.x));N=V((n.x,n.y,0));P=lambda s,z,o=.0:V((*(a+d*s+n*o).xy,z))
    O=[(l/2+o['s']-o['w']/2-.16,l/2+o['s']+o['w']/2+.16,z0+o['z'],z0+o['z']+o['h']) for o in ops];clr=lambda s,g=.12:all(not(o[0]-g<s<o[1]+g) for o in O)
    bm=lambda p,q,w,t=.12,**k:m.beam(p,q,w,t,'Beam',up=N,jit=.010,ch=.018,**k) if abs((q-p).normalized().z)>.3 else m.beam(p,q,t,w,'Beam',jit=.010,ch=.018,**k)
    for s in(post/2-.03,l-post/2+.03):bm(P(s,z0-.02,.0),P(s,z1,.0),post+.04,.18)
    bm(P(0,z0+.08,.0),P(l,z0+.08,.0),.18,.15);bm(P(0,z1-.21,.0),P(l,z1-.21,.0),.19,.15)
    if any(o['t']=='d' for o in ops):pass
    k=max(2,round(l/step));ss=[l*i/k for i in range(1,k)];ss=[s for s in ss if clr(s)]
    for s in ss:bm(P(s+R.uniform(-.04,.04),z0+.16,0),P(s+R.uniform(-.04,.04),z1-.18,0),R.uniform(.13,.18),.1)
    if mid:
        zz=z0+(z1-z0)*.5;e=[0]+sorted([x for o in O for x in o[:2] if o[2]-.1<zz<o[3]+.1]) +[l]
        for i in range(0,len(e)-1,2):
            if e[i+1]-e[i]>.25:bm(P(e[i],zz,0),P(e[i+1],zz,0),.14,.09)
    if brace:
        for s0,s1 in((.12,min(1.15,l*.3)),(l-.12,l-min(1.15,l*.3))):
            if clr((s0+s1)/2,.35):
                pts=[P(s0+(s1-s0)*(1-math.cos(t*1.571)),z0+.2+(z1-z0-.42)*math.sin(t*1.571),.0) for t in [i/5 for i in range(6)]]
                for p,q in zip(pts[:-1],pts[1:]):bm(p,q+(q-p)*.04,.15,.10)
    if X:
        for i in range(k):
            s0,s1=l*i/k+.1,l*(i+1)/k-.1
            if clr((s0+s1)/2,.3):bm(P(s0,z0+.18),P(s1,z0+(z1-z0)*.48),.12,.08);bm(P(s1,z0+.18),P(s0,z0+(z1-z0)*.48),.12,.07)
def sides(W,D):return dict(f=((-W/2,-D/2),(W/2,-D/2)),r=((W/2,-D/2),(W/2,D/2)),b=((W/2,D/2),(-W/2,D/2)),l=((-W/2,D/2),(-W/2,-D/2)))
def block(m,W,D,z0,H,mat,wins={},frm=True,below=0,skip='',**k):
    ou=R.random()*9
    for s,(a,b) in sides(W,D).items():
        L=(V(b)-V(a)).length
        if s not in skip:
            wall(m,a,b,z0,z0+H,mat,wins.get(s,()),ou=ou,below=below)
            if frm and mat not in STONE:frame(m,a,b,z0,z0+H,wins.get(s,()),**k)
        ou+=L
def foot(m,W,D,h,mat='StoneB'):
    ou=R.random()*5
    for s,(a,b) in sides(W+.16,D+.16).items():wall(m,a,b,-.7,h,mat,ou=ou);ou+=(V(b)-V(a)).length
    x,y=W/2+.08,D/2+.08;m.face([(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)],[(-x/2,-y/2),(x/2,-y/2),(x/2,y/2),(-x/2,y/2)],mat)
def roof(m,W,D,z,rise,mat,oh=.5,og=.4,hip=0.,sag=.10,seed=None,gab='Plaster',gfrm=True,gwin=(),bare=False,ridge=True):
    """ridge runs along X. hip: 0 = straight gable, .45 = half hip (reed only looks right)"""
    reed=mat=='Reed';tile=mat in('Tile','TileOld');th=.36 if reed else .09;seed=R.random()*99 if seed is None else seed;hd=D/2+oh;hw=W/2+og;ex=rise*oh/(D/2);sl=math.hypot(hd,rise+ex);top=z+rise;ez=z-ex
    nu=max(6,int(2*hw/.34));nv=max(6,int(sl/.34));hl=hip*rise*.85;hk=(hip*rise/hl) if hip else 0
    TH=tile and hip>0;vh=hip*.95;hl_=vh*hw*.62 if TH else 0;xe=lambda v:hw-max(0,1-v/vh)*hl_ if TH else hw
    if TH:hl,hk=hl_,vh*(top-ez)/hl_
    def H(x):
        if TH:return top-max(0,abs(x)-(hw-hl_))*hk
        return top-max(0,abs(x)-(W/2+og*.3-hl))*hk*1.0 if hip else 1e9
    us=[i/nu for i in range(nu+1)];vs=[j/nv for j in range(nv+1)];su,sv=SC[mat];off=R.random()
    nrm={s:V((0,s*(rise+ex),hd)).normalized() for s in(-1,1)}
    def P(sd,u,v,lift,k=1):
        x=(-1+2*u)*xe(v);y=sd*hd*v;zz=top+(ez-top)*v;zz=zz if TH else min(zz,H(x));zz-=sag*math.sin(math.pi*u)*(1-.6*v)
        if reed:
            zz+=.09*math.sin(v*math.pi);b=noise.noise(V((x*.55+seed,y*.7+sd*3,1.5)))*.10+noise.noise(V((x*1.9+seed,y*1.7,4.)))*.035;r=-.16*max(0,(v-.90)/.10)**2-.10*max(0,(abs(u-.5)*2-.95)/.05)
        else:b=noise.noise(V((x*.5+seed,y*.6+sd*3,1.5)))*.035+noise.noise(V((x*1.7+seed,y*1.5,4.)))*.014;r=0
        pl=top+(ez-top)*v;c=max(0,min(1,(pl-H(x))/.45)) if hip and not TH else 0;t=max(0,1-v/.07);N=nrm[sd].lerp(V((0,0,1)),t)
        if c>0:N=N.lerp(V((math.copysign(hk,x),0,1)).normalized(),c*c*(3-2*c))
        return V((x,y,zz))+N.normalized()*(lift+(b+r)*k*(lift>0))
    uvf=(lambda u,v:(off+(u-.5)*2*xe(v)/su,-v*sl/sv+off)) if tile else (lambda u,v:((off+u*2*hw/sl),.985-.95*v)) if reed or mat=='Slate' else (lambda u,v:(off+u*2*hw/su,-v*sl/sv+off))
    for sd in(-1,1):
        m.grid([[P(sd,u,v,th) for v in vs] for u in us],[[uvf(u,v) for v in vs] for u in us],mat,True,out=lambda c,i:(0,0,1))
        m.grid([[P(sd,u,v,0,0) for v in(0,.5,1)] for u in us],[[(v*sl/2,u*2*hw/2) for v in(0,.5,1)] for u in us],'Planks',False,out=lambda c,i:(0,0,-1))
        em='ReedCut' if reed else 'Board'
        m.grid([[P(sd,u,1,l) for l in(0,th)] for u in us],[[(u*2*hw/1.1,l*.5) for l in(0,1)] for u in us],em,False,out=lambda c,i,sd=sd:(0,sd,-.3))
        for e in(0,1):m.grid([[P(sd,e,v,l) for l in(0,th)] for v in vs if not TH or v>=vh-.001],[[(v*sl/1.1,l*.5) for l in(0,1)] for v in vs if not TH or v>=vh-.001],em,False,out=lambda c,i,e=e:(1 if e else -1,0,0))
        for i in range(int(W/.75)+1): # rafter feet
            x=-W/2+.06+(W-.12)*i/int(W/.75);u=(x+hw)/(2*hw)
            if H(x)<top-(top-ez)*.55:continue
            p,q=P(sd,u,1,-.07,0),P(sd,u,1-min(.5,(oh+.25)/hd),-.07,0);m.beam(p+(p-q)*.02-V((0,sd*.05,0)),q,.09,.12,'Beam')
        if not reed:
            k=int(2*hw/.21)
            for i in range(k):
                u=(i+.5)/k;p,q=P(sd,u,1,th+.005),P(sd,u,.9,th+.005);dd=(p-q).normalized();m.beam(p-dd*.28,p+dd*R.uniform(.02,.07),.19,.024,mat,up=nrm[sd],ch=.004,jit=.004)
            for e in(-1,1):
                for f in((0,.34),(.33,.67),(.66,1.015)) if not TH else ((vh,(1+vh)/2+.01),((1+vh)/2,1.015)):
                    p,q=P(sd,(e+1)/2,f[0],-.02),P(sd,(e+1)/2,min(1,f[1]),-.02);m.beam(p+V((e*.02,0,0)),q+V((e*.02,0,0)),.05,.24,'Beam',up=nrm[sd])
    if TH:
        for e in(-1,1):
            n_=6;A=[[P(-1,(e+1)/2,vh*t/n_,th).lerp(P(1,(e+1)/2,vh*t/n_,th),k/6) for k in range(7)] for t in range(n_+1)];sl2=math.hypot(hl_,vh*(top-ez))
            m.grid(A,[[((k/6-.5)*2*hd*vh*t/n_/su,-t/n_*sl2/sv) for k in range(7)] for t in range(n_+1)],mat,True,out=lambda c,i,e=e:(e,0,1));m.grid([[q-V((0,0,th*1.6)) for q in r_] for r_ in A],[[(q.y/2,q.z/2) for q in r_] for r_ in A],'Planks',False,out=lambda c,i,e=e:(-e,0,-1))
            lo=A[-1];m.grid([[q-V((0,0,th*1.6)),q] for q in lo],[[(q.y,0),(q.y,.1)] for q in lo],'Board',False,out=lambda c,i,e=e:(e,0,-.3))
            for k in range(int(2*hd*vh/.21)):
                t=(k+.5)/int(2*hd*vh/.21);p=lo[0].lerp(lo[-1],t);q=A[-2][0].lerp(A[-2][-1],t);dd=(lo[3]-A[-2][3]).normalized();m.beam(p-dd*.28,p+dd*R.uniform(.02,.06),.19,.024,mat,up=V((e,0,.8)).normalized(),ch=.004,jit=.004)
            for sd in(-1,1):capline(m,P(sd,(e+1)/2,0,th,0),P(sd,(e+1)/2,vh,th,0)+V((e*.05,sd*.05,-.02)),mat)
    if ridge and tile:
        E=(hw-hl_)/hw if TH else 1;N_=10;Q_=[(P(-1,i/N_,0,th,0)+P(1,i/N_,0,th,0))/2 for i in range(N_+1)]
        for p,q in zip(Q_[:-1],Q_[1:]):capline(m,p,q,mat)
    elif ridge and reed:
        for sd in(-1,1):
            vv=lambda u,t:(.0+t*(.62+.10*math.cos(u*2*hw*2*math.pi/1.1)))/sl;uu=[i/(nu*2) for i in range(nu*2+1)]
            m.grid([[P(sd,u,vv(u,t),th+.075) for t in(0,.35,.7,1)] for u in uu],[[(u*2*hw/1.1,-t*.6) for t in(0,.35,.7,1)] for u in uu],'ReedCut',True,out=lambda c,i:(0,0,1))
            m.grid([[P(sd,u,vv(u,1),l) for l in(th-.05,th+.075)] for u in uu],[[(u*2*hw/1.1,l) for l in(0,.15)] for u in uu],'ReedCut',False,out=lambda c,i,sd=sd:(0,sd,-.2))
            for t in(.25,.72):m.tube([P(sd,u,vv(0,t)*.95,th+.10) for u in us[::2]+([1] if nu%2 else [])],.016,'Board',n=5)
            for i in range(int(2*hw/.5)):
                u=(i+.1)/int(2*hw/.5);w=.4/(2*hw);m.tube([P(sd,u,vv(0,.25)*.95,th+.11),P(sd,min(1,u+w),vv(0,.72)*.95,th+.11)],.013,'Board',n=4)
    elif ridge:
        k=max(1,int(2*hw/1.6))
        for i in range(k):
            p,q=(P(-1,i/k,0,th,0)+P(1,i/k,0,th,0))/2,(P(-1,(i+1)/k,0,th,0)+P(1,(i+1)/k,0,th,0))/2
            for sd in(-1,1):m.beam(p+nrm[sd]*.02+V((0,sd*.09,-.06)),q+nrm[sd]*.02+V((0,sd*.09,-.06)),.03,.24,'Beam' if mat=='Shingle' else 'StoneB',up=V((0,-sd*nrm[sd].z,abs(nrm[sd].y)))) if 0 else m.beam(p+V((0,sd*.085,-.035)),q+V((0,sd*.085,-.035)),.035,.23,'Beam',up=V((0,sd*hd,-(rise+ex))).normalized().cross(V((1,0,0))) )
    if not bare:
        for e in(-1,1):
            x=e*W/2;tp=lambda s:max(z+.01,min(z+rise*(1-abs(s-D/2)/(D/2)),H(x)-.02));a,b=((x,-D/2),(x,D/2)) if e>0 else ((x,D/2),(x,-D/2));wall(m,a,b,z,0,gab,top=tp)
            if gab not in STONE and gfrm:
                N=V((e,0,0));zt=min(z+rise,H(x)-.02);yy=lambda zz:D/2*(1-(zz-z)/rise)
                for s in(-1,1):dn=V((0,0,-.115*math.hypot(1,rise/(D/2))));m.beam(V((x,s*D/2,z))+dn,V((x,s*yy(zt),zt))+dn,.18,.14,'Beam',up=N)
                m.beam(V((x,0,z)),V((x,0,zt)),.17,.12,'Beam',up=N);zz=z+(zt-z)*.48;m.beam(V((x,-yy(zz),zz)),V((x,yy(zz),zz)),.11,.15,'Beam')
                for s in(-1,1):m.beam(V((x,s*D*.24,z)),V((x,s*D*.24,min(zz,z+rise*.5))),.14,.1,'Beam',up=N)
            for g in gwin:
                if g.get('e',e)==e:
                    M=Matrix((V((0,e,0)),V((e,0,0)),V((0,0,1)))).transposed();c=V((x+e*.10,g['s'],z+g['z']+g['h']/2));(window if g['t']=='w' else door)(m,c,M,g['w'],g['h'],.06,dict(g,step=0),gab if gab not in STONE else 'Plaster')
    return top+th
def capline(m,a,b,mat):
    a,b=V(a),V(b);L=(b-a).length
    if L<.05:return
    d=(b-a)/L;k=max(1,round(L/.42));s=d.cross(V((0,0,1))).normalized();u=s.cross(d)
    for i in range(k):
        p=a+d*(L*i/k);q=a+d*(L*(i+1)/k+.05);w0,w1=.135,.155;j=R.uniform(-.008,.008);A=[[c+s*w*math.cos(t)+u*(w*.75*math.sin(t)-.02+j) for t in [-.25+3.64*k_/8 for k_ in range(9)]] for c,w in((p,w0),(q,w1))];o=R.random()
        m.grid(A,[[(o+k_*.018,o+y_*.09) for k_ in range(9)] for y_ in(0,1)],mat,True,out=lambda c,i_,p=p,u=u:c-(p-u*.05));m.face([A[1][k_] for k_ in range(9)][::-1],[(o,o)]*9,mat)
def mono(m,W,D,z,zl,mat='Shingle',oh=.35,og=.25):
    """lean-to roof: high edge at y=+D/2 (the house), low edge at y=-D/2. reed allowed"""
    hw=W/2+og;th=.22 if mat=='Reed' else .07;y0,y1=D/2,-D/2-oh;zb=zl-(z-zl)/D*oh;sl=math.hypot(y0-y1,z-zb);nu=max(3,int(2*hw/.4));nv=max(3,int(sl/.4));n=V((0,-(z-zb),y0-y1)).normalized();n=V((0,-(z-zb),(y0-y1))).normalized();sd=R.random()*50;su,sv=SC[mat]
    P=lambda i,j,l:V((-hw+2*hw*i/nu,y0+(y1-y0)*j/nv,z+(zb-z)*j/nv))+n*(l+(noise.noise(V((i*.3+sd,j*.3,0)))*.03 if l else 0))
    m.grid([[P(i,j,th) for j in range(nv+1)] for i in range(nu+1)],[[(i/nu*2*hw/su,(-j/nv*sl/sv) if mat!='Reed' else .85-.8*j/nv) for j in range(nv+1)] for i in range(nu+1)],mat,True,out=lambda c,i:(0,0,1));m.grid([[P(i,j,0) for j in(0,nv)] for i in range(nu+1)],[[(j*sl/2,i/nu*hw) for j in(0,1)] for i in range(nu+1)],'Planks',False,out=lambda c,i:(0,0,-1))
    em='ReedCut' if mat=='Reed' else 'Board';m.grid([[P(i,nv,l) for l in(0,th)] for i in range(nu+1)],[[(i*.3,l) for l in(0,.2)] for i in range(nu+1)],em,False,out=lambda c,i:(0,-1,0))
    for e in(0,nu):m.grid([[P(e,j,l) for l in(0,th)] for j in range(nv+1)],[[(j*.3,l) for l in(0,.2)] for j in range(nv+1)],em,False,out=lambda c,i,e=e:(1 if e else -1,0,0))
    for i in range(int(W/.7)+1):x=-W/2+W*i/int(W/.7);m.beam(V((x,y0,z-.07)),V((x,y1+.05,zb-.07)),.08,.11,'Beam')
def chimney(m,x,y,z1,w=.85,d=.8,mat='StoneB',z0=-.5,base=1.5,zb=2.2,pots=2):
    if base>1:m.box((x,y,(z0+zb)/2),(w*1.12,d*base,zb-z0),mat,ch=.05,jit=.03,along=2);m.box((x,y,zb+.12),(w*1.06,d*(base+1)/2,.34),mat,ch=.14,along=0)
    m.box((x,y,(zb+z1)/2),(w,d,z1-zb),mat,ch=.04,jit=.025,along=2);m.box((x,y,z1-.22),(w+.16,d+.16,.14),'Block',ch=.03,along=0);m.box((x,y,z1+.02),(w+.08,d+.08,.12),'Block',ch=.03,along=0)
    for i in range(pots):yy=y+(i-(pots-1)/2)*.34;m.tube([(x,yy,z1+.05),(x,yy,z1+.38),(x,yy,z1+.46)],[.13,.105,.13],'Sackcloth' if 0 else 'StoneOld',n=10,vs=(1.5,1.5));m.face([(x+.09*math.cos(a),yy+.09*math.sin(a),z1+.44) for a in [k/10*6.283 for k in range(10)]],[(0,0)]*10,'Dark')
def dormer(m,*a,**k):
    global HOL
    s_=HOL;HOL=None;dormer_(m,*a,**k);HOL=s_
def floor(m,W,D,z,mat='Planks',hole=None,ceil=True,th=.06):
    X=cuts(-W/2,W/2,hole[:2] if hole else [],1.);Y=cuts(-D/2,D/2,hole[2:] if hole else [],1.);su,sv=SC[mat]
    inh=lambda i,j:hole and hole[0]-.01<(X[j]+X[j+1])/2<hole[1]+.01 and hole[2]-.01<(Y[i]+Y[i+1])/2<hole[3]+.01
    sharedgrid(m,[[V((x,y,z)) for x in X] for y in Y],[[(x/su,y/sv) for x in X] for y in Y],lambda i,j:not inh(i,j),mat,False,V((0,0,1)))
    if ceil:sharedgrid(m,[[V((x,y,z-th)) for x in X] for y in Y],[[(y/2,x/2) for x in X] for y in Y],lambda i,j:not inh(i,j),'Planks',False,V((0,0,-1)))
    if hole:
        a,b,c,d=hole
        for p,q in(((a,c),(b,c)),((a,d),(b,d)),((a,c),(a,d)),((b,c),(b,d))):m.beam((*p,z-th*.8),(*q,z-th*.8),.12,.16,'Beam')
def ties(m,W,D,z,step=2.,w=.2):
    k=max(1,int(W/step))
    for i in range(1,k):x=-W/2+W*i/k;m.beam((x,-D/2,z),(x,D/2,z),w,w*1.1,'Beam');m.beam((x,0,z),(x,0,z+.9),.13,.13,'Beam')
def hearth(m,x,y,z,rot=0,w=1.7,h=1.35,mat='StoneB',up=2.2):
    with at(m,x,y,rot,z):      # opening looks to -y, back on y=0
        for s in(-1,1):m.box((s*(w/2-.18),-.28,h/2),(.36,.56,h),mat,ch=.03,jit=.012,along=2)
        m.beam((-w/2-.12,-.36,h+.10),(w/2+.12,-.36,h+.10),.30,.24,'Beam',ch=.03);m.box((0,-.22,h+.2+(up-h)/2),(w*.86,.44,up-h),mat,ch=.05,along=2);m.box((0,-.04,h/2),(w-.6,.06,h),'Dark');m.box((0,-.42,.05),(w+.3,1.0,.10),'Block',ch=.02,jit=.008,along=0)
        for i in range(5):a=i*1.25;m.tube([(.26*math.cos(a),-.27+.14*math.sin(a),.13),(-.05*math.cos(a),-.25,.30)],.045,'Bark',n=7,vs=(1.2,1.2))
        m.box((0,-.26,.115),(.5,.3,.03),'Glow',ch=.004)
def prop(m,n,x,y,z,rot=0):PROPS.append(dict(n=n,i=mark(m,(x,y,z)),rot=rot))
def rail(m,a,b,z,h=.9):
    a,b=V((*a,z)),V((*b,z));L=(b-a).length;k=max(1,int(L/.45));up=V((0,0,h))
    m.beam(a+up,b+up,.07,.08,'Beam')
    for i in range(k+1):p=a.lerp(b,i/k);m.beam(p,p+up,.05,.05,'Beam')
def done(m,name=None):
    """hand the marked places over, after the house has been bent by age()"""
    g=lambda i:[round(c,3) for c in m.v[i]]
    o=dict(doors=[dict(p=g(d['i']),a=round(math.degrees(math.atan2(m.v[d['j']][1]-m.v[d['i']][1],m.v[d['j']][0]-m.v[d['i']][0])),1),w=d['w'],h=d['h'],mat=d['mat'],side=d['side']) for d in DOORS],props=[dict(n=q['n'],p=g(q['i']),rot=q['rot']) for q in PROPS])
    DOORS.clear();PROPS.clear();INSIDE[name or m.n]=o;return m.build()
INSIDE={}
def leaf(w,h,mat):
    n='Door_%d_%d_%s'%(round(w*100),round(h*100),mat)
    if bpy.data.objects.get(n):return n
    R.seed(int(w*100+h*10));m=Mesh(n);k=max(3,int(w/.2))
    for i in range(k):m.box((w*(i+.5)/k,0,h/2+.01),(w/k-.006,.055,h),mat,ch=.008,along=2)
    for z in(h*.2,h*.78):
        m.box((w/2,.045,z),(w*.9,.035,.14),'Board',ch=.008,along=0);m.box((w*.42,-.034,z),(w*.8,.012,.055),'Iron',ch=.003)
    for y in(-.04,.07):m.tube([(w-.12+.055*math.sin(a),y,h*.48+.055*math.cos(a)) for a in [i*math.pi/6 for i in range(13)]],.009,'Iron',n=5)
    m.build();return n
def dormer_(m,x,y,z,w=1.3,h=1.15,dp=2.2,rise=.75,mat='Shingle',wm='Plaster',rot=0):
    """front of the dormer at local -y"""
    with at(m,x,y,rot,0):
        for a,b in(((-w/2,0),(w/2,0)),((w/2,0),(w/2,dp)),((-w/2,dp),(-w/2,0))):
            op=[W_(0,.18,w*.62,h*.68,shut=False)] if a[1]==b[1] else [];wall(m,a,b,z,z+h,wm,op,dp=.1);frame(m,a,b,z,z+h,op,brace=False,mid=False,post=.13,step=9)
        with at(m,0,dp/2,90):roof(m,dp,w,z+h-.02,rise,mat,oh=.22,og=.22,sag=.02,gab=wm,gfrm=False)
def jetty(m,W,D,z,o,hole=None):
    for i in range(int(W/.6)+1):
        x=-W/2+.08+(W-.16)*i/int(W/.6)
        if hole and hole[0]-.10<x<hole[1]+.10: # the beam stops at the stairs, so nobody hits his head
            m.beam((x,-D/2-o-.10,z-.10),(x,hole[2]-.02,z-.10),.15,.2,'Beam')
            if hole[3]<D/2-.2:m.beam((x,hole[3]+.02,z-.10),(x,D/2+o+.10 if o else D/2,z-.10),.15,.2,'Beam')
            continue
        m.beam((x,-D/2-o-.10,z-.10),(x,D/2+o+.10 if o else D/2,z-.10),.15,.2,'Beam')
    for s in(-1,1):m.beam((-W/2-.02,s*(D/2-.02),z-.09),(W/2+.02,s*(D/2-.02),z-.09),.30,.26,'Beam');m.beam((s*(W/2-.05),-D/2,z-.09),(s*(W/2-.05),D/2,z-.09),.26,.26,'Beam')
def bracket(m,x,y,z,o,s=-1):
    pts=[V((x,y+s*(o+.02)*(math.sin(t*1.571)),z-.75+.65*(1-math.cos(t*1.571)))) for t in [i/4 for i in range(5)]]
    for p,q in zip(pts[:-1],pts[1:]):m.beam(p,q+(q-p)*.06,.13,.14,'Beam')
def stairs(m,x,y,w,n,rise,run,dr,mat='StoneB',solid=True,rail=True):
    """climbs towards dr=(dx,dy) starting at x,y"""
    d=V((dr[0],dr[1],0));s=V((-d.y,d.x,0))
    for i in range(n):
        h=(i+1)*rise;c=V((x,y,0))+d*(i+.5)*run
        if solid:M=Matrix((d,s,V((0,0,1)))).transposed();m.box((c.x,c.y,h/2-.2),(run+.02,w,h+.4),mat,M,ch=.02,jit=.012,along=1)
        else:M=Matrix((d,s,V((0,0,1)))).transposed();m.box((c.x,c.y,h-.03),(run+.03,w,.05),'Board',M,ch=.01,along=1)
    if not solid:
        for e in(-1,1):p=V((x,y,0))+s*e*(w/2-.03);m.beam(p+V((0,0,-.1)),p+d*n*run+V((0,0,n*rise-.1)),.06,.24,'Beam')
    if rail:
        e=1 if rail==1 else -1;o=s*e*(w/2-.05);P=lambda i,h:V((x,y,0))+d*(i+.5)*run+o+V((0,0,(i+1)*rise+h))
        for i in range(0,n,3):m.beam(P(i,-.1),P(i,.95),.08,.08,'Beam')
        m.beam(P(0,.95),P(n-1,.95),.08,.07,'Beam')
def sign(m,x,y,z,what=None):
    m.beam((x,y,z),(x,y-1.2,z),.09,.1,'Beam');m.beam((x,y,z-.55),(x,y-.65,z-.04),.07,.07,'Beam');m.box((x,y-.75,z-.52),(.05,.8,.62),'Planks',along=2)
    for yy in(-.45,-1.05):m.tube([(x,y+yy,z-.02),(x,y+yy,z-.23)],.010,'Iron',n=5)
def ivy(m,a,b,h,n,seed,dens=8,z0=0):kit.ivy(m,a,b,z0,h,n,seed,dens)
def age(m,amt=.05,lean=(0,0),s=.22):
    k=R.random()*99
    for i,p in enumerate(m.v):
        q=V((p[0]*s+k,p[1]*s,p[2]*s*.6));g=max(0,min(1,p[2]/3));f=V((noise.noise(q),noise.noise(q+V((31,0,0))),noise.noise(q+V((0,57,0)))*.8))*amt*2*g;m.v[i]=(p[0]+f.x+lean[0]*max(0,p[2])*.01,p[1]+f.y+lean[1]*max(0,p[2])*.01,p[2]+f.z)
def new(name,seed):R.seed(seed);return Mesh(name)
