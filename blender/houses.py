from bld import *
def bar(m,x,y,z,w):
    m.box((x,y,z+.5),(w,.1,1.0),'Planks',along=2,ch=.01);m.box((x,y+.1,z+1.03),(w+.2,.55,.07),'Board',along=0)
    for k in range(int(w/.5)+1):m.box((x-w/2+k*.5,y-.07,z+.5),(.09,.05,1.0),'Beam',ch=.01,along=2)
def inn():
    m=new('Inn',1);W,D=12,6.6
    DD_=D+.9;foot(m,W,D,.5);
    with hollow(m):block(m,W,D,.5,2.75,'Stone',dict(f=[D_(1.0,1.2,2.15,step=2),W_(-4.4,.95,1.2,1.15),W_(-2.2,.95,1.2,1.15),W_(3.6,.95,1.5,1.15),],b=[W_(-3,1,1,1),W_(2,1,1,1)],l=[W_(0,1,1,1)]),skip='r');wall(m,(W/2,-D/2),(W/2,D/2),.5,3.25,'Stone',[W_(-1.6,1,1,1)]);floor(m,W-.4,D-.4,.53,'Planks',ceil=False)
    floor(m,W-.3,DD_-.3,3.50,'Planks',(-4.75,-1.15,1.95,3.1));floor(m,W-.3,DD_-.3,5.83)
    with at(m,0,0,0,.5):stairs(m,-1.15,2.52,1.05,14,.2145,.257,(-1,0),solid=False,rail=0)
    rail(m,(-4.75,1.95),(-1.15,1.95),3.5);rail(m,(-1.15,1.95),(-1.15,3.1),3.5);hearth(m,3.2,-.05,.53,0,2.0,1.45,up=2.75);hearth(m,-5.66,.9,3.5,90,1.5,1.2,up=2.2)
    bar(m,.2,1.75,.53,3.0);z=3.45;jetty(m,W,D,z-.0,.45,(-4.75,-1.15,1.95,3.1));DD=D+.9
    for x in(-5.6,-3.3,-.9,2.4,5.6):bracket(m,x,-D/2,3.3,.45)
    with hollow(m):block(m,W,DD,z,2.4,'Plaster',dict(f=[W_(-4.5,.75,1.1,1.1,box=1),W_(-1.9,.75,1.1,1.1),W_(1.2,.75,1.1,1.1),W_(4.2,.75,1.3,1.1,box=1)],b=[W_(-3,.8,1,1),W_(3,.8,1,1)],l=[W_(1.2,.8,.9,1)],r=[W_(-1.2,.8,.9,1)]),step=1.0,X=False)
    roof(m,W,DD,z+2.4,4.1,'Tile',hip=.34,gwin=[W_(0,.45,.9,.9,shut=False)],oh=.55,og=.5)
    for x in(-2.9,2.9):dormer(m,x,-DD/2+.45,z+2.95,1.6,1.3,2.8,.95,'Tile')
    chimney(m,-W/2-.42,.9,11.1,1.0,1.1,'Brick',zb=3.6);chimney(m,3.2,.35,11.3,.9,.8,'Brick',z0=2.6,base=1,zb=8.2)
    # the stable wing, with a big cart arch, making an L
    with at(m,W/2+.3+2.4,2.55,90):
        w,d=9.2,5.0;foot(m,w,d,.25);block(m,w,d,.25,2.7,'StoneB',dict(l=[W_(0,0,2.6,2.35,'dark',dp=2.2)],f=[D_(-2.3,1.1,2.0,mat='Planks'),W_(.2,1.1,.8,.8),W_(2.6,1.1,.8,.8)],b=[W_(-1.5,1.2,.8,.7),W_(1.8,1.2,.8,.7)]));m.beam((-w/2-.06,-1.7,2.75),(-w/2-.06,1.7,2.75),.2,.34,'Beam')
        roof(m,w,d,2.95,2.7,'Tile',gab='PlasterB',oh=.45,og=.4,gwin=[dict(W_(0,.35,1.1,1.2,'d'),e=-1,mat='Planks')])
    # stairs up the side to the guest rooms
    stairs(m,-W/2-.75,3.2,1.1,14,.21,.27,(0,-1),solid=False,rail=-1) if 0 else None
    sign(m,2.35,-D/2-.05,3.1);ivy(m,(-W/2-.06,-D/2-.12),(-W/2+2.4,-D/2-.12),3.2,(0,-1),501,10);ivy(m,(-W/2-.10,D/2),(-W/2-.10,-D/2+1),4.6,(-1,0),502,8)
    for x in(-5.2,-4.0):m.box((x*.9-.1,-D/2-.75,.48),(1.0,.36,.06),'Board',along=0) if 0 else None
    
    for n,x,y,r in(('Table_Old',-4.2,-1.5,0),('Table_Old',-2.0,-.6,90),('Table_Kitchen',4.6,1.9,0),('Chair_Old',-4.2,-.1,180),('Chair_Old',-3.3,-1.5,90),('Chair_Old',-5.1,-1.9,-90),('Chair_Old',-2.0,.5,180),('Chair_Old',-.6,-.6,90),('Chair_Old',5.2,-1.2,60),('Bench_Old',2.1,-1.7,0),('Cauldron',3.2,-.95,0),('Barrel_Real',-.9,2.9,0),('Barrel_Real',1.2,2.85,0),('Barrel_Real',2.0,2.9,0),('Shelf_Big',5.3,2.7,0),('Sack_A',4.0,2.8,20),('Basket_B',4.2,2.2,0)):prop(m,n,x,y,.54,r)
    for n,x,y,z_ in(('Candle_B',-4.2,-1.6,1.55),('Jug_A',-4.0,-1.1,1.55),('Bowl_A',-2.2,-.6,1.55),('Candle_A',4.4,1.9,1.72),('Jug_B',1.0,1.7,1.60),('Jug_A',.3,1.75,1.60),('Bowl_B',-.5,1.7,1.60)):prop(m,n,x,y,z_,30)
    for n,x,y,r in(('Bed_Set',-4.6,-2.3,90),('Bed_Set',1.0,2.3,0),('Bed_Set',5.0,2.3,0),('Bed_Set',5.0,-2.2,180),('Chest',2.2,2.8,0),('Chest',-2.6,-3.0,0),('Stool_Side',.0,2.8,0),('Chair_Old',2.0,-2.6,180),('Table_Kitchen',.0,-2.6,0)):prop(m,n,x,y,3.51,r)
    prop(m,'Candle_A',0,-2.6,4.69,0);age(m,.05,(.0,.3));return done(m)
