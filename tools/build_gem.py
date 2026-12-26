# Site plan of the Grand Egyptian Museum -> site/gem.json
# Paths, lawns, beds, roofs and outlines are OpenStreetMap (raw/g/*.json); levels, planting distances, walls and lamps are set from photos (refs/gem.md).
# Map coordinates: metres, x east, y north (as everywhere in the city). Run again any time; it only writes site/gem.json.
import json,math,sys,numpy as np,shapely,shapely.plotting
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
from shapely.prepared import prep
rg=np.random.default_rng(7)
G=lambda f:json.loads(json.load(open('raw/g/'+f))['rawHtml'])['elements']
P=lambda g:((g['lon']-31.241)*96410,(g['lat']-30.049)*110850)
EL={}
for f in('osm_x.json','osm_rel.json','osm_b.json','osm_r.json'):
    for e in G(f):
        if e['type']!='relation' or 'members' in e:EL.setdefault((e['type'][0],e['id']),e)
W=lambda i:[P(q) for q in EL['w',i]['geometry'] if q]
polys=lambda g:[] if g.is_empty else [g] if g.geom_type=='Polygon' else [q for h in getattr(g,'geoms',[]) for q in polys(h)]
pg=lambda q:Polygon(q).buffer(0)
line=lambda i,w,cap='flat':LineString(W(i)).buffer(w/2,cap_style=cap,join_style='mitre')
ip=lambda t,T:float(np.interp(t,[a for a,_ in T],[b for _,b in T]))
# ==== the building's own lines, shared with gem.js
W0,W1=np.array([-11742.2,-5951.5]),np.array([-11516.8,-6247.4])     # long stone wall, north corner to south tip
F0,F1=np.array([-11944.,-5757.]),np.array([-11869.8,-5951.5])        # wall of the low north wing, facing the plaza
MUS=pg([P(q) for m in EL['r',16783121]['members'] if m['role']=='outer' for q in m['geometry']])
MAIN=pg([W0,W1,(-11564.,-6251.4),(-11569.2,-6241.3),(-11609.5,-6240.7),(-11595.9,-6264.5),(-11642.9,-6264.6),(-11636.5,-6276.1),(-11671.8,-6276.2),(-11667.6,-6286.8),(-11703.1,-6287.5),(-11694.,-6312.),(-11722.7,-6310.8),(-11747.2,-6248.7),(-11812.6,-6082.5),(-11844.8,-6001.1),(-11865.,-5951.5)])
WING=pg([F0,F1,(-11868.,-5953.),(-11875.1,-6007.3),(-11915.,-5898.2),(-11961.8,-5764.4)])
BLD=unary_union([MAIN,WING,MUS]).buffer(.01)
BOATS=pg(W(1229265954))
# ==== ground levels
TJ=json.load(open('site/giza_terrain.json'));(tx,ty,TR,TW,TH),HT=TJ[0],np.array(TJ[1],float)/10
xs,ys,HM=np.array(TJ[2]),np.array(TJ[3]),np.array(TJ[4]).reshape(len(TJ[3]),len(TJ[2]))
OUT=W(1228631397)
FRONT=pg([(-11949,-5727),(-11931,-5709),(-11867,-5708),(-11832,-5729),(-11753,-5780),(-11708,-5812),(-11610,-5897),(-11551,-5948),(-11508,-6002),(-11437,-6080),(-11400,-6092),(-11355,-6134),(-11330,-6165),(-11300,-6190),(-11330,-6222),(-11375,-6210),(-11410,-6192),(-11418,-6186),(-11491,-6249),(-11503,-6239),tuple(W1),tuple(W0),(-11865,-5951.5),tuple(F1),tuple(F0)])
BACK=pg([(-11955,-5752),(-11962,-5764),(-11875,-6007),(-11844,-6001),(-11722,-6311),(-11760,-6330),(-11905,-6245),(-12125,-6245),(-12190,-6190),(-12100,-5980),(-12030,-5760),(-11990,-5745)])
S0,SD=np.array([-11515.,-6258.]),np.array([-.722,-.692])
STRIP=pg([(-11517,-6248),(-11495,-6272),(-11600,-6412),(-11666,-6458),(-11694,-6396),(-11740,-6345),(-11722,-6311),(-11694,-6312),(-11703,-6287),(-11668,-6287),(-11672,-6276),(-11637,-6276),(-11643,-6264),(-11596,-6264),(-11609,-6241),(-11569,-6241),(-11564,-6251)])
ZB=[(-5700,3.),(-5760,3.6),(-5850,6.),(-5920,9.5),(-6000,14.5),(-6080,19.),(-6160,22.5),(-6240,25.),(-6320,26.5),(-6420,30)]
ZB=sorted(ZB)
ZS=[(-20,3.2),(0,6.),(40,11),(100,17),(160,21.5),(220,25.5),(280,31)]
zB=lambda x,y:ip(y,ZB)+max(0,min(1,(-11990-x)/190))*10*max(0,min(1,(-5780-y)/260))
keep=unary_union([MUS,MAIN,WING])
zF=lambda p:3.1-.0112*min(170,keep.distance(p))
zS=lambda x,y:ip(float((np.array([x,y])-S0)@SD),ZS)+.10*max(0.,min(90.,float((np.array([x,y])-S0)@np.array([.692,-.722]))-8))
FB=FRONT.buffer(34)
def zone(x,y):
    p=Point(x,y)
    if FB.contains(p) and not STRIP.buffer(-6).contains(p):return zF(p)
    if STRIP.contains(p):return zS(x,y)
    if BACK.contains(p):return zB(x,y)
    if MAIN.contains(p):return ip(y,ZB) if p.distance(BACK)<55 else (zS(x,y) if p.distance(STRIP)<30 else 3.)
    if WING.contains(p):return ip(y,ZB)
