"""big painted strongholds, seen from the side and a little from above"""
import math,random,cairocffi as C
INK=(.16,.11,.07);KV=.55
class Kit:
    def __init__(s,c,x,y,seed=1):s.c=c;s.x=x;s.y=y;s.R=random.Random(seed)
    def P(s,u,v,h=0):return (s.x+u,s.y+v*KV-h)
    def col(s,k,a=1.):s.c.set_source_rgba(*k,a)
    def poly(s,pts,k,a=1.,line=1.0,lk=INK):
        c=s.c;c.new_path();[c.line_to(*p) for p in pts];c.close_path();s.col(k,a);c.fill_preserve();c.set_line_width(line);s.col(lk,.9);c.stroke()
    def grad(s,pts,x0,y0,x1,y1,stops,line=1.4):
        c=s.c;c.new_path();[c.line_to(*p) for p in pts];c.close_path();g=C.LinearGradient(x0,y0,x1,y1)
        for o,k,a in stops:g.add_color_stop_rgba(o,*k,a)
        c.set_source(g);c.fill_preserve();c.set_line_width(line);s.col(INK,.9);c.stroke()
    def sh(s,k,f):return tuple(max(0,min(1,v*f)) for v in k)
    def windows(s,a,b,h0,h1,v,n,lit=False):
        for i in range(n):
            u=a+(b-a)*(i+.5)/n
            for hh in [h0+(h1-h0)*f for f in((.3,.7) if h1-h0>40 else (.45,))]:
                x,y=s.P(u,v,hh);s.c.rectangle(x-1.8,y-3.5,3.6,6);s.col((.95,.72,.30) if lit and s.R.random()<.6 else (.12,.09,.07));s.c.fill()
    def box(s,u,v,w,d,h,wall,roof,rh=None,flat=False,merlon=None,win=True,lit=False):
        FL0,FR0,BR0,BL0=s.P(u-w/2,v+d/2),s.P(u+w/2,v+d/2),s.P(u+w/2,v-d/2),s.P(u-w/2,v-d/2)
        FL1,FR1,BR1,BL1=s.P(u-w/2,v+d/2,h),s.P(u+w/2,v+d/2,h),s.P(u+w/2,v-d/2,h),s.P(u-w/2,v-d/2,h)
        s.poly([FR0,BR0,BR1,FR1],s.sh(wall,.72));s.grad([FL0,FR0,FR1,FL1],FL1[0],FL1[1],FR0[0],FR0[1],[(0,wall,1),(1,s.sh(wall,.88),1)])
        if win and h>14:s.windows(u-w/2,u+w/2,0,h,v+d/2,max(1,int(w/14)),lit)
        if flat or rh is None:
            s.poly([FL1,FR1,BR1,BL1],s.sh(wall,.95))
            if merlon:
                for i in range(int(w/7)):
                    a=u-w/2+i*7+1;q=[s.P(a,v+d/2,h),s.P(a+4,v+d/2,h),s.P(a+4,v+d/2,h+5),s.P(a,v+d/2,h+5)];s.poly(q,wall,1,1)
                for i in range(int(d/7)):
                    a=v+d/2-i*7-1;q=[s.P(u+w/2,a,h),s.P(u+w/2,a-4,h),s.P(u+w/2,a-4,h+5),s.P(u+w/2,a,h+5)];s.poly(q,s.sh(wall,.74),1,1)
            return
        Rl,Rr=s.P(u-w/2-2,v,h+rh),s.P(u+w/2+2,v,h+rh);e=lambda p,dx,dy:(p[0]+dx,p[1]+dy)
        s.poly([e(BL1,-2,0),e(BR1,2,0),Rr,Rl],s.sh(roof,.62));s.poly([FR1,BR1,Rr],s.sh(wall,.8))
        s.grad([e(FL1,-2,2),e(FR1,2,2),Rr,Rl],Rl[0],Rl[1],FL1[0],FL1[1],[(0,s.sh(roof,1.12),1),(1,s.sh(roof,.9),1)])
        for i in range(1,int(w/6)):x0=u-w/2+i*6;s.c.new_path();s.c.move_to(*s.P(x0,v+d/2,h));s.c.line_to(*s.P(x0,v,h+rh));s.col(INK,.18);s.c.set_line_width(.8);s.c.stroke()
    def tower(s,u,v,r,h,wall,roof=None,ch=2.2,merl=False,flag=None,lit=False):
        c=s.c;x,yb=s.P(u,v);yt=yb-h;e=r*KV
        c.new_path();c.move_to(x-r,yt);c.line_to(x-r,yb);c.save();c.translate(x,yb);c.scale(1,KV);c.arc_negative(0,0,r,math.pi,0);c.restore();c.line_to(x+r,yt);c.close_path()
        g=C.LinearGradient(x-r,0,x+r,0);g.add_color_stop_rgba(0,*s.sh(wall,1.05),1);g.add_color_stop_rgba(.45,*wall,1);g.add_color_stop_rgba(1,*s.sh(wall,.6),1);c.set_source(g);c.fill_preserve();c.set_line_width(1.5);s.col(INK,.9);c.stroke()
        for f in(.35,.68):
            if h>30:c.rectangle(x-1.6,yb-h*f-4,3.2,7);s.col((.95,.72,.30) if lit else (.10,.08,.06));c.fill()
        if roof:
            c.new_path();c.move_to(x-r*1.18,yt);c.line_to(x,yt-r*ch*2);c.line_to(x+r*1.18,yt);c.save();c.translate(x,yt);c.scale(1,KV);c.arc(0,0,r*1.18,0,math.pi);c.restore();c.close_path()
            g=C.LinearGradient(x-r,0,x+r,0);g.add_color_stop_rgba(0,*s.sh(roof,1.15),1);g.add_color_stop_rgba(.5,*roof,1);g.add_color_stop_rgba(1,*s.sh(roof,.55),1);c.set_source(g);c.fill_preserve();s.col(INK,.9);c.set_line_width(1.5);c.stroke();top=yt-r*ch*2
        else:
            c.new_path();c.save();c.translate(x,yt);c.scale(1,KV);c.arc(0,0,r*1.1,0,6.3);c.restore();s.col(s.sh(wall,.85));c.fill_preserve();s.col(INK,.9);c.set_line_width(1.4);c.stroke()
            for i in range(5):a=math.pi*(i+.5)/5;mx=x-math.cos(a)*r*.95;my=yt+math.sin(a)*e*.95;c.rectangle(mx-2.4,my-6,4.8,6);s.col(s.sh(wall,1-.3*i/5));c.fill_preserve();s.col(INK,.8);c.set_line_width(1);c.stroke()
            top=yt-6
        if flag:c.new_path();c.move_to(x,top);c.line_to(x,top-18);s.col(INK);c.set_line_width(1.4);c.stroke();c.new_path();c.move_to(x,top-18);c.line_to(x+13,top-14);c.line_to(x,top-10);c.close_path();s.col(flag);c.fill_preserve();s.col(INK,.8);c.set_line_width(1);c.stroke()
    def ring(s,rx,ry,h,wall,half,ntow=10,troof=None,tr=9,th=None,gate=math.pi/2,flag=None):
        c=s.c;N=72;th=th or h+16;pts=[(rx*math.cos(2*math.pi*i/N),ry*math.sin(2*math.pi*i/N)) for i in range(N+1)]
        for i in range(N):
            a,b=pts[i],pts[i+1];t=2*math.pi*(i+.5)/N
            if (math.sin(t)>=0)!=(half=='front'):continue
            if abs((t-gate+math.pi)%(2*math.pi)-math.pi)<.16:continue
            f=.72+.3*max(0,math.sin(t))-.18*max(0,math.cos(t))
            s.poly([s.P(*a),s.P(*b),s.P(*b,h),s.P(*a,h)],s.sh(wall,f),1,1.1)
            if i%1==0:m=((a[0]+b[0])/2,(a[1]+b[1])/2);w_=[s.P(m[0]-1.8,m[1],h),s.P(m[0]+1.8,m[1],h),s.P(m[0]+1.8,m[1],h+5),s.P(m[0]-1.8,m[1],h+5)];s.poly(w_,s.sh(wall,f),1,.8)
        for i in range(ntow):
            t=2*math.pi*i/ntow+.2
            if (math.sin(t)>=0)!=(half=='front') or abs((t-gate+math.pi)%(2*math.pi)-math.pi)<.35:continue
            s.tower(rx*math.cos(t),ry*math.sin(t),tr,th,wall,troof,flag=flag)
        if half=='front':
            gu,gv=rx*math.cos(gate),ry*math.sin(gate);s.tower(gu-17,gv,tr+1,th+8,wall,troof,flag=flag);s.tower(gu+17,gv,tr+1,th+8,wall,troof,flag=flag)
            s.box(gu,gv,26,12,h+8,wall,None,flat=True,merlon=True,win=False);x,y=s.P(gu,gv+6);c.new_path();c.move_to(x-7,y);c.line_to(x-7,y-12);c.arc(x,y-12,7,math.pi,0);c.line_to(x+7,y);c.close_path();s.col((.10,.07,.05));c.fill()
    def mound(s,rx,ry,top,side,hgt=26):
        c=s.c;x,y=s.P(0,0);c.new_path();c.save();c.translate(x,y+hgt*.5);c.scale(1,KV);c.arc(0,0,rx*1.06,0,6.3);c.restore();s.col((0,0,0),.22);c.fill()
        c.new_path();c.save();c.translate(x,y+hgt);c.scale(1,KV);c.arc(0,0,rx,0,math.pi);c.restore();c.line_to(x-rx,y);c.save();c.translate(x,y);c.scale(1,KV);c.arc(0,0,rx,math.pi,0);c.restore();c.close_path()
        g=C.LinearGradient(0,y,0,y+hgt+ry*KV);g.add_color_stop_rgba(0,*side,1);g.add_color_stop_rgba(1,*s.sh(side,.6),1);c.set_source(g);c.fill_preserve();s.col(INK,.85);c.set_line_width(1.8);c.stroke()
        c.new_path();c.save();c.translate(x,y);c.scale(1,KV);c.arc(0,0,rx,0,6.3);c.restore();g=C.RadialGradient(x-rx*.3,y-ry*.2,rx*.1,x,y,rx*1.1);g.add_color_stop_rgba(0,*s.sh(top,1.12),1);g.add_color_stop_rgba(1,*s.sh(top,.82),1);c.set_source(g);c.fill_preserve();s.col(INK,.8);c.set_line_width(1.6);c.stroke()
    def tree(s,u,v,r,k=(.26,.40,.18)):
        c=s.c;x,y=s.P(u,v);c.new_path();c.arc(x,y-r,r,0,6.3);s.col(k);c.fill_preserve();s.col(INK,.85);c.set_line_width(1.1);c.stroke();c.new_path();c.arc(x-r*.3,y-r*1.3,r*.4,0,6.3);s.col((.9,1,.6),.18);c.fill()
    def pine(s,u,v,r,k=(.15,.25,.17)):x,y=s.P(u,v);s.poly([(x-r*.5,y),(x,y-r*2.2),(x+r*.5,y)],k,1,1.1)
    def flame(s,u,v,h,sz=1.):
        c=s.c;x,y=s.P(u,v,h);g=C.RadialGradient(x,y-8*sz,1,x,y-8*sz,38*sz);g.add_color_stop_rgba(0,1,.85,.4,.55);g.add_color_stop_rgba(1,1,.6,.1,0);c.set_source(g);c.arc(x,y-8*sz,38*sz,0,6.3);c.fill()
        for k,f in(((.95,.45,.08),1.),((1,.78,.2),.65),((1,.97,.7),.32)):
            c.new_path();c.move_to(x,y);c.curve_to(x-9*sz*f,y-6*sz*f,x-6*sz*f,y-16*sz*f,x,y-26*sz*f);c.curve_to(x+6*sz*f,y-16*sz*f,x+9*sz*f,y-6*sz*f,x,y);s.col(k);c.fill()
    def path_(s,pts,w=6,k=(.80,.72,.55)):
        c=s.c;c.new_path();[c.line_to(*s.P(*p)) for p in pts];c.set_line_width(w+2.4);s.col(INK,.6);c.stroke_preserve();c.set_line_width(w);s.col(k);c.stroke()
