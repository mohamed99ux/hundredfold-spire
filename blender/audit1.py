import bpy,math,random,json,sys
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib4.blend');sc=bpy.context.scene
B=['Guild_House','Long_House','Manor_House','Tower_House','Roadside_Tavern','Saw_Mill','Cottage_Timber','Cottage_Stone','Cottage_Timber_Open','Cottage_Stone_Open','Tall_House','Barn','Inn','Village_Gate','Garden_Shed','Granary','Row_Houses','Bakery','Smithy','Post_House','Pells_House','Ashgrove_House','Chapel','Mill','Net_Loft','Ruined_Cottage','Watch_Tower','Timber_Bridge','Stone_Bridge','Dock']
for o in list(sc.collection.objects):o.hide_render=True
me=bpy.data.meshes.new('pl');me.from_pydata([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[],[(0,1,2,3)]);mt=bpy.data.materials.new('g');mt.use_nodes=True;mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.17,.10,1);me.materials.append(mt);sc.collection.objects.link(bpy.data.objects.new('pl',me))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.angle=.02;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo)
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.resolution_x=460;sc.render.resolution_y=330;sc.render.image_settings.file_format='JPEG';sc.view_settings.view_transform='AgX';sc.render.use_persistent_data=False
c=bpy.data.cameras.new('c');c.lens=30;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
for k,n in enumerate(B):
    o=bpy.data.objects[n];o.hide_render=False;o.location=(0,0,0);r=max(o.dimensions.x,o.dimensions.y);cx=sum(p[0] for p in o.bound_box)/8;cy=sum(p[1] for p in o.bound_box)/8
    for j,a in enumerate((-60,120)):
        a_=math.radians(a);d=r*.95+4;co.location=(cx+d*math.cos(a_),cy+d*math.sin(a_),1.8+r*.10);t=V((cx,cy,min(o.dimensions.z*.42,6)));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();lo.rotation_euler=(math.radians(52),0,math.radians(a+90+35));sc.render.filepath='/home/claude/big/r/a_%02d_%d.jpg'%(k,j);bpy.ops.render.render(write_still=True)
    o.hide_render=True
