import sys,os,glob,math;sys.path[:0]=['/home/claude/ph','/home/claude/big']
import bpy,numpy as np,bmesh
from mathutils import Vector as V,Matrix
from bld import MAT,SC
import bld,mat3td
PH='/home/claude/ph/';OG=PH+'og/'
def find(n):return glob.glob(OG+'**/'+n,recursive=True)[0]
def boxuv(me,only=None):
    """lay our photo materials over a borrowed shape: up stays up, wood grain follows the longest side"""
    uv=(me.uv_layers.active or me.uv_layers.new()).data;vs=me.vertices;names=[m.name if m else '' for m in me.materials]
    for p in me.polygons:
        mn=names[p.material_index] if names else ''
        if mn not in SC or mn in('Glass','Plants','Glow','Dark'):
            if mn=='Glass':
                q=[vs[i].co for i in p.vertices];n=p.normal;t=V((0,0,1)).cross(n);t=t.normalized() if t.length>.1 else V((1,0,0));a=[c.dot(t) for c in q];b=[c.z for c in q]
                for k,l in enumerate(p.loop_indices):uv[l].uv=((a[k]-min(a))/(max(a)-min(a)+1e-5),(b[k]-min(b))/(max(b)-min(b)+1e-5))
            continue
        su,sv=SC[mn];n=p.normal
        if abs(n.z)>.97:t=V((1,0,0));b=V((0,1,0))
        else:t=V((0,0,1)).cross(n).normalized();b=n.cross(t)
        if mn in('Beam','Board','Planks','PlanksGrey','Door'):
            e=max(((vs[p.vertices[i]].co-vs[p.vertices[i-1]].co) for i in range(len(p.vertices))),key=lambda q:q.length)
            if e.length>0:b=e.normalized();t=b.cross(n).normalized()
        o=(p.index*7%13)*.077 if mn in('Beam','Board') else 0
        for l in p.loop_indices:c=vs[me.loops[l].vertex_index].co;uv[l].uv=(c.dot(t)/su+o,c.dot(b)/sv+o)
def join(ob,name,mp=None,scale=1.,bottom=True,centre=True,tris=None,rot=0,sharp=True):
    for o in ob:
        w=o.matrix_world.copy();o.parent=None;o.matrix_world=w;o.hide_set(False);o.hide_viewport=False
        if o.data.users>1 or o.data.library:o.data=o.data.copy()
        U=o.data.uv_layers;act=next((u.name for u in U if u.active_render),None) if U else None
        for u in [u.name for u in U if u.name!=act]:U.remove(U[u])
        if act:U[0].name='UVMap'
    bpy.ops.object.select_all(action='DESELECT')
    for o in ob:o.select_set(True)
    bpy.context.view_layer.objects.active=ob[0]
    bpy.ops.object.convert(target='MESH')
    if len(ob)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
    if rot:me.transform(Matrix.Rotation(math.radians(rot),4,'Z'))
    if scale!=1:me.transform(Matrix.Scale(scale,4))
    if mp:
        for i,m in enumerate(list(me.materials)):
            k=(m.name if m else '').split('.')[0].replace('_s_','');t=mp.get(k,mp.get('*'))
            if t:me.materials[i]=MAT(t)
        me.update();boxuv(me)
    f=sum(len(p.vertices)-2 for p in me.polygons)
    if tris and f>tris:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free();d=o.modifiers.new('d','DECIMATE');d.ratio=tris/f;bpy.ops.object.modifier_apply(modifier='d')
    v=np.array([p.co[:] for p in o.data.vertices]);lo,hi=v.min(0),v.max(0);o.data.transform(Matrix.Translation((-(lo[0]+hi[0])/2 if centre else 0,-(lo[1]+hi[1])/2 if centre else 0,-lo[2] if bottom else 0)));o.name=o.data.name=name;o.location=(0,0,0);return o