# ------------------------------------------------------------------ the four clans
def dawnblades(c,x,y):
    k=Kit(c,x,y,11);W=(.80,.78,.72);G=(.66,.50,.24);F=(.85,.66,.20)
    k.path_([(0,95),(30,140),(-20,190),(10,250)],7);k.mound(200,140,(.46,.52,.30),(.46,.44,.36),30)
    for u,v in((-190,40),(185,30),(-150,110),(160,100),(-60,150),(80,150)):k.tree(u,v+14,9)
    k.ring(165,115,30,W,'back',12,G,10,flag=F)
    for u,v,w,d,h in((-95,-40,50,30,32),(90,-45,56,30,30),(-100,45,44,28,28),(100,40,44,28,30)):k.box(u,v,w,d,h,W,G,18)
    k.box(0,-10,74,58,78,W,None,flat=True,merlon=True)
    for du,dv in((-37,-29),(37,-29),(-37,29),(37,29)):k.tower(du,-10+dv,10,96,W,G,flag=F if dv<0 else None)
    k.tower(0,-10,16,128,W,None);k.flame(0,-10,134,1.3)
    for u in(-50,50):k.box(u,62,40,24,26,W,G,16)
    k.ring(165,115,30,W,'front',12,G,10,flag=F)
def wardens(c,x,y):
    k=Kit(c,x,y,12);S=(.60,.60,.58);T=(.30,.40,.40);RK=(.54,.52,.48)
    c.new_path();pts=[(-230,60),(-215,-60),(-170,-150),(-120,-200),(-60,-185),(-10,-250),(50,-215),(110,-240),(160,-160),(210,-120),(235,60)]
    k.grad([(x+a,y+b) for a,b in pts],x,y-250,x,y+60,[(0,(.80,.78,.74),1),(.55,RK,1),(1,(.38,.36,.32),1)],2)
    for a,b,cc,d in((-120,-200,-140,-90),(-10,-250,-30,-120),(110,-240,95,-110),(160,-160,150,-60)):c.new_path();c.move_to(x+a,y+b);c.line_to(x+cc,y+d);k.col(INK,.45);c.set_line_width(1.6);c.stroke()
    for a,b in((-200,-40),(185,-30),(-90,-130),(70,-150)):k.pine(a/1,(b+0)/KV/1.0,9)
    c.new_path();c.move_to(x-34,y-10);c.line_to(x-34,y-78);c.arc(x,y-78,34,math.pi,0);c.line_to(x+34,y-10);c.close_path();k.col((.08,.07,.07));c.fill_preserve();k.col(INK);c.set_line_width(3);c.stroke()
    c.new_path();c.move_to(x-44,y-10);c.line_to(x-44,y-80);c.arc(x,y-80,44,math.pi,0);c.line_to(x+44,y-10);k.col((.50,.50,.48));c.set_line_width(9);c.stroke()
    g=C.RadialGradient(x,y-62,1,x,y-62,30);g.add_color_stop_rgba(0,1,.85,.4,.9);g.add_color_stop_rgba(1,1,.7,.2,0);c.set_source(g);c.arc(x,y-62,30,0,6.3);c.fill();c.new_path();c.arc(x,y-62,5,0,6.3);k.col((1,.85,.4));c.fill()
    for u,v,h in((-130,-150,40),(-80,-200,34),(110,-170,38),(150,-120,30)):k.box(u,v,40,22,h,S,T,15)
    for u in(-78,78):k.box(u,30,40,40,150,S,None,flat=True,merlon=True);k.tower(u,30,10,170,S,None,flag=T)
    k.box(0,70,240,14,34,S,None,flat=True,merlon=True,win=False);x2,y2=k.P(0,77);c.new_path();c.move_to(x2-12,y2);c.line_to(x2-12,y2-18);c.arc(x2,y2-18,12,math.pi,0);c.line_to(x2+12,y2);c.close_path();k.col((.08,.06,.05));c.fill()
    for u in(-120,120):k.tower(u,70,12,52,S,None,flag=T)
    k.path_([(0,90),(-20,150),(15,220)],6)
    for u,v in((-60,120),(60,125)):x3,y3=k.P(u,v);c.rectangle(x3-8,y3-6,16,8);k.col((.40,.30,.20));c.fill_preserve();k.col(INK);c.set_line_width(1.2);c.stroke()
