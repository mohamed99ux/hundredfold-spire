import bpy,math,random,numpy as np
from mathutils import Vector as V,Matrix,noise
R=random.Random(7)
SC=dict(Stone=(2.4,2.4),Plaster=(3.2,3.2),Planks=(2.0,2.0),Timber=(1.5,2.6),DockWood=(1.8,2.6),Thatch=(2.6,2.6),Marble=(3,3),Cobble=(2.6,2.6),Rock=(2.4,2.4),Sackcloth=(1,1),Iron=(1.5,1.5),Rope=(.25,.25),Bark=(1.2,1.2),Glass=(1,1),Glow=(1,1),Plants=(1,1),BlackGlass=(1,1))
class Mesh:
    def __init__(s,name): s.n=name;s.v=[];s.f=[];s.uv=[];s.m=[];s.mats=[];s.sm=[]
    def mi(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def face(s,pts,uvs,m,smooth=False):
        o=len(s.v);s.v+=[tuple(p) for p in pts];s.f.append(list(range(o,o+len(pts))));s.uv+=[tuple(u) for u in uvs];s.m.append(s.mi(m));s.sm.append(smooth)
    def grid(s,P,U,m,smooth=True,flip=False,out=None):
        """P[i][j] points. out(centre) gives the outside direction"""
        if out is not None:
            vote=0.
            for i in range(0,len(P)-1,max(1,(len(P)-1)//6)):
                for j in range(len(P[0])-1):
                    a,b_,c_=V(P[i][j]),V(P[i][j+1]),V(P[i+1][j+1]);d_=V(P[i+1][j]);n=(b_-a).cross(c_-a)+(c_-a).cross(d_-a);vote+=n.dot(V(out((a+b_+c_+d_)/4,i)))
            flip=vote<0
        o=len(s.v);a,b=len(P),len(P[0]);s.v+=[tuple(p) for r in P for p in r];mi=s.mi(m);fu=[u for r in U for u in r]
        for i in range(a-1):
            for j in range(b-1):
                q=[i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j]
                if flip:q=q[::-1]
                s.f.append([o+k for k in q]);s.uv+=[tuple(fu[k]) for k in q];s.m.append(mi);s.sm.append(smooth)
    def box(s,c,size,mat,rot=None,ch=.015,jit=0.,along=None):
        """chamfered box; wood grain follows the longest side"""
        sx,sy,sz=[x/2 for x in size];M=rot if rot is not None else Matrix.Identity(3);c=V(c);ch=min(ch,min(sx,sy,sz)*.45);su,sv=SC[mat];ou,ov=R.random(),R.random()
        L=along if along is not None else max(range(3),key=lambda i:size[i])
        J={}
        def corner(a,b,g):
            if (a,b,g) not in J: J[a,b,g]=V((R.uniform(-jit,jit),R.uniform(-jit,jit),R.uniform(-jit,jit)))
            return J[a,b,g]
        H=(sx,sy,sz)
        def pt(sg,ax): # corner pulled in on the two axes other than ax
            p=[sg[i]*(H[i]-(0 if i==ax else ch)) for i in range(3)];return c+M@(V(p)+corner(*sg))
        def uvof(p,ax):
            q=M.transposed()@(p-c);k=[i for i in range(3) if i!=ax]
            if L in k: l=L;w=[i for i in k if i!=L][0]
            else: w,l=k
            return (ou+q[w]/su+ax*.37,ov+q[l]/sv)
        for ax in range(3):
            a,b=[i for i in range(3) if i!=ax]
            for d in(-1,1):
                q=[]
                for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):
                    g=[0,0,0];g[ax]=d;g[a]=x;g[b]=y;q.append(pt(tuple(g),ax))
                n=(q[1]-q[0]).cross(q[2]-q[0]);w=M@V([d if i==ax else 0 for i in range(3)])
                if n.dot(w)<0:q=q[::-1]
                s.face(q,[uvof(p,ax) for p in q],mat)
        for ax in range(3): # edges along ax
            a,b=[i for i in range(3) if i!=ax]
            for x in(-1,1):
                for y in(-1,1):
                    g0=[0]*3;g0[ax]=-1;g0[a]=x;g0[b]=y;g1=list(g0);g1[ax]=1
                    q=[pt(tuple(g0),a),pt(tuple(g1),a),pt(tuple(g1),b),pt(tuple(g0),b)];w=M@V([x if i==a else y if i==b else 0 for i in range(3)]);n=(q[1]-q[0]).cross(q[2]-q[0])
                    if n.dot(w)<0:q=q[::-1]
                    s.face(q,[uvof(p,a) for p in q],mat)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):
                    q=[pt((x,y,z),0),pt((x,y,z),1),pt((x,y,z),2)];n=(q[1]-q[0]).cross(q[2]-q[0])
                    if n.dot(M@V((x,y,z)))<0:q=q[::-1]
                    s.face(q,[uvof(p,0) for p in q],mat)
    def beam(s,a,b,w,d,mat='Timber',up=(0,0,1),jit=.008,ch=.02):
        a,b=V(a),V(b);z=(b-a);l=z.length;z.normalize();u=V(up)
        if abs(z.dot(u))>.95:u=V((0,1,0))
        x=u.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed();s.box((a+b)/2,(w,d,l),mat,M,ch,jit,along=2)
    def tube(s,pts,rad,mat,n=10,cap=True,vs=None,smooth=True,wob=0):
        su,sv=vs or SC[mat];pts=[V(p) for p in pts];P=[];U=[];T=0;ref=None;off=R.random()
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if ref is None: ref=V((0,0,1)).cross(t) if abs(t.z)<.9 else V((1,0,0))
            ref=(ref-t*ref.dot(t)).normalized();bn=t.cross(ref);r=rad[i] if hasattr(rad,'__len__') else rad
            if i:T+=(p-pts[i-1]).length
            row=[];ur=[]
            for k in range(n+1):
                th=2*math.pi*k/n;rr=r*(1+wob*noise.noise(V((math.cos(th)*1.3,math.sin(th)*1.3,T*1.1+off*50))));row.append(p+ref*math.cos(th)*rr+bn*math.sin(th)*rr);ur.append((off+k/n*max(1,round(2*math.pi*r/su)) if su>.3 else k/n,T/sv))
            P.append(row);U.append(ur)
        s.grid(P,U,mat,smooth,out=lambda c,i:c-(pts[i]+pts[min(i+1,len(pts)-1)])/2)
        if cap:
            for row,fl in((P[0],True),(P[-1],False)):
                q=row[:-1];c=sum(q,V())/len(q);ax=(pts[0]-pts[1]) if fl else (pts[-1]-pts[-2]);nn=(q[1]-q[0]).cross(q[-1]-q[0]);q=q if nn.dot(ax)>0 else q[::-1];s.face(q,[((p-c).x/su+.5+(p-c).y/su,(p-c).z/sv+(p-c).y/sv) for p in q],mat)
    def card(s,p,w,h,ang,col,tilt=0,top=1.,inv=False,nup=True):
        dx=V((math.cos(ang),math.sin(ang),0))*w/2;n=V((-math.sin(ang),math.cos(ang),0))*tilt;p=V(p);u0,u1=col/8+.002,(col+1)/8-.002
        if R.random()<.5:u0,u1=u1,u0
        s.face([p-dx,p+dx,p+dx+V((0,0,h))+n,p-dx+V((0,0,h))+n],[(u0,0),(u1,0),(u1,top),(u0,top)],'Plants')
    def build(s,upn=False):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',np.array(s.uv,'f').ravel());me.polygons.foreach_set('material_index',s.m);me.polygons.foreach_set('use_smooth',s.sm)
        for m in s.mats: me.materials.append(MAT(m))
        me.update()
        if s.n in('Tree_C','Tree_D'):
            nn=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3);pi=s.mats.index('Plants');vz=np.array(s.v);c=np.array([vz[:,0].mean(),vz[:,1].mean(),vz[:,2].max()*.52]);
            for p in me.polygons:
                if p.material_index==pi:
                    for l in p.loop_indices:d=vz[me.loops[l].vertex_index]-c;d=d/(np.linalg.norm(d)+1e-6)+np.array([0,0,.35]);nn[l]=d/np.linalg.norm(d)
            me.normals_split_custom_set([tuple(x) for x in nn])
        if upn: me.normals_split_custom_set_from_vertices([(0,0,1)]*len(me.vertices))
        o=bpy.data.objects.new(s.n,me);bpy.context.scene.collection.objects.link(o);return o