def bakery():
    m=new('Bakery',2);W,D=7.6,5.4
    foot(m,W,D,.35);
    with hollow(m,'PlasterB'):block(m,W,D,.35,2.5,'PlasterB',dict(f=[D_(2.3,1.05,2.05),W_(-1.3,.85,2.3,1.2,shut=False),],b=[D_(1.6,.95,2.0,mat='Planks'),W_(-1.2,1,.8,.9)],l=[W_(.4,1,.9,.9)]),step=1.1)
    floor(m,W-.4,D-.4,.39,'Cobble',ceil=False);floor(m,W-.3,D-.3,2.84);ties(m,W,D,2.66,1.9);hearth(m,W/2-.26,.3,.39,90,1.9,1.2,'Brick',up=2.4)
    roof(m,W,D,2.85,3.6,'Tile',hip=.3,gab='PlasterB',gwin=[W_(0,.5,.8,.8)]);dormer(m,-1.2,-D/2+.25,3.5,1.4,1.1,2.4,.8,'Tile','PlasterB')
    # shop counter with its flap propped open
    m.box((-1.3,-D/2-.32,1.12),(2.5,.55,.07),'Board',along=0)
    for x in(-2.3,-.3):m.beam((x,-D/2-.05,.75),(x,-D/2-.52,1.08),.07,.08,'Beam')
    M=Rx(-.16)
    for i in range(6):m.box(V((-1.3-1.2+2.4*(i+.5)/6,-D/2-.66,2.12)),(.39,1.2,.035),'Board',M.inverted(),ch=.006,along=1)
    for x in(-2.35,-.25):m.beam((x,-D/2-.05,1.35),(x,-D/2-1.05,1.98),.05,.05,'Beam')
    for i in range(7): # loaves
        x=-2.2+i*.3;m.tube([(x-.1,-D/2-.32,1.2),(x-.05,-D/2-.32,1.21),(x+.05,-D/2-.32,1.21),(x+.1,-D/2-.32,1.2)],[.03,.065,.065,.03],'Sackcloth',n=8)
    # the bread oven: a round stone belly with its own little roof, and the widest chimney in the village
    cx=W/2+1.1;P=[];U=[]
    for i in range(9):
        t=i/8;r=1.55*math.sqrt(max(0.0,1-(t*.93)**2.6));z=-.4+2.5*t;P.append([V((cx+r*math.cos(k/20*6.2832),.3+r*math.sin(k/20*6.2832),z)) for k in range(21)]);U.append([(k/20*3.5,z/2.4) for k in range(21)])
    m.grid(P,U,'StoneB',True,out=lambda c,i:(c.x-cx,c.y-.3,.2));chimney(m,cx-.7,.3,7.6,1.15,1.15,'Brick',zb=2.0,base=1.2,pots=1)
    sign(m,3.3,-D/2-.05,2.7);ivy(m,(W/2-.6,D/2+.12),(-W/2+3.6,D/2+.12),2.6,(0,1),511);
    for n,x,y,r in(('Work_Table',-.6,.6,0),('Table_Kitchen',-2.6,1.6,90),('Shelf_Big',.4,2.1,0),('Sack_A',-3.3,2.1,0),('Sack_A',-2.9,2.2,70),('Sack_B',-3.4,1.6,20),('Barrel_Real',3.2,-1.6,0),('Basket_A',-1.2,-2.0,0),('Basket_B',-.6,-2.1,40),('Stool_Side',1.0,-.6,0),('Bucket_Real',2.5,1.8,0)):prop(m,n,x,y,.40,r)
    for n,x,y in(('Bowl_A',-.9,.6),('Bowl_B',.0,.8),('Candle_A',-2.6,1.6),('Basket_B',-1.6,.5)):prop(m,n,x,y,1.36 if n!='Candle_A' else 1.58,10)
    age(m,.06,(.5,0));return done(m)
def smithy():
    m=new('Smithy',3);W,D=6.2,5.2
    foot(m,W,D,.2,'StoneB');
    with hollow(m,'StoneB'):block(m,W,D,.2,2.9,'StoneB',dict(f=[D_(-1.9,1.1,2.1),W_(.9,1.1,1.1,1.0)],l=[W_(0,1.1,.9,.9)],b=[W_(1,1.2,.9,.8)]),skip='')
    floor(m,W-.4,D-.4,.24,'Cobble',ceil=False);ties(m,W,D,3.0)
    with_=0
    with hollow(m,'StoneB'):roof(m,W,D,3.1,2.9,'Tile',gab='StoneB',oh=.4,og=.25,sag=.07)
    cx=W/2+2.6 # open forge bay
    for x in(W/2+.3,cx,cx+2.2):m.beam((x,-D/2+.1,-.4),(x,-D/2+.1,2.75),.24,.24,'Beam')
    for x in(cx+2.2,):m.beam((x,D/2-.1,-.4),(x,D/2-.1,3.35),.24,.24,'Beam')
    m.beam((W/2,-D/2+.1,2.82),(cx+2.5,-D/2+.1,2.82),.22,.24,'Beam')
    for x in(cx,cx+2.2):
        for s in(-1,1):
            if x+s*.8<cx+2.4:m.beam((x,-D/2+.1,2.0),(x+s*.75,-D/2+.1,2.75),.12,.12,'Beam')
    with at(m,cx-.1,0):mono(m,5.1,D,4.2,2.9,'TileOld')
    wall(m,(cx+2.3,D/2),(W/2,D/2),-.5,3.9,'StoneB')
    m.box((cx+.6,1.5,.42),(1.9,1.3,1.5),'StoneB',ch=.05,jit=.03,along=0);m.box((cx+.6,1.45,1.18),(1.4,.9,.05),'Glow',ch=.01);m.box((cx+.6,1.75,3.4),(1.3,1.0,3.6),'StoneB',ch=.05,along=2);m.box((cx+.6,1.7,2.0),(1.9,1.5,.5),'StoneB',ch=.2,along=0);m.box((cx+.6,1.75,5.6),(.9,.9,1.4),'StoneB',ch=.04,along=2)
    m.tube([(cx-.9,-.6,-.1),(cx-.9,-.6,.55)],.28,'Bark',n=12);m.box((cx-.9,-.6,.64),(.3,.22,.14),'Iron');m.box((cx-.9,-.6,.78),(.62,.2,.14),'Iron',ch=.03);m.tube([(cx-1.2,-.6,.8),(cx-1.5,-.6,.82)],[.08,.02],'Iron',n=8)
    m.tube([(cx+1.7,-1.2,-.1),(cx+1.7,-1.2,.6)],[.36,.40],'Board',n=14);sign(m,-.6,-D/2-.05,2.95);
    for n,x,y,z,r in(('Work_Table',.6,1.6,.25,0),('Chest',2.5,1.9,.25,0),('Bed_Set',-2.2,1.3,.25,0),('Chair_Old',1.6,-.6,.25,120),('Barrel_Real',2.6,-1.9,.25,0),('Crate_Real',2.4,.4,.25,90),('Grindstone',cx+1.3,-.1,.02,40),('Bellow',cx+1.9,1.4,.4,90),('Tongs',cx-1.6,2.3,.2,0),('Bucket_Real',cx-.2,-1.0,.0,0),('Candle_B',.6,1.6,1.22,0)):prop(m,n,x,y,z,r)
    age(m,.04);return done(m)
