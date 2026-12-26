# The ground, planting and furniture of the Opera grounds: takes work/plan.pkl from gz_ground.py, empties the grounds and lays them out again
# as the satellite view and the photographs show them (refs/opera.md).  Run after gz_ground.py and gz_models.py, before build_gezira.py.
# Also writes site/gz_trees.json: the trees, hedges and beds in here, which replace whatever trees.json has inside the outline.
import pickle,json,math,random,base64,os,numpy as np,shapely
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
H=os.path.dirname(os.path.abspath(__file__))+'/';PL=pickle.load(open(H+'work/plan0.pkl' if os.path.exists(H+'work/plan0.pkl') else H+'work/plan.pkl','rb'))
if not os.path.exists(H+'work/plan0.pkl'):pickle.dump(PL,open(H+'work/plan0.pkl','wb'))
import gzip;E={e['id']:e for e in json.load(gzip.open(H+'gz_osm.json.gz','rt')) if e['type']=='way' and e.get('geometry')};W=lambda i:Polygon([((p['lon']-31.241)*96410,(p['lat']-30.049)*110850) for p in E[i]['geometry']]).buffer(0)
Z=W(165498921);ROAD=PL['ROAD'];rnd=random.Random(1988)
SOL=unary_union([p for k in('opera','arts','artsw','ahly','south','gclub','pclub','tower') for p,h in pickle.load(open(f'{H}work/gz/{k}.pkl','rb'))[1]]);shapely.prepare(SOL)
polys=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>.4]
F=lambda u,v:(-1657+.793*u-.609*v,-727+.609*u+.793*v);FB=lambda u0,u1,v0,v1:Polygon([F(u0,v0),F(u1,v0),F(u1,v1),F(u0,v1)]);_a=math.radians(2.2);MU=lambda u,v:(-1567.5+math.cos(_a)*u-math.sin(_a)*v,-613.6+math.sin(_a)*u+math.cos(_a)*v)
G=[g for g in PL['G'] if g[0]==11 or not Z.buffer(4).contains(g[2].representative_point())];IT=[t for t in PL['ITEMS'] if not Z.buffer(6).contains(Point(t[1],t[2]))];TR0=[t for t in PL['TR'] if not Z.contains(Point(t[0],t[1]))]
CAR=unary_union([g[2] for g in G if g[0]==11]);New=[]
def put(k,p,var=0,o=(0,0),u=(1.,0.),L=0,B=0,clip=True):
    p=p.intersection(Z.buffer(2))
    if clip:p=p.difference(ROAD)
    for q in polys(p.buffer(0)):
        for r in polys(q.simplify(.1)):New.append((k,var,r,o,u,L,B))
BENCH,LAMP,LANT,TUB,BIN,DRUMT,CONE,BALL,FOUNO,POT,CYC,SEAT_,SCU,BOL=0,1,2,12,14,16,17,21,23,24,25,26,27,28
def item(t,x,y,a=0.,s=1.):IT.append((t,x,y,a,s))
FC=F(114,0);RC=(-1484.,-637.);PLAZA=Point(FC).buffer(21.5,quad_segs=16)
# ---- hard ground
put(16,Z.difference(CAR),2)
AV=Polygon([(-1396,-612),(-1429.5,-625.5),(-1466,-635),(-1479,-627),(-1497,-624.5),(-1535,-631.2),(-1612,-629.5),(-1637,-633),(-1637,-641),(-1612,-641),(-1590,-646),(-1560,-642),(-1513,-644),(-1500,-650),(-1486,-650.5),(-1470,-652),(-1430,-642.5),(-1396,-637)])
WALKS=unary_union([FB(70,112.6,-63,-21),FB(91,110,-24,26),LineString([(-1500,-646),(-1504,-662),(-1507,-676),(-1514,-690),(-1524,-703),(-1540,-716)]).buffer(2.6)]).difference(PLAZA).difference(FB(75,92,-38,-25)).difference(FB(96,111,-41,-25.5))
HARD=unary_union([AV,WALKS,PLAZA,Point(RC).buffer(11)])
# ---- green
LAWNS=[(W(767952840),1),(FB(75,92,-38,-25),1),(FB(96,111,-41,-25.5),1),(W(767952843).difference(PLAZA.buffer(1.)).difference(WALKS.buffer(.3)),0),(Polygon([F(74.6,23.6),F(91,24.5),F(90,33),F(80,47),F(74.6,50.5)]),1),(W(767952839),1),(W(768007943),0),(W(768007944),0),
 (Z.buffer(-1).difference(ROAD.buffer(1.2)).intersection(FB(-70,118,-95,-63.5)),2),(Polygon([(-1742,-735),(-1717.5,-735),(-1714,-764),(-1736,-764)]),1),(Polygon([(-1700,-748),(-1696.5,-742),(-1681,-757),(-1668,-776),(-1690,-777),(-1699,-765)]),1)]
