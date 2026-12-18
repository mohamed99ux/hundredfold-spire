import sys,json,math,random,time,re;sys.path[:0]=['/home/claude/big','/home/claude/vil']
import bpy,numpy as np;from mathutils import Vector as V,Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib4.blend')
import bld;from bld import MAT,TX
T0=time.time();say=lambda *a:print('##',*a,round(time.time()-T0),flush=True)
W=json.load(open('out4/world.json'));Z_=np.load('out4/world.npz');PL=np.load('out4/plants.npz');h=Z_['h'];S=W['size'];RES=W['res'];IN=json.load(open('inside5.json'));FP=json.load(open('fp.json'));sc=bpy.context.scene;D=bpy.data.objects
def coll(n,par=None):c=bpy.data.collections.new(n);(par or sc.collection).children.link(c);return c
KIT=coll('01 All models (edit these)');KS={k:coll(k,KIT) for k in('Houses','Town pieces','Furniture','Plants and rocks')};MAP=coll('02 Floor 1 map');G={k:coll(k,MAP) for k in('Ground','Buildings','Doors','Inside the houses','Roads and walls','Things','Grass near the village')};FO=coll('03 Forests (click the eye to show)');CAM=coll('04 Cameras')
plants=set(PL.files);furn={q['n'] for I in IN.values() for q in I['props']}|{n for n in FP if n.startswith('Door_')}|{'Chair_Small','Basket_B'};nb=W['buildings'];bn={t['n'] for t in W['things'][:nb]}
for o in list(D):
    for c in list(o.users_collection):c.objects.unlink(o)
    k='Plants and rocks' if o.name in plants else 'Houses' if o.name in bn or o.name in('Granary','Log_Shack') else 'Furniture' if o.name in furn else 'Town pieces';KS[k].objects.link(o)
x=0;y0=1200
for k,c in KS.items():
    x=-500.;row=0
    for o in sorted(c.objects,key=lambda o:-max(o.dimensions.x,o.dimensions.y)):
        r=max(o.dimensions.x,o.dimensions.y)/2+(1.5 if k!='Furniture' else .4)
        if x+2*r>(-300 if k!='Furniture' else -460):x=-500.;y0+=row+3;row=0
        o.location=(x+r,y0+r,0);x+=2*r;row=max(row,2*r)
    y0+=row+12
# ---------------- ground material: eight photo surfaces, two maps that say where each one goes
m=bpy.data.materials.new('Ground');m.use_nodes=True;nt=m.node_tree;L=nt.links;p=nt.nodes['Principled BSDF'];N=nt.nodes.new
uvn=N('ShaderNodeTexCoord');ch={}
for k,names in(('A',('Grass','Path','Cobble','Mud')),('B',('Leaves','Jungle','Needles','Cliff'))):
    t=N('ShaderNodeTexImage');t.image=bpy.data.images.load('/home/claude/big/out4/Ground_%s.png'%k);t.image.colorspace_settings.name='Non-Color';t.image.alpha_mode='CHANNEL_PACKED';L.new(uvn.outputs['UV'],t.inputs[0]);se=N('ShaderNodeSeparateColor');L.new(t.outputs[0],se.inputs[0])
    for i,n in enumerate(names):ch[n]=se.outputs[i] if i<3 else t.outputs[1]
def tex(n,size,box=False):
    mp=N('ShaderNodeMapping');o=[]
    if box:mp.inputs['Scale'].default_value=(1/size,)*3;L.new(uvn.outputs['Object'],mp.inputs[0])
    else:mp.inputs['Scale'].default_value=(S/size,)*3;L.new(uvn.outputs['UV'],mp.inputs[0])
    for f,c in(('_Albedo.jpg','sRGB'),('_Normal.jpg','Non-Color')):
        t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+n+f,check_existing=True);t.image.colorspace_settings.name=c;L.new(mp.outputs[0],t.inputs[0])
        if box:t.projection='BOX';t.projection_blend=.25
        o.append(t.outputs[0])
    return o
cur=tex('Grass4',3.1)
for n,sz in(('Leaves',3.4),('Needles',9.),('Jungle',3.3),('Cliff',7.5),('Mud',3.),('Path',2.8),('Cobble',2.6)):
    nx=tex({'Jungle':'Soil','Needles':'Chalk'}.get(n,n),sz,n in('Cliff','Needles'))
    for j in(0,1):x_=N('ShaderNodeMix');x_.data_type='RGBA';L.new(ch[n],x_.inputs[0]);L.new(cur[j],x_.inputs[6]);L.new(nx[j],x_.inputs[7]);cur[j]=x_.outputs[2]