TEX='/home/claude/vil/tex/'
def MAT(n):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];L=nt.links
    def im(f,c):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TEX+f,check_existing=True);t.image.colorspace_settings.name=c;return t
    if n=='Glow': p.inputs['Emission Color'].default_value=(1,.62,.25,1);p.inputs['Emission Strength'].default_value=4
    elif n=='Glass': p.inputs['Base Color'].default_value=(.05,.045,.04,1);p.inputs['Roughness'].default_value=.12
    elif n=='BlackGlass': p.inputs['Base Color'].default_value=(.01,.01,.012,1);p.inputs['Roughness'].default_value=.08
    elif n=='Plants': a=im('Plants_Albedo.png','sRGB');L.new(a.outputs[0],p.inputs['Base Color']);L.new(a.outputs[1],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.8
    else:
        a=im(n+'_Albedo.png','sRGB');L.new(a.outputs[0],p.inputs['Base Color']);b=im(n+'_Normal.png','Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');L.new(b.outputs[0],k.inputs[1]);L.new(k.outputs[0],p.inputs['Normal']);q=im(n+'_Mask.png','Non-Color');i=nt.nodes.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L.new(q.outputs[1],i.inputs[1]);L.new(i.outputs[0],p.inputs['Roughness'])
    return m
Rz=lambda a:Matrix.Rotation(a,3,'Z');Rx=lambda a:Matrix.Rotation(a,3,'X');Ry=lambda a:Matrix.Rotation(a,3,'Y')
# ------------------------------------------------------------------ houses (front faces -Y)
def wallquad(m,a,b,z0,z1,mat,n):
    a,b=V(a),V(b);l=(b-a).length;N_=max(1,int(l/1.2));su,sv=SC[mat];o=R.random()
    P=[[V((*(a+(b-a)*j/N_).xy,z0+(z1-z0)*i)) for j in range(N_+1)] for i in(0,1)];U=[[(o+l*j/N_/su,(z0+(z1-z0)*i)/sv) for j in range(N_+1)] for i in(0,1)]
    q=(P[0][1]-P[0][0]).cross(P[1][0]-P[0][0]);m.grid(P,U,mat,False,flip=q.dot(V(n))<0)
def roof(m,W,D,z,rise,oh,ogx,th=.34,sag=.16,seed=0,cy=0):
    nu,nv=28,10;hd=D/2+oh;hw=W/2+ogx;sl=math.hypot(hd,rise+rise*oh/(D/2));top=z+rise;ez=z-rise*oh/(D/2);su,sv=SC['Thatch'];off=R.random()
    def P(sd,u,v,lift):
        x=-hw+2*hw*u;y=sd*hd*v;zz=top+(ez-top)*v;zz-=sag*math.sin(math.pi*u)*(1-.5*v);zz+=.10*math.sin(v*math.pi)*1.0
        n=V((0,sd*(top-ez),hd)).normalized();b=noise.noise(V((x*.7+seed*9,y*.9+sd*3,1.5)))*.09+noise.noise(V((x*2.3+seed,y*2.1,4.)))*.035
        round_=-.12*max(0,(v-.86)/.14)**2-.08*max(0,abs(u-.5)*2-.93)/.07
        return V((x,cy+y,zz))+n*(lift+(b+round_)*(lift>0))
    for sd in(-1,1):
        G=[[P(sd,i/nu,j/nv,th) for j in range(nv+1)] for i in range(nu+1)];U=[[(off+i/nu*2*hw/su,-sl*j/nv/sv+off*.5) for j in range(nv+1)] for i in range(nu+1)];m.grid(G,U,'Thatch',True,out=lambda c,i:(0,0,1))
        B=[[P(sd,i/nu,j/2,0) for j in range(3)] for i in range(nu+1)];UB=[[(i/nu*2*hw/su,sl*j/2/sv) for j in range(3)] for i in range(nu+1)];m.grid(B,UB,'Planks',False,out=lambda c,i:(0,0,-1))
        E=[[P(sd,i/nu,1,l) for l in(0,th)] for i in range(nu+1)];UE=[[(i/nu*2*hw/su,l*.14) for l in(0,1)] for i in range(nu+1)];m.grid(E,UE,'Thatch',True,out=lambda c,i,sd=sd:(0,sd,-.3))
        for e,fl in((0,sd>0),(1,sd<0)):
            K=[[P(sd,e,j/nv,l) for l in(0,th)] for j in range(nv+1)];UK=[[(j/nv*sl/su,l*.14) for l in(0,1)] for j in range(nv+1)];m.grid(K,UK,'Thatch',True,out=lambda c,i,e=e:(1 if e else -1,0,0))
        # loose straw at the eave
        for i in range(int(2*hw/.55)):
            u=(i+.5)/int(2*hw/.55);p=P(sd,u,1,th*.45);o=V((0,sd*.05,0));w=.36;h=.34;c0,c1=.5+.003,.625-.003;q=[p+o+V((-w,0,0)),p+o+V((w,0,0)),p+o*1.6+V((w,0,-h)),p+o*1.6+V((-w,0,-h))];uv=[(c0,.25),(c1,.25),(c1,.95),(c0,.95)]
            if sd>0:q=[q[1],q[0],q[3],q[2]]
            m.face(q,uv,'Plants')
    # ridge roll
    pts=[(P(-1,i/nu,0,th)+P(1,i/nu,0,th))/2+V((0,0,-.02)) for i in range(nu+1)];m.tube(pts,[.17+.02*math.sin(i*1.7) for i in range(nu+1)],'Thatch',n=8)
    for i in range(2,nu,3): p=pts[i];m.tube([p+V((0,-.30,-.22)),p+V((0,-.12,.15)),p+V((0,.12,.15)),p+V((0,.30,-.22))],.022,'Timber',n=5)
    return top,ez
def window(m,c,w,h,n,shut=True,lit=True):
    """c centre on wall, n outward 2d dir"""
    n=V((*n,0));t=V((-n.y,n.x,0));c=V(c);M=Matrix((t,n,V((0,0,1)))).transposed();B=lambda p,s,mat='Timber',**k:m.box(c+M@V(p),s,mat,M,**k)
    q=[c+M@V((x,.03,z)) for x,z in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))];nn=(q[1]-q[0]).cross(q[2]-q[0]);q=q if nn.dot(n)>0 else q[::-1];m.face(q,[(0,0),(1,0),(1,1),(0,1)],'Glass')
    for x in(-w/2,w/2):B((x,.06,0),(.10,.16,h+.2),jit=.005)
    B((0,.06,h/2+.05),(w+.24,.17,.11),jit=.005);B((0,.10,-h/2-.05),(w+.34,.26,.10),jit=.005)
    B((0,.055,0),(.055,.07,h))
    if shut:
        for sd in(-1,1):
            a=R.uniform(.05,.5);hx=sd*(w/2+.06);Ms=M@Rz(-sd*a) if True else M;ctr=c+M@V((hx,.11,0))+Ms@V((sd*w/4,.0,0));m.box(ctr,(w/2,.035,h+.04),'Planks',Ms,jit=.004,along=2)
            for z in(-h*.3,h*.3):m.box(ctr+Ms@V((0,.03,z)),(w/2-.03,.03,.07),'Planks',Ms,along=0)
