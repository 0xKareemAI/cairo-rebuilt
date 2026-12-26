# Bridges: heights that clear the streets below, approach ramps, one deck per real bridge, and everything that stands on or under it.
# Reads untouched copies of the data (SRC), writes site/{streets,giza_streets,fill_streets,layers,giza_layers,fill_layers}.json
import json,math,heapq,collections,sys,numpy as np,shapely
from shapely import STRtree,LineString,Point,Polygon
SRC='./work/brsrc/';OUT='./work/c_bridges/site/'
SF=['streets','giza_streets','fill_streets'];LF=['layers','giza_layers','fill_layers']
J=lambda f:json.load(open(SRC+f+'.json'))
gt,et=J('giza_terrain'),J('east_terrain');(tx,ty,TR,TW,TH),HT=gt[0],gt[1];(ex,ey,ER,EW,EH),ET=et[0],et[1]
def cell(H,W,i,j,u,v):
    k=j*W+i;A=H[k];D=H[k+W+1];return (A+(H[k+1]-A)*u+(D-H[k+1])*v if u>v else A+(H[k+W]-A)*v+(D-H[k+W])*u)/10
def gy(x,y):
    if x>ex and y<ey+ER*(EH-1):
        a=(x-ex)/ER;b=(y-ey)/ER;return cell(ET,EW,int(a),int(b),a%1,b%1) if a>=0 and b>=0 and a<EW-1 and b<EH-1 else 0.
    a=(x-tx)/TR;b=(y-ty)/TR;return 0. if a<0 or b<0 or a>=TW-1 or b>=TH-1 else cell(HT,TW,int(a),int(b),a%1,b%1)
nk=lambda q:(math.floor(q[0]*2+.5),math.floor(q[1]*2+.5))
class Ed:pass
E=[];rows={f:J(f) for f in SF}
for f in SF:
    for i,r in enumerate(rows[f]):
        e=Ed();e.f=f;e.i=i;e.c,wd,e.ow,e.br=r[:4];e.w=wd/10;e.row=r;k=3 if e.br else 2;e.p=np.array(r[4],float).reshape(-1,k)[:,:2]/10;e.hid=len(r)>6 and r[6];e.wk=r[5] if len(r)>5 else 0
        e.z=np.array(r[4],float).reshape(-1,3)[:,2]/10 if e.br else None;e.ext=0
        if len(e.p)>1:E.append(e)
Ln=lambda p:np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
G=[e for e in E if not e.br];BR=[e for e in E if e.br]
gn=collections.defaultdict(list)
for e in G:
    for q in(e.p[0],e.p[-1]):gn[nk(q)].append(e)
# ---- names, to know which bridge is which
N=J('names') if 0 else json.load(open(OUT+'names.json'));NS=[];NK=[]
for r in N['l']:
    p=[[r[2],r[3]]]
    for i in range(4,len(r),2):p.append([p[-1][0]+r[i],p[-1][1]+r[i+1]])
    NS.append(LineString(p));NK.append(N['n'][r[0]])
NT=STRtree(NS)
def name(e):
    L=LineString(e.p);m=L.interpolate(.5,normalized=True);b=(9,('',''))
    for j in NT.query(L,'dwithin',distance=6):
        if L.intersection(NS[j].buffer(5)).length>.6*L.length:
            d=NS[j].distance(m)
            if d<b[0]:b=(d,NK[j])
    return b[1]