# big soft patches of light and dark, so wide places never look like one repeated picture
hs=N('ShaderNodeTexNoise');hs.inputs['Scale'].default_value=1/55;hs.inputs['Detail'].default_value=7;hs.inputs['Roughness'].default_value=.62;L.new(uvn.outputs['Object'],hs.inputs['Vector']);rm=N('ShaderNodeMapRange');rm.inputs[1].default_value=.28;rm.inputs[2].default_value=.72;rm.inputs[3].default_value=.58;rm.inputs[4].default_value=1.34;L.new(hs.outputs[0],rm.inputs[0]);mu=N('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L.new(cur[0],mu.inputs[6]);L.new(rm.outputs[0],mu.inputs[7])
L.new(mu.outputs[2],p.inputs['Base Color']);nm=N('ShaderNodeNormalMap');L.new(cur[1],nm.inputs[1]);L.new(nm.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.92
TS=256;towns=[(0,-20,260),(-690,690,150),(-775,800,200),(-800,-180,180)]
for a in range(8):
    for b in range(8):
        i0,j0=a*TS,b*TS;cx,cz=-S/2+(a+.5)*TS,-S/2+(b+.5)*TS;st=1 if any(abs(cx-q[0])<q[2]+TS/2 and abs(cz-q[1])<q[2]+TS/2 for q in towns[:1]) else 2 if any(abs(cx-q[0])<q[2]+TS/2 and abs(cz-q[1])<q[2]+TS/2 for q in towns) else 4 if max(abs(cx),abs(cz))>850 else 2
        I=np.r_[i0,np.arange(i0,i0+TS+1,st),i0+TS];J=np.r_[j0,np.arange(j0,j0+TS+1,st),j0+TS];sub=h[np.ix_(J,I)].copy();sub[0]-=6;sub[-1]-=6;sub[:,0]-=6;sub[:,-1]-=6 # a skirt hides the seams
        XX,ZZ=np.meshgrid(-S/2+I.astype('f4'),-S/2+J.astype('f4'));n_,k_=sub.shape;co=np.stack([-XX,-ZZ,sub],-1).reshape(-1,3).astype('f4');co[:,0]+=cx;co[:,1]+=cz;i=np.arange(n_*k_).reshape(n_,k_);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        me=bpy.data.meshes.new('Ground_%d_%d'%(a,b));me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4).astype('i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));uv=me.uv_layers.new(name='UVMap');U=np.stack([(XX+S/2)/S,(ZZ+S/2)/S],-1).reshape(-1,2);uv.data.foreach_set('uv',U[q.ravel()].astype('f').ravel());me.materials.append(m);o=bpy.data.objects.new(me.name,me);o.location=(-cx,-cz,0);G['Ground'].objects.link(o)
import cv2
def relief(x,z):
    from mathutils import noise
    e=max(abs(x),abs(z))-1024;t=min(1,max(0,e/500));t=t*t*(3-2*t);base=float(h[int(min(2048,max(0,z+1024))),int(min(2048,max(0,x+1024)))]);n=noise.fractal(V((x/900,z/900,3.1)),1.,2.1,5);rd=1-abs(noise.fractal(V((x/760,z/760,8.2)),1.,2.1,6))
    so=min(1,max(0,(-z-1250)/1100));no=min(1,max(0,(z+.55*-x-2300)/1500));ea=min(1,max(0,(x-900)/400))*(1-so)*(1-no)
    f=14+16*n+(so*330+no*470)*max(0,rd)**2.2*(.7+.5*n)
    if ea>0:f=f*(1-ea)+ea*(-.2+3*n)
    return base*(1-t)+f*t
g_=[v for v in np.r_[-5600:-1024:17j,-1024,-960:960:9j,1024,1024:5600:17j]];g_=sorted(set(round(float(a),1) for a in g_));g2=[]
for a,b in zip(g_[:-1],g_[1:]):k_=max(1,int((b-a)/72));g2+=[a+(b-a)*i/k_ for i in range(k_)]
g2.append(g_[-1]);n_=len(g2);v_=[(-x,-z,relief(x,z)-(.6 if max(abs(x),abs(z))<1030 else 0)) for z in g2 for x in g2];f_=[(j*n_+i,j*n_+i+1,(j+1)*n_+i+1,(j+1)*n_+i) for j in range(n_-1) for i in range(n_-1) if not(max(abs(g2[i]),abs(g2[i+1]))<=1024.1 and max(abs(g2[j]),abs(g2[j+1]))<=1024.1)]
fm_=bpy.data.meshes.new('Far_land');fm_.from_pydata(v_,[],f_);fm_.polygons.foreach_set('use_smooth',np.ones(len(f_),bool));mf=bpy.data.materials.new('Far_land');mf.use_nodes=True;nt=mf.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.95;ge=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(ge.outputs['Normal'],sx.inputs[0]);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.74;cr.color_ramp.elements[0].color=(.085,.08,.072,1);cr.color_ramp.elements[1].position=.93;cr.color_ramp.elements[1].color=(.034,.045,.017,1);ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=.011;ns.inputs['Detail'].default_value=8;ad=nt.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.22;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],ns.inputs['Vector']);nt.links.new(ns.outputs[0],ad.inputs[0]);nt.links.new(sx.outputs[2],ad.inputs[2]);su=nt.nodes.new('ShaderNodeMath');su.operation='SUBTRACT';su.inputs[1].default_value=.11;nt.links.new(ad.outputs[0],su.inputs[0]);nt.links.new(su.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],p.inputs['Base Color']);fm_.materials.append(mf)
fo=bpy.data.objects.new('Far_land',fm_);G['Ground'].objects.link(fo)
if fm_.polygons[0].normal.z<0:fm_.flip_normals()
w=bpy.data.materials.new('River');w.use_nodes=True;p=w.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.020,.030,.022,1);p.inputs['Roughness'].default_value=.06;b_=w.node_tree.nodes.new('ShaderNodeBump');z_=w.node_tree.nodes.new('ShaderNodeTexNoise');z_.inputs['Scale'].default_value=1400;b_.inputs['Strength'].default_value=.12;b_.inputs['Distance'].default_value=.05;w.node_tree.links.new(z_.outputs[0],b_.inputs['Height']);w.node_tree.links.new(b_.outputs[0],p.inputs['Normal'])
wm=bpy.data.meshes.new('Water');a=5600.;wm.from_pydata([(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0)],[],[(0,1,2,3)]);ul=wm.uv_layers.new();[setattr(d,'uv',u) for d,u in zip(ul.data,((0,0),(1,0),(1,1),(0,1)))];wm.materials.append(w);wo=bpy.data.objects.new('Water',wm);wo.location.z=W['water'];G['Ground'].objects.link(wo);say('ground')
# ---------------- buildings, doors, rooms
def hh_(x,z):
    i=min(max(x+S/2,0),S-.01);j=min(max(z+S/2,0),S-.01);a,b=int(i),int(j);u,v=i-a,j-b;return float((h[b,a]*(1-u)+h[b,a+1]*u)*(1-v)+(h[b+1,a]*(1-u)+h[b+1,a+1]*u)*v)