pal=max(polys(SOL.intersection(box(-1482,-632,-1428,-586))),key=lambda g:g.area).buffer(.3);lib=max(polys(SOL.intersection(box(-1480,-682,-1420,-644))),key=lambda g:g.area).buffer(.3)
LAWNS+=[(pal.buffer(5).difference(pal).intersection(Polygon([(-1465,-640),(-1462,-612),(-1420,-600),(-1420,-640)])),2),(lib.buffer(4.6).difference(lib.buffer(1.)).intersection(Polygon([(-1466,-640),(-1416,-630),(-1416,-652),(-1430,-648),(-1466,-658)])),2)]
WOODS=[Polygon([(-1712,-607),(-1700,-603.5),(-1632,-612.5),(-1610,-604),(-1604.5,-604),(-1604.5,-628),(-1640,-631),(-1690,-627.5),(-1703,-622)]),Polygon([(-1503,-572.5),(-1478,-580.5),(-1424,-597),(-1420,-611),(-1427,-621),(-1430,-598),(-1463,-588.5),(-1472,-590.5),(-1481,-598),(-1486,-604),(-1494,-596)]),
 Polygon([(-1499,-652),(-1481,-653),(-1480,-668),(-1469,-681.5),(-1500,-701.5),(-1511,-684)]),Polygon([(-1694,-792),(-1652,-797),(-1640,-800),(-1700,-838),(-1698,-818)]),max(polys(Z.difference(Z.buffer(-13)).intersection(box(-1862,-605,-1716,-540)).difference(SOL.buffer(1)).difference(ROAD.buffer(.8))),key=lambda g:g.area)]
WOODS=[p.buffer(0) for p in WOODS]
for p in WOODS:put(12,p.difference(HARD),0)
for p,v in LAWNS:put(0,p.difference(AV),v)
put(16,AV.union(WALKS),0,clip=False);put(9,PLAZA,0,FC,(1.,0.),21.5,0,clip=False);put(9,Point(RC).buffer(10.5),0,RC,(1.,0.),10.5,0,clip=False)
put(8,FB(94,99.2,-25,25),0);put(10,FB(70.2,94,-11.4,11.4),3);put(8,FB(66,72.5,-60,-49),1);put(14,PLAZA.intersection(Point(FC).buffer(9.1)).difference(Point(FC).buffer(6.1)),2)
CROSS=unary_union([LineString([((p['lon']-31.241)*96410,(p['lat']-30.049)*110850) for p in E[i]['geometry']]).buffer(1.3,cap_style=2) for i in(213181162,768007942)])
HW=[(-1791.5,-641),(-1784.4,-608)];ln=LineString(HW);put(10,ln.buffer(3.,cap_style=2),3);put(16,LineString([(-1858,-598),(-1788,-613.5),(-1741,-626.5)]).buffer(1.2,cap_style=2),1);put(16,LineString([(-1736,-730),(-1716,-733)]).buffer(1.6,cap_style=2),1)
put(16,CROSS,1)
for l,w in(([(-1523.6,-641),(-1499.5,-622),(-1497.5,-610),(-1494.7,-600),(-1497,-594)],1.6),([(-1530,-596),(-1534.5,-611),(-1534,-632)],1.)):put(16,LineString(l).buffer(w),0)
P16=unary_union([g[2] for g in New if g[0] in(8,9,10) or g[0]==16 and g[1]!=2])
# ---- things
item(FOUNO,*FC,math.atan2(.609,.793),1.)
for s in(-1,1):
    for v,k in((23.2,1.25),(19.0,.7),(12.2,1.3),(9.9,.65)):item(POT,*F(95.3,s*v),v,k)
    for u,v,k in((72.6,10.6,1.2),(80.5,10.6,.9),(88.6,10.6,1.1)):item(POT,*F(u,s*v),u+s,k)
