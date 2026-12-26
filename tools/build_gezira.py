# Southern Gezira for the site.  python3 gz_ground.py && python3 gz_models.py && python3 gz_opera_plan.py && python3 build_gezira.py
# writes site/gezira.json (ground, fences, furniture, trees, which old blocks to clear, solid outlines), site/gz_far.json and site/gz_<part>.json
import json,pickle,os,shapely,numpy as np,collections
from shapely.geometry import Polygon,Point,box
from shapely.geometry.polygon import orient
H=os.path.dirname(os.path.abspath(__file__))+'/';PL=pickle.load(open(H+'work/plan.pkl','rb'));BL=json.load(open(H+'site/buildings.json'));LAY={r[0]:r[1:] for r in json.load(open(H+'site/layers.json'))}
dm=lambda c:[int(v) for p in list(c)[:-1] for v in(round(p[0]*10),round(p[1]*10))];ring=lambda q:[dm(r.coords) for r in [q.exterior,*q.interiors]]
polys=lambda g:[q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>.3]
INFO=dict(tower=['Cairo Tower','187 m, finished in 1961. A concrete lattice shaped like a lotus stem, behind a granite entrance block with a copper eagle. The viewing deck is at 143 m.'],opera=['Cairo Opera House','Opened in 1988 on the old exhibition grounds. Domes, courts, arcades and front modelled from photographs and the satellite view.'],arts=['Museum of Modern Egyptian Art and Palace of Arts','With the Music Library, the round pavilion and the gate on the square. Footprints mapped, fronts modelled from photographs.'],zagh=['Saad Zaghloul','Leader of the 1919 revolution, by the sculptor Mahmoud Mokhtar. He stands on four bundles of papyrus with bronze women between them and Nile boats in relief below. Shapes from photographs, height approximate.'],shawqi=['Ahmed Shawqi','The poet known as the Prince of Poets, seated with a rose and a scroll. Place from the map, shape from photographs.'],artsw=['Opera grounds, west side','The domed hall, the Hanager Arts Centre and the Creativity Centre. Footprints mapped, fronts simplified.'],ahly=['Sports club','Stands, halls, pools and clubhouse. Footprints mapped, details modelled.'],pclub=['Clubs on Al-Borg Street','Footprints mapped, fronts invented.'],gclub=['Gezira Sporting Club','Founded in 1882. Pitches, courts, race track and pools follow the map.'],south=['South end of Gezira','The round hotel tower, the Mokhtar Museum and the clubs by the river. Footprints mapped, fronts simplified.'])
far=[];sol=[]
for k in INFO:
    r,so=pickle.load(open(f'{H}work/gz/{k}.pkl','rb'));far.append(dict(id='gz_'+k,name=INFO[k][0],info=INFO[k][1],r=dict(zagh=200,shawqi=90).get(k) or r['near']['r'],far=r['far'],**(dict(p=1) if r.get('phone') else {})));json.dump(r['phone'],open(f'{H}site/gz_{k}_p.json','w'),separators=(',',':')) if r.get('phone') else None;json.dump(r['near'],open(f'{H}site/gz_{k}.json','w'),separators=(',',':'))
    for q,h in so:sol+=[[round(h*10),ring(orient(p.simplify(.08),1))] for p in polys(q)]
json.dump(far,open(H+'site/gz_far.json','w'),separators=(',',':'))
# blocks that go: everything on the island's club and park land; the flats of Zamalek stay
RES=Polygon([(-1535,905),(-1535,700),(-1500,600),(-1478,560),(-1452,478),(-1390,478),(-1380,905)]);NORTH=780;kill=[];keep=[];ty=[]
for i,b in enumerate(BL):
    q=Polygon(np.array(b[4][0]).reshape(-1,2)/10).buffer(0)
    if q.is_empty or not PL['AREA'].contains(q.centroid):continue
    c=q.centroid
    if RES.contains(c) or c.y>NORTH:
        keep.append(i)
        if PL['SP'].intersection(q).area>.33*q.area:kill.append(b[4][0][:2]);continue
        h=b[0]/10;ty.append([round(c.x),round(c.y),5 if h<17 and q.area>300 else 6]);continue
    kill.append(b[4][0][:2])