def blend(f,groups,mp=None,scale=1.,**k):
    """groups: new name -> list of object names (or None for everything)"""
    want=None if any(l is None for l in groups.values()) else {q for l in groups.values() for q in l}
    with bpy.data.libraries.load(f) as(a,b):
        nm=[q for q in a.objects if want is None or q in want];b.objects=list(nm)
    nm=list(nm);src={}
    for q,o in zip(nm,b.objects):
        if o is None:continue
        src[q]=o
        if o.type=='MESH' and o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    for q,o in src.items():
        if o.library:continue
        o.name='_src_'+q
        if o.type=='MESH' and o.data.library:o.data=o.data.copy()
        for s_ in o.material_slots:
            if s_.material and s_.material.library:s_.material=s_.material.copy()
            if s_.material and not s_.material.name.startswith(('_s_','P_')):s_.material.name=('_s_' if mp else 'P_')+s_.material.name.split('.')[0]
    bpy.context.view_layer.update();new=[]
    for n,l in groups.items():
        ob=[o for q,o in src.items() if o.type=='MESH' and (q in l if l is not None else (len(o.data.materials) and o.data.materials[0]))]
        cp=[]
        for o in ob:q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);cp.append(q)
        if not cp:print('!! nothing for',n);continue
        new.append(join(cp,n,mp,scale,**k))
    for o in list(src.values()):
        try:
            if o:bpy.data.objects.remove(o)
        except ReferenceError:pass
    return new
WOOD=dict(WoodPlanksOld='Board',WoodFinished='Board',WoodLight='Board',TreeLogEdgeWeathered='Board',LogEdgeWeathered='Board',RustedMetal='Iron',WroughtIron='Iron',ClothGray='Linen',ClothBlack='Blanket',ClothBrown='Sackcloth',Cloth='Sackcloth',Rope='Rope',Wood='Board',Pottery='Clay',Wicker='ReedCut',WickerRound='ReedCut',Leather='Leather',BrownLeather='Leather',Sandstone='Block',Peas='Sackcloth',Wheat='ReedCut',OakBark='Bark',Coal='Dark',GreyBrick='StoneB',Stone='Block',HotIron='Glow')
def flat(n,c,r,s=None):
    """plain coloured stuff keeps the weave of sackcloth"""
    if bpy.data.materials.get(n):return
    m=MAT('Sackcloth').copy() if s else bpy.data.materials.new(n);m.name=n;m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF']
    if s:
        a=p.inputs['Base Color'].links[0].from_socket;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;nt.links.new(a,x.inputs[6]);x.inputs[7].default_value=(*c,1);nt.links.new(x.outputs[2],p.inputs['Base Color'])
    else:p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=r;SC[n]=(.6,.6)
def gltf(n,file,tris,scale=1.):
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}md/{file}/1k/{file}_1k.gltf');ob=[o for o in bpy.data.objects if o not in b];ms=[o for o in ob if o.type=='MESH'];r=join(ms,n,None,scale,tris=tris)
    for o in ob:
        try:
            if o!=r:bpy.data.objects.remove(o)
        except ReferenceError:pass
    return r