ROAD={'Field_Wall','Fence','Fence_Post','Field_Wall_End','Boardwalk','Stone_Bridge','Timber_Bridge','Lantern_Post','Signpost'};rooms=0;random.seed(3)
STORY={'Inn','Bakery','Post_House','Smithy','Chapel','Mill','Pells_House','Ashgrove_House'}
def lamp(p,e,col=(1,.58,.26),r=.06):
    l=bpy.data.lights.new('Fire','POINT');l.energy=e;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new('Fire',l);o.location=p;G['Inside the houses'].objects.link(o)
for k,t in enumerate(W['things']):
    s_=D.get(t['n'])
    if s_ is None:print('missing',t['n']);continue
    o=bpy.data.objects.new(t['n']+'.',s_.data);o.location=(-t['x'],-t['z'],t['y']);pass;o.rotation_euler=(0,0,-math.radians(t['yaw']));o.scale=(t['s'],)*3;
    if 'sx' in t:o.scale.x=t['sx']
    if t['n'] in('Fence','Field_Wall'): # the piece leans with the ground, so both ends stand on it
        e=1.5*t['s'];a_=math.radians(t['yaw']);hA,hB=[hh_(t['x']+q*e*math.cos(a_),t['z']-q*e*math.sin(a_)) for q in(-1,1)];o.location.z=(hA+hB)/2-.03;o.rotation_mode='ZYX' if 0 else 'XYZ';o.rotation_euler=(Matrix.Rotation(-a_,3,'Z')@Matrix.Rotation(math.atan2(hB-hA,2*e)*-1 if 0 else math.atan2(hA-hB,2*e)*-1,3,'Y')).to_euler()
    G['Buildings' if k<nb else 'Roads and walls' if t['n'] in ROAD else 'Things'].objects.link(o)
    I=IN.get(t['n'])
    if I and k<nb:
        rooms+=1;Mw=Matrix.Translation(o.location)@Matrix.Rotation(o.rotation_euler.z,4,'Z')
        for q in I['props']:
            z=bpy.data.objects.new(q['n']+'.in',D[q['n']].data);z.location=Mw@V(q['p']);z.rotation_euler=(0,0,o.rotation_euler.z+math.radians(q['rot']));G['Inside the houses'].objects.link(z)
            if t['n'] in STORY and q['n'].startswith('Candle'):lamp(Mw@(V(q['p'])+V((0,0,.36 if q['n']!='Candle_Tall' else 2.7))),9)
        for d in I['doors']:
            z=bpy.data.objects.new('Door.',D[d['n']].data);z.location=Mw@V(d['p']);op=random.choice((0,0,62,95)) if t['n'] not in STORY else 78;z.rotation_euler=(0,0,o.rotation_euler.z+math.radians(d['a']+(op if d['side']<0 else 180-op)));G['Doors'].objects.link(z)
            if d['side']>0:z.scale=(1,-1,1)
