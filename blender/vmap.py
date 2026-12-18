import json,cv2,numpy as np,math,sys
src=sys.argv[1] if len(sys.argv)>1 else 'out4/world.json'
W=json.load(open(src));FP=json.load(open('fp.json'));w=np.load(src.replace('world.json','world.npz'));h=w['h']
E=260;K=3.4;n=int(2*E*K);c=1024;sub=h[c-E:c+E,c-E:c+E];im=cv2.resize(sub,(n,n));b=np.clip(90+im*14,20,230).astype('u1');v=cv2.merge([b,b,b]);v[im<-.6]=(170,120,60)
P=lambda x,z:(int((x+E)*K),int((z+E)*K))
g=cv2.imread('r/world4.png')[::-1][c-E:c+E,c-E:c+E];v=cv2.addWeighted(v,.45,cv2.resize(g[::1],(n,n)),.55,0)
for p in W['things']:
    if abs(p['x'])>E or abs(p['z'])>E:continue
    if p['n'] in('Fence','Field_Wall'):
        a=math.radians(p['yaw']);e=1.5*p['s'];cv2.line(v,P(p['x']-e*math.cos(a),p['z']+e*math.sin(a)),P(p['x']+e*math.cos(a),p['z']-e*math.sin(a)),(0,220,255),2);continue
    if p['n'] in('Fence_Post','Field_Wall_End'):cv2.circle(v,P(p['x'],p['z']),3,(255,255,0),-1);continue
    if p['n'].startswith(('Crate','Barrel','Sack','Wood','Stump','Bucket','Basket')):continue
    f=FP.get(p['n'])
    if f:
        a=math.radians(p['yaw']);C,S=math.cos(a),math.sin(a);q=np.array([P(p['x']-x*C-y*S,p['z']+x*S-y*C) for x,y in((f[0],f[2]),(f[1],f[2]),(f[1],f[3]),(f[0],f[3]))]);cv2.polylines(v,[q],True,(40,40,255),2);p['n'].startswith('Village_W') or cv2.putText(v,p['n'][:7],P(p['x']-5,p['z']),0,.33,(255,255,255),1)
    
for t in range(-250,251,50):cv2.putText(v,str(t),(P(t,0)[0],12),0,.4,(0,255,255),1);cv2.putText(v,str(t),(2,P(0,t)[1]),0,.4,(0,255,255),1);cv2.line(v,P(t,-E),P(t,E),(90,90,90),1);cv2.line(v,P(-E,t),P(E,t),(90,90,90),1)
cv2.imwrite('r/vmap.jpg',v,[1,88])
