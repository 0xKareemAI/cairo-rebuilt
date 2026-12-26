# Gives every tree in the city a kind, place and size, plants pavements and medians, and lays hedges, shrubs, beds and climbers.
# Input: tree points, lawns, roads, bridges and buildings already in site/*.json (map data (c) OpenStreetMap contributors, ODbL).
# How common each kind is follows a published street survey (see refs/trees.md). Writes site/trees.json. Run: python3 build_trees.py
import json,math,random,glob,base64,collections,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
import shapely
S='site/';rnd=random.Random(3)
h01=lambda *a:(lambda v:v-math.floor(v))(math.sin(sum(x*k for x,k in zip(a,(127.1,311.7,74.7,51.3))))*43758.5453)
D={k:{r[0]:r[1:] for r in json.load(open(S+f+'.json'))} for k,f in(('c','layers'),('g','giza_layers'),('f','fill_layers'))}
P=lambda c:Polygon([(c[i]/10,c[i+1]/10) for i in range(0,len(c)-1,2)]).buffer(0)
def tris(l):
    xy,ix=l;xy=np.asarray(xy,float).reshape(-1,2)/10;t=xy[np.asarray(ix).reshape(-1,3)];p=shapely.polygons(t);return p[shapely.area(p)>.01]
# ---- streets
ST=[]
for k,f in(('c','streets'),('g','giza_streets'),('f','fill_streets')):
    for r in json.load(open(S+f+'.json')):
        c,wd,ow,br,p=r[:5];wk=r[5] if len(r)>5 else 0;n=3 if br else 2;l=[(p[i]/10,p[i+1]/10) for i in range(0,len(p)-n+1,n)]
        if len(l)>1:ST.append(dict(c=c,w=wd/10,br=br,p=l,wk=wk,k=k,g=LineString(l)))
print('streets',len(ST))
flatS=[s for s in ST if not s['br'] and s['g'].length>1]
RG=[s['g'].buffer((s['w']/2 if s['c'] else min(s['w']/2,1.3)),cap_style=2) for s in flatS];RT=STRtree(RG);RC=np.array([s['c'] for s in flatS])
LG=[s['g'] for s in flatS];LT=STRtree(LG)
paint=[t for k in('major','minor') for t in tris(D['c'][k])];PT=STRtree(paint)
def bl(r):
    c=np.cumsum(np.array(r[5:]).reshape(-1,7),0)/100;return [(q[0],q[1]) for q in c]
decks=[LineString(bl(r)).buffer(r[1]/200+.4,cap_style=2) for d in D.values() for r in (d['bridges'][0].get('s') or []) if len(r)>=19]
decks+=[s['g'].buffer(s['w']/2+1.6,cap_style=2) for s in ST if s['br']];DT=STRtree(decks)
# ---- buildings and monuments
BP=[]
for f in('buildings','giza_buildings'):
    for b in json.load(open(S+f+'.json')):BP.append(P(b[4][0]))
for f in sorted(glob.glob(S+'fill_b*.json')):
    v=json.load(open(f))['v'];i=0
    while i<len(v):
        R=v[i+4];i+=5
        for r in range(R):
            k=v[i];i+=1;p=[];x=y=0
            for _ in range(k):x+=v[i];y+=v[i+1];p+=[x,y];i+=2
            if r==0 and k>2:BP.append(P(p))
for h,rs in json.load(open(S+'lm_solid.json')):BP+=[P(r) for r in rs if len(r)>=6]
BP=[p for p in BP if not p.is_empty];BT=STRtree(BP);print('buildings',len(BP))
GT={k:tris(d['green']) for k,d in D.items()};FT=tris(D['f']['field']);FTR=STRtree(FT)
NW=[t for d in D.values() for t in tris(d['nile'])];NT=STRtree(NW)
land=[P(c) for d in D.values() for c in d['bank'][0] if len(c)>=8];LD=STRtree(land)
side=STRtree(tris(D['c']['side']))
dist=lambda tr,g,p,cap:min((g[i].distance(p) for i in tr.query(p.buffer(cap))),default=cap)
inside=lambda tr,p:len(tr.query(p,predicate='intersects'))>0
inwater=lambda p:inside(NT,p) and not inside(LD,p)
def road(p):
    """deepest overlap with a carriageway, and which one"""
    b=0;w=None
    for i in RT.query(p,predicate='intersects'):
        s=flatS[i];q=(s['w']/2 if s['c'] else min(s['w']/2,1.3))-LG[i].distance(p)+.45
        if q>b:b=q;w=i
    return b,w
