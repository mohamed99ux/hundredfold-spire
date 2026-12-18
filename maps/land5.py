"""picture maps drawn from the real game data: the land (2 x 2 km) and the village inside its wall"""
import json,math,random,re,sys,numpy as np,cv2,cairocffi as C
B='/home/claude/big/';W_=json.load(open(B+'out4/world.json'));FP=json.load(open(B+'fp.json'));Z=np.load(B+'out4/world.npz');h=Z['h'];LAB=Z['crop'];PL=np.load(B+'out4/plants.npz');T=W_['things'];NB=W_['buildings']
src=open(B+'world4.py').read();i=src.index('def catmull');ns=dict(np=np);exec(src[i:src.index('px=lambda',i)],ns);cat=ns['catmull'];i=src.index('RD=[');exec(src[i:src.index('lines=[',i)],ns);RD=ns['RD'];exec(re.search(r'^river=.*$',src,re.M).group(0),ns);exec(re.search(r'^stream=.*$',src,re.M).group(0),ns)
INK=(.20,.13,.08);RED=(.45,.10,.07)
# what grows in each field
kinds={'Crop_Wheat':'wheat','Crop_Barley':'barley','Crop_Oats':'oats','Crop_Turnip':'turnip','Crop_Hay':'hay'};nl=LAB.max()+1;cnt={k:np.zeros(nl,int) for k in kinds.values()};cnt['orchard']=np.zeros(nl,int)
for n,k in list(kinds.items())+[('Tree_Marsh','orchard')]:
    a=PL[n];l=LAB[np.clip(a[:,2]+1024,0,2048).round().astype(int),np.clip(a[:,0]+1024,0,2048).round().astype(int)];np.add.at(cnt[k],l[l>=0],1)
size=np.bincount(LAB[LAB>=0],minlength=nl);gb=cv2.imread(B+'out4/Ground_B.png',-1);G_=gb
soilness=np.zeros(nl);sg=gb[::-1,:,1].astype('f4')/255
if sg.shape!=LAB.shape:sg=cv2.resize(sg,(LAB.shape[1],LAB.shape[0]))
np.add.at(soilness,LAB[LAB>=0],sg[LAB>=0]);soilness/=np.maximum(size,1)
kind=[]
for q in range(nl):
    k,v=max(((k,cnt[k][q]*(60 if k=='orchard' else 8.4)) for k in cnt),key=lambda a:a[1]);kind.append(k if size[q] and v>size[q]*.35 else 'soil' if soilness[q]>.45 else 'pasture')
