import json,math
W=json.load(open('out4/world.json'));IN=json.load(open('inside5.json'));T=W['things'];NB=W['buildings'];L=[]
def loc(p,x,y,z):a=math.radians(p['yaw']);c,s=math.cos(a),math.sin(a);return p['x']-x*c-y*s,p['y']+z,p['z']+x*s-y*c
add=lambda n,t,l,a,b:L.append('%s %.2f %.0f '%(n,t,l)+' '.join('%.2f'%v for v in(*a,*b)))
g=[p for p in T if p['n']=='Village_Gate']
for i,p in enumerate(g):
    s_=-1 if 0 else 1;a=loc(p,2,-16,1.8);b=loc(p,0,0,3.2);add('=gate%d'%i,.1,50,a,b);a=loc(p,-3,14,1.8);add('=gate%db'%i,.1,50,a,b)
def f(n,k=0):
    a=[p for p in T if p['n']==n];return a[min(k,len(a)-1)]
for n,k,d,h in(('Guild_House',0,13,1.8),('Guild_House',1,14,1.8),('Tower_House',0,14,1.8),('Long_House',0,13,1.8),('Manor_House',0,12,1.8),('Tall_House',1,10,1.8),('Cottage_Timber',3,9,1.8),('Cottage_Stone',2,9,1.8),('Granary',0,8,1.6),('Smithy',0,11,1.8),('Village_Wall_Water',0,15,2.2),('Village_Wall_Tower',3,16,1.8)):
    p=f(n,k);add('=h_%s_%d'%(n,k),.1,50,loc(p,3,-d,h),loc(p,0,0,2.2))
for h in IN:
    if not IN[h]['props']:continue
    p=f(h);lev=[]
    for q in IN[h]['props']:
        for l in lev:
            if abs(l[0]-q['p'][2])<1.5:l[1].append(q);break
        else:lev.append([q['p'][2],[q]])
    for i,(z,Q) in enumerate(lev):
        xs=[q['p'][0] for q in Q];ys=[q['p'][1] for q in Q];z=min(q['p'][2] for q in Q);cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2;e=min(1.9,(max(xs)-min(xs))/2);u=min(1.2,(max(ys)-min(ys))/2)
        add('=in_%s_%d'%(h,i),.1,78,loc(p,cx-e*.9,cy-u*.9,z+1.6),loc(p,cx+e,cy+u,z+.7))
fe=[p for p in T if p['n']=='Fence'];fw=[p for p in T if p['n']=='Field_Wall']
for i,(A,k) in enumerate(((fe,20),(fe,400),(fw,30),(fw,600))):
    p=A[k];add('fence%d'%i,.1,50,(p['x']+5,2.0,p['z']+6),(p['x'],.5,p['z']))
L+=['green .08 52 6 1.8 .5 -830 92 -170','wall_out .10 50 40 2.2 -175 -20 3 -146','wall_west .10 50 -205 2 -30 -168 4 -20','harbour .10 52 20 3 66 0 3 20','wheat .30 50 250 2 -252 -120 20 -150','moor_road .08 50 -215 1.8 -12 -830 62 -170','mud .30 52 262 2 -71 480 2 -60','north_road .30 52 118 2 346 260 8 540','quarry_road .30 50 -430 2 392 -775 58 830','meadow .30 52 -196 2.2 236 -60 3 520','above .30 50 60 190 -330 -15 0 -30','ren_back .10 24 7.9 1.75 1.0 6 1.45 .5','ren_far .20 45 8.6 2.2 2.6 6 1.2 .5','guild_a .10 50 8 1.8 -25 20 3 -31','guild_b .10 50 33 1.8 4 49 3 -9','quay .10 52 -30 2 28 -72 3 29','night .83 52 6 1.8 .5 -20 2 -40','dusk .60 52 6 1.8 .5 -30 2 -30']
t=f('Tall_House');
def walk(n,p,x,y,z,dx,dy,s):
    a=loc(p,x,y,z);b=loc(p,x+dx,y+dy,z);L.append('walk %s %.2f %.2f %.2f %.3f %.3f %.1f 0'%(n,*a,b[0]-a[0],b[2]-a[2],s))
walk('Tall_1',t,-1.95,-1.9,.6,0,1,3.2);walk('Tall_2',t,1.95,1.95,3.5,0,-1,3.0);walk('Inn',f('Inn'),-.6,2.52,.75,-1,0,3.2);walk('Pells',f('Pells_House'),1.35,1.63,.7,-1,0,2.6)
for i,p in enumerate(g):walk('gate%d'%i,p,0,-5,.6,0,1,6.0)
open('U/views.txt','w').write('\n'.join(L));print(len(L))