def arch(m,c,n,w,h,mat='Block',fill='Glass',k=9,dp=.08,bar=True,pt=1.25):
    """pointed window on a wall: c = middle of the sill"""
    n=V((*n,0));t=V((-n.y,n.x,0));c=V(c);sp=h*.55;r=w/2*pt*1.6;pts=[(-w/2,0),(-w/2,sp)]
    for i in range(1,k):
        u=i/(k-1);x=-w/2+w/2*u;pts.append((x,sp+(h-sp)*math.sin(math.acos(1-u)) if u<1 else h))
    pts+=[(-x,z) for x,z in pts[:-1][::-1]];P=[c+t*x+V((0,0,z))+n*.02 for x,z in pts];f=P if (P[2]-P[0]).cross(P[-1]-P[0]).dot(n)>0 else P[::-1];m.face(f,[((p-c).dot(t)/w+.5,(p-c).z/h) for p in f],fill)
    for i in range(len(pts)-1):
        a,b=V(pts[i]),V(pts[i+1]);s=max(1,int((b-a).length/.34))
        for j in range(s):
            p,q=a.lerp(b,j/s),a.lerp(b,(j+1)/s);d=(q-p).normalized();o=V((-d.y,d.x))*.10;p3=lambda v:c+t*v.x+V((0,0,v.y))+n*dp*.6;m.beam(p3(p+o),p3(q+o)-(p3(q+o)-p3(p+o))*.03,.22,dp*2+.08,mat,up=n,ch=.02,jit=.008)
    if bar:
        m.beam(c+n*.05,c+V((0,0,h*.97))+n*.05,.05,.05,mat)
        for z in(.3,.6):m.beam(c-t*w/2+V((0,0,h*z))+n*.04,c+t*w/2+V((0,0,h*z))+n*.04,.03,.03,'Iron')
    m.box(c+n*.08-V((0,0,.08)),(w+.5 if abs(n.y)>.5 else .3,.3 if abs(n.y)>.5 else w+.5,.14),mat,ch=.03)
def chapel():
    m=new('Chapel',4);W,D=12,6.8;foot(m,W,D,.4);
    with hollow(m,'StoneB',.4):block(m,W,D,.4,4.4,'Stone',dict(l=[W_(0,0,1.7,2.7,'o',shut=False)]));roof(m,W,D,4.8,4.4,'TileOld',gab='Stone',oh=.35,og=.12,sag=.10)
    floor(m,W-.5,D-.5,.44,'Cobble',ceil=False);ties(m,W,D,5.0,2.9,.24)
    for x in(-4.4,-1.5,1.4,4.3):
        
            for s in(-1,1):arch(m,(x,s*D/2,1.7),(0,s),.95,2.4);arch(m,(x,s*(D/2-.42),1.7),(0,-s),.95,2.4)
    for x in(-6,-2.95,-.05,2.85,5.9):
        for s in(-1,1):m.box((x,s*(D/2+.35),1.3),(.6,.8,4.0),'Stone',ch=.05,jit=.02,along=2);m.box((x,s*(D/2+.28),3.4),(.56,.55,.9),'Stone',ch=.16,jit=.02,along=2)
    arch(m,(W/2,0,2.0),(1,0),2.1,3.6);arch(m,(W/2-.42,0,2.0),(-1,0),2.1,3.6)
    tx=-W/2-1.9;w=4.2
    with at(m,tx,0):
        foot(m,w+.2,w+.2,.5);
        with hollow(m,'StoneB',.4):block(m,w,w,.5,9.6,'Stone',dict(l=[D_(0,1.5,2.6,leaves=2,step=2)],r=[W_(0,0,1.7,2.6,'o',shut=False)]))
        floor(m,w-.5,w-.5,.54,'Cobble',ceil=False);floor(m,w-.5,w-.5,4.4)
        ou=0
        for z in(3.9,7.4,10.1):m.box((0,0,z),(w+.28,w+.28,.2),'Block',ch=.05,along=0)
        for n in((0,-1),(0,1),(-1,0),(1,0)):
            c=V((n[0]*w/2,n[1]*w/2,0));arch(m,(c.x,c.y,8.0),n,1.15,1.75,fill='Dark',bar=False)
            for k in range(5):
                q=V((n[0]*(w/2+.05),n[1]*(w/2+.05),8.15+k*.26));m.box(q,(1.1 if n[1] else .1,.1 if n[1] else 1.1,.05),'Board',ch=.005) 
            if n[0]!=1:arch(m,(c.x,c.y,5.0),n,.55,1.3,bar=False)
        for s in(-1,1):
            for q in(-1,1):m.box((s*w/2,q*w/2,2.4),(.9,.9,5.4),'Stone',ch=.06,jit=.02,along=2);m.box((s*w/2,q*w/2,5.6),(.7,.7,1.6),'Stone',ch=.2,jit=.02,along=2)
        # little spire, slightly crooked
        N=8;zs=[10.1,10.5,11.6,13.4,15.4,16.6];rs=[w*.76,w*.66,w*.46,w*.28,w*.11,.03];P=[];U=[]
        for z,r in zip(zs,rs):P.append([V((r*math.cos((k+.5)/N*6.2832)+(z-10.1)*.035,r*math.sin((k+.5)/N*6.2832),z)) for k in range(N+1)]);U.append([(k/N*4.2,z/3.4) for k in range(N+1)])
        for k in range(N):m.grid([[r[k],r[k+1]] for r in P],[[(0+k*.3,U[i][0][1]),(rs[i]*.8/3.4+k*.3,U[i][0][1])] for i in range(len(zs))],'Shingle',False,out=lambda c,i:(c.x,c.y,.5))
        m.tube([(.2,0,16.4),(.23,0,18.0)],[.05,.02],'Iron',n=6);m.tube([(.23,-.34,17.5),(.23,.34,17.5)],.02,'Iron',n=6)
        m.box((0,0,10.15),(w*.98,w*.98,.1),'Board')
    ivy(m,(W/2,D/2+.12),(1,D/2+.12),4.2,(0,1),521,8);ivy(m,(tx-w/2-.1,1.6),(tx-w/2-.1,-.9+2),5,(-1,0),522,8);
    for i in range(4):
        for s in(-1,1):prop(m,'Pew',-3.6+i*1.75,s*1.65,.45,-90)
    m.box((4.4,0,.95),(.9,2.0,1.0),'Block',ch=.04,jit=.01,along=1);m.box((4.4,0,1.5),(1.1,2.3,.14),'Block',ch=.03,along=1);m.box((3.9,0,.5),(2.6,5.4,.16),'Block',ch=.03,along=1)
    for y in(-.8,.8):prop(m,'Candle_B',4.4,y,1.57,0)
    for s in(-1,1):prop(m,'Candle_Tall',3.1,s*1.9,.58,0)
    age(m,.03,s=.12);return done(m)
