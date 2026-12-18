import sys,math,random;sys.path[:0]=['/home/claude/big','/home/claude/vil']
import bpy;bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib.blend')
import bld;from bld import MAT,TX;from mathutils import Vector as V,Matrix
R=random.Random(1);sc=bpy.context.scene
# ---------- crops: rows of cards, 3 x 3 metres, very light
def cardmat(n):
    m=bpy.data.materials.new('P_'+n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+('Grass_Short' if n=='Grass' else n)+'.png');nt.links.new(t.outputs[0],p.inputs['Base Color']);nt.links.new(t.outputs[1],p.inputs['Alpha']);p.inputs['Roughness'].default_value=1.;p.inputs['Specular IOR Level'].default_value=.0;u=nt.nodes.new('ShaderNodeCombineXYZ');u.name='Up';u.inputs[2].default_value=1;nt.links.new(u.outputs[0],p.inputs['Normal']);return m
for n,H,nr in(('Wheat',1.12,8),('Barley',1.0,8),('Oats',1.1,8),('Turnip',.5,5),('Hay',.72,9),('Grass',.30,9)):
    v=[];f=[];uv=[]
    def strip(a,b,h,u0):
        N=3
        for i in range(N):
            p=[a.lerp(b,i/N),a.lerp(b,(i+1)/N)];k=len(v);l=V((R.uniform(-.1,.1),R.uniform(-.1,.1),0));v.extend([p[0],p[1],p[1]+l+V((0,0,h)),p[0]+l+V((0,0,h))]);f.append((k,k+1,k+2,k+3));uv.extend([(u0+i/N*.75,0),(u0+(i+1)/N*.75,0),(u0+(i+1)/N*.75,1),(u0+i/N*.75,1)])
    if n=='Grass':
        for i in range(34):
            r=1.15*math.sqrt(R.random());a=R.random()*6.283;b=R.random()*3.14;w_=R.uniform(.5,.9);h_=R.uniform(.20,.46)*(1.15-.6*r/1.15);c=V((r*math.cos(a),r*math.sin(a),0));d=V((math.cos(b),math.sin(b),0))*w_/2;l=V((R.uniform(-.06,.06),R.uniform(-.06,.06),h_));k=len(v);u0=R.random();v.extend([c-d,c+d,c+d+l,c-d+l]);f.append((k,k+1,k+2,k+3));uv.extend([(u0,0),(u0+w_/2.6,0),(u0+w_/2.6,1),(u0,1)])
        nr=0
    for i in range(nr):x=-1.5+(i+.5)*3/nr+R.uniform(-.05,.05);strip(V((x,-1.6,0)),V((x+R.uniform(-.08,.08),1.6,0)),H*R.uniform(.93,1.07),R.random())
    for i in range(4 if n not in('Turnip','Grass') else 0):y=-1.5+(i+.5)*.75;strip(V((-1.6,y,0)),V((1.6,y+R.uniform(-.2,.2),0)),H*R.uniform(.9,1.0),R.random())
    me=bpy.data.meshes.new('Crop_'+n);me.from_pydata(v,[],f);ul=me.uv_layers.new(name='UVMap')
    for i,u in enumerate(uv):ul.data[i].uv=u
    me.materials.append(cardmat(n));me.normals_split_custom_set_from_vertices([(0,0,1)]*len(v));sc.collection.objects.link(bpy.data.objects.new('Crop_'+n,me))
for k in 'AC': # low thick hedge plants made from the bushes
    q=bpy.data.objects['Bush_'+k];m2=q.data.copy();m2.name='Hedge_'+k;[setattr(a.co,'z',a.co.z*.62) for a in m2.vertices];sc.collection.objects.link(bpy.data.objects.new('Hedge_'+k,m2))