def choir(c,x,y):
    k=Kit(c,x,y,13);B=(.84,.82,.78);V=(.42,.27,.40);WL=(.70,.68,.66)
    for side in(-1,1):   # vineyards on the slopes around the cathedral
        for v in range(-150,190,13):
            u0,u1=(195,300) if side>0 else (-300,-250)
            if side<0 and v>30:continue
            k.path_([(u0,v),(u1,v+4)],2.2,(.30,.42,.20))
    for v in range(-230,-160,13):k.path_([(-150,v),(150,v+3)],2.2,(.30,.42,.20))
    for i in range(26):
        u,v=k.R.uniform(-240,-120),k.R.uniform(40,170);x1,y1=k.P(u,v);c.new_path();c.move_to(x1,y1);c.line_to(x1,y1-11);c.move_to(x1-4,y1-7);c.line_to(x1+4,y1-7);k.col((.88,.86,.82));c.set_line_width(2.4);c.stroke()
    k.path_([(0,110),(10,170),(-10,240)],7,(.74,.68,.55))
    for v in(140,170,200):
        for sd in(-1,1):x1,y1=k.P(sd*26,v);k.poly([(x1-4,y1),(x1-4,y1-14),(x1,y1-20),(x1+4,y1-14),(x1+4,y1)],B,1,1.2)
    k.ring(180,120,28,WL,'back',10,V,9)
    for u,v in((-120,-50),(120,-60),(-120,50)):k.box(u,v,46,28,30,B,V,20)
    k.box(0,-30,70,150,62,B,V,48,win=False)
    x1,y1=k.P(0,-108);c.new_path();c.save();c.translate(x1,y1);c.scale(1,KV);c.arc(0,0,35,math.pi,0);c.restore();k.col(B);c.fill()
    k.box(0,42,90,22,92,B,None,flat=True)
    for u in(-34,34):k.tower(u,46,15,128,B,V,ch=3.4)
    x2,y2=k.P(0,53,0);c.new_path();c.move_to(x2-10,y2);c.line_to(x2-10,y2-24);c.arc(x2,y2-24,10,math.pi,0);c.line_to(x2+10,y2);c.close_path();k.col((.25,.10,.20));c.fill()
    x3,y3=k.P(0,53,64);c.new_path();c.arc(x3,y3,11,0,6.3);k.col((.72,.30,.30));c.fill_preserve();k.col(INK);c.set_line_width(1.6);c.stroke()
    k.box(110,50,40,26,26,B,V,18)
    k.ring(180,120,28,WL,'front',10,V,9)
    for u,v in((-215,-20),(220,10),(200,120)):x4,y4=k.P(u,v);c.new_path();c.move_to(x4,y4);c.line_to(x4,y4-30);c.move_to(x4,y4-18);c.line_to(x4-10,y4-28);c.move_to(x4,y4-22);c.line_to(x4+9,y4-32);k.col((.25,.20,.18));c.set_line_width(2.2);c.stroke()