def mill():
    m=new('Mill',5);W,D=7.4,6.2
    foot(m,W,D,.3);
    with hollow(m,'StoneB'):block(m,W,D,.3,3.1,'StoneB',dict(f=[D_(-1.4,1.2,2.2,leaves=2),W_(1.6,1.1,1,1)],b=[W_(0,1.2,.9,.9)],l=[W_(0,1.1,.9,.9)]));floor(m,W-.4,D-.4,.34,'Planks',ceil=False);floor(m,W-.3,D-.3,3.62);jetty(m,W,D,3.6,.3);DD=D+.6
    block(m,W,DD,3.6,2.5,'PlasterC',dict(f=[W_(-1.9,.8,1,1),W_(1.7,.8,1,1)],b=[W_(1,.8,.9,.9)],l=[W_(1.4,.8,.9,.9)]),step=1.2)
    roof(m,W,DD,6.1,3.9,'TileOld',gab='Planks',gfrm=False,oh=.5,og=.5,sag=.12,gwin=[dict(W_(0,.3,1.1,1.4,'d'),e=-1,mat='Planks'),dict(W_(0,.8,.8,.8),e=1)])
    m.beam((-W/2-1.5,0,9.2),(-W/2+1,0,9.2),.2,.24,'Beam');m.tube([(-W/2-1.35,0,9.1),(-W/2-1.35,0,5.4)],.02,'Rope',n=5,vs=(.1,.25));m.tube([(-W/2-1.35,0,5.4),(-W/2-1.35,0,4.8)],[.1,.3],'Sackcloth',n=10)
    cx,cz,r=W/2+.95,1.45,2.55 # the wheel
    for e in(-.5,.5):
        for rr,w in((r,.22),(r*.80,.14)):
            for k in range(16):a,b=k/16*6.2832,(k+1.03)/16*6.2832;m.beam((cx+e,rr*math.cos(a),cz+rr*math.sin(a)),(cx+e,rr*math.cos(b),cz+rr*math.sin(b)),.09,w,'Board',up=(1,0,0))
        for k in range(8):a=k/8*6.2832;m.beam((cx+e,.1*math.cos(a),cz+.1*math.sin(a)),(cx+e,r*math.cos(a),cz+r*math.sin(a)),.12,.10,'Beam',up=(1,0,0))
    for k in range(24):a=k/24*6.2832;m.box((cx,r*.92*math.cos(a),cz+r*.92*math.sin(a)),(.98,.50,.035),'Board',Rx(a+.15),ch=.006,along=0)
    m.tube([(W/2-.3,0,cz),(cx+1.1,0,cz)],.19,'Beam',n=12);m.box((cx+1.15,0,cz-1.1),(.5,.9,3.2),'StoneOld',ch=.05,along=2)
    for s in(-.62,.62):m.box((cx+s,4.4,cz+r+.15),(.06,6.2,.45),'Board',ch=.01,along=1) # launder
    m.box((cx,4.4,cz+r-.05),(1.2,6.2,.06),'Board',along=1)
    for y in(2.6,5.0,7.3):
        for s in(-.6,.6):m.beam((cx+s*1.3,y,-1),(cx+s,y,cz+r-.05),.16,.16,'Beam')
        m.beam((cx-.85,y,cz+r-.15),(cx+.85,y,cz+r-.15),.14,.16,'Beam')
    ivy(m,(-W/2-.1,D/2),(-W/2-.1,0),3.2,(-1,0),531);
    m.tube([(1.6,.6,.34),(1.6,.6,.75)],.85,'Block',n=20,smooth=False);m.tube([(1.6,.6,.78),(1.6,.6,1.12)],.78,'Block',n=20,smooth=False);m.tube([(1.6,.6,1.12),(1.6,.6,3.6)],.10,'Beam',n=8);m.tube([(W/2-.2,0,1.45),(2.2,0,1.45)],.16,'Beam',n=10)
    for k in range(14):a=k/14*6.2832;m.box((2.35,.72*math.cos(a),1.45+.72*math.sin(a)),(.12,.1,.28),'Board',Rx(a-1.57),ch=.01)
    m.tube([(2.3,0,1.45),(2.42,0,1.45)],.66,'Board',n=20,smooth=False)
    for n,x,y,r in(('Sack_A',-2.9,2.2,0),('Sack_A',-2.4,2.3,60),('Sack_B',-2.9,1.6,20),('Sack_A',-1.9,2.3,100),('Barrel_Real',-3.0,-2.1,0),('Table_Old',-1.9,.4,0),('Chair_Old',-1.0,.4,90),('Basket_A',.2,2.3,0),('Bucket_Real',.8,-1.6,0)):prop(m,n,x,y,.35,r)
    prop(m,'Candle_A',-1.9,.2,1.37,0);age(m,.05,(-.3,0));return done(m)
def post():
    m=new('Post_House',6);W,D=8.4,5.6;foot(m,W,D,.4)
    with hollow(m):block(m,W,D,.4,2.6,'Plaster',dict(f=[D_(-.6,1.1,2.1),W_(-2.7,.9,1.2,1.05),W_(2.3,.9,1.5,1.05,shut=False)],b=[W_(-2,1,1,1),W_(1.4,1,1,1)],r=[W_(0,1,.9,1)]),step=1.1);roof(m,W,D,3.0,3.5,'Tile',gwin=[W_(0,.5,.85,.9)],sag=.12)
    floor(m,W-.4,D-.4,.44,'Planks',ceil=False);ties(m,W,D,2.95,1.7);hearth(m,-W/2+.28,.5,.44,-90,1.6,1.25,up=3.4);chimney(m,-W/2-.38,.5,7.9,.9,1.0)
    # porch with the letter rack
    for x in(-1.9,.7):m.beam((x,-D/2-1.6,-.3),(x,-D/2-1.6,2.35),.16,.16,'Beam')
    m.beam((-2.1,-D/2-1.6,2.4),(.9,-D/2-1.6,2.4),.16,.18,'Beam')
    with at(m,-.6,-D/2-.8):mono(m,2.8,1.65,3.1,2.45,'Tile',oh=.25)
    m.box((2.3,-D/2-.16,1.05),(1.3,.2,.5),'Board',along=0)
    for i in range(6):m.box((1.78+i*.21,-D/2-.28,1.12),(.15,.02,.24),'Sackcloth',Rx(-.2),ch=.003)
    # the mule's lean-to
    with at(m,W/2+1.55,.3,90):mono(m,4.4,3.1,3.2,2.2,'Tile')
    for y in(-1.7,2.3):m.beam((W/2+3.0,y,-.3),(W/2+3.0,y,2.2),.18,.18,'Beam')
    for k in range(12):m.box((W/2+.2+3.0*(k+.5)/12,2.35,1.1),(.235,.04,2.4),'PlanksGrey',ch=.008,along=2)
    for z in(.55,1.05):m.beam((W/2+3.0,.4,z),(W/2+3.0,2.3,z),.07,.10,'Beam')
    m.box((W/2+1.2,1.9,.55),(1.6,.5,.35),'Board',along=0);sign(m,3.75,-D/2-.05,2.3);ivy(m,(W/2,D/2+.12),(0,D/2+.12),2.6,(0,1),541);
    m.box((1.0,2.35,1.5),(2.6,.34,2.1),'Planks',along=2,ch=.01) # the wall of pigeonholes
    for i in range(7):
        for j in range(5):
            x,z=-.12+i*.37,.62+j*.39;m.box((x,2.16,z+.16),(.32,.02,.32),'Dark',ch=.002)
            if R.random()<.6:m.box((x+R.uniform(-.05,.05),2.145,z+.12),(.17,.02,.22),'Sackcloth',Ry(R.uniform(-.3,.3)),ch=.003)
    for n,x,y,r in(('Work_Table',1.5,-.4,0),('Chair_Old',1.4,.8,0),('Bed_Set',-2.2,-1.5,90),('Chest',-3.4,-2.1,0),('Shelf_Small',3.5,2.2,0),('Table_Old',-1.7,1.6,90),('Chair_Old',-1.7,.7,0),('Basket_A',2.9,-1.9,0),('Sack_A',3.4,-1.2,0),('Cauldron',-3.2,.5,0)):prop(m,n,x,y,.45,r)
    for n,x,y,z in(('Candle_A',1.0,-.4,1.42),('Candle_B',-1.9,1.6,1.46),('Jug_A',-1.5,1.7,1.46),('Bowl_A',-2.2,1.5,1.46)):prop(m,n,x,y,z,0)
    age(m,.05);return done(m)