# ---- lawns as whole shapes, without the streets and houses that lie over them
def clean(G):
    out=[]
    for g in (G.geoms if G.geom_type=='MultiPolygon' else [G]):
        if g.area<12:continue
        cut=[RG[i].buffer(.55) for i in RT.query(g)]+[BP[i].buffer(.35) for i in BT.query(g)]+[decks[i] for i in DT.query(g)]
        q=g.difference(unary_union(cut)) if cut else g
        for u in getattr(q,'geoms',[q]):
            if u.geom_type=='Polygon' and u.area>12:out.append(u.simplify(.15))
    return out
GP={k:clean(unary_union(list(t)).buffer(.05,join_style=2)) for k,t in GT.items()};ALLG=[g for v in GP.values() for g in v];AG=STRtree(ALLG);print('lawns',{k:len(v) for k,v in GP.items()})
thin=[g.area/max(1,g.length/2) for g in ALLG]
# ---- where are we
Z=[('zam',-1900,1230,720,900),('gez',-1720,-300,520,1250),('gc',-867,-1333,430,480),('dt',40,330,760,1010),('dok',-2900,-900,1050,2300),('moh',-3900,900,1300,1500),('man',-1250,-2700,520,1100),('maa',1540,-9900,1900,1900),('isl',2000,-100,800,1500)]
def zone(x,y):
    for n,cx,cy,rx,ry in Z:
        if ((x-cx)/rx)**2+((y-cy)/ry)**2<1:return n
    return 'giza' if x<-9300 else 'inf'
N='ficClip ficPar ficWild ficHack banyan elastica flame jaca lebbek casu euc date dateY royal wash tama sap bare'.split();I={n:i for i,n in enumerate(N)}
SZ=dict(zip(N,[(.393,1.01),(.618,1.11),(.592,1.15),(.343,1.08),(.881,1.19),(.471,1.09),(.889,.95),(.575,1.15),(.712,1.09),(.324,1.05),(.456,1.11),(.298,1.10),(.583,.776),(.292,.975),(.203,1.08),(.688,1.08),(.311,1.04),(.449,1.01)]))
# height range of the finished tree in metres; canopy half-width as a share of the drawn one
HT=dict(ficClip=(4.6,7.2),ficPar=(6.2,8.8),ficWild=(7.5,12.5),ficHack=(4.6,6.6),banyan=(12.5,17.5),elastica=(8.5,13.5),flame=(6.2,9.0),jaca=(7,10.5),lebbek=(8.5,12.5),casu=(12,19),euc=(13,21),date=(8.5,16.5),dateY=(3.4,5.6),royal=(12,19),wash=(9,18),tama=(3.6,6),sap=(2.7,3.7),bare=(5,8.5))
MIX=dict(
 corniche=dict(ficClip=22,ficPar=16,ficWild=15,date=12,wash=9,flame=9,casu=8,royal=4,euc=2,dateY=3,elastica=2,lebbek=3),
 garden=dict(ficWild=15,banyan=3.5,elastica=7,flame=13,jaca=9,lebbek=8,casu=7,euc=8,date=8,royal=8,wash=6,dateY=5,ficClip=5,tama=2,bare=1.2),
 street=dict(ficClip=30,ficPar=9,ficWild=18,ficHack=9,flame=13,elastica=7,lebbek=7,date=4,wash=4,euc=2.5,jaca=3,sap=6,bare=1.2),
 median=dict(ficClip=30,ficPar=9,date=17,wash=15,royal=9,flame=10,ficWild=5,sap=6,dateY=3,ficHack=3),
 yard=dict(ficWild=22,flame=12,elastica=16,date=14,ficClip=8,lebbek=10,euc=4,wash=5,dateY=5,jaca=4),
 farm=dict(date=52,dateY=16,casu=11,euc=8,ficWild=7,tama=4,lebbek=2,bare=1.5),
 desert=dict(tama=34,date=28,casu=16,euc=9,wash=8,dateY=6,bare=2),
 informal=dict(ficWild=25,ficHack=14,ficClip=24,date=9,lebbek=11,sap=10,flame=5,bare=4))
def pick(m,u):
    t=sum(m.values())*u
    for k,v in m.items():
        t-=v
        if t<=0:return k
    return k