# ---------- foundations: the outline of each house goes on down into the ground, so nothing hangs in the air on a slope
import cv2,numpy as np,bmesh
SK=dict(Guild_House=.75,Long_House=.6,Tower_House=.75,Roadside_Tavern=.35,Saw_Mill=.35)
FND=['Guild_House','Long_House','Manor_House','Tower_House','Roadside_Tavern','Saw_Mill','Cottage_Timber','Cottage_Stone','Cottage_Timber_Open','Cottage_Stone_Open','Tall_House','Barn','Inn','Village_Gate','Garden_Shed','Row_Houses','Bakery','Smithy','Post_House','Pells_House','Ashgrove_House','Chapel','Ruined_Cottage','Log_House','Log_Shack']
for n in FND:
    o=bpy.data.objects.get(n)
    if not o:print('no',n);continue
    me=o.data;c=.04;big=SK.get(n);z0,z1=(0.0,big+.25) if big else (-.15,.12);co=[v.co for v in me.vertices];x0=min(p.x for p in co)-2;y0=min(p.y for p in co)-2;w_=int((max(p.x for p in co)+2-x0)/c);h_=int((max(p.y for p in co)+2-y0)/c);im=np.zeros((h_,w_),'u1')
    skip={i for i,m in enumerate(me.materials) if m and m.name in('Plants','Ivy','Glass')}
    for p in me.polygons:
        q=[co[i] for i in p.vertices];a_,b_=min(v.z for v in q),max(v.z for v in q)
        if p.material_index in skip or a_>z1 or b_<z0:continue
        cv2.fillPoly(im,[np.array([((v.x-x0)/c,(v.y-y0)/c) for v in q]).round().astype('i4')],255)
        for i in range(len(q)):cv2.line(im,*[tuple(int(round(t)) for t in((v.x-x0)/c,(v.y-y0)/c)) for v in(q[i],q[(i+1)%len(q)])],255,1)
    if big: # thin posts stay posts, walls become solid ground
        pass
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13));im=cv2.morphologyEx(cv2.copyMakeBorder(im,20,20,20,20,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,k)[20:-20,20:-20]
    cs,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);fl=np.zeros_like(im);cv2.drawContours(fl,[q for q in cs if cv2.contourArea(q)*c*c>.02],-1,255,-1);fl=cv2.erode(fl,np.ones((3,3),'u1'))
    cs,_=cv2.findContours(fl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);bm=bmesh.new();bm.from_mesh(me);ul=bm.loops.layers.uv.active;mn='StoneB' if n not in('Garden_Shed','Barn','Long_House') else 'StoneOld'
    if mn not in [m.name for m in me.materials if m]:me.materials.append(MAT(mn))
    mi_=[m.name if m else '' for m in me.materials].index(mn);top=big if big else .05;t_=0
    for q in cs:
        q=cv2.approxPolyDP(q,.05/c,True)[:,0].astype(float)*c+[x0,y0]
        if len(q)<3:continue
        A=sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)));q=q if A>0 else q[::-1];u=0
        for i in range(len(q)):
            a_,b_=q[i],q[(i+1)%len(q)];l_=math.hypot(*(b_-a_));f_=bm.faces.new([bm.verts.new((*p,z)) for p,z in((a_,-2.3),(b_,-2.3),(b_,top),(a_,top))]);f_.material_index=mi_;t_+=2
            for lp,(s_,z) in zip(f_.loops,((u,-2.3),(u+l_,-2.3),(u+l_,top),(u,top))):lp[ul].uv=(s_/2.4,z/2.4)
            u+=l_
        if big and abs(A)/2>3:
            f_=bm.faces.new([bm.verts.new((*p,.14)) for p in q]);f_.material_index=mi_
            for lp in f_.loops:lp[ul].uv=(lp.vert.co.x/2.4,lp.vert.co.y/2.4)
    bm.to_mesh(me);bm.free();print('FND',n,len(cs),t_)
# ---------- windows seen from inside a room get their own glass, and the barn's end walls are solid from both sides
import json as js_
from mathutils.bvhtree import BVHTree
gi=MAT('Glass').copy();gi.name='Glass_In'
for n,I in js_.load(open('/home/claude/big/inside.json')).items():
    me=bpy.data.objects[n].data;gl=[i for i,m in enumerate(me.materials) if m and m.name=='Glass'];T=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]);k=0
    if gl:
        me.materials.append(gi);g2=len(me.materials)-1
        for p in me.polygons:
            if p.material_index not in gl:continue
            c=p.center+p.normal*.03;far=c+p.normal*1.1;a_=T.ray_cast(far,V((0,0,1)),12.)[0];b_=T.ray_cast(far,V((0,0,-1)),12.)[0];w_=T.ray_cast(c,p.normal,14.)[0]
            if a_ is not None and b_ is not None and w_ is not None:p.material_index=g2;k+=1
    if n=='Barn':
        b=bmesh.new();b.from_mesh(me);xs=[v.co.x for v in b.verts];ul=b.loops.layers.uv.active;new=[];pg=[i for i,m in enumerate(me.materials) if m and 'Planks' in m.name]
        for f in list(b.faces):
            if f.material_index in pg and abs(f.normal.x)>.8 and f.calc_center_median().z>2.2:
                vs=[b.verts.new(v.co-f.normal*.05) for v in reversed(f.verts)];q=b.faces.new(vs);q.material_index=f.material_index
                for l0,l1 in zip(q.loops,reversed(list(f.loops))):l0[ul].uv=l1[ul].uv
                new.append(q)
        b.to_mesh(me);b.free();print('FND barn ends',len(new))
    print('FND glass inside',n,k)