def pell():
    m=new('Pells_House',7);W,D=6.4,4.8;foot(m,W,D,.45)
    with hollow(m,'PlasterC'):block(m,W,D,.45,2.35,'PlasterC',dict(f=[D_(.9,1.0,1.95),W_(-1.5,.85,1.2,.95,shut=False),],b=[W_(2.0,.9,.8,.8)],l=[W_(.2,.9,.8,.8)]),step=1.0);z=3.0;jetty(m,W,D,z,.4,(-2.05,.85,1.15,2.1))
    floor(m,W-.4,D-.4,.49,'Planks',ceil=False);floor(m,W-.3,D+.5,3.04,'Planks',(-2.05,.85,1.15,2.1));floor(m,W-.3,D+.5,4.98)
    with at(m,0,0,0,.45):stairs(m,.85,1.63,.85,12,.2155,.24,(-1,0),solid=False,rail=0)
    rail(m,(-2.05,1.15),(.85,1.15),3.04);rail(m,(.85,1.15),(.85,2.1),3.04);hearth(m,W/2-.26,.7,.49,90,1.5,1.2,'StoneOld',up=2.25)
    with hollow(m,'PlasterC'):block(m,W,D+.8,z,2.0,'PlasterC',dict(f=[W_(-1.6,.6,.95,.95),W_(1.4,.6,.95,.95)],l=[W_(0,.7,.8,.8)]),step=.95,X=True)
    roof(m,W,D+.8,5.0,3.6,'Tile',hip=.5,gab='PlasterC',sag=.24);chimney(m,W/2+.36,.7,9.3,.85,.9,'StoneOld',pots=1)
    with at(m,-W/2-1.1,.6,-90):
        mono(m,3.2,2.1,2.7,1.9,'Tile');wall(m,(-1.6,-1.05),(1.6,-1.05),-.4,1.95,'PlanksGrey',[D_(.4,.85,1.6,mat='PlanksGrey',step=0)],dp=.08)
        for s in(-1,1):a,b=((-1.6,1.05),(-1.6,-1.05)) if s<0 else ((1.6,-1.05),(1.6,1.05));wall(m,a,b,-.4,0,'PlanksGrey',top=(lambda q:2.65-.75*q/2.1) if s<0 else (lambda q:1.9+.75*q/2.1))
    ivy(m,(W/2-1.2,-D/2-.12),(W/2+.1,-D/2-.12),2.6,(0,-1),551,10);ivy(m,(W/2,D/2+.12),(-1,D/2+.12),3.5,(0,1),552);
    for n,x,y,r in(('Chair_Pell',1.6,.0,-60),('Table_Old',-1.4,-1.0,0),('Chair_Old',-1.4,.1,180),('Chair_Old',-2.4,-1.2,-90),('Shelf_Small',.7,2.0,0),('Cauldron',2.2,.7,0),('Barrel_Real',2.6,2.0,0),('Basket_B',2.5,-1.8,0)):prop(m,n,x,y,.50,r)
    for n,x,y,r in(('Bed_Set',2.2,-1.5,180),('Chest',.4,-2.2,0),('Stool_Side',1.1,-2.2,0),('Chair_Old',-2.2,-1.6,-90),('Shelf_Small',2.8,1.8,0)):prop(m,n,x,y,3.05,r)
    prop(m,'Candle_A',-1.4,-1.1,1.52,0);prop(m,'Candle_B',1.1,-2.2,3.48,0);age(m,.11,(2.6,-.8));return done(m)
def ashgrove():
    m=new('Ashgrove_House',8);W,D=7.2,5.0;foot(m,W,D,.4);
    with hollow(m):block(m,W,D,.4,2.45,'Stone',dict(f=[D_(.4,1.0,2.0),W_(-2.1,.95,1.0,.95,box=1),W_(2.4,.95,1.0,.95,box=1)],b=[D_(-1.4,.9,1.95,mat='Planks'),W_(1.4,1,.8,.85)],l=[W_(0,1,.8,.85)]))
    floor(m,W-.4,D-.4,.44,'Planks',ceil=False);floor(m,W-.3,D-.3,2.84);ties(m,W,D,2.66,1.8);hearth(m,W/2-.26,0,.44,90,1.7,1.25,'StoneOld',up=2.3)
    roof(m,W,D,2.85,3.4,'Tile',hip=.4,gab='Stone');dormer(m,-1.9,-D/2+.2,3.5,1.35,1.05,2.4,.75,'Tile','PlasterB');dormer(m,1.9,-D/2+.2,3.5,1.35,1.05,2.4,.75,'Tile','PlasterB');chimney(m,W/2+.4,0,7.4,.9,1.0,'Stone')
    with at(m,-1.4,D/2+1.0,180):  # the scullery his mother left through
        mono(m,3.4,2.0,2.75,2.0,'Tile');wall(m,(-1.7,-1),(1.7,-1),-.4,2.0,'StoneB',[D_(-.6,.85,1.75,mat='Planks',step=1),W_(.9,1.0,.6,.6,shut=False)],dp=.14)
        for s in(-1,1):a,b=((-1.7,1),(-1.7,-1)) if s<0 else ((1.7,-1),(1.7,1));wall(m,a,b,-.4,0,'StoneB',top=(lambda q:2.7-.72*q/2) if s<0 else (lambda q:1.98+.72*q/2))
    ivy(m,(-W/2-.1,D/2),(-W/2-.1,-D/2+.6),3.4,(-1,0),561,10);ivy(m,(W/2-1,-D/2-.12),(W/2,-D/2-.12),2.4,(0,-1),562);
    for n,x,y,r in(('Table_Old',-.4,.2,0),('Chair_Old',-.4,1.4,180),('Chair_Old',-.4,-1.0,0),('Chair_Small',.6,.2,90),('Bed_Set',-2.7,1.2,0),('Shelf_Big',1.4,2.0,0),('Chest',-2.7,-1.9,0),('Cauldron',2.5,.0,0),('Basket_A',2.7,-1.8,0),('Barrel_Real',3.0,1.9,0)):prop(m,n,x,y,.45,r)
    for n,x,y in(('Candle_A',-.4,.1),('Bowl_A',-.6,.7),('Bowl_A',-.2,-.5),('Jug_A',-.1,.4)):prop(m,n,x,y,1.46,0)
    age(m,.06);return done(m)
