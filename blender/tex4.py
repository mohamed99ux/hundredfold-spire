import cv2,numpy as np,cairocffi as C,random,math
T='/home/claude/big/tex/'
def tint(src,dst,sat,br,t,con=1.):
    a=cv2.imread(T+src+'_Albedo.jpg').astype('f4')/255;g=a.mean(2,keepdims=True);a=g+(a-g)*sat;a=(a-a.mean())*con+a.mean();a=a/a.mean()*br*np.array(t[::-1],'f4');cv2.imwrite(T+dst+'_Albedo.jpg',np.clip(a*255,0,255),[1,93])
    for e in('_Normal.jpg','_Mask.png'):open(T+dst+e,'wb').write(open(T+src+e,'rb').read())
tint('StoneB','Bone',.35,.74,(1.03,1.,.94),.75);tint('Slate','Violet',.5,.15,(1.25,.80,1.12),.9);tint('Cliff','Chalk',.35,.80,(1.02,1.,.95),.8)
R=random.Random(2)
def card(n,fn,W=2048,H=512):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(C.LINE_CAP_ROUND);fn(c,W,H);s.write_to_png('/tmp/c.png');im=cv2.imread('/tmp/c.png',-1).astype('f4');al=im[...,3:]/255;rgb=im[...,:3]
    m=(al[...,0]>.5).astype('u1');fill=cv2.inpaint(np.clip(rgb,0,255).astype('u1')[::2,::2],(1-m)[::2,::2]*255,3,cv2.INPAINT_NS) if False else None
    k=cv2.GaussianBlur(al*rgb,(0,0),14);w=cv2.GaussianBlur(al[...,0],(0,0),14)[...,None]+1e-4;bg=k/w;out=np.where(al>.5,rgb,bg);cv2.imwrite(T+n+'.png',np.dstack([np.clip(out*(.60 if 'Grass' in n else .72),0,255),np.clip(al*255,0,255)]).astype('u1'));return s
def stalk(c,x,H,h,col,w,lean,f=None):
    tip=(x+lean,H-h);mid=(x+lean*.25,H-h*.55);c.set_source_rgb(*col);c.set_line_width(w);c.move_to(x,H+4);c.curve_to(x,H-h*.4,*mid,*tip);c.stroke();a=math.atan2(tip[1]-mid[1],tip[0]-mid[0]);return tip,a
def leaf(c,x,y,L,a,col,w):
    c.set_source_rgb(*col);c.move_to(x,y);ex,ey=x+L*math.cos(a),y+L*math.sin(a)+L*.35;mx,my=x+L*.5*math.cos(a),y+L*.55*math.sin(a);c.curve_to(mx,my-w,mx,my-w,ex,ey);c.curve_to(mx,my+w,mx,my+w,x,y);c.fill()
V=lambda c,k=.12:tuple(min(1,max(0,a*(1+R.uniform(-k,k)))) for a in [0]) 
def var(col,k=.14):q=1+R.uniform(-k,k);return tuple(min(1,max(0,a*q*(1+R.uniform(-.04,.04)))) for a in col)
def grain(straw,ear,n,hmin,hmax,awn,lf):
    def f(c,W,H):
        for i in range(n):
            d=i/n;sh=.55+.45*d;x=R.uniform(0,W);h=R.uniform(hmin,hmax)*H;col=tuple(a*sh for a in var(straw));t,a=stalk(c,x,H,h,col,R.uniform(2.6,4.2),R.gauss(6,16))
            for _ in range(2):y=H-h*R.uniform(.1,.6);leaf(c,x,y,R.uniform(40,95),R.choice((-.7,-2.4))+R.uniform(-.4,.4),tuple(a*sh for a in var(lf)),R.uniform(3,6))
            L=R.uniform(44,66);e=tuple(a*sh for a in var(ear));bend=R.uniform(-.2,.5)
            for j in range(9):
                u=j/8;q=a+bend*u;px,py=t[0]+L*u*math.cos(q),t[1]+L*u*math.sin(q)
                for sd in(-1,1):
                    c.save();c.translate(px,py);c.rotate(q+sd*.42);c.scale(8.5*(1-.35*u),3.6);c.arc(.5,sd*.35,1,0,6.3);c.restore();c.set_source_rgb(*[v*R.uniform(.82,1.12) if v*1.12<1 else v for v in e]);c.fill()
                    if awn:c.set_source_rgb(*[v*.95 for v in e]);c.set_line_width(1.2);c.move_to(px,py);c.line_to(px+awn*math.cos(q+sd*.16),py+awn*math.sin(q+sd*.16));c.stroke()
    return f
card('Wheat',grain((.56,.47,.24),(.70,.58,.31),330,.62,.84,16,(.46,.41,.20)));card('Barley',grain((.52,.45,.24),(.66,.56,.32),330,.50,.72,62,(.44,.42,.20)));card('Oats',grain((.36,.42,.16),(.50,.50,.22),320,.56,.82,22,(.28,.38,.12)))
def turn(c,W,H):
    for i in range(150):
        sh=.5+.5*i/150;x=R.uniform(0,W);b=H-R.uniform(0,30)
        for _ in range(6):a=-math.pi/2+R.gauss(0,.62);leaf(c,x,b,R.uniform(130,235),a,tuple(v*sh for v in var((.17,.30,.09))),R.uniform(16,30))
card('Turnip',turn)
def hay(c,W,H):
    for i in range(1500):
        sh=.5+.5*i/1500;x=R.uniform(0,W);h=R.uniform(.35,.93)*H;col=R.choice(((.28,.38,.12),(.34,.40,.15),(.48,.44,.21)));t,a=stalk(c,x,H,h,tuple(v*sh for v in var(col)),R.uniform(1.8,4.4),R.gauss(0,42))
        if R.random()<.13:c.set_source_rgb(*R.choice(((.78,.76,.68),(.70,.56,.14),(.45,.25,.38))));c.arc(*t,R.uniform(5,9),0,6.3);c.fill()
card('Hay',hay)

tint('Grass','Grass4',1.0,.21,(.95,1.04,.66))

def short(c,W,H):
    for i in range(620):
        sh=.42+.58*i/620;x=R.uniform(0,W);h=(.22+.74*R.random()**1.8)*H;ln=R.gauss(0,110)*h/H;w=R.uniform(5,11);col=R.choice(((.25,.34,.11),(.30,.37,.13),(.36,.38,.16),(.42,.39,.20)));c.set_source_rgb(*[v*sh for v in var(col)]);c.move_to(x-w/2,H+2);c.curve_to(x-w/2,H-h*.5,x+ln*.4,H-h*.8,x+ln,H-h);c.curve_to(x+ln*.45+w*.5,H-h*.75,x+w/2,H-h*.45,x+w/2,H+2);c.fill()
card('Grass_Short',short)