def furniture():
    flat('Linen',(1.9,1.85,1.7),.9,1);flat('Blanket',(.55,.20,.16),.95,1);flat('Clay',(.30,.145,.085),.55);flat('Leather',(.085,.045,.025),.5)
    f=find('medievalfurniture.blend');blend(f,dict(Table_Old=['TableOld'],Table_Kitchen=['TableKitchenOld'],Work_Table=['WorkTable'],Chair_Old=['ChairOld'],Chair_Small=['ChairFinished'],Chair_Pell=['ChairOld'],Stool_Side=['TableBedside'],Bed_Set=['Bed','Blanket','PillowWhite'],Chest=['ChestBottom','ChestLock','ChestTop']),WOOD)
    bpy.data.objects['Chair_Old'].data.transform(Matrix.Scale(.8,4));bpy.data.objects['Table_Kitchen'].data.transform(Matrix.Scale(.82,4));bpy.data.objects['Table_Old'].data.transform(Matrix.Scale(.85,4));bpy.data.objects['Chair_Small'].data.transform(Matrix.Scale(.62,4));bpy.data.objects['Work_Table'].data.transform(Matrix.Scale(.8,4))
    blend(find('medievalbenchesexport.blend'),dict(Bench_Old=['BenchWoodOld'],Pew=['BenchWoodOld']),WOOD);bpy.data.objects['Pew'].data.transform(Matrix.Diagonal((1.55,.9,.95,1)))
    blend(find('medievalbookshelfs.blend'),dict(Shelf_Big=['shelf'],Shelf_Small=['BookCase']),WOOD);bpy.data.objects['Shelf_Big'].data.transform(Matrix.Diagonal((.75,.45,.56,1)))
    blend(find('medievalcauldron.blend'),dict(Cauldron=None),{'*':'Iron'},.55)
    blend(find('medievalcandles.blend'),dict(Candle_A=['CandleStick','CandleLint','CandleBass'],Candle_B=['CandleStand.001','CandleStick.001']),None);blend(find('medievalcandles.blend'),dict(Candle_Tall=['CandleStand.001','CandleStick.001']),None);bpy.data.objects['Candle_A'].data.transform(Matrix.Scale(.6,4));bpy.data.objects['Candle_B'].data.transform(Matrix.Scale(.7,4));bpy.data.objects['Candle_Tall'].data.transform(Matrix.Diagonal((1.9,1.9,3.2,1)))
    blend(find('ContainersUpload.blend'),dict(Sack_A=['Sack1_1'],Sack_B=['Sack2_1'],Jug_A=['Jug2_3'],Jug_B=['Jug1_2'],Bowl_A=['Bowl1_1'],Bowl_B=['Bowl1_2'],Basket_A=['Basket1_4'],Basket_B=['Basket2_3'],Crate_A=['Crate3_1'],Crate_B=['Crate2_2'],Barrel_Lying=['Barrel1_4']),WOOD)
    for n in('Jug_A','Jug_B','Bowl_A','Bowl_B'):bpy.data.objects[n].data.transform(Matrix.Scale(.62 if 'Bowl' not in n else .6,4))
    blend(find('Smith1Upload.blend'),dict(Grindstone=['Grindstone'],Bellow=['Bellow'],Tongs=['Tong Open','Bolt Tong Open','Rivet Tong Open','Tong2 Open','Hollow-bit Tong Open','Pick-up Tong Open','SmithsHammer','SmithsHammer2','SmithsHammer3','SmithsHammer4','Cold Sett']),WOOD,bottom=False);bpy.data.objects['Grindstone'].data.transform(Matrix.Scale(.8,4))
    gltf('Barrel_Real','wine_barrel_01',3000);gltf('Crate_Real','wooden_crate_02',1500);gltf('Bucket_Real','wooden_bucket_01',1500);gltf('Ladder','wooden_ladder',1500,2.1)

HOUSE=dict(Wood='Beam',RoofTiles='Tile',Plaster='Plaster',GreyBrick2='StoneB',GreyStone2='Block',WindowBlue1='Glass',WindowBlue2='Glass',LogEdgeWeathered='Beam',DoorType1_2='Door',DoorType1_1='Door',RustedMetal='Iron',Stone='Block',Brick='Brick',StoneWall='Stone',RoofTilesWood='TileOld',DarkStone='StoneOld',TreeLogEdgeWeathered='Beam',Sign='Planks',Metal='Copper',WroughtIron='Iron',Marble='Marble',RoofTilesStone='Slate',ChurchDoor1='Door',Flag='Blanket',Black='Dark')
TH={}
def big():
    """whole buildings from the CC0 packs, dressed in our own photo materials"""
    flat('Copper',(.16,.21,.18),.5)
    SC['Marble']=(3,3)
    for n,f,s in(('Guild_House','House1Upload.blend',1),('Long_House','House2_1Upload.blend',1),('Tower_House','House3Upload.blend',1),('Manor_House','House4Upload.blend',1),('Saw_Mill','WaterPoweredSawmillUpload.blend',1.15),('Roadside_Tavern','medievaltavern.blend',1.1),('Old_Fort','GateHouse2Upload.blend',1.2),('Great_Abbey','church.blend',.62),('Saint_Statue','InnansorraStatueUpload.blend',2.2),('Stone_Temple','medievalstonetemple.blend',.8)):
        mp=dict(HOUSE)
        if n=='Long_House':mp['Plaster']='PlasterB'
        if n=='Tower_House':mp.update(RoofTiles='TileOld',Plaster='PlasterC')
        if n in('Great_Abbey',):mp.update(GreyBrick2='Stone')
        if n in('Stone_Temple',):mp.update(Stone='Block')
        if n=='Saint_Statue':mp['Marble']='Block'
        blend(find(f),{n:None},mp,s,**(dict(tris=9000) if n=='Saint_Statue' else {}))
    f=find('fantasy_ruins_pack_for_blender.blend')
    blend(f,dict(Ruin_Cathedral=['CathedralRuinOne300'],Ruin_Arches=['Object.002'],Ruin_Wall=['Object.004'],Ruin_Circle=['SpeakingStonesOne300'],Ruin_Temple_A=['TempleRuinTwo300'],Ruin_Temple_B=['templeRuinTwo300'],Ruin_Pillar_A=['RomanTypeColOne200'],Ruin_Pillar_B=['PillarSegmentOne200'],Ruin_Altar=['Object']),None)
    f=find('medievalsurvivalprops.blend');blend(f,dict(Log_Shack=['LogShackShort'],Log_House=['LogShackTall'],Watch_Tower=['LogTower'],Log_Bench=['LogBench']),dict(TreeBarkOak='Bark',TreeLogEdge='Board'));
    f=find('medievaltents.blend');blend(f,dict(Tent_Stall=['BaseBoards','ClothFlat','PolesFlat'],Tent_Open=['ClothArched','PolesArched'],Tent_Small=['PolesClosed','ClothClosed']),dict(WoodLight='Board',ClothBrown='Sackcloth'),1.5)
