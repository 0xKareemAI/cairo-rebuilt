# Where every shop front, hanging cloth and oriel of Khan el-Khalili goes: worked out on the real lanes (OpenStreetMap) and house walls.
# python3 khan_place.py   (after khan_gates.py)  writes site/khan.json; -p draws a plan
import json,math,random,sys,numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point
from shapely import STRtree
R=random.Random(5);B=json.load(open('site/buildings.json'));ST=json.load(open('site/streets.json'));SO=json.load(open('site/lm_solid.json'))
BX=(1925,2112,-215,-90)
P=[];kindof=[]
for r in B:
    q=np.array(r[4][0]).reshape(-1,2)/10
    if q[:,0].max()>BX[0]-30 and q[:,0].min()<BX[1]+30 and q[:,1].max()>BX[2]-30 and q[:,1].min()<BX[3]+30 and r[5]!=9:P.append(Polygon(q,[np.array(h).reshape(-1,2)/10 for h in r[4][1:]]).buffer(0));kindof.append(r[0]/10)
NB=len(P)
for h,g in SO:
    q=np.array(g[0]).reshape(-1,2)/10
    if BX[0]<q[:,0].mean()<BX[1] and BX[2]<q[:,1].mean()<BX[3]:P.append(Polygon(q).buffer(0));kindof.append(h/10)
T=STRtree(P)
LK=[];LO=[]
for i,e in enumerate(ST):
    if e[3]:continue
    q=np.array(e[4],float).reshape(-1,2)/10
    if len(q)<2:continue
    m=q.mean(0)
    if not(BX[0]-40<m[0]<BX[1]+40 and BX[2]-40<m[1]<BX[3]+40):continue
    l=LineString(q);(LK if e[0]==0 and m[1]>-205 and 1945<m[0]<2090 and l.length>.5 else LO).append((l,e[1]/10))
SK=STRtree([l for l,_ in LK]);SO_=STRtree([l for l,_ in LO])
lane=lambda p:LK[SK.nearest(p)][0].distance(p)
other=lambda p:(lambda k:LO[k][0].distance(p)-LO[k][1]/2)(SO_.nearest(p))
inside=lambda x,y:len(T.query(Point(x,y),'within'))>0
def ray(x,y,nx,ny,L=9.):
    l=LineString([(x+nx*.05,y+ny*.05),(x+nx*L,y+ny*L)]);d=L
    for k in T.query(l,'intersects'):d=min(d,P[k].intersection(l).distance(Point(x,y)))
    return d
KIND=['lamps','brass','scarves','dress','bags','souvenir','inlay','spice','shisha','perfume','silver','papyrus','rugs','ahwa']
K={k:i for i,k in enumerate(KIND)};CELL=dict(lamps=0,brass=1,scarves=6,dress=6,bags=6,souvenir=5,inlay=7,spice=4,shisha=1,perfume=3,silver=2,papyrus=5,rugs=6,ahwa=1);SIGN=dict(lamps=[2],brass=[0],scarves=[6],dress=[6,10],bags=[7],souvenir=[13,10],inlay=[5],spice=[4],shisha=[9],perfume=[3],silver=[1,11],papyrus=[8],rugs=[14],ahwa=[12])
STYLE=dict(lamps=[2,1],brass=[1,0,2],scarves=[2,2,0],dress=[2,0],bags=[2,0],souvenir=[0,2,3],inlay=[0,3],spice=[2,1],shisha=[2,0],perfume=[3,0],silver=[3],papyrus=[0,1],rugs=[1,2],ahwa=[0])
def pick(x,y,last):
    w=dict(lamps=10,brass=9,scarves=10,dress=8,bags=7,souvenir=12,inlay=7,spice=6,shisha=5,perfume=6,silver=7,papyrus=4,rugs=4,ahwa=0)
    if math.hypot(x-2042,y+138)<13:w.update(lamps=60,brass=30,scarves=4,dress=2,silver=1,bags=1)      # both sides of Bab al-Ghuri
    if 1994<x<2024 and y>-128:w.update(scarves=26,dress=22,bags=10,lamps=6)                          # the covered lane behind Bab al-Badistan
    if math.hypot(x-2047,y+183)<13:w.update(ahwa=40)                                                # the coffee house alley
    if x<1985:w.update(silver=24,perfume=10,brass=12)
    for k in last:w[k]=0 if k not in('ahwa','lamps') else w[k]*.45
    k=R.choices(list(w),list(w.values()))[0];return k
