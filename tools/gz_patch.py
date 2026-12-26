# swap single parts into the finished files without redoing the whole plan.  python3 gz_patch.py zagh arts
import pickle,json,sys,os,re,shapely,numpy as np
from shapely.geometry import Polygon,Point
from shapely.geometry.polygon import orient
src=open('build_gezira.py').read().split('\n');exec(next(l for l in src if l.startswith('INFO=')));exec('\n'.join(l for l in src if l.startswith(('dm=','polys='))))
F=json.load(open('site/gz_far.json'));z=json.load(open('site/gezira.json'))
for k in sys.argv[1:]:
    r,so=pickle.load(open(f'work/gz/{k}.pkl','rb'));e=dict(id='gz_'+k,name=INFO[k][0],info=INFO[k][1],r=dict(zagh=200,shawqi=90).get(k) or r['near']['r'],far=r['far'],p=1);F=[q for q in F if q['id']!=e['id']]+[e] if e['id'] not in [q['id'] for q in F] else [e if q['id']==e['id'] else q for q in F]
    json.dump(r['phone'],open(f'site/gz_{k}_p.json','w'),separators=(',',':'));json.dump(r['near'],open(f'site/gz_{k}.json','w'),separators=(',',':'))
    if k in('zagh','shawqi'):
        c=Point(*dict(zagh=(-1339,-617),shawqi=(-1302,-475.5))[k]);n=len(z['solid']);z['solid']=[s for s in z['solid'] if Polygon(np.array(s[1][0]).reshape(-1,2)/10).centroid.distance(c)>1.5];print('old solids out',n-len(z['solid']))
        for q,h in so:z['solid']+=[[round(h*10),ring(orient(p.simplify(.08),1))] for p in polys(q)]
IT=z['items'];o=[]
for i in range(0,len(IT),5):
    t=IT[i:i+5]
    if t[0] in(13,26) and Point(t[1]/10,t[2]/10).distance(Point(-1302,-475.5))<1:continue
    if t[0]==13:
        p=(t[1]/10,t[2]/10);print('standing figure at',p)
        if abs(p[0]+1291)<2:continue
        t=[26,*t[1:4],125]
    o+=t
z['items']=o;json.dump(F,open('site/gz_far.json','w'),separators=(',',':'));json.dump(z,open('site/gezira.json','w'),separators=(',',':'));print({f:os.path.getsize('site/'+f)//1000 for f in os.listdir('site') if 'zagh' in f or 'arts' in f or 'gz_far' in f})
