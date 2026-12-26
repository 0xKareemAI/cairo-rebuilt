# Rebuilds the main bridges of Cairo where their decks and ramps meet: heights (jn_level.py), then decks, gores, railings, medians, piers and lamps.
# python3 fix_junctions.py ORIG/   reads the data as it was before this pass from ORIG/ (git show 567c254:site/...), writes site/
import sys,glob
from jn_level import *
O=sys.argv[1];OUT='site/'
E,sel,G,J,gn,rows,cut,gone,pairs,gy,A,add=levels(O)
SI='QABRTF';PAV=dict(Q=2.7,A=.95,B=1.6,R=.5,T=.45,F=.12);LY={f:json.load(open(O+f+'.json')) for f in LF};D={f:next(r[1] for r in LY[f] if r[0]=='bridges') for f in LF};S2L=dict(zip(SF,LF))
cu=lambda r,o,n:np.cumsum(np.array(r[o:],float).reshape(-1,n),0)/100
tang=lambda p:p/max(1e-9,np.hypot(*p))
# ---- which old record belongs to which deck
for e in E:e.L=LineString(getattr(e,'po',e.p));e.c0=Ln(getattr(e,'po',e.p));e.z=getattr(e,'zo_',e.z);e.orig=e.i>=0 and not hasattr(e,'gi')
old=[e for e in E if e.orig];OE,_,_,_=load(O);dupe=next(e for e in OE if (e.f,e.i) in DUP);dupe.L=LineString(dupe.p);dupe.c0=Ln(dupe.p);dupe.sel=True;dupe.st='A';old.append(dupe)
OT=STRtree([e.L for e in old]);stl={}
def owner(P,z,off,tolz=1.6):
    """the old deck whose centre line keeps the distance off(e) from the points P"""
    b=(9e9,None);m=P[len(P)//2]
    for j in OT.query(Point(m),'dwithin',distance=16):
        e=old[j];q=shapely.points(P);d=shapely.distance(q,e.L);s=shapely.line_locate_point(e.L,q);dz=abs(np.interp(s,e.c0,e.z)-z);k=np.mean(np.abs(d-off(e)))+.5*np.mean(dz)
        if k<b[0]:b=(k,e)
    return b[1] if b[0]<tolz else None
def stray(p):
    """a leftover that lies within a rebuilt deck"""
    m=p[len(p)//2]
    for j in OT.query(Point(m[:2]),'dwithin',distance=12):
        e=old[j]
        if e.sel:
            q=shapely.points(p[:,:2]);d=shapely.distance(q,e.L);s=shapely.line_locate_point(e.L,q)
            if np.mean((d<e.w/2+1.4)&(abs(np.interp(s,e.c0,e.z)-p[:,2])<.8))>.8:return True
    return False
rest={f:{k:[] for k in 'srmplxg'} for f in LF};ctx=[];oldg=[]
for f in LF:
    for r in D[f]['s']:
        p=cu(r,5,7);e=owner(p[:,:2],p[:,2],lambda e:0.+3*(abs(e.w-r[1]/100)>.3)) if r[0]!=5 else None
        if e is not None:e.st=SI[r[0]]
        if e is not None and e.sel:continue
        rest[f]['s'].append(r)
        if r[0]!=5:ctx.append((r,p))
    for r in D[f]['r']:
        p=cu(r,1,5);e=owner(p[:,:2],p[:,2],lambda e:e.w/2+np.median(p[:,4])) if r[0]%10!=5 else None
        if (e is None or not e.sel) and not (r[0]%10!=5 and stray(p)):rest[f]['r'].append(r)
    for r in D[f]['m']:
        p=cu(r,2,4);e=owner(p[:,:2],p[:,2],lambda e:e.w/2+np.median(p[:,3])/2)
        if (e is None or not e.sel) and not stray(p):rest[f]['m'].append(r)
    for r in D[f]['p']:
        q=np.array([[r[1]/100,r[2]/100]]);e=owner(q,np.array([r[4]/100+1.1]),lambda e:0,9.) if r[0]!=4 else None
        if e is None or not e.sel:rest[f]['p'].append(r)
    for r in D[f]['l']:
        q=np.array([[r[1]/100,r[2]/100]]);e=owner(q,np.array([r[3]/100]),lambda e:e.w/2+(.8 if r[0]!=0 else 2.4),4.)
        if e is None or not e.sel:rest[f]['l'].append(r)
    for r in D[f]['x']:
        q=np.array([[(r[0]+r[2])/200,(r[1]+r[3])/200]]);e=owner(q,np.array([r[4]/100]),lambda e:0,3.)
        if e is None or not e.sel:rest[f]['x'].append(r)
    for r in D[f]['g']:
        q=np.array([[r[0]/100,r[1]/100]]);e=owner(q,np.array([r[2]/100]),lambda e:0,3.)
        if e is None or not e.sel:rest[f]['g'].append(r)
        else:oldg.append(r)
print('kept elsewhere',{f:{k:(len(v),len(D[f][k])) for k,v in rest[f].items()} for f in LF})
for e in sel:
    if not hasattr(e,'st'):
        k=[o for w in(0,1) for o,_ in J[nk(e.p[-w])] if o is not e and hasattr(o,'st')];e.st='A' if e.main in('6 October','15 May','26 July axis') else k[0].st if k else 'A'
    if e.st=='T':e.st='A' if LineString(e.p).length>25 else 'T'
# ---- samples every metre
def mate(e,end):
    k=nk(e.d[-1 if end else 0]);d=tang(e.d[-1]-e.d[-2]) if end else tang(e.d[0]-e.d[1]);b=(.86,None,None)
    for o,v in J[k]:
        if o is e or not o.sel:continue
        q=o.d[-2] if v else o.d[1];c=float(d@tang(q-e.d[-1 if end else 0]))
        c+=.02*(abs(o.w-e.w)<1.5)      # the deck runs on into the wider one, the ramp leaves
        if c>b[0]:b=(c,q,o)
    return b[1],b[2]
for e in sel:
    c=Ln(e.d);n=max(3,int(round(c[-1]))+1);e.s=np.linspace(0,c[-1],n);e.N=n;e.P=np.c_[np.interp(e.s,c,e.d[:,0]),np.interp(e.s,c,e.d[:,1])];e.Z=np.interp(e.s,c,e.dz);e.gr=np.array([gy(*q) for q in e.P])
    a,e.m0=mate(e,0);b,e.m1=mate(e,1);h=min(1.,e.s[1]);Q=np.r_[[e.P[0]+tang(a-e.P[0])*h if a is not None else 2*e.P[0]-e.P[1]],e.P,[e.P[-1]+tang(b-e.P[-1])*h if b is not None else 2*e.P[-1]-e.P[-2]]]
    t=Q[2:]-Q[:-2];t/=np.maximum(1e-9,np.hypot(*t.T))[:,None]
    # turns are spread over a few metres, so that edges do not kink
    tt=t.copy()
    for _ in range(3):tt[1:-1]=(tt[:-2]+tt[1:-1]*2+tt[2:])/4
    e.t=tt/np.hypot(*tt.T)[:,None];e.n=np.c_[-e.t[:,1],e.t[:,0]]
    e.H=np.full(n,e.w/2)       # half width; where the deck changes width it does so over 14 m
ALL=STRtree([LineString(e.d) for e in sel])
def fork(e,o,w):
    """does a second deck run on beside the narrower one? then nothing changes its width"""
    a,b,v=(e,o,w) if e.w>o.w else (o,e,0 if nk(o.d[0])==nk(e.d[-w]) else 1);q=a.d[-v];t=a.t[-1] if v else -a.t[0];n=np.array([-t[1],t[0]])
    return any(k!=sel.index(a) and k!=sel.index(b) and abs(np.interp(LineString(sel[k].d).project(Point(q)),Ln(sel[k].d),sel[k].dz)-a.Z[-v])<.6 for s in(1,-1) for m in(2.,7.) for k in ALL.query(Point(q+t*m+n*s*(a.w/2-1.2)),'dwithin',distance=2.2))
for e in sel:
    for o,w in((e.m0,0),(e.m1,1)):
        if o is not None and abs(o.w-e.w)>1.6 and fork(e,o,w):continue
        if o is not None and abs(o.w-e.w)>.3 and abs(o.w-e.w)<9:
            u=np.clip((e.s if not w else e.s[-1]-e.s)/14,0,1);u=u*u*(3-2*u);e.H=np.minimum(9,e.H+((o.w+e.w)/4-e.w/2)*(1-u))
# ---- all carriageways as small four-cornered pieces, to ask what lies beside a point
class Quads:
    def __init__(s):s.P=[];s.o=[];s.z=[];s.i=[]
    def add(s,k,L,R,Z):
        for i in range(len(L)-1):s.P.append(np.array([L[i],R[i],R[i+1],L[i+1],L[i]]));s.o.append(k);s.z.append((Z[i]+Z[i+1])/2);s.i.append(i)
    def done(s):s.poly=shapely.polygons(np.array(s.P));shapely.prepare(s.poly);s.T=STRtree(s.poly);s.o=np.array(s.o);s.z=np.array(s.z);s.i=np.array(s.i);return s
    def ask(s,X):return s.T.query(shapely.points(X),predicate='intersects')
C0=100000;Cz=[]
prio=lambda e:(e.w,e.L.length if hasattr(e,'L') else LineString(e.p).length,-e.k)
def allquads(full):
    q=Quads()
    for e in sel:
        L=e.P+e.n*(e.H if full else e.hi)[:,None];R=e.P-e.n*(e.H if full else -e.lo)[:,None]
        if full:q.add(e.k,L,R,e.Z)
        else:
            ok=e.hi-e.lo>.2
            for i in range(e.N-1):
                if ok[i] or ok[i+1]:q.P.append(np.array([L[i],R[i],R[i+1],L[i+1],L[i]]));q.o.append(e.k);q.z.append((e.Z[i]+e.Z[i+1])/2);q.i.append(i)
    for j,(r,p) in enumerate(ctx):
        n=np.c_[-np.sin(p[:,6]*.1),np.cos(p[:,6]*.1)];h=min(r[1]/200,p[:,3].min(),p[:,4].min());q.add(C0+j,p[:,:2]+n*h,p[:,:2]-n*h,p[:,2])
    return q.done()
Q0=allquads(True);PR={e.k:prio(e) for e in sel};SP={}
for a,b,kind,X in pairs:SP[min(a.k,b.k),max(a.k,b.k)]=SP.get((min(a.k,b.k),max(a.k,b.k)),())+(kind,)
opp=lambda e,o:e.ow and o.ow
print('decks',len(sel),'pieces',len(Q0.o))
# ---- each deck keeps what no wider deck already covers
def cover():
    global Q1
    STEP=.1
    for e in sel:
        m=int(math.ceil(e.H.max()/STEP));off=np.arange(-m,m+1)*STEP;X=(e.P[:,None]+e.n[:,None]*off[None,:,None]).reshape(-1,2);a,b=Q0.ask(X);ok=Q0.o[b]!=e.k;a,b=a[ok],b[ok];i=a//len(off)
        dz=Q0.z[b]-e.Z[i];hp=np.array([o>=C0 or PR[o]>PR[e.k] for o in Q0.o[b]],bool) if len(b) else np.zeros(0,bool);e.cov=np.zeros((e.N,len(off)),bool);k=hp&(abs(dz)<4.4);e.cov[i[k],a[k]%len(off)]=True
        e.step=np.zeros((e.N,len(off)),bool);k2=k&(abs(dz)>.35);e.step[i[k2],a[k2]%len(off)]=True
        e.hi=e.H.copy();e.lo=-e.H.copy();e.cl={1:np.zeros(e.N,int),-1:np.zeros(e.N,int)}
        ins=abs(off[None])<=e.H[:,None]+1e-6
        for r in range(e.N):
            free=ins[r]&~e.cov[r]
            if free.all() or (free==ins[r]).all():continue
            best=(0,0,0);j=0;L=len(off)
            while j<L:
                if not free[j]:j+=1;continue
                k=j
                while k+1<L and free[k+1]:k+=1
                if k-j+1>best[0]:best=(k-j+1,j,k)
                j=k+1
            if best[0]<2:e.lo[r]=e.hi[r]=0;e.cl[1][r]=e.cl[-1][r]=1;continue
            _,j,k=best
            if k+1<L and ins[r][k+1]:
                s=e.step[r][k+1];e.hi[r]=off[k]+(-.55 if s else .14);e.cl[1][r]=2 if s else 1
            if j>0 and ins[r][j-1]:
                s=e.step[r][j-1];e.lo[r]=off[j]+(.55 if s else -.14);e.cl[-1][r]=2 if s else 1
            if e.hi[r]-e.lo[r]<.2:e.lo[r]=e.hi[r]=0;e.cl[1][r]=e.cl[-1][r]=1
    for e in sel:       # the last sample only touches the next deck
        for a,b,mt in((0,1,e.m0),(-1,-2,e.m1)):
            if mt is not None and e.hi[b]-e.lo[b]>.2:
                e.hi[a]=e.hi[b]+(e.H[a]-e.H[b])*(e.cl[1][b]==0);e.lo[a]=e.lo[b]-(e.H[a]-e.H[b])*(e.cl[-1][b]==0);e.cl[1][a]=e.cl[1][b];e.cl[-1][a]=e.cl[-1][b]
cover()
# a carriageway that overlaps its neighbour for a long way moves over by up to 0.9 m, so that its lanes stay clear of the median
mv=0
for e in sel:
    if e.st in'BQ' or e.s[-1]<60:continue
    vis=e.hi-e.lo;one=((e.cl[1]==1)&(e.cl[-1]==0)|(e.cl[-1]==1)&(e.cl[1]==0))&(vis>(.62 if e.w>5 else .3)*e.w);sh=np.where(one&(e.s>30)&(e.s<e.s[-1]-30),np.clip((e.hi+e.lo)*(.9 if e.w>5 else 1.1),*((-.9,.9) if e.w>5 else (-2.,2.))),0.)
    if (abs(sh)>.12).sum()<15:continue
    k=np.exp(-np.linspace(-2,2,31)**2);k/=k.sum();sh=np.convolve(sh,k,'same')*np.clip(np.minimum(e.s,e.s[-1]-e.s)/25,0,1);e.P=e.P+e.n*sh[:,None];mv+=1;print('  moved over',e.f[0],e.i,round(abs(sh).max(),2))
    c=Ln(e.d);e.d=e.d+np.c_[np.interp(c,e.s,e.n[:,0]*sh),np.interp(c,e.s,e.n[:,1]*sh)]
if mv:Q0=allquads(True);cover()
Q1=allquads(False);BYK={e.k:e for e in sel}
# ---- what stands beside each edge: 0 railing, 1 open to another deck, 2 median, 3 nothing (level with the street), 4 painted gore
RAY=np.arange(0,54)*.1
for e in sel:
    e.S={};e.G={};e.W={};e.PV={};pv=PAV[e.st];vis=e.hi-e.lo>.2
    for sd in(1,-1):
        edge=e.hi if sd==1 else -e.lo;B=e.P+e.n*sd*edge[:,None];X=(B[:,None]+e.n[:,None]*sd*(RAY[None,:,None]+.03)).reshape(-1,2);a,b=Q1.ask(X);ok=Q1.o[b]!=e.k;a,b=a[ok],b[ok];i=a//len(RAY);j=a%len(RAY);dz=Q1.z[b]-e.Z[i]
        ok=abs(dz)<4.4
        for w,mt in((0,e.m0),(1,e.m1)):       # the deck this one runs on into is no neighbour
            if mt is not None:
                nearend=(i<3) if not w else (i>e.N-4);ok&=~((Q1.o[b]==mt.k)&nearend)
        a,b,i,j,dz=a[ok],b[ok],i[ok],j[ok],dz[ok];g=np.full(e.N,99.);wh=np.full(e.N,-1);gz=np.zeros(e.N)
        for q in np.lexsort((j,i))[::-1]:g[i[q]]=RAY[j[q]];wh[i[q]]=Q1.o[b[q]];gz[i[q]]=dz[q]
        S=np.zeros(e.N,int);S[~vis]=1;S[(e.cl[sd]==1)&vis]=1;S[vis&(e.cl[sd]!=1)&(g<.12)&(abs(gz)<.35)]=1;e.S[sd]=S;e.G[sd]=g;e.W[sd]=wh;e.gz=getattr(e,'gz',{});e.gz[sd]=gz
def runs(a):
    o=[];i=0
    while i<len(a):
        j=i
        while j+1<len(a) and a[j+1]==a[i]:j+=1
        o.append((i,j,a[i]));i=j+1
    return o
other=lambda e,o,i:(int(np.argmin(np.hypot(*(o.P-e.P[i]).T))))
def against(e,o,i):return o.k in BYK and e.ow and o.ow and float(e.t[i]@o.t[other(e,o,i)])*(1 if e.ow>0 else -1)*(1 if o.ow>0 else -1)<-.9
gores=[];meds=[]
# two carriageways side by side: a median all along, also where they touch
seen=set()
for e in sel:
    for sd in(1,-1):
        g=e.G[sd];ok=np.zeros(e.N,bool);wt=np.zeros(e.N);who=e.W[sd].copy()
        for i in range(e.N):
            k=who[i]
            if e.S[sd][i]==1 and k<0 or k in BYK and abs(e.gz[sd][i])>.35:continue
            if k<0 or k>=C0 or g[i]>5.1:continue
            o=BYK[k]
            if against(e,o,i):ok[i]=True;wt[i]=g[i]
        # nearly parallel ramps get one as well
        for i,j,v in runs(np.where((g<2.2)&(abs(e.gz[sd])<.35),who,-1)):
            if v<0 or v>=C0 or j-i<45 or ok[i:j+1].mean()>.5:continue
            q=np.arange(i,j+1);q=q[g[q]>.3]
            if len(q)>40 and abs(np.polyfit(e.s[q],g[q],1)[0])<.03:ok[q[0]:q[-1]+1]=True;wt[q[0]:q[-1]+1]=g[q[0]:q[-1]+1]
        for i,j,v in runs(ok.astype(int)):
            if v and j-i<6:ok[i:j+1]=False
        for i,j,v in runs(ok.astype(int)):
            if not v and i>0 and j+1<e.N and j-i<8 and (g[i:j+1]<5.3).all():ok[i:j+1]=True;wt[i:j+1]=np.minimum(g[i:j+1],5.2)
        e.S[sd][ok]=2;e.G[sd]=np.where(ok,wt,g)
# ---- gores: from the point where the edges part to the nose, 1.5 m apart
NOSE=1.5
for e in sel:
    for sd in(1,-1):
        S,g,wh=e.S[sd],e.G[sd],e.W[sd]
        for i,j,v in runs(S):
            if v!=1:continue
            for a,dr in((j+1,1),(i-1,-1)):
                if not 0<=a<e.N or S[a]!=0 or wh[a]<0 or g[a]>.8 or abs(e.gz[sd][a])>.35:continue
                k=wh[a];q=a;L=[max(0,min(e.N-1,a-dr))]
                while 0<=q<e.N and S[q]==0 and wh[q]==k and g[q]<NOSE and abs(e.gz[sd][q])<.35:L.append(q);q+=dr
                end=0<=q<e.N and S[q]==0 and wh[q]==k and abs(e.gz[sd][q])<.35
                if end:L.append(q)
                if len(L)<2:continue
                for x in L[1:]:
                    if x!=q or not end:S[x]=4
                if k in BYK and PR.get(k)<PR[e.k]:continue
                gores.append((e,sd,L,k,end))
# the wider deck opens and closes exactly where the ramp's gore begins and ends
def openside(o,X0,X1):
    i=int(np.argmin(np.hypot(*(o.P-X0).T)));j=int(np.argmin(np.hypot(*(o.P-X1).T)));sd=1 if (X1-o.P[j])@o.n[j]>0 else -1;return sd,min(i,j),max(i,j),j>=i
for e,sd,L,k,end in gores:
    if k not in BYK:continue
    o=BYK[k];q=L[-1];B=e.P[q]+e.n[q]*sd*((e.hi[q] if sd==1 else -e.lo[q])+min(1.6,e.G[sd][q]));q0=L[0];s2,i,j,fw=openside(o,e.P[q0]+e.n[q0]*sd*(e.hi[q0] if sd==1 else -e.lo[q0]),B)
    for x in range(i,j+1):
        if o.S[s2][x] in(0,4) or o.S[s2][x]==2 and not end:o.S[s2][x]=4
    r=range(j,min(o.N,j+40)) if fw else range(i,max(-1,i-40),-1)
    for x in r:
        if o.S[s2][x]==4:o.S[s2][x]=0
        elif o.S[s2][x]==0:break
print('gores',len(gores),'with a nose',sum(g[4] for g in gores))
# ---- railings: how wide the raised strip may be, and where there is none
BP=[];BH=[];bb=STRtree([LineString(e.P).buffer(9).envelope for e in sel])
def blds():
    for f in('buildings','giza_buildings'):
        for b in json.load(open(OUT+f+'.json')):yield b[0]/10,b[4][0]
    for f in sorted(glob.glob(OUT+'fill_b*.json')):
        v=json.load(open(f))['v'];i=0
        while i<len(v):
            h=v[i]/10;R=v[i+4];i+=5
            for r in range(R):
                k=v[i];i+=1;a=np.cumsum(np.array(v[i:i+2*k]).reshape(-1,2),axis=0);i+=2*k
                if r==0:yield h,a.ravel()
for h,r in blds():
    a=np.array(r,float).reshape(-1,2)/10
    if len(bb.query(shapely.box(*a.min(0),*a.max(0)))):
        p=Polygon(a);p=p if p.is_valid else p.buffer(0)
        if not p.is_empty:BP.append(p);BH.append(h)
RT0=STRtree([LineString(e.P) for e in sel]);BTr=STRtree(BP);BH=np.array(BH);inb=0;FD=[]
for f in LF:
    for r in rest[f]['s']:
        if r[0]==5:p=cu(r,5,7);FD+=[(LineString(p[:,:2]),(Ln(p),p[:,2]),r[1]/100)] if RT0.query(LineString(p[:,:2]),'dwithin',distance=12).size else []
NW=[]
for f in LF:
    L_={r[0]:r[1:] for r in LY[f]}
    for k in('nile','pond'):
        if k in L_ and len(L_[k])>1:
            xy=np.array(L_[k][0],float).reshape(-1,2)/10;ix=np.array(L_[k][1]).reshape(-1,3);NW+=[Polygon(t) for t in xy[ix]]
WT=STRtree(NW)
for e in sel:
    e.wet=np.zeros(e.N,bool);e.wet[WT.query(shapely.points(e.P),'intersects')[0]]=True;hg=e.Z-e.gr;e.R={}
    for sd in(1,-1):
        S=e.S[sd];g=e.G[sd];edge=e.hi if sd==1 else -e.lo;pv=np.full(e.N,PAV[e.st]);k=g<2*PAV[e.st]+.1;pv[k]=np.clip(g[k]/2-.02,.17,PAV[e.st])
        for i in range(e.N):
            if S[i]==0 and hg[i]<.35 and not e.wet[i]:S[i]=3
        for i,j,v in runs(S):      # nothing shorter than 3 m
            if v==0 and j-i<(1 if i==0 or j==e.N-1 else 2):
                nb=[S[x] for x in(i-1,j+1) if 0<=x<e.N];S[i:j+1]=1 if 1 in nb else 4 if 4 in nb else 2 if 2 in nb else S[i]
        a,b=BTr.query(shapely.points(e.P+e.n*sd*edge[:,None]),'dwithin',distance=PAV[e.st]+.15)
        for i,j in zip(a,b):
            if S[i]==0 and BH[j]+e.gr[i]>e.Z[i]-1.:
                d=BP[j].distance(Point(e.P[i]+e.n[i]*sd*edge[i]));pv[i]=min(pv[i],max(.18,d-.12));inb+=d==0
        for L_,z_,w_ in FD:       # a walkway of its own beside the deck
            d=shapely.distance(shapely.points(e.P+e.n*sd*edge[:,None]),L_)-w_/2
            for i in np.where(d<PAV[e.st])[0]:
                if abs(np.interp(L_.project(Point(e.P[i])),z_[0],z_[1])-e.Z[i])<1.5:pv[i]=min(pv[i],max(.18,d[i]-.05))
        # the strip widens and narrows gently, 1 in 6
        for i in range(1,e.N):pv[i]=min(pv[i],pv[i-1]+.17) if S[i-1]==0 else pv[i]
        for i in range(e.N-2,-1,-1):pv[i]=min(pv[i],pv[i+1]+.17) if S[i+1]==0 else pv[i]
        e.PV[sd]=pv;e.R[sd]=np.where(S==0,edge+pv,np.where(S==2,edge+np.clip(g,0,5.2)/2,edge))
print('edge samples inside a building',inb)
# ---- thickness, and whether the ramp is solid ground
for e in sel:
    e.T=np.full(e.N,dict(Q=1.0,A=1.25,B=1.1,R=1.3,T=.6)[e.st])
    if e.w<7.5 and e.st in'AR':e.T[:]=1.05
    e.sol=(e.Z-e.T-e.gr<2.3)&~e.wet
    if e.st=='T' and (e.Z-e.gr).max()<1.4:e.sol[:]=False
    for i,j,v in runs(e.sol):
        if j-i<4 and 0<i and j+1<e.N:e.sol[i:j+1]=not v
cm=lambda v:int(round(v*100))
def keepers(cols,tols,mx=24.,s=None):
    n=len(s);k=[0];i=0
    while i<n-1:
        j=min(n-1,i+1);b=j
        while j<n and s[j]-s[i]<=mx:
            t=(s[i:j+1]-s[i])/(s[j]-s[i]);ok=True
            for c,tl in zip(cols,tols):
                if np.max(np.abs(c[i:j+1]-(c[i]+(c[j]-c[i])*t)))>tl:ok=False;break
            if not ok:break
            b=j;j+=1
        k.append(b);i=b
    return k
delta=lambda rows:np.diff(np.array(rows,int),axis=0,prepend=np.zeros((1,len(rows[0])),int)).ravel().tolist()
NEW={f:{k:[] for k in 'srmplxgy'} for f in LF};rail=[];medl=[]
# joints run on from deck to deck, so that they do not fall on the point where a ramp leaves
V0={}
def v0(e,d=0):
    if e.k in V0:return V0[e.k]
    V0[e.k]=11.;m=next((o for o,w in J[nk(e.d[0])] if o is not e and o.sel and w==1 and o is e.m0),None)
    if m is not None and d<40:V0[e.k]=(v0(m,d+1)+m.s[-1])%31
    return V0[e.k]
for e in sel:
    D_=NEW[S2L[e.f]];hd=np.unwrap(np.arctan2(e.t[:,1],e.t[:,0]));vis=e.hi-e.lo>.2;of=v0(e)
    if e.k<0:continue
    busy=np.zeros(e.N,bool)
    for sd in(1,-1):
        for i,j,v in runs(np.isin(e.S[sd],(1,4)).astype(int)):
            if v:busy[max(0,i-4):j+5]=True
    fl=(e.S[1]!=0)*8*np.isin(e.S[1],(1,4))+16*np.isin(e.S[-1],(1,4))+32*busy;fl=fl+2*((e.cl[1]==1)|(e.cl[-1]==1))
    key=fl*2+e.sol;key=np.where(vis,key,-1)
    # a record holds one kind of surface and shares its last sample with the next one
    ks=runs(key)
    for i0,i1,v in ks:
        if v<0:
            continue
        b=min(e.N-1,i1+1) if i1+1<e.N and key[i1+1]>=0 else i1
        if b<=i0:continue
        a=slice(i0,b+1);solid=bool(e.sol[i0]);RL=np.where(e.S[1][a]==4,e.hi[a],e.R[1][a]);RR=np.where(e.S[-1][a]==4,-e.lo[a],e.R[-1][a])
        K=keepers([e.P[a,0],e.P[a,1],e.Z[a],RL,RR,hd[a]],[.05,.05,.03,.08,.08,.03],s=e.s[a])
        row=[(cm(e.P[i0+k,0]),cm(e.P[i0+k,1]),cm(e.Z[i0+k]),cm(RL[k]),cm(RR[k]),cm(e.gr[i0+k]-.5) if solid else cm(e.Z[i0+k]-e.T[i0+k]),int(round(hd[i0+k]*1000))) for k in K]
        D_['s'].append([SI.index(e.st),cm(e.w),int(solid),(e.ow!=0)*1+int(fl[i0])+4*int(e.wet[a].mean()>.5),cm(e.s[i0]+of)]+delta(row))
    for i,j,v in runs(e.sol):
        for k in((i,) if i>0 else ())+((j,) if j+1<e.N else ()):
            if v and vis[k]:
                L_=e.P[k]+e.n[k]*e.R[1][k];R_=e.P[k]-e.n[k]*e.R[-1][k];D_['x'].append([cm(q) for q in(*L_,*R_,e.Z[k]-.05,e.gr[k]-.4)]+[int(i==k)])
    for sd in(1,-1):
        for i,j,v in runs(e.S[sd]):
            if j-i<1 or v not in(0,2):continue
            a=np.arange(i,j+1);X=e.P[a]+e.n[a]*sd*e.R[sd][a][:,None]
            if v==0:rail.append(dict(e=e,sd=sd,i=i,j=j,X=X.copy(),z=e.Z[a].copy(),b=np.where(e.sol[a],e.gr[a]-.3,e.Z[a]-.5),pv=e.PV[sd][a].copy()))
            else:medl.append(dict(e=e,sd=sd,i=i,j=j,X=X,z=e.Z[a],g=np.clip(e.G[sd][a],.36,5.2),o=int(collections.Counter(e.W[sd][a]).most_common(1)[0][0])))
# short stubs that reach into the lanes of another deck are cut back
def inlane(e,X,z):
    b=np.zeros(len(X),bool)
    for i in range(len(X)):
        q=Point(X[i])
        for j in ALLP.query(q,'dwithin',distance=8):
            o=sel[j]
            if o is e:continue
            s_=PL[j].project(q)
            if .4<s_<PL[j].length-.4 and PL[j].distance(q)<o.w/2-.7 and abs(np.interp(s_,Ln(o.P),o.Z)-z[i])<.6:b[i]=True;break
    return b
PL=[LineString(e.P) for e in sel];ALLP=STRtree(PL);cut_=0;R2=[]
for r in rail:
    b=inlane(r['e'],r['X'],r['z'])
    if not b.any() or b.sum()>14:R2.append(r);continue
    cut_+=1
    for a,c,v in runs(b.astype(int)):
        if v or c-a<2:continue
        n=dict(r);n['i']=r['i']+a;n['j']=r['i']+c
        for k_ in('X','z','b','pv'):n[k_]=r[k_][a:c+1].copy()
        R2.append(n)
rail=R2
for m in medl:
    b=inlane(m['e'],m['X'],m['z']);m['bad']=b if b.sum()<=14 else b*False
print('stubs cut back',cut_)
# railing ends that nearly meet are brought together
ends=[(r,w,r['X'][-w],r['z'][-w]) for r in rail for w in(0,1)];used=set();snap=0
P_=np.array([q[2] for q in ends])
cand=sorted((float(np.hypot(*(P_[a]-P_[b]))),a,b) for a in range(len(ends)) for b in np.where(np.hypot(*(P_-P_[a]).T)<5.5)[0] if b>a)
for d,a,b in cand:
    if a in used or b in used or abs(ends[a][3]-ends[b][3])>.5 or ends[a][0] is ends[b][0] and len(ends[a][0]['X'])<8:continue
    ra,wa=ends[a][:2];rb,wb=ends[b][:2];ta=tang(ra['X'][-1]-ra['X'][-2]) if wa else tang(ra['X'][0]-ra['X'][1]);tb=tang(rb['X'][-1]-rb['X'][-2]) if wb else tang(rb['X'][0]-rb['X'][1])
    if float(ta@tb)>-.2:continue        # they must run towards each other; at a nose they lie side by side
    m=(ends[a][2]+ends[b][2])/2;zm=(ends[a][3]+ends[b][3])/2
    for r,w in((ra,wa),(rb,wb)):
        n=min(4 if np.hypot(*(m-r["X"][-w]))<.5 else 10,len(r['X'])-1);dv=m-r['X'][-w];dz=zm-r['z'][-w]
        for q in range(n):r['X'][-1-q if w else q]+=dv*(1-q/n);r['z'][-1-q if w else q]+=dz*(1-q/n)
    used|={a,b};snap+=1
    ra.setdefault('tied',set()).add(wa);rb.setdefault('tied',set()).add(wb)
print('railing ends tied',snap,'of',len(ends))
free=[]
for r in rail:
    e,sd,i,j=r['e'],r['sd'],r['i'],r['j'];c=Ln(r['X']);K=keepers([r['X'][:,0],r['X'][:,1],r['z'],r['b'],r['pv']],[.03,.03,.03,.25,.05],s=c);row=[(cm(r['X'][k,0]),cm(r['X'][k,1]),cm(r['z'][k]),cm(r['b'][k]),cm(r['pv'][k])) for k in K]
    if sd==1:row=row[::-1]
    nose=lambda k,q:int(e.st in'ABRT' and (0<=k<e.N and e.S[sd][k]==3 or not(0<=k<e.N) and e.Z[q]-e.gr[q]<.6));f0,f1=nose(i-1,i),nose(j+1,j)
    # an end that nothing else closes gets a striped block in front of it (4: at the start, 8: at the end)
    tied=r.get('tied',());h0=int(not f0 and 0 not in tied);h1=int(not f1 and 1 not in tied)
    fl_=(f1+2*f0+4*h1+8*h0) if sd==1 else (f0+2*f1+4*h0+8*h1);free+=[r['X'][0]]*h0+[r['X'][-1]]*h1
    NEW[S2L[e.f]]['r'].append([SI.index(e.st)+10*fl_]+delta(row))
print('ends closed with a block',len(free))
nm=0;MO=[]
for m in medl:
    e=m['e'];o=BYK.get(m['o'])
    if o is not None:      # each median once: the deck with the lower number draws it, unless the other one has none there
        q=len(m['X'])//2;x=other(e,o,m['i']+q);s2=1 if (m['X'][q]-o.P[x])@o.n[x]>0 else -1
        if o.k<e.k:
            keep=np.array([o.S[1 if (X_-o.P[y])@o.n[y]>0 else -1][y]!=2 for X_ in m['X'] for y in[int(np.argmin(np.hypot(*(o.P-X_).T)))]])
        else:keep=np.ones(len(m['X']),bool)
    else:keep=np.ones(len(m['X']),bool)
    pieces=[(a,b) for a,b,v in runs((keep&~m['bad']).astype(int)) if v and b-a>1]
    for a,b in pieces:
        X=m['X'][a:b+1];z=m['z'][a:b+1];g=m['g'][a:b+1].copy()
        for _ in range(4):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
        K=keepers([X[:,0],X[:,1],z,g],[.03,.03,.03,.08],s=Ln(X));row=[(cm(X[k,0]),cm(X[k,1]),cm(z[k]),cm(g[k])) for k in K];MO.append((e,X,g,[SI.index(e.st)+10,cm(np.median(g))]+delta(row)));nm+=1
# an end that no other median and no railing carries on from gets a striped face
for a,(e,X,g,r) in enumerate(MO):
    for w in(0,1):
        q=X[-w];cl=any(np.hypot(*(Y[-v]-q))<1.6 for b,(_,Y,_,_) in enumerate(MO) for v in(0,1) if b!=a)
        if not cl:r[0]+=20*(1+w)
    NEW[S2L[e.f]]['m'].append(r)
# ---- gores
for e,sd,L,k,end in gores:
    row=[]
    for q in L:
        ed=e.hi[q] if sd==1 else -e.lo[q];g=min(1.6,e.G[sd][q]) if q!=L[0] else 0.;a=e.P[q]+e.n[q]*sd*(ed-.02);b=e.P[q]+e.n[q]*sd*(ed+g+.04);l,r=(b,a) if sd==1 else (a,b);row.append((*l,*r,e.Z[q],e.gr[q]-.5 if e.sol[q] else e.Z[q]-.5))
    row=np.array(row);s=Ln((row[:,:2]+row[:,2:4])/2);K=keepers([row[:,k_] for k_ in range(5)],[.05]*4+[.03],s=s);rr=[tuple(cm(v) for v in row[k_]) for k_ in K]
    if len(rr)>1:NEW[S2L[e.f]]['y'].append([int(end),int(e.sol[L[-1]])]+delta(rr))
# ---- piers
RL=[LineString(e.P) for e in sel];RT=STRtree(RL);GL=[LineString(g.p) for g in G if g not in gone];Gk=[g for g in G if g not in gone];GT=STRtree(GL)
NL=json.load(open(OUT+'nile.json'))['loops'];LANE=shapely.union_all([LineString(np.array(l[0]).reshape(-1,2)/10) for l in NL]);shapely.prepare(LANE);npier=miss=0
CL=[LineString(p[:,:2]) for r,p in ctx];CT=STRtree(CL)
def okp(c,t,n,hl,ht,z,wet,ei):
    r=Polygon([c+n*hl+t*ht,c-n*hl+t*ht,c-n*hl-t*ht,c+n*hl-t*ht])
    if wet:return LANE.distance(r)>4.5
    for j in GT.query(r,'dwithin',distance=9):
        if GL[j].distance(r)<Gk[j].w/2+.25:return False
    for j in RT.query(r,'dwithin',distance=11):
        if j!=ei and RL[j].distance(r)<sel[j].w/2+PAV[sel[j].st]+.4:
            if np.interp(RL[j].project(Point(c)),sel[j].s,sel[j].Z)<z-.4:return False
    for j in CT.query(r,'dwithin',distance=9):
        if CL[j].distance(r)<ctx[j][0][1]/200+1.2 and ctx[j][1][:,2].mean()<z-.4:return False
    return not len(BTr.query(r,'intersects'))
for ei,e in enumerate(sel):
    if e.st=='T' and e.s[-1]<16:continue
    s=-99.;need=dict(A=30.,R=32.,B=26.,T=14.)[e.st]
    for i in range(1,e.N-1):
        if e.sol[i]:s=e.s[i]-need+9;continue
        if e.s[i]-s<(need if not e.wet[i] else 46) or e.Z[i]-e.gr[i]<3.2 and not e.wet[i]:continue
        done=False
        for o in(0,2,-2,4,-4,6,-6,8,10,12):
            k=i+o
            if k<1 or k>e.N-2 or e.sol[k]:continue
            if e.hi[k]-e.lo[k]<e.w*.6:done=True;break       # a wider deck carries it here
            sm=next((sd for sd in(1,-1) if e.S[sd][k]==2),None);lo,hi=-e.R[-1][k],e.R[1][k]
            if e.S[1][k]==1 or e.S[-1][k]==1:
                side=1 if e.S[1][k]==1 else -1;m=e.W[side][k]
                if m in BYK and PR[m]>PR[e.k]:done=True;break
            if sm is not None:
                m=e.W[sm][k]
                if m in BYK:
                    if m<e.k:done=True;break
                    ext=e.R[sm][k]*2-(e.hi[k] if sm==1 else -e.lo[k])+BYK[m].w+PAV[e.st]
                    if sm==1:hi=ext
                    else:lo=-ext
            c=e.P[k]+e.n[k]*(lo+hi)/2;hl=(hi-lo)/2;wet=bool(WT.query(Point(c),'intersects').size);z=e.Z[k]-e.T[k];stem=min(hl*.5,3.4) if e.st in'AR' else hl*.72
            if wet:stem=hl*.8
            if okp(c,e.t[k],e.n[k],stem,.7,z,wet,ei):
                NEW[S2L[e.f]]['p'].append([1 if wet else 0 if e.st=='A' else 2,cm(c[0]),cm(c[1]),int(round(math.atan2(e.t[k][1],e.t[k][0])*1000)),cm(z),cm(-3.5 if wet else gy(*c)),cm(hl-.25),cm(stem)]);npier+=1;s=e.s[k];done=True;break
        if not done:miss+=1;s=e.s[i]-need+12
        elif s<e.s[i]-40:s=e.s[i]
print('piers',npier,'no room for',miss)
# ---- lamps, 4 m or more from a nose; a lamp without room for a light box beside it is marked
grid=collections.defaultdict(list);lamps=nobox=0
nearl=lambda x,y,r,z:any(math.hypot(a-x,b-y)<r and abs(c-z)<3 for i in(-1,0,1) for j in(-1,0,1) for a,b,c in grid[int(x//30)+i,int(y//30)+j])
for f in LF:
    for r in rest[f]['l']:grid[int(r[1]/3000),int(r[2]/3000)].append((r[1]/100,r[2]/100,r[3]/100))
for r in rail:
    e,sd,i,j=r['e'],r['sd'],r['i'],r['j'];sp=dict(Q=29.,A=34.,B=28.,R=38.).get(e.st,0)
    if not sp or e.w<4:continue
    if e.st=='R' and (e.S[-sd][i:j+1]==2).mean()>.5:continue
    if e.w<7.4 and sd==-1 and e.ow:continue
    L=e.s[j]-e.s[i]
    if L<9:continue
    s=e.s[i]+min(L/2,10 if sd==1 else 10+sp/2)
    while s<e.s[j]-4:
        k=int(np.argmin(abs(e.s-s)));z=e.Z[k];q=r['X'][k-i]-e.n[k]*sd*.16
        if any(Q1.o[b_]!=e.k and abs(Q1.z[b_]-z)<1.5 for b_ in Q1.ask(q[None])[1]) or any(Q0.o[b_]!=e.k and abs(Q0.z[b_]-z)<1.5 for b_ in Q0.ask(q[None])[1]):s+=4;continue
        if z-e.gr[k]>.5 and r['pv'][k-i]>.33 and not nearl(*q,sp*.45,z):
            inw=-e.n[k]*sd;bx=0
            for t in(-1.3,-.7,.4):
                a_,b_=Q1.ask((q+inw*t)[None])
                if any(-1.5<Q1.z[b__]-z<8 for b__ in b_):bx=1
            if e.G[sd][k]<2.6:bx=1
            NEW[S2L[e.f]]['l'].append([SI.index(e.st),cm(q[0]),cm(q[1]),cm(z),int(round(math.atan2(inw[1],inw[0])*1000))]+([1] if bx else []));grid[int(q[0]//30),int(q[1]//30)].append((*q,z));lamps+=1;nobox+=bx
        s+=sp
print('lamps',lamps,'without a light box',nobox)
# ---- height gantries at the foot of the ramps they stood on
ng=0;gp=[]
for r in oldg:
    q=np.array([r[0]/100,r[1]/100]);b=(130,None)
    for e in sel:
        if e.c<2 or not e.ow:continue
        hg=e.Z-e.gr
        for i in np.where((hg>.5)&(hg<1.0))[0]:
            if i<2 or i>e.N-3 or e.S[1][i] not in(0,3) or e.S[-1][i] not in(0,3):continue
            t=e.t[i]*(1 if e.ow>0 else -1);d=np.hypot(*(e.P[i]-q))+60*(hg[min(e.N-1,max(0,i+(4 if e.ow>0 else -4)))]<hg[i])
            if d<b[0] and not any(np.hypot(*(e.P[i]-o))<12 for o in gp):b=(d,(e,i,t))
    if b[1] is None:continue
    e,i,t=b[1]
    if any(any(o!=e.k for o in Q1.o[Q1.ask((e.P[i]+e.n[i]*sd*(e.w/2+u))[None])[1]]) for sd in(1,-1) for u in(0,.6)):continue
    l=e.hi[i]+min(.5,PAV[e.st]);rr=-e.lo[i]+min(.5,PAV[e.st]);c=e.P[i]+e.n[i]*(l-rr)/2;gp.append(e.P[i]);NEW[S2L[e.f]]['g'].append([cm(c[0]),cm(c[1]),cm(e.Z[i]),int(round(math.atan2(t[1],t[0])*1000)),cm((l+rr)/2-.12),r[5]]);ng+=1
print('gantries',ng,'of',len(oldg))
# ---- write
for f in LF:
    for r in LY[f]:
        if r[0]=='bridges':
            d=r[1]
            for k in'srmplxg':d[k]=rest[f][k]+NEW[f][k]
            d['y']=NEW[f]['y']
    json.dump(LY[f],open(OUT+f+'.json','w'),separators=(',',':'),ensure_ascii=False)
r1=lambda v:round(float(v)*10,1)
def simp3(p,z):
    s=Ln(p);K=keepers([p[:,0],p[:,1],z],[.05,.05,.03],s=s,mx=40.);o=[]
    for k in K:e_=k in(0,len(p)-1);o+=[int(round(p[k,0]*10)) if e_ else r1(p[k,0]),int(round(p[k,1]*10)) if e_ else r1(p[k,1]),r1(z[k])]
    return o
newr={f:[] for f in SF};kill={(f,i) for f,i in DUP}|{(g.f,g.i) for g in gone}
T0=STRtree([LineString(e.d) for e in sel]);up=0
for e in sel:
    row=[e.c,int(round(e.w*10)),e.ow,1 if not e.orig else e.br,simp3(e.d,e.dz)]
    if e.orig:rows[e.f][e.i]=row+list(e.row[5:])
    else:newr[e.f].append(row)
for (f,i),p in cut.items():
    if i>=0 and (f,i) not in kill:rows[f][i][4]=[int(round(v*10)) for q in p for v in q]
for g in add:newr[g.f].append([g.c,int(g.w*10),g.ow,0,[int(round(v*10)) for q in g.p for v in q]])
for f in SF:      # pavements drawn on the decks go up and down with them
    for r in rows[f]:
        if r[3] and r[0]==0:
            q=np.array(r[4],float).reshape(-1,3)
            for k in range(len(q)):
                for j in T0.query(Point(q[k,:2]/10),'dwithin',distance=9):
                    e=sel[j]
                    if LineString(e.d).distance(Point(q[k,:2]/10))>e.w/2+2.9:continue
                    s=LineString(e.d).project(Point(q[k,:2]/10));zo=np.interp(s,Ln(e.d),e.zo);zn=np.interp(s,Ln(e.d),e.dz)
                    if abs(q[k,2]/10-zo-.15)<.4:q[k,2]=round((zn+.15)*10,1);up+=1;break
            r[4]=[int(v) if float(v).is_integer() else float(v) for v in q.ravel()]
    a=[r for i,r in enumerate(rows[f]) if (f,i) not in kill]+newr[f];json.dump(a,open(OUT+f+'.json','w'),separators=(',',':'),ensure_ascii=False);print(f,len(rows[f]),'->',len(a))
print('pavement points moved with their deck',up)