COH=dict(corniche=(70,.80),garden=(38,.45),street=(85,.74),median=(110,.90),yard=(30,.2),farm=(60,.55),desert=(60,.6),informal=(80,.4))
def context(x,y,p):
    z=zone(x,y);w=dist(NT,NW,p,60) if not inwater(p) else 0;gi=[i for i in AG.query(p,predicate='intersects')];rd=dist(LT,LG,p,30)
    if z=='giza':return 'desert' if x<-9900 else 'farm',z,w,gi
    if inside(FTR,p):return 'farm',z,w,gi
    if w<38:return 'corniche',z,w,gi
    if gi:
        i=gi[0]
        if thin[i]<9 and rd<16:return 'median',z,w,gi
        if ALLG[i].area>700:return 'garden',z,w,gi
    if x<-7600 and rd>25:return 'farm',z,w,gi
    if rd>19 and dist(BT,BP,p,8)<8:return 'yard',z,w,gi
    return ('informal' if z in('inf','isl') and not gi else 'street'),z,w,gi
# ---- lamp posts as life.js puts them, so crowns keep clear of the lamp heads
lampP=[]
for s in flatS:
    if not(s['c']==2 or s['wk'] and s['c']):continue
    g=s['g'];L=g.length;t=8;st=32 if s['c']==2 else 26
    while t<L:
        a=g.interpolate(t);b=g.interpolate(min(L,t+.5));d=math.hypot(b.x-a.x,b.y-a.y) or 1;ux,uy=(b.x-a.x)/d,(b.y-a.y)/d
        for sd in(1,-1):o=sd*(s['w']/2+.45);X,Y=a.x-uy*o,a.y+ux*o;lampP.append((X,Y,X+uy*sd*1.5,Y-ux*sd*1.5))
        t+=st