def door(m,c,w,h,n,step=True):
    n=V((*n,0));t=V((-n.y,n.x,0));c=V(c);M=Matrix((t,n,V((0,0,1)))).transposed();B=lambda p,s,mat='Timber',**k:m.box(c+M@V(p),s,mat,M,**k)
    k=5
    for i in range(k):B((-w/2+w*(i+.5)/k,.03+R.uniform(-.006,.006),h/2),(w/k-.008,.06,h),'Planks',jit=.003,along=2)
    for x in(-w/2-.09,w/2+.09):B((x,.05,h/2),(.18,.24,h+.1),jit=.008)
    B((0,.05,h+.10),(w+.5,.26,.2),jit=.01)
    for z in(h*.22,h*.78):B((-w*.06,.07,z),(w*.82,.02,.07),'Iron',ch=.004)
    m.tube([c+M@V((w*.33,.10+.0*k,h*.5+.06*math.cos(a))) +M@V((.06*math.sin(a),.02,0)) for a in [i*math.pi/6 for i in range(13)]],.010,'Iron',n=5)
    if step:B((0,.42,-.10),(w+.7,.75,.24),'Stone',ch=.04,jit=.02)
def ivy(m,a,b,z0,h,n,seed,dens=7.):
    R.seed(seed);a,b,n=V((*a,0)),V((*b,0)),V((*n,0));t=(b-a);L=t.length;t.normalize()
    for i in range(int(L*dens*1.9)):
        x=R.uniform(0,L);e=min(1,min(x,L-x)/(L*.35)+.25);hh=h*e*R.uniform(.45,1.);s=R.uniform(.55,1.0);z=z0+R.random()**1.15*max(0,hh-s*.6);c=a+t*x+n*R.uniform(.05,.16)+V((0,0,z));r=R.uniform(-.5,.5);u=(t*math.cos(r)+V((0,0,1))*math.sin(r))*s*.5;w=(V((0,0,1))*math.cos(r)-t*math.sin(r))*s*1.15;l=n*R.uniform(-.02,.14)
        u0,u1=6/8+.003,7/8-.003
        if R.random()<.5:u0,u1=u1,u0
        q=[c-u,c+u,c+u+w+l,c-u+w+l];uv=[(u0,0),(u1,0),(u1,1),(u0,1)]
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(n)<0:q=q[::-1];uv=uv[::-1]
        m.face(q,uv,'Plants')
