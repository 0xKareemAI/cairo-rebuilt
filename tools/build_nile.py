# Works out everything along the river once: bank types, stairs, docks, moored boats, sailing loops, trees, lamps, benches.
# Map data (c) OpenStreetMap contributors, ODbL. Writes site/nile.json. Run: python3 build_nile.py
import json,math,random,glob,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box,LinearRing,MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely import affinity
S='site/';rnd=random.Random(7)
X0,X1,Y0,Y1=-2900,1700,-9422,1663;B=box(X0,Y0,X1,Y1)
D={f:{r[0]:r[1:] for r in json.load(open(S+f+'.json'))} for f in('layers','giza_layers','fill_layers')}
P=lambda c:Polygon([(c[i]/10,c[i+1]/10) for i in range(0,len(c)-1,2)]).buffer(0)
def tris(l):
    xy,ix=l;o=[]
    for k in range(0,len(ix),3):
        p=Polygon([(xy[2*i]/10,xy[2*i+1]/10) for i in ix[k:k+3]])
        if p.is_valid and p.area>.01:o.append(p)
    return o
nile=unary_union([t for f in D for t in tris(D[f]['nile']) if t.intersects(B)]).buffer(.3,join_style=2).buffer(-.3,join_style=2)
land=unary_union([P(c) for f in D for c in D[f]['bank'][0] if len(c)>=8]).buffer(.3,join_style=2).buffer(-.3,join_style=2).intersection(B)
W=nile.difference(land);W=orient(max(W.geoms,key=lambda g:g.area) if W.geom_type!='Polygon' else W,1)
near=prep(W.buffer(60).simplify(3))
def layer(k):
    o=[]
    for f in D:
        if k in D[f]:
            for t in tris(D[f][k]):
                x,y=t.centroid.coords[0]
                if X0<x<X1 and near.intersects(t):o.append(t)
    return o
roads=layer('major')+layer('minor')
# streets of the outer parts come as centre lines
for f in('giza_streets','fill_streets','streets'):
    for r in json.load(open(S+f+'.json')):
        c,wd,ow,b,p=r[:5]
        if b:continue
        l=[(p[i]/10,p[i+1]/10) for i in range(0,len(p)-1,2)]
        if len(l)>1 and not(max(q[0] for q in l)<X0 or min(q[0] for q in l)>400):
            g=LineString(l)
            if near.intersects(g):roads.append(g.buffer(max(1.5,wd/20) if c>0 else 1.2,cap_style=2))
RT=STRtree(roads)
BP=[]
def addB(r):
    p=P(r)
    if not p.is_empty and near.intersects(p):BP.append(p)
for f in('buildings','giza_buildings'):
    for b in json.load(open(S+f+'.json')):addB(b[4][0])
for f in sorted(glob.glob(S+'fill_b*.json')):
    d=json.load(open(f));v=d['v'];i=0
    while i<len(v):
        R=v[i+4];i+=5
        for r in range(R):
            k=v[i];i+=1;p=[];x=y=0
            for _ in range(k):x+=v[i];y+=v[i+1];p+=[x,y];i+=2
            if r==0:addB(p)
wetB=[p for p in BP if p.intersection(W).area/p.area>.8 and p.area>50];BP=[p for p in BP if p not in wetB]
BT=STRtree(BP);print('buildings near',len(BP),'in water',[tuple(round(c) for c in p.centroid.coords[0]) for p in wetB])
# bridges: decks and the piers the site draws under them
decks=[];piers=[];deckL=[]
def oldbr(b):      # the bridges row now holds finished decks and piers (build_bridges.py): turn them back into centre lines and boxes
    if isinstance(b,list):return b
    for q in b['p']:
        if q[0] in(1,3):
            x,y,a,hl,hw=q[1]/100,q[2]/100,q[3]/1000,q[7]/100,2. if q[0]==3 else 1.1;c,n=(math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a));g=Polygon([(x+n[0]*hl*i+c[0]*hw*j,y+n[1]*hl*i+c[1]*hw*j) for i,j in((1,1),(1,-1),(-1,-1),(-1,1))])
            if g.intersects(W):piers.append(g)
    o=[]
    for r in b['s']:
        c=[0]*7;l=[];m=0
        for i in range(5,len(r),7):
            c=[u+v for u,v in zip(c,r[i:i+7])];l+=[c[0]/10,c[1]/10,2];m=max(m,c[3]+c[4])
        o.append([m/10,l])
    return o