bays=[];fill=[];ori=[];vend=[];cust=[];walls=[]
FISH=(2047.6,-188.0)
for pi in range(NB):
    c=np.array(shapely.geometry.polygon.orient(P[pi],1).exterior.coords)[:,:2] if P[pi].geom_type=='Polygon' else None
    if c is None:continue
    last=[]
    for a,b in zip(c[:-1],c[1:]):
        L=float(np.hypot(*(b-a)))
        if L<.5:continue
        u=(b-a)/L;n=np.array([u[1],-u[0]]);m=(a+b)/2
        if not(BX[0]<m[0]<BX[1] and BX[2]<m[1]<BX[3]):continue
        N=max(1,round(L/2.55)) if L>=2.0 else 1;w=L/N
        for i in range(N):
            q=a+u*(i+.5)*w;o=Point(q+n*1.2);dl=lane(o)
            if dl>7.2 or other(o)<dl-.8 or math.hypot(q[0]-FISH[0],q[1]-FISH[1])<4.6:continue
            W=[ray(*(q+u*e),*n) for e in((-.4*w,0,.4*w) if w>1.2 else (0,))];Wl=min(W)
            if ray(*q,*(-n),L=.4)>.3 and False:continue
            if max(W)<.55:continue                                   # against the neighbour
            an=math.atan2(n[0],-n[1]);walls.append((q[0],q[1],an,w))
            # nothing may stand in the lane line itself
            cl=min(LK[SK.nearest(Point(q+u*e+n*.0))][0].distance(Point(q+u*e)) for e in(-.4*w,0,.4*w))
            if w<1.95 or Wl<1.95 or kindof[pi]<4:fill.append((q[0],q[1],an,w));continue
            D=min(.92,(Wl-2.15)/2,cl-.82);hang=1 if Wl>2.45 and cl>1.0 else 0
            k=pick(q[0],q[1],last);last=(last+[k])[-2:];tab=1 if D>=.60 else 0
            if k=='ahwa' and not tab:k='inlay'
            s=R.choice(STYLE[k]);sg=R.choice(SIGN[k])
            if s==2 and (Wl<2.9):s=0
            bays.append([q[0],q[1],an,w,K[k],s,CELL[k],sg,tab,hang,R.random()])
            H=kindof[pi]
            if Wl>3.0 and H>7.2 and R.random()<.24 and w>2.1:ori.append((q[0],q[1],an,R.random()))
            h=R.random();e=R.choice([-1,1])*(w/2-.45);dv=(.98 if tab else .52)
            if k!='ahwa' and Wl>2.9 and h<.62 and cl>dv+.35:
                p=q+u*e+n*dv;vend.append((p[0],p[1],an+R.uniform(-.5,.5),1 if h<.13 else 0))
            if k!='ahwa' and Wl>3.6 and R.random()<.55:
                p=q-u*e*.4+n*(dv+.72);
                if not inside(*p):cust.append((p[0],p[1],an+math.pi+R.uniform(-.3,.3),0))
# porch of Bab al-Ghuri: lamps on both sides, as in every photo of it
gd=np.array([-.903,.430]);gd/=np.hypot(*gd);gp=np.array([-gd[1],gd[0]])
for s in(-1,1):
    q=np.array([2039.3,-136.1])+gd*1.25+gp*s*2.85;n=-gp*s;bays.append([q[0],q[1],math.atan2(n[0],-n[1]),2.3,K['lamps' if s>0 else 'brass'],4,0,2,1,1,.31+.3*s])
    p=q+n*.95+gd*1.0;vend.append((p[0],p[1],math.atan2(-gd[0]*.6+n[0],gd[1]*.6-n[1]),0))