def house(name,W,D,H=2.5,rise=None,wins=(),doorx=0.,chim=1,up=0,plinth=.45,seed=0,sign=False,back=True,lean=0):
    R.seed(seed+100);m=Mesh(name);rise=rise or D*.62;z0=plinth
    m.box((0,0,plinth/2-.25),(W+.22,D+.22,plinth+.5),'Stone',ch=.05,along=2)
    jt=.35 if up else 0;tiers=[(z0,z0+H,0)]+([(z0+H+.22,z0+H+.22+up,jt)] if up else [])
    for ti,(a,b,j) in enumerate(tiers):
        X,Y=W/2+j*.0,D/2+j;mat='Stone' if up and ti==0 else 'Plaster'
        for p,q,n in(((-X,-Y,0),(X,-Y,0),(0,-1,0)),((X,-Y,0),(X,Y,0),(1,0,0)),((X,Y,0),(-X,Y,0),(0,1,0)),((-X,Y,0),(-X,-Y,0),(-1,0,0))):
            wallquad(m,p,q,a,b,mat,n)
            if mat=='Stone':continue
            p,q,n=V(p),V(q),V(n);l=(q-p).length;d=(q-p)/l;k=max(2,round(l/1.35));o=n*.035
            for i in range(k+1):
                x=p+d*(l*i/k);th=.24 if i in(0,k) else .17
                if ti==0 and n.y<0 and abs(x.x-doorx)<.75:continue
                m.beam(V((*x.xy,a))+o,V((*x.xy,b))+o,th,.16)
            m.beam(V((*p.xy,a+.09))+o*1.3,V((*q.xy,a+.09))+o*1.3,.17,.2);m.beam(V((*p.xy,b-.1))+o*1.5,V((*q.xy,b-.1))+o*1.5,.18,.22);zz=a+(b-a)*.52
            for i in range(k):
                xa,xb=p+d*(l*i/k),p+d*(l*(i+1)/k);mid=(xa+xb)/2
                if ti==0 and n.y<0 and abs(mid.x-doorx)<1.2:continue
                if i in(0,k-1):
                    s_,e_=(xa,xb) if i else (xb,xa);m.beam(V((*s_.xy,a+.15))+o*.8,V((*e_.xy,b-.2))+o*.8,.14,.12)
        if ti==0 and up:
            for i in range(int(W/.8)+1): x=-W/2+W*i/int(W/.8);m.beam((x,-D/2-jt-.12,b+.11),(x,D/2+jt+.12,b+.11),.16,.2)
            for sd in(-1,1):m.beam((-W/2-.05,sd*(D/2+jt),b+.24),(W/2+.05,sd*(D/2+jt),b+.24),.2,.2)
    zt=tiers[-1][1];DD=D+2*jt
    for sd in(-1,1): # gables
        x=sd*W/2;g=[V((x,-DD/2,zt)),V((x,DD/2,zt)),V((x,0,zt+rise))];g=g if (g[1]-g[0]).cross(g[2]-g[0]).x*sd>0 else g[::-1];m.face(g,[(p.y/3.2,p.z/3.2) for p in g],'Plaster');o=V((sd*.035,0,0))
        for s2 in(-1,1):m.beam(V((x,s2*DD/2,zt))+o,V((x,0,zt+rise))+o,.2,.15,up=(1,0,0))
        m.beam(V((x,0,zt))+o,V((x,0,zt+rise-.1))+o,.18,.14);yy=DD/2*.5;m.beam(V((x,-yy,zt+rise*.5))+o,V((x,yy,zt+rise*.5))+o,.15,.14,up=(1,0,0))
        for s2 in(-1,1):m.beam(V((x,s2*yy,zt))+o,V((x,s2*yy,zt+rise*.5))+o,.14,.13)
        if up:window(m,(x,0.42*1.0*DD*.25,zt+rise*.24),.5,.6,(sd,0),shut=False)
    roof(m,W,DD,zt,rise,.55,.5,seed=seed)
    door(m,(doorx,-D/2,z0),1.05,2.05,(0,-1))
    for side,x,zc,w,h in wins:
        j=jt if zc>z0+H else 0;n={'f':(0,-1),'b':(0,1),'l':(-1,0),'r':(1,0)}[side];p=(x,-D/2-j,zc) if side=='f' else (x,D/2+j,zc) if side=='b' else (-W/2,x,zc) if side=='l' else (W/2,x,zc);window(m,p,w,h,n)
    for k in range(chim):
        cx=(W/2+.28)*(1 if k==0 else -1);ht=zt+rise+.7;cyy=D*.12;m.box((cx,cyy,ht*.28),(.85,1.5,ht*.56+.3),'Stone',ch=.05,along=2,jit=.02);m.box((cx,cyy,ht*.62),(.68,1.0,ht*.5),'Stone',ch=.05,along=2,jit=.02);m.box((cx,cyy,ht*.9),(.6,.62,ht*.24),'Stone',ch=.04,along=2,jit=.015);m.box((cx,cyy,ht*1.02),(.74,.76,.14),'Stone',ch=.03,along=0)
    if name=='Inn':ivy(m,(-W/2-.05,-D/2-.10),(-W/2+2.3,-D/2-.10),0,4.6,(0,-1),501,9);ivy(m,(W/2+.06,D/2-.2),(W/2+.06,.2),0,5.4,(1,0),502,8)
    if name=='House_A':ivy(m,(-W/2-.08,D/2-.3),(-W/2-.08,-D/2+.9),0,2.7,(-1,0),503,8)
    if name=='House_B':ivy(m,(W/2-1.3,-D/2-.10),(W/2+.05,-D/2-.10),0,2.5,(0,-1),504,9);ivy(m,(W/2+.08,-D/2),(W/2+.08,.2),0,3.0,(1,0),505,8)
    if name=='House_C':ivy(m,(-W/2,D/2+.10),(W/2-1.5,D/2+.10),0,2.5,(0,1),506,7)
    if sign:
        a=V((doorx+1.25,-D/2-.1,z0+2.35));m.beam(a,a+V((0,-1.25,0)),.09,.09);m.beam(a+V((0,0,-.5)),a+V((0,-.7,0)),.07,.07);c=a+V((0,-.85,-.52));m.box(c,(.05,.75,.6),'Planks',along=2)
        for y in(-.28,.28):m.tube([c+V((0,y,.3)),c+V((0,y,.5))],.012,'Iron',n=5)
    return m.build()
def inn(): return house('Inn',11,6.4,2.7,wins=[('f',-3.9,1.75,1.1,1.0),('f',-1.9,1.75,1.0,1.0),('f',3.7,1.75,1.3,1.0),('f',-3.6,4.5,.9,1.05),('f',-.9,4.5,.9,1.05),('f',1.8,4.5,.9,1.05),('f',4.4,4.5,.8,1.05),('b',-2.6,1.75,1,1),('b',2.4,1.75,1,1),('b',-3,4.5,.9,1),('b',3,4.5,.9,1),('l',0,1.75,1,1),('r',-1.9,4.5,.8,1)],doorx=.9,chim=2,up=2.35,plinth=.5,seed=1,sign=True)
def houses():
    inn()
    house('House_A',6.6,5.0,2.45,wins=[('f',-2.0,1.75,.95,.9),('f',2.1,1.75,.95,.9),('b',-1.4,1.75,.9,.9),('l',0,1.75,.9,.9)],doorx=.1,seed=2)
    house('House_B',8.0,5.4,2.5,wins=[('f',-2.7,1.8,1.2,1.0),('f',-.7,1.8,1.2,1.0),('b',1.4,1.8,.9,.9),('l',.6,1.8,.9,.9),('r',-1.5,1.8,.9,.9)],doorx=2.0,seed=3,sign=True)
    house('House_C',5.6,4.6,2.3,wins=[('f',1.5,1.65,.9,.85),('b',0,1.65,.8,.85),('r',-1.2,1.65,.8,.85)],doorx=-1.0,seed=4,rise=3.2)