for f in D:
    for w,p in oldbr(D[f]['bridges'][0]):
        l=[(p[i]/10,p[i+1]/10,p[i+2]/10) for i in range(0,len(p),3)]
        if len(l)<2 or not LineString([q[:2] for q in l]).intersects(W):continue
        w/=10;decks.append(LineString([q[:2] for q in l]).buffer(w/2,cap_style=2));deckL.append((w,l));run=0
        for i in range(1,len(l)):
            run+=15
            if run>28 and l[i][2]>4:
                run=0;a=l[i-1];b=l[min(len(l)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy) or 1;dx/=n;dy/=n
                o=l[i];e=lambda s,t:(o[0]-dy*w/2*s+t*dx,o[1]+dx*w/2*s+t*dy);q=Polygon([e(-.45,-.8),e(.45,-.8),e(.45,.8),e(-.45,.8)])
                if q.intersects(W):piers.append(q)
DK=unary_union(decks);PR=unary_union(piers);print('decks',len(decks),'piers in water',len(piers))
dk6=prep(DK.buffer(5))
O=json.load(open('nile_osm.json'))
walkP=unary_union([P(r) for r in O['walks']])
# ---- the shoreline: water is on the left, so the normal points at the water
NAT,REV,QUAY,WALK=0,1,2,3;TOE=[7.2,5.3,.45,8.2]
chains=[]
def rings():
    yield W.exterior,0
    for r in W.interiors:yield r,1
seam=lambda a,b:(a[1]>1662 and b[1]>1662) or (a[1]<-9421 and b[1]<-9421)
for r,isl in rings():
    c=list(r.coords)[:-1]
    k=[i for i in range(len(c)) if seam(c[i],c[(i+1)%len(c)])];parts=[]
    if k:
        for a,b in zip(k,k[1:]+[k[0]+len(c)]):
            q=[c[j%len(c)] for j in range(a+1,b+1)]
            if len(q)>1:parts.append((q,False))
    else:parts=[(c+[c[0]],True)]
    for q,cl in parts:
        l=LineString(q)
        if l.length<12:continue
        chains.append((list(l.simplify(.12).coords),cl,isl,Polygon(r).area))
major=STRtree([g for g in roads if g.area>0])
def typ(x,y,isl,ar):
    p=Point(x,y)
    if walkP.distance(p)<4 and y>-575:return WALK
    if x<-1590 and x>-1630 and -1440<y<-1405:return QUAY
    if -1700<x and -4660<y<-1470 and x>-1480:return QUAY if ((int(y)//150)%3) else REV     # the narrow Roda channel
    if -1080<x<-960 and 190<y<360:return QUAY                                          # the river-bus landing at Maspero
    if y<-4950 and isl:return NAT
    if y<-4700 and x<-1880 and y>-9422:return NAT
    if y<-5800 and x>-1100 and isl==0 and x<-800 and W.exterior.distance(p)<1 and roads[major.nearest(p)].distance(p)>70:return NAT
    return REV
C=[]
for co,cl,isl,ar in chains:
    pts=[co[0]]
    for a,b in zip(co,co[1:]):
        L=math.dist(a,b);step=4.2 if a[1]>-4700 else 6.5;n=max(1,math.ceil(L/step))
        for i in range(1,n+1):
            q=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)
            if math.dist(q,pts[-1])>.6:pts.append(q)
    if cl and math.dist(pts[0],pts[-1])<.7:pts[-1]=pts[0]
    A=np.array(pts);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(A,axis=0).T))]);L=s[-1]
    def at(t,A=A,s=s,L=L,cl=cl):
        t=t%L if cl else np.clip(t,0,L);return np.array([np.interp(t,s,A[:,0]),np.interp(t,s,A[:,1])]).T
    h=6. if L>100 else 2.;d=at(s+h)-at(s-h)
    if cl:d=at((s+h)%L)-at((s-h)%L)
    d/=np.maximum(1e-6,np.hypot(*d.T))[:,None];N=np.stack([-d[:,1],d[:,0]],1)
    t=[typ(x,y,isl,ar) for x,y in A]
    # no type shorter than 25 m
    for _ in range(3):
        i=0
        while i<len(t):
            j=i
            while j<len(t) and t[j]==t[i]:j+=1
            if s[min(j,len(t)-1)]-s[i]<25 and (i or j<len(t)):t[i:j]=[t[i-1] if i else t[j]]*(j-i)
            i=j
    C.append(dict(A=A,s=s,L=L,N=N,t=t,cl=cl,at=at,isl=isl))
print('chains',len(C),'samples',sum(len(c['A']) for c in C),'length',round(sum(c['L'] for c in C)))
bt=W.boundary
for c in C:
    A,N,t,s=c['A'],c['N'],c['t'],c['s'];k=np.ones(len(A))
    for i,(p,n) in enumerate(zip(A,N)):
        ray=LineString([tuple(p+n*.8),tuple(p+n*40)]).intersection(bt)
        d=40 if ray.is_empty else Point(p).distance(ray);k[i]=min(1,max(.12,.36*d/TOE[t[i]]))
    T=np.stack([N[:,1],-N[:,0]],1)
    for _ in range(40):
        Q=A+N*(k*np.array([TOE[q] for q in t]))[:,None];bad=0
        for i in range(len(A)-1):
            e=A[i+1]-A[i];l=np.hypot(*e)
            if (Q[i+1]-Q[i])@e<.12*l*l:k[i]*=.86;k[i+1]*=.86;bad+=1
        if not bad:break
    k=np.maximum(k,.1)
    for _ in range(4):k=np.minimum(k,(np.roll(k,1)+np.roll(k,-1)+k)/3+.06)
    if c['cl']:k[0]=k[-1]=min(k[0],k[-1])
    c['k']=np.round(k*9)/9