ZONES=[(FB,lambda x,y,q:zF(q)),(STRIP,lambda x,y,q:zS(q.x,q.y)),(BACK,lambda x,y,q:zB(q.x,q.y))]
from shapely.ops import nearest_points
roads=[]
for (t,i),e in EL.items():
    h=e.get('tags',{}).get('highway');T=e.get('tags',{})
    if t=='w' and h in('trunk','trunk_link','tertiary','motorway_link','motorway','residential','unclassified') and e.get('geometry'):
        q=W(i)
        if any(-12330<a<-11100 and -6750<b<-5550 for a,b in q) and T.get('bridge')!='yes':roads.append((i,h,LineString(q)))
RW=dict(trunk=6.6,trunk_link=4.4,tertiary=4.2,motorway_link=4,motorway=7,residential=3.4,unclassified=3.4)
ROAD=unary_union([l.buffer(RW[h]+.1) for _,h,l in roads])
FIX=prep(unary_union([l for i,h,l in roads if h!='tertiary']).buffer(3));FIXT=prep(unary_union([l for i,h,l in roads if h=='tertiary' and l.centroid.x>-11950]).buffer(3))
def height(x,y,d0):
    z=zone(x,y)
    if z is not None:return z
    p=Point(x,y);w=0;s=0;m=1e9
    for g,f in ZONES:
        d=g.distance(p)
        if d<80:
            q=nearest_points(g,p)[0];k=1/(d+1)**2;w+=k;s+=k*f(x,y,q);m=min(m,d)
    if m>=80:return None
    t=m/80;t=t*t*(3-2*t);return d0*t+s/w*(1-t)
H=HT.reshape(TH,TW).copy();NEW={}
for j in range(TH):
    y=ty+j*TR
    if not -6620<y<-5600:continue
    for i in range(TW):
        x=tx+i*TR
        if not -12320<x<-11180:continue
        # the main roads and what lies beyond them stay where they are
        if y>-5700-(x+11830)*.68+0 and x>-11990:continue
        cb=box(x-TR,y-TR,x+TR,y+TR)
        if FIX.intersects(cb) or FIXT.intersects(cb) and H[j,i]<2.5:continue   # the main roads are painted at the height they had
        z=height(x,y,H[j,i])
        if z is not None and abs(z-H[j,i])>.04:NEW[j,i]=round(z,1)
for k,z in NEW.items():H[k]=z
def gy(x,y):
    a=(x-tx)/TR;b=(y-ty)/TR;i,j=int(a),int(b);u,v=a-i,b-j;A,D=H[j,i],H[j+1,i+1]
    return A+(H[j,i+1]-A)*u+(D-H[j,i+1])*v if u>v else A+(H[j+1,i]-A)*v+(D-H[j+1,i])*u
