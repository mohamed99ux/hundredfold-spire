import bpy,bmesh,json,math,random,struct,os,re,shutil,sys,numpy as np,collections
from mathutils import Vector as V
import addon_utils;addon_utils.enable('io_scene_fbx')
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/Marrows_End_Land.blend')
O='/home/claude/big/U/Land/';shutil.rmtree(O,ignore_errors=True)
for d in('Models','Textures','Data'):os.makedirs(O+d)
D=bpy.data.objects;sc=bpy.context.scene
def objs(n):return [o for o in bpy.data.collections[n].objects if o.type in('MESH','LIGHT')]
SCAT={'Field_Wall','Fence','Fence_Post','Field_Wall_End'};YAW={}
T=dict(buildings=[],things=[],rooms=[],doors=[],fires=[]);walls=collections.defaultdict(list);used=collections.Counter()
def rec(o):
    p=o.matrix_world.translation;return dict(n=o.data.name,x=round(-p.x,3),y=round(p.z,3),z=round(-p.y,3),yaw=round(-math.degrees(o.rotation_euler.z),2),s=round(abs(o.scale.z),3),flip=1 if o.scale.y<0 else 0,sx=round(abs(o.scale.x/o.scale.z),4))
for c,k in(('Buildings','buildings'),('Roads and walls','things'),('Things','things'),('Inside the houses','rooms'),('Doors','doors')):
    for o in objs(c):
        if o.type=='LIGHT':p=o.matrix_world.translation;T['fires'].append(dict(n='Fire',x=-p.x,y=p.z,z=-p.y,yaw=0,s=1,flip=0,sx=1));continue
        r=rec(o);n=r['n']
        if n in SCAT:walls[n].append((r['x'],r['y'],r['z'],r['yaw'],r['s']));continue
        T[k].append(r);used[n]+=1
PL=np.load('out4/plants.npz');spec={n:PL[n] for n in PL.files}
for n,v in walls.items():spec[n]=np.array(v,'f4')
# ---------------------------------------------------------------- one clean name for every material
for m in bpy.data.materials:m['u']=re.sub(r'[^A-Za-z0-9_]','_',re.sub(r'\.\d+$','',m.name))
need=set(used)|set(spec);M=bpy.data.meshes
def base(n):return D[n].data if n in D and D[n].type=='MESH' else M[n]
OUT=[];INFO={}
def add(name,me):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);OUT.append(o);return o
def tris(me):return sum(len(p.vertices)-2 for p in me.polygons)
def dec(me,name,ratio,weld=.004):
    q=me.copy();b=bmesh.new();b.from_mesh(q);bmesh.ops.remove_doubles(b,verts=b.verts,dist=weld);b.to_mesh(q);b.free()
    if q.has_custom_normals:
        a=q.attributes.get('custom_normal')
        if a:q.attributes.remove(a)
    o=bpy.data.objects.new('tmp',q);sc.collection.objects.link(o);d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();r=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);bpy.data.objects.remove(o);r.name=name
    r.polygons.foreach_set('use_smooth',np.zeros(len(r.polygons),bool));return r
def thin(me,name,f,seed=1,leafmats=None,trunk=.25):
    """keep a part of the leaves and make those bigger; the wood is simplified"""
    b=bmesh.new();b.from_mesh(me);b.faces.ensure_lookup_table();R=random.Random(seed);seen=set();uv=b.loops.layers.uv.active;kill=[]
    L={i for i,m in enumerate(me.materials) if m and any(k in m.name for k in leafmats)}
    for fc in b.faces:
        if fc.index in seen or fc.material_index not in L:continue
        st=[fc];isl=[];seen.add(fc.index)
        while st:
            a=st.pop();isl.append(a)
            for e in a.edges:
                for g in e.link_faces:
                    if g.index not in seen and g.material_index in L:seen.add(g.index);st.append(g)
        if R.random()>f:kill+=isl
        else:
            vs={v for a in isl for v in a.verts};c=sum((v.co for v in vs),V())/len(vs);k=min(2.6,f**-.5)
            for v in vs:v.co=c+(v.co-c)*k
    bmesh.ops.delete(b,geom=kill,context='FACES');q=me.copy();b.to_mesh(q);b.free();q.name=name
    if trunk>=1:return q
    # simplify only the wood
    b=bmesh.new();b.from_mesh(q);bmesh.ops.delete(b,geom=[a for a in b.faces if a.material_index in L],context='FACES');w=q.copy();b.to_mesh(w);b.free();b=bmesh.new();b.from_mesh(q);bmesh.ops.delete(b,geom=[a for a in b.faces if a.material_index not in L],context='FACES');lf=q.copy();b.to_mesh(lf);b.free()
    w=dec(w,'w',trunk,.0005);w.polygons.foreach_set('use_smooth',np.ones(len(w.polygons),bool));a=bpy.data.objects.new('a',w);c=bpy.data.objects.new('c',lf);sc.collection.objects.link(a);sc.collection.objects.link(c);bpy.ops.object.select_all(action='DESELECT');a.select_set(True);c.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.join();r=a.data;bpy.data.objects.remove(a);r.name=name;return r