solid=[]
for ci,c in enumerate(C):
    Q=c['A']+c['N']*(c['k']*np.array([TOE[q] for q in c['t']]))[:,None]
    for i in range(len(Q)-1):
        g=Polygon([c['A'][i],c['A'][i+1],Q[i+1],Q[i]])
        solid.append(g if g.is_valid else g.convex_hull)
ST=STRtree(solid)
# ---- where on the bank
def locate(x,y):
    b=None
    for ci,c in enumerate(C):
        d=np.hypot(c['A'][:,0]-x,c['A'][:,1]-y);i=int(d.argmin())
        if b is None or d[i]<b[0]:b=(d[i],ci,i)
    return b
def spot(ci,s):
    c=C[ci];s=s%c['L'] if c['cl'] else min(max(s,0),c['L']);p=c['at'](np.array([s]))[0];i=int(np.searchsorted(c['s'],s));i=min(max(i,0),len(c['t'])-1)
    n=np.array([np.interp(s,c['s'],c['N'][:,0]),np.interp(s,c['s'],c['N'][:,1])]);n/=np.hypot(*n);return p,n,c['t'][i],float(np.interp(s,c['s'],c['k']))
occ=[]
def rect(x,y,a,L,Bm):                                    # a: heading, bow towards (sin a,-cos a)
    f=np.array([math.sin(a),-math.cos(a)]);r=np.array([math.cos(a),math.sin(a)]);p=np.array([x,y])
    return Polygon([p+f*L/2+r*Bm/2,p+f*L/2-r*Bm/2,p-f*L/2-r*Bm/2,p-f*L/2+r*Bm/2])
prW=prep(W);PRb=prep(PR.buffer(2.5))
def free(g,gap=.5,tall=False,bank=True):
    if not prW.contains(g):return False
    if PRb.intersects(g) or (tall and DK.distance(g)<6):return False
    if bank and any(solid[i].intersection(g).area>.15 for i in ST.query(g)):return False
    b=g.buffer(gap) if gap else g;x0,y0,x1,y1=b.bounds
    return not any(o.bounds[0]<x1 and o.bounds[2]>x0 and o.bounds[1]<y1 and o.bounds[3]>y0 and o.intersects(b) for o in occ)
DIM=dict(fel=(9.6,3.1),mot=(10.4,3.0),row=(5.2,1.6),bus=(23,4.7),yac=(17,4.8),bar=(34,11),cru=(66,13.5),hou=(24,7.6),fer=(17,7))
CLS=list(DIM);boats=[];docks=[];ramps=[];stairs=[];gapT=[];gapW=[];reeds=[];count={}
def put(cls,x,y,a,sc=1,gap=.5,fl=0,force=False):
    L,b=DIM[cls];g=rect(x,y,a,L*sc,b*sc)
    if not force and not free(g,gap,cls=='fel'):return False
    occ.append(g);boats.append([CLS.index(cls),round(x*10),round(y*10),round((a%(2*math.pi))*100),round(sc*100),rnd.randrange(1000),fl]);count[cls]=count.get(cls,0)+1;return True
head=lambda v:math.atan2(v[0],-v[1])
def ramp(a,za,b,zb,w,k=0):ramps.append([round(v*10) for v in(a[0],a[1],za,b[0],b[1],zb,w)]+[k])
def access(ci,s,o1,z1,w=1.3):
    """from the pavement to a floating deck whose near edge is o1 metres out, z1 high"""
    p,n,t,k=spot(ci,s)
    if t==WALK:
        gapW.append([ci,round((s-w*.75)*10),round((s+w*.75)*10)]);ramp(p+n*(7.75*k),-2.02,p+n*(o1+.25),z1+.06,w)
    else:
        gapT.append([ci,round((s-w*.8)*10),round((s+w*.8)*10)])
        if t==REV and k>.75 and z1<-2:
            stairs.append([round(p[0]*10),round(p[1]*10),round((head(n)%(2*math.pi))*100),0,round(k*10)]);ramp(p+n*(4.35*k),-2.86,p+n*(o1+.25),z1+.06,w)
        else:ramp(p+n*(-.35),.10,p+n*(o1+.25),z1+.06,w,1)
Z=-2.92                                                 # deck of a floating dock: 58 cm above the water
def dock(ci,s,wd,dp,roof=0,ac=True):
    p,n,t,k=spot(ci,s)
    if t==QUAY:dp=max(dp,8.5)
    if t==NAT and k<.5:return None
    o=TOE[t]*k+.55+(1.2 if t in(REV,NAT) else .6);c=p+n*(o+dp/2);a=head(n);g=rect(c[0],c[1],a,dp,wd)
    if not free(g,.4):return None
    occ.append(g);docks.append([round(c[0]*10),round(c[1]*10),round((a%(2*math.pi))*100),round(wd*10),round(dp*10),roof])
    if ac:access(ci,s,o+(5.4 if t==QUAY else 0),Z)
    return p,n,np.array([-n[1],n[0]]),o,dp,wd,a