# ==== what the ground is made of. Later entries lie on top of earlier ones.
K=dict(pave=0,dark=1,gravel=2,lawn=3,bed=4,apron=5,asph=6,line=7,water=8,brown=9,conc=10,court=11)
LAY=[]
add=lambda k,g:LAY.append((k,g if g.geom_type!='list' else unary_union(g)))
trunk=[l for i,h,l in roads if i==305793258][0]
site=pg(OUT+[(-11640.5,-6039.7)]) # inside of the outer path is used only through its line
NGARD=pg([(-11947,-5729),(-11930,-5712),(-11868,-5711),(-11834,-5732)]+[p for p in OUT if p[0]>-11835 and p[1]>-5953 and p[0]>-11835 and p[1]<-5730 and p[0]<-11552]+[(-11553,-5950.7),(-11556,-5952.2),(-11683,-6016),(-11690,-6012),(-11694,-6000),W0,F1,F0])
PLAZN=pg([F0+[-1,1],(-11945.5,-5734),(-11889,-5733.5),(-11824,-5737),(-11838.4,-5770.6),(-11855.1,-5807.2),(-11820.3,-5852.4),(-11771.1,-5916.2),(-11748,-5932.2),(-11738,-5944),W0,(-11865,-5951.5),F1])
EPLAZ=pg(W(1228631404)).union(pg([(-11657,-6019.5),(-11690,-6012),(-11694,-6000),(-11713,-5988),W0+[2,-2],(-11610,-6124),(-11588,-6131),(-11602,-6114),(-11620,-6092.6)]))
SGARD=pg(W(1228631339)).union(pg([(-11619.7,-6092.6),(-11437.1,-6082.8),(-11474.9,-6095.2),(-11449,-6138),(-11433.5,-6136),(-11450,-6153),(-11418,-6185),(-11491,-6249),(-11512,-6253),W1,(-11564,-6180),(-11570,-6140),(-11592,-6144)]))
SGARD=SGARD.difference(box(-11720,-6091.5,-11560,-5990))
COURT=pg([(-11437.1,-6082.8),(-11402.5,-6093),(-11382.7,-6112.7),(-11370.6,-6124.9),(-11433.5,-6137),(-11449,-6138.1),(-11487.7,-6100.4),(-11489,-6085)]).union(pg([(-11380.5,-6134.8),(-11433.5,-6136),(-11406.6,-6161)]))
add('gravel',FRONT);add('pave',pg([(-11694,-6000),(-11690,-6012),(-11553,-5951),(-11549,-5949),(-11506,-6003),(-11437,-6081),(-11400,-6092.5),(-11356,-6134),(-11368,-6148),(-11393,-6174),(-11411,-6193),(-11450,-6153),(-11434,-6137),(-11449,-6137),(-11489,-6099),(-11612,-6095),(-11640,-6062)]));add('gravel',NGARD);add('pave',pg([(-11694,-6000),(-11690,-6012),(-11657,-6019.5),(-11630,-6015),(-11585,-6089),(-11604,-6119),(-11680,-6032),(-11700,-6005)]));add('gravel',SGARD);add('court',COURT);add('pave',EPLAZ);add('pave',PLAZN)
# brown stone chippings in the lee of the long wall, a paved strip along its foot
L=W1-W0;L=L/np.hypot(*L);N=np.array([-L[1],L[0]]);N=N if N@np.array([1,1])>0 else -N
wl=lambda u,o:tuple(W0+L*u+N*o)
add('brown',pg([wl(0,4),wl(52,4),wl(52,22),wl(18,34)]).intersection(NGARD))
add('pave',pg([wl(-6,0),wl(372,0),wl(372,4.5),wl(-6,4.5)]))
# walks: the outer path, the spine of the garden, the south garden's edge, the plaza's ways to the doors
for i,w in((1228631397,3.2),(1228631398,2.6),(1228631339,2.6),(1228631402,2.4),(1228646540,2.4),(1228646533,2.),(1228646503,.8),(1228646502,.8),(1228646504,.8),(1228646505,.8),(1228646506,.8)):add('pave',line(i,w,'round').difference(PLAZN.buffer(-.5) if i in(1228646502,1228646503,1228646504,1228646505,1228646506) else Polygon()))
for i in(1228646502,1228646503,1228646504,1228646505,1228646506):add('dark',LineString(W(i)).buffer(.35,cap_style='flat').intersection(PLAZN))   # joint bands that run through the north plaza
for i in(1228631376,1228631377,1228631378,1228631379,1228631380,1228631381,1228631382,1228631383,1228631384,1228631385,1228631386,1228631387,1228631388,1228631389,1228631390,1228631391,1228631392,1228631393,1228631394,1228631395,1228631396,1228631399,1228631400,1228631401,1228813873,1228813874,1228813875,1228813876,1228813880,1228813881,1228813882,1228813883,1228813884,1228813885,1228813886,1228813887,1228646531,1228646532,1228646534,1228646535,1228646536,1228646537,1228646538,1228646539):add('pave',line(i,.45))
dk=[(1228813961,3.4),(1228813962,3.4),(1228813960,3.4),(1228813963,3.4),(1228813957,2.4)]
LAWN=[];BED=[]
bedid=set(range(1228646483,1228646502))
for (t,i),e in EL.items():
    if t=='w' and e.get('tags',{}).get('landuse')=='grass' and e.get('geometry'):
        q=pg(W(i));c=q.centroid
        if -12200<c.x<-11380 and -6480<c.y<-5700:(BED if i in bedid else LAWN).append((i,q))
