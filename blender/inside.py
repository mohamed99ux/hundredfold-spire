import sys;sys.path.insert(0,'/home/claude/big')
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import houses as H,bld,props;from bld import *
props.furniture();s=bpy.context.scene
for o in bpy.data.objects:o.hide_render=True;print(o.name,[round(x,2) for x in o.dimensions],len(o.data.polygons))
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.resolution_x=640;s.render.resolution_y=480;s.render.image_settings.file_format='JPEG';s.view_settings.view_transform='AgX';s.view_settings.exposure=1.2;s.cycles.max_bounces=8
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.55,.65,.8,1);b.inputs[1].default_value=1.2
l=bpy.data.objects.new('k',bpy.data.lights.new('k','SUN'));l.data.energy=5;l.data.color=(1,.88,.7);s.collection.objects.link(l);l.rotation_euler=(.75,0,-.5)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.data.lens=20;c.data.clip_start=.05;s.collection.objects.link(c);s.camera=c
V_=dict(inn=((-5.2,-2.7,2.1),(3.5,1.2,1.4)),bakery=((-3.3,-2.2,2.0),(2.6,1.2,1.2)),post=((-3.7,-2.3,2.1),(2.6,1.8,1.3)),pell=((-2.7,-1.9,2.1),(2.4,1.3,1.2)),ashgrove=((-3.1,-2.0,2.0),(2.5,1.0,1.1)),chapel=((-5.2,-2.4,2.2),(5,1,2.0)),cottage_stone_open=((3.0,-1.9,2.0),(-2.6,1.2,1.2)),tall=((2.2,-2.8,2.1),(-1.5,2.0,1.5)),mill=((-3.2,-2.6,2.1),(2.4,1.2,1.3)))
for f in H.ALL:
    if f.__name__ not in V_ or(len(sys.argv)>1 and f.__name__ not in sys.argv[1:]):continue
    o=f();I=bld.INSIDE[o.name];T=[o]
    for q in I['props']:
        src=bpy.data.objects.get(q['n'])
        if not src:print('missing',q['n']);continue
        x=bpy.data.objects.new('x',src.data);s.collection.objects.link(x);x.location=q['p'];x.rotation_euler=(0,0,math.radians(q['rot']));T.append(x)
        if q['n'].startswith('Candle'):L=bpy.data.lights.new('c','POINT');L.energy=14;L.color=(1,.6,.28);L.shadow_soft_size=.04;y=bpy.data.objects.new('c',L);s.collection.objects.link(y);y.location=V(q['p'])+V((0,0,.45 if q['n']!='Candle_Tall' else 1.7));T.append(y)
    for d in I['doors']:
        x=bpy.data.objects.new('d',bpy.data.objects[leaf(d['w'],d['h'],d['mat'])].data);bpy.data.objects[leaf(d['w'],d['h'],d['mat'])].hide_render=True;s.collection.objects.link(x);x.location=d['p'];x.rotation_euler=(0,0,math.radians(d['a']+(70 if d['side']<0 else 110)));T.append(x)
    a,b_=V_[f.__name__];c.location=a;c.rotation_euler=(V(b_)-V(a)).to_track_quat('-Z','Y').to_euler();s.render.filepath='/home/claude/big/r/in_'+f.__name__+'.jpg';bpy.ops.render.render(write_still=True)
    for x in T:x.hide_render=True