def barn():
    m=new('Barn',9);W,D=13,7.2;foot(m,W,D,.5)
    ou=0
    for s,(a,b) in sides(W,D).items():
        L=(V(b)-V(a)).length;O=[W_(0,-.4,3.4,3.7,'o',dp=.06)] if s in 'fb' else [];wall(m,a,b,.5,4.4,'PlanksGrey',O,ou=ou,thick=.07);ou+=L;d=(V(b)-V(a))/L;n=V((d.y,-d.x));
        for i in range(int(L/.27)):
            q=(i+.5)*L/int(L/.27)
            if O and abs(q-L/2)<1.75:m.box((*(V(a)+d*q+n*.035),4.02),(.23,.035,.5) if abs(d.x)>.5 else (.035,.23,.5),'PlanksGrey',ch=.006,along=2);continue
            p=V(a)+d*q+n*.035;h=R.uniform(3.85,4.0);m.box((p.x,p.y,.45+h/2),(.23,.03,h) if abs(d.x)>.5 else (.03,.23,h),'PlanksGrey' if R.random()<.8 else 'Board',ch=.006,jit=.006,along=2)
    roof(m,W,D,4.4,4.6,'TileOld',hip=.36,gab='PlanksGrey',gfrm=False,sag=.22,oh=.6,og=.5,gwin=[dict(W_(0,.3,1.4,1.5,'d'),mat='Planks')])
    for x in(-6.3,-3.2,3.2,6.3):
        for y in(-3.4,3.4):m.beam((x,y,.3),(x,y,4.4),.24,.24,'Beam')
        m.beam((x,-3.5,4.3),(x,3.5,4.3),.24,.28,'Beam')
        for s in(-1,1):m.beam((x,s*3.4,3.2),(x,s*2.3,4.25),.16,.16,'Beam')
    for sd,ang in((-1,1.9),(1,1.35)): # front doors standing open
        M=Rz(sd*ang)
        for i in range(7):m.box(V((sd*1.75,-D/2-.1,0))+M@V((-sd*1.7*(i+.5)/7,0,1.95)),(.235,.05,3.4),'PlanksGrey',M,ch=.008,along=2)
        for z in(.8,3.0):m.box(V((sd*1.75,-D/2-.1,0))+M@V((-sd*.85,-.05,z)),(1.6,.05,.16),'Board',M,along=0)
    for i in range(26):a=R.random()*6.28;r=R.uniform(0,1.3);m.tube([(4.6+r*math.cos(a),.5+r*math.sin(a),.3),(4.6+r*.4*math.cos(a),.5+r*.4*math.sin(a),.5+R.uniform(.6,1.9))],[.5,.12],'ReedCut',n=7)
    floor(m,W-.3,D-.3,.52,'PlanksGrey',ceil=False)
    for n,x,y,r in(('Barrel_Real',-5.6,2.9,0),('Crate_Real',-4.6,2.8,0),('Sack_A',-5.6,2.0,0),('Sack_B',-5.0,2.2,0),('Ladder',-3.4,1.2,0),('Basket_A',5.6,-2.8,0),('Bucket_Real',5.0,-2.9,0)):prop(m,n,x,y,.53,r)
    age(m,.09,(0,.5),s=.15);return done(m)
def cottage_stone(o=False):
    m=new('Cottage_Stone'+('_Open' if o else ''),10);W,D=6.8,4.8;foot(m,W,D,.3)
    import contextlib
    with(hollow(m) if o else contextlib.nullcontext()):block(m,W,D,.3,2.35,'StoneB',dict(f=[D_(-.9,1.0,1.95),W_(1.6,.95,1.0,.9),W_(-2.6,1.0,.7,.8)],b=[W_(0,1,.8,.8)],r=[W_(-.8,1,.7,.8)]));roof(m,W,D,2.65,3.3,'Tile',hip=.4,gab='StoneB')
    chimney(m,-W/2-.34,.3,6.9,.85,.95,'Brick');ivy(m,(W/2+.1,-D/2+.2),(W/2+.1,D/2-.6),2.8,(1,0),571)
    if o:
        floor(m,W-.4,D-.4,.34,'Planks',ceil=False);ties(m,W,D,2.6,1.7);hearth(m,-W/2+.28,.3,.34,-90,1.5,1.15,up=2.9)
        for n,x,y,r in(('Table_Old',.6,.1,90),('Chair_Old',.6,1.0,180),('Chair_Old',1.9,.1,90),('Bed_Set',2.4,1.1,0),('Chest',2.7,-1.9,0),('Shelf_Small',.9,2.0,0),('Cauldron',-2.4,.3,0),('Barrel_Real',-3.0,2.0,0),('Basket_B',-2.0,-2.0,0)):prop(m,n,x,y,.35,r)
        prop(m,'Candle_A',.4,.1,1.36);prop(m,'Bowl_A',1.0,.0,1.36)
    age(m,.06,(-.4,0));return done(m) if o else m.build()
def cottage_stone_open():return cottage_stone(True)
def cottage_timber(o=False):
    import contextlib
    m=new('Cottage_Timber'+('_Open' if o else ''),11);W,D=7.2,5.2;foot(m,W,D,.45)
    with(hollow(m) if o else contextlib.nullcontext()):block(m,W,D,.45,2.4,'Plaster',dict(f=[D_(1.3,1.0,2.0),W_(-1.0,.9,1.1,.95),W_(-2.75,.9,.7,.95)],b=[W_(-.8,.9,.9,.9),W_(1.6,.9,.9,.9)],l=[W_(.2,.9,.9,.9)]),step=1.0);roof(m,W,D,2.85,3.6,'Tile',gwin=[W_(0,.4,.8,.85)],sag=.2)
    chimney(m,W/2+.36,.4,7.5,mat='Brick');dormer(m,-.9,-D/2+.15,3.5,1.45,1.1,2.5,.85,'Tile')
    with at(m,-W/2-.95,.4,-90):
        mono(m,3.6,1.8,2.7,1.8,'Tile');wall(m,(-1.8,-.9),(1.8,-.9),-.4,1.85,'Planks',[D_(-.7,.85,1.6,step=0,mat='Planks')],dp=.06)
        for s in(-1,1):a,b=((-1.8,.9),(-1.8,-.9)) if s<0 else ((1.8,-.9),(1.8,.9));wall(m,a,b,-.4,0,'Planks',top=(lambda q:2.65-.85*q/1.8) if s<0 else (lambda q:1.8+.85*q/1.8))
    
    if o:
        floor(m,W-.4,D-.4,.49,'Planks',ceil=False);floor(m,W-.3,D-.3,2.84);ties(m,W,D,2.68,1.8);hearth(m,W/2-.26,.4,.49,90,1.5,1.2,'Brick',up=2.3)
        for n,x,y,r in(('Table_Kitchen',-1.0,-.2,0),('Chair_Old',-1.0,.9,180),('Chair_Old',-2.5,-.2,-90),('Bed_Set',-2.5,1.3,90),('Chest',.6,2.1,0),('Shelf_Big',-.6,2.1,0),('Cauldron',2.4,.4,0),('Sack_A',3.0,-1.9,0),('Basket_A',2.4,-2.1,0)):prop(m,n,x,y,.50,r)
        prop(m,'Candle_B',-1.0,-.2,1.69);prop(m,'Jug_B',-.5,-.1,1.69)
    age(m,.08,(1.1,.4));return done(m) if o else m.build()