WL=[(i,q) for i,q in LAWN if q.centroid.x<-11905 and q.centroid.y>-6250];SL=[(i,q) for i,q in LAWN if q.centroid.y<-6255]
# service yard behind the wing, terraces and small car parks towards the west road
YARD=pg([(-11962,-5764),(-11955,-5752),(-11990,-5748),(-12014,-5760),(-12027,-5806),(-12100,-6064),(-12128,-6130),(-12160,-6190),(-12126,-6233),(-11905,-6237),(-11905,-6130),(-11858,-6110),(-11822,-6092),(-11844.8,-6001),(-11875,-6007),(-11915,-5898)])
add('apron',YARD)
UP=pg([(-12039.4,-5994.4),(-12028.1,-5950.4),(-12016,-5911.5),(-12010,-5891),(-11988,-5903),(-11959.7,-5992.8),(-11992,-6013)]);add('conc',UP)
for q in(pg([(-12051.4,-6110.9),(-12029.2,-6169.6),(-12005,-6169),(-12018.4,-6159),(-12050,-6076.5),(-12064,-6067),(-12078,-6103),(-12062,-6114)]),pg([(-12081,-6122),(-12060.9,-6181.6),(-12047,-6190),(-12034,-6183),(-12051,-6111)]),pg([(-12018,-6068),(-11987,-6147),(-11995,-6153),(-11991,-6162),(-12013,-6158),(-12049,-6076)])):add('asph',q)
add('gravel',unary_union([STRIP.difference(pg([(-11740,-6345),(-11722,-6311),(-11694,-6312),(-11690,-6340)])).buffer(-.5)]))
for i in list(range(1228813904,1228813911))+list(range(1228813917,1228813930))+[1228813900,1228813901,1228813916,1228813931,1228813932,1228813889,1228813888]:add('pave',line(i,2.2))
for i,w in dk:add('dark',line(i,w))
for i,q in LAWN:add('lawn',q)
for i,q in BED:add('bed',q)
# still water: narrow basins across the north plaza, one long one beside the shade roofs
POOL=[box(x,-5813.6,x+8.4,-5810.9) for x in(-11902,-11889.5,-11877,-11864.5)]
POOL+=[pg([(-11583.5,-6012.2),(-11531.5,-6009.6),(-11531.5,-6011.4),(-11583.5,-6019.5)])]
for q in POOL:add('conc',q.buffer(.45,join_style='mitre'));add('water',q)
# ground outside the fence: the frontage road, visitors' car park, coach park
FRONTAGE=pg([(-11949,-5727),(-11931,-5709),(-11868,-5708),(-11832,-5729),(-11753,-5780),(-11708,-5812),(-11610,-5897),(-11551,-5948),(-11508,-6002),(-11437,-6080),(-11400,-6093),(-11369,-6122),(-11310,-6160),(-11235,-6176),(-11299,-6113),(-11352,-6059),(-11416,-5998),(-11482,-5935),(-11522,-5898),(-11564,-5863),(-11608,-5831),(-11665,-5791),(-11716,-5756),(-11750,-5752),(-11865,-5682),(-11905,-5673),(-11952,-5688),(-11987,-5726),(-11990,-5748)])
P1=pg([(-11368,-6148),(-11310,-6160),(-11235,-6176),(-11215,-6196),(-11160,-6253),(-11140,-6278),(-11151,-6321),(-11195,-6360),(-11226,-6349),(-11345,-6229),(-11368,-6222),(-11392,-6232),(-11403,-6197),(-11393,-6174)])
P2=pg([(-11182,-6395),(-11196,-6414),(-11230,-6412),(-11300,-6345),(-11330,-6375),(-11290,-6470),(-11180,-6540),(-11100,-6480),(-11140,-6362)])
PL0=LineString([(-11145.6,-6346.4),(-11141,-6345),(-11135.4,-6354.9),(-11128,-6369),(-11113,-6401)]);add('pave',PL0.buffer(13,cap_style='flat').union(Point(-11150,-6338).buffer(14)).difference(ROAD.buffer(.8)));P1=P1.difference(ROAD.buffer(1.));P2=P2.difference(ROAD.buffer(1.));add('apron',FRONTAGE);add('asph',P1);add('asph',P2);0
# marked bays: rows across the car parks
BAY=[];SPOT=[]
def rows(poly,o,ang,nrow,ln,gap,bw,bl,coach=0,fill=.5,skip=()):
    c,s=math.cos(ang),math.sin(ang);ins=prep(poly.buffer(-1.2))
    for r in range(nrow):
        v=r*gap
        n=int(ln/bw)
        for k in range(n+1):
            u=k*bw;a=(o[0]+c*u-s*v,o[1]+s*u+c*v);b=(a[0]-s*bl,a[1]+c*bl);l=LineString([a,b])
            if ins.contains(l) and not any(l.distance(x)<1. for x in BIG):
                BAY.append(l.buffer(.065,cap_style='flat'))
                m=(a[0]+c*bw/2-s*bl/2,a[1]+s*bw/2+c*bl/2)
                if ins.contains(Point(m).buffer(2.5)) and rg.random()<fill and k<n:SPOT.append((m[0],m[1],math.atan2(-s,c)*0+math.atan2(-s,-c)+(math.pi if rg.random()<.4 else 0),coach))
BIG=[pg(W(i)) for i in(1229461675,1229461676,1229461678,1229461679,1329486637,1230333880)]
rows(P1,(-11362,-6206),math.radians(-45),7,250,17.4,2.55,5.1,0,.46)
rows(P1,(-11362+5.1*math.sin(math.radians(45)),-6206+5.1*math.cos(math.radians(45))),math.radians(-45),7,250,17.4,2.55,5.1,0,.40)
rows(P2,(-11312,-6362),math.radians(-45),4,215,24,4.1,13.2,1,.36)
rows(P2,(-11312-96*.707,-6362-96*.707+6),math.radians(-45),4,240,17.4,2.55,5.1,0,.3)
for a,b,n in(((-12002,-5896),(-12027,-5985),1),((-11985,-5908),(-11966,-5972),1),((-12023,-6072),(-11992,-6146),0),((-12044,-6078),(-12014,-6156),0)):
    d=np.array(b,float)-a;l=np.hypot(*d);d/=l;q=(-d[1],d[0]) if not n else (d[1],-d[0])
    q=np.array(q)
    for k in range(int(l/2.6)):
        p=np.array(a)+d*k*2.6;e=p+q*4.9;s=LineString([p,e]);BAY.append(s.buffer(.065,cap_style='flat'));m=p+d*1.3+q*2.45
        if rg.random()<.5:SPOT.append((m[0],m[1],math.atan2(q[0],-q[1]),0))
add('line',unary_union(BAY))
# ---- flatten to one layer without overlaps
BB=[pg(W(i)) for i in(1230333880,1230333881,1329486637)]
SM=[]
for (t,i),e in EL.items():
    T=e.get('tags',{})
    if t=='w' and T.get('building')=='yes' and e.get('geometry'):
        q=pg(W(i));c=q.centroid
        if q.area<75 and (FRONT.union(YARD).union(P1).union(P2).union(FRONTAGE).buffer(8)).contains(c):SM.append((i,q))
NOG=unary_union([MAIN.buffer(-.3),WING.buffer(-.3),MUS.buffer(-.6),BOATS.buffer(-.3)]+[b.buffer(-.3) for b in BB])
done=NOG.union(ROAD);OUTL=[]
for k,g in reversed(LAY):
    g=g.buffer(0).difference(done)
    if g.is_empty:continue
    OUTL.append((k,g));done=done.union(g.buffer(.004))
COVER=unary_union([g for k,g in OUTL]+[NOG]).buffer(.05).buffer(-.05)
# ---- lay it on the ground's own triangles
V=[];I=[];KD=[];vid={}
def vert(x,y,k):
    q=(round(x*100),round(y*100),k)
    if q not in vid:vid[q]=len(V);V.append((q[0]-OX,q[1]-OY,round(gy(q[0]/100,q[1]/100)*100)));KD.append(k)
    return vid[q]
