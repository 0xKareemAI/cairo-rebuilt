# Plan of southern Gezira: lawns, paths, pitches, courts, pools, fences, furniture and trees.
# Outlines: OpenStreetMap contributors, ODbL (gz_osm.json.gz, Overpass, 23 Dec 2026). What fills them was read off photos and satellite views by eye.
import json,math,random,os,gzip
os.makedirs(os.path.dirname(os.path.abspath(__file__))+'/work/gz',exist_ok=True)
import numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely import affinity as af
from shapely.ops import unary_union,linemerge
HERE=os.path.dirname(os.path.abspath(__file__))+'/';E=json.load(gzip.open(HERE+'gz_osm.json.gz','rt'));LAY={r[0]:r[1:] for r in json.load(open(HERE+'site/layers.json'))};BLR=json.load(open(HERE+'site/buildings.json'))
xy=lambda p:((p['lon']-31.241)*96410,(p['lat']-30.049)*110850);T=lambda e:e.get('tags',{});rnd=random.Random(7)
W={}
for e in E:
    if e['type']=='way' and e.get('geometry'):W[e['id']]=(np.array([xy(p) for p in e['geometry'] if p]),T(e))
polys=lambda g:[] if g.is_empty else [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>.4]
P=lambda i:Polygon(W[i][0]).buffer(0)
AREA=Polygon([(-2045,-1010),(-1960,-1060),(-1780,-1175),(-1560,-1190),(-1440,-1000),(-1330,-800),(-1262,-640),(-1240,-560),(-1238,-300),(-1262,-60),(-1290,140),(-1330,420),(-1380,560),(-1470,700),(-1560,790),(-1700,830),(-1880,830),(-2060,760),(-2060,-400)])
tri=lambda l:[Polygon(t) for t in (np.asarray(l[0],float).reshape(-1,2)/10)[np.asarray(l[1]).reshape(-1,3)] if AREA.intersects(box(*t.min(0),*t.max(0)))]
ROAD=unary_union([t.buffer(.02) for k in('minor','major') for t in tri(LAY[k])]).intersection(AREA.buffer(80));WATER=unary_union([t.buffer(.02) for t in tri(LAY['nile'])])
BR=[(w/20,np.array(f,float).reshape(-1,3)/10) for w,f in LAY['bridges'][0]];DECK=unary_union([LineString(f[:,:2]).buffer(w+1,cap_style=2) for w,f in BR if len(f)>1 and AREA.intersects(LineString(f[:,:2]))]);LOWD=unary_union([LineString(f[i:i+2,:2]).buffer(w+1.2,cap_style=2) for w,f in BR if len(f)>1 and AREA.intersects(LineString(f[:,:2])) for i in range(len(f)-1) if min(f[i,2],f[i+1,2])<4.6 and np.hypot(*(f[i+1,:2]-f[i,:2]))>.05])
G=[];SPORT=[];ITEMS=[];HARD=[]
def frame(p):
    c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];a,b=c[1]-c[0],c[2]-c[1];la,lb=np.hypot(*a),np.hypot(*b);u=(a/la) if la>=lb else (b/lb)
    if u[1]<-1e-6 or abs(u[1])<1e-6 and u[0]<0:u=-u
    return c.mean(0),u,max(la,lb),min(la,lb)