DAE=dict(Palm_A='Palm01.DAE',Palm_B='Palm02.DAE',Palm_C='Palm03.dae',Palm_Beach='BeachPalm01.DAE',Banana_A='Banana01.DAE',Banana_B='Banana02.DAE',Bamboo_A='Bamboo01.DAE',Bamboo_B='Bamboo_02.dae',Ceiba='CiabaTree_01.dae',Copal='CopalTree01.DAE',Monstera='Phila01.DAE',Fern='TropicFern01.DAE',Jungle_Hut='JungleHut01.DAE',Jungle_Rock='JungleOverhang.DAE',Pine_Tall='Conifer04_Tall.DAE',Birch='WhiteBirch01.DAE',Oak='genericTree_01.dae',Bush_A='genericBush_02.dae',Bush_B='genericBush_03.dae',Bush_C='africaBush_01.DAE',Reeds='waterReeds_01.DAE',Rock_Grey='LargeRock01.DAE',Rock_Moss='MossRock01.DAE',Rock_Square='SquareRock01.DAE',Rock_Beach='BeachRock_01.dae',Tall_Grass='LongGrass_GC.DAE')
DESERT=dict(Baobab='AfricanBoabab_01.DAE',Acacia_A='acacciaTree_01.DAE',Acacia_B='umbrellaAcaciaFul_01.dae',Dead_Tree='af_deadTree_01.dae',Thorn='africanThornbush_01.DAE',Dry_Bush='yellowBush_01.dae',Dry_Grass='africaGrass_01.DAE',Red_Rock_A='africaRock_05.DAE',Red_Rock_B='africaRock_06.dae',Sand_Rock_A='AfricaRock_02.DAE',Sand_Rock_B='africaRock_04.DAE')
def plants(which=None):
    for n,f in (which or DAE).items():
        K,miss=mat3td.load(find(f));names={m for m in miss}
        for o in K: # drop the faces that only exist for the old engine's collisions
            bm=bmesh.new();bm.from_mesh(o.data);bad=[p for p in bm.faces if o.material_slots and o.material_slots[p.material_index].name in names and 'Color' in o.material_slots[p.material_index].name]
            if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
            lo=[v for v in bm.verts if not v.link_faces]
            if lo:bmesh.ops.delete(bm,geom=lo,context='VERTS')
            bm.to_mesh(o.data);bm.free()
        for o in [o for o in bpy.data.objects if o.type in('EMPTY','ARMATURE','LIGHT','CAMERA')]:bpy.data.objects.remove(o)
        o=join(K,n,None,bottom=False);z=min(v.co.z for v in o.data.vertices);o.data.transform(Matrix.Translation((0,0,-z-(.15 if o.dimensions.z>3 else .05))))
        if n.startswith(('Rock_','Jungle_Rock')):
            o.data.materials.clear();o.data.materials.append(MAT('RockDark'));[setattr(p,'material_index',0) for p in o.data.polygons];o.data.update();boxuv(o.data)
        for m in o.data.materials:
            if m and not m.name.startswith(('P_','RockDark')):m.name='P_'+m.name