# ------------------------------------------------------------------ things
def shed():
    R.seed(31);m=Mesh('Fish_Shed');W,D=7,4.2
    for x in(-3.4,-1.15,1.15,3.4):
        for y,h in((-2,2.5),(2,2.5)):m.beam((x,y,-.2),(x,y,h),.2,.2)
    for i in range(22):
        x=-3.4+6.8*(i+.5)/22;m.box((x,2.06,1.2),(.30,.035,2.5+R.uniform(-.05,.1)),'DockWood',jit=.01,along=2)
    for sd in(-1,1):
        for i in range(12):y=-1.95+3.9*(i+.5)/12;m.box((sd*3.5,y,1.2),(.035,.31,2.5+R.uniform(-.05,.1)),'DockWood',jit=.01,along=2)
    for y in(-2,2):m.beam((-3.7,y,2.5),(3.7,y,2.5),.2,.2)
    for x in(-3.4,0,3.4):
        for s in(-1,1):m.beam((x,s*2.2,2.45),(x,0,4.2),.15,.15)
    roof(m,W,D,2.6,1.75,.45,.35,th=.26,seed=31)
    for k in range(3):
        z=1.9;m.beam((-3.3,-.8+k*.8,z),(3.3,-.8+k*.8,z),.06,.06)
    m.build()
def boat(name,L,B,H,flat=False,seed=5):
    R.seed(seed);m=Mesh(name);n=18;k=7;out=[];inn_=[]
    for i in range(n+1):
        t=i/n*2-1;w=B/2*(1-abs(t)**(6 if flat else 2.6)*(.25 if flat else .97));sh=H*(1+.35*t*t*(0.35 if flat else 1));r=[];r2=[]
        for j in range(k+1):
            a=j/k*2-1;x=w*math.copysign(abs(a)**.75,a);z=sh*(abs(a)**(5 if flat else 2.4))+(.16*abs(t)**3*H if not flat else .2*max(0,abs(t)-.75)*4*H)
            r.append(V((x,t*L/2,z)));r2.append(V((x*.95,t*L/2*.985,z+.05 if abs(a)<.99 else z)))
        out.append(r);inn_.append(r2)
    U=[[(j/k*B*1.4/1.8,i/n*L/2.6) for j in range(k+1)] for i in range(n+1)];m.grid(out,U,'DockWood',True,out=lambda c,i:(c.x,0,c.z-H*1.2));m.grid(inn_,U,'DockWood',True,out=lambda c,i:(-c.x,0,H*1.2-c.z))
    for sd in(0,-1):m.tube([out[i][sd] for i in range(n+1)],.045,'Timber',n=6)
    for t in((-.45,0.05,.5) if not flat else ()):
        i=int((t+1)/2*n);a,b=out[i][0],out[i][-1];m.box(((a+b)/2)-V((0,0,.10)),((b-a).length*.96,.26,.045),'DockWood',along=0)
    if flat:
        for i in range(15):y=-L/2*.82+L*.82*(i+.5)/15;m.box((0,y,.14),(B*.9,L*.82/15-.015,.05),'DockWood',jit=.006,along=0)
        for sd in(-1,1):
            for y in(-L*.36,0,L*.36):m.beam((sd*B*.47,y,.1),(sd*B*.47,y,1.15),.09,.09)
            m.beam((sd*B*.47,-L*.38,1.1),(sd*B*.47,L*.38,1.1),.07,.07)
        m.tube([(B*.47,L*.2,1.1),(B*.47,L*.2,2.0)],.05,'Timber',n=8)
    else:
        for sd in(-1,1):m.tube([(sd*.18,-L*.32,H*.8),(sd*.10,L*.30,H*.72)],.022,'Timber',n=6)
    m.build()
def dock():
    R.seed(41);m=Mesh('Dock');L=15;W=2.8
    for i in range(int(L/.235)):
        y=-(i+.5)*.235
        if i in(23,44):continue
        m.box((R.uniform(-.05,.05),y,.0+R.uniform(-.008,.008)),(W+R.uniform(-.12,.12),.215,.055),'DockWood',Rz(R.uniform(-.012,.012)),jit=.006,along=0)
    for x in(-1.1,0,1.1):m.beam((x,.4,-.13),(x,-L,-.13),.17,.2,'DockWood')
    for i in range(7):
        y=-.8-i*2.3
        for sd in(-1,1):
            h=R.uniform(.75,1.1) if i%2==0 else .02;m.tube([(sd*1.42,y,-3.6),(sd*1.42,y,-.2),(sd*1.42+R.uniform(-.03,.03),y,h)],[.15,.14,.125],'Bark' if 0 else 'DockWood',n=10,wob=.12)
            if i%2==0:m.tube([(sd*1.42+.15*math.cos(a),y+.15*math.sin(a),h*.55+a*.008) for a in [k*.5 for k in range(38)]],.022,'Rope',n=6,vs=(.1,.25))
        m.beam((-1.5,y,-.3),(1.5,y,-.3),.14,.16,'DockWood')
    for a,b in((0,2),(2,4),(4,6)):
        for sd in(1,):
            p,q=V((sd*1.42,-.8-a*2.3,.62)),V((sd*1.42,-.8-b*2.3,.62));m.tube([p.lerp(q,t/10)-V((0,0,.28*math.sin(math.pi*t/10))) for t in range(11)],.024,'Rope',n=6,vs=(.1,.25))
    m.tube([(.75+.24*math.cos(a)*(1-a*.004),-L+1.0+.24*math.sin(a)*(1-a*.004),.05+a*.006) for a in [k*.35 for k in range(110)]],.026,'Rope',n=6,vs=(.1,.25));m.build()
def post():
    R.seed(43);m=Mesh('Ferry_Post');m.tube([(0,0,-3),(0,0,.4),(.04,0,1.9)],[.2,.19,.16],'DockWood',n=12,wob=.12);m.tube([(.19*math.cos(a),.19*math.sin(a),1.25+a*.009) for a in [k*.45 for k in range(60)]],.03,'Rope',n=6,vs=(.1,.25));m.tube([(.19,0,1.3),(.32,.05,1.0),(.30,.08,.55),(.34,.1,.2)],.03,'Rope',n=6,vs=(.1,.25));m.tube([(0,0,1.75),(0,0,1.83)],.2,'Iron',n=12);m.build()