def hand(c,x,y):
    k=Kit(c,x,y,14);D=(.30,.28,.29);BL=(.14,.12,.13);WA=(.30,.40,.38)
    c.new_path();c.save();c.translate(x+30,y+40);c.scale(1,KV);c.arc(0,0,250,0,6.3);c.restore();k.col(WA,.85);c.fill()
    for r_,a in((235,.25),(205,.15)):c.new_path();c.save();c.translate(x+30,y+40);c.scale(1,KV);c.arc(0,0,r_,0,6.3);c.restore();k.col((.8,.86,.82),a);c.set_line_width(2);c.stroke()
    k.mound(170,120,(.36,.34,.30),(.30,.27,.24),40)
    for u,v in((-160,30),(150,-20),(-120,90)):k.pine(u,v,11,(.12,.22,.14))
    k.ring(140,95,26,D,'back',8,BL,9,lit=None) if False else k.ring(140,95,26,D,'back',8,BL,9)
    for u,v in((-80,-30),(80,-40)):k.box(u,v,52,30,34,(.46,.42,.40),BL,20,lit=True)
    k.box(5,-5,56,50,150,D,None,flat=True,merlon=True,lit=True);k.tower(-28,-30,9,168,D,BL,ch=2.6);k.tower(38,-30,9,160,D,BL,ch=2.6)
    k.box(70,55,44,28,28,(.46,.42,.40),BL,18,lit=True)
    k.ring(140,95,26,D,'front',8,BL,9)
    for i,(u,v) in enumerate(((170,90),(215,60))):
        x1,y1=k.P(u,v+60);c.new_path();c.move_to(x1-18,y1);c.line_to(x1-12,y1+7);c.line_to(x1+14,y1+7);c.line_to(x1+20,y1);c.close_path();k.col((.20,.15,.12));c.fill_preserve();k.col(INK);c.set_line_width(1.2);c.stroke()
        c.new_path();c.move_to(x1,y1);c.line_to(x1,y1-30);c.stroke();k.poly([(x1+1,y1-28),(x1+14,y1-8),(x1+1,y1-6)],(.12,.10,.10),1,1)
    k.box(150,110,70,10,6,(.42,.32,.22),None,flat=True,win=False)