OX,OY=-1170000,-600000
def cells(g):
    a,b,c,d=g.bounds
    for i in range(int((a-tx)/TR),int((c-tx)/TR)+1):
        for j in range(int((b-ty)/TR),int((d-ty)/TR)+1):
            x,y=tx+i*TR,ty+j*TR;yield i,j,x,y
nt=0
for k,g in OUTL:
    g=g.simplify(.02)
    for q in polys(g):
        if q.area<.02:continue
        pq=prep(q)
        for i,j,x,y in cells(q):
            c=box(x,y,x+TR,y+TR)
            if not pq.intersects(c):continue
            Z=[H[j,i],H[j,i+1],H[j+1,i],H[j+1,i+1]]
            T=[c] if abs(Z[0]+Z[3]-Z[1]-Z[2])<.05 else [Polygon([(x,y),(x+TR,y),(x+TR,y+TR)]),Polygon([(x,y),(x+TR,y+TR),(x,y+TR)])]
            for t in T:
                for r in polys(q if pq.contains(t) and False else q.intersection(t)):
                    if r.area<.01:continue
                    for f in shapely.constrained_delaunay_triangles(r).geoms:
                        co=list(f.exterior.coords)[:3]
                        if (co[1][0]-co[0][0])*(co[2][1]-co[0][1])-(co[1][1]-co[0][1])*(co[2][0]-co[0][0])<0:co=co[::-1]
                        a=[vert(*p,K[k]) for p in co]
                        if len(set(a))==3:I+=a;nt+=1
# ---- nodes of the drawn desert that lie under it all go down, so nothing shines through
CP=prep(COVER.buffer(.3));DROP=[];GRID=[]
for (j,i),z in sorted(NEW.items()):GRID.append((int(j*TW+i),int(round(z*10))))
MESH=[]
for jj,y in enumerate(ys):
    if not -6640<y<-5580:continue
    for ii,x in enumerate(xs):
        if not -12330<x<-11080:continue
        a,b=round((x-tx)/TR),round((y-ty)/TR);z=round(float(H[b,a])*10)
        if CP.contains(box(x-TR,y-TR,x+TR,y+TR)):z=-9999 if MAIN.buffer(-30).contains(Point(x,y)) else z-14
        if z!=HM[jj,ii]:MESH.append((int(jj*len(xs)+ii),int(z)))
# ==== planting
PALM=[];TREE=[];HEDGE=[]
no=unary_union([BLD.buffer(2.5),BOATS.buffer(3),ROAD.buffer(1)]+[b.buffer(2) for b in BB]+[q.buffer(1) for q in POOL]+[g for k,g in OUTL if k=='dark']+[line(1228631397,3.4),line(1228631398,2.8),line(1228631339,2.8)]);PN=prep(no)
def palm(x,y,h=None,d=5.2):
    if PN.contains(Point(x,y)) or any((x-a)**2+(y-b)**2<d*d for a,b,*_ in PALM[-260:]):return False
    PALM.append((x,y,h or float(rg.uniform(6.2,8.6))));return True
def along(l,step,off=0,t0=3.,jit=.35,h=None):
    n=int((l.length-t0)/step)
    for k in range(n+1):
        t=t0+k*step
        if t>l.length-1.5:break
        p=l.interpolate(t);q=l.interpolate(min(l.length,t+.5));d=np.array([q.x-p.x,q.y-p.y]);d/=np.hypot(*d) or 1
        palm(p.x-d[1]*off+rg.uniform(-jit,jit),p.y+d[0]*off+rg.uniform(-jit,jit),h)
for n,i in enumerate((1228631376,1228631377,1228631379,1228631380,1228631381,1228631382,1228631384,1228631385,1228631386,1228631387,1228631388,1228631389,1228631390,1228631391,1228631392,1228631393,1228631394,1228631395,1228631401,1228813873,1228813874,1228813875,1228813876,1228813880,1228813882,1228813884,1228813885,1228813886,1228813887)):along(LineString(W(i)),9.6,1.1,4+(n%2)*4.6)
for n,i in enumerate((1228646531,1228646532,1228646533,1228646534,1228646535,1228646536,1228646537,1228646538,1228646539)):along(LineString(W(i)),8.4,1.,3+(n%2)*4)
for k in range(4):along(LineString([(-11934+k*7,-5716-k*4),(-11846+k*1,-5715.5-k*4)]),8.2,0,2+(k%2)*4)
out=LineString([(-11860,-5700),(-11826,-5722),(-11748,-5773),(-11702,-5806),(-11604,-5891),(-11545,-5943),(-11502,-5997),(-11432,-6074)]);along(out,11.5,2.2,2);along(out,11.5,8.6,7.5)
for x in range(6):
    for y in range(5):
        p=Point(-11478+x*8.2+y*3.6,-6090-y*8.6)
        if COURT.buffer(-2.5).contains(p):palm(p.x,p.y,6.4,4.6)
def tree(x,y,h,d=4.5):
    if PN.contains(Point(x,y)) or any((x-a)**2+(y-b)**2<d*d for a,b,*_ in TREE):return
    if any(q.buffer(.6).contains(Point(x,y)) for q in POOL):return
    TREE.append((x,y,h))
PB=PLAZN.buffer(-5);nbed=unary_union([q for _,q in BED])
for i in range(8):
    for j in range(17):
        x,y=-11912+i*13.5+(j%2)*4+j*3.4,-5822-j*7.4
        p=Point(x,y)
        if PB.contains(p) and nbed.distance(p)>1.2 and rg.random()<.62:tree(x+rg.uniform(-.6,.6),y+rg.uniform(-.6,.6),float(rg.uniform(3.4,4.8)))