done=[]
def ship(cls,x,y,L=None,fl=1,name=None):
    """a big moored boat lying along the bank at a mapped spot"""
    d,ci,i=locate(x,y);c=C[ci];s=c['s'][i];p,n,t,k=spot(ci,s);tn=np.array([n[1],-n[0]]);sc=(L/DIM[cls][0]) if L else rnd.uniform(.88,1.08);bw=DIM[cls][1]*sc
    for ds in(0,8,-8,16,-16,26,-26,40,-40):
        p,n,t,k=spot(ci,s+ds);tn=np.array([n[1],-n[0]])
        for o in np.arange(TOE[t]*k+bw/2+1.6,TOE[t]*k+bw/2+9,1.2):
            q=p+n*o;a=head(tn*(1 if rnd.random()<.5 else -1))
            if put(cls,q[0],q[1],a,sc,1.0,fl):
                z=dict(bar=-2.25,cru=-1.75,hou=-2.6)[cls]
                access(ci,s+ds,o-bw/2+.35,z,1.6);done.append((q[0],q[1],DIM[cls][0]*sc*.6));return True
    return False
near_ship=lambda x,y:any(math.hypot(x-a,y-b)<r for a,b,r in done)
# real, mapped big boats first
for x,y,cls,L in[(-1211,-81,'cru',72),(-1252,151,'cru',76),(-1313,456,'cru',58),(-494,-9179,'cru',74),(-425,-9255,'cru',76),(-1354,-9083,'cru',60),(-2092,-488,'cru',70),(-2178,-2656,'bar',44),(-2172,-2466,'cru',60),(-2168,-2811,'cru',56),(-2160,-2200,'bar',24),(-2241,623,'hou',24),(-1810,-4054,'bar',30),(-1801,-3166,'bar',28),(-1787,-3030,'bar',30)]:
    if not ship(cls,x,y,L):print('no room for',cls,x,y)
FEL=[(-940,-735,90),(-1120,-1160,90),(-1170,-1325,70),(-1380,-930,60),(-1350,-830,60),(-1319,-759,40),(-1251,-581,40),(-1655,-2040,70),(-2090,-1835,50),(-1290,-5510,50),(-1260,-6460,50),(-880,-7745,60),(-1160,-7110,50),(-400,-8710,60),(80,-9246,60)]
FISH=[(q[0]/10,q[1]/10) for q in O['fish']]+[(-2100,-4480),(-2180,-4730),(-1990,-6731),(-1480,-8880),(-2415,-5230)]
def kind(x,y):
    for a,b,r in FEL:
        if math.hypot(x-a,y-b)<r:return'fel'
    if any(math.hypot(x-a,y-b)<60 for a,b in FISH):return'row'
    if -3420<y<-2830 and x<-2150:return'club'
    if y<-4900:return rnd.choice(['row','fel','mix'])
    return'mix'
def berth(d,ci,s,kd):
    """moor boats at a dock: nose or stern in along its outer face, then along the bank each side"""
    p,n,tn,o,dp,wd,a=d
    def pick():
        r=rnd.random()
        if kd=='fel':return'fel' if r<.84 else'mot'
        if kd=='row':return'row' if r<.85 else'mot'
        if kd=='club':return'row' if r<.6 else'mot'
        return'mot' if r<.62 else'yac' if r<.75 else'fel' if r<.85 else'row'
    n_=0
    lim=dict(fel=4,row=4,club=4,mix=3)[kd]
    # outer face
    x=-wd/2+1.8
    while x<wd/2-.6 and n_<lim:
        c=pick();L,b=DIM[c];sc=rnd.uniform(.9,1.1)
        q=p+n*(o+dp+L*sc/2+.35)+tn*(x+b/2-1.2)
        if put(c,q[0],q[1],head(n)+(math.pi if rnd.random()<.6 else 0)+rnd.uniform(-.05,.05),sc,.25,rnd.randrange(2)):n_+=1
        x+=b*sc+rnd.uniform(.5,1.1)
    # both sides
    for sd in(1,-1):
        x=wd/2+.4
        for _ in range(3 if kd=='fel' else 2):
            if n_>=lim+4:break
            c=pick();L,b=DIM[c];sc=rnd.uniform(.9,1.1);x+=b*sc/2
            if c=='yac':x+=b*sc/2;continue
            pp,nn,t,k=spot(ci,s+sd*x);q=pp+nn*(max(o,TOE[t]*k+.9)+L*sc/2+rnd.uniform(0,.5))
            if put(c,q[0],q[1],head(nn)+(math.pi if rnd.random()<.7 else 0)+rnd.uniform(-.06,.06),sc,.22,rnd.randrange(2)):n_+=1
            x+=b*sc/2+rnd.uniform(.45,1.0)
# river-bus landings
for x,y in[(-1014,270),(-2149,-2061),(-1809,-3817),(-1307,1260),(-1640,-6643),(-1472,-5843)]:
    d,ci,i=locate(x,y);s=C[ci]['s'][i]
    for ds in(0,12,-12,24,-24,40,-40):
        q=dock(ci,s+ds,20,5.5,1)
        if q:
            p,n,tn,o,dp,wd,a=q;m=p+n*(o+dp+2.75);put('bus',m[0],m[1],head(tn),1,.2,1);break
    else:print('no landing',x,y)
