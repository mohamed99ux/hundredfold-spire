import numpy as np,cv2,json,shutil,os
O='U/Land/';T=O+'Textures/'
h=np.load('out4/world.npz')['h'];w=np.load('out4/w0.npy');st=np.clip(np.load('out4/straw.npy'),0,1);lo,hi=float(h.min())-.5,float(h.max())+.5
((h-lo)/(hi-lo)*65535).round().astype('<u2').tofile(O+'Data/Height.bytes')
soil=w[5];L=[w[0],w[1],w[2],w[3],w[4],soil*(1-st),w[6]+w[7],soil*st];L=np.stack([(a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4 for a in L]);L/=L.sum(0)+1e-6;z=np.zeros_like(L[0])
for n,ii in(('A',(0,1,2)),('B',(3,4,5)),('C',(6,7,None))):cv2.imwrite(O+f'Data/Ground_{n}.png',(np.dstack([L[i] if i is not None else z for i in ii][::-1])[::-1]*255).round().astype('u1')) # first row of the picture is the far side
json.dump(dict(size=2048.,res=2049,hmin=lo,hmax=hi,water=-.6),open(O+'Data/land.json','w'))
TX='tex/'
def put(src,dst):
    for s in('_Albedo.jpg','_Normal.jpg'):shutil.copy(TX+src+s,T+dst+s)
    m=cv2.imread(TX+src+'_Mask.png',-1);cv2.imwrite(T+dst+'_Mask.png',cv2.resize(m,(1024,1024),interpolation=cv2.INTER_AREA))
for a,b in(('Grass4','Ground_Grass'),('Path','Ground_Path'),('Cobble','Ground_Cobble'),('Mud','Ground_Mud'),('Leaves','Ground_Leaves'),('Soil','Ground_Soil'),('Chalk','Ground_Chalk')):put(a,b)
put('Leaves','Ground_Straw');a=cv2.imread(TX+'ReedCut_Albedo.jpg').astype('f4');b=cv2.imread(TX+'Soil_Albedo.jpg').astype('f4');a=a/a.mean((0,1))*np.array((62,118,158))*.82;m=np.clip((cv2.imread(TX+'ReedCut_Albedo.jpg',0).astype('f4')-40)/60,0,1)[...,None];cv2.imwrite(T+'Ground_Straw_Albedo.jpg',np.clip(a*m+b*(1-m)*.9,0,255),[1,93]);shutil.copy(TX+'ReedCut_Normal.jpg',T+'Ground_Straw_Normal.jpg')
# far trees
at=np.zeros((1024,2048,4),'u1')
for k in range(4):
    i=cv2.imread('/tmp/bb_%d.png'%k,-1);al=i[...,3:].astype('f4')/255;c=i[...,:3].astype('f4');s=14;bg=cv2.GaussianBlur(c*al,(0,0),s)/(cv2.GaussianBlur(al[...,0],(0,0),s)[...,None]+1e-3);c=np.where(al>.6,c,bg);at[:,k*512:k*512+512]=np.dstack([c,al*255]).clip(0,255).astype('u1')
cv2.imwrite(T+'Far_Trees_Albedo.png',at);cv2.imwrite('r/ft.png',np.where(at[...,3:]>100,at[...,:3],200))
# far land painting
import sys;sys.path.insert(0,'/home/claude/vil');from tex import fbm
N=4096;co=np.load('/tmp/far.npy');from scipy.interpolate import griddata
S=11200.;g=(np.arange(512)+.5)/512*S-S/2;X,Z=np.meshgrid(g,g);H=griddata(np.c_[-co[:,0],-co[:,1]],co[:,2],(X,Z),method='linear',fill_value=5.);gz,gx=np.gradient(H,S/512);sl=cv2.resize(np.hypot(gx,gz).astype('f4'),(N,N));H=cv2.resize(H.astype('f4'),(N,N));n1=cv2.resize(fbm(3,2.,6,200,n=1024).astype('f4'),(N,N));n2=cv2.resize(fbm(4,1.6,60,500,n=1024).astype('f4'),(N,N))
gr=np.array((34,62,56.));dk=np.array((26,44,36.));rk=np.array((92,94,92.));fd=np.array((60,108,132.));m=lambda a:np.clip(a,0,1)[...,None]
c=gr*(1+.18*n2[...,None]);c=c*(1-m(n1*.9-.2))+dk*(1+.25*n2[...,None])*m(n1*.9-.2);c=c*(1-m(sl*2.2-.75+n2*.25))+rk*(1+.15*n2[...,None])*m(sl*2.2-.75+n2*.25);c=c*(1-m((H-260)/120+n2*.4))+rk*1.15*m((H-260)/120+n2*.4)
cv2.imwrite(T+'Far_Land_Albedo.jpg',np.clip(c[::-1],0,255),[1,92])
J=json.load(open(O+'Data/materials.json'))
for e in J['materials']:
    if e['m']:e['cut']=0
    if e['a']:e['col']=[1,1,1]
    if e['name']=='Far_Trees':e.update(a='Far_Trees_Albedo.png',cut=1)
    if e['name']=='Linen':e['col']=[1.,.97,.88]
    if e['name']=='Blanket':e['col']=[.42,.20,.16]
    if e['name']=='_s_RoofTiles3':e.update({k:'Tile'+s for k,s in(('a','_Albedo.jpg'),('n','_Normal.jpg'),('m','_Mask.png'))})
    if e['name']=='_s_Nails':e['col']=[.06,.055,.05]
J['materials'].append(dict(name='Far_Land',a='Far_Land_Albedo.jpg',n=None,m=None,cut=0,col=[1,1,1],rough=1,metal=0,emit=[0,0,0]))
for e in J['materials']:
    for k in('a','n','m'):e[k]=e[k] or ''
json.dump(J,open(O+'Data/materials.json','w'),indent=0)
miss=[e[k] for e in J['materials'] for k in('a','n','m') if e[k] and not os.path.exists(T+e[k])];print('missing',miss,lo,hi)