tops={}
for n in sorted(need):
    me=base(n);t=tris(me);hi=max(v.co.z for v in me.vertices);tp=[v.co for v in me.vertices if v.co.z>hi-.5];c=sum(tp,V())/len(tp);tops[n]=[round(-c.x,2),round(hi,2),round(-c.y,2)];bb=[(min(v.co[i] for v in me.vertices),max(v.co[i] for v in me.vertices)) for i in range(3)]
    L=[]
    if n=='Tree_Marsh':L=[thin(me,n+'_L0',.66,1,['leaves'],.45),thin(me,n+'_L1',.30,2,['leaves'],.08)]
    elif n=='Oak':L=[me,thin(me,n+'_L1',.22,2,['GenericTree'],.3)]
    elif n=='Pine_Tall':L=[me,thin(me,n+'_L1',.30,2,['BroadPine','ConBare'],.3)]
    elif n=='Birch':L=[me]
    elif n=='Field_Wall':
        b=bmesh.new();bmesh.ops.create_cube(b,size=1);uvl=b.loops.layers.uv.new('UVMap')
        for v in b.verts:v.co=V((v.co.x*3.0,v.co.y*(.42 if v.co.z>0 else .6),v.co.z*1.3+.55))
        for f in b.faces:
            nn=f.normal
            for l in f.loops:p=l.vert.co;l[uvl].uv=(((p.x if abs(nn.x)<.5 else p.y)/1.4),(p.z if abs(nn.z)<.5 else p.y)/1.4)
        q=M.new(n+'_L2');b.to_mesh(q);b.free();q.materials.append(me.materials[0]);L=[me,dec(me,n+'_L1',.13),q]
    elif n in('Fence','Fence_Post','Field_Wall_End'):L=[me,dec(me,n+'_L1',.22)]
    elif n in('Village_Wall','Village_Wall_Pier','Village_Wall_Tower','Village_Wall_Water'):L=[me,dec(me,n+'_L1',.35)]+([dec(me,n+'_L2',.08)] if t>2500 else [])
    elif n.startswith('Crop_'):
        L=[me]
        if n in('Crop_Wheat','Crop_Barley','Crop_Oats','Crop_Hay'):
            H=dict(Wheat=1.08,Barley=.96,Oats=1.05,Hay=.68)[n[5:]];v=[];f=[];uv=[]
            for k in range(5):
                a,b=((V((-1.2+k*1.2,-1.55,0)),V((-1.2+k*1.2,1.55,0))) if k<3 else (V((-1.55,-.8+(k-3)*1.6,0)),V((1.55,-.8+(k-3)*1.6,0))));i=len(v);v+=[a,b,b+V((.1,0,H)),a+V((.1,0,H))];f.append((i,i+1,i+2,i+3));uv+=[(k*.21,0),(k*.21+1,0),(k*.21+1,1),(k*.21,1)]
            q=M.new(n+'_L1');q.from_pydata(v,[],f);ul=q.uv_layers.new(name='UVMap');[setattr(ul.data[i],'uv',u) for i,u in enumerate(uv)];q.materials.append(me.materials[0]);q.normals_split_custom_set_from_vertices([(0,0,1)]*len(v));L.append(q)
    elif any(q['n']==n for q in T['buildings']):L=[me]+([dec(me,n+'_L1',.28)] if t>2500 else [])+([dec(me,n+'_L2',.05,.02)] if t>9000 else [])
    elif t>900:L=[me if t<3200 or n in('White_Stairs','Village_Gate','Dock','Timber_Bridge','Stone_Bridge','Well','Field_Wall') else dec(me,n+'_L0',.6),dec(me,n+'_L1',.15,.01)]
    else:L=[me]
    INFO[n]=dict(lods=len(L),tris=[tris(q) for q in L],top=tops[n],size=[round(b-a,2) for a,b in bb],mid=[round(-(bb[0][0]+bb[0][1])/2,2),round((bb[2][0]+bb[2][1])/2,2),round(-(bb[1][0]+bb[1][1])/2,2)])
    for i,q in enumerate(L):add('%s__%d'%(n,i),q)