CLANDRAW=dict(dawn=dawnblades,warden=wardens,choir=choir,hand=hand)
# ------------------------------------------------------------------ the same four, small and drawn in ink, like an old painted map
def hatch_face(k,pts,rows=5.,diag=False,a=.28):
    c=k.c;c.save();c.new_path();[c.line_to(*p) for p in pts];c.close_path();c.clip()
    xs=[p[0] for p in pts];ys=[p[1] for p in pts];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);c.set_line_width(.7);k.col(INK,a)
    if diag:
        t=y0-(x1-x0)
        while t<y1+(x1-x0):c.new_path();c.move_to(x0,t);c.line_to(x1,t+(x1-x0)*.8);c.stroke();t+=3
    else:
        y=y0+rows;r=0
        while y<y1:
            c.new_path();c.move_to(x0,y);c.line_to(x1,y);c.stroke();x=x0+(4 if r%2 else 0)
            while x<x1:c.new_path();c.move_to(x,y);c.line_to(x,y-rows);c.stroke();x+=8
            y+=rows;r+=1
    c.restore()
class Ink(Kit):
    def box(s,u,v,w,d,h,wall,roof,rh=None,flat=False,merlon=None,win=True,lit=False):
        Kit.box(s,u,v,w,d,h,wall,roof,rh,flat,merlon,win,lit)
        FL0,FR0,BR0=s.P(u-w/2,v+d/2),s.P(u+w/2,v+d/2),s.P(u+w/2,v-d/2);FL1,FR1,BR1=s.P(u-w/2,v+d/2,h),s.P(u+w/2,v+d/2,h),s.P(u+w/2,v-d/2,h)
        hatch_face(s,[FL0,FR0,FR1,FL1]);hatch_face(s,[FR0,BR0,BR1,FR1],diag=True,a=.35)
    def tower(s,u,v,r,h,wall,roof=None,ch=2.2,merl=False,flag=None,lit=False):
        Kit.tower(s,u,v,r,h,wall,roof,ch,merl,None,lit);x,yb=s.P(u,v);c=s.c
        hatch_face(s,[(x-r,yb-h),(x+r,yb-h),(x+r,yb),(x-r,yb)],rows=5,a=.22);hatch_face(s,[(x+r*.25,yb-h),(x+r,yb-h),(x+r,yb),(x+r*.25,yb)],diag=True,a=.30)
    def shadow(s,rx,ry):
        c=s.c;x,y=s.P(8,10);c.new_path();c.save();c.translate(x,y);c.scale(1,KV);c.arc(0,0,rx,0,6.3);c.restore();g=C.RadialGradient(x,y,1,x,y,rx);g.add_color_stop_rgba(0,0,0,0,.35);g.add_color_stop_rgba(1,0,0,0,0);c.set_source(g);c.fill()
    def low(s,rx,ry,h,k):
        c=s.c
        for half in('back','front'):
            N=60;pts=[(rx*math.cos(2*math.pi*i/N),ry*math.sin(2*math.pi*i/N)) for i in range(N+1)]
            for i in range(N):
                a,b=pts[i],pts[i+1];t=2*math.pi*(i+.5)/N
                if (math.sin(t)>=0)!=(half=='front') or abs(t-math.pi/2)<.14:continue
                q=[s.P(*a),s.P(*b),s.P(*b,h),s.P(*a,h)];s.poly(q,s.sh(k,.75+.25*max(0,math.sin(t))),1,.8);hatch_face(s,q,rows=3.5,a=.25)
            yield half
    def rocks(s,pts,k=(.52,.50,.46)):
        s.grad([s.P(a,b,h) for a,b,h in pts],0,s.y-120,0,s.y+20,[(0,s.sh(k,1.2),1),(1,s.sh(k,.7),1)],1.2);hatch_face(s,[s.P(a,b,h) for a,b,h in pts],diag=True,a=.25)