for i,u in enumerate(np.arange(75.5,112,6.4)):
    for v in(-44.6,-51.):item(DRUMT,*F(u,v),0,1.6)
for i in range(7):t=(i+.5)/7;x=-1534+36*t;y=-633.2+ (0 if t<.55 else (t-.55)*14);item(DRUMT,x,y+1.6,0,1.5);item(DRUMT,x+1.5,y+6.6,0,1.4) if i%2==0 else 0
for x,y in((-1410,-616.5),(-1428,-622.3),(-1446,-627.),(-1462,-631),(-1412,-636.5),(-1431,-641),(-1450,-646),(-1469,-650),(-1496,-628),(-1490,-649.3),(-1515,-629.5),(-1540,-631.8),(-1595,-631.),(-1620,-632.6),(-1586,-644.5),(-1522,-644.8)):item(LANT,x,y,1.3)
for a in(.95,2.2,3.0,4.15,5.6):item(LANT,FC[0]+20.6*math.cos(a),FC[1]+20.6*math.sin(a),a+1.57)
for u,v in((73.2,-41),(93.6,-31),(93.6,-41),(112.6,-33),(84,-56),(100,-56),(109,-56),(93,28)):item(LANT,*F(u,v))
for u,v,a in((83,-23.9,1.57),(103,-24.4,1.57),(94.2,-36,0),(84,-39.3,-1.57),(104,-42.2,-1.57),(113.4,-46,0)):item(BENCH,*F(u,v),math.atan2(.609,.793)+a)
for x,y,a in((-1505,-629.8,-1.7),(-1529,-630.2,-1.6),(-1474,-650.4,1.4),(-1497,-618,3.1),(-1789,-627,0.2),(-1780.5,-622,3.3)):item(BENCH,x,y,a)
for x,y in((-1500.8,-632),(-1583,-642.6),(-1467.5,-650.8),(-1790,-640)):item(BIN,x,y)
for x,y in((ln.interpolate(d).x+s*3.3,ln.interpolate(d).y) for d in(3,10,17,24,31) for s in(-1,1)):item(BOL,x,y)
item(SEAT_,*F(88.5,28.),math.atan2(.609,.793)+.5,1.);item(SCU,-1519,-606,.4,1.25);item(SCU,-1512,-622,1.2,1.);item(SCU,-1527.5,-619,2.,1.1);item(SEAT_,-1777,-633,-1.6,.9)
for u,v,a,k in((-19.5,-2.6,.3,.95),(-25,-3.4,1.1,1.),(19.5,-3.,2.3,.95),(24.5,-2.5,.8,1.1),(-10.6,-3.,0,.7),(10.6,-3.,1.,.7)):
    if abs(u)>13:item(SCU,*MU(u,v),a,k)
for x,y in((-1530,-650.8),(-1549.5,-690.5),(-1478.7,-611)):item(SCU,x,y,x,1.) if not HARD.contains(Point(x,y)) else 0
# ---- trees: kind number in trees.js, usual height, crown half-width / height
KD=dict(ficClip=(0,5.6,.40),ficPar=(1,7.4,.55),ficWild=(2,10.,.52),banyan=(4,15.,.60),elastica=(5,11.5,.43),flame=(6,7.8,.90),jaca=(7,8.8,.5),lebbek=(8,11.,.64),casu=(9,15.,.31),euc=(10,17.,.41),date=(11,12.5,.27),dateY=(12,4.5,.72),royal=(13,13.5,.30),wash=(14,11.5,.19))
FNC=shapely.STRtree([l for s,h,l in PL['FENCE']]);T=[];LOW=[];ITP=shapely.STRtree([Point(t[1],t[2]) for t in IT])
def tree(k,x,y,h=None,need=None,force=False,dmin=None):
    sp,h0,r=KD[k];h=h or h0*rnd.uniform(.9,1.1);w=min(12.6,h*r*rnd.uniform(.92,1.06));q=Point(x,y);palm=k in('date','royal','wash')
    if not Z.contains(q) or ROAD.buffer(1.).contains(q) or q.distance(SOL)<(1.3 if palm else w*(.55 if force else .95)+.35):return False
    if not force and (P16.contains(q) or q.distance(P16)<1.1):return False
    if len(ITP.query(q,'dwithin',distance=1.3)) or len(FNC.query(q,'dwithin',distance=1.1)):return False
    for X,Y,HH,WW,S_ in T:
        if math.hypot(X-x,Y-y)<(dmin or (.62*(w+WW) if not palm else 2.4)):return False
    T.append((x,y,h,w,sp));return True
