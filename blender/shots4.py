import bpy,sys
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/Marrows_End_Land.blend');s=bpy.context.scene;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.resolution_percentage=int(sys.argv[1]);s.cycles.samples=int(sys.argv[2]);s.render.use_persistent_data=True
[c for c in s.collection.children if c.name.startswith('01')][0].hide_render=True
for o in sorted([o for o in bpy.data.objects if o.type=='CAMERA'],key=lambda o:o.name):
    if len(sys.argv)>3 and not any(a in o.name for a in sys.argv[3:]):continue
    s.camera=o;s.render.filepath='/home/claude/big/r/m_'+o.name.replace(' ','_')+'.jpg';bpy.ops.render.render(write_still=True);print('ok',o.name,flush=True)