for i in range(5):
    for j in range(7):
        x,y=-11900+i*12+j*3,-5762-j*6.2;p=Point(x,y)
        if PB.contains(p) and nbed.distance(p)>1.2 and rg.random()<.3:tree(x,y,float(rg.uniform(3.2,4.4)))
for i,q in WL:
    e=list(q.exterior.coords)
    for a,b in zip(e,e[1:]):
        l=math.hypot(b[0]-a[0],b[1]-a[1])
        if l>11:HEDGE.append((*a,*b))
    for _ in range(int(q.area/150)):
        a,b,c,d=q.bounds;p=Point(rg.uniform(a,c),rg.uniform(b,d))
        if q.buffer(-2).contains(p):
            (tree(p.x,p.y,float(rg.uniform(4,6))) if rg.random()<.5 else palm(p.x,p.y,float(rg.uniform(5,8))))
for i,q in SL:
    if q.area<150 or q.centroid.x>-11500 and i!=1228813941:continue
    a,b,c,d=q.bounds
    for _ in range(int(q.area/70)):
        p=Point(rg.uniform(a,c),rg.uniform(b,d))
        if q.buffer(-1.5).contains(p):palm(p.x,p.y,float(rg.uniform(4.5,7)))
for a,b in(((-12035,-5785),(-12105,-6035)),((-12117,-6072),(-12152,-6150))):along(LineString([a,b]),13,-11.,3)                      # clear of the service road: at -8.5 the row stood in it
# lawns too thin to matter are left out of the hedge list; low planting is drawn from the beds in gem.js
# ==== things that stand about
LAMP=[]
def lamp(x,y,k=0):
    p=Point(x,y)
    if BLD.buffer(1.5).contains(p) or ROAD.contains(p) or any(math.hypot(x-a,y-b)<9 for a,b,_ in LAMP) or any(q.buffer(.8).contains(p) for q in POOL):return
    LAMP.append((x,y,k))
def lamps(l,step,off,k=0,t0=6):
    for n in range(int((l.length-t0)/step)+1):
        t=t0+n*step;p=l.interpolate(t);q=l.interpolate(min(l.length,t+.4));d=np.array([q.x-p.x,q.y-p.y]);s=np.hypot(*d)
        if s<1e-3:continue
        d/=s;lamp(p.x-d[1]*off,p.y+d[0]*off,k)
outer=LineString([p for p in OUT if p[0]<=-11553 and p[1]>-5953 and p[1]<-5710 and not p[0]<-11912 or p==OUT[1]][1:])
lamps(LineString([(-11930,-5712),(-11868,-5711),(-11753,-5783),(-11708,-5815),(-11610,-5900),(-11553,-5950)]),24,-2.6)
for i in(1228813961,1228813962,1228813960,1228631398):lamps(LineString(W(i)),26,2.4)
for q in((-11625,-6008),(-11590,-5992),(-11565,-5978),(-11505,-6012),(-11480,-6042),(-11560,-6058),(-11600,-6060),(-11636,-6030),(-11500,-6078),(-11540,-6080),(-11580,-6082),(-11560,-6025),(-11515,-6048)):lamp(*q)
for q in((-11905,-5842),(-11890,-5870),(-11870,-5900),(-11850,-5925),(-11845,-5870),(-11815,-5905),(-11780,-5932),(-11925,-5790),(-11885,-5790)):lamp(*q)
lamps(LineString(W(1228646540)),24,2.2);lamps(LineString([(-11449,-6138),(-11487,-6101)]),20,1.8)
lamps(LineString([(-11970,-5768),(-11925,-5897),(-11884,-6008)]),26,-4,1);lamps(LineString([(-12008,-5889),(-12045,-6013),(-12100,-6148)]),28,3,1)
fr=LineString([(-11905,-5690),(-11862,-5696),(-11750,-5766),(-11610,-5876),(-11500,-5975),(-11420,-6058),(-11330,-6140)]);lamps(fr,30,0,1)
for r in range(4):
    a=math.radians(-45);o=(-11352+r*34*math.sin(-a),-6196+r*34*math.cos(a));l=LineString([o,(o[0]+math.cos(a)*230,o[1]+math.sin(a)*230)]).intersection(P1.buffer(-3))
    for g in([l] if l.geom_type=='LineString' else l.geoms):lamps(g,36,0,1,8) if g.length>10 else 0
for r in range(3):
    a=math.radians(-45);o=(-11285+r*48*.707,-6355+r*48*.707);l=LineString([o,(o[0]+.707*210,o[1]-.707*210)]).intersection(P2.buffer(-3))
    for g in([l] if l.geom_type=='LineString' else l.geoms):lamps(g,42,0,1,8) if g.length>10 else 0