# ---------- the cathedral of the Pale Choir, front towards -Y
v=[];f=[];uv=[];mi=[];mats=['Bone','Violet','Dark','Glow','Stone','Door'];S=dict(Bone=4.2,Violet=4.5,Dark=1,Glow=1,Stone=3,Door=1.8)
def face(P,m):
    P=[V(p) for p in P];n=(P[1]-P[0]).cross(P[2]-P[0]);n=n.normalized() if n.length else V((0,0,1));t=V((0,0,1)).cross(n);t=t.normalized() if t.length>.05 else V((1,0,0));b=n.cross(t);k=len(v);v.extend(P);f.append(tuple(range(k,k+len(P))));uv.append([(p.dot(t)/S[m],p.dot(b)/S[m]) for p in P]);mi.append(mats.index(m))
def prism(P0,P1,m,top=True,bot=False):
    n=len(P0)
    for i in range(n):face([P0[i],P0[(i+1)%n],P1[(i+1)%n],P1[i]],m)
    if top:face(P1,m)
def box(x,y,z,w,d,h,m='Bone',tp=1.):prism([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],[(x-w/2*tp,y-d/2*tp,z+h),(x+w/2*tp,y-d/2*tp,z+h),(x+w/2*tp,y+d/2*tp,z+h),(x-w/2*tp,y+d/2*tp,z+h)],m)
def ring(x,y,z,r,n,a0=0.):return [(x+r*math.cos(a0+i*2*math.pi/n),y+r*math.sin(a0+i*2*math.pi/n),z) for i in range(n)]
def cone(x,y,z,r,h,n,m,a0=0.,r1=.06):prism(ring(x,y,z,r,n,a0),ring(x,y,z+h,r1,n,a0),m)
def pinn(x,y,z,w,h):box(x,y,z,w,w,h*.42);box(x,y,z+h*.42,w*1.25,w*1.25,h*.05);cone(x,y,z+h*.47,w*.62,h*.53,4,'Bone',math.pi/4)
def arch(w,h,n=7):
    """pointed arch outline from the bottom left, round to the bottom right"""
    s=h-w*.95;L=[(-w/2,0),(-w/2,s)];c=w*.5
    for i in range(1,n+1):a=math.pi-i/n*math.radians(59.5);L.append((w/2*1.06+w*1.06*math.cos(a),s+w*1.06*math.sin(a)))
    return L+[(0,h)]+[(-a,b) for a,b in reversed(L)]
def lancet(c,n,w,h,dp=.55,glow=.0,trac=True,m='Dark'):
    """a window set back in the wall, with three frames and bars"""
    c=V(c);n=V(n).normalized();t=V((0,0,1)).cross(n);P=lambda a,b,o:c+t*a+V((0,0,b))+n*o;O=arch(w,h)
    for k,(gr,o0,o1) in enumerate(((.62,.34,.20),(.34,.22,-.02),(.12,.06,-.3))):
        A=arch(w+gr*2,h+gr*1.5);B=arch(w+gr*2-.42,h+gr*1.5-.36)
        for i in range(len(A)-1):face([P(*A[i],o0),P(*B[i],o0),P(*B[i+1],o0),P(*A[i+1],o0)],'Bone');face([P(*A[i],-.1),P(*A[i],o0),P(*A[i+1],o0),P(*A[i+1],-.1)],'Bone');face([P(*B[i],o0),P(*B[i],o1-.3),P(*B[i+1],o1-.3),P(*B[i+1],o0)],'Bone')
    face([P(a,b,.015) for a,b in reversed(O)],m)
    if trac:
        for a in((0,) if w<2.6 else (-w/6,w/6)):q=P(a,0,.10);prism([q-t*.09-n*.08,q+t*.09-n*.08,q+t*.09+n*.08,q-t*.09+n*.08],[p+V((0,0,h*.86)) for p in(q-t*.09-n*.08,q+t*.09-n*.08,q+t*.09+n*.08,q-t*.09+n*.08)],'Bone')
        for z in np_(h):q0,q1=P(-w/2,z,.06),P(w/2,z,.06);face([q0,q1,q1+V((0,0,.1)),q0+V((0,0,.1))],'Bone')