# every mapped pier becomes a dock or the gangway of a bigger boat
np_=0;lines=[]
for nm,g in O['piers']:
    q=[(g[i]/10,g[i+1]/10) for i in range(0,len(g),2)]
    if not(Y0+20<q[0][1]<Y1-20):continue
    ln=not(q[0]==q[-1] and len(q)>3);G=LineString(q) if ln else Polygon(q).buffer(0);c=G.centroid
    if G.distance(W)>5 or near_ship(c.x,c.y):continue
    d,ci,i=locate(c.x,c.y)
    if d>60:continue
    s=C[ci]['s'][i];kd=kind(c.x,c.y)
    if ln:
        if G.length<3.5 and kd!='fel':continue
        if kd=='mix' and any(math.hypot(c.x-a,c.y-b)<42 for a,b in lines):continue
        if kd=='mix' and c.y>-1700:
            lines.append((c.x,c.y));ok=ship('hou' if c.x<-2200 and rnd.random()<.3 else 'bar',c.x,c.y,rnd.uniform(24,38))
            if ok:np_+=1;continue
        w,h=rnd.uniform(5,9),rnd.uniform(2.6,3.6)
    else:
        r=list(G.minimum_rotated_rectangle.exterior.coords);a=math.dist(r[0],r[1]);b=math.dist(r[1],r[2])
        n=C[ci]['N'][i];e=np.array(r[1])-np.array(r[0]);e=e/(np.hypot(*e) or 1)
        w,h=(b,a) if abs(e@n)>.7 else (a,b);w,h=min(max(w,4.5),20),min(max(h,2.8),9)
    for ds in(0,5,-5,11,-11):
        q=dock(ci,s+ds,w,h)
        if q:np_+=1;berth(q,ci,s+ds,kd);break
print('docks from the map',np_)
# felucca harbours are busier than their mapped piers
for x,y,r in FEL:
    d,ci,i=locate(x,y);s=C[ci]['s'][i]
    for ds in(-24,0,24):
        q=dock(ci,s+ds,rnd.uniform(5,8),2.8)
        if q:berth(q,ci,s+ds,'fel')
# hire boats by the bridges and at Maspero
for x,y in[(-1228,-330),(-1215,-240),(-1218,-160),(-946,-455),(-1004,170),(-1236,-520),(-1290,330)]:
    d,ci,i=locate(x,y);s=C[ci]['s'][i]
    for ds in(0,8,-8,16,-16):
        q=dock(ci,s+ds,rnd.uniform(7,10),3)
        if q:berth(q,ci,s+ds,'mix');break
for x,y in FISH:
    d,ci,i=locate(x,y);s=C[ci]['s'][i]
    for k in range(8):
        p,n,t,kk=spot(ci,s+(k-4)*3.3+rnd.uniform(-.5,.5));L=DIM['row'][0];q=p+n*(TOE[t]*kk+L/2+.3+rnd.uniform(0,.8));put('row',q[0],q[1],head(n)+math.pi*(k%3>0)+rnd.uniform(-.2,.2),rnd.uniform(.9,1.15),.2,0)
# a few more floating restaurants along the Giza, Dokki and Garden City banks
def along(pred,gap,cls,mx):
    k=0
    for ci,c in enumerate(C):
        s=rnd.uniform(20,gap)
        while s<c['L'] and k<mx:
            p,n,t,kk=spot(ci,s)
            if pred(*p) and kk>.8 and not near_ship(*(p+n*12)) and DK.distance(Point(p))>45 and ship(rnd.choice(cls),*p,None):k+=1;s+=gap
            else:s+=17
    return k
print('extra',along(lambda x,y:x<-1990 and -4300<y<-650,210,['bar','bar','cru'],8),along(lambda x,y:x<-2220 and 120<y<1450,170,['bar','hou'],5),along(lambda x,y:x>-1290 and -1650<y<-640,260,['bar','cru'],3),along(lambda x,y:-1850<x<-1480 and -4300<y<-1700,330,['bar'],4),along(lambda x,y:x>-1650 and y<-4700 and x<100,420,['bar','cru'],6))
# single boats tied up along the slopes
for ci,c in enumerate(C):
    s=rnd.uniform(10,60)
    while s<c['L']-10:
        p,n,t,k=spot(ci,s);y=p[1]
        if k>.7:
            cl=rnd.choice(['row','row','mot'] if t!=NAT else ['row','row','row','fel']);L,b=DIM[cl]
            q=p+n*(TOE[t]*k+b/2+.35);a=head(np.array([n[1],-n[0]]))+rnd.uniform(-.07,.07)
            if W.boundary.distance(Point(q))<20:put(cl,q[0],q[1],a,rnd.uniform(.9,1.1),.5,rnd.randrange(2))
        s+=rnd.uniform(90,220) if y>-4700 else rnd.uniform(220,480)