say('rooms that can be entered',rooms)
# ---------------- plants: one carrier mesh for each kind; every little face carries one plant
SET=dict(Crops=['Crop_Wheat','Crop_Barley','Crop_Oats','Crop_Turnip','Crop_Hay'],Grass_by_the_roads=['Crop_Grass'],Hedges_and_bushes=['Hedge_A','Hedge_C','Bush_A','Bush_C'],Trees=['Tree_Marsh','Oak','Birch'],Woods=['Pine_Tall','Bush_B','Fern'],Water_plants=['Reeds'],Rocks=['Rock_Grey','Rock_Square','Rock_Moss','Moss_Rocks_A','Moss_Rocks_B','Boulder'])
for s_,names in SET.items():
    c=coll(s_.replace('_',' '),FO)
    for n in names:
        if n not in PL.files:continue
        A=PL[n].astype('f8');a=-np.radians(A[:,3]);hs=A[:,4]/2;cx,cy,cz=-A[:,0],-A[:,2],A[:,1];ca,sa=np.cos(a)*hs,np.sin(a)*hs
        v=np.stack([np.stack([cx-ca+sa,cy-sa-ca,cz],1),np.stack([cx+ca+sa,cy+sa-ca,cz],1),np.stack([cx+ca-sa,cy+sa+ca,cz],1),np.stack([cx-ca-sa,cy-sa+ca,cz],1)],1).reshape(-1,3);k=len(v);me=bpy.data.meshes.new('Places_'+n);me.vertices.add(k);me.vertices.foreach_set('co',v.astype('f').ravel());me.loops.add(k);me.loops.foreach_set('vertex_index',np.arange(k).astype('i'));me.polygons.add(k//4);me.polygons.foreach_set('loop_start',np.arange(0,k,4).astype('i'));me.update(calc_edges=True)
        o=bpy.data.objects.new('Places_'+n,me);c.objects.link(o);o.instance_type='FACES';o.use_instance_faces_scale=True;o.instance_faces_scale=1;o.show_instancer_for_render=False;o.show_instancer_for_viewport=False
        q=bpy.data.objects.new(n+'_plant',D[n].data);c.objects.link(q);q.parent=o
say('plants')
# ---------------- grass near the houses (in Unity it will be real waving grass everywhere)
gr=Z_['grass'];n3=Z_['n3'];rg=np.random.default_rng(5)
def grass(name,N_,cx0,cz0,spread):
    r_=np.abs(rg.normal(0,spread,N_*4));a_=rg.random(N_*4)*6.283;x=cx0+r_*np.cos(a_)*1.3;z=cz0+r_*np.sin(a_);ix=(x+S/2).astype(int);iz=(z+S/2).astype(int);ok=rg.random(len(x))<gr[iz,ix]**1.3;x,z,ix,iz=[q[ok][:N_] for q in(x,z,ix,iz)];u=rg.random(len(x));wild=n3[iz,ix]
    col=np.where(u<.62,0,np.where(u<.88,1,np.where(wild>.2,3,7)));k=np.searchsorted([0,1,3,7],col);U_=lambda a,b:rg.uniform(a,b,len(x));w=np.choose(k,[U_(.45,.8),U_(.55,.9),U_(.7,1.1),U_(.45,.75)]);hg=np.choose(k,[U_(.14,.34),U_(.28,.62),U_(.5,1.),U_(.28,.5)]);fx=x+S/2-ix;fz=z+S/2-iz;y=(h[iz,ix]*(1-fx)+h[iz,ix+1]*fx)*(1-fz)+(h[iz+1,ix]*(1-fx)+h[iz+1,ix+1]*fx)*fz-.03;vs=[];us=[];an=rg.random(len(x))*3.14
    for t in(0,1.35):
        dx,dy=np.cos(an+t)*w/2,np.sin(an+t)*w/2;u0,u1=col/8+.002,(col+1)/8-.002;vs.append(np.stack([np.stack([-x-dx,-z-dy,y],1),np.stack([-x+dx,-z+dy,y],1),np.stack([-x+dx,-z+dy,y+hg],1),np.stack([-x-dx,-z-dy,y+hg],1)],1));us.append(np.stack([np.stack([u0,0*u0],1),np.stack([u1,0*u0],1),np.stack([u1,0*u0+1],1),np.stack([u0,0*u0+1],1)],1))
    v=np.concatenate(vs).reshape(-1,3);uu=np.concatenate(us).reshape(-1,2);k=len(v);me=bpy.data.meshes.new(name);me.vertices.add(k);me.vertices.foreach_set('co',v.astype('f').ravel());me.loops.add(k);me.loops.foreach_set('vertex_index',np.arange(k).astype('i'));me.polygons.add(k//4);me.polygons.foreach_set('loop_start',np.arange(0,k,4).astype('i'));me.update(calc_edges=True);q=me.uv_layers.new();q.data.foreach_set('uv',uu.astype('f').ravel());me.normals_split_custom_set_from_vertices([(0,0,1)]*k);me.materials.append(MAT('Plants'));G['Grass near the village'].objects.link(bpy.data.objects.new(name,me))
grass('Grass_Marrows_End',60000,0,-15,75);grass('Grass_West',26000,-230,-40,45);grass('Grass_North',26000,10,180,45);grass('Grass_Choir',12000,-730,-195,40);say('grass')
# ---------------- glass lets a little day in
g=bpy.data.materials.get('Glass')
if g:
    nt=g.node_tree;o_=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');p_=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');x_=nt.nodes.new('ShaderNodeMixShader');t_=nt.nodes.new('ShaderNodeBsdfTransparent');t_.inputs[0].default_value=(1,.86,.62,1);x_.inputs[0].default_value=.5;nt.links.new(p_.outputs[0],x_.inputs[1]);nt.links.new(t_.outputs[0],x_.inputs[2]);nt.links.new(x_.outputs[0],o_.inputs[0])
for q in bpy.data.materials: # leaves and grass let light through
    if not(q.name=='Plants' or q.name.startswith(('P_','tree_small_02_leaves')) and q.use_nodes):continue
    nt=q.node_tree;o_=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None);p_=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not o_ or not p_ or not p_.inputs['Alpha'].links or not p_.inputs['Base Color'].links:continue
    a_=p_.inputs['Alpha'].links[0].from_socket;c_=p_.inputs['Base Color'].links[0].from_socket;t_=nt.nodes.new('ShaderNodeBsdfTranslucent');g_=nt.nodes.new('ShaderNodeGamma');g_.inputs[1].default_value=.72;nt.links.new(c_,g_.inputs[0]);nt.links.new(g_.outputs[0],t_.inputs[0]);tr=nt.nodes.new('ShaderNodeBsdfTransparent');m1=nt.nodes.new('ShaderNodeMixShader');m1.inputs[0].default_value=.42 if not nt.nodes.get('Up') else .0;m2=nt.nodes.new('ShaderNodeMixShader')
    for l_ in list(p_.inputs['Alpha'].links):nt.links.remove(l_)
    p_.inputs['Alpha'].default_value=1;
    if nt.nodes.get('Up') or q.name=='Plants': # grass and crops: the light that comes from above reaches both sides of a blade
        nt.nodes.remove(m1);m1=nt.nodes.new('ShaderNodeAddShader');u1=nt.nodes.new('ShaderNodeCombineXYZ');u1.inputs[2].default_value=1;u2=nt.nodes.new('ShaderNodeCombineXYZ');u2.inputs[2].default_value=-1;nt.links.new(u1.outputs[0],p_.inputs['Normal']);nt.links.new(u2.outputs[0],t_.inputs['Normal']);nt.links.new(p_.outputs[0],m1.inputs[0]);nt.links.new(t_.outputs[0],m1.inputs[1])
    else:nt.links.new(p_.outputs[0],m1.inputs[1]);nt.links.new(t_.outputs[0],m1.inputs[2])
    nt.links.new(a_,m2.inputs[0]);nt.links.new(tr.outputs[0],m2.inputs[1]);nt.links.new(m1.outputs[0],m2.inputs[2]);nt.links.new(m2.outputs[0],o_.inputs[0])