ST=(.66,.64,.60);RF=(.36,.35,.35)
def dawn2(c,x,y):
    k=Ink(c,x,y,21);W=(.72,.70,.65);R=(.42,.40,.38)
    k.shadow(130,90);k.mound(120,85,(.50,.54,.34),(.46,.44,.36),16)
    k.ring(100,64,20,W,'back',6,R,7)
    k.box(-48,-20,36,24,24,W,R,14);k.box(48,-22,36,24,22,W,R,14)
    k.tower(0,-6,20,118,W,R,ch=1.15);x2,y2=k.P(0,-6,140);c.new_path();c.arc(x2,y2,3,0,6.3);k.col((1,.75,.25));c.fill()
    k.tower(-50,18,12,72,W,R,ch=1.8);k.tower(50,18,12,72,W,R,ch=1.8)
    k.ring(100,64,20,W,'front',6,R,7)
def wardens2(c,x,y):
    k=Ink(c,x,y,22);S=(.64,.62,.58);R=(.34,.33,.33)
    k.rocks([(-160,-40,0),(-140,-80,60),(-90,-90,110),(-40,-95,80),(20,-100,130),(80,-90,95),(140,-70,70),(170,-30,0)])
    k.rocks([(120,-20,0),(150,-40,50),(185,-10,30),(200,20,0)],(.48,.46,.42));k.rocks([(-200,10,0),(-175,-20,40),(-140,0,24),(-130,20,0)],(.48,.46,.42))
    k.shadow(120,80);k.ring(95,58,24,S,'back',6,R,8)
    k.box(0,-12,56,40,58,S,None,flat=True,merlon=True);k.tower(-30,-30,11,90,S,R,ch=2.0);k.tower(30,-30,11,96,S,R,ch=2.0)
    k.box(-50,15,34,22,26,S,R,14);k.box(52,12,34,22,24,S,R,14)
    k.ring(95,58,24,S,'front',6,R,8)
