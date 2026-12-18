from bld import *
def boardwalk():
    m=new('Boardwalk',61)
    for x in(-.7,.7):
        for y in(-1.2,1.2):m.tube([(x,y,-2),(x,y,-.06)],[.1,.085],'Board',n=8,wob=.1,vs=(1.1,1.8))
        m.beam((x*.85,-1.55,-.1),(x*.85,1.55,-.1),.13,.15,'Beam')
    for i in range(14):
        if i==9:continue
        m.box((R.uniform(-.05,.05),-1.5+3*(i+.5)/14,0),(1.75+R.uniform(-.14,.1),.195,.05),'PlanksGrey' if R.random()<.5 else 'Board',Rz(R.uniform(-.03,.03))@Rx(R.uniform(-.02,.02)),ch=.008,jit=.006,along=0)
    return m.build()
def field_wall():
    m=new('Field_Wall',62);L=3.0
    for z,w in((-.35,.62),(.0,.60),(.22,.54),(.43,.49),(.63,.44)):
        x=-L/2
        while x<L/2-.1:l=min(R.uniform(.28,.62),L/2-x);m.box((x+l/2,R.uniform(-.02,.02),z+.1),(l-.012,w,.22 if z>-.3 else .4),'Block',ch=.045,jit=.035,along=0);x+=l
    x=-L/2
    while x<L/2-.06:l=R.uniform(.13,.22);m.box((x+l/2,0,.92),(l-.01,.46,.26),'Block',Ry(R.uniform(-.2,.25)),ch=.04,jit=.03,along=2);x+=l
    return m.build()
def steps():
    m=new('Stone_Steps',63)
    for i in range(6):
        y=-.5+i*.42;x=-1.15
        while x<1.1:l=min(R.uniform(.6,1.1),1.15-x);m.box((x+l/2,y,i*.17-.12),(l-.015,.52,.28),'Block',ch=.04,jit=.02,along=0);x+=l
    for s in(-1,1):
        for i in range(6):m.box((s*1.35,-.5+i*.42,i*.17),(.36,.46,.5),'Block',ch=.05,jit=.03,along=2)
    return m.build()
def stone_bridge():
    m=new('Stone_Bridge',64);L=11;w=3.4;deck=lambda y:1.15*(1-(y/(L/2))**2)+.12;S=[-L/2+L*i/36 for i in range(37)];A=2.9;ar=lambda y:-1.5+math.sqrt(max(0,A*A-y*y))*.78 if abs(y)<A else -3.2
    for s in(-1,1):
        x=s*w/2;top=lambda y:deck(y)+.75;lo=lambda y:min(ar(y),deck(y)-.35)
        sharedgrid(m,[[V((x+s*.03*noise.noise(V((y,t,s))),y,lo(y)+(top(y)-lo(y))*t/6)) for y in S] for t in range(7)],[[(y/2.6,(lo(y)+(top(y)-lo(y))*t/6)/2.6) for y in S] for t in range(7)],lambda i,j:True,'Stone',True,V((s,0,0)))
        sharedgrid(m,[[V((x-s*.42,y,deck(y)-.1+(.85)*t)) for y in S] for t in(0,1)],[[(y/2.6,t/3) for y in S] for t in(0,1)],lambda i,j:True,'Stone',True,V((-s,0,0)))
        y=-L/2
        while y<L/2-.1:
            l=min(R.uniform(.45,.75),L/2-y);c=y+l/2;M=Rx(math.atan2(deck(c+.1)-deck(c-.1),.2));m.box((x-s*.21,c,deck(c)+.80),(.58,l-.012,.16),'Block',M,ch=.035,jit=.018,along=1);y+=l
        for e in(-1,1):m.box((x-s*.21,e*(L/2+.1),.25),(.66,.62,1.9),'Stone',ch=.04,along=2);m.box((x-s*.21,e*(L/2+.1),1.27),(.78,.74,.16),'Block',ch=.04,along=0)
        for i in range(13):
            a=math.pi*(i+.5)/13;yy=A*math.cos(a);zz=-1.5+A*.78*math.sin(a);m.box((x+s*.05,yy*1.05,zz+.16),(.22,.52,.44),'Block',Rx(a-math.pi/2),ch=.035,jit=.012,along=2)
    sharedgrid(m,[[V((x,y,ar(y))) for y in S] for x in(-w/2,0,w/2)],[[(y/2.4,x/2.4) for y in S] for x in(-w/2,0,w/2)],lambda i,j:abs(S[j]+S[j+1])/2<A,'StoneB',True,V((0,0,-1)))
    X=[-w/2+.42+(w-.84)*i/6 for i in range(7)];sharedgrid(m,[[V((x,y,deck(y)+.02*noise.noise(V((x*2,y*2,0))))) for y in S] for x in X],[[(x/2.6,y/2.6) for y in S] for x in X],lambda i,j:True,'Cobble',True,V((0,0,1)))
    ivy(m,(w/2+.1,-5),(w/2+.1,-2.6),1.6,(1,0),601,6,z0=-1);return m.build()