print('moored',count,'docks',len(docks),'ramps',len(ramps),'stairs',len(stairs))
# ---- sailing loops: nested rings that never cross, plus one long two-way lane through the bridges
from scipy.ndimage import distance_transform_edt
from skimage.draw import polygon as fillp
from skimage.graph import MCP_Geometric
occU=unary_union(occ+solid)
FW=W.difference(occU.buffer(1.5)).difference(PR.buffer(2.6))
R=3.;gx0,gy1=-2620,1660;NX=int((400-gx0)/R);NY=int((gy1+4560)/R)
def raster(g):
    M=np.zeros((NY,NX),bool)
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon':continue
        for ring,v in[(q.exterior,True)]+[(i,False) for i in q.interiors]:
            a=np.array(ring.coords);rr,cc=fillp((gy1-a[:,1])/R-.5,(a[:,0]-gx0)/R-.5,M.shape);M[rr,cc]=v
    return M
def route(M,pts,want=26.):
    d=distance_transform_edt(M)*R;cost=np.where(d>5.,1+5*np.clip((want-d)/want,0,1)**2,-1);out=[]
    for a,b in zip(pts,pts[1:]):
        ia=(int((gy1-a[1])/R),int((a[0]-gx0)/R));ib=(int((gy1-b[1])/R),int((b[0]-gx0)/R));m=MCP_Geometric(cost);m.find_costs([ia],[ib]);out+=m.traceback(ib)[0 if not out else 1:]
    return [(gx0+(c+.5)*R,gy1-(r+.5)*R) for r,c in out]
def smooth(p,cl,step=9.,it=40,ok=None,w=5.5):
    p=LineString(p if not cl else p+[p[0]]);n=max(8,int(p.length/step));q=np.array([p.interpolate(i/n,normalized=True).coords[0] for i in range(n+(not cl))])
    for _ in range(it):
        m=(np.roll(q,1,0)+np.roll(q,-1,0)+q*2)/4
        if not cl:m[0]=q[0];m[-1]=q[-1]
        if ok is not None:
            bad=np.array([not ok.contains(Point(z).buffer(w)) for z in m]);m[bad]=q[bad]
        q=m
    return q
M=raster(FW.intersection(box(gx0,-4500,0,1640)));spine=[(-1420,1560),(-1240,700),(-1120,250),(-1120,-300),(-1130,-750),(-1500,-1420),(-1880,-1900),(-1970,-3000),(-1960,-4330)]
pFW=prep(FW)
la=smooth(route(M,spine),False,ok=pFW);LA=LineString(la)
def lane2(M,la):
    d=distance_transform_edt(M)*R;L=np.zeros_like(M);
    for x,y in [LA.interpolate(i).coords[0] for i in np.arange(0,LA.length,R/2)]:L[int((gy1-y)/R),int((x-gx0)/R)]=1
    f=distance_transform_edt(~L)*R;cost=np.where((d>5.)&(f>20),1+4*np.clip((24-d)/24,0,1)**2+np.clip((f-32)/22,0,6),-1)
    def near(z):
        yy,xx=np.nonzero(cost>0);i=np.hypot(gx0+(xx+.5)*R-z[0]-28,gy1-(yy+.5)*R-z[1]).argmin();return(yy[i],xx[i])
    m=MCP_Geometric(cost);ia,ib=near(la[0]),near(la[-1]);m.find_costs([ia],[ib]);return[(gx0+(c+.5)*R,gy1-(r+.5)*R) for r,c in m.traceback(ib)]
lb=smooth(lane2(M,la),False,ok=prep(FW.difference(LA.buffer(9))));LB=LineString(lb);print('lanes',round(LA.length),round(LB.length),'closest',round(LA.distance(LB),1))
def arc(a,b,d):                                            # round the ends
    a,b,d=map(np.array,(a,b,d));m=(a+b)/2;r=np.hypot(*(a-b))/2;u=(a-m)/r;return[tuple(m+r*(u*math.cos(t)+d*math.sin(t))) for t in np.linspace(.3,math.pi-.3,7)]
u=lambda a,b:(np.array(b)-np.array(a))/np.hypot(*(np.array(b)-np.array(a)))
lane=[tuple(z) for z in la]+arc(la[-1],lb[-1],u(la[-4],la[-1]))+[tuple(z) for z in lb[::-1]]+arc(lb[0],la[0],u(la[4],la[0]))
loops=[];clr=[]
def check(q,cls,sc=1.):
    L,b=DIM[cls];w=0;q=np.array(q);n=len(q);bad=0
    for i in range(n):
        d=q[(i+1)%n]-q[i-1];g=rect(*q[i],head(d),L*sc,b*sc)
        if not pFW.contains(g):bad+=1
    return bad
def add(q,sp,cls,num,dr=1):
    q=[tuple(z) for z in q][::dr];b=check(q,cls[0] if 'bus' not in cls else 'bus');per=LineString(q+[q[0]]).length
    print('loop',round(per),cls,num,'bad',b)
    loops.append([[round(v*10) for z in q for v in z],round(sp*100),[[CLS.index(cls[i%len(cls)]),rnd.randrange(1000)] for i in range(num)]])