def wood(p,mix,n,sp=1.):
    x0,y0,x1,y1=p.bounds;c=0
    for _ in range(n*14):
        x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
        if p.contains(Point(x,y)):
            c+=tree(rnd.choice(mix),x,y,dmin=None if sp==1 else sp)
            if c>=n:break
    return c
# one by one, as the pictures show them
for u,v,k,h in((86.,33.,'ficWild',15.5),(80.,42.5,'ficWild',13.),(76.8,31.,'dateY',4.2)):tree(k,*F(u,v),h,force=True)
for u,v in((85.4,-55.5),(76.2,-54.8),(65.8,-52.6),(55.2,-52.2),(45.2,-52.),(35,-51.8),(26.4,-51.6),(6.1,-49.8)):tree('royal',*F(u,v),rnd.uniform(11.5,14),force=True)
for x,y in((-1468.5,-647.6),(-1463.4,-646.4),(-1458,-645.),(-1452.4,-643.6),(-1447.2,-642.3),(-1442,-641.),(-1436.4,-639.7)):tree('royal',x,y,rnd.uniform(9.5,11.5),force=True)
for x,y,k,h in((-1469.8,-634.3,'royal',10.5),(-1485.3,-626.4,'royal',11),(-1459,-634.4,'wash',11.),(-1453,-632.7,'wash',10.5),(-1447,-631,'wash',11.),(-1441,-629.4,'wash',10.4),(-1435,-627.6,'wash',11)):tree(k,x,y,h,force=True)
for x,y,k,h in((-1529,-682,'banyan',14.),(-1521.5,-672,'ficWild',11.),(-1537,-690.5,'ficWild',11.),(-1531,-697,'dateY',4.4),(-1519,-685,'lebbek',11.)):tree(k,x,y,h,force=True)
for q,k,h in((MU(-17.6,-.6),'ficWild',6.6),(MU(17.8,-.4),'ficWild',7.),(MU(-24.,-8.4),'wash',6.2),(MU(29.,-1.6),'ficClip',5.4),(MU(-30,-1.2),'ficClip',5.6),(MU(-34.8,8),'elastica',10.5),(MU(-35.2,20),'ficWild',10),(MU(35.5,38.),'date',12)):tree(k,*q,h,force=True)
for x,y,k,h in((-1686,-645,'banyan',13.),(-1674,-646.5,'ficWild',11.),(-1689,-656,'lebbek',10.5)):tree(k,x,y,h)
for x,y,k,h in((-1526,-602,'ficClip',4.6),(-1518,-613,'jaca',7.5),(-1530,-622,'dateY',4.4),(-1506,-603,'royal',10.),(-1521,-628,'ficClip',4.4),(-1509,-612,'ficWild',7.5),(-1534.8,-600,'date',10.5)):tree(k,x,y,h)
for x,y in((-1738,-739),(-1732,-742),(-1722,-740),(-1720,-750),(-1734,-756),(-1724,-760)):tree(rnd.choice(['royal','royal','date','jaca']),x,y)
for x,y,k in((-1697,-752,'ficWild'),(-1696,-765,'flame'),(-1690,-768,'ficWild'),(-1680,-773,'ficWild')):tree(k,x,y)
n=[wood(WOODS[0],['ficWild','ficWild','lebbek','banyan','elastica'],26),wood(WOODS[1],['ficWild','euc','casu','lebbek','ficWild'],15),wood(WOODS[2],['date','wash','ficWild','dateY','royal','ficWild','elastica'],22,3.6),wood(WOODS[3],['ficWild','lebbek','ficWild','elastica','date'],16),wood(WOODS[4],['ficWild','flame','ficPar'],14)]
# along the lanes: young ficus beside the long offices, thin rows in the car park, a few round the western lawns
for y in np.arange(-652,-728,-8.2):tree('ficWild',-1711.2+(y+690)*-.045,y,rnd.uniform(6,8),force=True)
CP=CAR.intersection(Z).buffer(-3)
for x in np.arange(-1872,-1766,15.5):
    for y in np.arange(-655,-850,-15.2):
        X,Y=x+rnd.uniform(-1.5,1.5),y+rnd.uniform(-1,1);q=Point(X,Y)
        if CP.contains(q) and rnd.random()<.72:tree(rnd.choice(['ficPar','ficWild','ficPar','flame']),X,Y,rnd.uniform(5.5,8.5),force=True)