def timber_bridge():
    m=new('Timber_Bridge',65);L=30;w=3.0
    for i in range(11):
        y=-L/2+L*i/10
        for x in(-1.35,1.35):m.tube([(x*1.25,y,-5),(x,y,-.2),(x,y,1.15)],[.2,.17,.14],'Board',n=9,wob=.1,vs=(1.1,1.8))
        m.beam((-1.75,y,-.28),(1.75,y,-.28),.22,.26,'Beam');m.beam((-1.6,y+.05,-2.6),(1.5,y+.05,-.5),.12,.14,'Beam')
    for x in(-1.1,0,1.1):m.beam((x,-L/2-.5,-.1),(x,L/2+.5,-.1),.18,.18,'Beam')
    n=int(L/.225)
    for i in range(n):
        y=-L/2+L*(i+.5)/n
        if i in(58,59,60,83):continue
        m.box((R.uniform(-.04,.04),y,.03),(w+R.uniform(-.1,.14),.205,.07),'Board' if R.random()<.65 else 'PlanksGrey',Rz(R.uniform(-.015,.015)),ch=.01,jit=.008,along=0)
    for x in(-1.35,1.35):
        for i in range(10):
            if (x>0)and i==5:continue
            y0,y1=-L/2+L*i/10,-L/2+L*(i+1)/10
            for z in(.55,1.05):m.beam((x,y0-.05,z),(x,y1+.05,z+R.uniform(-.03,.03)),.08,.11,'Beam')
    m.beam((1.35,.0,1.0),(1.9,2.3,-1.0),.08,.11,'Beam');return m.build()
def signpost():
    m=new('Signpost',66);m.tube([(0,0,-.5),(.03,0,2.5)],[.085,.07],'Board',n=8,wob=.1,vs=(1.1,1.8))
    for z,a,l in((2.15,.3,.85),(1.85,2.6,.75),(1.55,-1.0,.7)):M=Rz(a);m.box(V((0,0,z))+M@V((l*.45,0,0)),(l,.035,.17),'Board',M,ch=.01,along=0)
    return m.build()
def jars():
    return None
def fence():
    # one span: a post at the left end, two rails that reach exactly the next post
    m=new('Fence',67);m.tube([(-1.5,0,-.55),(-1.49,.01,1.10)],[.075,.06],'Board',n=8,wob=.1,vs=(1.1,1.8));m.tube([(0,.0,-.45),(.01,0,.98)],[.055,.045],'Board',n=7,wob=.1,vs=(1.1,1.8))
    for z in(.40,.84):m.tube([(-1.55,.05,z),(-.5,.065,z+.02),(.5,.065,z-.02),(1.55,.05,z)],[.047,.045,.045,.043],'Board',n=7,wob=.06,vs=(1.1,1.8))
    return m.build()
def fence_post():
    m=new('Fence_Post',68);m.tube([(0,0,-.55),(.01,0,1.14)],[.085,.07],'Board',n=8,wob=.1,vs=(1.1,1.8));return m.build()
def wall_end():
    m=new('Field_Wall_End',69)
    for z,w in((-.45,.78),(-.05,.76),(.25,.74),(.52,.72),(.78,.70)):m.box((0,0,z+.12),(w,w,.29),'Block',Rz(R.uniform(-.05,.05)),ch=.05,jit=.03)
    m.box((0,0,1.06),(.82,.82,.16),'Block',ch=.05,jit=.02);return m.build()
def village_wall():
    m=new('Village_Wall',70);L=4.0;t=.5;X=[-L/2+L*i/10 for i in range(11)];ZZ=[-2.6,-1.2,0,.5,1.1,1.7,2.3,2.9,3.5];sd=3.7
    for n in(-1,1):
        o=lambda x,z:n*(t+(.12*max(0,1-max(z,0)/1.1))+.03*noise.noise(V((x*1.3+sd,z*1.3,n)))*min(1,(L/2-abs(x))/.4))
        sharedgrid(m,[[V((x,o(x,z),z)) for x in X] for z in ZZ],[[((x+L/2)/2.667,z/2.667) for x in X] for z in ZZ],lambda i,j:True,'Stone',True,V((0,n,0)))
    x=-L/2
    for i in range(6):l=L/6;m.box((x+l/2,0,3.56),(l-.012,1.28,.16),'Block',ch=.035,jit=.015,along=0);x+=l
    for i in range(2): # low battlements on the outer edge
        c=-1+2*i;m.box((c,-.40,3.98),(1.12,.42,.72),'Stone',ch=.04,along=2);m.box((c,-.40,4.39),(1.24,.56,.13),'Block',ch=.035,along=0)
    return m.build()