lane=smooth(lane,True,8,6,pFW,3.2);add(lane,3.3,['bus','mot','yac','mot'],14)
laneP=Polygon(lane).buffer(0)
cor=Polygon(lane).buffer(13)
ferry=[((-948,-7605),(-1253,-7700)),((-2020,-8120),(-1766,-8172))]
fb=[]
for a,b in ferry:
    l=LineString([a,b]).intersection(FW);l=max(l.geoms,key=lambda g:g.length) if l.geom_type!='LineString' else l
    q=np.array(l.coords);d=u(q[0],q[-1]);h=math.atan2(d[0],-d[1]);a,b=q[0]+d*9,q[-1]-d*9
    while not FW.contains(rect(*a,h,18,8.5)):a=a+d
    while not FW.contains(rect(*b,h,18,8.5)):b=b-d
    fb.append(LineString([a,b]).buffer(16));loops.append([[round(v*10) for v in(*a,*b)],130,[[CLS.index('fer'),rnd.randrange(1000)]],1]);print('ferry',round(math.dist(a,b)))
SW=FW.difference(cor).difference(DK.buffer(9)).difference(unary_union(fb)) if fb else FW
def nest(area,ds,plan,mn=16000):
    for dd,(sp,cls,every,mx) in zip(ds,plan):
        g=area.buffer(-dd).buffer(-9).buffer(9)
        for q in getattr(g,'geoms',[g]):
            if q.is_empty or q.area<mn or min(q.minimum_rotated_rectangle.exterior.length,1e9)<200:continue
            r=smooth(list(Polygon(q.exterior).simplify(1.5).exterior.coords)[:-1],True,8,14,prep(Polygon(q.exterior).buffer(5)),.5);per=LinearRing(r).length;num=max(1,min(mx,int(per/every)));add(r,sp,cls,num,rnd.choice([1,-1]))
for q in getattr(SW,'geoms',[SW]):
    if q.area<14000:continue
    y=q.centroid.y;wide=q.area/max(1,q.length/2)
    if y>-4700:nest(q,(15,33,56,82),[(1.5,['fel','fel','mot'],260,6),(1.7,['fel'],330,5),(1.9,['mot','fel'],420,4),(1.5,['fel'],420,3)] if wide>45 else [(1.4,['mot','row'],420,3)],7000)
    else:nest(q,(16,40),[(.75,['row','row','fel'],520,5),(1.5,['fel','mot'],620,5)],9000)
# fishermen who stay in one place with their nets out
LL=unary_union([LinearRing([(l[0][i]/10,l[0][i+1]/10) for i in range(0,len(l[0]),2)]) if len(l)<4 else LineString([(l[0][0]/10,l[0][1]/10),(l[0][2]/10,l[0][3]/10)]) for l in loops]);nf=0
for _ in range(9000):
    ci=rnd.randrange(len(C));p,n,t,k=spot(ci,rnd.uniform(0,C[ci]['L']));q=p+n*rnd.uniform(14,60)
    if Point(q).distance(LL)<8 or DK.distance(Point(q))<14 or any(math.hypot(q[0]-b[1]/10,q[1]-b[2]/10)<70 for b in boats if b[6]==9):continue
    if put('row',q[0],q[1],rnd.uniform(0,6.28),1,3,9):nf+=1
    if nf>=46:break
print('net boats',nf,'boats',len(boats))
# ---- pavement: trees, lamps, benches
ex=[]
for f in D:
    a=D[f]['trees0'][0]
    for i in range(0,len(a),3):
        x,y=a[i]/10,a[i+1]/10
        if X0<x<400 and near.intersects(Point(x,y)):ex.append((x,y))