def well():
    R.seed(44);m=Mesh('Well');n=14
    for c in range(4):
        for k in range(n):
            a=(k+.5*(c%2))/n*2*math.pi;r=.98;m.box((r*math.cos(a),r*math.sin(a),.11+c*.215),(.36,2*math.pi*r/n-.015,.21),'Stone',Rz(a),ch=.035,jit=.02,along=1)
    for k in range(n):a=(k+.25)/n*2*math.pi;m.box((1.0*math.cos(a),1.0*math.sin(a),.93),(.5,2*math.pi*1.03/n-.012,.12),'Stone',Rz(a),ch=.03,jit=.012,along=1)
    m.face([(.8*math.cos(a),.8*math.sin(a),.15) for a in [i/16*2*math.pi for i in range(16)]],[(0,0)]*16,'BlackGlass')
    for sd in(-1,1):m.beam((sd*1.12,0,-.1),(sd*1.12,0,2.5),.17,.17);m.beam((sd*1.12,0,1.9),(sd*1.12,.65,2.5),.1,.1);m.beam((sd*1.12,0,1.9),(sd*1.12,-.65,2.5),.1,.1)
    roof(m,2.5,1.7,2.45,.95,.28,.25,th=.2,sag=.05,seed=44)
    m.tube([(-1.25,0,1.55),(1.35,0,1.55)],.07,'Timber',n=10);m.tube([(-.25+.012*i,.085*math.cos(i*.9),1.55+.085*math.sin(i*.9)) for i in range(45)],.018,'Rope',n=5,vs=(.1,.25));m.tube([(.2,-.08,1.55),(.2,-.08,1.12)],.016,'Rope',n=5,vs=(.1,.25))
    m.tube([(1.35,0,1.55),(1.42,0,1.55),(1.42,0,1.2),(1.62,0,1.2)],.022,'Iron',n=6);bucket(m,(.2,-.08,.80));m.build()
def bucket(m,c):
    c=V(c);m.tube([c,c+V((0,0,.3))],[.13,.165],'DockWood',n=12,smooth=False)
    for z,r in((.06,.142),(.24,.162)):m.tube([c+V((0,0,z)),c+V((0,0,z+.025))],r,'Iron',n=12)
    m.tube([c+V((.165*math.cos(a),0,.28+.13*math.sin(a))) for a in [i*math.pi/8 for i in range(9)]],.009,'Iron',n=5)
def barrel():
    R.seed(45);m=Mesh('Barrel');H=.95;n=16;P=[];U=[]
    for i in range(9):t=i/8;r=.30+.085*math.sin(math.pi*t);P.append([V((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),H*t)) for k in range(n+1)]);U.append([(k/n,H*t/2.2) for k in range(n+1)])
    m.grid(P,U,'Planks',True,out=lambda c,i:(c.x,c.y,0));q=[V((.28*math.cos(2*math.pi*k/n),.28*math.sin(2*math.pi*k/n),H-.04)) for k in range(n)];m.face(q,[(p.x/2,p.y/2) for p in q],'Planks');m.tube([(0,0,H-.05),(0,0,H)],.302,'Planks',n=n,cap=False)
    for z in(.08,.28,.67,.87):r=.306+.085*math.sin(math.pi*z/H);m.tube([(0,0,z-.022),(0,0,z+.022)],r,'Iron',n=n)
    m.build()
def crate():
    R.seed(46);m=Mesh('Crate');s=.75
    for ax in range(2):
        for d in(-1,1):
            for k in range(4):z=s*(k+.5)/4;M=Rz(ax*math.pi/2);m.box(M@V((0,d*s/2,z)),(s,.028,s/4-.012),'DockWood',M,jit=.004,along=0)
            M=Rz(ax*math.pi/2)
            for x in(-s/2+.05,s/2-.05):m.box(M@V((x,d*(s/2+.02),s/2)),(.09,.028,s),'DockWood',M,along=2)
    for k in range(4):m.box((-s/2+s*(k+.5)/4,0,s-.015),(s/4-.01,s,.028),'DockWood',jit=.004,along=1)
    m.build()
def fence():
    R.seed(47);m=Mesh('Fence')
    for x in(-1.5,0,):m.tube([(x,0,-.3),(x+R.uniform(-.03,.03),R.uniform(-.03,.03),1.05+R.uniform(-.08,.08))],[.07,.055],'Bark',n=8,wob=.2)
    for z in(.42,.82):m.tube([(-1.6,.05,z+R.uniform(-.05,.05)),(0,.07,z+R.uniform(-.06,.06)),(1.6,.05,z+R.uniform(-.05,.05))],[.045,.05,.04],'Bark',n=7,wob=.2)
    m.build()
def lantern():
    R.seed(48);m=Mesh('Lantern_Post');m.beam((0,0,-.4),(0,0,2.7),.14,.14);m.beam((0,0,2.55),(0,-.65,2.55),.09,.09);m.beam((0,0,2.1),(0,-.42,2.5),.07,.07);c=V((0,-.55,2.18));m.tube([c+V((0,0,.3)),c+V((0,0,.2))],.012,'Iron',n=5)
    m.tube([c+V((0,0,.12)),c+V((0,0,.2))],[.13,.02],'Iron',n=8);m.tube([c+V((0,0,-.14)),c+V((0,0,-.11))],.12,'Iron',n=8);m.tube([c+V((0,0,-.10)),c+V((0,0,.11))],.085,'Glow',n=8)
    for k in range(4):a=k*math.pi/2+.4;m.tube([c+V((.11*math.cos(a),.11*math.sin(a),-.12)),c+V((.11*math.cos(a),.11*math.sin(a),.13))],.009,'Iron',n=4)
    m.build()
def cart():
    R.seed(49);m=Mesh('Cart')
    for i in range(6):m.box((-.6+1.2*(i+.5)/6,0,.75),(.19,2.2,.04),'DockWood',jit=.005,along=1)
    for sd in(-1,1):
        for k in range(2):m.box((sd*.62,0,.88+k*.19),(.035,2.2,.17),'DockWood',jit=.006,along=1)
        for y in(-1,0,1):m.beam((sd*.66,y,.7),(sd*.66,y,1.2),.06,.06)
        m.tube([(sd*.5,-1.0,.7),(sd*.45,-2.6,.62)],.04,'Timber',n=7);x=sd*.82;n=20
        m.tube([(x,.25+.52*math.cos(a),.55+.52*math.sin(a)) for a in [i/n*2*math.pi for i in range(n+1)]],.05,'Timber',n=6,cap=False);m.tube([(x-.07,.25,.55),(x+.07,.25,.55)],.09,'Timber',n=10)
        for k in range(8):a=k/8*2*math.pi;m.beam((x,.25,.55),(x,.25+.5*math.cos(a),.55+.5*math.sin(a)),.045,.045)
    m.tube([(-.85,.25,.55),(.85,.25,.55)],.035,'Iron',n=8);m.build()