def wall_pier():
    m=new('Village_Wall_Pier',71);m.box((0,0,1.0),(1.15,1.55,7.2),'Stone',ch=.05,jit=.02,along=2);m.box((0,0,4.68),(1.36,1.76,.18),'Block',ch=.04);m.box((0,0,4.86),(1.0,1.4,.2),'Block',ch=.08);return m.build()
def wall_tower():
    from bld import block,roof,wall
    m=new('Village_Wall_Tower',72);W=5.0
    wall(m,(-W/2,-W/2),(W/2,-W/2),-2.6,5.6,'Stone',[dict(s=0,z=5.4,w=.32,h=1.2,t='dark')]) if 0 else None
    for a,b in(((-W/2,-W/2),(W/2,-W/2)),((W/2,-W/2),(W/2,W/2)),((W/2,W/2),(-W/2,W/2)),((-W/2,W/2),(-W/2,-W/2))):wall(m,a,b,-2.6,5.6,'Stone')
    m.box((0,0,5.68),(W+.35,W+.35,.2),'Block',ch=.05)
    for s in(-1,1):m.beam((-W/2-.35,s*W/2,5.88),(W/2+.35,s*W/2,5.88),.24,.22,'Beam')
    block(m,W+.3,W+.3,5.95,1.9,'Planks',dict(f=[W_(0,.75,1.0,.7,shut=False)],b=[W_(0,.75,1.0,.7,shut=False)],l=[W_(0,.75,1.0,.7,shut=False)],r=[W_(0,.75,1.0,.7,shut=False)]),step=1.2,brace=True)
    roof(m,W+.3,W+.3,7.85,3.0,'Tile',gab='Planks',hip=.42)
    for a,b in((-1,0),(1,0),(0,-1),(0,1)):m.box((a*(W/2+.02),b*(W/2+.02),3.1),(.26 if b else .06,.26 if a else .06,1.1),'Dark',ch=.005)
    return m.build()
def water_gate():
    # the wall steps over the stream: 12 m long, with a low arch and iron bars
    m=new('Village_Wall_Water',73);L=12.;hw=4.2;t=.62;S=[-L/2+L*i/48 for i in range(49)];ar=lambda x:-.55+2.5*math.sqrt(max(0,1-(x/hw)**2)) if abs(x)<hw else -3.4;top=3.5
    for n in(-1,1):sharedgrid(m,[[V((x,n*t,ar(x)+(top-ar(x))*k/6)) for x in S] for k in range(7)],[[(x/2.6,(ar(x)+(top-ar(x))*k/6)/2.6) for x in S] for k in range(7)],lambda i,j:True,'Stone',False,V((0,n,0)))
    sharedgrid(m,[[V((x,y,ar(x))) for x in S] for y in(-t,t)],[[(x/2.4,y/2.4) for x in S] for y in(-t,t)],lambda i,j:abs(S[j]+S[j+1])/2<hw,'StoneB',True,V((0,0,-1)))
    for s in(-1,1):m.box((s*(hw+.02),0,-1.9),(.12,2*t+.05,3.0),'StoneB',ch=.02,along=2)
    for n in(-1,1):
        for i in range(15):a=math.pi*(i+.5)/15;x=(hw+.2)*math.cos(a);z=-.55+2.72*math.sin(a);m.box((x,n*(t+.03),z),(.5,.2,.62),'Block',Ry(math.pi/2-math.atan2(2.72*math.sin(a),(hw+.2)*math.cos(a))),ch=.03,jit=.01)
    for i in range(15):l=L/15;m.box((-L/2+l*(i+.5),0,3.56),(l-.012,2*t+.28,.16),'Block',ch=.035,jit=.012,along=0)
    for i in range(6):c=-5+2*i;m.box((c,-t+.1,3.98),(1.12,.42,.72),'Stone',ch=.04,along=2);m.box((c,-t+.1,4.39),(1.24,.56,.13),'Block',ch=.035,along=0)
    for i in range(17):x=-hw+.25+(2*hw-.5)*i/16;m.tube([(x,0,-2.6),(x,0,ar(x)+.05)],.028,'Iron',n=5)
    for z in(-.3,.7):w_=hw*math.sqrt(max(0,1-((z+.55)/2.5)**2));m.tube([(-w_,0,z),(w_,0,z)],.03,'Iron',n=5)
    return m.build()
ALL=[fence,fence_post,wall_end,village_wall,wall_pier,wall_tower,water_gate,boardwalk,field_wall,steps,stone_bridge,timber_bridge,signpost]
