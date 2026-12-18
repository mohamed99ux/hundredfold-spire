import sys,json,re,inspect,math;sys.path[:0]=['/home/claude/big','/home/claude/vil']
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import houses,paths,props,kit,bld;from bld import *
for f in houses.ALL+paths.ALL:f()
src=re.sub(r'\bhouses\(\);?','',inspect.getsource(kit.build_all));mine={o.name for o in bpy.data.objects}
kit.build_all()
for o in list(bpy.data.objects):
    if o.name.startswith('Fence.') or o.name=='Fence' and o.name not in mine:bpy.data.objects.remove(o)
want={'White_Stairs','Well','Bonfire','Dock','Ferry','Ferry_Post','Bench','Small_Boat','Fish_Rack','Cart','Lantern_Post','Wood_Pile','Sacks','Hay_Heap'}
for o in list(bpy.data.objects):
    if o.name not in mine and o.name not in want:bpy.data.objects.remove(o)
w=bpy.data.objects['Well'];me=w.data # the well gets the red roof too
import bmesh
bm=bmesh.new();bm.from_mesh(me);ix=[i for i,m in enumerate(me.materials) if m.name=='Plants'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in ix],context='FACES');bm.to_mesh(me);bm.free()
for i,m in enumerate(me.materials):
    if m.name=='ReedCut':
        me.materials[i]=MAT('TileOld')
        for p in me.polygons:
            if p.material_index==i:
                for l in p.loop_indices:me.uv_layers[0].data[l].uv*=.42
props.furniture();props.big();props.plants()
g=props.gltf;g('Stump','tree_stump_01',3000);g('Boulder','boulder_01',3000,1.3);g('Moss_Rocks_A','rock_moss_set_01',4000,.32);g('Moss_Rocks_B','rock_moss_set_02',4000,.32)
with bpy.data.libraries.load('/home/claude/big/tree.blend') as(a,b):b.objects=['Tree_Marsh']
bpy.context.scene.collection.objects.link(b.objects[0])
for d in [d for I in bld.INSIDE.values() for d in I['doors']]:d['n']=leaf(d['w'],d['h'],d['mat'])
# put small things down on the table that is under them
small=('Candle_A','Candle_B','Jug_A','Jug_B','Bowl_A','Bowl_B','Basket_B');tab=('Table_Old','Table_Kitchen','Work_Table','Stool_Side')
dg=bpy.context.evaluated_depsgraph_get()
for n,I in bld.INSIDE.items():
    for q in I['props']:
        if q['n'] not in small:continue
        for t in I['props']:
            if t['n'] not in tab or abs(t['p'][2]-q['p'][2])>1.6 or q['p'][2]-t['p'][2]<.3:continue
            o=bpy.data.objects[t['n']];a=math.radians(t['rot']);dx,dy=q['p'][0]-t['p'][0],q['p'][1]-t['p'][1];l=V((dx*math.cos(a)+dy*math.sin(a),-dx*math.sin(a)+dy*math.cos(a),4));ok,h,_,_=o.ray_cast(l,V((0,0,-1)))
            if ok:q['p'][2]=round(t['p'][2]+h.z,3);break
json.dump(bld.INSIDE,open('inside.json','w'))
fp={}
for o in bpy.data.objects:
    if o.type!='MESH':continue
    v=[p.co for p in o.data.vertices if p.co.z<2.6] or [p.co for p in o.data.vertices];fp[o.name]=[round(x,2) for x in(min(p.x for p in v),max(p.x for p in v),min(p.y for p in v),max(p.y for p in v))]+[round(o.dimensions.z,2),sum(len(p.vertices)-2 for p in o.data.polygons)]
json.dump(fp,open('fp.json','w'))
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
for o in bpy.data.objects:
    if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/big/lib.blend',compress=True);print('LIB',len(bpy.data.objects),'mats',len(bpy.data.materials),'imgs',len(bpy.data.images),sorted(fp))