# ---------------------------------------------------------------- flat pictures of the trees, for far away
TR=['Tree_Marsh','Oak','Birch','Pine_Tall'];BB={}
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.use_nodes=False;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
w=bpy.data.worlds.new('flat');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);sc.world=w
lay=bpy.data.scenes.new('bake');lay.world=w;lay.render.engine='CYCLES';lay.cycles.samples=32;lay.cycles.transparent_max_bounces=32;lay.render.film_transparent=True;lay.view_settings.view_transform='Standard';lay.render.image_settings.file_format='PNG';lay.render.image_settings.color_mode='RGBA';lay.render.resolution_x=512;lay.render.resolution_y=1024
cm=bpy.data.cameras.new('c');cm.type='ORTHO';cm.clip_end=500;co=bpy.data.objects.new('c',cm);lay.collection.objects.link(co);lay.camera=co
for k,n in enumerate(TR):
    me=base(n);o=bpy.data.objects.new('b',me);lay.collection.objects.link(o);x=[v.co.x for v in me.vertices];y=[v.co.y for v in me.vertices];z=[v.co.z for v in me.vertices];H=max(z);W=max(max(x)-min(x),max(y)-min(y));S=max(H,W*2)*1.01;cx,cy=(max(x)+min(x))/2,(max(y)+min(y))/2;cm.ortho_scale=S;co.location=(cx,cy-200,S/2);co.rotation_euler=(math.pi/2,0,0);lay.render.filepath='/tmp/bb_%d.png'%k;bpy.ops.render.render(write_still=True,scene='bake');bpy.data.objects.remove(o);w2=S/4
    v=[];f=[];uv=[]
    for a in(0,1):
        d=V((1,0,0)) if a==0 else V((0,1,0));i=len(v);v+=[V((cx,cy,0))-d*w2,V((cx,cy,0))+d*w2,V((cx,cy,S))+d*w2,V((cx,cy,S))-d*w2];f.append((i,i+1,i+2,i+3));uv+=[(k/4,0),(k/4+.25,0),(k/4+.25,1),(k/4,1)]
    q=M.new(n+'_far');q.from_pydata(v,[],f);ul=q.uv_layers.new(name='UVMap');[setattr(ul.data[i],'uv',u) for i,u in enumerate(uv)];mt=M.get('x');fm=bpy.data.materials.get('Far_Trees') or bpy.data.materials.new('Far_Trees');fm['u']='Far_Trees';q.materials.append(fm);q.normals_split_custom_set_from_vertices([V((0,0,1))]*len(v));i=INFO[n]['lods'];add('%s__%d'%(n,i),q);INFO[n]['lods']=i+1;INFO[n]['tris'].append(4)