def cottage_timber_open():return cottage_timber(True)
def tall():
    m=new('Tall_House',12);W,D=5.4,6.6;foot(m,W,D,.4);
    with hollow(m):block(m,W,D,.4,2.7,'Stone',dict(f=[D_(1.3,1.05,2.1),W_(-1.0,.85,1.6,1.2,shut=False)],b=[W_(0,1,.9,1)],l=[W_(.5,1,.9,1)]))
    z=3.3;jetty(m,W,D,z,.4,(-2.45,-1.45,-1.3,2.2));[bracket(m,x,-D/2,3.15,.4) for x in(-2.5,.35,2.5)];d1=D+.8;floor(m,W-.4,D-.4,.44,'Planks',ceil=False);floor(m,W-.3,d1-.3,3.34,'Planks',(-2.45,-1.45,-1.3,2.2));floor(m,W-.3,d1+.4,5.84,'Planks',(1.45,2.45,-1.6,1.4));floor(m,W-.3,d1+.4,7.9)
    with at(m,0,0,0,.4):stairs(m,-1.95,-1.3,.9,14,.21,.25,(0,1),solid=False,rail=0)
    with at(m,0,0,0,3.3):stairs(m,1.95,1.4,.9,12,.212,.25,(0,-1),solid=False,rail=0)
    rail(m,(-1.45,-1.3),(-1.45,2.2),3.34);rail(m,(1.45,-1.6),(1.45,1.4),5.84);rail(m,(1.45,1.4),(2.45,1.4),5.84);rail(m,(-2.45,-1.3),(-1.45,-1.3),3.34);hearth(m,W/2-.26,1.4,.44,90,1.5,1.2,'Brick',up=2.6)
    with hollow(m):block(m,W,d1,z,2.3,'PlasterB',dict(f=[W_(-1.25,.7,1.2,1.1),W_(1.25,.7,1.2,1.1)],b=[W_(0,.7,1,1)]),step=.9)
    z=5.8;jetty(m,W,d1,z,.35,(1.45,2.45,-1.6,1.4));[bracket(m,x,-d1/2,5.65,.35) for x in(-2.5,0,2.5)];d2=d1+.7;
    with hollow(m):block(m,W,d2,z,2.1,'PlasterB',dict(f=[W_(-1.25,.6,1.1,1.0,box=1),W_(1.25,.6,1.1,1.0)],b=[W_(0,.6,1,1)]),step=.9,X=True)
    with at(m,0,0,90):roof(m,d2,W,7.9,4.1,'TileOld',gab='PlasterB',gwin=[W_(0,.7,.9,1.0)],oh=.4,og=.5)
    chimney(m,W/2+.3,1.4,11.6,.8,.8,'Brick',zb=3);sign(m,.2,-D/2-.45 if 0 else -D/2-.05,2.95);
    for n,x,y,z,r in(('Table_Old',.9,-.6,.45,0),('Chair_Old',.9,.5,.45,180),('Chair_Old',-.1,-.8,.45,-90),('Shelf_Big',.6,2.8,.45,0),('Barrel_Real',-2.1,2.8,.45,0),('Crate_Real',2.0,-2.6,.45,90),('Work_Table',-.6,-2.7,3.35,0),('Chair_Old',-.6,-1.6,3.35,0),('Shelf_Small',.6,3.1,3.35,0),('Chest',-.4,3.1,3.35,0),('Basket_A',-2.1,-2.9,3.35,0),('Bed_Set',-1.6,2.3,5.85,0),('Bed_Set',-1.5,-1.6,5.85,0),('Chest',.5,3.2,5.85,0),('Stool_Side',-.4,3.2,5.85,0)):prop(m,n,x,y,z,r)
    prop(m,'Candle_A',.9,-.7,1.46);prop(m,'Candle_B',-.2,-2.7,4.32);prop(m,'Jug_A',.8,-.2,1.46);age(m,.08,(-1.1,-.5));return done(m)
def row():
    m=new('Row_Houses',13);W,D=14.4,5.2;foot(m,W,D,.3);x=-W/2
    for i,(w,h,mt,rm) in enumerate(((4.6,2.6,'Plaster','Tile'),(5.0,2.4,'Brick','Tile'),(4.8,2.8,'PlasterC','TileOld'))):
        with at(m,x+w/2,0):
            f=[D_(-1.2 if i!=1 else 1.4,1.0,2.0),W_(.9 if i!=1 else -.9,.9,1.2,1.0)];block(m,w,D,.3,h,mt,dict(f=f,b=[W_(0,1,.9,.9)]),step=1.0);roof(m,w+.02,D,.3+h,3.2+.25*(i%2),rm,gab=mt,og=.12 if i==1 else .22,sag=.06,gfrm=i!=1)
            if i!=1:dormer(m,.6,-D/2+.5,.3+h+.35,1.3,1.05,2.2,.7,'Tile',mt)
        x+=w
    for c in(-W/2+4.6,-W/2+9.6):chimney(m,c,.7,7.6,.8,.8,mat='Brick',base=1,zb=5.0)
    ivy(m,(-W/2+9.8,-D/2-.12),(-W/2+11,-D/2-.12),3,(0,-1),581);age(m,.07);return m.build()
def boathouse():
    m=new('Net_Loft',14);W,D=7.6,5.4;z=1.1
    for x in(-3.7,-1.25,1.25,3.7):
        for y in(-2.6,0,2.6):m.tube([(x,y,-3.2),(x,y,z)],[.19,.16],'Board',n=9,wob=.12,vs=(1.1,1.8))
    for i in range(42):m.box((0,-3.9+7.8*(i+.5)/42,z+.04),(W+1.6,.17,.06),'Board',ch=.008,jit=.006,along=0)
    for x in(-3.7,0,3.7):m.beam((x,-3.9,z-.1),(x,3.9,z-.1),.2,.22,'Beam')
    ou=0
    for s,(a,b) in sides(W,D).items():
        O=dict(f=[W_(-1.4,0,2.4,2.2,'dark',dp=.5),W_(1.9,.9,.9,.8,shut=True)],b=[W_(0,1,.8,.7)]).get(s,[]);wall(m,a,b,z+.07,z+2.6,'PlanksGrey',O,dp=.08,ou=ou);ou+=3.3
        for q in(a,b):m.beam((*q,z),(*q,z+2.6),.2,.2,'Beam')
    roof(m,W,D,z+2.6,2.7,'Shingle',gab='PlanksGrey',gfrm=False,og=.6,sag=.14,gwin=[dict(W_(0,.3,1.0,1.1,'d'),mat='Planks')])
    for sd in(-1,1):
        for y in(-3.8,-1.3,1.3,3.8):m.beam((sd*4.5,y,z-.1),(sd*4.5,y,z+1.0),.10,.10,'Beam')
        m.beam((sd*4.5,-3.9,z+.95),(sd*4.5,3.9,z+.95),.09,.08,'Beam')
    stairs(m,-1.4,-5.5,1.4,5,.23,.32,(0,1),solid=False,rail=0);m.tube([(2.9,-2.8,2.9),(2.9,-3.7,3.0),(3.0,-3.75,1.7)],.02,'Rope',n=5,vs=(.1,.25));age(m,.06,(.6,0));return m.build()