for e in BR:e.nm=name(e)
def style(e):
    a,n=e.nm
    if e.c==0:return 'F'
    if 'قصر النيل' in a:return 'Q'
    if e.c==1 or LineString(e.p).length<45 and e.c==2:return 'T'
    if any(k in a for k in('الدائري','كمال عامر','المنيب','عمرو بن','صفط','عرابى','الاوتوستراد','صلاح سالم','عين الصيره','والى','مشعل')):return 'R'
    if any(k in a for k in('الجلاء','الجامعه','عباس','الملك الصالح','عبد العزيز','السيالة','فيصل')):return 'B'
    x,y=e.p[len(e.p)//2]
    if x<-5200 or y<-4200 or y>2300:return 'R'
    return 'A'
for e in BR:e.st=style(e)
# the loop down to the corniche and the short joints at the Tahrir end belong to Qasr el-Nil
QBOX=(-1300,-650,-835,-540)
for e in BR:
    if e.c and all(QBOX[0]<q[0]<QBOX[2] and QBOX[1]<q[1]<QBOX[3] for q in e.p):e.st='Q'
road=[e for e in BR if e.c>0];foot=[e for e in BR if e.c==0]
def dens(p,s):
    o=[p[0]]
    for a,b in zip(p,p[1:]):
        n=max(1,math.ceil(np.hypot(*(b-a))/s))
        for i in range(1,n+1):o.append(a+(b-a)*i/n)
    return np.array(o)
CAP=lambda e:max(6.75,6.5*math.ceil((max(z-gy(*q) for z,q in zip(e.z,e.p))-.3)/6.5-.01)+.25)
# decks of the old layer that no street runs on (cut off at the edge of the map data) are kept as they are
_T=STRtree([LineString(e.p) for e in BR])
for f,sf in zip(LF,SF):
    for w,p in {r[0]:r[1] for r in J(f)}['bridges']:
        q=np.array(p,float).reshape(-1,3)/10
        if len(q)<2:continue
        L=LineString(q[:,:2])
        if L.length<30 or sum(L.intersection(LineString(BR[j].p).buffer(1.2)).length for j in _T.query(L,'dwithin',distance=1))>.5*L.length:continue
        e=Ed();e.f=sf;e.i=-2;e.c=2;e.w=w/10;e.ow=1;e.br=1;e.p=q[:,:2];e.z=q[:,2];e.ext=0;e.wk=e.hid=0;e.nm=('','');e.st='R' if sf!='streets' else 'A';road.append(e)
def tang(p):return p/max(1e-9,np.hypot(*p))
def mates(e,end):
    """the deck that carries straight on from one end of e, and its next point"""
    k=nk(e.p[-1 if end else 0]);d=tang(e.p[-1]-e.p[-2]) if end else tang(e.p[0]-e.p[1]);b=(.86,None)
    for o in JN[k]:
        if o is e:continue
        for v in((o.p[0],o.p[1]),(o.p[-1],o.p[-2])):
            if nk(v[0])==k:
                c=float(d@tang(v[1]-v[0]))
                if c>b[0]:b=(c,v[1])
    return b[1]
def curve(e,step=5.):
    p=e.p;a=mates(e,0);b=mates(e,1);Q=[a if a is not None else 2*p[0]-p[1],*p,b if b is not None else 2*p[-1]-p[-2]];o=[p[0]]
    for i in range(1,len(Q)-2):
        P0,P1,P2,P3=Q[i-1:i+3];l=np.hypot(*(P2-P1));n=max(1,math.ceil(l/step));u0,u1,u2=tang(P1-P0),tang(P2-P1),tang(P3-P2);bend=max(1-u0@u1,1-u1@u2)
        if bend<.0006 or bend>.5 or l>60:o+=[P1+(P2-P1)*j/n for j in range(1,n+1)];continue
        t0=0;t1=np.hypot(*(P1-P0))**.5;t2=t1+l**.5;t3=t2+np.hypot(*(P3-P2))**.5
        for j in range(1,n+1):
            t=t1+(t2-t1)*j/n;A1=(t1-t)/(t1-t0)*P0+(t-t0)/(t1-t0)*P1;A2=(t2-t)/(t2-t1)*P1+(t-t1)/(t2-t1)*P2;A3=(t3-t)/(t3-t2)*P2+(t-t2)/(t3-t2)*P3
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3;o.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    o[-1]=p[-1];return np.array(o)
JN=collections.defaultdict(list)
for e in road:
    for q in(e.p[0],e.p[-1]):JN[nk(q)].append(e)
for e in road:e.cap=min(19.75,CAP(e));e.d=curve(e)
Gc=[e for e in G if e.c>0];GT=STRtree([LineString(e.p) for e in Gc]);GTL=[LineString(e.p) for e in Gc]
UP=.06;NEED=5.05
slope=collections.defaultdict(lambda:.062);extra={}    # per anchor slope; per anchor flat run past a street
EXT=[]   # approach ramps taken from the street
bn=collections.defaultdict(list)
def rebuild():
    bn.clear()
    for e in road:
        for q in(e.p[0],e.p[-1]):bn[nk(q)].append(e)
rebuild()
def anchors():
    A={}
    for k in bn:
        if any(g.c>0 for g in gn.get(k,())):A[k]=1
    return A
def solve():
    adj=collections.defaultdict(list);xy={};cap={}
    for i,e in enumerate(road):
        n=len(e.d);K=[nk(e.d[0])]+[(i,j,'p') for j in range(1,n-1)]+[nk(e.d[-1])];e.K=K
        for k,q in zip(K,e.d):xy[k]=q;cap[k]=min(cap.get(k,99),e.cap)
        for a,b,p,q in zip(K,K[1:],e.d,e.d[1:]):
            l=float(np.hypot(*(p-q)));adj[a].append((b,l));adj[b].append((a,l))
    A=anchors();H=[];Z={};src={}
    ground={k:gy(*q) for k,q in xy.items()}
    for k in A:H.append((ground[k]+UP,k,k,0.))
    for k,v in FLAT.items():
        if k in xy:H.append((ground[k]+UP,k,k,0.))
    heapq.heapify(H);C=[]
    # ground anchors first, each with its own slope
    while H:
        z,k,s,d=heapq.heappop(H)
        if k in Z:continue
        Z[k]=z;src[k]=(s,d)
        for b,l in adj[k]:
            if b not in Z:
                d2=d+l;sl=slope[s];r=gy(0,0)*0;zz=ground[s]+UP+sl*max(0,d2-6 if d2>12 else d2*d2/24)
                heapq.heappush(H,(max(zz,z),b,s,d2))
    # lids: no deck higher than its own level, and no slope steeper than 6.5 % away from a lid
    H=[(min(Z.get(k,1e9),ground[k]+cap[k]),k) for k in xy if k not in KEEP];heapq.heapify(H);F={}
    while H:
        z,k=heapq.heappop(H)
        if k in F:continue
        F[k]=z
        for b,l in adj[k]+links().get(k,[]):
            if b not in F and z+.07*l<min(Z.get(b,1e9),ground[b]+cap[b]):heapq.heappush(H,(z+.07*l,b))
    fix=set(A)|{k for k in FLAT if k in xy}
    for _ in range(14):
        F={k:(F[k] if k in fix else .5*F[k]+.5*(sum(F[b]/max(l,.5) for b,l in adj[k])/sum(1/max(l,.5) for b,l in adj[k]))) for k in F}
    for e in road:e.dz=np.array([F[k] for k in e.K]);e.g=np.array([ground[k] for k in e.K])
    return src
FLAT={};KEEP=set();LK=[None,-1]
def links():
    if LK[1]==len(road):return LK[0]
    T=STRtree([LineString(e.d) for e in road]);o=collections.defaultdict(list)
    for e in road:
        if e.cap<8:continue
        for i in range(0,len(e.d)):
            for j in T.query(Point(e.d[i]),'dwithin',distance=19):
                g=road[j]
                if g is e or g.cap>=e.cap:continue
                q=np.hypot(*(g.d-e.d[i]).T);m=int(np.argmin(q))
                if q[m]>(e.w+g.w)/2+2.8:continue
                u=tang(e.d[min(i+1,len(e.d)-1)]-e.d[max(i-1,0)]);v=tang(g.d[min(m+1,len(g.d)-1)]-g.d[max(m-1,0)])
                if abs(u@v)>.9:o[(g.K if hasattr(g,'K') else [None]*len(g.d))[m]].append((e.K[i],.5))
    LK[0]=o;LK[1]=len(road);return o
def conflicts():
    o=[]
    for e in road:
        L=LineString(e.d);cum=Ln(e.d)
        for j in GT.query(L,'intersects'):
            g=Gc[j]
            if g.ext==2:continue
            X=L.intersection(GTL[j])
            for q in shapely.get_coordinates(X):
                if min(np.hypot(*(e.d[0]-q)),np.hypot(*(e.d[-1]-q)))<1.5 and (nk(q) in gn):continue
                s=L.project(Point(q));z=float(np.interp(s,cum,e.dz-e.g))
                if .35<z<NEED:o.append((e,s,q,z,g))
    return o
def chain(k,first,need):
    """street running straight on from bridge end k: list of (edge, from start?) and usable length"""
    out=[];L=0;cur=k;e=first;seen=set()
    while e and e.i not in seen and not e.br:
        seen.add(e.i);rev=nk(e.p[0])!=cur;l=float(Ln(e.p)[-1]);out.append((e,rev,l));L+=l;cur=nk(e.p[0] if rev else e.p[-1])
        if L>need+8:break
        nx=[g for g in gn[cur] if g.c>0 and g is not e]
        if len(nx)!=1 or bn.get(cur) or nx[0].c<2 and e.c>1:L-=9;break
        e=nx[0]
    return out,L
def clear(pts,w,own):
    """may a ramp stand here: no other street, no other deck close to its side"""
    S=LineString(pts);
    for j in GT.query(S,'dwithin',distance=w/2+6):
        g=Gc[j]
        if g in own or g.ext==2:continue
        if S.distance(GTL[j])<w/2+min(g.w/2,3.)*.5+.4 and shapely.shortest_line(S,GTL[j]).length>=0:
            # streets that only join at the two ends are fine
            q=S.intersection(GTL[j].buffer(w/2+.6));
            if q.length>7:return False
    return True
def extend(k,need):
    gs=[g for g in gn[k] if g.c>0]
    if len(gs)!=1 or gs[0].c<1:return False
    ch,L=chain(k,gs[0],need)
    use=min(L,need)
    if use<need*.72 or use<14:return False
    pts=[];left=use;cut=[]
    for e,rev,l in ch:
        q=e.p[::-1] if rev else e.p;c=Ln(q);t=min(l,left);keep=[tuple(v) for v,s in zip(q,c) if s<t-.8]
        end=np.array([np.interp(t,c,q[:,0]),np.interp(t,c,q[:,1])]);part=np.array(keep+[tuple(end)]);rest=np.array([tuple(end)]+[tuple(v) for v,s in zip(q,c) if s>t+.8]) if t<l-3 else None
        if rest is None:part=np.array(keep+[tuple(q[-1])])
        cut.append((e,rev,part,rest));pts+=[tuple(v) for v in part];left-=t
        if left<1:break
    pp=np.array([pts[0]]+[b for a,b in zip(pts,pts[1:]) if math.dist(a,b)>.05])
    if not clear(pp[1:] if len(pp)>2 else pp,ch[0][0].w,[e for e,_,_ in ch]):return False
    for e,rev,part,rest in cut:
        for q in(e.p[0],e.p[-1]):gn[nk(q)].remove(e)
        n=Ed();n.f=e.f;n.i=-1;n.c=e.c;n.w=e.w;n.br=1;n.p=part[::-1] if rev else part;n.ow=e.ow;n.st=min((b.st for b in bn[k]),default='A');n.st='A' if n.st in'TFQ' and e.c>1 else n.st;n.nm=bn[k][0].nm;n.cap=6.75;n.ext=1;n.wk=0;n.d=dens(n.p,5.);n.hid=0;road.append(n);EXT.append(n)
        if rest is None:e.ext=2;e.p=None
        else:
            e.p=rest[::-1] if rev else rest;e.ext=3
            for q in(e.p[0],e.p[-1]):gn[nk(q)].append(e)
    global GTL,GT
    GTL=[LineString(g.p) if g.ext!=2 else LineString([(9e5,9e5),(9e5+1,9e5)]) for g in Gc];GT=STRtree(GTL);rebuild();return True
# Qasr el-Nil runs level with the streets on both banks and only arches gently over the river
QE=-929.;QW=-1262.
def qz(x):
    # up over the coping of the river wall, then the arch
    d=max(0.,min(1.,(x-(QW-14))/11)) if x<(QW+QE)/2 else max(0.,min(1.,((QE+13)-x)/11));b=UP+.20*d*d*(3-2*d);u=(x-QW)/(QE-QW);return b if u<=0 or u>=1 else b+2.8*(4*u*(1-u))**.85
solve();src=None
def low(e):return e.st=='Q'
tried=set();done=collections.Counter()
for it in range(7):
    src=solve();cf=[c for c in conflicts() if not low(c[0])];print('round',it,'crossings too low',len(cf),dict(done));ch=False
    for e,s,q,z,g in cf:
        if e.st=='T' and e.cap<7 and LineString(e.p).length<40:continue
        j=int(np.argmin(np.hypot(*(e.d-q).T)));k=e.K[j]
        if k not in src:continue
        a,d=src[k]
        if a in FLAT:continue
        t=(a,round(d/6));need_k=(NEED+.25)/max(1,d-6)
        if need_k<=.082:
            if slope[a]<need_k:slope[a]=need_k+.001;ch=True;done['steeper']+=1
            continue
        if (a,'x') not in tried:
            tried.add((a,'x'))
            if extend(a,(NEED+.35)/.075-d+8):ch=True;done['approach ramp']+=1;break_=1;continue
        if need_k<=.098:
            if slope[a]<need_k:slope[a]=need_k+.001;ch=True;done['steeper still']+=1
            continue
        if d<34 and (a,'f') not in tried:   # the first metres stay level until the street is crossed
            tried.add((a,'f'));ch=True;done['level crossing']+=1
            # every point of the graph within d+half street of the anchor stays down
            R=d+g.w/2+3
            for e2 in road:
                if not hasattr(e2,"K"):continue
                if src.get(e2.K[0],(0,0))[0]==a or src.get(e2.K[-1],(0,0))[0]==a or a in(e2.K[0],e2.K[-1]):
                    for kk in e2.K:
                        if kk in src and src[kk][0]==a and src[kk][1]<R:FLAT[kk]=1
    if not ch:break
src=solve()
for e in road:
    if e.st=='Q':e.dz=np.array([qz(q[0]) for q in e.d])
# sideways room: a ramp beside a higher or lower deck, and a street beside a ramp, keep clear of it
PV=dict(Q=2.7,A=.95,B=1.6,R=.5,T=.45,F=.12)
def fieldof(e,obst,half,lim,ground):
    p=dens(e.p,4.) if ground else e.d;n=len(p)
    if n<4:return None,0
    dx=np.zeros((n,2));z=np.array([gy(*q) for q in p]) if ground else e.dz;hit=0;t=np.gradient(p,axis=0);t/=np.maximum(1e-9,np.hypot(*t.T))[:,None]
    for j in obst:
        o=road[j]
        if o is e:continue
        L=RLN[j];d=shapely.distance(shapely.points(p),L);need=o.w/2+PV[o.st]+half;c=np.where(d<need+.0)[0]
        if not len(c):continue
        pr=shapely.line_locate_point(L,shapely.points(p[c]));oz=np.interp(pr,Ln(o.d),o.dz);q=shapely.get_coordinates(shapely.line_interpolate_point(L,pr));q1=shapely.get_coordinates(shapely.line_interpolate_point(L,np.minimum(pr+1,L.length)));q0=shapely.get_coordinates(shapely.line_interpolate_point(L,np.maximum(pr-1,0)));u=q1-q0;u/=np.maximum(1e-9,np.hypot(*u.T))[:,None]
        for k,a in enumerate(c):
            dz=oz[k]-z[a]
            if ground and not(.45<dz<3.4) or not ground and not(.55<abs(dz)<3.6 or 0):continue
            if not ground and o.w<e.w:continue
            if abs(u[k]@t[a])<.80:continue
            v=p[a]-q[k];r=np.hypot(*v);v=v/r if r>.05 else np.array([-u[k][1],u[k][0]]);w=need-r;hit+=1
            if w>np.hypot(*dx[a]):dx[a]=v*min(w,lim)
    if not hit:return None,0
    # spread the push along the street so that it bends gently
    s=Ln(p);m=np.hypot(*dx.T);out=np.zeros_like(dx)
    for a in np.where(m>0)[0]:
        f=np.maximum(0,1-abs(s-s[a])/26)**2*(3-2*np.maximum(0,1-abs(s-s[a])/26))
        b=dx[a]*f[:,None];g=np.hypot(*b.T)>np.hypot(*out.T);out[g]=b[g]
    end=np.minimum(1,np.minimum(s,s[-1]-s)/9.);return p+out*end[:,None],hit
RLN=[LineString(e.d) for e in road];RTT=STRtree(RLN);mv=0
for _ in range(2):
    for i,e in enumerate(road):
        if e.st=='Q':continue
        q,h=fieldof(e,RTT.query(RLN[i],'dwithin',distance=16),e.w/2+.7,3.5,False)
        if q is not None:e.d=q;mv+=1
    RLN=[LineString(e.d) for e in road];RTT=STRtree(RLN)
mg=0
for e in G:
    if e.ext==2:continue
    L=LineString(e.p);ob=RTT.query(L,'dwithin',distance=14)
    if not len(ob):continue
    q,h=fieldof(e,ob,.75 if e.c==0 else min(e.w/2,2.)+.25,(2.6 if e.f=='streets' else 5.),True)
    if q is not None:
        l2=LineString(q).simplify(.12);e.p=np.array(l2.coords);e.ext=3;mg+=1
GTL=[LineString(g.p) if g.ext!=2 else LineString([(9e5,9e5),(9e5+1,9e5)]) for g in Gc];GT=STRtree(GTL)
print('ramps moved aside',mv,'streets moved aside',mg)
cf=conflicts();print('left',len(cf),[(round(c[2][0]),round(c[2][1]),round(c[3],1),c[0].st,round(c[4].w)) for c in cf][:40]);print(done,'approach ramps',len(EXT),round(sum(Ln(e.p)[-1] for e in EXT)),'m')
# import pickle;pickle.dump(dict(road=[(e.f,e.i,e.c,e.w,e.ow,e.st,e.nm,e.ext,e.d,e.dz,e.g) for e in road]),open('/tmp/br1.pkl','wb'))
if __name__=='__main__' and len(sys.argv)<2:exec(open('./work/c_bridges/build_bridges2.py').read())
