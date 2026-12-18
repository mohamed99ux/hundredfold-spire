import numpy as np,cv2,json,shutil,os
O='U/Land/';T=O+'Textures/';D='U/up/HundredfoldSpire/';shutil.rmtree('U/up',ignore_errors=True)
for d in('Land/Data','Land/Textures','Editor','Scripts/World'):os.makedirs(D+d)
gr=np.load('out4/world.npz')['grass'];sc=np.load('out4/plants.npz')
m=np.zeros((2049,2049),'u1')
for n in('Crop_Hay','Crop_Oats','Crop_Turnip'):
    for x,y,z,_,s in sc[n]:cv2.circle(m,(int(round(x+1024)),int(round(z+1024))),2,255,-1)
g=gr*(1-cv2.GaussianBlur(m.astype('f4')/255,(0,0),.8));(np.clip(g[:2048,:2048],0,1)*255).astype('u1').tofile(D+'Land/Data/Grass.bytes')
def tone(src,dst,br,sat,t):
    a=cv2.imread(src,-1).astype('f4');c=a[...,:3];k=c.mean(2,keepdims=True);c=np.clip((k+(c-k)*sat)*br*np.array(t[::-1],'f4'),0,255);a=np.dstack([c,a[...,3:]]) if a.shape[2]==4 else c;cv2.imwrite(dst,a.astype('u1'),[1,93] if dst.endswith('jpg') else [])
tone(T+'P_Grass_Albedo.png',D+'Land/Textures/P_Grass_Albedo.png',1.45,.95,(1.02,1.04,.86))
tone(T+'Ground_Grass_Albedo.jpg',D+'Land/Textures/Ground_Grass_Albedo.jpg',.92,.72,(1.10,1.,.92))
tone(T+'Ground_Leaves_Albedo.jpg',D+'Land/Textures/Ground_Leaves_Albedo.jpg',.9,.8,(1.06,1.,.95))
tone(T+'Ground_Chalk_Albedo.jpg',D+'Land/Textures/Ground_Chalk_Albedo.jpg',.60,.9,(1.02,1.,.95))
tone(T+'Ground_Straw_Albedo.jpg',D+'Land/Textures/Ground_Straw_Albedo.jpg',.85,.82,(1.,1.,1.))
J=json.load(open(O+'Data/materials.json'))
C=dict(Far_Trees=.30,P_Bushes_01_png=.34,P_genericBranch01=.36,P_genericBranch02=.36,P_ReedGrass_02=.34,tree_small_02_leaves=.62,P_WhiteBirch01Leaf=.5,P_GenericTree_02=.6,P_Hay=.8)
for e in J['materials']:
    if e['name'] in C:e['col']=[C[e['name']]]*3
json.dump(J,open(D+'Land/Data/materials.json','w'),indent=0)
