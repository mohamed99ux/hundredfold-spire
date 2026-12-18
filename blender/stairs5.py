import bpy,math,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib4.blend');D=bpy.data.objects;MN=lambda n,i:D[n].data.materials[D[n].data.polygons[i].material_index].name;IN=json.load(open('inside5.json'));dg=bpy.context.evaluated_depsgraph_get()
from mathutils import Matrix
def T(n,p=(0,0,0),r=0):M=Matrix.Translation(V(p))@Matrix.Rotation(math.radians(r),4,'Z');me=D[n].data;return BVHTree.FromPolygons([M@v.co for v in me.vertices],[q.vertices[:] for q in me.polygons])
for h,name,x,y,n,rise,run,d,z in(('Tall_House','first',-1.95,-1.3,14,.21,.25,(0,1),.4),('Tall_House','second',1.95,1.4,12,.212,.25,(0,-1),3.3),('Inn','stairs',-1.15,2.52,14,.2145,.257,(-1,0),.5),('Pells_House','stairs',.85,1.63,12,.2155,.24,(-1,0),.45)):
    NM=[h]+[q['n'] for q in IN[h]['props']];S=[T(h)]+[T(q['n'],q['p'],q['rot']) for q in IN[h]['props']];d=V((*d,0));bad=[];R=.26
    for k in range(-10,n*4+10):
        u=k/4;p=V((x,y,0))+d*run*u;fl=None
        for t in S[:1]:
            hit=t.ray_cast(V((p.x,p.y,z+min(max(u+1,0),n)*rise+.35)),V((0,0,-1)))
            if hit[0]:fl=hit[0].z
        if fl is None or fl<z-.2:bad.append((round(u,1),'no floor'));continue
        for dz in(.5,1.0,1.75):
            for a in range(8):
                o=V((p.x,p.y,fl+dz));e=V((math.cos(a*math.pi/4),math.sin(a*math.pi/4),0))
                for nn,t in zip(NM,S):
                    q=t.ray_cast(o,e,R)
                    if q[0]:bad.append((round(u,1),'side %.1f a%d %s %s z%.2f'%(dz,a*45,nn,MN(nn,q[2]),q[0].z)));break
        for nn,t in zip(NM,S):
            q=t.ray_cast(V((p.x,p.y,fl+.3)),V((0,0,1)),1.55)
            if q[0]:bad.append((round(u,1),'head %.2f %s %s z%.2f'%(q[0].z-fl,nn,MN(nn,q[2]),q[0].z)))
    print('STAIRS',h,name,'OK' if not bad else '',len(bad));import collections;g=collections.OrderedDict();[g.setdefault(b[1].split(' z')[0],[]).append((b[0],b[1].split(' z')[-1])) for b in bad];[print('STAIRS    ',k,len(v),v[0],v[-1]) for k,v in g.items()]