LPT=STRtree([Point(q[2],q[3]) for q in lampP]);LPB=STRtree([Point(q[0],q[1]) for q in lampP]);print('lamp spots',len(lampP))
KEEP=[(-212,-133,46),(-1041,-554,26),(-1417,-621,26)]          # Talaat Harb square and the four lions: others are working there
class Grid:
    def __init__(s,c):s.c=c;s.g=collections.defaultdict(list)
    def add(s,x,y,r):s.g[int(x//s.c),int(y//s.c)].append((x,y,r))
    def near(s,x,y,r):
        k=int(r//s.c)+1;i,j=int(x//s.c),int(y//s.c);return any((a-x)**2+(b-y)**2<max(r,q)**2 for u in range(i-k,i+k+1) for v in range(j-k,j+k+1) for a,b,q in s.g.get((u,v),()))
TG=Grid(12);stat=collections.Counter();why=collections.Counter()
def finish(x,y,h0,ctx,z,gi,new=False,ang=0.,pit=False,cap=99):
    p=Point(x,y);db=dist(BT,BP,p,9)
    if db<.85:why['wall']+=1;return None
    c,q=COH[ctx];cx,cy=math.floor(x/c),math.floor(y/c);co=h01(cx,cy,len(ctx));u=co if h01(x,y,1)<q else h01(x,y,2);m=dict(MIX[ctx])
    if z in('gez','zam','gc'):m['banyan']=m.get('banyan',0)+(2 if ctx!='street' else .5);m['royal']=m.get('royal',0)+4
    k=pick(m,u);big=h01(x,y,5)*.6+h01(cx,cy,9)*.4;lo,hi=HT[k];h=lo+(hi-lo)*(.55*big+.45*min(1,max(0,(h0-3)/8)))
    r=SZ[k][0]*h/SZ[k][1]
    # not enough room for the crown: something slimmer, or cut back harder
    room=min(db+.45,cap)
    if k=='banyan' and (db<6 or dist(LT,LG,p,9)<8):k='ficWild';h=8+3*big;r=SZ[k][0]*h/SZ[k][1]
    if r*.62>room:
        for a in(['wash'] if h>11 and h01(x,y,8)<.5 else [])+['ficClip','ficHack','sap']:
            lo,hi=HT[a];h2=lo+(hi-lo)*.3*big;r2=SZ[a][0]*h2/SZ[a][1]
            if r2*.62<=room:k,h,r=a,h2,r2;break
        else:why['tight']+=1;return None
    r=min(r,max(room,r*.62))*(1 if k in('date','royal','wash','dateY') else .92+.16*h01(x,y,6))
    # keep the crown under or clear of a lamp head
    q2=LPT.query_nearest(p) if len(lampP) else []
    if len(q2):
        l=lampP[q2[0]];dl=math.hypot(l[2]-x,l[3]-y)
        if dl<r+.35 and not(k in('date','royal','wash') and h>11.5):
            if dl>2.1:r=min(r,dl-.35);k=k if r>.6*SZ[k][0]*h/SZ[k][1] else 'ficClip'
            if dl<=2.1 or k=='ficClip':k='ficClip';h=min(h,4.9);r=min(SZ[k][0]*h/SZ[k][1],max(1.2,dl-.2),room)
    r=max(.9,min(r,room if k not in('date','royal','wash') else r))
    white=k in('ficClip','ficPar','ficWild','ficHack','flame','euc','lebbek','elastica') and ctx in('corniche','street','median','garden') and h01(math.floor(x/160),math.floor(y/160),4)<(.62 if ctx!='garden' else .3)
    stat[ctx+' '+k]+=1;TG.add(x,y,1.2);fl=int(white)|(2 if pit else 0)|(int(round((ang%(math.pi/2))/(math.pi/2)*32))%32<<3)
    return [round(x*10),round(y*10),max(20,min(255,round(h*10))),max(8,min(255,round(r*20))),I[k],int(h01(x,y,3)*256),fl]
sel={}
niles=json.load(open(S+'nile.json'))['trees']
for k in D:
    t=D[k]['trees0'][0];n0=len(t)//3;t=list(t)+(niles if k=='c' else []);out=[];moved=0
    for i in range(0,len(t),3):
        x,y,h=t[i]/10,t[i+1]/10,t[i+2]/10;p=Point(x,y);nl=i//3>=n0;ok=False
        for tr in range(5):
            r,w=road(p);b=dist(BT,BP,p,2.2);dk=inside(DT,p)
            if r<=0 and b>=.9 and not dk and not(inside(PT,p)):ok=True;break
            if dk:break
            if r>0:g=LG[w];q=g.interpolate(g.project(p));dx,dy=p.x-q.x,p.y-q.y;d=math.hypot(dx,dy) or 1;dx,dy=(dx/d,dy/d) if d>.05 else (0,1);p=Point(p.x+dx*(r+.25),p.y+dy*(r+.25))
            elif b<.9:
                j=min(BT.query(p.buffer(2.2)),key=lambda j:BP[j].distance(p));q=shapely.shortest_line(BP[j].exterior,p);a,c=q.coords[0],q.coords[-1];d=math.hypot(c[0]-a[0],c[1]-a[1])
                if BP[j].contains(p) or d<.01:break
                p=Point(p.x+(c[0]-a[0])/d*(1.0-b),p.y+(c[1]-a[1])/d*(1.0-b))
            else:
                a=h01(p.x,p.y)*6.283;p=Point(p.x+math.cos(a)*1.2,p.y+math.sin(a)*1.2)
        if not ok or p.distance(Point(x,y))>5:why['road, bridge or house']+=1;continue
        if inwater(p):why['water']+=1;continue
        if p.distance(Point(x,y))>.05:moved+=1
        if TG.near(p.x,p.y,1.4):why['double']+=1;continue
        ctx,z,w,gi=context(p.x,p.y,p);pit=False;ang=0
        if not gi and ctx in('street','corniche','informal') and dist(BT,BP,p,1.5)>=1.4:
            j=LT.query_nearest(p);g=LG[j[0]];s=flatS[j[0]];d=g.distance(p)
            if s['c'] and d-s['w']/2<2.6 and d-s['w']/2>.75:pit=True;q=g.project(p);a=g.interpolate(max(0,q-.5));b=g.interpolate(q+.5);ang=math.atan2(b.y-a.y,b.x-a.x)
        o=finish(p.x,p.y,h,'corniche' if nl else ctx,z,gi,ang=ang,pit=pit)
        if o:out.append(o)
    sel[k]=out;print(k,'kept',len(out),'of',len(t)//3,'moved',moved)
# ---- new trees on pavements: kerb side, where there is width for one
DEN=dict(zam=(9,.62),gez=(10,.5),gc=(9,.70),dok=(10,.42),moh=(10,.40),man=(11,.32),maa=(9.5,.62),dt=(13,.30),isl=(16,.05),giza=(18,.03),inf=(15,.10))
new=0;pl=0
for si,s in enumerate(flatS):
    g=s['g'];L=g.length
    if s['c'] not in(1,2) or L<22 or s['w']<4.8:continue
    m=g.interpolate(L/2);z=zone(m.x,m.y);step,pr=DEN[z]
    if z in('inf','giza','isl') and s['w']<8:continue
    pr*=.45+1.1*h01(si,2);
    for sd in(1,-1):
        if h01(si,sd)<.22:continue
        t=7+4*h01(si,sd,3)
        while t<L-7:
            t0=t;t+=step*(.85+.35*h01(si,t,sd))
            if h01(si,round(t0*10),sd)>pr:continue
            a=g.interpolate(t0);b=g.interpolate(t0+.5);d=math.hypot(b.x-a.x,b.y-a.y) or 1;ux,uy=(b.x-a.x)/d,(b.y-a.y)/d;o=sd*(s['w']/2+.95);x,y=a.x-uy*o,a.y+ux*o;p=Point(x,y)
            if any((x-c)**2+(y-e)**2<q*q for c,e,q in KEEP) or inside(PT,p) or TG.near(x,y,6.2):continue
            if s['k']=='c' and not len(side.query(p,predicate='intersects')):continue
            if any(LG[i].distance(p)<flatS[i]['w']/2+(2.6 if flatS[i]['c'] else .3) for i in RT.query(p.buffer(3)) if i!=si):continue
            if dist(BT,BP,p,3)<1.75 or inside(DT,p) or dist(DT,decks,p,5)<4 or inwater(p) or not inside(LD,p):continue
            j=LPB.query_nearest(p)
            if len(j) and math.hypot(lampP[j[0]][0]-x,lampP[j[0]][1]-y)<3.4:continue
            ctx,z2,w,gi=context(x,y,p)
            if gi:continue
            if h01(x,y,11)<(.10 if z in('dt','zam','gc','moh','maa') else .02):
                sel[s['k']].append([round(x*10),round(y*10),9,int((math.atan2(uy,ux)%math.pi)/math.pi*255),99,int(h01(x,y,3)*256),0]);TG.add(x,y,1.5);pl+=1;continue
            q=finish(x,y,3+7*h01(x,y,12),ctx if ctx in('corniche','street','informal') else 'street',z,gi,new=True,ang=math.atan2(uy,ux),pit=True)
            if q:sel[s['k']].append(q);new+=1
print('new pavement trees',new,'planters',pl,dict(why))
# ---- hedges, shrubs, beds, climbers
LOW={k:[] for k in D};cnt=collections.Counter()
KIND=dict(hedge=0,ball=1,oleander=2,boug=3,climb=4,bed=5,reeds=8)
def put(k,kind,x,y,a):LOW[k]+=[KIND[kind],round(x*10),round(y*10),round(a*1000)];cnt[kind]+=1
free=lambda x,y,r:not TG.near(x,y,r)
for k in GP:
    for gi,g in enumerate(GP[k]):
        c=g.representative_point();x0,y0=c.x,c.y;z=zone(x0,y0);u=h01(x0,y0,21);far=z in('inf','giza') and not(-9300<x0 and abs(y0+4000)<9000)
        if g.area<45 or far:continue
        t=g.area/max(1,g.length/2);inn=g.buffer(-.75)
        if inn.is_empty:continue
        if u<(.62 if z not in('inf','giza') else .30) and g.area<90000:
            for r in [q for q in getattr(inn,'geoms',[inn])]:
                e=list(r.exterior.simplify(.35).coords);run=0
                for a,b in zip(e,e[1:]):
                    l=math.dist(a,b);n=max(1,round(l/9));
                    if l<2.4:continue
                    for j in range(n):
                        if h01(a[0]+j,b[1],22)<.20:continue
                        s0,s1=(j+(.12 if n>1 else .03))/n,(j+(.92 if n>1 else .97))/n;A=(a[0]+(b[0]-a[0])*s0,a[1]+(b[1]-a[1])*s0);B=(a[0]+(b[0]-a[0])*s1,a[1]+(b[1]-a[1])*s1)
                        ls=LineString([A,B])
                        if ls.length<1.2 or any(True for q in TG.g.get((int(A[0]//12),int(A[1]//12)),()) if ls.distance(Point(q[0],q[1]))<.55):continue
                        LOW[k]+=[0,*[round(v*10) for v in(*A,*B)]];cnt['hedge']+=1
        deep=g.buffer(-1.7);n=min(260,int(g.area/(70 if z not in('inf','giza') else 190)))
        if deep.is_empty or not n:continue
        bx=deep.bounds;f=random.Random(int(abs(x0*7+y0*13)));mx=[('ball',34),('oleander',28),('boug',12),('bed',26)] if h01(x0,y0,23)<.5 else [('ball',52),('bed',30),('oleander',12),('boug',6)];pre=shapely.prepared.prep(deep)
        for _ in range(n*3):
            if n<=0:break
            x,y=f.uniform(bx[0],bx[2]),f.uniform(bx[1],bx[3])
            if not pre.contains(Point(x,y)) or h01(math.floor(x/14),math.floor(y/14),24)<.45:continue
            n-=1
            if not free(x,y,1.3):continue
            put(k,pick(dict(mx),h01(math.floor(x/11),math.floor(y/11),25) if f.random()<.7 else f.random()),x,y,f.random()*6.28)
# climbers on walls that look onto a lawn or a yard, away from shop fronts
for bi,b in enumerate(BP):
    if b.area<60:continue
    q=AG.query(b.buffer(1.6))
    if not len(q):continue
    c=list(b.exterior.coords);ccw=b.exterior.is_ccw
    for i,(p0,p1) in enumerate(zip(c,c[1:])):
        l=math.dist(p0,p1)
        if l<4.5 or h01(p0[0],p0[1],31)>.34:continue
        nx,ny=(p1[1]-p0[1])/l,-(p1[0]-p0[0])/l
        if not ccw:nx,ny=-nx,-ny
        t=.3+.4*h01(p1[0],p0[1],32);x,y=p0[0]+(p1[0]-p0[0])*t+nx*.04,p0[1]+(p1[1]-p0[1])*t+ny*.04;o=Point(x+nx*1.3,y+ny*1.3)
        if not any(ALLG[j].contains(o) for j in q) or dist(LT,LG,o,12)<11 or inside(BT,o):continue
        k='c' if x>-2300 and -2400<y<3300 else 'f';put(k,'climb',x,y,math.atan2(nx,-ny))
# bougainvillea spilling along the river terraces, reeds along field edges
for i,g in enumerate(ALLG):
    c=g.representative_point()
    if dist(NT,NW,c,40)<34 and -2600<c.x<2200:
        r=g.buffer(-1.1)
        for q in getattr(r,'geoms',[r]):
            if q.is_empty:continue
            L=q.exterior.length;t=3
            while t<L:
                p=q.exterior.interpolate(t);t+=5+9*h01(t,i)
                if h01(p.x,p.y,41)<.34 and free(p.x,p.y,1.4):put('c','boug' if h01(p.x,p.y,42)<.6 else 'oleander',p.x,p.y,h01(t,i,2)*6)
if len(FT):
    fu=unary_union(list(FT)).buffer(.5)
    for g in getattr(fu,'geoms',[fu]):
        L=g.exterior.length;t=6
        while t<L:
            p=g.exterior.interpolate(t);t+=16+40*h01(t,3)
            if h01(p.x,p.y,43)<.30 and road(p)[0]<=0 and not inside(BT,p.buffer(1)) and not inwater(p) and free(p.x,p.y,1.4):put('f','reeds',p.x,p.y,h01(t,5)*6)
b64=lambda a:base64.b64encode(a.tobytes()).decode()
out={}
for k in D:
    a=sorted([r for r in sel[k] if road(Point(r[0]/10,r[1]/10))[0]<=.45],key=lambda r:(r[0]//4000,r[1]//4000,r[0]));q=np.array(a,np.int64);out[k]=dict(n=len(a),p=b64(q[:,:2].astype('<i4')),q=b64(q[:,2:].astype(np.uint8)),l=b64(np.array(LOW[k],'<i4')))
json.dump(out,open(S+'trees.json','w'),separators=(',',':'))
print('low',dict(cnt));tot=collections.Counter()
for k,v in stat.items():tot[k.split()[1]]+=v
print('kinds',dict(tot.most_common()));cx=collections.defaultdict(dict)
for k,v in stat.items():a,b=k.split();cx[a][b]=v
for a,b in cx.items():print(a,sum(b.values()),sorted(b.items(),key=lambda t:-t[1])[:9])
import os;print('trees.json KB',os.path.getsize(S+'trees.json')//1024)