import collections;print(collections.Counter(kind))
COL=dict(wheat=(219,170,74),barley=(204,178,104),oats=(186,178,100),turnip=(126,150,72),hay=(160,178,88),orchard=(140,162,84),soil=(142,102,68),pasture=(158,182,104))
def fb(lo,seed,H,W):
    r=np.random.default_rng(seed);o=np.zeros((H//4,W//4),'f4')
    for k in range(5):n=lo*2**k;o+=cv2.resize(r.standard_normal((int(n*H/W)+2,n+2)).astype('f4'),(W//4,H//4),interpolation=cv2.INTER_CUBIC)/1.7**k
    return cv2.resize((o-o.mean())/o.std(),(W,H),interpolation=cv2.INTER_CUBIC)
def sheet(out,title,cx,cz,half,village):
    W,H=4400,3900;MP=3500;OX,OY=110,230;K=MP/(2*half);R=random.Random(4);X=lambda x:OX+(x-cx+half)*K;Y=lambda z:OY+(half-(z-cz))*K;inb=lambda x,z,m=0:abs(x-cx)<half-m and abs(z-cz)<half-m
    g=(np.arange(MP)+.5)/K-half;mx=np.tile((g+cx+1024).astype('f4'),(MP,1));mz=np.tile((-g+cz+1024).astype('f4')[:,None],(1,MP));S=lambda a:cv2.remap(a.astype('f4'),mx,mz,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    pap=fb(5,1,H,W);fine=fb(90,2,H,W);sub=lambda a:a[OY:OY+MP,OX:OX+MP]
    img=np.zeros((H,W,3),'f4')+np.array((163,199,222),'f4');hh=S(cv2.GaussianBlur(h,(0,0),1.2));water=hh<-.6;base=np.zeros((MP,MP,3),'f4')+np.array((128,186,184),'f4')
    moor=np.clip((-520-(mx-1024))/300,0,1)[...,None];base=base*(1-moor*.6)+np.array((126,164,178),'f4')*moor*.6
    marsh=np.clip((mx-1024-430)/160,0,1)[...,None]*np.clip((450-np.abs(mz-1024-60))/120,0,1)[...,None];base=base*(1-marsh*.5)+np.array((128,158,136),'f4')*marsh*.5
    lab=cv2.remap(LAB.astype('f4'),mx,mz,cv2.INTER_NEAREST).astype(int);lut=np.array([COL[k][::-1] for k in kind]+[(0,0,0)],'f4')*.96;rg=np.random.default_rng(2);lut*=rg.uniform(.94,1.05,(len(lut),1));f=lab>=0;m=cv2.GaussianBlur(f.astype('f4'),(0,0),1.2)[...,None];c_=lut[np.where(f,lab,-1)];base=np.where(f[...,None],c_*.82+base*.18,base)
    chalk=S(cv2.resize(cv2.imread(B+'out4/Ground_B.png',-1)[...,0].astype('f4')/255,(2049,2049)))  # white stone
    q=np.hypot(mx-1024+775,mz-1024-800);chalk=np.clip((170-q)/40,0,1)*(hh<60);base=base*(1-chalk[...,None]*.75)+np.array((222,232,236),'f4')*chalk[...,None]*.75
    hs=cv2.GaussianBlur(hh,(0,0),max(2,K*3));gy,gx=np.gradient(hs);sh=np.clip(1+(gx*1.0+gy*1.0)*K*-1.1,.62,1.22);base*=sh[...,None]
    d=cv2.distanceTransform(water.astype('u1'),cv2.DIST_L2,5);w=cv2.GaussianBlur(water.astype('f4'),(0,0),1.)[...,None];dp=np.clip(d/(K*9),0,1)[...,None];base=base*(1-w)+(np.array((178,170,122),'f4')*(1-dp)+np.array((150,128,80),'f4')*dp)*w
    for k,a in((K*1.4+4,.45),(K*3+9,.25)):l=np.exp(-((d-k)/1.7)**2)*a*water;base=base*(1-l[...,None])+np.array((236,242,234),'f4')*l[...,None]
    img[OY:OY+MP,OX:OX+MP]=base;img*=(1+.035*pap+.025*fine)[...,None];yy,xx=np.mgrid[0:H,0:W];v=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));img*=(1-.42*np.exp(-v/90.))[...,None]
    buf=bytearray(np.dstack([np.clip(img,0,255).astype('u1'),np.full((H,W),255,'u1')]).tobytes());sf=C.ImageSurface.create_for_data(buf,C.FORMAT_ARGB32,W,H,W*4);c=C.Context(sf);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_cap(C.LINE_CAP_ROUND)
    import ctypes
    def col(k,a=1):c.set_source_rgba(*k,a)
    def path(P,cl=False):
        c.new_path();[c.line_to(*p) for p in P]
        if cl:c.close_path()
    def stroke(w,k=INK,a=1):c.set_line_width(w);col(k,a);c.stroke()
    def fill(k,a=1,keep=False):col(k,a);(c.fill_preserve if keep else c.fill)()
    c.save();c.rectangle(OX,OY,MP,MP);c.clip()
    cn,_=cv2.findContours(water.astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for q in cn:
        if cv2.contourArea(q)<60:continue
        path([(a+OX,b+OY) for a,b in q[:,0][::3]],True);stroke(2.6)
    # rows in the fields
    for q in range(nl):
        if not size[q] or kind[q] in('pasture','orchard'):continue
        jb,ib=np.nonzero(LAB==q);mxx,mzz=ib.mean()-1024,jb.mean()-1024
        if not inb(mxx,mzz,-90):continue
        pts=np.c_[ib-mxx-1024,jb-mzz-1024].astype('f4');e,vv=np.linalg.eigh(pts.T@pts);t=vv[:,1];n=vv[:,0];st=5.5 if not village else 2.6
        for o in np.arange(-90,90,st):
            run=None
            for s in np.arange(-130,130,2.):
                x,z=mxx+n[0]*o+t[0]*s,mzz+n[1]*o+t[1]*s;i,j=int(round(x+1024)),int(round(z+1024));on=0<=i<2049 and 0<=j<2049 and LAB[j,i]==q
                if on and run is None:run=(x,z)
                if run is not None and not on:
                    if math.hypot(x-run[0],z-run[1])>5:path([(X(run[0]),Y(run[1])),(X(x),Y(z))]);stroke(1.1 if not village else 2.,(.30,.20,.08),.30)
                    run=None
    for k,w,P in RD:
        q=[(X(a),Y(b)) for a,b in cat(P)];ww=max(w*2*K*(1.15 if not village else .95),{'cobble':11,'lane':8,'foot':4}[k])
        if k=='foot':c.set_dash([ww*1.6,ww*1.6]);path(q);stroke(max(3,ww*.6),(.42,.30,.16),.8);c.set_dash([]);continue
        path(q);stroke(ww+5,INK,.75)
    for k,w,P in RD:
        if k=='foot':continue
        q=[(X(a),Y(b)) for a,b in cat(P)];ww=max(w*2*K*(1.15 if not village else .95),{'cobble':11,'lane':8}[k]);path(q);stroke(ww,(.84,.80,.72) if k=='cobble' else (.83,.70,.48))
    # hedges, fences, field walls
    for n in('Hedge_A','Hedge_C'):
        for x,_,z,_,_ in PL[n]:
            if inb(x,z,-5):c.arc(X(x),Y(z),1.05*K if village else 2.6,0,6.3);col((.23,.34,.15),.9);c.fill()
    for p in T:
        if p['n'] in('Fence','Field_Wall') and inb(p['x'],p['z'],-5):
            a=math.radians(p['yaw']);e=1.5*p['s'];q=[(X(p['x']+s*e*math.cos(a)),Y(p['z']-s*e*math.sin(a))) for s in(-1,1)];path(q);stroke((2.6 if not village else 6) if p['n']=='Field_Wall' else (1.6 if not village else 3.5),(.50,.48,.44) if p['n']=='Field_Wall' else (.35,.22,.10));
    def tree(x,y,s,k=(.40,.50,.24),d_=(.22,.31,.13)):c.arc(x+s*.18,y+s*.22,s,0,6.3);col((.1,.08,.04),.28);c.fill();c.arc(x,y,s,0,6.3);col(k);c.fill_preserve();stroke(max(1.2,s*.10));c.arc(x+s*.22,y+s*.22,s*.62,0,6.3);col(d_,.40);c.fill()
    for n,r_,kk in(('Oak',4.2,(.36,.47,.22)),('Birch',2.6,(.56,.62,.32)),('Pine_Tall',3.4,(.25,.37,.27)),('Tree_Marsh',3.4,(.42,.53,.26))):
        for x,_,z,_,s in PL[n]:
            if inb(x,z,-3) and (village or R.random()<.75):tree(X(x),Y(z),max(5.5,r_*s*K*.9),kk)
    def quad(p,g=0):
        x0,x1,y0,y1=FP[p['n']][:4];a=math.radians(p['yaw']);C_,S_=math.cos(a),math.sin(a);sx=p.get('sx',1);return [(X(p['x']-bx*C_-by*S_),Y(p['z']+bx*S_-by*C_)) for bx,by in((x0*sx-g,y0-g),(x1*sx+g,y0-g),(x1*sx+g,y1+g),(x0*sx-g,y1+g))]
    big=1. if village else 1.45
    def house(p,k=(.70,.27,.17),grow=0.):
        q=quad(p,grow);m=np.mean(q,0);s_=.9*K if village else 3;path([(a+s_,b+s_) for a,b in q],True);fill((.12,.08,.05),.35)
        A,B_,C_,D=[np.array(v) for v in q]
        if np.linalg.norm(B_-A)<np.linalg.norm(C_-B_):A,B_,C_,D=B_,C_,D,A
        e=(A+D)/2,(B_+C_)/2;path([A,B_,e[1],e[0]],True);fill(k);path([e[0],e[1],C_,D],True);fill(tuple(v*.74 for v in k))
        if village:
            for u in np.linspace(.12,.88,7):path([A+(B_-A)*u,D+(C_-D)*u]);stroke(1.1,INK,.28)
        path([A,B_,C_,D],True);stroke(3.4 if village else 2.);path(e);stroke(2.6 if village else 1.5)
    for p in T[:NB]:
        n=p['n']
        if n.startswith('Village') or not inb(p['x'],p['z'],-12):continue
        if n=='Pale_Choir':
            x,y=X(p['x']),Y(p['z']);s=75 if not village else 0;continue
        if 'Ruin' in n or 'Statue' in n:
            q=quad(p) if n in FP else None
            if q:path(q,True);fill((.62,.60,.55),.8,True);c.set_dash([6,5]);stroke(2.6);c.set_dash([])
            continue
        if n not in FP:continue
        kk=(.62,.50,.28) if n in('Net_Loft',) else (.52,.38,.24) if n in('Barn','Garden_Shed','Granary','Watch_Tower','Saw_Mill') else (.47,.45,.46) if n=='Chapel' else (.70,.27,.17);house(p,kk,0 if village else 1.2)
    # the wall
    for p in T[:NB]:
        if p['n'] in('Village_Wall','Village_Wall_Water'):
            a=math.radians(p['yaw']);L=(2 if p['n']=='Village_Wall' else 6)*p.get('sx',1);q=[(X(p['x']+s*L*math.cos(a)),Y(p['z']-s*L*math.sin(a))) for s in(-1,1)];path(q);stroke(max(1.5*K,9)+(8 if village else 4),INK)
    for p in T[:NB]:
        if p['n'] in('Village_Wall','Village_Wall_Water'):
            a=math.radians(p['yaw']);L=(2.1 if p['n']=='Village_Wall' else 6)*p.get('sx',1);q=[(X(p['x']+s*L*math.cos(a)),Y(p['z']-s*L*math.sin(a))) for s in(-1,1)];path(q);stroke(max(1.5*K,9),(.74,.71,.65));
            if village:c.set_dash([K*1.,K*1.]);path(q);stroke(K*.5,(.50,.47,.42));c.set_dash([])
    for p in T[:NB]:
        if p['n']=='Village_Wall_Tower':
            s=3.0*K if village else 9;x,y=X(p['x']),Y(p['z']);a=math.radians(p['yaw']);q=[(x+s*u,y+s*v_) for u,v_ in((-1,-1),(1,-1),(1,1),(-1,1))];path([(a+s*.3,b+s*.3) for a,b in q],True);fill((.1,.07,.04),.35)
            for i in range(4):path([q[i],q[(i+1)%4],(x,y)],True);fill(tuple(v_*(.72,.82,1.,.9)[i] for v_ in(.72,.28,.18)))
            path(q,True);stroke(4 if village else 2.4);path([q[0],q[2]]);stroke(2);path([q[1],q[3]]);stroke(2)
        if p['n']=='Village_Gate':house(p,(.80,.36,.20),.4 if village else 2.4)
    for p in T[NB:]:
        n=p['n'];x,y=X(p['x']),Y(p['z'])
        if not inb(p['x'],p['z'],-3):continue
        if n in('Timber_Bridge','Dock','Boardwalk','Ferry','Stone_Bridge') and n in FP:path(quad(p),True);fill((.60,.43,.26) if n!='Stone_Bridge' else (.78,.75,.68),1,True);stroke(2.6 if village else 1.6)
        elif village and n=='White_Stairs':path(quad(p),True);fill((.96,.95,.92),1,True);stroke(3.4)
        elif village and n=='Small_Boat' and n in FP:path(quad(p),True);fill((.45,.30,.17),1,True);stroke(2.2)
        elif village and n=='Well':c.arc(x,y,1.5*K,0,6.3);col((.80,.78,.72));c.fill_preserve();stroke(4);c.arc(x,y,.7*K,0,6.3);col((.25,.36,.42));c.fill()
        elif village and n=='Bonfire':c.arc(x,y,1.4*K,0,6.3);col((.85,.42,.14));c.fill_preserve();stroke(3)
        elif village and n in('Tent_Stall','Cart') and n in FP:path(quad(p),True);fill((.82,.66,.36),1,True);stroke(2.2)
        elif village and n=='Lantern_Post':c.arc(x,y,5,0,6.3);col((.93,.70,.22));c.fill_preserve();stroke(1.8)
    c.restore()
    # frame
    for o,w in((0,7),(16,3),(26,3)):c.rectangle(OX-o,OY-o,MP+2*o,MP+2*o);stroke(w)
    import PIL.ImageFont as IF,PIL.Image as IM,PIL.ImageDraw as ID
    im=np.frombuffer(buf,'u1').reshape(H,W,4)[...,:3][...,::-1].copy();pic=IM.fromarray(im);D=ID.Draw(pic);CZ,RM,IT='Cinzel5Bwght5D.ttf','IMFeENrm28P.ttf','IMFeENit28P.ttf'
    def F(f,s):
        q=IF.truetype(f,s)
        if f==CZ:
            try:q.set_variation_by_axes([700])
            except Exception:pass
        return q
    def tx(x,y,s,f,z,k=(44,28,16),an='mm',halo=True,w=5):D.text((x,y),s,font=F(f,z),fill=k,anchor=an,stroke_width=w if halo else 0,stroke_fill=(238,224,192))
    def rot(s,x,y,a,f,z,k):
        t=IM.new('RGBA',(1900,200),(0,0,0,0));ID.Draw(t).text((950,100),s,font=F(f,z),fill=k+(255,),anchor='mm',stroke_width=4,stroke_fill=(238,224,192,200));t=t.rotate(a,expand=True,resample=IM.BICUBIC);pic.paste(t,(int(x-t.width/2),int(y-t.height/2)),t)
    return dict(pic=pic,D=D,tx=tx,rot=rot,X=X,Y=Y,K=K,OX=OX,OY=OY,MP=MP,W=W,H=H,F=F,CZ=CZ,RM=RM,IT=IT,out=out,title=title)
def finish(s,half,rows,notes):
    tx,X0=s['tx'],s['OX']+s['MP']+75;D=s['D'];tx(s['W']/2,105,s['title'],s['CZ'],118,(112,24,18),halo=False)
    y=s['OY']+20;tx(X0,y,'What you see',s['CZ'],56,(112,24,18),'lm',False);y+=90
    for k,t in rows:
        b=(X0,y-24,X0+78,y+24)
        if isinstance(k,str):
            D.ellipse((X0+8,y-30,X0+68,y+30),fill=(112,24,18),outline=(44,28,16),width=3);tx(X0+38,y,k,s['CZ'],34,(246,234,206),halo=False)
        else:D.rectangle(b,fill=k,outline=(44,28,16),width=4)
        tx(X0+105,y,t,s['RM'],46,an='lm',halo=False);y+=74
    y+=40
    for hd,ls in notes:
        tx(X0,y,hd,s['CZ'],50,(112,24,18),'lm',False);y+=72
        for l in ls:tx(X0,y,l,s['RM'],42,an='lm',halo=False);y+=54
        y+=36
    # compass and scale
    cx,cy=s['OX']+s['MP']-170,s['OY']+190;r=100
    for a in range(4):
        u=np.array((math.sin(a*math.pi/2),-math.cos(a*math.pi/2)));v=np.array((-u[1],u[0]));c0=np.array((cx,cy));D.polygon([tuple(c0),tuple(c0+(u+v)*r*.2),tuple(c0+u*r)],fill=(44,28,16));D.polygon([tuple(c0),tuple(c0+(u-v)*r*.2),tuple(c0+u*r)],fill=(238,224,192),outline=(44,28,16))
    tx(cx,cy-r-34,'N',s['CZ'],56)
    L=500 if half>500 else 50;px=L*s['K'];x,y=s['OX']+60,s['OY']+s['MP']-60;D.rectangle((x-25,y-85,x+px+190,y+42),fill=(232,216,182),outline=(44,28,16),width=3)
    for i in range(5):D.rectangle((x+px*i/5,y-10,x+px*(i+1)/5,y+10),fill=(44,28,16) if i%2==0 else (238,224,192),outline=(44,28,16),width=2)
    tx(x,y-48,'0',s['RM'],44,halo=False);tx(x+px,y-48,'%d m'%L,s['RM'],44,halo=False);s['pic'].save(s['out'],quality=93);print(s['out'])
def num(s,n,x,z,dx=0,dz=0):
    a,b=s['X'](x)+dx,s['Y'](z)+dz;r=38;s['D'].ellipse((a-r,b-r,a+r,b+r),fill=(112,24,18),outline=(246,234,206),width=5);s['tx'](a,b-1,str(n),s['CZ'],42,(246,234,206),halo=False)
f=lambda n,k=0:[p for p in T if p['n']==n][k]
RC=(178,69,43)
# ---------- 1. the land
s=sheet('/mnt/user-data/outputs/Map_1_The_Land.jpg',"Marrow's End and its land",0,0,1024,False);X,Y=s['X'],s['Y'];tx=s['tx'];CZ,IT=s['CZ'],s['IT'];D=s['D']
x,y=X(-830),Y(-170);w=62 # the cathedral, drawn as a picture
D.polygon([(x-w,y+50),(x-w,y-30),(x,y-95),(x+w,y-30),(x+w,y+50)],fill=(240,236,226),outline=(44,28,16),width=5)
for e in(-1,1):D.rectangle((x+e*w-22,y-95,x+e*w+22,y+50),fill=(228,222,212),outline=(44,28,16),width=5);D.polygon([(x+e*w-28,y-95),(x+e*w,y-205),(x+e*w+28,y-95)],fill=(112,66,120),outline=(44,28,16),width=5)
D.ellipse((x-17,y-40,x+17,y-6),fill=(206,110,70),outline=(44,28,16),width=4)
def place(a,b,t,sub=None,z=64,k=(112,24,18)):
    tx(X(a),Y(b),t,CZ,z,k,w=6)
    if sub:tx(X(a),Y(b)+z*.85,sub,IT,44)
place(-2,-182,"Marrow's End",'the walled village, start of the game',78);place(-810,-262,'The Pale Choir','clan stronghold',60,(98,40,104));place(-640,640,'Whitecut','quarry village',58);place(-775,905,'The white quarry',None,50,(44,28,16))
s['rot']('River Marrow',X(52),Y(652),36,IT,62,(34,66,92));s['rot']('River Marrow',X(640),Y(268),14,IT,62,(34,66,92))
for a,b,t in((-130,930,'The Old Wood'),(330,-930,'The South Wood'),(-800,-560,'The Grey Moor'),(800,90,'The Drowned Marsh')):place(a,b,t,None,56,(60,52,36))
for a,b,t in((520,985,'to Highcrown'),(840,-985,'to Southgate'),(905,-75,'to Reedham')):tx(X(a),Y(b),t,IT,50)
for p in T[:NB]:
    if p['n'] in('Barn',) :pass
farms=[(70,318),(440,742),(-452,404),(-262,-668),(-352,-100),(585,-470),(236,-268),(330,-118)]
for a,b in farms:tx(X(a),Y(b)-62,'farm',IT,42)
tx(X(300),Y(-246)+58,'roadside inn',IT,42)
rows=[(RC,'house'),((133,97,61),'barn or shed'),((189,181,166),'village wall'),((158,154,140),'old ruin'),(COL['wheat'],'wheat'),(COL['barley'],'barley and oats'),(COL['soil'],'ploughed field'),(COL['pasture'],'grass for animals'),(COL['hay'],'hay'),(COL['orchard'],'fruit trees')]
finish(s,1024,rows,[('The size',['2 x 2 km, all of it in your game.','Running from one side to the','other takes about 7 minutes.']),('Built first',['This is step 1 of Floor 1.','The whole floor is 6 x 6 km.'])])
# ---------- 2. the village
s=sheet('/mnt/user-data/outputs/Map_2_The_Village.jpg',"Marrow's End, the walled village",-18,-38,182,True);X,Y=s['X'],s['Y'];tx=s['tx']
N=[('The Inn','Inn',0),('Post House','Post_House',0),('Bakery','Bakery',0),('Smithy','Smithy',0),("Pell's House",'Pells_House',0),('Chapel on the hill','Chapel',0),('Water mill','Mill',0),('Ashgrove House','Ashgrove_House',0),('White Stairs, on the green','White_Stairs',0),('Dock and ferry','Dock',0),('Guild house','Guild_House',0)]
rows=[]
for i,(t,n,k) in enumerate(N,1):
    p=f(n,k);num(s,i,p['x'],p['z'],0,0);rows.append((str(i),t))
rows+=[((203,91,51),'gate or tower'),((189,181,166),'the wall'),(RC,'house'),((133,97,61),'barn, shed or grain store')]
for i,(t,dx,dy) in enumerate((('West gate',150,-85),('South gate',0,105),('East gate',-165,-85),('Bridge gate',-230,-62))):
    p=f('Village_Gate',i);tx(X(p['x'])+dx,Y(p['z'])+dy,t,s['CZ'],46,(112,24,18))
p=f('Village_Wall_Water');tx(X(p['x'])+20,Y(p['z'])-70,'water gate',s['IT'],44)
tx(X(6),Y(57),'The harbour',s['CZ'],50,(34,66,92));s['rot']('River Marrow',X(-128),Y(76),-24,s['IT'],70,(34,66,92))
finish(s,182,rows,[('The wall',['10 towers and 4 gates.','Only the harbour is open,','so the boats can come in.'])])