def np_(h):return [h*.22,h*.44,h*.66]
NW,NL,WH=15.,46.,21.;Y0=-NL/2;Y1=NL/2
# plinth and nave with side aisles
box(0,0,-6,35,64,6.6,'Stone',.985);box(0,0,.6,33,61,.5,'Bone')
box(0,2,1.1,NW,NL,WH);
for s in(-1,1):
    x=s*(NW/2+3.2);box(x,2,1.1,6.4,NL-2,9.5);xo=s*(NW/2+6.4);xi=s*NW/2;a=[(xo+s*.5,Y0+3,10.3),(xo+s*.5,Y1+1,10.3),(xi,Y1+1,14.2),(xi,Y0+3,14.2)];face(a if s<0 else a[::-1],'Violet')
    for k in range(8):
        y=Y0+6+k*5.7;box(xo+s*.9,y,0,2.6,1.5,12.5,tp=.8);pinn(xo+s*1.2,y,12.4,1.5,8.5)
        p0,p1=V((xo+s*.6,y,13.0)),V((xi,y,20.2));w=.45;pre=None
        for i in range(9): # flying arches
            u=i/8;q=p0.lerp(p1,u)+V((0,0,1.5*math.sin(u*math.pi)));th=.9
            cur=[q+V((0,-w,-th)),q+V((0,w,-th)),q+V((0,w,0)),q+V((0,-w,0))]
            if pre:
                for j in range(4):face([pre[j],pre[(j+1)%4],cur[(j+1)%4],cur[j]] if s<0 else [pre[(j+1)%4],pre[j],cur[j],cur[(j+1)%4]],'Bone')
            pre=cur
        if k<7:lancet((xo,y+2.85,2.6),(s,0,0),1.9,6.2);lancet((xi,y+2.85,14.8),(s,0,0),2.1,6.0)
    box(xi+s*.25,2,WH+.6,.9,NL+.6,.7)
for yy,n in((Y0+2,-1),(Y1+2,1)):
    a=[(-NW/2-.6,yy,WH+1.1),(NW/2+.6,yy,WH+1.1),(0,yy,WH+14.5)];face(a if n<0 else a[::-1],'Bone')
for s in(-1,1):a=[(s*(NW/2+1.2),Y0+1.4,WH+.7),(s*(NW/2+1.2),Y1+2.6,WH+.7),(0,Y1+2.6,WH+15),(0,Y0+1.4,WH+15)];face(a if s>0 else a[::-1],'Violet')
for k in range(24):cone(0,Y0+3+k*1.9,WH+14.9,.22,1.5,4,'Bone')
# round end
A=ring(0,Y1+2,1.1,NW/2,12);prism(A,[(p[0],p[1],WH+1.1) for p in A],'Bone');cone(0,Y1+2,WH+1.1,NW/2+.8,12.5,12,'Violet')
for i in range(5):a=math.radians(30+i*30);lancet((NW/2*.968*math.cos(a),Y1+2+NW/2*.968*math.sin(a),6),(math.cos(a),math.sin(a),0),1.9,12)
# the little tower over the crossing
box(0,10,WH+10,4.4,4.4,9);cone(0,10,WH+19,3.1,19,8,'Violet',math.pi/8)
for a in range(4):lancet((2.2*math.cos(a*math.pi/2),10+2.2*math.sin(a*math.pi/2),WH+12.5),(math.cos(a*math.pi/2),math.sin(a*math.pi/2),0),1.5,5,trac=False)
# two front towers
for s in(-1,1):
    x,y=s*11.6,Y0+1;w=10.4;z=0
    for h,sc_ in((19,1.),(16,.95),(15,.90)):
        ww=w*sc_;box(x,y,z,ww,ww,h);box(x,y,z+h-.5,ww+1.1,ww+1.1,.8)
        for cx in(-1,1):
            for cy in(-1,1):box(x+cx*ww/2,y+cy*ww/2,z,1.9*sc_,1.9*sc_,h,tp=.96)
        for n in((0,-1,0),(s,0,0),(0,1,0)) if z else ((0,-1,0),(s,0,0)):
            t=V((0,0,1)).cross(V(n))
            if z==0:lancet(V((x,y,4.5))+V(n)*ww/2,n,2.8,11)
            else:
                for q in(-1.9,1.9):lancet(V((x,y,z+2.2))+V(n)*ww/2+t*q,n,1.7,h-4.4,m='Glow' if z>30 else 'Dark')
        z+=h
    ww=w*.9
    for cx in(-1,1):
        for cy in(-1,1):pinn(x+cx*ww/2,y+cy*ww/2,z,1.7,11)
    cone(x,y,z,ww*.50,38 if s<0 else 33,8,'Violet',math.pi/8,.12)
    H=38 if s<0 else 33
    for i in range(8): # small thorns up the edges of the spire
        a=math.pi/8+i*math.pi/4
        for k in range(1,11):u=k/11.5;r=ww*.50*(1-u);box(x+(r+.12)*math.cos(a),y+(r+.12)*math.sin(a),z+H*u,.34,.34,.7,'Bone',.3)
    for i in range(4):a=i*math.pi/2;lancet((x+ww*.40*math.cos(a),y+ww*.40*math.sin(a),z+1.2),(math.cos(a),math.sin(a),0),1.3,5,trac=False)
    box(x,y,z+H,.22,.22,3.4,'Dark');box(x,y,z+H+2,1.5,.2,.2,'Dark')
