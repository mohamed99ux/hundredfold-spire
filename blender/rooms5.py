"""checks every room: nothing floats, nothing goes through anything. Moves or removes what is wrong. python rooms5.py fix"""
import bpy,math,json,sys,collections
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/home/claude/big/lib4.blend')
IN=json.load(open('inside.json'));D=bpy.data.objects;FIX=len(sys.argv)>1 and sys.argv[1]=='fix'
SMALL=('Candle_A','Candle_B','Jug_A','Jug_B','Bowl_A','Bowl_B','Basket_B','Tongs')
def mat(p,rot):return Matrix.Translation(V(p))@Matrix.Rotation(math.radians(rot),4,'Z')
def tree(n,M,shrink=.985,lift=.0):
    me=D[n].data;c=sum((V(b) for b in D[n].bound_box),V())/8;v=[M@(c+(p.co-c)*shrink+V((0,0,lift))) for p in me.vertices];return BVHTree.FromPolygons(v,[p.vertices[:] for p in me.polygons])
STA=dict(Tall_House=[(-1.95,-1.3,.4,0,1,3.5),(1.95,1.4,3.3,0,-1,3.0)],Inn=[(-1.15,2.52,.5,-1,0,3.6)],Pells_House=[(.85,1.63,.45,-1,0,2.88)])
rep=collections.Counter();out={}
for h,I in IN.items():
    if not I['props']:out[h]=I;continue
    H=tree(h,Matrix(),1.);P=[dict(q) for q in I['props']];big=[q for q in P if q['n'] not in SMALL];sm=[q for q in P if q['n'] in SMALL];doors=[tree(d['n'],mat(d['p'],d['a'])) for d in I['doors']];door_c=[V(d['p'])+mat((0,0,0),d['a'])@V((d['w']/2 if 'w' in d else .5,0,0)) for d in I['doors']]
    KO=[]
    def kbox(c,dx,dy,sx,sy,h_):
        c=V(c);u=V((dx,dy,0));w_=V((-dy,dx,0));v=[c+u*(a*sx/2)+w_*(b_*sy/2)+V((0,0,z_)) for z_ in(.35,h_) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))];KO.append(BVHTree.FromPolygons(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,2,6,4),(1,3,7,5)]))
    for st in STA.get(h,()):x_,y_,z_,dx,dy,run_=st;kbox((x_-dx*.45,y_-dy*.45,z_),dx,dy,1.0,1.0,1.8);kbox((x_+dx*(run_+.45),y_+dy*(run_+.45),z_+2.9),dx,dy,.85,.95,1.8)
    for d in I['doors']:
        a_=math.radians(d['a']);c_=V(d['p'])+V((math.cos(a_),math.sin(a_),0))*d['w']/2;kbox(c_,math.cos(a_),math.sin(a_),d['w']*.8,1.7,1.8)
    zb=lambda n:min(b[2] for b in D[n].bound_box);zt=lambda n:max(b[2] for b in D[n].bound_box)
    def floor_under(x,y,z):
        l,n,i,d=H.ray_cast(V((x,y,z)),V((0,0,-1)));return None if l is None else l.z
    keep=[]
    big.sort(key=lambda q:-D[q['n']].dimensions.x*D[q['n']].dimensions.y)
    for q in big:
        n=q['n'];hang=n in('Cauldron','Bellow')
        f=floor_under(q['p'][0],q['p'][1],q['p'][2]+.5);g=None if f is None else q['p'][2]+zb(n)-f
        if not hang and g is not None and abs(g)>.02 and abs(g)<1.2:rep[h,n,'off floor %.2f'%g]+=1;q['p'][2]-=g
        def bad(p,rot,why=False):
            T=tree(n,mat(p,rot),.97,.015);a=len(T.overlap(H))
            if a:return 'wall' if why else True
            for k in keep:
                if T.overlap(k[1]):return k[0]['n'] if why else True
            for t in doors:
                if T.overlap(t):return 'door' if why else True
            for t in KO:
                if T.overlap(t):return 'the way to a door or stairs' if why else True
            return False
        w=bad(q['p'],q['rot'],True)
        if w and not hang:
            rep[h,n,'goes through '+str(w)]+=1;ok=None
            for r in(.05,.1,.15,.2,.3,.4,.5,.65,.8,1.0,1.25):
                for a in range(16):
                    for dr in(0,8,-8,90):
                        p=[q['p'][0]+r*math.cos(a*math.pi/8),q['p'][1]+r*math.sin(a*math.pi/8),q['p'][2]];f2=floor_under(p[0],p[1],p[2]+.5)
                        if f2 is None or abs(f2-(q['p'][2]+zb(n)))>.06:continue
                        # stay in the same room: no wall between the old and the new place
                        s=V(q['p'])+V((0,0,.6));e=V(p)+V((0,0,.6));hit=H.ray_cast(s,(e-s).normalized(),(e-s).length) if r>.12 else (None,)
                        if hit[0] is None and not bad(p,q['rot']+dr):ok=(p,q['rot']+dr);break
                    if ok:break
                if ok:break
            if ok:q['p'],q['rot']=ok
            else:rep[h,n,'REMOVED']+=1;continue
        keep.append((q,tree(n,mat(q['p'],q['rot']),1.)))
    ks=[]
    for q in sm:
        n=q['n'];x,y=q['p'][0],q['p'][1];tops=[]
        for k,t in keep:
            l,_,_,_=t.ray_cast(V((x,y,q['p'][2]+.45)),V((0,0,-1)))
            if l is not None and k['n'].split('_')[0] in('Table','Work','Shelf','Stool','Chest','Barrel','Crate'):tops.append((l.z,k,t))
        f=floor_under(x,y,q['p'][2]+.45);best=max([a for a in tops if a[0]>(f or -9)],key=lambda a:a[0],default=None)
        def onedge(t,z,x,y,r=.09):
            return all((lambda l:l is not None and abs(l.z-z)<.03)(t.ray_cast(V((x+r*math.cos(a),y+r*math.sin(a),z+.3)),V((0,0,-1)))[0]) for a in(0,1.57,3.14,4.71))
        if (best is None or f is not None and f>best[0]) and f is not None and abs(q['p'][2]+zb(n)-f)<.32:
            q['p']=[x,y,round(f-zb(n)+.002,3)];ks.append(q);continue # it stands on something that belongs to the house
        if best is None:
            # look for the nearest table in the room
            c=[(math.hypot(k['p'][0]-x,k['p'][1]-y),k,t) for k,t in keep if k['n'].split('_')[0] in('Table','Work','Stool','Chest') and abs(k['p'][2]-q['p'][2])<1.4];c.sort(key=lambda a:a[0])
            if not c or c[0][0]>2.5:rep[h,n,'nothing under it: REMOVED']+=1;continue
            k,t=c[0][1],c[0][2];l,_,_,_=t.ray_cast(V((k['p'][0],k['p'][1],k['p'][2]+2)),V((0,0,-1)));best=(l.z if l else k['p'][2],k,t);x,y=k['p'][0],k['p'][1];rep[h,n,'in the air, back on '+k['n']]+=1
        z,k,t=best
        if not onedge(t,z,x,y):
            cx,cy=k['p'][0],k['p'][1];rep[h,n,'over the edge of '+k['n']]+=1
            for u in(.15,.3,.45,.6,.75,.9,1.):
                a,b=x+(cx-x)*u,y+(cy-y)*u;l=t.ray_cast(V((a,b,z+.45)),V((0,0,-1)))[0]
                if l and onedge(t,l.z,a,b):x,y,z=a,b,l.z;break
            else:rep[h,n,'REMOVED (no flat place)']+=1;continue
        dz=q['p'][2]+zb(n)-z
        if abs(dz)>.012:rep[h,n,'floats %.2f above %s'%(dz,k['n'])]+=1
        p=[x,y,z-zb(n)+.002]
        for u in range(12): # small things do not stand in each other
            if all(math.hypot(p[0]-s['p'][0],p[1]-s['p'][1])>.24 for s in ks if abs(s['p'][2]-p[2])<.3):break
            a=u*2.4;a_,b_=x+.12*(1+u/4)*math.cos(a),y+.12*(1+u/4)*math.sin(a)
            if onedge(t,z,a_,b_):p[0],p[1]=a_,b_
        q['p']=[round(c_,3) for c_ in p];ks.append(q)
    out[h]=dict(I,props=[k for k,_ in keep]+ks)
for k,c in sorted(rep.items()):print('R',*k,c)
print('TOTAL',sum(rep.values()),'props before',sum(len(I['props']) for I in IN.values()),'after',sum(len(I['props']) for I in out.values()))
if FIX:json.dump(out,open('inside5.json','w'))
