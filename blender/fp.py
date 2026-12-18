import sys;sys.path.insert(0,'.')
import houses,paths,json;from bld import *
fp={}
for f in houses.ALL+[paths.field_wall,paths.stone_bridge,paths.timber_bridge]:
    o=f();v=[p.co for p in o.data.vertices if p.co.z<2.2];fp[o.name]=[round(x,2) for x in(min(p.x for p in v),max(p.x for p in v),min(p.y for p in v),max(p.y for p in v))];print(o.name,fp[o.name])
json.dump(fp,open('fp.json','w'))