rectp=lambda o,u,L,B:Polygon([tuple(np.array(o)+u*a*L/2+np.array([-u[1],u[0]])*b*B/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
def put(k,p,var=0,o=None,u=None,L=0,B=0,clip=True):
    """one patch of ground of kind k; with a frame the shader can draw lines in it"""
    if clip:p=p.difference(ROAD)
    for q in polys(p.buffer(0)):
        q=q.simplify(.12)
        for r in polys(q):G.append((k,var,r,(0,0) if o is None else o,(1.,0.) if u is None else u,L,B))
def item(t,x,y,a=0.,s=1.):ITEMS.append((t,x,y,a,s))
BENCH,LAMP,LANT,PARA,LOUNGE,GOAL,GOALS,NET,HOOP,MAST,MASTS,BUST,TUB,STAT,BIN,DIVE,DRUMT,CONE,FOUNT,FOUNR,KIOSK,BALL,FLAG=range(23)
ang=lambda u:math.atan2(u[1],u[0])
# ---- what stands on the island according to the map: gardens first
gard=[];wood=[]
for i,(g,t) in W.items():
    if len(g)<4 or 'building' in t:continue
    p=Polygon(g).buffer(0)
    if p.is_empty or not AREA.contains(p.centroid):continue
    if t.get('landuse')=='flowerbed':put(14,p,i%3);continue
    if t.get('natural')=='tree_row' or t.get('leisure')=='pitch' or t.get('amenity') or t.get('sport'):continue
    if t.get('leisure') in('garden','park') or t.get('landuse') in('grass','recreation_ground','forest') or t.get('natural') in('grassland','scrub'):gard.append((i,p,t))
ZOH=[1482480302,1482206853,1482480297,1482480298,1482480299,1482206847,1482480300,1482480295,1482480296,1134879403,1134879402,1487218230,1487218234,1487218233]
OWN={41415058,28801283,24763945,28829888,1475275866,739053192,668991963,668991964,1473897769}  # whole parks (their parts are mapped one by one) or drawn below
for i,p,t in sorted(gard,key=lambda r:-r[1].area):
    if i in OWN:continue
    put(12 if i in ZOH else 0,p,i%4);(wood if i in ZOH else HARD).append(p) if i in ZOH else 0
HOR=P(28801283);AND=P(41415058);RIV=P(1475275866);OPC=P(165498921);AHLY=P(28829888);GSC=P(24763945);CSC=P(30065612)
put(0,HOR,1);put(0,RIV.difference(P(1474350152).buffer(0)),2);put(0,AND,3);put(16,box(-1318,-520,-1298,-476),0);put(16,box(-1319,-436,-1296,-388),0)
for i,p,t in gard:   # the mapped lawns of the two parks go on top of their paving
    if AND.contains(p.centroid) and i!=41415058:put(0,p,3)
G[:]=[g for g in G if not(g[0]==0 and g[2].area<3)]
# golf ground inside the race course, race track, riding grounds
g=np.array([[-1990,770],[-1925,790],[-1850,797],[-1832,700],[-1832,560],[-1826,415],[-1950,412],[-1990,410]]);GOLF1=Polygon(g).intersection(AREA)
GOLF2=Polygon([(-1935,388),(-1822,392),(-1700,390),(-1620,372),(-1545,330),(-1480,270),(-1462,215),(-1475,196),(-1560,200),(-1700,205),(-1840,215),(-1925,232)]);GOLF3=Polygon([(-1532,470),(-1470,465),(-1462,392),(-1430,330),(-1452,318),(-1500,360),(-1530,385)])
for p in(GOLF1,GOLF2):put(17,p.difference(unary_union([Point(x,y).buffer(1) for x,y in((0,0),)])),0)
TRK=LineString([(-2040,405),(-1960,404),(-1860,405),(-1760,404),(-1700,398),(-1640,386),(-1580,364),(-1530,336),(-1490,302),(-1462,262),(-1447,215),(-1443,150),(-1446,90),(-1452,55)]).union(LineString([(-1452,-8),(-1462,-48),(-1490,-85),(-1540,-103),(-1620,-107),(-1720,-103),(-1820,-98),(-1880,-93),(-1930,-80),(-1975,-55),(-2010,-25)]))
put(6,TRK.buffer(6.4,cap_style=2),0);TRACK=TRK.buffer(6.4,cap_style=2);HARD.append(TRACK)
for a,b in(((-1816,363),(-1744,386)),((-1739,364),(-1668,386))):q=box(*a,*b);put(6,q,1);SPORT.append(q)
for a,b in(((-1697,-88),(-1640,-20)),((-1584,-76),(-1502,-20))):q=box(*a,*b);put(6,q,1 if b[0]>-1600 else 2);SPORT.append(q)
BUNK=((-1916,751,5,6),(-1863,766,12,5),(-1869,703,6,8),(-1861,677,6,5),(-1835,681,5.5,4),(-1880,577,3.5,5),(-1877,548,5,7),(-1865,468,9,5),(-1903,459,6,4),(-1886,296,6,4),(-1881,271,5,8),(-1864,235,4,8),(-1496,269,8,7),(-1501,248,6,5),(-1465,234,5,4),(-1467,211,6,4),(-1458,316,8,6),(-1483,341,5,4),(-1457,318,8,6),(-1909,358,4,7),(-1862,360,9,4),(-1850,357,5,4))
for x,y,a,b in BUNK:
    n=11;q=Polygon([(x+a*math.cos(t)*(1+.22*math.sin(3*t+x)),y+b*math.sin(t)*(1+.2*math.cos(2*t+y))) for t in np.linspace(0,2*math.pi,n+1)[:-1]]).buffer(1.2).buffer(-.6);put(17,q.buffer(3.2),1);put(13,q,0);HARD.append(q)
for x,y,r in((-1978,744,8),(-1866,600,9),(-1905,355,9),(-1545,300,9),(-1640,340,9)):q=Point(x,y).buffer(r);put(17,q,2);HARD.append(q);item(FLAG,x+2,y-1)
# ---- paving: the tower's forecourt, the Opera's plaza, club terraces, car parks
TWR=(-1609.,-329.);put(10,Polygon([(-1650,-268),(-1582,-268),(-1579,-300),(-1583,-330),(-1590,-343),(-1650,-343),(-1650,-300)]),1);put(10,Polygon([(-1660,-343),(-1575,-343),(-1575,-375),(-1600,-372),(-1625,-362),(-1660,-352)]),0)
for s in(-1,1):
    q=box(*sorted((TWR[0]+s*13.5,TWR[0]+s*17.5))[:1],-311,*sorted((TWR[0]+s*13.5,TWR[0]+s*17.5))[1:],-279);put(0,q,1)
    for k in range(6):ITEMS.append(('royal',TWR[0]+s*15.5,-281.5-k*5.6,0,1.));item(LANT,TWR[0]+s*12.6,-284.-k*5.6) if k%2 else 0
OP=Polygon([(-1672,-631),(-1600,-633),(-1520,-637),(-1478,-622),(-1420,-628),(-1405,-640),(-1440,-652),(-1482,-645),(-1500,-652),(-1505,-672),(-1522,-700),(-1545,-716),(-1562,-706),(-1590,-660),(-1625,-634)]);put(10,OP,2);HARD.append(OP)
OF=(-1543.,-668.);put(9,Point(OF).buffer(21,quad_segs=16),0,OF,(1.,0.),21,0);put(10,Point(OF).buffer(9.4).difference(Point(OF).buffer(8.6)),3);put(14,Point(OF).buffer(6.8).difference(Point(OF).buffer(5.2)),1);item(FOUNR,*OF,0,1.15)
_oa=np.array([.793,.609]);_ob=np.array([-.609,.793]);OQ=lambda u,v:tuple(np.array([-1657.,-727.])+_oa*u+_ob*v);put(10,Polygon([OQ(70,-13),OQ(100,-13),OQ(100,13),OQ(70,13)]),3)
for v in(-34,-27,-20,20,27,34):item(TUB,*OQ(105.6,v))
CARP=Polygon([(-1880,-640),(-1764,-640),(-1764,-830),(-1800,-862),(-1868,-815),(-1880,-720)]);put(11,CARP,0,(-1820.,-740.),(0.,1.),200,110);CARS=CARP
put(0,Polygon([(-1960,-405),(-1840,-405),(-1795,-385),(-1758,-405),(-1790,-435),(-1840,-476),(-1960,-476),(-1950,-430)]),0)
for q in(Point(-1822,-411).buffer(19),Point(-1776,-405).buffer(13),Point(-1850,-428).buffer(13),Polygon([(-1866,-388),(-1846,-376),(-1832,-392),(-1852,-408)]).buffer(1)):put(8,q,1)
for k in range(9):put(8,af.scale(Point(-1938+ (k%5)*12.5,-424-(k//5)*22-(k%2)*6).buffer(1,quad_segs=5),6.5+k%3,5+k%2),1)
put(16,LineString([(-1955,-410),(-1885,-412),(-1862,-440),(-1800,-438)]).buffer(1.8),2);put(16,LineString([(-1900,-470),(-1868,-436),(-1846,-398)]).buffer(1.8),2);put(16,LineString([(-1948,-442),(-1870,-444)]).buffer(1.5),2)
put(8,Polygon([(-1840,-440),(-1772,-440),(-1772,-552),(-1840,-552)]),0);put(8,Polygon([(-1840,535),(-1788,535),(-1783,420),(-1840,420)]),0);put(8,Point(-1682,448).buffer(27),0);put(10,Polygon([(-1700,105),(-1660,95),(-1560,82),(-1545,25),(-1700,30),(-1735,60),(-1735,98)]),0)
put(10,Polygon([(-1965,-100),(-1880,-108),(-1870,-190),(-1940,-190)]),2);put(8,Polygon([(-1775,-1030),(-1694,-1030),(-1694,-1108),(-1775,-1108)]),2);put(9,Polygon([(-1520,-600),(-1505,-565),(-1420,-585),(-1415,-625),(-1500,-640)]),1)
put(10,Polygon([(-1870,115),(-1846,110),(-1838,64),(-1862,58)]),1);put(9,Point(-1729,-207).buffer(17),0,(-1729.,-207.),(1.,0.),17,0);put(0,Point(-1729,-207).buffer(8),1);item(FOUNR,-1729,-207,0,1.)
put(10,box(-1755,-190,-1700,-168),0)
# the Obelisk Garden (reopened October 2025): oval plaza, walks, a long basin, the obelisk on its steps by the corniche
OB=P(767933359);put(0,OB,1);ov=af.scale(Point(-1318,-214).buffer(1,quad_segs=12),17,12);put(10,ov,2);put(9,af.scale(Point(-1318,-214).buffer(1,quad_segs=12),11,7),0)
for l,w in(((( -1318,-100),(-1319,-160),(-1318,-203)),2.2),(((-1318,-225),(-1316,-285)),2.2),(((-1345,-214),(-1290,-212)),3.),(((-1338,-130),(-1300,-126)),1.6),(((-1340,-262),(-1292,-258)),1.6)):put(16,LineString(l).buffer(w,cap_style=2).intersection(OB),1)
q=box(-1312,-197,-1304,-168);put(10,q.buffer(1.6,join_style=2),3);put(15,q,1);SPORT.append(q.buffer(.6));put(10,box(-1297,-220,-1280,-204),1);SPORT.append(box(-1296,-219,-1281,-205))
for x,y in((-1334,-206),(-1334,-222),(-1302,-206),(-1302,-222),(-1322,-140),(-1322,-180),(-1322,-250),(-1300,-180)):item(LANT,x,y)
for x,y,a in((-1318,-203.5,1.57),(-1318,-224.5,-1.57),(-1331,-214,0.),(-1302.5,-190,0),(-1302.5,-178,0),(-1314,-190,3.14),(-1314,-176,3.14)):item(BENCH,x,y,a)
for k in range(8):item(TUB if k%2 else BALL,-1318+14.6*math.cos(k*.785+.4),-214+10*math.sin(k*.785+.4))
# ---- park paths
for i,(g,t) in W.items():
    if t.get('highway') in('footway','path','pedestrian','steps') and len(g)>1:
        l=LineString(g);c=l.centroid
        if t.get('leisure') or not AREA.contains(c):continue
        inp=any(q.contains(c) for q in(HOR,AND,RIV,OPC));wd=1.7 if AND.contains(c) else 1.35 if inp else 1.1
        if any(c.within(q) for q in(GSC,AHLY,CSC)) and l.length>250:continue
        put(16,l.buffer(wd,cap_style=2 if len(g)>2 and np.hypot(*(g[0]-g[-1]))<1 else 1),1 if inp else 2)
# ---- pitches and courts
def lines(k,p,var,n=1,rows=1,edge=None,lamps=True,o=None,u=None,L=None,B=None):
    c,uu,l,b=frame(p);u=uu if u is None else np.array(u);L=L or l;B=B or b;c=c if o is None else np.array(o);v=np.array([-u[1],u[0]]);SPORT.append(rectp(c,u,L,B))
    if edge is not None:put(edge,rectp(c,u,L+5,B+5),0)
    for i in range(n):
        for j in range(rows):
            cl,cb=L/n,B/rows;q=c+u*((i+.5)*cl-L/2)+v*((j+.5)*cb-B/2);uf,lf,bf=(u,cl,cb) if cl>=cb else (v,cb,cl);put(k,rectp(q,uf,lf,bf),var,tuple(q),tuple(uf),lf,bf)
            if k==1:[item(GOAL,*(q+uf*s*(lf/2-3.2)),ang(uf)+(0 if s<0 else math.pi)) for s in(-1,1)]
            if k==2:[item(GOALS,*(q+uf*s*(lf/2-1.6)),ang(uf)+(0 if s<0 else math.pi)) for s in(-1,1)]
            if k==3 or k==4 and var in(3,):item(NET,*q,ang(uf))
            if k==4 and var in(1,2,4):[item(HOOP,*(q+uf*s*(lf/2-1.4)),ang(uf)+(0 if s<0 else math.pi)) for s in(-1,1)]
    if lamps:
        for i in range(max(2,round(L/45)+1)):
            for s in(-1,1):t=-L/2+i*L/max(1,round(L/45)) if round(L/45)>=1 else (i-.5)*L;item(MASTS,*(c+u*t+v*s*(B/2+2.2)),ang(v)+(0 if s<0 else math.pi))
    return c,u,L,B
# Al Ahly: the grass sits in a red running track; four tall lattice masts
c,u,L,B=lines(1,P(97941692),1,lamps=False);G.insert(len(G)-1,(5,0,rectp(c,u,L+17,B+17).buffer(-6).buffer(6,quad_segs=6),tuple(c),tuple(u),L+17,B+17));SPORT.append(rectp(c,u,L+20,B+20));v=np.array([-u[1],u[0]]);AH=(c,u,v,L,B)
for a in(-1,1):
    for b in(-1,1):item(MAST,*(c+u*a*(L/2+13)+v*b*(B/2+13)),ang(-(u*a*L+v*b*B)))
lines(4,P(767933366),0,3);lines(1,P(738948172),0);c,u,L,B=lines(1,P(668991810),2,edge=5);lines(1,P(668991811),2,edge=5);lines(1,P(668991963),0);lines(1,P(668991964),3)
q=P(738948171);c,u,L,B=frame(q);put(5,q.convex_hull.buffer(9),1,tuple(c),tuple(u),L+18,B+18);put(0,q,2);SPORT.append(q.buffer(9));put(4,box(-1625,632,-1548,646),0)
lines(1,P(668993983),3);lines(2,P(668992915),0,5);lines(2,P(668993711),0,2);lines(2,P(668993710),0,3);lines(2,P(738948176),0,1);lines(2,P(1184247210),1,1,lamps=False);lines(2,P(775152515),0);lines(2,P(775152528),0);lines(2,P(775152529),0);lines(2,P(767933370),0,lamps=False);lines(2,P(762923240),0);lines(2,P(762923241),0);lines(2,Polygon([(-1558,-985),(-1540,-943),(-1516,-958),(-1536,-993)]),0)
lines(2,box(-1549,466,-1467,494),0,3)
for i,n,r in((767933311,4,2),(767933312,4,2),(762929211,2,1),(762929212,3,1),(762929213,1,1),(738948179,2,1),(738948178,3,1),(97850683,3,1),(503835257,2,1),(775152513,3,1)):lines(3,P(i),0,n,r if r==2 and frame(P(i))[3]>50 else 1)
for y0,y1 in((560,592),(518,554),(470,512)):lines(3,box(-1992,y0,-1938,y1),0,3)
lines(4,P(762923236),1,2);lines(4,P(762923237),1,2);lines(4,P(739948173) if 739948173 in W else P(738948173),2,2);lines(4,P(767933313),2,1);lines(4,P(775152525),1,2);lines(4,P(1113387400),5,1);lines(4,P(775152526),3,2);lines(4,P(738948177),3,1)
for x,y in((-1861,102),(-1849,99),(-1862,88),(-1850,85)):lines(4,box(x-5,y-7.5,x+5,y+7.5),3,lamps=False)
for a,b in(((-1748,-449),(-1734,-463)),((-1729,-476),(-1713,-491))):
    q=np.array(a),np.array(b);cc=(q[0]+q[1])/2;uu=(q[1]-q[0])/np.hypot(*(q[1]-q[0]));lines(4,rectp(cc,uu,20,10),3,lamps=False)
lines(4,box(-1563,664,-1541,696),3,2)
put(9,Polygon([(-1775,-420),(-1762,-418),(-1690,-495),(-1700,-508),(-1722,-497),(-1775,-440)]),0)
# ---- pools: deck, water, chairs and parasols round the edge
for i,(g,t) in list(W.items()):
    if t.get('leisure')!='swimming_pool' or len(g)<4:continue
    p=Polygon(g).buffer(0)
    if not AREA.contains(p.centroid) or p.area<120:continue
    c,u,L,B=frame(p);rectl=p.area>.86*L*B;put(8,p.buffer(7.5,quad_segs=3),0);put(10,p.buffer(.55,join_style=2),3);put(7,rectp(c,u,L,B) if rectl else p,1 if rectl and L>22 else 0,tuple(c),tuple(u),L,B);SPORT.append(p.buffer(1.5));HARD.append(p.buffer(3))
    r=p.buffer(5.2).exterior
    for k in range(int(r.length/4.6)):
        q=r.interpolate(k*4.6);n=np.array(c)-np.array(q.coords[0]);item(PARA if k%2 else LOUNGE,q.x,q.y,ang(n),1.)
q=Point(-1805,-459);put(7,q.buffer(7),0,(q.x,q.y),(1.,0.),14,14);SPORT.append(q.buffer(8));put(7,Point(-1808,-449).buffer(4),0,(-1808.,-449.),(1.,0.),8,8);put(7,Point(-1799,524).buffer(6.5),0,(-1799.,524.),(1.,0.),13,13);SPORT.append(Point(-1799,524).buffer(8));item(DIVE,-1804,-554.5,math.pi/2)
put(7,Point(-1722,-1056).buffer(5),0,(-1722.,-1056.),(1.,0.),10,10);SPORT.append(Point(-1722,-1056).buffer(6));put(7,box(-1729,-1088,-1716,-1066),0,(-1722.5,-1077.),(0.,1.),22,13);SPORT.append(box(-1730,-1089,-1715,-1065))
put(7,Polygon([(-1938,-172),(-1925,-176),(-1921,-200),(-1930,-207),(-1936,-193),(-1944,-186)]).buffer(2).buffer(-1),0,(-1932.,-188.),(1.,0.),30,20);SPORT.append(box(-1946,-208,-1920,-170))
# lake of the exhibition park, fountains of Horreya and Andalus
LAKE=Polygon([(-1588,-862),(-1576,-864),(-1552,-852),(-1545,-868),(-1553,-900),(-1549,-940),(-1560,-968),(-1588,-974),(-1614,-958),(-1620,-930),(-1598,-900)]).buffer(4).buffer(-4);ISL=Polygon([(-1580,-880),(-1562,-880),(-1562,-935),(-1572,-952),(-1590,-950),(-1590,-915)]).buffer(3);put(15,LAKE.difference(ISL),0);put(12,ISL,1);SPORT.append(LAKE.difference(ISL).buffer(1))
item(FOUNT,-1491.5,-834.5);put(16,Point(-1491.5,-834.5).buffer(8.5),0);item(FOUNR,-1310,-566,0,.8);put(15,P(1465593820) if P(1465593820).area>5 else box(-1311,-512,-1305,-484),1);put(15,P(1465593822) if P(1465593822).area>5 else box(-1312,-430,-1303,-394),1);SPORT+=[box(-1312,-514,-1304,-483),box(-1313,-431,-1302,-393)]
SP=unary_union(SPORT);HD=unary_union(HARD)
# ---- seats among trees: the clubs' lawns with white parasols
def seats(poly,d,t=PARA,j=.25):
    x0,y0,x1,y1=poly.bounds
    for i in range(int((x1-x0)/d)+1):
        for k in range(int((y1-y0)/d)+1):
            q=Point(x0+(i+.5*(k%2)+rnd.uniform(-j,j))*d,y0+(k+rnd.uniform(-j,j))*d)
            if poly.contains(q) and not SP.buffer(1.5).contains(q) and not ROAD.buffer(1).contains(q):item(t,q.x,q.y,rnd.uniform(0,6.28))
seats(Polygon([(-1945,-412),(-1890,-415),(-1882,-462),(-1938,-464)]),5.4);seats(Point(-1822,-411).buffer(18),5.);seats(Point(-1776,-405).buffer(12),4.8);seats(Point(-1850,-428).buffer(12),5.2);seats(Polygon([(-1866,-388),(-1846,-376),(-1832,-392),(-1852,-408)]),4.8);seats(Point(-1640,-307).buffer(9),4.6);seats(Point(-1682,448).buffer(25).difference(Point(-1682,448).buffer(18)),4.6);seats(box(-1530,508,-1472,536),6.5);seats(box(-1700,62,-1662,96),6.);seats(box(-1535,-505,-1500,-455),8.);seats(box(-1528,-545,-1480,-512),8.)
# ---- mapped furniture: benches, bins, statues
RC=list(ROAD.geoms) if hasattr(ROAD,'geoms') else [ROAD];PTH=unary_union([g[2] for g in G if g[0] in(16,9,10)])
for e in E:
    t=T(e)
    if e['type']!='node':continue
    x,y=xy(e);q=Point(x,y)
    if not AREA.contains(q):continue
    if t.get('amenity')=='bench' and not SP.contains(q):
        b=PTH.boundary;n=b.interpolate(b.project(q)) if not PTH.is_empty else q;item(BENCH,x,y,math.atan2(n.y-y,n.x-x) if q.distance(n)>.2 else 0.)
    if t.get('amenity')=='waste_basket':item(BIN,x,y)
    if t.get('artwork_type')=='bust':item(BUST,x,y,rnd.uniform(0,6.28))
STATUE=[(-1306,-462,0.,1.15)]
# the poet Ahmed Shawqi is a model of his own (gz_opera.py).  The two unnamed 'sculptures' at the bridge end, (-1291,-599) and (-1288,-622), are the lions: nothing goes there
for x,y,a in((-1530,-690,1.),(-1515,-655,2.),(-1560,-648,3.),(-1500,-640,.3),(-1470,-640,5.)):item(BUST,x,y,a,1.3)
# clipped drum trees and lanterns on the Opera's plaza, lamps along park paths, topiary in Andalus
for k in range(18):
    a=k/18*2*math.pi;q=Point(OF[0]+24.5*math.cos(a),OF[1]+24.5*math.sin(a))
    if OP.contains(q) and k%6:item(DRUMT,q.x,q.y)
for x,y in((-1520,-642),(-1505,-645),(-1490,-638),(-1475,-630),(-1460,-633),(-1445,-637),(-1590,-640),(-1605,-637),(-1620,-635)):item(LANT,x,y);item(DRUMT,x+7,y-1.5)
for a in(.5,2.1,3.7,5.3):item(LANT,OF[0]+18.5*math.cos(a),OF[1]+18.5*math.sin(a))
for i,(g,t) in W.items():
    if t.get('highway') in('footway','path') and len(g)>1:
        l=LineString(g);c=l.centroid
        if any(q.contains(c) for q in(HOR,AND,RIV)) and l.length>14:
            for k in range(int(l.length/24)+1):
                q=l.interpolate(8+k*24);r=l.interpolate(8.5+k*24);d=np.array([r.x-q.x,r.y-q.y]);d/=np.hypot(*d)+1e-9;s=1 if k%2 else -1;z=(q.x-d[1]*2.4*s,q.y+d[0]*2.4*s)
                if not ROAD.contains(Point(z)):item(LAMP,*z)
HEDGE=[]
for i,(g,t) in W.items():
    if t.get('natural')=='tree_row' and AND.buffer(4).contains(LineString(g).centroid):
        if len(g)>3 and np.hypot(*(g[0]-g[-1]))<.5:
            p=Polygon(g).buffer(0)
            for q in polys(p):HEDGE.append((q,1.0))
        else:
            l=LineString(g)
            for k in range(int(l.length/3.2)+1):q=l.interpolate(k*3.2);item(CONE if k%2 else BALL,q.x,q.y,0,1.)
# ---- fences and walls round the clubs and parks
BP=[Polygon(np.array(r[4][0]).reshape(-1,2)/10).buffer(0) for r in BLR if AREA.buffer(30).contains(Point(r[4][0][0]/10,r[4][0][1]/10))]
gates=[Point(xy(e)) for e in E if e['type']=='node' and (T(e).get('barrier') in('gate','lift_gate','entrance') or T(e).get('amenity')=='parking_entrance')]
IRON,WALL,RAIL,HEDG,MESH=range(5);FENCE=[]
hole=unary_union([ROAD.buffer(.6),LOWD.buffer(.8),WATER.buffer(9),*[g.buffer(3.4) for g in gates]]);allb=unary_union(BP).buffer(.25)
def fence(p,st,h,inset=.0,cut=None):
    if p.geom_type=='MultiPolygon':return [fence(q,st,h,inset,cut) for q in polys(p)]
    l=(p.buffer(-inset,join_style=2) if inset else p).exterior if p.geom_type=='Polygon' else p;l=l.difference(hole).difference(allb)
    if cut is not None:l=l.difference(cut)
    if l.geom_type=='MultiLineString':l=linemerge(l)
    for q in (l.geoms if hasattr(l,'geoms') else [l]):
        if q.geom_type=='LineString' and q.length>3:FENCE.append((st,h,q.simplify(.25)))
WAYS=[]
for r in json.load(open(HERE+'site/streets.json')):
    if not r[3] and len(r[4])>3:
        l=LineString(np.array(r[4],float).reshape(-1,2)/10)
        if AREA.intersects(l):WAYS.append(l.buffer(min(r[1],80)/20+.7,cap_style=2))
hole=unary_union([hole,*WAYS])
OPN=unary_union([Point(-1399,-625).buffer(10.5),box(-1628,-279,-1583,-262)]);hole=unary_union([hole,SP.buffer(-1.3)])
fence(AHLY,WALL,3.,cut=OPN);fence(GSC,WALL,2.7,cut=unary_union([OPN,AHLY.buffer(2)]));fence(OPC,IRON,2.4,cut=OPN);fence(HOR,IRON,2.1);fence(AND,IRON,1.7);fence(RIV,IRON,1.9);fence(OB,IRON,2.1,cut=unary_union([box(-1350,-219,-1335,-209),box(-1296,-219,-1280,-205)]));fence(CSC,WALL,2.6);fence(P(97941693),WALL,2.6,cut=GSC.boundary.buffer(4))
for i in(1482480302,1482206853,1482480295):fence(P(i),IRON,2.2,cut=unary_union([P(j).buffer(1.) for j in ZOH if j!=i and j in W]))
fence(TRK.buffer(7.6,cap_style=2),RAIL,1.1);fence(TRK.buffer(-1) if False else LineString([(-1650,-268.5),(-1626,-268.5)]),IRON,2.4);
for i in(767933311,767933312,762929211,762929212,762929213,738948179,738948178,97850683,503835257,775152513,775152525,762923236,762923237,668992915,668993711,668993710,767933366,767933313,738948176,775152515,775152528,775152529,767933370,762923240,762923241):
    c,u,L,B=frame(P(i));fence(rectp(c,u,L+2,B+2),MESH,3.6 if i not in(668992915,) else 4.2)
for y0,y1 in((468,594),):fence(box(-1995,y0,-1936,y1),MESH,3.6)
c,u,v,L,B=AH;fence(rectp(c,u,L+21,B+21),WALL,1.1);fence(P(668993983).buffer(4),HEDG,1.6)
# ---- trees
hid=lambda i:P(i) if i in W else Point(0,0).buffer(1)
TR=[];occ={}
FULL=unary_union([SP.buffer(2.2),TRACK.buffer(1.5),allb.buffer(1.2),ROAD.buffer(.9),LOWD.buffer(3.5),WATER.buffer(24)]);shapely.prepare(FULL);PV=unary_union([g[2] for g in G if g[0] in(5,8,9,10,16)]).buffer(.5);shapely.prepare(PV)
def tree(x,y,h,kd,d,force=False):
    q=Point(x,y)
    if FULL.contains(q) or not force and PV.contains(q):return False
    a,b=int(x//12),int(y//12)
    for i in(a-1,a,a+1):
        for j in(b-1,b,b+1):
            for X,Y,D in occ.get((i,j),()):
                if (X-x)**2+(Y-y)**2<((d+D)/2)**2:return False
    occ.setdefault((a,b),[]).append((x,y,d));TR.append((x,y,h,kd));return True
BROAD,ROYAL,DATE,BIG,EUC=range(5)
for t in ITEMS:
    if t[0]=='royal':tree(t[1],t[2],10.5,ROYAL,3.5,True)
ITEMS[:]=[t for t in ITEMS if t[0]!='royal']
def avenue(l,d,off,h,kd):
    l=LineString(l);n=int(l.length/d)
    for i in range(n+1):
        q=l.interpolate(i*d);r=l.interpolate(min(l.length,i*d+.5));s=l.interpolate(max(0,i*d-.5));u=np.array([r.x-s.x,r.y-s.y]);u/=np.hypot(*u)+1e-9
        for k in(-1,1):tree(q.x-u[1]*off*k,q.y+u[0]*off*k,h+rnd.uniform(-.8,.8),kd,4.,True)
avenue([(-1457,-348),(-1463,-250),(-1467,-140)],8.,3.4,12.,ROYAL);avenue([(-1590,-258),(-1465,-250),(-1375,-243)],9.,3.6,11.5,ROYAL);avenue([(-1455,-300),(-1395,-292)],9.,3.,11.,ROYAL);avenue([(-1322,-400),(-1326,-520)],9.,13.,10.5,DATE);avenue([(-1652,402),(-1656,520),(-1656,740)],10.,4.6,11.,BIG)
for e in E:
    if e['type']=='node' and T(e).get('natural')=='tree' and AREA.contains(Point(xy(e))):tree(*xy(e),8+3*rnd.random(),BIG if T(e).get('tourism') else BROAD if rnd.random()<.7 else DATE,3.5,True)
def scatter(poly,d,mix,n=None,hs=(7.5,12.5)):
    x0,y0,x1,y1=poly.bounds;shapely.prepare(poly);n=n or int(poly.area/(d*d)*7)
    for _ in range(n):
        x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
        if poly.contains(Point(x,y)):
            r=rnd.random();k=0;s=0
            for kd,w in mix:
                s+=w
                if r<s:k=kd;break
            tree(x,y,rnd.uniform(*hs)*(1.25 if k==BIG else 1.15 if k in(ROYAL,EUC) else 1),k,d*(1.25 if k==BIG else .7 if k in(ROYAL,DATE) else 1))
for i in ZOH:
    if i in W:scatter(P(i),8.2,((BROAD,.46),(BIG,.24),(ROYAL,.16),(DATE,.14)))
scatter(HOR,10.5,((BROAD,.5),(BIG,.2),(DATE,.2),(ROYAL,.1)));scatter(RIV,12.,((BROAD,.5),(BIG,.25),(DATE,.25)));scatter(AND.difference(AND.buffer(-11)),9.,((BROAD,.35),(DATE,.45),(BIG,.2)))
EXPO=Polygon([(-1800,-900),(-1640,-800),(-1548,-745),(-1500,-850),(-1450,-890),(-1500,-1010),(-1560,-1030),(-1620,-1000),(-1700,-985),(-1790,-965)]);scatter(ISL,6.5,((BROAD,.5),(BIG,.2),(DATE,.3)));scatter(EXPO,9.5,((BROAD,.55),(BIG,.22),(DATE,.23)));scatter(CSC,10.5,((BROAD,.6),(BIG,.1),(DATE,.3)))
scatter(Polygon([(-1690,-560),(-1600,-600),(-1590,-632),(-1690,-628)]),8.,((BROAD,.6),(BIG,.4)));scatter(OPC,11.5,((BROAD,.55),(BIG,.2),(DATE,.25)));scatter(CARP,17.,((BROAD,1.),))
belts=[Polygon([(-1850,215),(-1470,208),(-1470,192),(-1850,196)]),TRK.buffer(15,cap_style=2).difference(TRACK),Polygon([(-1700,-112),(-1480,-130),(-1450,-60),(-1440,60),(-1400,60),(-1395,-100),(-1430,-160),(-1700,-135)]),Polygon([(-1428,420),(-1420,60),(-1398,60),(-1392,420)])]
for b in belts:scatter(b,8.5,((BROAD,.62),(BIG,.2),(DATE,.10),(EUC,.08)))
scatter(GOLF1,22.,((BROAD,.55),(DATE,.45)));scatter(GOLF2,30.,((BROAD,.4),(DATE,.6)));scatter(Polygon([(-1832,650),(-1764,660),(-1762,605),(-1835,600)]),9.,((BROAD,.8),(DATE,.2)))
scatter(GSC,14.,((BROAD,.55),(BIG,.18),(DATE,.2),(EUC,.07)));scatter(Polygon([(-1955,-408),(-1845,-405),(-1845,-478),(-1948,-478)]),8.5,((BROAD,.75),(BIG,.15),(DATE,.10)));scatter(AHLY,12.,((BROAD,.6),(DATE,.3),(BIG,.1)));scatter(AREA.difference(unary_union([GSC,AHLY,HOR,AND,RIV,CSC,EXPO,GOLF1,GOLF2,OPC])),13.,((BROAD,.6),(BIG,.12),(DATE,.28)))
TR[:]=[t for t in TR if not(abs(t[0]+1609)<11 and -318<t[1]<-240)]  # the view of the entrance stays open
import pickle;pickle.dump(dict(SP=SP,G=G,ITEMS=ITEMS,FENCE=FENCE,TR=TR,TRACK=TRACK,LAKE=LAKE,ISL=ISL,AREA=AREA,ROAD=ROAD,STATUE=STATUE),open(HERE+'work/plan.pkl','wb'))
if __name__=='__main__':
    import collections;print('patches',len(G),'items',collections.Counter(t[0] for t in ITEMS),'fence m',round(sum(f[2].length for f in FENCE)),collections.Counter(f[0] for f in FENCE),'trees',len(TR),collections.Counter(t[3] for t in TR),'hedges',len(HEDGE))
    from PIL import Image,ImageDraw
    S=1.;im=Image.new('RGB',(860,2060),(150,140,120));d=ImageDraw.Draw(im);q=lambda c:[((x+2050)*S,(840-y)*S) for x,y in c];CL=[(90,130,50),(50,130,40),(30,95,40),(200,110,70),(60,100,170),(170,80,70),(170,140,105),(40,160,220),(200,150,110),(175,95,85),(205,195,170),(110,110,110),(95,85,60),(230,210,160),(200,60,90),(60,90,80),(170,155,150),(80,150,60)]
    for t in polys(ROAD):d.polygon(q(t.exterior.coords),fill=(70,70,72));[d.polygon(q(h.coords),fill=(150,140,120)) for h in t.interiors]
    for g in G:d.polygon(q(g[2].exterior.coords),fill=CL[g[0]])
    for b in BP:d.polygon(q(b.exterior.coords),outline=(255,255,0))
    for s,h,l in FENCE:d.line(q(l.coords),fill=[(0,0,0),(255,255,255),(200,200,255),(0,80,0),(120,120,120)][s],width=1)
    for x,y,h,k in TR:X,Y=q([(x,y)])[0];r=3 if k in(0,3) else 1.5;d.ellipse((X-r,Y-r,X+r,Y+r),fill=(20,70,20) if k in(0,3) else (30,110,60))
    a=im.crop((0,0,860,1030));b=im.crop((0,1030,860,2060));im=Image.new('RGB',(1720,1030));im.paste(a,(0,0));im.paste(b,(860,0));im.save('work/plan2.png')