def bonfire():
    R.seed(50);m=Mesh('Bonfire')
    for k in range(18):a=k/18*2*math.pi+R.uniform(-.1,.1);r=1.0;m.tube([(r*math.cos(a),r*math.sin(a),0),(.10*math.cos(a+.5),.10*math.sin(a+.5),1.35+R.uniform(-.2,.3))],[.07*R.uniform(.7,1.3),.045],'Bark',n=7,wob=.2)
    for k in range(16):a=k/16*2*math.pi;s=R.uniform(.22,.34);m.box((1.4*math.cos(a),1.4*math.sin(a),.06),(s,s*1.2,s*.8),'Stone',Rz(a+R.uniform(-.3,.3)),ch=.07,jit=.04)
    m.build();m=Mesh('Bench');m.box((0,0,.43),(1.9,.38,.07),'DockWood',jit=.008,along=0)
    for x in(-.7,.7):m.box((x,0,.2),(.09,.34,.42),'DockWood',jit=.006,along=2)
    m.build()
def rack():
    R.seed(51);m=Mesh('Fish_Rack')
    for x in(-1.6,1.6):
        for s in(-1,1):m.beam((x,s*.6,-.1),(x,-s*.08,1.95),.07,.07,'DockWood')
    for z,y in((1.85,0),(1.35,.22),(1.35,-.22)):m.tube([(-1.9,y,z),(1.9,y,z)],.03,'Timber',n=6)
    for z,y in((1.85,0),(1.35,.22),(1.35,-.22)):
        for i in range(13):
            x=-1.5+3.0*i/12+R.uniform(-.04,.04)
            if R.random()<.2:continue
            L=R.uniform(.28,.4);P=[V((x,y,z-.03)),V((x,y,z-.08)),V((x,y,z-.08-L*.45)),V((x,y,z-.08-L*.85)),V((x,y,z-.1-L))];m.tube(P,[.008,.03,.045,.014,.04],'Iron',n=6)
    m.build()
def tree(name,seed,h=6.5,leaves=0):
    R.seed(seed);m=Mesh(name)
    def br(p,d,r,L,lv):
        n=6 if lv<2 else 4;pts=[V(p)];rr=[r];dd=V(d).normalized()
        for i in range(n):
            dd=(dd+V((R.gauss(0,.17),R.gauss(0,.17),R.gauss(.02 if lv<2 else -.10,.12)))).normalized();pts.append(pts[-1]+dd*L/n);rr.append(r*(1-.62*(i+1)/n))
        m.tube(pts,rr,'Bark',n=[12,8,6,4,3][lv],wob=.25 if lv<2 else 0)
        if leaves and lv>=2:
            for i in range(1 if lv==2 else 2):
                if R.random()>leaves:continue
                q=pts[R.randrange(2 if lv>2 else 3,n+1)];s=R.uniform(.55,1.0);a=R.uniform(0,6.28);u=V((math.cos(a),math.sin(a),R.uniform(-.25,.25))).normalized();w=(dd*.8+V((R.gauss(0,.5),R.gauss(0,.5),R.uniform(-.2,.7)))).normalized();u=(u-w*u.dot(w)).normalized();u0,u1=5/8+.003,6/8-.003;c=[q-u*s*.5,q+u*s*.5,q+u*s*.5+w*s*1.5,q-u*s*.5+w*s*1.5];m.face(c,[(u0,0),(u1,0),(u1,.78),(u0,.78)],'Plants')
        if lv>=4:return
        k=[6,5,4,3][lv]
        for i in range(k):
            t=R.uniform(.35 if lv==0 else .2,1);j=min(n-1,int(t*n));q=pts[j].lerp(pts[j+1],t*n-j);a=R.uniform(0,6.28);e=R.uniform(.5,1.0);sd=V((math.cos(a),math.sin(a),R.uniform(-.1,.5))).normalized();br(q,(dd*(1-e*.6)+sd*e),rr[j]*R.uniform(.5,.72),L*R.uniform(.5,.7),lv+1)
    br((0,0,-.3),(R.uniform(-.2,.2),R.uniform(-.2,.2),1),.30,h*.62,0)
    for k in range(5):a=k*1.257+R.random();m.tube([(0,0,.35),(.35*math.cos(a),.35*math.sin(a),.08),(.85*math.cos(a+.2),.85*math.sin(a+.2),-.15)],[.2,.12,.04],'Bark',n=7)
    m.build()
def stairs():
    R.seed(52);m=Mesh('White_Stairs');n=30;st,ru=.18,.36;W=4.6
    for i in range(n):m.box((0,i*ru,(i+1)*st-.09 if i<2 else (i+1)*st-.09),(W,ru+.06,st),'Marble',ch=.018,jit=.006,along=0)
    top=n*st;Ly=n*ru
    for sd in(-1,1): # sides: broken underneath, the stairs hang in the air
        P=[V((sd*W/2,-.18,0)),V((sd*W/2,Ly,top-.1)),V((sd*W/2,Ly,top-.9))];k=9;lo=[V((sd*W/2*(.96),Ly*(1-t/k)-.0,max(-.2,(top*(1-t/k))-.75-.35*R.random()))) for t in range(k+1)];hi=[V((sd*W/2,Ly*(1-t/k)-.18*(t/k),max(0,top*(1-t/k)-.08))) for t in range(k+1)]
        m.grid([[a,b] for a,b in zip(lo,hi)],[[(a.y/3,a.z/3),(b.y/3,b.z/3)] for a,b in zip(lo,hi)],'Marble',False,out=lambda c,i,sd=sd:(sd,0,0))
        if sd<0:ll=lo
    m.grid([[a,b] for a,b in zip(ll,lo)],[[(a.x/3,a.y/3),(b.x/3,b.y/3)] for a,b in zip(ll,lo)],'Marble',False,out=lambda c,i:(0,0,-1))
    m.box((0,Ly+1.3,top-.2),(W+.6,3.0,.4),'Marble',ch=.03,along=0)
    for sd in(-1,1):
        x=sd*1.45;y=Ly+1.6;m.box((x,y,top+.15),(.85,.85,.3),'Marble',ch=.04);nF=20;P=[];U=[]
        for i in range(9):
            t=i/8;r=.30*(1-.12*t);P.append([V((x+r*(1-.07*(k%2))*math.cos(2*math.pi*k/40),y+r*(1-.07*(k%2))*math.sin(2*math.pi*k/40),top+.3+3.6*t)) for k in range(41)]);U.append([(k/40*.7,3.6*t/3) for k in range(41)])
        m.grid(P,U,'Marble',True,out=lambda c,i,x=x,y=y:(c.x-x,c.y-y,0));m.box((x,y,top+4.02),(.85,.85,.26),'Marble',ch=.05)
        for k in range(0,n,10):p=V((sd*(W/2+.02),k*ru+.1,(k+1)*st));m.box(p+V((0,0,.45)),(.42,.42,.9),'Marble',ch=.03);m.box(p+V((0,0,.95)),(.52,.52,.12),'Marble',ch=.03)
    m.box((0,Ly+1.6,top+4.4),(4.0,.95,.5),'Marble',ch=.04,along=0);m.box((0,Ly+1.6,top+4.75),(4.5,1.15,.2),'Marble',ch=.04,along=0)
    for sd in(-1,1):m.box((sd*.82,Ly+1.75,top+1.95),(.22,.4,3.5),'Marble',ch=.03,along=2)
    m.box((0,Ly+1.75,top+3.8),(1.86,.4,.25),'Marble',ch=.03,along=0);q=[V((x,Ly+1.75,top+z)) for x,z in((-.72,.2),(.72,.2),(.72,3.7),(-.72,3.7))];m.face([V((p.x,p.y+.02,p.z)) for p in q[::-1]],[(0,0)]*4,'Glow');m.face(q,[(0,0),(1,0),(1,1),(0,1)],'Glow');m.build()