def choir2(c,x,y):
    k=Ink(c,x,y,23);B=(.80,.78,.74);V=(.44,.26,.44)
    for side in(-1,1):
        for v in range(-110,150,11):
            u0,u1=(130,230) if side>0 else (-235,-135)
            k.path_([(u0,v),(u1,v+3)],2.0,(.30,.40,.20))
    k.shadow(115,80)
    for half in k.low(100,66,10,(.62,.60,.56)):
        if half=='back':
            k.box(0,-18,56,84,46,B,V,36,win=False);k.box(0,32,62,14,64,B,None,flat=True)
            for u in(-26,26):k.tower(u,36,12,96,B,V,ch=3.0)
            x2,y2=k.P(0,39);c.new_path();c.move_to(x2-8,y2);c.line_to(x2-8,y2-20);c.arc(x2,y2-20,8,math.pi,0);c.line_to(x2+8,y2);c.close_path();k.col((.22,.12,.18));c.fill()
            x3,y3=k.P(0,39,48);c.new_path();c.arc(x3,y3,8,0,6.3);k.col((.55,.30,.32));c.fill_preserve();k.col(INK);c.set_line_width(1.2);c.stroke()
def hand2(c,x,y):
    k=Ink(c,x,y,24);D=(.40,.38,.38);R=(.22,.21,.22)
    k.rocks([(-150,40,0),(-140,0,30),(-90,-40,40),(0,-60,46),(90,-45,42),(150,0,30),(160,40,0),(0,70,0)],(.40,.38,.36))
    k.shadow(110,75);k.ring(88,55,22,D,'back',6,R,8)
    k.box(-45,-15,34,26,40,D,R,18,lit=True);k.box(46,-18,34,26,36,D,R,18,lit=True)
    k.box(0,-5,46,40,112,D,None,flat=True,merlon=True,lit=True);k.tower(-20,-22,8,130,D,R,ch=2.4);k.tower(26,-22,8,124,D,R,ch=2.4)
    k.ring(88,55,22,D,'front',6,R,8)
    x1,y1=k.P(125,75);c.new_path();c.move_to(x1-14,y1);c.line_to(x1-9,y1+6);c.line_to(x1+11,y1+6);c.line_to(x1+16,y1);c.close_path();k.col((.20,.15,.12));c.fill_preserve();k.col(INK);c.set_line_width(1);c.stroke();c.new_path();c.move_to(x1,y1);c.line_to(x1,y1-24);c.stroke();k.poly([(x1+1,y1-22),(x1+11,y1-6),(x1+1,y1-5)],(.12,.10,.10),1,1)
CLANDRAW2=dict(dawn=dawn2,warden=wardens2,choir=choir2,hand=hand2)