def ruin():
    m=new('Ruined_Cottage',15);W,D=7.6,5.4;sd=R.random()*40;ou=0
    for s,(a,b) in sides(W,D).items():
        a,b=V(a),V(b);l=(b-a).length;d=(b-a)/l;n=V((d.y,-d.x));S=[l*i/(int(l/.28)) for i in range(int(l/.28)+1)];base=dict(f=1.1,r=3.6,b=2.3,l=1.4)[s]
        h=lambda x:max(.25,base+1.6*noise.noise(V((x*.5+ou*.3,sd,0)))+.5*noise.noise(V((x*2+ou,sd,3)))-(1.6 if s=='f' and abs(x-l/2)<.7 else 0)+(1.8*max(0,1-abs(x-l/2)/1.8) if s=='r' else 0))
        for o,w in((.28,1),(-.28,-1)):sharedgrid(m,[[V((*(a+d*x+n*(o+.03*noise.noise(V((x,i,sd))))),-.5+(h(x)+.5)*i/8)) for x in S] for i in range(9)],[[((x+ou)/2.2,(-.5+(h(x)+.5)*i/8)/2.2) for x in S] for i in range(9)],lambda i,j:True,'StoneOld',True,V((n.x,n.y,0))*w)
        sharedgrid(m,[[V((*(a+d*x+n*o),h(x))) for x in S] for o in(-.28,.28)],[[((x+ou)/2.2,o) for x in S] for o in(0,.25)],lambda i,j:True,'StoneOld',False,V((0,0,1)))
        for e,xx in((-1,0),(1,l)):p,q=a+d*xx+n*.28,a+d*xx-n*.28;sharedgrid(m,[[V((*p.xy,z)),V((*q.xy,z))] for z in(-.5,h(xx))],[[(0,z/2.2),(.25,z/2.2)] for z in(-.5,h(xx))],lambda i,j:True,'StoneOld',False,V((d.x*e,d.y*e,0)))
        ou+=l
    for i in range(90):
        a=R.random()*6.28;r=abs(R.gauss(0,1.8));x,y=R.choice([(-3,-2),(3,-2.4),(-3.6,1),(0,-3)]);q=R.uniform(.12,.38);m.box((x+r*math.cos(a),y+r*.6*math.sin(a),q*.25),(q*1.5,q*1.1,q),'StoneOld',Rz(R.random()*3)@Rx(R.uniform(-.4,.4)),ch=.05,jit=.04)
    for p,q in(((3.6,-2.2,3.2),(-1.5,1.0,.2)),((2.8,2.4,2.4),(-2.6,.4,.5)),((-3.4,2.5,1.9),(1.2,-1.8,.15))):m.beam(p,q,.2,.22,'Beam',jit=.03)
    ivy(m,(W/2+.36,-D/2),(W/2+.36,D/2),4.4,(1,0),591,10);ivy(m,(W/2,D/2+.36),(-W/2,D/2+.36),2.2,(0,1),592,8);return m.build()
def gate():
    m=new('Village_Gate',16);w=3.6;z=4.2
    for s in(-1,1):
        x=s*(w/2+1.2)
        with at(m,x,0):block(m,2.4,3.2,0,5.0,'Stone',below=.7);m.box((s*-.1,0,5.08),(2.85,3.45,.2),'Block',ch=.05)
    m.box((0,0,5.06),(3.9,3.1,.34),'Block',ch=.03,along=0)
    for y_ in(-1.42,1.42):m.beam((-3.1,y_,5.26),(3.1,y_,5.26),.26,.20,'Beam')
    m.box((0,0,5.25),(6.0,2.75,.2),'Board',ch=.01,along=0)
    N=12
    for e in(-1.35,1.35): # arch ring
        for i in range(N):a=math.pi*(i+.5)/N;r=w/2+.22;m.box((r*math.cos(a),e,2.6+r*math.sin(a)),(.48,.6,.50),'Block',Ry(-a),ch=.04,jit=.015)
    S=[-w/2+w*i/16 for i in range(17)];ar=lambda x:2.6+math.sqrt(max(0,(w/2)**2-x*x))
    for e,n in((-1.5,-1),(1.5,1)):sharedgrid(m,[[V((x,e,ar(x)+(5.0-ar(x))*t/3)) for x in S] for t in range(4)],[[(x/2.6,(ar(x)+(5-ar(x))*t/3)/2.6) for x in S] for t in range(4)],lambda i,j:True,'Stone',False,V((0,n,0)))
    sharedgrid(m,[[V((x,e,ar(x))) for x in S] for e in(-1.5,0,1.5)],[[(x/2,e/2) for x in S] for e in(-1.5,0,1.5)],lambda i,j:True,'StoneB',True,V((0,0,-1)))
    with at(m,0,0,0,0):
        block(m,w+2.2,2.6,5.28,2.0,'Plaster',dict(f=[W_(0,.6,1.1,.95)],b=[W_(0,.6,1.1,.95)]),step=.9);roof(m,w+2.2,2.6,7.28,2.2,'Tile',gwin=())
    for s in(-1,1):
        M=Rz(s*1.25)
        for i in range(8):m.box(V((s*w/2,.9,0))+M@V((-s*1.75*(i+.5)/8,0,1.75)),(.21,.07,3.3),'Door',M,ch=.01,along=2)
    age(m,.04);return m.build()
def granary():
    m=new('Granary',17);W,D=5,4.2;z=.95
    for x in(-2.1,0,2.1):
        for y in(-1.7,1.7):m.tube([(x,y,-2.2),(x,y,-.3),(x,y,.6)],[.34,.27,.16],'Block',n=9);m.tube([(x,y,.6),(x,y,.72),(x,y,.84)],[.2,.40,.30],'Block',n=12)
    for y in(-1.7,1.7):m.beam((-2.6,y,z),(2.6,y,z),.2,.24,'Beam')
    for i in range(22):m.box((-2.6+5.2*(i+.5)/22,0,z+.15),(.22,4.3,.05),'Board',along=1)
    block(m,W,D,z+.18,2.2,'Planks',dict(f=[D_(0,1,1.8,mat='Planks',step=0)]),step=1.2,brace=True);roof(m,W,D,z+2.38,2.7,'Tile',gab='Planks',hip=.36);stairs(m,0,-D/2-1.35,1.0,4,.27,.3,(0,1),solid=False,rail=0);age(m,.05,(.8,0));return m.build()
def shed():
    m=new('Garden_Shed',18);W,D=2.8,2.2
    for s,(a,b) in sides(W,D).items():
        O=[D_(.3,.85,1.75,mat='PlanksGrey',step=0)] if s=='f' else []
        if s in 'fb':wall(m,a,b,-.1,1.95 if s=='f' else 2.55,'PlanksGrey',O,dp=.06)
        else:wall(m,a,b,-.1,0,'PlanksGrey',top=(lambda q:1.95+.6*q/D) if s=='r' else (lambda q:2.55-.6*q/D))
        for q in(a,):m.beam((*q,-.2),(*q,1.95 if q[1]<0 else 2.5),.13,.13,'Beam')
    mono(m,W,D,2.62,1.98,'TileOld');age(m,.06,(2,1),s=.4);return m.build()
ALL=[inn,bakery,smithy,chapel,mill,post,pell,ashgrove,barn,cottage_stone,cottage_stone_open,cottage_timber,cottage_timber_open,tall,row,boathouse,ruin,gate,granary,shed]
