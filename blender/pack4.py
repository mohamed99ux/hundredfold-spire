import bpy,os,shutil
O='/home/claude/big/deliver/Marrows_End_Land';shutil.rmtree(O,ignore_errors=True);os.makedirs(O+'/textures')
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/Marrows_End_Land.blend')
for i in bpy.data.images:
    if i.source!='FILE':continue
    if i.packed_file:continue
    p=bpy.path.abspath(i.filepath)
    if not os.path.exists(p):print('MISSING',i.name,p,i.users);continue
    if '/ph/' in p:i.pack();continue
bpy.ops.wm.save_as_mainfile(filepath=O+'/Marrows_End_Land.blend',compress=True)
for i in bpy.data.images:
    if i.source!='FILE' or i.packed_file:continue
    p=bpy.path.abspath(i.filepath)
    if os.path.exists(p):n=os.path.basename(p);shutil.copy(p,O+'/textures/'+n);i.filepath='//textures/'+n
def lc(l,n):
    if l.name.startswith(n):return l
    for c in l.children:
        r=lc(c,n)
        if r:return r
v=bpy.context.view_layer.layer_collection
for n in('Crops','Grass by','Hedges','Trees','Woods','Water plants','Rocks','Grass near','Inside the houses'):
    c=lc(v,n)
    if c:c.hide_viewport=True
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':a.spaces[0].clip_end=6000;a.spaces[0].clip_start=.1;a.spaces[0].shading.type='SOLID'
bpy.context.scene.render.filepath='//render';bpy.ops.wm.save_mainfile(compress=True)
if os.path.exists(O+'/Marrows_End_Land.blend1'):os.remove(O+'/Marrows_End_Land.blend1')
print('PACK',len(bpy.data.images))
