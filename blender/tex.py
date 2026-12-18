import numpy as np,cv2,sys
N=2048;OUT='tex/';rs=np.random.RandomState
def fbm(seed,b=2.0,lo=1,hi=1024,ax=1.,ay=1.,n=N):
    r=rs(seed);f=np.fft.rfft2(r.randn(n,n).astype('f4'));fy=np.fft.fftfreq(n)[:,None]*n*ay;fx=np.fft.rfftfreq(n)[None]*n*ax
    k=np.sqrt(fx*fx+fy*fy);a=np.where((k>=lo)&(k<=hi),np.maximum(k,.5)**(-b/1.),0);x=np.fft.irfft2(f*a,s=(n,n)).astype('f4');return (x-x.mean())/(x.std()+1e-9)
def n01(x,p=1): a,b=np.percentile(x[::4,::4],[p,100-p]);return np.clip((x-a)/(b-a+1e-9),0,1).astype('f4')
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(x,s): p=int(s*4)+2;return cv2.GaussianBlur(cv2.copyMakeBorder(x,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p]
def mix(a,b,t): return a+(b-a)*t[...,None]
C=lambda *c:np.array(c,'f4')/255
def warp(img,dx,dy):
    y,x=np.mgrid[0:N,0:N].astype('f4');return cv2.remap(img,(x+dx)%N,(y+dy)%N,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def save(name,col,h,depth,smooth,ao=None,size=2048,metal=0):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*depth;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*depth
    nz=1/np.sqrt(gx*gx+gy*gy+1);nrm=np.dstack([nz,gy*nz,-gx*nz])*.5+.5 # B,G,R  (green up)
    if ao is None: ao=np.clip(1-(blur(h,14)-h)*2.2,.25,1)*np.clip(1-(blur(h,50)-h)*.8,.45,1)
    col=np.clip(col,0,1)*(.55+.45*ao[...,None])
    m=np.zeros((N,N,4),'f4');m[...,2]=metal;m[...,1]=ao;m[...,3]=smooth
    rz=lambda i:cv2.resize(i,(size,size),interpolation=cv2.INTER_AREA) if size!=N else i
    cv2.imwrite(OUT+name+'_Albedo.png',(rz(col[...,::-1].astype('f4'))*255).astype('u1'));cv2.imwrite(OUT+name+'_Normal.png',(np.clip(rz(nrm.astype('f4')),0,1)*255).astype('u1'));hq=blur(h,1.2);a_,b_=np.percentile(hq[::4,::4],[1,99]);hq=np.clip((hq-a_)/(b_-a_+1e-6),0,1);m[...,0]=hq;cv2.imwrite(OUT+name+'_Height.png',(cv2.resize(hq,(1024,1024),interpolation=cv2.INTER_AREA)*255).astype('u1'));cv2.imwrite(OUT+name+'_Mask.png',(np.clip(rz(m),0,1)*255).astype('u1'));print(name,flush=True)
def lines(n,seed,length,ang,spread,th,curve=.1,n_col=1):
    """many strands, wrapped; returns height (later strands on top), id-random"""
    r=rs(seed);H=np.zeros((N,N),'f4');I=np.zeros((N,N),'f4')
    for k in range(n):
        x,y=r.rand(2)*N;a=ang+r.normal()*spread;L=length*r.uniform(.5,1.4);t=np.linspace(0,1,7);b=r.normal()*curve
        px=x+np.cos(a)*L*t+np.cos(a+1.57)*L*b*t*t;py=y+np.sin(a)*L*t+np.sin(a+1.57)*L*b*t*t
        v=k/n*.7+.3*r.rand();c=r.rand();w=max(1,int(round(th*r.uniform(.6,1.5))))
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if px.max()+ox<0 or px.min()+ox>N or py.max()+oy<0 or py.min()+oy>N: continue
                p=np.stack([(px+ox)*8,(py+oy)*8],1).astype('i4').reshape(-1,1,2);cv2.polylines(H,[p],False,float(v),w,cv2.LINE_AA,3);cv2.polylines(I,[p],False,float(c),w,cv2.LINE_AA,3)
    return H,I
def worley(cells,seed,jit=.85,warpamt=0,ay=1.):
    r=rs(seed);cy=int(cells*ay);gx,gy=np.meshgrid(np.arange(cells),np.arange(cy));P=np.stack([(gx+.5+(r.rand(cy,cells)-.5)*jit)/cells,(gy+.5+(r.rand(cy,cells)-.5)*jit)/cy],-1).reshape(-1,2).astype('f4');ids=np.arange(len(P))
    Q=np.concatenate([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);J=np.tile(ids,9);k=(Q>-.2).all(1)&(Q<1.2).all(1);from scipy.spatial import cKDTree
    t=cKDTree(Q[k]);y,x=np.mgrid[0:N,0:N].astype('f4')/N
    if warpamt: x=x+fbm(seed+1,1.8,2,60)*warpamt;y=y+fbm(seed+2,1.8,2,60)*warpamt
    d,i=t.query(np.stack([x,y],-1).reshape(-1,2),k=2,workers=-1);return d[:,0].reshape(N,N).astype('f4')*cells,d[:,1].reshape(N,N).astype('f4')*cells,J[k][i[:,0]].reshape(N,N),len(P)
def stonewall():
    r=rs(5);H=np.zeros((N,N),'f4');I=np.zeros((N,N),'f4');y=0;rows=[]
    hs=r.uniform(.7,1.4,9);hs=np.cumsum(hs/hs.sum()*N).astype(int);y0=0
    dist=np.zeros((N,N),'f4');yy,xx=np.mgrid[0:N,0:N].astype('f4');wx,wy=fbm(11,1.7,3,80)*9,fbm(12,1.7,3,80)*9;X,Y=(xx+wx)%N,(yy+wy)%N
    for y1 in hs:
        k=r.randint(5,9);ws=r.uniform(.55,1.6,k);ws=np.r_[0,np.cumsum(ws/ws.sum()*N)]+r.uniform(0,N)
        band=(Y>=y0)&(Y<y1)
        for a,b in zip(ws[:-1],ws[1:]):
            u=(X-a)%N;m=band&(u<b-a);cxx=np.minimum(u,(b-a)-u);cyy=np.minimum(Y-y0,y1-Y);rad=r.uniform(22,46);q=np.minimum(cxx,cyy);cr=np.where((cxx<rad)&(cyy<rad),rad-np.sqrt((rad-np.minimum(cxx,rad))**2+(rad-np.minimum(cyy,rad))**2),q)
            dist[m]=cr[m];I[m]=r.rand();H[m]=r.uniform(.75,1.)
        y0=y1
    e=ss(5,26,dist+fbm(13,1.4,10,300)*2.5);s=fbm(14,1.5,4,700);h=e*(H*.75+.10*s+.05*fbm(15,1.1,40,900))+(1-e)*(.16+.05*fbm(16,1.1,30,900))
    base=mix(C(112,108,100)[None,None],C(150,142,128),I);base=mix(base,C(96,100,104),(np.modf(I*7.3)[0]>.6)*.6);base=base*(1+.13*s[...,None]*.8);mort=C(120,112,98)*(1+.12*fbm(17,1.2,10,700)[...,None]);col=mix(mort,base,e)
    moss=ss(.5,1.6,fbm(18,1.7,2,120)+(1-e)*.9);col=mix(col,C(74,84,48)*(1+.2*fbm(19,1,30,900)[...,None]),moss*.55);col=col*mix(np.ones((N,N,1),'f4'),C(205,195,180),n01(fbm(20,2,1,30)))
    save('Stone',col,h,26,.10+.10*e)
def planks(name,nb,seed,c0,c1,gap=1,wear=.5):
    r=rs(seed);yy,xx=np.mgrid[0:N,0:N].astype('f4');ws=r.uniform(.8,1.25,nb);ws=np.r_[0,np.cumsum(ws/ws.sum()*N)];h=np.zeros((N,N),'f4');col=np.zeros((N,N,3),'f4')
    for i in range(nb):
        a,b=int(ws[i]),int(ws[i+1]);w=b-a;sd=seed*50+i;m=np.zeros((N,w),'f4')
        g0=fbm(sd,1.55,2,1024,ax=1,ay=14)[:,:w];big=fbm(sd+7,2.,1,60,ax=1,ay=6)[:,:w]
        u=np.arange(w,dtype='f4')[None]/w;ring=u*9+big*1.1+.18*g0
        for _ in range(r.randint(1,3)):
            ky,kx=r.uniform(0,N),r.uniform(.2,.8)*w;dy=(np.abs((yy[:,:w]-ky+N/2)%N-N/2))/3.2;dx=np.arange(w)[None]-kx;d=np.sqrt(dx*dx+dy*dy);ring=ring+3.6*np.exp(-(d/46)**2);m=np.maximum(m,np.exp(-(d/20)**2))
        gr=.5+.5*np.sin(ring*2*np.pi);gr=gr*(.10+.22*n01(big))+(1-(.10+.22*n01(big)))*n01(g0);crack=ss(1.75,2.6,fbm(sd+3,1.2,2,700,ax=1,ay=26)[:,:w])
        ed=np.minimum(np.arange(w),w-1-np.arange(w))[None].astype('f4')+fbm(sd+4,1.6,2,60)[:,:w]*1.6;e=ss(2,13,ed) if gap else np.ones((N,w),'f4')
        tone=r.uniform(.78,1.15);c=mix(C(*c0)[None,None],C(*c1),gr)*tone;c=mix(c,C(128,124,116)*tone,n01(big)*wear);c=c*(1-.55*m[...,None]);c=c*(1-.75*crack[...,None]);c=c*(.3+.7*e[...,None])
        h[:,a:b]=e*(.72+.16*gr+r.uniform(-.06,.06)-.35*crack);col[:,a:b]=c
    save(name,col,h,15,.12+.10*h)
def plaster():
    s=fbm(31,1.9,2,900);t=fbm(32,1.2,20,900);d1,d2,_,_=worley(7,33,.9,.02);cr=(1-ss(.0,.022,d2-d1))*ss(.35,1.2,fbm(34,1.7,1,12));st=n01(fbm(35,1.8,1,400,ax=3,ay=.6));low=n01(fbm(36,2,1,20))
    chip=ss(1.55,1.8,fbm(37,1.6,2,300));h=.6+.09*s+.035*t-.28*cr-.3*chip
    col=mix(C(190,178,154)[None,None],C(150,136,112),st*.55);col=mix(col,C(120,108,88),low*.35);col=col*(1+.05*t[...,None]);col=mix(col,C(128,104,76)*(1+.12*t[...,None]),chip);col=col*(1-.5*cr[...,None]);save('Plaster',col,h,15,.08+.05*s*0+.02)
def thatch():
    H,I=lines(26000,41,330,np.pi/2,.11,3.2,.05);H2,I2=lines(9000,42,240,np.pi/2,.2,2.4,.1);h=np.maximum(H*.85,H2*.9);i=np.where(H2*.9>H*.85,I2,I);big=n01(fbm(43,1.9,1,30));yy=np.mgrid[0:N,0:N][0].astype('f4');lay=((yy+fbm(44,1.8,1,40)*70)%(N/2))/(N/2);lk=n01(fbm(46,1.8,1,24));h=h*.85+.15*lay*lk
    col=mix(C(84,75,58)[None,None],C(148,132,102),i);col=mix(col,C(88,85,78),big*.7);col=mix(col,C(74,80,52),ss(.4,2.2,fbm(45,1.5,2,220))*.42);col=col*(.35+.75*n01(h)[...,None])*(1-(.34*lk*(1-ss(0,.13,lay)))[...,None]);save('Thatch',col,h,11,np.full((N,N),.06,'f4'))
def litter(col,h,n,seed,tw=60):
    r=rs(seed);L=np.zeros((N,N),'f4');cc=[C(112,78,44),C(138,104,58),C(88,62,38),C(120,108,62),C(74,58,42)]
    col=np.ascontiguousarray(col.astype('f4'));h=np.ascontiguousarray(h.astype('f4'))
    for k in range(n+tw):
        x,y=r.uniform(40,N-40,2);a=r.uniform(0,6.28);
        if k<n:
            l=r.uniform(16,34);w=l*r.uniform(.25,.4);t=np.linspace(0,1,9);pr=w*np.sin(np.pi*t)**.8;X=x+np.cos(a)*l*t;Y=y+np.sin(a)*l*t;q=np.r_[np.c_[X-np.sin(a)*pr*.5,Y+np.cos(a)*pr*.5],np.c_[X+np.sin(a)*pr*.5,Y-np.cos(a)*pr*.5][::-1]];c=cc[r.randint(5)]*r.uniform(.7,1.2);i=(q*8).astype('i4')
            cv2.fillConvexPoly(col,((q+[3,4])*8).astype('i4'),tuple(float(v) for v in c*.25),cv2.LINE_AA,3);cv2.fillConvexPoly(col,i,tuple(float(v) for v in c),cv2.LINE_AA,3);cv2.fillConvexPoly(h,i,float(.82+.1*r.rand()),cv2.LINE_AA,3);cv2.line(col,(int(x),int(y)),(int(X[-1]),int(Y[-1])),tuple(float(v) for v in c*1.3),1,cv2.LINE_AA)
        else:
            l=r.uniform(60,190);X=x+np.cos(a)*l;Y=y+np.sin(a)*l;p2=(int(np.clip(X,4,N-4)),int(np.clip(Y,4,N-4)));cv2.line(col,(int(x)+3,int(y)+4),(p2[0]+3,p2[1]+4),(.07,.055,.04),5,cv2.LINE_AA);cv2.line(col,(int(x),int(y)),p2,tuple(float(v) for v in C(96,80,62)*r.uniform(.7,1.1)),4,cv2.LINE_AA);cv2.line(h,(int(x),int(y)),p2,.95,4,cv2.LINE_AA)
    return col,h
def ground():
    s=fbm(51,1.8,2,900);t=fbm(52,1.1,30,1000);d1,d2,i,n=worley(46,53,.95,.004);r=rs(1).rand(n);peb=(1-ss(.18,.40,d1+(1-r[i])*.55+fbm(54,1.5,10,300)*.04));h=.4+.13*s+.04*t+.30*peb
    wet=ss(-.2,-1.5,s);col=mix(C(88,72,52)[None,None],C(58,46,34),wet);col=col*(1+.10*t[...,None]);col=mix(col,mix(C(122,114,102)[None,None],C(88,84,80),r[i].astype('f4')),peb);col,h=litter(col,h,150,5,26);save('Mud',col,h,24,.10+.20*wet*(1-peb))
    H,I=lines(30000,55,70,-1.2,1.0,2.6,.3);H2,I2=lines(5000,56,90,0,3.,2.2,.4);big=n01(fbm(57,1.9,1,40));g=n01(H);col=mix(C(44,52,28)[None,None],C(84,90,52),I);col=mix(col,C(112,100,62),ss(.45,.9,big)*.55);dry=(H2>.62);col=np.where(dry[...,None],mix(C(120,108,74)[None,None],C(82,72,48),I2),col);col=col*(.3+.85*g[...,None]);h=np.maximum(H,H2*dry*1.02);col,h=litter(col,h*.8+.1*big,260,6,30);save('Grass',col,h,9,np.full((N,N),.10,'f4'))
    H,I=lines(15000,155,120,0,3.,2.3,.5);s9=fbm(156,1.8,2,900);b9=n01(H);cv9=(H>.12);col=mix(C(104,88,62)[None,None],C(78,64,46),n01(s9));col=np.where(cv9[...,None],mix(C(156,138,98)[None,None],C(108,94,64),I)*(.45+.65*b9[...,None]),col*(1+.10*fbm(157,1.1,30,900)[...,None]));col,hh9=litter(col,.35+.10*s9+.35*H,330,7,60);save('Dry',col,hh9,11,np.full((N,N),.09,'f4'))
    d1,d2,i,n=worley(11,58,.8,.012);r=rs(2).rand(n).astype('f4');e=ss(.04,.26,d2-d1+fbm(59,1.4,10,300)*.02);h=e*(.55+.25*r[i]+.2*(1-np.clip(d1,0,1)))+.05*s+.02*t;col=mix(C(106,104,100)[None,None],C(146,138,124),r[i]);col=col*(1+.1*s[...,None]+.05*t[...,None]);col=mix(C(66,58,42)*(1+.15*t[...,None]),col,e);col=mix(col,C(66,76,40),ss(.4,1.4,fbm(60,1.8,1,80)+(1-e))*.5);save('Cobble',col,h,30,.12+.16*e)
def marble():
    v=np.zeros((N,N),'f4')
    for k,(f,a) in enumerate(((3,1.),(6,.55),(13,.3))): x=fbm(70+k,1.7,1,f*14);v+=a*(1-ss(0,.10,np.abs(x-.25*k)))
    c=n01(fbm(75,1.9,1,60));col=mix(C(226,222,212)[None,None],C(190,188,184),c*.7);col=mix(col,C(124,122,124),np.clip(v,0,1)*.6);col=mix(col,C(150,138,108),ss(1.2,2.2,fbm(76,1.7,2,90))*.35);h=.5+.02*fbm(77,1.3,20,900)-.05*np.clip(v,0,1);save('Marble',col,h,8,.52-.2*n01(fbm(78,1.6,3,400)))
def bark():
    g=fbm(81,1.5,2,900,ax=1,ay=5);r_=1-np.abs(np.sin(g*2.2));h=n01(r_*.8+.2*fbm(82,1.2,10,900));col=mix(C(48,42,36)[None,None],C(112,102,88),h);col=mix(col,C(80,90,60),ss(.8,1.6,fbm(83,1.8,1,60))*.5);save('Bark',col,h,24,np.full((N,N),.08,'f4'),size=1024)
def rope():
    yy,xx=np.mgrid[0:N,0:N].astype('f4')/N;p=((yy*4+xx*4)%1);st=np.sin(np.pi*p);f=fbm(91,1.1,30,1000);h=st*.8+.08*f;col=mix(C(84,70,48)[None,None],C(164,142,104),st**.7)*(1+.1*f[...,None]);save('Rope',col,h,40,np.full((N,N),.05,'f4'),size=512)
def iron():
    s=fbm(95,1.5,3,900);col=mix(C(44,42,42)[None,None],C(104,64,40),ss(.5,1.5,fbm(96,1.7,2,300))*.7)*(1+.1*s[...,None]);save('Iron',col,.5+.1*s,12,.36+.05*s,size=1024,metal=.6)
def wood(name,nb,seed,dark,mid,light,grey,gap=1,old=.5,wet=0.,depth=20):
    r=rs(seed);yy=np.mgrid[0:N,0:N][0].astype('f4');ws=r.uniform(.8,1.25,nb);ws=np.r_[0,np.cumsum(ws/ws.sum()*N)].astype(int);h=np.zeros((N,N),'f4');col=np.zeros((N,N,3),'f4');sm=np.zeros((N,N),'f4')
    for i in range(nb):
        a,b=ws[i],ws[i+1];w=b-a;sd=seed*91+i*13;x=np.arange(w,dtype='f4')[None]
        cut=lambda f:f[:,(i*211)%400:(i*211)%400+w]
        wob=cut(fbm(sd,2.1,1,40,ax=1.6,ay=5))*w*.035          # the whole grain drifts sideways
        kn=np.zeros((N,w),'f4');dk=np.zeros((N,w),'f4')
        for _ in range(r.choice([0,1,1,2])):
            ky,kx,ks=r.uniform(0,N),r.uniform(.22,.78)*w,r.uniform(13,30);dy=((yy[:,:w]-ky+N/2)%N-N/2)/2.1;dx=x-kx;d=np.sqrt(dx*dx+dy*dy)+cut(fbm(sd+50,1.5,4,200))*1.6
            wob=wob+np.tanh(dx/(ks*.45))*ks*1.35*np.exp(-(d/(ks*2.6))**2)*-1;kn=np.maximum(kn,np.exp(-(d/ks)**4));dk=np.maximum(dk,(np.sin(d*.75)*.5+.5)*np.exp(-(d/(ks*1.25))**4))
        u=x+wob;X=np.clip(u%N,0,N-1)
        def along(sd_,b_,lo,hi,ay):                             # noise that follows the grain
            f=fbm(sd_,b_,lo,hi,ax=1,ay=ay);return cv2.remap(f,((u+(i*211)%400)%N).astype('f4'),yy[:,:w].copy(),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        fib=along(sd+1,1.0,60,1024,60);fib2=along(sd+2,1.25,14,600,34);pore=along(sd+3,.55,160,1024,28);ringp=(u*.030+along(sd+4,2.0,1,60,12)*1.15+r.rand()*9);saw=(ringp%1);ring=np.where(saw<.78,saw/.78,(1-saw)/.22)**1.4
        split=along(sd+5,1.15,5,900,70);split=ss(2.25,2.75,split+.35*fib2*.3);pits=ss(1.5,2.3,pore)
        ed=np.minimum(x,w-1-x)+cut(fbm(sd+6,1.5,2,200))*2.2;e=ss(1,11,ed) if gap else np.ones((N,w),'f4');worn=ss(34,4,ed) if gap else 0
        g=np.clip(.5+.17*fib+.13*fib2,0,1);tone=r.uniform(.80,1.16);c=mix(C(*dark)[None,None],C(*mid),np.clip(g*.75+.25*ring,0,1));c=mix(c,C(*light),ss(.55,1.,g)*.55)
        ag=np.clip(n01(cut(fbm(sd+8,2.,1,30,ax=1,ay=4)))*.9+old-.45+.25*worn+.10*fib,0,1);c=mix(c,C(*grey)*(.62+.62*g[...,None]),ag);c=c*tone*(1+.012*r.normal()*np.array([1,0,-1],'f4'))
        c=mix(c,C(40,26,17),np.clip(kn*.62+dk*.35,0,1));st=ss(.9,2.,cut(fbm(sd+9,1.8,2,70,ax=1,ay=3)));c=c*(1-.30*st[...,None]);c=c*(1-.50*pits[...,None]);c=c*(1-.86*split[...,None]);c=c*(.22+.78*e[...,None])
        if wet:al=ss(.6,1.8,cut(fbm(sd+10,1.7,2,200,ax=1,ay=3))+.5*worn);c=mix(c,C(62,74,44)*(.7+.6*g[...,None]),al*wet)
        hh=.66+.085*fib+.06*fib2+.055*ring*(.4+ag)-.10*pits-.55*split+.05*kn+r.uniform(-.05,.05);h[:,a:b]=hh*(.25+.75*e);col[:,a:b]=c;sm[:,a:b]=np.clip(.16+.10*(1-ag)+.06*kn-.10*split,0,1)
    hi=h-blur(h,3);col=col*(1+np.clip(hi*1.1,-.35,.22))[...,None];save(name,col,h,depth,sm)
def rockface():
    s=fbm(301,1.6,2,900);r_=1-np.abs(fbm(302,1.7,2,200));t=fbm(303,1.1,30,1000);d1,d2,_,_=worley(6,304,.95,.03);cr=1-ss(.0,.03,d2-d1);h=.5+.16*s+.10*n01(r_)+.03*t-.30*cr;col=mix(C(92,90,86)[None,None],C(140,134,124),n01(s));col=col*(1+.10*t[...,None]);col=mix(col,C(70,80,46)*(1+.2*t[...,None]),ss(.5,1.3,fbm(305,1.8,2,120))*.7);col=mix(col,C(168,168,150),ss(1.3,1.6,fbm(306,1.5,4,200))*.5);save('Rock',col,h,22,.10+.05*n01(s))
def sack():
    yy,xx=np.mgrid[0:N,0:N].astype('f4')/N;w=.5+.25*np.sin(xx*2*np.pi*128)*np.sign(np.sin(yy*2*np.pi*64))+.25*np.sin(yy*2*np.pi*128)*np.sign(np.sin(xx*2*np.pi*64));f=fbm(311,1.3,4,900);h=.7*w+.12*f;col=mix(C(82,68,48)[None,None],C(156,136,102),w)*(1+.13*f[...,None]);col=mix(col,C(70,58,44),n01(fbm(312,1.9,1,30))*.5);save('Sackcloth',col,h,10,np.full((N,N),.05,'f4'),size=1024)
F=dict(rockface=rockface,sack=sack,stone=stonewall,plank=lambda:wood('Planks',8,3,(52,36,25),(112,82,57),(150,118,86),(124,117,106),old=.42),beam=lambda:wood('Timber',3,4,(42,30,22),(88,65,48),(120,95,72),(108,100,90),old=.34,depth=24),dock=lambda:wood('DockWood',5,6,(58,48,38),(112,96,78),(146,130,110),(132,126,115),old=.70,wet=.28,depth=24),plaster=plaster,thatch=thatch,ground=ground,marble=marble,bark=bark,rope=rope,iron=iron)
if __name__=='__main__':
    for k in sys.argv[1:] or F: F[k]()
