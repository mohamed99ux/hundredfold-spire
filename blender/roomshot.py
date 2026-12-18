import bpy,math,json,sys
from mathutils import Vector as V
src=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib4.blend');sc=bpy.context.scene;IN=json.load(open(src));D=bpy.data.objects
for o in list(sc.collection.objects):sc.collection.objects.unlink(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.resolution_x=620;sc.render.resolution_y=440;sc.render.image_settings.file_format='JPEG';sc.view_settings.view_transform='AgX'
c=bpy.data.cameras.new('c');c.lens=17;c.clip_start=.05;co=D.new('c',c);sc.collection.objects.link(co);sc.camera=co
names=[]
for h,I in IN.items():
    if not I['props']:continue
    objs=[D[h]];sc.collection.objects.link(D[h]);D[h].location=(0,0,0);D[h].hide_render=False
    for q in I['props']:
        o=D.new('p',D[q['n']].data);o.location=q['p'];o.rotation_euler=(0,0,math.radians(q['rot']));sc.collection.objects.link(o);objs.append(o)
    lev={}
    for q in I['props']:
        for z in lev:
            if abs(z-q['p'][2])<1.5:lev[z].append(q);break
        else:lev[q['p'][2]]=[q]
    for li,(z,Q) in enumerate(sorted(lev.items())):
        base=min(q['p'][2] for q in Q);xs=[q['p'][0] for q in Q];ys=[q['p'][1] for q in Q];cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        l=bpy.data.lights.new('l','POINT');l.energy=160;l.shadow_soft_size=.4;lo=D.new('l',l);lo.location=(cx,cy,base+2.0);sc.collection.objects.link(lo)
        dep=bpy.context.evaluated_depsgraph_get()
        for j,a in enumerate((35,215)):
            a_=math.radians(a);d=V((math.cos(a_),math.sin(a_),0));o0=V((cx,cy,base+1.7));hit=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),o0,d)
            r=min((hit[1]-o0).length-.25 if hit[0] else 5,5.5);co.location=o0+d*max(r,.1);t=V((cx,cy,base+.6))-d*.8;co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
            n='%s_%d_%d'%(h,li,j);names.append(n);sc.render.filepath='/home/claude/big/r/rm_%s.jpg'%n;bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(lo)
    sc.collection.objects.unlink(D[h])
    for o in objs[1:]:D.remove(o)
json.dump(names,open('r/rm.json','w'))