for x,y,k in((-1850,-603,'date'),(-1840,-606,'date'),(-1853,-632,'ficWild'),(-1812,-634,'flame'),(-1806,-620,'royal'),(-1752,-632,'ficWild'),(-1748,-637,'royal'),(-1829,-613,'jaca'),(-1857,-615,'royal')):tree(k,x,y)
E2=Z.buffer(-4).exterior
for d in np.arange(0,E2.length,11.):   # the western and southern edge
    q=E2.interpolate(d)
    if q.x<-1770 and rnd.random()<.8 or q.y<-770 and q.x>-1770 and rnd.random()<.45:tree(rnd.choice(['ficWild','ficPar','lebbek','date','euc']),q.x,q.y)
lawnS=LAWNS[8][0]
for u in np.arange(-12,118,19.):tree(rnd.choice(['ficWild','lebbek','date']),*F(u,-68.4+(u<20)*0),rnd.uniform(8,11))
# ---- hedges, clipped balls, flower beds; kinds as in trees.js: 0 hedge 1 ball 2 oleander 3 bougainvillea 5 bed
clear=unary_union([SOL.buffer(.5),ROAD.buffer(.7),P16.buffer(.1)]);shapely.prepare(clear)
def hedge(l,over=False):
    l=LineString(l) if not hasattr(l,'geom_type') else l
    l=l.simplify(.3).difference(clear if not over else SOL.buffer(.3))
    for g in (l.geoms if hasattr(l,'geoms') else [l]):
        c=list(g.coords)
        for a,b in zip(c,c[1:]):
            L=math.dist(a,b)
            if L<1.:continue
            k=max(1,round(L/6.5))
            for j in range(k):p=[a[i]+(b[i]-a[i])*(j+(.02 if j else 0))/k for i in(0,1)]+[a[i]+(b[i]-a[i])*(j+1)/k for i in(0,1)];LOW.extend([0,*[round(v*10) for v in p]])
def low(k,x,y,a=None,over=False):
    q=Point(x,y)
    if not over and clear.contains(q) or SOL.contains(q):return
    LOW.extend([k,round(x*10),round(y*10),round((a if a is not None else rnd.random()*6.28)*1000)])
for i in range(40):   # round the fountain, two crescents
    a=i/40*2*math.pi+.08;f=math.atan2(.609,.793)
    if abs(math.sin(a-f))<.26:continue
    for r,k in((6.9,(5,5,5,1)[i%4]),(8.2,5)):low(k if k!=1 or i%2 else 5,FC[0]+r*math.cos(a),FC[1]+r*math.sin(a),over=True)