def spire():
    R.seed(53);m=Mesh('The_Spire');n=7;P=[];U=[]
    for i in range(41):
        t=i/40;r=(26*(1-t)**1.25+1.2)*(1+.06*(i%4==0));tw=t*1.6;P.append([V((r*(1+.16*(k%2))*math.cos(2*math.pi*k/(2*n)+tw),r*(1+.16*(k%2))*math.sin(2*math.pi*k/(2*n)+tw),-5+330*t)) for k in range(2*n+1)]);U.append([(k/7,t*30) for k in range(2*n+1)])
    m.grid(P,U,'BlackGlass',False,out=lambda c,i:(c.x,c.y,0));m.build()
def rock(name,seed,sx,sy,sz):
    R.seed(seed);m=Mesh(name);a,b=14,9;P=[];U=[]
    for i in range(b+1):
        th=math.pi*i/b;row=[];ur=[]
        for j in range(a+1):
            ph=2*math.pi*(j%a)/a;d=V((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));r=1+.32*noise.noise(d*1.3+V((seed,0,0)))+.16*noise.noise(d*3.1+V((0,seed,0)))
            f=max(abs(d.x),abs(d.y),abs(d.z));r*=.72+.28/f;row.append(V((d.x*sx*r,d.y*sy*r,d.z*sz*r)));ur.append((2*math.pi*j/a*sx/2.4,th*sx/2.4))
        P.append(row);U.append(ur)
    m.grid(P,U,'Rock',True,out=lambda c,i:c);m.build()
def woodpile():
    R.seed(71);m=Mesh('Wood_Pile')
    for row in range(6):
        for i in range(15-(row%2)):
            r=R.uniform(.075,.10);x=-1.25+(i+.5*(row%2))*.178;z=.10+row*.152;y=R.uniform(-.05,.05);L=.27;m.tube([(x,y-L,z),(x,y+L,z)],r,'Bark',n=8,wob=.15,cap=False)
            for s in(-1,1):
                q=[V((x+r*.97*math.cos(t*math.pi/4),y+s*(L-.004),z+r*.97*math.sin(t*math.pi/4))) for t in range(8)];q=q if (q[1]-q[0]).cross(q[2]-q[0]).y*s>0 else q[::-1];m.face(q,[((p.x-x)*.8+i*.13,(p.z-z)*.25+row*.1) for p in q],'Planks')
    for x in(-1.42,1.42):
        for y in(-.18,.18):m.beam((x,y,-.15),(x,y,1.15),.07,.07)
    m.build()
def sacks():
    R.seed(72);m=Mesh('Sacks')
    for cx,cy,cz,yaw,til in((0,0,.0,.2,0),(.52,.08,0,1.1,0),(.25,.42,0,.6,0),(.26,.12,.40,.9,.9)):
        n=14;P=[];U=[];M=Rz(yaw)@Rx(til)
        for i in range(11):
            t=i/10;r=.25*(math.sin(math.pi*min(1,t*1.12))**.45 if t<.86 else .42-(t-.86)*1.2)*(1 if t>.02 else .5);r=max(r,.05);P.append([V((cx,cy,cz+.0))+M@V((r*(1+.10*noise.noise(V((math.cos(a)*2,t*5,cx*9))))*math.cos(a),r*.85*(1+.12*noise.noise(V((math.sin(a)*2,t*4,cy*9))))*math.sin(a),.62*t)) for a in [2*math.pi*(j%n)/n for j in range(n+1)]]);U.append([(j/n*1.0,t*.5) for j in range(n+1)])
        c0=V((cx,cy,cz))+M@V((0,0,.3));m.grid(P,U,'Sackcloth',True,out=lambda c,i,c0=c0:c-c0);p=V((cx,cy,cz))+M@V((0,0,.54));m.tube([p+M@V((.085*math.cos(a),.075*math.sin(a),0)) for a in [k*.6 for k in range(12)]],.014,'Rope',n=5,vs=(.1,.25))
    m.build()
def hay():
    R.seed(73);m=Mesh('Hay_Heap');a,b=26,9;P=[];U=[]
    for i in range(b+1):
        t=i/b;row=[];ur=[]
        for j in range(a+1):
            ph=2*math.pi*(j%a)/a;r=1.35*t**.8*(1+.16*noise.noise(V((math.cos(ph)*1.5,math.sin(ph)*1.5,t*2))));z=1.05*(1-t**1.9)+.07*noise.noise(V((r*math.cos(ph)*2.5,r*math.sin(ph)*2.5,0)));row.append(V((r*math.cos(ph),r*math.sin(ph),z)));ur.append((j/a*2.6,-t*.75))
        P.append(row);U.append(ur)
    m.grid(P,U,'Thatch',True,out=lambda c,i:(0,0,1))
    for k in range(0):
        ph=R.uniform(0,6.28);t=R.uniform(.3,1);m.card((1.3*t**.8*math.cos(ph),1.3*t**.8*math.sin(ph),1.05*(1-t**1.9)-.12),.5,.32,R.uniform(0,3.1),3,tilt=R.uniform(-.2,.2))
    m.beam((.3,-.3,.4),(.75,-1.0,1.75),.045,.045);m.build()
ALL=[woodpile,sacks,hay,lambda:rock('Rock_A',81,.42,.34,.26),lambda:rock('Rock_B',82,.24,.28,.17),lambda:rock('Rock_C',83,.8,.6,.5),houses,shed,lambda:boat('Ferry',5.2,2.3,.62,True),lambda:boat('Small_Boat',3.6,1.25,.5),dock,post,well,barrel,crate,fence,lantern,cart,bonfire,rack,lambda:tree('Tree_A',61),lambda:tree('Tree_B',67,5.2),lambda:tree('Tree_C',74,8.6,.5),lambda:tree('Tree_D',79,7.2,.33),stairs,spire]
def build_all():
    for f in ALL:f()
