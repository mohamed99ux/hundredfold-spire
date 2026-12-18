import json,math
W=json.load(open('out4/world.json'));IN=json.load(open('inside5.json'));T=json.load(open('U/Land/Data/things.json'));L=[]
for p in W['things'][:W['buildings']]:
    I=IN.get(p['n'])
    if not I or not I['props']:continue
    lev=[]
    for q in I['props']:
        for l in lev:
            if abs(l[0]-q['p'][2])<1.5:l[1].append(q);break
        else:lev.append([q['p'][2],[q]])
    a=math.radians(p['yaw']);c,s=math.cos(a),math.sin(a)
    for z,Q in lev:
        xs=[q['p'][0] for q in Q];ys=[q['p'][1] for q in Q];w=(max(xs)-min(xs));zz=min(q['p'][2] for q in Q)+1.95;y=(max(ys)+min(ys))/2
        for x in([(max(xs)+min(xs))/2] if w<6 else [min(xs)+w*.22,max(xs)-w*.22]):L.append(dict(n='Day',x=round(p['x']-x*c-y*s,3),y=round(p['y']+zz,3),z=round(p['z']+x*s-y*c,3),yaw=0,s=1,flip=0,sx=1))
T['daylight']=L;json.dump(T,open('U/Land/Data/things.json','w'));print('daylight',len(L),{k:len(v) for k,v in T.items()})