lamps(LineString(W(1228813900)[1:]),24,-1.6);lamps(LineString(W(1228813929)[1:]),24,2.2)
WALL=[] # [height, thickness, kind, points]
WALL.append((1.15,.5,0,[(-11657.1,-6019.5),(-11602.8,-5992.8),(-11544.8,-5963.)]))
WALL.append((1.05,.5,0,[(-11600,-6090.6),(-11503,-6086)]));WALL.append((1.05,.5,0,[(-11470,-6084.4),(-11440,-6083)]))
WALL.append((1.4,.6,0,[(-11493,-6251),(-11440,-6205.),(-11420,-6189)]))
WALL.append((1.2,.5,0,[(-11514.,-6260),(-11531.4,-6283),(-11570.6,-6336),(-11607.3,-6385)]))
WALL.append((3.2,.4,1,[(-12126,-6240),(-12114,-6238.5),(-11905.2,-6239),(-11904.8,-6246)]))
FENCE=[[(-11941,-5718.5),(-11931,-5708.6),(-11867.2,-5707.8),(-11832,-5729.4),(-11751.6,-5780.4),(-11706.5,-5812.4),(-11605,-5900.5),(-11549.8,-5949.7),(-11541.8,-5960.7),(-11491,-6020)],[(-11481,-6031.6),(-11434.6,-6081.3),(-11401.4,-6092.2),(-11383,-6108.5)],[(-11357,-6138.5),(-11366,-6148.5),(-11392,-6175),(-11410,-6193.5)]]
bench=[]
for i,off in((1228631398,2.),(1228631402,1.9)):
    l=LineString(W(i))
    for t in np.arange(12,l.length-6,17):
        p=l.interpolate(t);q=l.interpolate(t+.5);a=math.atan2(q.y-p.y,q.x-p.x);x,y=p.x-math.sin(a)*off,p.y+math.cos(a)*off
        if not BLD.buffer(3).contains(Point(x,y)) and not PLAZN.buffer(1).contains(Point(x,y)):bench.append((x,y,a))
for x,y in((-11915,-5850),(-11895,-5880),(-11868,-5878),(-11845,-5905),(-11830,-5880),(-11800,-5912),(-11930,-5800),(-11905,-5800),(-11876,-5795)):bench.append((x,y,-1.2))
PERG=[]
for i in(1229450627,1229450628,1229450629,1229450630,1229450631,1229450632,1229450633):
    r=pg(W(i)).minimum_rotated_rectangle;c=list(r.exterior.coords);a,b=(c[0],c[1]) if math.dist(c[0],c[1])>math.dist(c[1],c[2]) else (c[1],c[2]);w=min(math.dist(c[0],c[1]),math.dist(c[1],c[2]))
    PERG.append((r.centroid.x,r.centroid.y,math.atan2(b[1]-a[1],b[0]-a[0]),math.dist(a,b),max(2.8,w)))
rnd=lambda l,n=2:[round(float(v),n) for v in l]
ring=lambda q:[round(v*100)/100 for p in list(q.exterior.coords)[:-1] for v in p]
ccw=lambda q:shapely.geometry.polygon.orient(q,1.)
# the footbridge to the pyramids: mapped line; heights as already used by the city
PR=None
for r in json.load(open('site/giza_streets.json')):
    if r[3] and r[0]==0 and r[4][0]==-105304 and r[4][1]==-72359:PR=[v/10 for v in r[4]]
ALLR=unary_union([LineString(W(i)).buffer(RW.get(e['tags']['highway'],3)+1.6) for (t,i),e in EL.items() if t=='w' and e.get('geometry') and e.get('tags',{}).get('highway') in RW and any(-11400<a<-10400 and -7400<b<-6200 for a,b in W(i))])
DECK=[] # the two short bridges of the access road follow the new ground: first point, then a height for each point
for r in json.load(open('site/giza_streets.json')):
    if r[3] and r[0]==1 and any(-11600<r[4][i]/10<-11380 and -6450<r[4][i+1]/10<-6230 for i in range(0,len(r[4]),3)):
        q=[(r[4][i]/10,r[4][i+1]/10) for i in range(0,len(r[4]),3)];a,b=gy(*q[0]),gy(*q[-1]);n=len(q)-1
        DECK.append([r[4][0],r[4][1]]+[int(round(10*max(a+(b-a)*k/n+(1.2 if 0<k<n else .1),gy(*p)+.1))) for k,p in enumerate(q)])
PIER=[];pl=LineString([(PR[i],PR[i+1]) for i in range(0,len(PR),3)]);cum=[pl.project(Point(PR[i],PR[i+1])) for i in range(0,len(PR),3)]
for t in np.arange(12,pl.length-10,24):
    for dt in(0,5,-5,9,-9):
        p=pl.interpolate(t+dt);q=pl.interpolate(t+dt+.5);z=float(np.interp(t+dt,cum,PR[2::3]))
        if ALLR.contains(p) or z-gy(p.x,p.y)<2.4:continue
        PIER.append((p.x,p.y,z,math.atan2(q.y-p.y,q.x-p.x)));break
bl=[]
bl.append(dict(k='ticket',h=4.6,r=ring(ccw(BB[0]))));bl.append(dict(k='ticket',h=4.6,r=ring(ccw(BB[1]))));bl.append(dict(k='gate',h=5.2,r=ring(ccw(BB[2]))));bl.append(dict(k='boats',h=13.,r=ring(ccw(BOATS))))
for i in(1230333861,1230333862,1230333863,1230333864):bl.append(dict(k='annex',h=8.,r=ring(ccw(pg(W(i))))))
for i,q in SM:
    if not any(q.intersects(b) for b in BB+[MUS,BOATS]) and i not in range(1229450627,1229450634):bl.append(dict(k='booth',h=3.1,r=ring(ccw(q))))