def near(p):return any(Point(p).distance(PL['AREA'])<1 and 1 for _ in(0,))
dom=[i for i in range(0,len(LAY['domes'][0]),4) if near((LAY['domes'][0][i]/10,LAY['domes'][0][i+1]/10))];mn=[i for i in range(0,len(LAY['minarets'][0]),4) if near((LAY['minarets'][0][i]/10,LAY['minarets'][0][i+1]/10))]
print('domes',[LAY['domes'][0][i:i+4] for i in dom],'minarets',[LAY['minarets'][0][i:i+4] for i in mn])
G=[]
for k,var,q,o,u,L,B in PL['G']:G.append([k,var,round(o[0]*10),round(o[1]*10),round(float(u[0])*1e4),round(float(u[1])*1e4),round(L*10),round(B*10),ring(orient(q,1))])
_S=shapely.union_all([Polygon(np.array(r[0]).reshape(-1,2)/10).buffer(0) for h,r in sol]);_I=_S.buffer(.45);_R=PL['ROAD'];shapely.prepare(_I);shapely.prepare(_R);PL['ITEMS']=[t for t in PL['ITEMS'] if not _I.contains(Point(t[1],t[2])) and not _R.contains(Point(t[1],t[2]))];PL['TR']=[t for t in PL['TR'] if not _S.contains(Point(t[0],t[1]))];_T=shapely.STRtree(shapely.points([t[:2] for t in PL['ITEMS']]));PL['TR']=[t for t in PL['TR'] if not len(_T.query(Point(t[0],t[1]),'dwithin',distance=1.))]
IT=[v for t,x,y,a,s in PL['ITEMS'] for v in(t,round(x*10),round(y*10),round((a%6.28319)*100),round(s*100))]
F=[[s,round(h*10),[int(round(v*10)) for p in l.coords for v in p]] for s,h,l in PL['FENCE']]
nile=json.load(open(H+'site/nile.json'))['trees'];NT=shapely.STRtree(shapely.points(np.array(nile).reshape(-1,3)[:,:2]/10));TR=[]
def palm(x,y):return abs(np.sin(x*.37+y*.71))<.30
for x,y,h,k in PL['TR']:
    if len(NT.query(Point(x,y),'dwithin',distance=5.)):continue
    X,Y=round(x*10),round(y*10);want=k in(1,2)   # the old tree code picks palms from the position; nudge by a few centimetres to get the right sort
    for d in range(40):
        a,b=X+d%7-3,Y+d//7-3
        if palm(a,b)==want:X,Y=a,b;break
    TR+=[X,Y,round(h*10),k]
NP=shapely.union_all([PL['SP'],PL['TRACK'],PL['LAKE'].difference(PL['ISL']),_S.buffer(.6),*[q for k,var,q,o,u,L,B in PL['G'] if k in(5,7,8,9,10,13,15,16) and q.area<6000]]).buffer(.3).simplify(.4);NOP=[ring(orient(q,1)) for q in polys(NP) if q.area>3]
AR=[int(round(v*10)) for p in PL['AREA'].exterior.coords for v in p]
json.dump(dict(area=AR,kill=kill,solid=sol,ground=G,items=IT,fence=F,trees=TR,types=ty,noplant=NOP,paved=PL['PAVED'],mosque=[-13229,-509]),open(H+'site/gezira.json','w'),separators=(',',':'))
print('kill',len(kill),'kept',len(keep),'solids',len(sol),'patches',len(G),'items',len(IT)//5,'fences',len(F),'trees',len(TR)//4,{f:os.path.getsize(H+'site/'+f)//1000 for f in sorted(os.listdir(H+'site')) if f.startswith('g') and ('gz_' in f or 'gezira' in f)})