wd=bpy.data.worlds.new('Morning');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;sk=nt.nodes.new('ShaderNodeTexSky');sk.sky_type='NISHITA';sk.sun_disc=False;sk.sun_elevation=math.radians(30);sk.sun_rotation=math.radians(120);nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.21
l=bpy.data.lights.new('Sun','SUN');l.energy=4.6;l.color=(1,.82,.62);l.angle=.012;lo=bpy.data.objects.new('Sun',l);G['Ground'].objects.link(lo);lo.rotation_euler=(math.radians(56),0,math.radians(-38))
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.30;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.sample_clamp_direct=6;sc.cycles.sample_clamp_indirect=2;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=96;sc.render.resolution_x=1600;sc.render.resolution_y=900
# distance haze, so far mountains look far
vl=bpy.context.view_layer;vl.use_pass_mist=True;wd.mist_settings.start=60;wd.mist_settings.depth=5200;wd.mist_settings.falloff='LINEAR';sc.use_nodes=True;ct=sc.node_tree;rl=next(n for n in ct.nodes if n.type=='R_LAYERS');cp=next(n for n in ct.nodes if n.type=='COMPOSITE');mx=ct.nodes.new('CompositorNodeMixRGB');mx.inputs[2].default_value=(.50,.60,.72,1);rp=ct.nodes.new('CompositorNodeMath');rp.operation='MULTIPLY';rp.inputs[1].default_value=.80;ct.links.new(rl.outputs['Mist'],rp.inputs[0]);ct.links.new(rp.outputs[0],mx.inputs[0]);ct.links.new(rl.outputs['Image'],mx.inputs[1]);ct.links.new(mx.outputs[0],cp.inputs[0])
hh=lambda x,z:float(h[int(round(z+S/2)),int(round(x+S/2))])
def cam(n,u,at_,lens=32):
    c=bpy.data.cameras.new(n);c.lens=lens;c.clip_end=5000;c.clip_start=.08;o=bpy.data.objects.new(n,c);CAM.objects.link(o);f=lambda q:V((-q[0],-q[2],q[1]));o.location=f(u);o.rotation_euler=(f(at_)-f(u)).to_track_quat('-Z','Y').to_euler()
E_=lambda x,z,e=1.75:(x,hh(x,z)+e,z);T_=lambda x,z,e:(x,hh(x,z)+e,z)
cam('01 The land from above',(620,420,-900),(-120,0,60),24);cam('02 From the green',E_(6,0.5),(-830,92,-170),28);cam('03 Wheat road, looking back',E_(250,-252,2.0),T_(-120,-150,22),28);cam('04 Moor road',E_(-215,-12),(-830,62,-170),34);cam('05 North road, hay and orchards',E_(118,346,2.0),T_(260,540,6),27);cam('06 Muddy pasture',E_(262,-71,2.0),T_(480,-60,2),27);cam('07 Quarry road',E_(-430,392,2.0),(-775,58,830),30);cam('08 River meadow',E_(-196,236,2.2),T_(-60,520,6),26);cam('09 The Pale Choir',E_(-640,-236,2.4),(-826,80,-176),24);cam('10 Village gate',E_(-6,-133),(-40,9,-60),28);cam('11 South fields',T_(-60,-560,9),T_(-420,-380,12),28)
sc.camera=D['01 The land from above'];bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/big/Marrows_End_Land.blend',compress=True);say('saved',len(bpy.data.objects))