# the front between the towers: door, rose window, gallery of singers
yf=Y0-1.2;box(0,yf+2.6,0,13,5.2,25);box(0,yf+2.4,25,14,5.8,.9)
for k,(w,h) in enumerate(((7.6,11.5),(6.2,10.2),(4.8,8.9))):
    A=arch(w,h);B=arch(w-1.1,h-.9);o=yf-.9+k*.5
    for i in range(len(A)-1):face([(A[i][0],o,A[i][1]+.6),(B[i][0],o,B[i][1]+.6),(B[i+1][0],o,B[i+1][1]+.6),(A[i+1][0],o,A[i+1][1]+.6)][::1],'Bone');face([(B[i][0],o,B[i][1]+.6),(B[i][0],o+.55,B[i][1]+.6),(B[i+1][0],o+.55,B[i+1][1]+.6),(B[i+1][0],o,B[i+1][1]+.6)],'Bone')
    if k==0:
        for i in range(len(A)-1):face([(A[i][0],o,A[i][1]+.6),(A[i+1][0],o,A[i+1][1]+.6),(A[i+1][0],yf+.2,A[i+1][1]+.6),(A[i][0],yf+.2,A[i][1]+.6)],'Bone')
face([(a,yf-.02,b+.6) for a,b in arch(3.8,8.1)],'Door')
for q in(-1.9,0):pass
rz=18.2
for rr,dp in((4.3,.5),(3.75,.3)):
    A=ring(0,0,0,rr,32);B=ring(0,0,0,rr-.45,32)
    for i in range(32):a,b,c,d=A[i],A[(i+1)%32],B[(i+1)%32],B[i];face([(a[0],yf-dp,rz+a[1]),(d[0],yf-dp,rz+d[1]),(c[0],yf-dp,rz+c[1]),(b[0],yf-dp,rz+b[1])],'Bone');face([(d[0],yf-dp,rz+d[1]),(d[0],yf,rz+d[1]),(c[0],yf,rz+c[1]),(c[0],yf-dp,rz+c[1])],'Bone');face([(a[0],yf,rz+a[1]),(a[0],yf-dp,rz+a[1]),(b[0],yf-dp,rz+b[1]),(b[0],yf,rz+b[1])],'Bone')
face([(q[0],yf-.02,rz+q[1]) for q in ring(0,0,0,3.35,32)],'Glow')
for i in range(12):
    a=i*math.pi/6;d=V((math.cos(a),0,math.sin(a)));t=V((-math.sin(a),0,math.cos(a)))*.11;c0=V((0,yf-.12,rz));face([c0+d*.5-t,c0+d*3.5-t,c0+d*3.5+t,c0+d*.5+t][::1],'Bone')
for k in range(7):x=-5.1+k*1.7;lancet((x,yf,12.0 if False else 25.0-3.6),(0,-1,0),.9,2.4,trac=False)
for k in range(9):box(0,yf-1.2-k*.42,-.0-k*.0,12+k*.9,.42,.6-k*.066,'Stone')
me=bpy.data.meshes.new('Pale_Choir');me.from_pydata([tuple(p) for p in v],[],f);ul=me.uv_layers.new(name='UVMap');i=0
for a in uv:
    for u in a:ul.data[i].uv=u;i+=1
gl=bpy.data.materials.new('Choir_Light');gl.use_nodes=True;p_=gl.node_tree.nodes['Principled BSDF'];p_.inputs['Base Color'].default_value=(.10,.05,.07,1);p_.inputs['Emission Color'].default_value=(1,.50,.30,1);p_.inputs['Emission Strength'].default_value=1.1;p_.inputs['Roughness'].default_value=.2
for n in mats:me.materials.append(MAT(n) if n!='Glow' else gl)
me.polygons.foreach_set('material_index',mi);me.update();o=bpy.data.objects.new('Pale_Choir',me);sc.collection.objects.link(o);print('CHOIR',len(f),o.dimensions[:])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/big/lib4.blend',compress=True)