used=[Point(q) for q in ex];grid={}
def gput(x,y,r):grid.setdefault((int(x//10),int(y//10)),[]).append((x,y,r))
def gfree(x,y,r):return not any(math.hypot(x-a,y-b)<r+c for i in(-1,0,1) for j in(-1,0,1) for a,b,c in grid.get((int(x//10)+i,int(y//10)+j),[]))
for x,y in ex:gput(x,y,2.2)
for st in ramps:gput(st[0]/10,st[1]/10,1.6)
for st in stairs:gput(st[0]/10,st[1]/10,1.8)
landp=prep(land)
def dry(x,y,rb,rr,dk=True):
    p=Point(x,y)
    if not landp.contains(p):return False
    if len(BT.query(p.buffer(rb),predicate='intersects')) or len(RT.query(p.buffer(rr),predicate='intersects')):return False
    return not(dk and dk6.intersects(p))
trees=[];lampA=[];bench=[];lampB=[];benchB=[];sailC=[];plant=[];stairP=[];kio=0
hp=lambda X,Y:abs(math.sin(X*.37+Y*.71))<.30
def tree(x,y,palm,h):
    X,Y=round(x*10),round(y*10)
    for r in range(12):
        for dx in range(-r,r+1):
            if hp(X+dx,Y+r*(1 if dx%2 else -1))==palm:trees.extend([X+dx,Y+r*(1 if dx%2 else -1),round(h*10)]);return
for ci,c in enumerate(C):
    s=3.;nl=rnd.uniform(4,20);nb=rnd.uniform(4,12);nt=rnd.uniform(0,6);palm=False;pr=0;wl=8.;wb=5.;ws=60.;wst=30.;wp=14.
    while s<c['L']-2:
        p,n,t,k=spot(ci,s);tn=np.array([n[1],-n[0]]);a=round((head(n)%(2*math.pi))*100);y=p[1];south=y<-4700
        if s>pr:palm=rnd.random()<(.36 if t!=NAT else .5);pr=s+rnd.uniform(40,170)
        if t!=NAT and c['L']>150:
            if s>nl:
                q=p-n*1.15
                if gfree(*q,.4) and dry(*q,.5,.4):gput(*q,.4);lampA.extend([round(q[0]*10),round(q[1]*10),a]);nl=s+(27 if not south else 40)
            if s>nb and not south:
                q=p-n*1.75
                if gfree(*q,1.1) and dry(*q,1.2,1.2):gput(*q,1.1);bench.extend([round(q[0]*10),round(q[1]*10),a]);nb=s+rnd.uniform(9,24)
        if s>nt:
            off=rnd.uniform(3.6,7.5) if t!=NAT else rnd.uniform(1.2,16);q=p-n*off;h=rnd.uniform(5.5,9.5) if palm else rnd.uniform(5.2,9.)
            if gfree(*q,2.3) and dry(*q,3.4,1.3):
                gput(*q,2.2);tree(*q,palm if rnd.random()<.88 else not palm,h);nt=s+(rnd.uniform(6.5,12) if not south else rnd.uniform(9,22))
            else:nt=s+2
        if t==WALK and k>.85:
            Nn=np.array([np.interp([s-3,s+3],c['s'],c['N'][:,j]) for j in(0,1)]);st8=Nn[:,0]@Nn[:,1]>.993
            und=DK.distance(Point(p+n*4))>4 and PR.distance(Point(p+n*4))>6
            if s>wl:q=p+n*(7.0*k);lampB.extend([round(q[0]*10),round(q[1]*10),a]);wl=s+18
            if s>wst and st8 and und and gfree(*(p-tn*2.2),1.2):
                stairP.append([round(p[0]*10),round(p[1]*10),a]);gput(*(p-tn*2.4),1.4);gapT.append([ci,round((s-3.1)*10),round((s-1.6)*10)]);wst=s+95;wb=max(wb,s+5);wp=max(wp,s+6)
            elif s>ws and st8 and und:q=p+n*(5.0*k);sailC.append([round(q[0]*10),round(q[1]*10),a]);ws=s+rnd.uniform(70,120);benchB.extend([round(q[0]*10),round(q[1]*10),a]);wb=s+6
            elif s>wp and wst-s<88:q=p+n*1.0;plant.append([round(q[0]*10),round(q[1]*10),a]);wp=s+rnd.uniform(7,13)
            elif s>wb and wst-s<88:q=p+n*(6.2*k);benchB.extend([round(q[0]*10),round(q[1]*10),a]);wb=s+rnd.uniform(9,16)
        s+=1.
print('trees',len(trees)//3,'lamps',len(lampA)//3,'benches',len(bench)//3,'walk lamps',len(lampB)//3,'walk benches',len(benchB)//3,'sails',len(sailC),'planters',len(plant),'walk stairs',len(stairP))
# ---- write
OT=STRtree(occ);sh=[]
for c in C:
    a=np.round(c['A']*10).astype(int);d=np.diff(a,axis=0,prepend=np.zeros((1,2),int));ang=np.round((np.arctan2(c['N'][:,1],c['N'][:,0])%(2*math.pi))/(2*math.pi)*256).astype(int)%256
    q=c['A']+c['N']*(c['k']*7.5)[:,None];cl=[int(len(OT.query(Point(z).buffer(5),predicate='intersects'))==0) for z in q]
    sh.append([int(c['cl']),d.flatten().tolist(),ang.tolist(),''.join(map(str,c['t'])),''.join(str(int(round(v*9))) for v in c['k']),''.join(map(str,cl))])
out=dict(shore=sh,boats=[v for b in boats for v in b],docks=docks,ramps=ramps,stairs=stairs,gapT=gapT,gapW=gapW,loops=loops,trees=trees,lampA=lampA,lampB=lampB,bench=bench,benchB=benchB,sails=sailC,plant=plant,stairP=stairP,wet=[[round(v) for v in p.centroid.coords[0]] for p in wetB])
json.dump(out,open(S+'nile.json','w'),separators=(',',':'));import os;print('nile.json',os.path.getsize(S+'nile.json'))
import pickle;pickle.dump(dict(W=W,DK=DK,PR=PR,occ=occ,solid=solid,loops=loops,C=[{k:c[k] for k in('A','N','t','k','s','L','cl')} for c in C]),open('/tmp/nl/out.pkl','wb'))