# things hung across the lanes: 0 tent cloth, 1 canvas, 2 green sheet on a frame, 3 pennants, 4 lanterns, 5 beams
span=[];gates=[np.array(g[0]).reshape(-1,2).mean(0)/10 for h,g in SO if h>70 and BX[0]<np.array(g[0]).reshape(-1,2).mean(0)[0]/10<BX[1] and BX[2]<np.array(g[0]).reshape(-1,2).mean(0)[1]/10<BX[3]]
for l,_ in LK:
    d=1.0
    while d<l.length-.6:
        a=np.array(l.interpolate(d).coords[0]);b=np.array(l.interpolate(min(l.length,d+.4)).coords[0]);t=(b-a)/max(1e-6,np.hypot(*(b-a)));d+=R.uniform(1.9,2.6)
        if not(1950<a[0]<2093):continue
        n=np.array([-t[1],t[0]]);w1,w2=ray(*a,*n),ray(*a,*(-n));W=w1+w2
        if min(w1,w2)<.5 or W<2.2 or W>7.6 or any(math.hypot(*(g-a))<3.9 for g in gates) or any(math.hypot(s[0]-a[0],s[1]-a[1])<1.75 for s in span):continue
        if any(ray(*(a+t*e),*n)>w1+1.0 or ray(*(a+t*e),*(-n))>w2+1.0 for e in(-.8,.8)):continue
        c=a+n*(w1-w2)/2;gv=2036<a[0]<2060 and -146<a[1]<-130;bz=1994<a[0]<2024 and a[1]>-128;cafe=math.hypot(a[0]-2047,a[1]+183)<14
        ty=R.choices(range(6),[0,0,0,0,9,0] if gv else [9,4,6,1,5,7] if bz else [14,2,2,0,6,2] if cafe else [5,4,4,3,9,3])[0]
        z={0:4.35,1:4.4,2:4.3,3:5.0,4:4.5,5:4.6}[ty]+R.uniform(-.15,.55)+(1.1 if gv else 0);span.append((c[0],c[1],math.atan2(n[1],n[0]),W+.05,ty,z,R.random()))
r3=lambda v:round(float(v),3);r2=lambda v:round(float(v),2)
O=dict(bays=[[r2(b[0]),r2(b[1]),r3(b[2]),r2(b[3]),*b[4:10],r3(b[10])] for b in bays],fill=[[r2(f[0]),r2(f[1]),r3(f[2]),r2(f[3])] for f in fill],span=[[r2(s[0]),r2(s[1]),r3(s[2]),r2(s[3]),s[4],r2(s[5]),r3(s[6])] for s in span],oriel=[[r2(o[0]),r2(o[1]),r3(o[2]),r3(o[3])] for o in ori],vend=[[r2(v[0]),r2(v[1]),r3(v[2]),v[3]] for v in vend],cust=[[r2(v[0]),r2(v[1]),r3(v[2])] for v in cust])
json.dump(O,open('site/khan.json','w'),separators=(',',':'));print({k:len(v) for k,v in O.items()},'tables',sum(b[8] for b in bays),'hang',sum(b[9] for b in bays),{KIND[i]:sum(b[4]==i for b in bays) for i in range(14)})
j=json.load(open('site/stores.json'));j['busy']=[];json.dump(j,open('site/stores.json','w'),separators=(',',':'))
if '-p' in sys.argv:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,a=plt.subplots(figsize=(19,14))
    for i,p in enumerate(P):
        for g in getattr(p,'geoms',[p]):a.fill(*g.exterior.xy,'#ddd' if i<NB else '#77f',ec='#555',lw=.6)
    for l,_ in LK:a.plot(*l.xy,'r-',lw=.6)
    CM=plt.cm.tab20
    for b in bays:
        c,s=math.cos(b[2]),math.sin(b[2]);n=(s,-c);a.plot([b[0]-c*b[3]*.46,b[0]+c*b[3]*.46],[b[1]-s*b[3]*.46,b[1]+s*b[3]*.46],color=CM(b[4]),lw=3)
        if b[8]:a.plot([b[0]+n[0]*.7],[b[1]+n[1]*.7],'k.',ms=3)
    for b in fill:a.plot(b[0],b[1],'kx',ms=4)
    for s in span:a.plot([s[0]-math.cos(s[2])*s[3]/2,s[0]+math.cos(s[2])*s[3]/2],[s[1]-math.sin(s[2])*s[3]/2,s[1]+math.sin(s[2])*s[3]/2],'c-',lw=1)
    for v in vend:a.plot(v[0],v[1],'go',ms=3)
    for v in cust:a.plot(v[0],v[1],'m^',ms=3)
    a.set_xlim(1945,2100);a.set_ylim(-205,-90);a.set_aspect('equal');a.set_xticks(range(1945,2100,5));a.set_yticks(range(-205,-90,5));a.grid(alpha=.25);plt.savefig('/tmp/plan.png',dpi=72,bbox_inches='tight')