for i in(1,2):q=LAWNS[i][0].buffer(-.7);hedge(q.exterior);c=q.centroid;low(1,c.x,c.y)
hedge(LAWNS[3][0].buffer(-.8).exterior.intersection(box(-1600,-672,-1490,-640)))
for d in np.arange(2,W(767952843).exterior.length,5.4):q=LAWNS[3][0].buffer(-1.9).exterior.interpolate(d);low(rnd.choice([5,5,2,1]),q.x,q.y)
hedge(LAWNS[4][0].buffer(-.8).exterior.intersection(FB(84,95,20,40)));[low(5,*F(u,v)) for u,v in((89.6,25.5),(88.5,31),(87.2,34),(84,38),(77,26),(77.5,37))]
hedge(LAWNS[-1][0].buffer(-.7).exterior.intersection(lib.buffer(4.7).difference(lib.buffer(2.7))));hedge(LAWNS[-2][0].buffer(-.6).exterior.intersection(pal.buffer(5).difference(pal.buffer(3.2))))
S=Z.buffer(-2.3).exterior.intersection(FB(-75,235,-110,-55))
hedge(S)
hedge([(-1790.6,-616),(-1795.5,-638.8)]);hedge([(-1786.4,-616),(-1791.,-638)]) if False else None
for u0,u1 in((-31,-14.4),(14.4,31)):
    for i in range(9):u=u0+(u1-u0)*(i+.5)/9;low((2,1,5,3,1,2,5,1,3)[i],*MU(u,-5.0),over=True);low((5,1,2)[i%3],*MU(u,-7.3),over=True)
for u in(-21.5,21.5,27.5):item(CYC,*MU(u,-1.2),u,1.)
for x,y in((-1532,-636),(-1514,-633.4),(-1501.5,-624),(-1537,-634)):low(1,x,y)
for x,y in((F(76.5,-23)),(F(90.5,-39.3)),(F(97.4,-23.6)),(F(87.6,24.6))):item(CYC,x,y,x,1.1)
for i in range(26):   # shrubs in the museum garden and round the pavilion
    x,y=rnd.uniform(-1537,-1501),rnd.uniform(-634,-596);q=Point(x,y)
    if W(767952839).buffer(-1.4).contains(q) and all(math.hypot(x-t[0],y-t[1])>1.8 for t in T):low(rnd.choice([1,1,2,5,3]),x,y)
for p in(WOODS[2],WOODS[1]):
    x0,y0,x1,y1=p.bounds
    for i in range(46):
        x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
        if p.buffer(-1).contains(Point(x,y)):low(rnd.choice([2,2,3,1]),x,y)
for q in(LAWNS[6][0],LAWNS[7][0]):
    r=q.buffer(-1.);hedge(r.exterior)
    for i in range(10):c=r.buffer(-2).exterior.interpolate(rnd.random(),normalized=True);low(rnd.choice([1,5,3]),c.x,c.y)
# ---- write back
PL['PAVED']=[[round(v*10) for p in list(orient(q,1).exterior.coords)[:-1] for v in p] for q in (max(polys(AV.union(PLAZA).union(Point(RC).buffer(11)).union(WALKS).buffer(1.5).buffer(0)),key=lambda g:g.area).simplify(.5),Z.intersection(box(-1713,-900,-1380,-500)).simplify(.5))];PL['G']=G+New;PL['ITEMS']=IT;PL['TR']=TR0+[(x,y,h,1 if sp in(11,12,13,14) else 0) for x,y,h,w,sp in T];pickle.dump(PL,open(H+'work/plan.pkl','wb'))
b64=lambda a:base64.b64encode(a.tobytes()).decode();T.sort();P=np.array([[round(t[0]*10),round(t[1]*10)] for t in T],'<i4');Q=np.array([[min(255,round(t[2]*10)),min(255,round(t[3]*20)),t[4],rnd.randrange(256),0] for t in T],np.uint8)
z=orient(Z,1);json.dump(dict(z=[round(v*10) for p in list(z.exterior.coords)[:-1] for v in p],n=len(T),p=b64(P),q=b64(Q),l=b64(np.array(LOW,'<i4'))),open(H+'site/gz_trees.json','w'),separators=(',',':'))
import collections;print('patches',len(New),'trees',len(T),'woods',n,collections.Counter(t[4] for t in T),'low numbers',len(LOW),'items in the grounds',sum(Z.contains(Point(t[1],t[2])) for t in IT))
print('solids on roads m2',round(SOL.intersection(ROAD).intersection(Z.buffer(5)).area,1),[(round(q.centroid.x),round(q.centroid.y),round(q.area,1)) for q in polys(SOL.intersection(ROAD).intersection(Z.buffer(5)))])