# ---------------------------------------------------------------- materials: which pictures belong to which
mats={}
for o in OUT:
    for m in o.data.materials:
        if m is None or m['u'] in mats:continue
        e=dict(a=None,n=None,m=None,cut=0,col=[1,1,1],rough=.8,metal=0,emit=[0,0,0]);mats[m['u']]=e
        if not m.use_nodes or not m.node_tree:continue
        alpha=False
        for x in m.node_tree.nodes:
            if x.type=='TEX_IMAGE' and x.image:
                for l in x.outputs[1].links:alpha=True
                nm=x.image.name.lower()
                if x.image.colorspace_settings.name=='Non-Color' or '_nrm' in nm or '_nor' in nm:
                    if 'mask' in nm or 'arm' in nm or 'rough' in nm:e['m']=e['m'] or x.image.name
                    else:e['n']=e['n'] or x.image.name
                elif 'light' not in nm:e['a']=e['a'] or x.image.name
            if x.type=='BSDF_PRINCIPLED':e['col']=list(x.inputs['Base Color'].default_value)[:3];e['rough']=x.inputs['Roughness'].default_value;e['metal']=x.inputs['Metallic'].default_value;e['emit']=[c*x.inputs['Emission Strength'].default_value for c in list(x.inputs['Emission Color'].default_value)[:3]]
        e['cut']=int(alpha)
# merge doubles: the models use the clean names
clean={}
for o in OUT:
    for i,m in enumerate(o.data.materials):
        if m is None:o.data.materials[i]=clean.setdefault('Board',bpy.data.materials['Board']);continue
        u=m['u']
        if u not in clean:
            if m.name!=u and u in bpy.data.materials and bpy.data.materials[u] is not m:clean[u]=bpy.data.materials[u]
            else:m.name=u;clean[u]=m
        if clean[u] is not m:o.data.materials[i]=clean[u]
def save(img,fn,sz=None):
    im=bpy.data.images[img];q=im.copy()
    if sz and max(q.size)>sz:q.scale(sz,int(sz*q.size[1]/q.size[0]))
    q.filepath_raw=fn;q.file_format='PNG';q.save();bpy.data.images.remove(q)
TX='/home/claude/big/tex/';done={}
for u,e in mats.items():
    if os.path.exists(TX+u+'_Albedo.jpg'):
        for k,s in(('a','_Albedo.jpg'),('n','_Normal.jpg'),('m','_Mask.png')):shutil.copy(TX+u+s,O+'Textures/'+u+s) if k!='m' else save(bpy.data.images.load(TX+u+s).name,O+'Textures/'+u+s,1024);e[k]=u+s
        continue
    for k,s in(('a','_Albedo.png'),('n','_Normal.png')):
        if e[k]:
            key=e[k]
            if key in done:e[k]=done[key];continue
            save(key,O+'Textures/'+u+s,2048);done[key]=u+s;e[k]=u+s
    e['m']=None
json.dump(dict(materials=[dict(name=u,**e) for u,e in mats.items()]),open(O+'Data/materials.json','w'))
T['models']=[dict(n=n,**i) for n,i in INFO.items()];json.dump(T,open(O+'Data/things.json','w'))
with open(O+'Data/Scatter.bytes','wb') as f:
    f.write(struct.pack('<i',len(spec)))
    for n,a in spec.items():b=n.encode();f.write(struct.pack('<i',len(b)));f.write(b);f.write(struct.pack('<i',len(a)));f.write(a.astype('<f4').tobytes())
# ---------------------------------------------------------------- far land
fl=D['Far_land'].data;co=np.array([v.co[:] for v in fl.vertices]);S=11200.;ul=fl.uv_layers.new(name='UVMap')
for p in fl.polygons:
    for l in p.loop_indices:c=co[fl.loops[l].vertex_index];ul.data[l].uv=((-c[0]+S/2)/S,(-c[1]+S/2)/S)
np.save('/tmp/far.npy',co);fl.materials.clear();fm=bpy.data.materials.new('Far_Land');fl.materials.append(fm);far=bpy.data.objects.new('Far_Land',fl);sc.collection.objects.link(far)
def ex(fn,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.hide_viewport=False;o.hide_set(False);o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=O+'Models/'+fn,use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,bake_anim=False,mesh_smooth_type='OFF',path_mode='STRIP',use_tspace=False,use_mesh_modifiers=False)
pl=[o for o in OUT if o.name.split('__')[0] in spec];ex('Land_Plants.fbx',pl);ex('Land_Kit.fbx',[o for o in OUT if o not in pl]);ex('Far_Land.fbx',[far])
print('OUT',len(OUT),'mats',len(mats),{k:len(v) for k,v in T.items()})
for n,i in INFO.items():
    if i['tris'][0]>2000 or n in spec:print(n,i['tris'])