spots=dict(plaza=[rnd(p) for p in[(-11620,-6040),(-11605,-6015),(-11590,-6035),(-11562,-6023),(-11520,-6052),(-11500,-6030),(-11575,-6070),(-11545,-6075),(-11515,-6015),(-11600,-6075)]],
 entrance=[rnd(wl(u,o)) for u,o in((118,16),(126,28),(134,32),(142,26),(150,18),(134,46),(120,40),(148,40))],obelisk=[rnd(p) for p in[(-11556,-6034),(-11538,-6014),(-11519,-6032),(-11538,-6052),(-11550,-6020),(-11526,-6046)]],
 north=[rnd(p) for p in[(-11860,-5930),(-11830,-5920),(-11800,-5925),(-11780,-5940),(-11880,-5880),(-11850,-5895),(-11900,-5825),(-11870,-5820),(-11930,-5775),(-11890,-5745)]],
 garden=[rnd(p) for p in[(-11731,-5850),(-11734,-5890),(-11738,-5925),(-11690,-5845),(-11650,-5872),(-11600,-5915),(-11570,-5945),(-11700,-5985),(-11780,-5806),(-11820,-5806)]],
 south=[rnd(p) for p in[(-11466,-6128),(-11474,-6150),(-11482,-6176),(-11490,-6200),(-11556,-6160),(-11600,-6112),(-11520,-6095)]],
 tickets=[rnd(p) for p in[(-11425,-6125),(-11410,-6130),(-11440,-6120),(-11482,-6107),(-11420,-6118),(-11398,-6122),(-11375,-6118),(-11350,-6150)]],
 shuttle=[rnd(p) for p in[(-11164,-6336),(-11158,-6330),(-11152,-6340),(-11171,-6326)]],
 terrace=[rnd(p) for p in[(-11530,-6276),(-11556,-6300),(-11590,-6332),(-11625,-6366),(-11600,-6350)]])
out=dict(o=[OX/100,OY/100],v=[c for p in V for c in p],k=KD,i=I,grid=[a for g in GRID for a in g],mesh=[a for g in MESH for a in g],size=[int(TW),int(TH),len(xs),len(ys)],
 palm=[c for p in PALM for c in rnd(p,1)],tree=[c for p in TREE for c in rnd(p,1)],hedge=[rnd(h) for h in HEDGE],lamp=[c for p in LAMP for c in rnd(p)],wall=[(h,w,k,[c for p in q for c in rnd(p)]) for h,w,k,q in WALL],fence=[[c for p in q for c in rnd(p)] for q in FENCE],
 bench=[c for p in bench for c in rnd(p)],perg=[rnd(p,3) for p in PERG],car=[c for p in SPOT if not p[3] for c in rnd(p[:3])],coach=[c for p in SPOT if p[3] for c in rnd(p[:3])],pool=[ring(ccw(q)) for q in POOL],bed=[ring(ccw(q)) for _,q in BED],
 block=bl,main=ring(ccw(MAIN)),wing=ring(ccw(WING)),W=[*map(float,W0),*map(float,W1)],F=[*map(float,F0),*map(float,F1)],prom=PR,deck=DECK,pier=[c for p in PIER for c in rnd(p)],spots=spots,
 site=[ring(ccw(q.simplify(1))) for q in polys(unary_union([FRONT,YARD,STRIP,FRONTAGE,P1,P2,MAIN]).buffer(1))])
json.dump(out,open('site/gem.json','w'),separators=(',',':'))
import os,collections
print('tris',nt,'verts',len(V),'nodes',len(GRID),len(MESH),'palms',len(PALM),'trees',len(TREE),'hedges',len(HEDGE),'lamps',len(LAMP),'cars',len(out['car'])//3,'coaches',len(out['coach'])//3,'benches',len(bench),'blocks',len(bl),'bytes',os.path.getsize('site/gem.json'))
if len(sys.argv)>1:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    col=dict(pave='#d9ccb4',dark='#6f7780',gravel='#cbb892',lawn='#6f9a3c',bed='#5b4a34',apron='#a8a6a0',asph='#6a6a6a',line='w',water='#4a90b0',brown='#96764f',conc='#bbb',court='#cfc0a4')
    fig=plt.figure(figsize=(20,20),dpi=95);ax=fig.add_axes([.03,.03,.96,.96]);ax.set_facecolor('#e6cf9d')
    for k,g in OUTL:
        for q in polys(g):ax.fill(*zip(*q.exterior.coords),color=col[k],lw=0)if not q.interiors else shapely.plotting.plot_polygon(q,ax=ax,add_points=False,facecolor=col[k],edgecolor='none')
    X=tx+np.arange(TW)*TR;Y=ty+np.arange(TH)*TR;cs=ax.contour(X,Y,H,levels=range(0,60,2),colors='k',linewidths=.4,alpha=.6);ax.clabel(cs,fontsize=7)
    for q in[MAIN,WING,BOATS]:ax.plot(*zip(*q.exterior.coords),'k-',lw=2)
    ax.scatter(*zip(*[(a,b) for a,b,_ in PALM]),s=14,c='#1f5a1f',zorder=5);ax.scatter(*zip(*[(a,b) for a,b,_ in TREE]),s=14,c='#7ab33a',zorder=5);ax.scatter(*zip(*[(a,b) for a,b,_ in LAMP]),s=8,c='yellow',edgecolors='k',lw=.4,zorder=6)
    ax.scatter(*zip(*[(a,b) for a,b,_,_ in SPOT]),s=5,c='b',zorder=6)
    for h,w,k,q in WALL:ax.plot(*zip(*q),'r-',lw=2)
    for q in FENCE:ax.plot(*zip(*q),'m--',lw=1.5)
    ax.set_xlim(-12240,-11080);ax.set_ylim(-6640,-5600);ax.set_aspect('equal');fig.savefig('/tmp/gem/plan.png')
